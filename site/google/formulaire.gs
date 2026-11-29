/**
 * KLASTOS21 - Reception du formulaire de contact du site.
 *
 * A coller dans l'editeur Apps Script d'une feuille Google Sheets
 * (Extensions > Apps Script), puis a deployer comme application Web.
 * La marche a suivre complete est dans LISEZMOI.md, a cote.
 *
 * CE QUE FAIT CHAQUE ENVOI
 *   1. une ligne dans l'onglet « Envois » de la feuille ;
 *   2. le bulletin joint, s'il y en a un, range dans le dossier Drive
 *      DOSSIER_BULLETINS ;
 *   3. un courriel a DESTINATAIRE, avec le lien du bulletin, et une
 *      adresse de reponse qui est celle du visiteur.
 *
 * CE QUE FAIT LA PURGE
 *   Une fois par jour, les bulletins de plus de JOURS_CONSERVATION jours
 *   partent a la corbeille de Drive. C'est la promesse de la page
 *   Contact : « supprime 30 jours apres le rendu ». Sans ce declencheur,
 *   la promesse ne serait tenue que si quelqu'un y pensait.
 *   La meme purge efface de la feuille les envois de plus de 60 jours,
 *   et met a la corbeille Gmail les notifications de plus de 30 jours
 *   (effacees par Gmail 30 jours plus tard) : page Confidentialite.
 */

/** Adresse qui recoit les notifications. */
var DESTINATAIRE = 'contact@klastos21.fr';

/** Dossier Drive des bulletins recus. Cree au premier envoi s'il manque. */
var DOSSIER_BULLETINS = 'KLASTOS21 - bulletins recus';

/** Duree de conservation d'un bulletin, en jours. Voir la page Contact. */
var JOURS_CONSERVATION = 30;

/** Les champs du formulaire (onglet Envois) : effaces apres 60 jours. */
var JOURS_CHAMPS = 60;

/** La notification part a la corbeille Gmail apres 30 jours ; Gmail
 *  l'efface 30 jours plus tard : 60 jours en tout. */
var JOURS_NOTIFICATION_CORBEILLE = 30;

/** Premiere ligne de toute notification : c'est elle qui l'identifie. */
var ENTETE_NOTIFICATION = 'Nouvel envoi depuis le site KLASTOS21.';

/** Poids maximal d'un bulletin, en octets. Le meme que celui du site. */
var TAILLE_MAX = 10 * 1024 * 1024;

/** Onglet de la feuille ou les envois sont consignes. */
var ONGLET = 'Envois';

var COLONNES = ['Recu le', 'Langue', 'Nom', 'Organisation', 'Profil',
                'Courriel', 'Message', 'Bulletin'];


/**
 * Point d'entree des envois.
 *
 * Deux formes arrivent ici : le JSON poste par le script de la page (cas
 * normal, piece jointe comprise), et l'envoi classique d'un navigateur
 * sans JavaScript (champs seuls, sans piece jointe).
 */
function doPost(e) {
  try {
    var d = lireEnvoi_(e);
    // Sans JavaScript, c'est le navigateur lui-meme qui affiche notre
    // reponse : il lui faut une page, pas du JSON.
    var repondre = d._classique ? pageRecu_ : repondre_;

    // Le piege a robots : un visiteur ne peut pas remplir ce champ, un
    // automate le fait. On repond « recu » pour ne rien lui apprendre,
    // et on ne consigne rien.
    if (d['bot-field']) return repondre(true);

    if (!d.nom || !d.courriel || !d.message) {
      return repondre(false, 'champs obligatoires manquants');
    }

    var lien = '';
    if (d.fichier && d.fichier.base64) {
      var octets = Utilities.base64Decode(d.fichier.base64);
      if (octets.length > TAILLE_MAX) {
        return repondre(false, 'bulletin trop lourd');
      }
      var nom = horodatage_() + ' - ' + nettoyer_(d.nom) + ' - ' +
                nettoyer_(d.fichier.nom || 'bulletin');
      var blob = Utilities.newBlob(octets, d.fichier.type, nom);
      lien = dossier_().createFile(blob).getUrl();
    }

    consigner_(d, lien);
    notifier_(d, lien);
    return repondre(true);
  } catch (err) {
    console.error(err);
    return repondre_(false, String(err));
  }
}


/** Une visite directe de l'adresse du script : rien a voir ici. */
function doGet() {
  return ContentService.createTextOutput(
      'KLASTOS21 - point de reception du formulaire. Rien a afficher.');
}


/**
 * Purge des bulletins anciens. A lancer chaque jour par le declencheur
 * que pose installerPurge().
 */
function purgerBulletins() {
  var limite = new Date(Date.now() - JOURS_CONSERVATION * 24 * 3600 * 1000);
  var fichiers = dossier_().getFiles();
  var n = 0;
  while (fichiers.hasNext()) {
    var f = fichiers.next();
    if (f.getDateCreated() < limite) {
      f.setTrashed(true);
      n++;
    }
  }
  console.log(n + ' bulletin(s) mis a la corbeille');
  purgerEnvois_();
  purgerNotifications_();
}


/**
 * Les champs du formulaire : la ligne est EFFACEE de la feuille 60 jours
 * apres reception. Page Confidentialite : « 60 jours » (decision du
 * 29 novembre 2026). Les lignes sont rangees par date d'arrivee ; on
 * parcourt de bas en haut pour que les suppressions ne decalent rien.
 */
