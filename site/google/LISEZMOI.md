# Mise en ligne du site : Google Apps Script, Firebase Hosting, DNS

Le site a quitté Netlify. **Migration terminée le 21 novembre 2026** :
le site est en ligne sur https://klastos21.fr, et le formulaire a été
essayé de bout en bout, bulletin joint compris. Ce document reste la
procédure à suivre pour refaire l'installation, avec les pièges
rencontrés en route.

Le site est désormais :

- **publié sur Firebase Hosting**, automatiquement, par GitHub Actions
  (`.github/workflows/site.yml`) à chaque poussée sur `main` ;
- **servi sur klastos21.fr**, dont les DNS sont gérés chez **Squarespace** ;
- **doté d'un formulaire** reçu par un **Google Apps Script**
  (`formulaire.gs`), qui consigne chaque envoi dans une feuille Google
  Sheets, vous l'envoie par courriel et range le bulletin dans Google Drive.

Les étapes sont à faire **dans cet ordre**. Comptez une heure, plus le
délai de propagation des DNS.

---

## Étape 1 : le formulaire (Google Apps Script)

Avec votre compte Google Workspace (`@klastos21.fr`) :

1. Ouvrez **sheets.new** : une feuille vierge se crée. Nommez-la
   « KLASTOS21 - Formulaire du site ».
2. Menu **Extensions → Apps Script**. Un éditeur s'ouvre.
3. Effacez tout le contenu de `Code.gs`, collez **tout** le fichier
   `site/google/formulaire.gs`, puis enregistrez (icône disquette). Donnez
   un nom au projet, par exemple « Formulaire KLASTOS21 ».
4. En haut, dans la liste des fonctions, choisissez **`installerPurge`**
   puis cliquez **Exécuter**. Google demande des autorisations :
   - « Examiner les autorisations », choisissez votre compte ;
   - si l'écran « Google n'a pas validé cette application » apparaît :
     **Paramètres avancés → Accéder à Formulaire KLASTOS21**. C'est votre
     propre script, dans votre propre compte ;
   - acceptez (Drive, Gmail pour l'envoi, Sheets).

   Cette fonction pose la **purge quotidienne** : les bulletins de plus de
   30 jours partent à la corbeille de Drive. C'est ce qui tient la
   promesse de la page Contact.
5. Bouton bleu **Déployer → Nouveau déploiement**.
   - Roue dentée « Sélectionner le type » : **Application Web**.
   - Description : « Formulaire du site ».
   - Exécuter en tant que : **Moi**.
   - Qui a accès : **Tout le monde**.
   - **Déployer**, puis copiez l'**URL de l'application Web**. Elle finit
     par `/exec`.

   Si « Tout le monde » n'est pas proposé, mais seulement les membres de
   klastos21.fr : c'est un réglage d'administrateur Workspace.
   admin.google.com → Applications → Google Workspace → Drive et Docs →
   Paramètres de partage : autorisez le partage hors de l'organisation.
6. **Donnez cette URL à Claude**, ou collez-la vous-même dans
   `site/construire.py`, constante `FORMULAIRE_URL`. Tant qu'elle est
   vide, la construction **refuse** de publier le site : mieux vaut pas de
   site à jour qu'un formulaire qui n'envoie rien.

**Modifier le script plus tard** : après avoir collé la nouvelle version,
**Déployer → Gérer les déploiements → crayon → Version : Nouvelle version
→ Déployer**. L'URL ne change pas. Un « Nouveau déploiement » en créerait
une autre, et le site enverrait encore à l'ancienne.

---

## Étape 2 : le projet Firebase et la clé pour GitHub

**Fait le 19 novembre 2026.** Projet : `klastos21-f805e`. Secret GitHub :
`FIREBASE_SERVICE_ACCOUNT_KLASTOS21_F805E`. Les deux sont inscrits dans
`.firebaserc` et `.github/workflows/site.yml`.

1. Allez sur **console.firebase.google.com** avec votre compte Google,
   **Créer un projet**, nom « klastos21 ». Google Analytics : inutile,
   désactivez-le. Notez l'**ID du projet** affiché sous le nom (par
   exemple `klastos21` ou `klastos21-a1b2c`).

   - **« Pas autorisé à créer un projet »** : avec un compte Workspace, le
     projet naît dans l'organisation klastos21.fr. Sur
     console.cloud.google.com → **IAM et administration**, au niveau de
     l'organisation, donnez-vous le rôle **Créateur de projets**.
   - **La console renvoie sans fin sur la page de MFA** : la validation en
     deux étapes doit être *activée* sur le compte
     (myaccount.google.com/security), pas seulement saisie une fois.
     Ouvrez la console en navigation privée, avec ce seul compte connecté.
2. Dans **PowerShell, sur votre PC, dans le dossier du projet** :

   ```powershell
   cd C:\Users\fabri\Projets\klastos21
   npx firebase-tools login
   npx firebase-tools init hosting:github
   ```

   **Pas dans Google Cloud Shell** (le terminal du navigateur) : le dépôt
   n'y est pas, d'où « Didn't find a Hosting config in firebase.json », et
   l'autorisation GitHub y échoue, car elle revient sur `localhost`.

   La première commande ouvre le navigateur pour vous connecter. La
   seconde :
   - demande le dépôt : `fabrice-py/KLASTOS21`, et ouvre GitHub pour
     l'autoriser ;
   - crée un compte de service et **dépose la clé dans les secrets du
     dépôt GitHub**. Le nom du secret n'est pas toujours affiché : il se
     lit dans le fichier de workflow qu'elle écrit (de la forme
     `FIREBASE_SERVICE_ACCOUNT_<ID_DU_PROJET>`) ;
   - propose d'écrire ses propres fichiers de publication : **répondez
     non** partout. Le dépôt a déjà le sien (`.github/workflows/site.yml`),
     qui construit le site avant de le publier. Si un
     `firebase-hosting-*.yml` apparaît malgré tout, supprimez-le : il
     publie sans construire. Elle reformate aussi `firebase.json` sans en
     changer le contenu : `git checkout -- firebase.json`.

   **Erreurs rencontrées** :
   - **404 « Service account … does not exist »** : le compte vient d'être
     créé et Google ne le voit pas encore partout. Relancez la commande.
   - **400 « denied by org policy … disableServiceAccountKeyCreation »** :
     l'organisation interdit les clés de compte de service (réglage par
     défaut des organisations récentes). Il faut une exception pour ce
     seul projet. Avec l'outil `gcloud`
     (`winget install --id Google.CloudSDK -e`, puis rouvrir PowerShell) :

     ```powershell
     gcloud auth login
     gcloud projects get-ancestors klastos21-f805e   # donne l'ID de l'organisation
     gcloud organizations add-iam-policy-binding <ID_ORGANISATION> `
       --member="user:<votre adresse>" --role="roles/orgpolicy.policyAdmin"
     ```

     puis, pour chacune des deux contraintes
     `iam.managed.disableServiceAccountKeyCreation` et
     `iam.disableServiceAccountKeyCreation`, un fichier YAML

     ```yaml
     name: projects/klastos21-f805e/policies/<contrainte>
     spec:
       rules:
       - enforce: false
     ```

     appliqué par `gcloud org-policies set-policy <fichier>.yaml`.
     Attendez deux minutes, puis relancez `init hosting:github`. Le reste
     de l'organisation garde l'interdiction.
3. **Donnez à Claude l'ID du projet et le nom du secret.** Il les inscrit
   dans `.firebaserc` et dans le fichier de publication, puis pousse.
4. Dans GitHub, onglet **Actions** du dépôt : la publication « Site » doit
   passer au vert. Le site est alors visible sur
   `https://<id-du-projet>.web.app`. **Vérifiez-le avant de toucher aux
   DNS**, et envoyez-vous un message par le formulaire.
5. Retirez ensuite l'accès GitHub donné à l'outil Firebase, dont il n'a
   plus besoin : github.com → **Settings → Applications → Authorized
   OAuth Apps** → Firebase CLI → **Revoke**.

---

## Étape 3 : le domaine klastos21.fr (DNS chez Squarespace)

**Fait le 21 novembre 2026.** État en place, à conserver :

| Type | Nom (Squarespace) | Valeur |
|---|---|---|
| A | @ | `199.36.158.100` (Firebase) |
| TXT | @ | `hosting-site=klastos21-f805e` (Firebase) |
| CNAME | www | `klastos21-f805e.web.app` (Firebase) |
| MX | @ | `aspmx.l.google.com` et quatre `alt…` (e-mails) |
| TXT | @ | `v=spf1 include:_spf.google.com ~all` (e-mails) |
| TXT | google._domainkey | `v=DKIM1; …` (e-mails) |
| TXT | @ | `google-site-verification=…` |