function purgerEnvois_() {
  var feuille = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(ONGLET);
  if (!feuille || feuille.getLastRow() < 2) return;
  var limite = new Date(Date.now() - JOURS_CHAMPS * 24 * 3600 * 1000);
  var dates = feuille.getRange(2, 1, feuille.getLastRow() - 1, 1).getValues();
  var n = 0;
  for (var i = dates.length - 1; i >= 0; i--) {
    if (dates[i][0] instanceof Date && dates[i][0] < limite) {
      feuille.deleteRow(i + 2);
      n++;
    }
  }
  console.log(n + ' envoi(s) efface(s) de la feuille');
}


/**
 * Le courriel de notification part a la corbeille de Gmail 30 jours apres
 * reception ; Gmail l'efface definitivement 30 jours plus tard, soit 60
 * jours en tout (support.google.com/mail/answer/7401). SEUL le message de
 * notification est vise, jamais le fil : si vous avez repondu au client
 * depuis la notification, votre echange reste. Ne couvre que la
 * messagerie du compte qui execute ce script.
 */
function purgerNotifications_() {
  var fils = GmailApp.search(
      'subject:"[KLASTOS21]" "' + ENTETE_NOTIFICATION + '" older_than:' +
      JOURS_NOTIFICATION_CORBEILLE + 'd');
  var limite = new Date(Date.now() -
                        JOURS_NOTIFICATION_CORBEILLE * 24 * 3600 * 1000);
  var n = 0;
  fils.forEach(function (fil) {
    // Un fil peut meler une notification ancienne et une recente (meme
    // visiteur, meme objet) : l'age se verifie message par message.
    fil.getMessages().forEach(function (m) {
      if (m.getPlainBody().indexOf(ENTETE_NOTIFICATION) === 0 &&
          m.getDate() < limite && !m.isInTrash()) {
        m.moveToTrash();
        n++;
      }
    });
  });
  console.log(n + ' notification(s) mise(s) a la corbeille');
}


/**
 * A lancer UNE fois, a la main, depuis l'editeur : pose le declencheur
 * quotidien de la purge. Relancee, elle ne cree pas de doublon.
 */
function installerPurge() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'purgerBulletins') {
      ScriptApp.deleteTrigger(t);
    }
  });
  ScriptApp.newTrigger('purgerBulletins').timeBased().everyDays(1)
      .atHour(3).create();
  console.log('Purge quotidienne installee (vers 3 h).');
}


// ---------------------------------------------------------------------------

function lireEnvoi_(e) {
  if (e.postData && e.postData.contents) {
    try {
      return JSON.parse(e.postData.contents);
    } catch (pasDuJson) {
      // Envoi classique, sans JavaScript : les champs sont dans parameter.
    }
  }
  var d = e.parameter || {};
  d._classique = true;
  return d;
}

function consigner_(d, lien) {
  var classeur = SpreadsheetApp.getActiveSpreadsheet();
  var feuille = classeur.getSheetByName(ONGLET) || classeur.insertSheet(ONGLET);
  if (feuille.getLastRow() === 0) {
    feuille.appendRow(COLONNES);
    feuille.setFrozenRows(1);
  }
  feuille.appendRow([new Date(), d.langue || '', d.nom, d.organisation || '',
                     d.profil || '', d.courriel, d.message, lien]);
}

function notifier_(d, lien) {
  var corps = [
    ENTETE_NOTIFICATION,
    '',
    'Nom : ' + d.nom,
    'Organisation : ' + (d.organisation || '-'),
    'Profil : ' + (d.profil || '-'),
    'Courriel : ' + d.courriel,
    'Langue : ' + (d.langue || '-'),
    '',
    'Message :',
    d.message,
    '',
    lien ? 'Bulletin : ' + lien : 'Aucun bulletin joint.',
    '',
    'Objectif affiche sur le site : rapport sous 48 h ouvrees. ' +
    'Le bulletin sera mis a la corbeille de Drive apres ' +
    JOURS_CONSERVATION + ' jours.'
  ].join('\n');
  MailApp.sendEmail({
    to: DESTINATAIRE,
    replyTo: d.courriel,
    subject: '[KLASTOS21] ' + d.nom +
             (d.organisation ? ' (' + d.organisation + ')' : '') +
             (lien ? ' - bulletin joint' : ''),
    body: corps
  });
}

function dossier_() {
  var it = DriveApp.getFoldersByName(DOSSIER_BULLETINS);
  return it.hasNext() ? it.next() : DriveApp.createFolder(DOSSIER_BULLETINS);
}

function horodatage_() {
  return Utilities.formatDate(new Date(), 'Europe/Paris', 'yyyy-MM-dd HHmm');
}

function nettoyer_(texte) {
  return String(texte).replace(/[\\/:*?"<>|]+/g, ' ').slice(0, 80);
}

function repondre_(ok, motif) {
  return ContentService
      .createTextOutput(JSON.stringify({ok: ok, motif: motif || ''}))
      .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Reponse a un envoi classique, sans JavaScript. Le visiteur la voit :
 * elle confirme dans les deux langues et ramene au site.
 */
function pageRecu_(ok, motif) {
  var html = ok
      ? '<p>Message bien reçu. / Message received.</p>' +
        '<p><a href="https://klastos21.fr/" target="_top">klastos21.fr</a></p>'
      : "<p>L'envoi n'a pas abouti. / The submission did not go through.</p>" +
        '<p>' + DESTINATAIRE + '</p>';
  return HtmlService.createHtmlOutput(html).setTitle('KLASTOS21');
}