> **Le piège du champ NOM.** Chez Squarespace, le nom est *relatif* au
> domaine : Squarespace y ajoute `.klastos21.fr`. Firebase, lui, affiche
> le nom complet. Quand Firebase dit `klastos21.fr`, écrivez **`@`** ;
> quand il dit `www.klastos21.fr`, écrivez **`www`**. Recopier
> `klastos21.fr` crée `klastos21.fr.klastos21.fr`, et Firebase reste en
> « Configuration requise » sans dire pourquoi.

État relevé le 8 novembre 2026, avant la bascule :

| Type | Nom | Valeur | Que faire |
|---|---|---|---|
| A | @ | `75.2.60.5` (Netlify) | **supprimer** |
| CNAME | www | `friendly-florentine-96e196.netlify.app` | **supprimer** |
| MX | @ | `aspmx.l.google.com` et quatre `alt…` | **NE PAS TOUCHER** : ce sont vos e-mails |
| TXT | @ | `v=spf1 include:_spf.google.com ~all` | **ne pas toucher** (e-mails) |
| TXT | @ | `google-site-verification=…` | **ne pas toucher** |
| TXT | @ | `389621` | ne pas toucher (origine inconnue, inoffensif) |

1. **Firebase** : console → **Hosting** → **Ajouter un domaine
   personnalisé** → `klastos21.fr`. Firebase affiche un enregistrement
   **TXT** (vérification) et un ou deux enregistrements **A** (adresses
   IP). Laissez la page ouverte.
2. **Squarespace** : **account.squarespace.com/domains** → `klastos21.fr`
   → **DNS** → **Paramètres DNS** (DNS Settings).
   - Supprimez l'**A `@` 75.2.60.5** et le **CNAME `www`** de Netlify.
   - Dans **Enregistrements personnalisés**, ajoutez exactement ce que
     Firebase affiche : le **TXT** sur `@`, puis le ou les **A** sur `@`.
   - Ne touchez **à rien d'autre**. Si un bloc « Google Workspace » est
     présent, laissez-le.
3. Revenez dans Firebase et cliquez **Vérifier**. Si ce n'est pas encore
   vu, réessayez plus tard : la propagation peut prendre de quelques
   minutes à 24 heures. Firebase émet ensuite le certificat HTTPS
   lui-même, ce qui peut aussi prendre jusqu'à 24 heures.

   Si Firebase reste en « Configuration requise » alors que les DNS sont
   justes (vérifiez avec
   `Resolve-DnsName klastos21.fr -Type TXT -Server 8.8.8.8`), sa
   vérification est figée sur un ancien état : **supprimez le domaine
   dans Firebase et ajoutez-le à nouveau**. C'est ce qui l'a débloqué.
4. **www** : Firebase → **Ajouter un domaine personnalisé** →
   `www.klastos21.fr`, cochez **Rediriger vers un domaine existant** →
   `klastos21.fr`. Ajoutez chez Squarespace l'enregistrement que Firebase
   indique pour `www`.

**Vérifier que les e-mails passent toujours** : envoyez-vous un message
depuis une autre adresse vers `contact@klastos21.fr` après la
modification.

---

## Étape 4 : vérifier que klastos21.fr sert bien Firebase

Trois signes, tous nécessaires :

1. Firebase → **Hosting → Domaines** : `klastos21.fr` et
   `www.klastos21.fr` sont **Connectés**.
2. En navigation privée, https://klastos21.fr affiche le site, avec le
   cadenas.
3. `curl.exe -sI https://klastos21.fr/` ne montre ni `Server: Netlify` ni
   `X-Nf-Request-Id`.

**« Connecté », mais l'accueil affiche « Site Not Found »** alors que
`/fr/index.html` répond : le cache de Firebase a gardé la réponse
d'avant la connexion (en-tête `X-Cache: HIT`). Une publication le vide :
GitHub → **Actions → Site → Run workflow**. Ouvrez ensuite le site en
navigation privée, le navigateur garde lui aussi l'erreur en mémoire.

---

## Étape 5 : fermer Netlify

**Fait le 21 novembre 2026.**

Quand klastos21.fr affiche bien le site depuis Firebase : sur
**app.netlify.com**, ouvrez le site → **Site configuration → Build &
deploy → Link repository → Unlink**, ou supprimez le site
(**Site configuration → Danger zone → Delete site**). Sans quoi Netlify
continue de tenter une construction à chaque poussée.
