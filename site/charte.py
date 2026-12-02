"""
KLASTOS21 - Charte du site vitrine.

Ce module ne contient que du style, comme `klastos/theme.py` dont il tire
sa palette. Aucune couleur n'est ecrite ici en litteral : tout hex vient de
`theme`, qui est lui-meme tenu par test contre le rapport imprime. La chaine
est donc : site <- theme <- rapport. Aucun troisieme endroit ou deriver.

Parti pris, et il est deliberement contraire a l'habitude
---------------------------------------------------------
Le site est achromatique partout - texte, navigation, cartes, boutons. Les
quatre couleurs de KLASTOS21 n'apparaissent que la ou elles veulent dire
quelque chose : cobalt pour une grandeur determinee, ambre pour une grandeur
mal determinee, rouille pour un domaine compatible, vert pour un bouclage
accepte.

Consequence qui surprend : le bouton principal est encre, pas cobalt. Un
bouton cobalt serait la seule tache de cobalt qui ne signifie rien, et il
apprendrait au visiteur que la couleur est un ornement. Or la these du
produit est que la couleur est la mesure. On ne peut pas vendre ca sur une
page qui se contredit elle-meme.

Interdits, releves comme unanimes sur cinq systemes de design de produits
techniques (Vercel, Linear, OpenAI, Ramp, teenage engineering) : aucun
degrade, aucune ombre portee, aucun texte centre, aucune icone decorative.
La structure vient de filets de 1px et du blanc.
"""

from __future__ import annotations

from klastos import marque, theme

#: Jetons exposes au CSS. La cle est le nom de la variable CSS, la valeur
#: vient de `theme` - jamais d'un litteral.
JETONS: dict[str, str] = {
    "bg": theme.CARTE,
    "paper": theme.PAPIER,
    "ink": theme.ENCRE,
    "muted": theme.ARDOISE,
    "line": theme.TRAIT,
    "line-strong": theme.TRAIT_FORT,
    "cobalt": theme.COBALT,
    "cobalt-soft": theme.COBALT_PALE,
    "amber": theme.AMBRE,
    "amber-soft": theme.AMBRE_PALE,
    # ORANGE DE LA MARQUE. Il vient du logo, pas de la palette
    # semantique : il n'est le statut de rien.
    # L'orange de la marque, fonce d'un cran : en TEXTE (le « 21 »),
    # #B4632B donnait 4,41 sur blanc, sous le seuil de 4,5.
    "marque": "#AC5E29",
    "rust": theme.ROUILLE,
    "rust-soft": theme.ROUILLE_PALE,
    "green": theme.VERT,
    "green-soft": theme.VERT_PALE,
    # Fonds SOMBRES. Le site alternait pages blanches et pages blanches
    # lavees : tout y avait le meme poids. L'encre sert desormais aux
    # sections qui MONTRENT - la console, le hero - et le blanc a celles
    # qui expliquent. Repris de la barre laterale de l'interface, pour que
    # les deux surfaces du produit se ressemblent.
    "nuit": theme.NUIT,
    "nuit-claire": theme.NUIT_CLAIRE,
    "bord-nuit": theme.BORD_NUIT,
    # Textes posés sur les surfaces sombres. Ils sont nommés par leur
    # rôle, comme le reste de la palette : un hex écrit dans le corps de
    # la feuille serait une source de vérité de plus.
    "nuit-texte": "#E4EAF4",
    "nuit-muet": "#97A6C4",
    "nuit-faible": "#73839F",
    "nuit-filet": "#39496E",
    "nuit-fort": "#FFFFFF",
    "cobalt-clair": "#8FA8FF",
    "cobalt-fonce": "#16214A",
    "voile": "rgba(255, 255, 255, .92)",
    "voile-survol": "rgba(255, 255, 255, .06)",
}

#: Les polices. Titres, texte et etiquettes en Bricolage Grotesque
#: (licence libre OFL, servie par Google Fonts), choix du 29 novembre 2026
#: d'apres la typographie de habika.net. Le LOGO garde Archivo : c'est la
#: marque, elle ne change pas avec le site. Les DONNEES (chiffres de la
#: console, symboles, adresse) restent en chasse fixe.
_BRICOLAGE = ('"Bricolage Grotesque", system-ui, -apple-system, "Segoe UI", '
              'Roboto, sans-serif')
POLICES: dict[str, str] = {
    "display": _BRICOLAGE,
    "body": _BRICOLAGE,
    "logo": '"Archivo", "Helvetica Neue", Arial, sans-serif',
    "mono": '"IBM Plex Mono", ui-monospace, "SF Mono", Consolas, monospace',
}

LIEN_POLICES = (
    "https://fonts.googleapis.com/css2?"
    "family=Archivo:wght@700"
    "&family=Bricolage+Grotesque:wght@400;500;600;700;800"
    "&family=IBM+Plex+Mono:wght@400;500"
    "&display=swap"
)


def racine() -> str:
    """Le bloc `:root`, seul endroit du CSS ou une couleur est nommee."""
    lignes = [f"  --{nom}: {valeur};" for nom, valeur in JETONS.items()]
    lignes += [f"  --f-{nom}: {valeur};" for nom, valeur in POLICES.items()]
    return ":root {\n" + "\n".join(lignes) + "\n}"


#: Le corps de la feuille. Il n'y a aucun hex ici : tout passe par var().
#: Un hex ecrit dans ce bloc serait une quatrieme source de verite, et
#: `tests/test_site.py` le refuse.
CORPS = """
*, *::before, *::after { box-sizing: border-box; }

html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--f-body);
  font-size: 17px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}

/* Jamais de texte centre : la lecture technique se fait au fil de gauche. */
h1, h2, h3, h4, p, ul, ol, li, dl { text-align: left; }
h1, h2, h3, h4 {
  font-family: var(--f-display);
  font-weight: 600;
  margin: 0;
  letter-spacing: -0.02em;
  line-height: 1.15;
}
h1 { font-size: 64px; font-weight: 800; letter-spacing: -0.02em;
     line-height: 1; }
h2 { font-size: 44px; font-weight: 700; letter-spacing: 0;
     line-height: 1.1; }
h3 { font-size: 20px; letter-spacing: 0; line-height: 1.3; }
h4 { font-size: 17px; letter-spacing: 0; }
p { margin: 0 0 1em; }
p:last-child { margin-bottom: 0; }
a { color: var(--ink); text-decoration: underline;
    text-underline-offset: 3px; text-decoration-thickness: 1px; }
a:hover { text-decoration-color: var(--line-strong); }
strong { font-weight: 600; }
code, .mono {
  font-family: var(--f-mono);
  font-variant-numeric: tabular-nums;
}

/* ---------- Trame ---------- */
.enveloppe { max-width: 1200px; margin: 0 auto; padding: 0 28px; }
.bande { border-bottom: 1px solid var(--line); }
.bande-lavee { background: var(--paper); }
.section { padding: 76px 0; }
.section-serree { padding: 46px 0; }

/* ---------- Navigation ---------- */
.nav {
  border-bottom: 1px solid var(--line);
  background: var(--voile);
  position: sticky; top: 0; z-index: 40;
  -webkit-backdrop-filter: saturate(180%) blur(12px);
  backdrop-filter: saturate(180%) blur(12px);
  transition: border-color .25s;
}
.nav-interieur {
  display: flex; align-items: center; gap: 30px;
  min-height: 66px; flex-wrap: wrap;
}
.marque {
  display: inline-flex; align-items: center; gap: 9px;
  font-family: var(--f-logo); font-weight: 700; font-size: 18px;
  letter-spacing: -0.01em; text-decoration: none; white-space: nowrap;
}
.marque svg { display: block; flex: none; }
/* Les deux chiffres passent a l'ORANGE DE LA MARQUE. Ils etaient gris,
   donc muets ; le logo les porte en couleur. L'orange n'appartient pas a
   la palette semantique du site : il ne signifie que la marque. */
.marque .mot span { color: var(--marque); font-weight: 700; }
/* Le mot au-dessus de la signature, alignes entre eux et non sous le
   cube : c'est la disposition du logo. */
.marque-texte { display: flex; flex-direction: column; gap: 1px; }
.marque .mot { line-height: 1.05; }
.marque-signature {
  font-family: var(--f-mono); font-size: 7px; font-weight: 400;
  letter-spacing: .2em; color: var(--muted); line-height: 1;
}
/* Le bouton de copie n'existe que si le script tourne : sans lui, il ne
   ferait rien, et un bouton inerte est pire qu'un bouton absent. */
.bouton-copie { display: none; }
.js .bouton-copie { display: inline-block; }
.bouton-copie-faite { border-color: var(--green); color: var(--green); }

/* L'ADRESSE DE CONTACT. Ecrite en chasse fixe, comme les donnees du
   produit : c'est une chaine qu'on recopie, pas une phrase qu'on lit.
   Le soulignement reste, pour qu'on voie qu'elle est cliquable - mais
   elle doit aussi pouvoir etre SELECTIONNEE, parce que beaucoup de gens
   lisent leur courrier dans un navigateur ou le `mailto:` n'ouvre rien. */
.adresse { margin-top: 16px; }
.adresse a {
  font-family: var(--f-mono); font-size: 15px;
  color: var(--ink); text-decoration: underline;
  text-underline-offset: 3px; text-decoration-thickness: 1px;
  word-break: break-all;
}
.adresse a:hover { text-decoration-color: var(--cobalt); }
.adresse-pied { margin-top: 12px; }
.adresse-pied a { font-size: 15.5px; color: var(--muted); }
.adresse-pied a:hover { color: var(--ink); }

/* ======================================================================
   ILLUSTRATIONS TECHNIQUES
   ----------------------------------------------------------------------
   Elles sont DESSINEES et ne s'en cachent pas. Cinq banques libres ont
   ete fouillees : les seules images gratuites montraient des piles
   alcalines ou des batteries au plomb - le mauvais materiau. Un schema
   juste vaut mieux qu'une photographie approximative.

   La texture de poudre passe par TROIS CLASSES d'opacite et non par un
   attribut inline : une opacite en dur echapperait au theme comme au
   changement de palette.
   ====================================================================== */
/* ---------- Le composant commun a tous les graphiques : figure.py ----------
   Couleurs : des variables, redefinies sur fond sombre. Epaisseurs : 1, 2,
   3. Tailles : 11, 13, 20. Graisses : 400, 600, 700. */
.graphe {
  --g-texte: var(--ink); --g-muet: var(--muted); --g-cadre: var(--line-strong);
  --g-grille: var(--line); --g-accent: var(--cobalt);
  margin: 28px 0 0;
}
/* L'apercu est une feuille de papier : elle reste blanche sur la nuit. */
.bande-nuit .graphe:not(.graphe-papier), .hero .graphe:not(.graphe-papier) {
  --g-texte: var(--nuit-texte); --g-muet: var(--nuit-muet);
  --g-cadre: var(--nuit-filet); --g-grille: var(--nuit-filet);
  --g-accent: var(--cobalt-clair);
}
.graphe svg { display: block; width: 100%; height: auto; }
.graphe figcaption { font-size: 16px; margin-top: 14px; max-width: 68ch; }
.graphe-source {
  display: block; font-family: var(--f-mono); font-size: 11px;
  color: var(--muted); margin-top: 8px;
}
.bande-nuit .graphe-source, .hero .graphe-source { color: var(--nuit-muet); }
.graphe-accueil { max-width: 560px; margin-left: auto; margin-right: auto; }
.graphe-donnees { margin-top: 18px; }
/* Le tableau du schema et sa lecon, cote a cote : la largeur libre sert. */
.graphe-pied {
  display: grid; gap: 28px; align-items: start; margin-top: 18px;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
}
.graphe-pied .graphe-donnees, .graphe-pied .proc-lecon { margin-top: 0; }
.grille-large { gap: 48px; align-items: start; }
.g-nom { font-family: var(--f-body); font-size: 13px; fill: var(--g-texte); }
.g-val, .g-echelle {
  font-family: var(--f-mono); font-size: 11px; fill: var(--g-muet);
}
.g-grille { stroke: var(--g-grille); stroke-width: 1; }
.g-trait { fill: var(--g-texte); stroke: none; }
.g-bande { fill: none; stroke: var(--g-muet); stroke-width: 2; }
.g-bande-mal { stroke-dasharray: 4 3; }
.g-taquet { stroke: var(--g-texte); stroke-width: 2; }
.renvois.renvois-ligne { display: flex; flex-wrap: wrap; gap: 6px 28px; }
.amorce { margin: 26px 0 0; font-weight: 600; }
.profils { list-style: none; padding: 0; margin: 10px 0 0; display: grid; gap: 8px; }
.profils b { font-weight: 600; }
/* La meme convention, hors des graphiques : les trois etats. */
.carte.forme-determine { border-left: 3px solid var(--ink); }
.carte.forme-mal { border-left: 3px dashed var(--muted); }
.carte.forme-domaine { border-left: 6px double var(--muted); }
.pastille.forme-determine { border: 2px solid var(--ink); color: var(--ink); }
.pastille.forme-mal { border: 1px dashed var(--muted); color: var(--muted); }
.pastille.forme-domaine { border: 1px solid var(--muted); color: var(--muted); }

.illustration { width: 100%; height: auto; display: block; }

.ill-cadre { fill: none; stroke: var(--g-cadre); stroke-width: 1; }
.ill-fond { fill: var(--nuit); }
.ill-filet { stroke: var(--g-cadre); stroke-width: 1; }

/* LES GRAINS SONT ARDOISE, PAS BLANCS. Une premiere version les
   peignait en papier : le champ ressemblait a un ciel etoile.
   Seuls les agglomerats accrochent la lumiere. */
.ill-grain-a, .ill-grain-b, .ill-grain-c { stroke: none; }
/* Les grains se RECOUVRENT : c'est l'empilement qui fait la
   matiere, pas chaque point pris isolement. D'ou des opacites
   faibles, qui se somment. */
/* Troisieme reglage, et le dernier. A .16 / .26 / .34, l'empilement
   de 2 300 grains eclaircissait tout le champ : on obtenait une
   poudre GRISE, alors qu'il s'agit de black mass. Les opacites
   sont divisees par deux - le relief reste, la masse redevient
   sombre. */
.ill-grain-a { fill: var(--g-muet); opacity: .07; }
.ill-grain-b { fill: var(--g-muet); opacity: .13; }
.ill-grain-c { fill: var(--nuit-claire); opacity: .20; }

.ill-titre {
  font-family: var(--f-mono); font-size: 11px; letter-spacing: .16em;
  fill: var(--g-texte);
}
.ill-titre-haut { fill: var(--g-muet); }
.ill-cle {
  font-family: var(--f-body); font-size: 11px; fill: var(--g-muet);
}
.ill-val {
  font-family: var(--f-mono); font-size: 11px; fill: var(--g-texte);
}

/* « Non communiquee » : contour creux, gris neutre. La FORME dit la
   determination, la couleur dit le verdict ; une absence n'est ni un refus
   ni une alerte. */
.ill-pastille { fill: none; stroke: var(--g-muet); stroke-width: 1; }
.ill-val-absente { font-size: 11px; fill: var(--g-muet); }

.ill-piece { fill: none; stroke: var(--g-muet); stroke-width: 1; }
.ill-cellule { stroke: var(--g-accent); }
.ill-amorce { stroke: var(--g-cadre); stroke-width: 1; }
.ill-repere {
  font-family: var(--f-body); font-size: 11px; fill: var(--g-muet);
}

.ill-duo {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 46px; align-items: start; max-width: 760px; margin-top: 30px;
}
.ill-lecon {
  border-left: 3px solid var(--cobalt); padding: 2px 0 2px 18px;
  margin: 30px 0 0; max-width: 68ch;
}

/* ======================================================================
   LE SCHEMA DU PROCEDE
   ----------------------------------------------------------------------
   Six etapes, trois zones. La zone est ce qui porte le sens : ce qui se
   passe AVANT nous, ce que fait le laboratoire, ce que nous faisons.
   Elle est donc ce que la couleur distingue.

   Comme le graphique des cotations : un SVG fluide, aucune couleur en
   dur, tout passe par les jetons.
   ====================================================================== */
.procede { width: 100%; height: auto; display: block; min-width: 760px; }

.proc-cadre { fill: none; stroke: var(--g-grille); stroke-width: 1; }
.proc-bande { stroke: none; }
.proc-zone {
  font-family: var(--f-mono); font-size: 11px; letter-spacing: .1em;
}
.proc-nom {
  font-family: var(--f-body); font-size: 13px; font-weight: 600;
  fill: var(--g-texte);
}
.proc-detail {
  font-family: var(--f-body); font-size: 11px; fill: var(--g-muet);
}

/* Les glyphes sont des traits, pas des aplats : la charte n'a ni
   degrade ni ombre, et un pictogramme plein jurerait avec le cube du
   logo, qui est un fil de fer. `proc-plein` est l'exception nommee. */
.proc-glyphe {
  fill: none; stroke-width: 2; stroke-linejoin: round;
  stroke-linecap: round;
}
.proc-glyphe.proc-plein { stroke: none; }
.proc-glyphe.proc-fort { stroke-width: 3; }

/* LES TROIS ZONES. Le lot et le laboratoire sont en retrait - ils ne
   sont pas notre travail. Nos deux etapes portent l'orange de la
   marque. C'est la frontiere que le schema existe pour montrer. */
.proc-zone.proc-lot,  .proc-glyphe.proc-lot  { stroke: var(--g-muet); }
.proc-zone.proc-labo, .proc-glyphe.proc-labo { stroke: var(--g-texte); }
.proc-zone.proc-nous, .proc-glyphe.proc-nous { stroke: var(--g-accent); }
.proc-zone.proc-lot  { fill: var(--g-muet); stroke: none; }
.proc-zone.proc-labo { fill: var(--g-texte); stroke: none; }
.proc-zone.proc-nous { fill: var(--g-accent); stroke: none; }
.proc-glyphe.proc-plein.proc-lot  { fill: var(--g-muet); }
.proc-glyphe.proc-plein.proc-labo { fill: var(--g-texte); }
.proc-glyphe.proc-plein.proc-nous { fill: var(--g-accent); }
.proc-bande.proc-lot  { fill: var(--g-cadre); }
.proc-bande.proc-labo { fill: var(--g-texte); }
.proc-bande.proc-nous { fill: var(--g-accent); }
.proc-cadre.proc-nous { stroke: var(--g-accent); }

.proc-fleche {
  fill: none; stroke: var(--g-cadre); stroke-width: 1;
  stroke-linejoin: round; stroke-linecap: round;
}

.proc-lecon {
  border-left: 3px solid var(--cobalt); padding: 2px 0 2px 18px;
  margin: 26px 0 0; max-width: 70ch;
}

/* ======================================================================
   LE GRAPHIQUE DES COTATIONS
   ----------------------------------------------------------------------
   Un SVG pose dans la page, sans bibliotheque ni requete. Les couleurs
   viennent des jetons : un trace peint en dur serait illisible le jour
   ou la palette change, et le garde-fou de la charte le refuserait.

   Le trace est FLUIDE : le `viewBox` s'etire a la largeur disponible, et
   les epaisseurs sont donnees en unites du viewBox pour ne pas maigrir
   sur un grand ecran.
   ====================================================================== */
.cotations { width: 100%; height: auto; display: block; }

.cot-grille { stroke: var(--g-grille); stroke-width: 1; }
.cot-echelle, .cot-annee {
  font-family: var(--f-mono); font-size: 11px; fill: var(--g-muet);
}
/* LE SELECTEUR PORTE LE NOM DE LA BALISE, ET CE N'EST PAS DU ZELE.
   Les classes de couleur ci-dessous posent `fill` pour les pastilles et
   les etiquettes ; a specificite egale, la derniere declaree gagne, et
   les courbes se remplissaient en aplats. Un selecteur `polyline.` passe
   devant sans recourir a `!important`. */
polyline.cot-trace {
  fill: none; stroke-width: 2;
  stroke-linejoin: round; stroke-linecap: round;
}
.cot-point { stroke: none; }
/* Le trait qui relie la fin d'une courbe a son etiquette ecartee. */
line.cot-amorce { fill: none; stroke-width: 1; }
.cot-nom {
  font-family: var(--f-body); font-size: 13px; font-weight: 600;
}

/* Le lithium est le sujet du graphique : il porte l'accent et un trait
   plus epais. Les trois autres donnent l'echelle. Les classes portent le
   nom du METAL : « cobalt » designerait la couleur, qui est celle du
   lithium. Chaque nom est ecrit au bout de sa courbe, sans legende. */
.cot-lithium { stroke: var(--g-accent); fill: var(--g-accent); }
polyline.cot-trace.cot-lithium { stroke-width: 3; }
.cot-cobalt-metal, .cot-nickel { stroke: var(--g-texte); fill: var(--g-texte); }
polyline.cot-trace.cot-nickel { stroke-dasharray: 7 5; }
.cot-fenetre { fill: var(--g-muet); }
.cot-rappel { fill: none; stroke: var(--g-muet); stroke-width: 1; }
.cot-axe { font-family: var(--f-body); font-size: 13px; fill: var(--g-muet); }
.cot-cuivre { stroke: var(--g-muet); fill: var(--g-muet); }
text.cot-nom { stroke: none; }

.cot-cadre { max-width: 900px; }
.cot-note {
  font-family: var(--f-mono); font-size: 12px; color: var(--muted);
  line-height: 1.6; margin: 14px 0 0; max-width: 72ch;
}
.cot-lecon {
  border-left: 3px solid var(--cobalt); padding: 2px 0 2px 18px;
  margin: 26px 0 0; max-width: 68ch;
}

@media (max-width: 640px) {
  /* Sur un ecran etroit, le viewBox se comprime. Le texte passe au grand
     corps : les noms et la fenetre de sept jours restent a l'ecran. */
  .cot-echelle, .cot-annee, .cot-nom, .cot-axe { font-size: 20px; }
}

/* ======================================================================
   FORMULAIRE
   ----------------------------------------------------------------------
   Il existe parce qu'un lien `mailto:` ne mene nulle part chez une part
   notable des visiteurs. Les champs sont larges et les etiquettes
   au-dessus : sur un formulaire technique, on relit ce qu'on a saisi.
   ====================================================================== */
.formulaire { max-width: 620px; }
.form-etat { margin-top: 16px; font-size: 15px; color: var(--muted); }
.form-etat:empty { display: none; }
.form-etat-erreur {
  color: var(--rust); border-left: 3px solid var(--rust); padding-left: 14px;
}
.champ { margin-bottom: 22px; }
.champ label {
  display: block; font-weight: 600; font-size: 15px; margin-bottom: 4px;
}
.champ-oblig {
  font-family: var(--f-mono); font-size: 11px; font-weight: 400;
  letter-spacing: .06em; color: var(--muted);
}
.champ-indice {
  display: block; font-size: 14px; color: var(--muted); margin-bottom: 9px;
  line-height: 1.45;
}
.champ input, .champ textarea, .champ select {
  width: 100%; font-family: var(--f-body); font-size: 16px;
  color: var(--ink); background: var(--bg);
  border: 1px solid var(--line-strong); border-radius: 5px;
  padding: 11px 13px; transition: border-color .18s;
}
.champ textarea { resize: vertical; line-height: 1.5; }
.champ input:focus, .champ textarea:focus, .champ select:focus {
  border-color: var(--ink);
  outline: 2px solid var(--ink); outline-offset: 2px;
}
.champ input[type="file"] {
  padding: 10px; font-family: var(--f-mono); font-size: 14px;
  background: var(--paper);
}

/* PIEGE A ROBOTS. Invisible a l'oeil et retire du parcours au clavier :
   un visiteur ne peut ni le voir ni l'atteindre, un automate le remplit,
   et l'envoi est jete. Pas `display:none`, que certains robots
   reconnaissent. */
.piege {
  position: absolute; left: -9999px; width: 1px; height: 1px;
  overflow: hidden;
}

/* Dans le pied, la signature precede le descriptif : l'une est la
   marque, l'autre dit le metier. */
.pied-signature {
  font-family: var(--f-mono); font-size: 11px; letter-spacing: .18em;
  color: var(--muted); margin-bottom: 6px;
}
.nav-liens { display: flex; gap: 24px; flex-wrap: wrap; margin-left: auto; }
.nav-liens a {
  font-size: 17px; font-weight: 600; text-decoration: none;
  color: var(--muted);
  padding: 4px 0; border-bottom: 1px solid transparent;
}
.nav-liens a:hover { color: var(--ink); }
/* L'onglet Contact n'ouvre pas une page : il ouvre une messagerie. Le
   dire visuellement evite la surprise - un onglet de navigation qui
   lance un logiciel exterieur merite d'etre signale. */
.nav-liens a.nav-contact { color: var(--ink); }
.nav-liens a.nav-contact::after {
  content: ""; display: inline-block; width: 5px; height: 5px;
  margin-left: 7px; vertical-align: 2px;
  border-top: 1.5px solid var(--cobalt);
  border-right: 1.5px solid var(--cobalt);
  transform: rotate(45deg);
}
.nav-liens a.nav-contact:hover { border-bottom-color: var(--cobalt); }
.nav-liens a[aria-current="page"] {
  color: var(--ink); border-bottom-color: var(--ink);
}
.langues { display: flex; gap: 0; border: 1px solid var(--line);
           border-radius: 4px; overflow: hidden; }
.langues a {
  font-family: var(--f-display); font-weight: 700; font-size: 11px; letter-spacing: .025em;
  text-transform: uppercase; text-decoration: none; color: var(--muted);
  padding: 5px 10px;
}
.langues a[aria-current="true"] { background: var(--ink); color: var(--bg); }

/* ---------- Titrage ---------- */
.surtitre {
  font-family: var(--f-display); font-weight: 700; font-size: 11px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 14px;
}
.chapeau {
  font-size: 20px; line-height: 1.5; color: var(--muted);
  max-width: 62ch; margin-top: 20px;
}
.mesure { max-width: 68ch; }
/* « En detail » : natif, sans script. A l'impression, tout est ouvert : un
   document imprime ne peut pas cacher un seuil. */
.detail { margin-top: 12px; font-size: 16px; }
.detail summary { cursor: pointer; font-weight: 600; color: var(--ink); }
.detail p, .detail .citation { margin-top: 10px; margin-bottom: 0; }
.detail > p { max-width: 68ch; }
.bande-nuit .detail, .hero .detail { color: var(--nuit-muet); }
.bande-nuit .detail summary, .hero .detail summary { color: var(--nuit-fort); }
@media print {
  .detail::details-content { content-visibility: visible; block-size: auto; }
  /* Une section que le defilement n'a pas encore revelee s'imprimait
     invisible. */
  .js [data-reveler] {
    opacity: 1 !important; transform: none !important;
    transition: none !important;
  }
}
/* Les renvois : un lien par bloc deplace, l'un sous l'autre. */
.renvois { display: grid; gap: 10px; margin-top: 26px; }
.bande-nuit .renvois a { color: var(--nuit-fort); }

/* ---------- Boutons ----------
   Encre, pas cobalt. Voir le parti pris en tete de module : un bouton
   cobalt serait du cobalt qui ne mesure rien. */
.bouton {
  display: inline-block; font-size: 17px; font-weight: 600;
  text-decoration: none; padding: 10px 20px; border-radius: 6px;
  border: 1px solid var(--ink); background: var(--ink); color: var(--bg);
}
.bouton:hover { background: var(--muted); border-color: var(--muted); }
.bouton-creux { background: transparent; color: var(--ink); }
.bouton-creux:hover { background: var(--paper); color: var(--ink);
                      border-color: var(--ink); }
.boutons { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 30px; }

/* ---------- Cartes ----------
   Aucune ombre : un filet de 1px et du blanc suffisent. Rayon 6px, pas 16 -
   au-dela la page glisse vers le SaaS aimable, et nous vendons une mesure. */
.grille { display: grid; gap: 18px; }
.grille-2 { grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); }
.grille-3 { grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }
.grille-4 { grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); }
.carte {
  background: var(--bg); border: 1px solid var(--line);
  border-radius: 6px; padding: 22px 24px;
}
.carte h3 { margin-bottom: 10px; }
.carte p { font-size: 15.5px; color: var(--muted); }
/* Carte de profil : le lien se cale en bas, pour que les quatre liens
   d'une rangee s'alignent quelle que soit la longueur du texte. */
.carte-profil { display: flex; flex-direction: column; }
.carte-profil p { flex: 1; }
.lien-fleche {
  display: inline-block; margin-top: 16px; font-size: 15px;
  font-weight: 500; text-underline-offset: 3px;
}
/* La fleche est du TEXTE, pas une icone : elle dit ou mene le lien. */
.lien-fleche::after { content: " \\2192"; }
.carte-titre-mono {
  font-family: var(--f-display); font-weight: 700; font-size: 11px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 12px;
}

/* ---------- Statut : le seul endroit chromatique du site ---------- */
.statut { border-left: 3px solid var(--line); padding-left: 18px; }
.statut-determine { border-left-color: var(--cobalt); }
.statut-mal { border-left-color: var(--amber); }
.statut-domaine { border-left-color: var(--rust); }
.statut-ok { border-left-color: var(--green); }
/* Un filet qui SEPARE, sans etat : gris, jamais une couleur d'etat. */
.statut-neutre { border-left-color: var(--line-strong); }

.pastille {
  display: inline-block; padding: 3px 10px; border-radius: 999px;
  font-family: var(--f-mono); font-size: 11px; letter-spacing: 0.04em;
  white-space: nowrap;
}
.pastille-determine { background: var(--cobalt-soft); color: var(--cobalt); }
.pastille-mal { background: var(--amber-soft); color: var(--amber); }
.pastille-domaine { background: var(--rust-soft); color: var(--rust); }
/* Un compte de determinations n'est pas un verdict : contour creux, neutre. */
.pastille-neutre { border: 1px solid currentColor; color: var(--muted); }
.bande-nuit .pastille-neutre { color: var(--nuit-muet); }
.pastille-ok { background: var(--green-soft); color: var(--green); }

/* ---------- La figure qui porte la these ----------
   Un trait fin contre une bande large, a la meme echelle. C'est la seule
   chose que le visiteur doit comprendre avant de lire une ligne. */
.regle-legende {
  font-family: var(--f-mono); font-size: 11px; color: var(--muted);
  margin-top: 14px; letter-spacing: 0.02em;
}

/* ---------- Citation du code ---------- */
.citation {
  border-left: 2px solid var(--line-strong); padding: 2px 0 2px 20px;
  margin: 0; font-size: 17px; color: var(--ink);
}
.citation footer {
  font-family: var(--f-mono); font-size: 11.5px; color: var(--muted);
  margin-top: 10px; letter-spacing: 0.02em;
}

/* ---------- Encart ---------- */
.encart {
  background: var(--paper); border: 1px solid var(--line);
  border-radius: 6px; padding: 24px 26px;
}
.encart .mono { font-size: 14px; }

/* ---------- Tableau ---------- */
.tableau { width: 100%; border-collapse: collapse; font-size: 15px; }
.tableau th {
  font-family: var(--f-display); font-weight: 700; font-size: 10.5px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--muted);
  text-align: left; padding: 0 14px 9px 0;
  border-bottom: 1px solid var(--line-strong);
}
.tableau td {
  padding: 11px 14px 11px 0; border-bottom: 1px solid var(--line);
  vertical-align: top;
}
.tableau td.num {
  font-family: var(--f-mono); font-variant-numeric: tabular-nums;
  text-align: right; white-space: nowrap;
}
/* La grille des tarifs : sur un ecran etroit, elle defile au lieu d'ecraser
   la colonne du contenu. Le papier, lui, ne defile pas. */
.tableau-tarifs td:last-child { white-space: nowrap; }
.tableau-tarifs .num { text-align: right; padding-right: 28px; }
@media screen { .tableau-tarifs { min-width: 640px; } }
.defilant { overflow-x: auto; }

/* ---------- Liste de faits ---------- */
.faits { list-style: none; padding: 0; margin: 0; }
.faits li {
  padding: 13px 0; border-top: 1px solid var(--line); font-size: 16px;
}
.faits li:last-child { border-bottom: 1px solid var(--line); }
.faits b { font-weight: 600; }

/* ---------- L'offre, en fin d'accueil ----------
   Le texte a gauche, l'apercu du rapport a droite. L'apercu est un
   dessin : sa legende le dit, sous lui. */
.offre {
  display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr);
  gap: 56px; align-items: center;
}
.offre-apercu { margin: 0; max-width: 330px; justify-self: end; width: 100%; }
.offre-apercu figcaption {
  font-size: 13px; color: var(--muted); margin-top: 10px;
}

/* L'apercu du rapport. Memes jetons que le rapport imprime : cobalt pour
   le determine, ambre et rouille pour les bandes, vert pour le verdict. */
.ape-page { fill: var(--bg); stroke: var(--line-strong); stroke-width: 1; }
.ape-marque {
  font-family: var(--f-display); font-size: 13px; font-weight: 700;
  letter-spacing: .04em; fill: var(--ink);
}
.ape-lot { font-family: var(--f-mono); font-size: 11px; fill: var(--muted); }
.ape-filet { stroke: var(--line); stroke-width: 1; }
.ape-titre {
  font-family: var(--f-display); font-size: 20px; font-weight: 600;
  fill: var(--ink);
}
.ape-verdict { fill: var(--green-soft); stroke: none; }
.ape-verdict-filet { stroke: var(--green); stroke-width: 3; }
.ape-statut {
  font-family: var(--f-body); font-size: 13px; font-weight: 700;
  fill: var(--ink);
}
.ape-estampille {
  font-family: var(--f-body); font-size: 11px; font-weight: 700;
  fill: var(--muted);
}
.ape-verdict-texte {
  font-family: var(--f-body); font-size: 13px; font-weight: 600;
  fill: var(--green);
}
.ape-etat-alerte .ape-verdict { fill: var(--amber-soft); }
.ape-etat-alerte .ape-verdict-filet { stroke: var(--amber); }
.ape-etat-alerte .ape-verdict-texte { fill: var(--amber); }
.ape-ligne { fill: var(--line); }

/* ---------- Pied ---------- */
.pied { border-top: 1px solid var(--line); background: var(--paper); }
.pied-interieur {
  display: flex; justify-content: space-between; gap: 48px 64px;
  flex-wrap: wrap; padding: 56px 0 44px; font-size: 17px;
  color: var(--muted);
}
.pied a { color: var(--muted); }
.pied-bloc h4 {
  font-family: var(--f-display); font-weight: 700; font-size: 13px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--muted); margin-bottom: 16px;
}
.pied-bloc ul { list-style: none; padding: 0; margin: 0; }
.pied-bloc li { margin-bottom: 10px; }
/* LA SEULE EXCEPTION AU TEXTE A GAUCHE, demandee explicitement : la
   mention de portee se centre sous les trois blocs du pied, qu'elle
   coiffe tous. Le test des interdits la tolere ICI et nulle part
   ailleurs. */
.pied-mention {
  border-top: 1px solid var(--line); padding: 26px 0 44px;
  margin: 0 auto; max-width: 82ch; font-size: 15.5px; line-height: 1.6;
  color: var(--muted); text-align: center;
}

@media (max-width: 720px) {
  body { font-size: 16px; }
  h1 { font-size: 40px; }
  h2 { font-size: 32px; }
  h3 { font-size: 18px; }
  .section { padding: 52px 0; }
  .chapeau { font-size: 18px; }
  .regle-ligne { grid-template-columns: 112px 1fr; }
  .regle-valeur { grid-column: 1 / -1; text-align: left; }
  .nav-liens { gap: 16px; }
  .offre { grid-template-columns: 1fr; gap: 34px; }
  .offre-apercu { justify-self: start; max-width: 280px; }
}


/* ======================================================================
   SECTIONS SOMBRES
   ----------------------------------------------------------------------
   Le site n'avait que du blanc et du blanc lave : tout y pesait pareil.
   L'encre sert aux sections qui MONTRENT - le hero, la console - et le
   blanc a celles qui expliquent. Les jetons sont repris de la barre
   laterale de l'interface, pour que les deux surfaces se ressemblent.
   ====================================================================== */
.bande-nuit {
  background: var(--nuit); color: var(--nuit-texte);
  border-top: 1px solid var(--bord-nuit);
  border-bottom: 1px solid var(--bord-nuit);
}
.bande-nuit h1, .bande-nuit h2, .bande-nuit h3 { color: var(--nuit-fort); }
.bande-nuit .chapeau { color: var(--nuit-muet); }
.bande-nuit .surtitre { color: var(--nuit-muet); }
.bande-nuit a { color: var(--cobalt-clair); }
.bande-nuit .statut, .bande-nuit .chapeau { color: var(--nuit-muet); }
.bande-nuit .faits li, .bande-nuit .tableau td, .bande-nuit .tableau th {
  border-color: var(--nuit-filet);
}
.bande-nuit .tableau th { color: var(--nuit-muet); }
/* La couture entre deux sections sombres : sans elle, le hero et la
   console ne font qu'un seul pave. */
.hero + .bande-nuit { border-top: 3px solid var(--cobalt-clair); }
/* L'en-tete des pages interieures. */
.bande-entete { background: var(--cobalt-soft); }

/* ======================================================================
   HERO
   ----------------------------------------------------------------------
   Pas de photographie. Les banques d'images libres n'ont rien d'utilisable
   sur la black mass, et une photo de batterie generique est ce que tous
   les concurrents affichent : elle ne dit rien d'une competence.
   Le fond est donc une TRAME calculee - la grille d'un instrument - et la
   seule image de la page est la figure, qui sort du moteur.
   ====================================================================== */
.hero {
  position: relative; overflow: hidden;
  background: var(--nuit); color: var(--nuit-texte);
  padding: 92px 0 84px;
}
/* Pas de trame en fond. Elle reposait sur deux degrades, interdits par
   la charte, et le hero ne perd rien a l'austerite : une encre pleine et
   un titre de 78 pixels suffisent amplement. */
.hero > * { position: relative; }
.hero h1 {
  color: var(--nuit-fort); font-size: clamp(40px, 6.2vw, 64px); line-height: 1;
  letter-spacing: -0.02em; max-width: 17ch;
}
.hero .chapeau { color: var(--nuit-muet); max-width: 54ch; }
.hero .surtitre { color: var(--cobalt-clair); }

/* Le bandeau de preuve, sous le hero : trois chiffres du lot reel. */
.preuves {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 1px; background: var(--bord-nuit);
  border: 1px solid var(--bord-nuit); border-radius: 10px;
  overflow: hidden; margin-top: 46px;
}
.preuve { background: var(--nuit-claire); padding: 20px 22px; }
.preuve-val {
  font-family: var(--f-mono); font-size: 30px; font-weight: 500;
  color: var(--nuit-fort); font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
}
.preuve-cle {
  font-family: var(--f-display); font-weight: 700; font-size: 10px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--nuit-muet); margin-top: 8px;
  line-height: 1.5;
}

/* Le bouton plein du hero : l'encre de `.bouton` s'y confond avec la nuit. */
.hero .bouton:not(.bouton-creux) {
  background: var(--cobalt-clair); border-color: var(--cobalt-clair);
  color: var(--nuit);
}
.hero .bouton:not(.bouton-creux):hover {
  background: var(--nuit-fort); border-color: var(--nuit-fort);
}

/* Le bouton creux est dessine pour le blanc : pose sur l'encre du hero,
   il disparaissait purement et simplement. */
.bouton-nuit {
  color: var(--nuit-texte); border-color: var(--nuit-filet);
  background: transparent;
}
.bouton-nuit:hover {
  color: var(--nuit-fort); border-color: var(--cobalt-clair);
  background: var(--voile-survol);
}

/* L'appel vers la console. Elle est sous la ligne de flottaison : un
   visiteur qui ne defile pas ignorait purement et simplement qu'elle
   existe, alors que c'est la seule chose de la page qui DEMONTRE le
   produit. Le chevron descend doucement pour dire ou aller. */
.vers-console {
  display: inline-flex; align-items: center; gap: 9px;
  margin-top: 30px; text-decoration: none;
  font-family: var(--f-display); font-weight: 700; font-size: 12px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--nuit-muet);
  transition: color .2s;
}
.vers-console:hover { color: var(--nuit-fort); }
.vers-console::after {
  content: ""; width: 7px; height: 7px; flex: none;
  border-right: 1.5px solid currentColor;
  border-bottom: 1.5px solid currentColor;
  transform: rotate(45deg) translate(-1px, -1px);
  animation: descend 1.9s ease-in-out infinite;
}
@keyframes descend {
  0%, 100% { transform: rotate(45deg) translate(-1px, -1px); }
  50%      { transform: rotate(45deg) translate(2px, 2px); }
}

/* ======================================================================
   MOUVEMENT
   ----------------------------------------------------------------------
   Trois usages, et rien d'autre : reveler, compter, repondre. Tout est
   suspendu sous prefers-reduced-motion - la page s'affiche alors
   complete et immediate, et la console reste utilisable.
   ====================================================================== */
/* Le masquage est conditionne a `.js`, pose par un script en tete de
   document. Sans cette precaution, une erreur de script, un navigateur
   sans JavaScript ou un bloqueur laissaient une page VIDE : le contenu
   etait a opacite nulle et plus rien ne venait le reveler. Un site qui
   vend la prudence ne peut pas disparaitre en silence. */
/* ======================================================================
   L'ENTREE DU HERO
   ----------------------------------------------------------------------
   La revelation au defilement ne suffisait pas, et la mesure le disait :
   sur sept sections a reveler, CINQ sont deja dans la fenetre a
   l'ouverture. Elles se revelent donc avant que l'oeil arrive, et le
   premier ecran - le seul que beaucoup de visiteurs verront - ne bougeait
   pas d'un pixel.
   L'entree se declenche donc au CHARGEMENT, pas au defilement, et elle
   est echelonnee : le surtitre, le titre, le chapeau, les boutons, puis
   le bandeau de preuve.

   AUCUN `opacity: 0` AU REPOS. C'est la faute deja commise une fois sur
   les revelations, refaite ici sous une autre forme : poser l'invisible
   comme etat de repos et compter sur une animation pour le lever, c'est
   accepter que le hero reste vide si l'animation ne part pas. Elle n'est
   pas partie, et le premier ecran du site etait noir.

   L'etat de repos est donc le CONTENU VISIBLE. L'animation part de
   l'invisible et y revient par `backwards` pendant son seul delai. Si
   elle ne tourne pas, on voit la page ; c'est tout.
   ====================================================================== */
@keyframes monte {
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: none; }
}
.js .hero .surtitre,
.js .hero h1,
.js .hero .chapeau,
.js .hero .boutons,
.js .hero .preuves {
  animation: monte .72s cubic-bezier(.16, .84, .44, 1) backwards;
}
.js .hero .surtitre { animation-delay: .04s; }
.js .hero h1        { animation-delay: .12s; }
.js .hero .chapeau  { animation-delay: .26s; }
.js .hero .boutons  { animation-delay: .38s; }
.js .hero .preuves  { animation-delay: .48s; }

/* Le `.js` n'est PAS decoratif : sans lui, le contenu reste a opacite
   nulle quand le script ne tourne pas, et la page est vide. Il a deja
   saute une fois, en inserant le bloc ci-dessus. */
.js [data-reveler] {
  opacity: 0; transform: translateY(16px);
  transition: opacity .62s cubic-bezier(.16,.84,.44,1),
              transform .62s cubic-bezier(.16,.84,.44,1);
  will-change: opacity, transform;
}
.js [data-reveler].vu { opacity: 1; transform: none; }

@media (prefers-reduced-motion: reduce) {
  .js [data-reveler] { opacity: 1; transform: none; transition: none; }
  /* L'entree du hero est une ANIMATION, pas une transition : la couper
     sans rendre l'opacite laisserait le premier ecran vide. */
  .js .hero .surtitre, .js .hero h1, .js .hero .chapeau,
  .js .hero .boutons, .js .hero .preuves { opacity: 1; }
  * { animation: none !important; transition: none !important; }
}

/* ======================================================================
   CONSOLE D'IDENTIFIABILITE
   ----------------------------------------------------------------------
   Le visiteur coche les elements que son bulletin dose et lit, en direct,
   ce que ce bulletin determinerait. Les reponses sortent du moteur,
   pre-calculees a la construction : voir site/demo.py.
   ====================================================================== */
.console { margin-top: 38px; }
/* Le corps de la console ne disparait que si le script a DECLARE qu'il
   ne pouvait pas l'alimenter. Sans script du tout, le visiteur voit les
   douze phases et la selection de depart : il perd l'interaction, pas
   l'information. */
.console-indisponible .console-corps { display: none; }
.console-secours {
  display: none; color: var(--nuit-muet); font-size: 15px;
}
.console-indisponible .console-secours { display: block; }

/* Les COMMANDES et les MESURES n'ont aucun sens sans le script : les
   boutons ne repondraient pas, et les compteurs afficheraient quatre
   zeros, c'est-a-dire quatre chiffres faux. Elles n'apparaissent donc
   que si le script a annonce sa presence. La liste des douze phases,
   elle, reste : c'est de l'information, pas de l'interaction. */
.console-elements, .console-actions,
.console-mesures, .jauge-piste { display: none; }
.js .console-elements, .js .console-actions { display: flex; }
.js .console-mesures { display: grid; }
.js .jauge-piste { display: block; }

.console-elements {
  display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 26px;
}
.el {
  font-family: var(--f-mono); font-size: 15px; font-weight: 500;
  padding: 9px 15px; border-radius: 8px; cursor: pointer;
  background: transparent; color: var(--nuit-muet);
  border: 1px solid var(--bord-nuit);
  transition: background .18s, color .18s, border-color .18s;
}
.el:hover { color: var(--nuit-fort); border-color: var(--nuit-filet); }
.el[aria-pressed="true"] {
  background: var(--cobalt); border-color: var(--cobalt);
  color: var(--nuit-fort);
}
.el:focus-visible { outline: 2px solid var(--cobalt-clair); outline-offset: 3px; }
.el-note {
  font-family: var(--f-display); font-weight: 700; font-size: 10px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--nuit-muet);
  margin-bottom: 10px;
}

.console-actions { display: flex; gap: 10px; margin-bottom: 30px; }
.console-actions button {
  font-family: var(--f-display); font-weight: 700; font-size: 11px; letter-spacing: .025em;
  text-transform: uppercase; cursor: pointer; padding: 8px 14px;
  background: transparent; color: var(--nuit-muet);
  border: 1px solid var(--bord-nuit); border-radius: 7px;
  transition: color .18s, border-color .18s;
}
.console-actions button:hover {
  color: var(--nuit-fort); border-color: var(--nuit-filet);
}
.console-actions button:focus-visible {
  outline: 2px solid var(--cobalt-clair); outline-offset: 3px;
}

.console-mesures {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: 1px; background: var(--bord-nuit);
  border: 1px solid var(--bord-nuit); border-radius: 10px;
  overflow: hidden; margin-bottom: 26px;
}
/* NOMMEES `console-*`. Appelees `.mesure`, elles ecrasaient l'utilitaire
   de largeur de ligne du meme nom, deja present dans la charte : tous les
   titres qui s'en servaient sortaient en rectangle sombre illisible. Une
   classe ajoutee ne doit jamais s'appeler comme une classe existante. */
.console-mesure { background: var(--nuit-claire); padding: 16px 18px; }
.console-mesure-val {
  font-family: var(--f-mono); font-size: 27px; font-weight: 500;
  color: var(--nuit-fort);
  font-variant-numeric: tabular-nums; line-height: 1;
}
.console-mesure-cle {
  font-family: var(--f-display); font-weight: 700; font-size: 9.5px; letter-spacing: .025em;
  text-transform: uppercase; color: var(--nuit-muet);
  margin-top: 9px; line-height: 1.5;
}

.jauge-piste {
  height: 5px; border-radius: 3px; background: var(--bord-nuit);
  overflow: hidden; margin-bottom: 26px;
}
.jauge-part {
  height: 100%; background: var(--cobalt); border-radius: 3px;
  transition: width .45s cubic-bezier(.16,.84,.44,1);
}

.phases {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(168px, 1fr));
  gap: 8px;
}
.phase {
  border: 1px solid var(--bord-nuit); border-radius: 9px;
  padding: 12px 13px; background: var(--nuit-claire);
  transition: border-color .25s, background .25s;
}
/* Une phase DETERMINEE passe au cobalt - la couleur qui, dans tout le
   produit, veut dire exactement cela. La console ne cree pas son propre
   vocabulaire de couleur. */
/* Un FILET epais a gauche, pas une ombre portee : la charte les
   interdit, et un filet dit la meme chose plus sechement. */
.phase-ferme {
  border-color: var(--cobalt); background: var(--cobalt-fonce);
  border-left-width: 3px;
}
.phase-nom {
  font-size: 13.5px; font-weight: 600; color: var(--nuit-texte);
  line-height: 1.25;
}
.phase-ferme .phase-nom { color: var(--nuit-fort); }
.phase-formule {
  font-family: var(--f-mono); font-size: 10px;
  color: var(--nuit-muet); margin-top: 5px; word-break: break-all;
}
.phase-etat {
  font-family: var(--f-display); font-weight: 700; font-size: 9px; letter-spacing: .025em;
  text-transform: uppercase; margin-top: 9px;
  color: var(--nuit-muet);
}
.phase-ferme .phase-etat { color: var(--cobalt-clair); }
.phase-etat::after { content: attr(data-ouvert); }
.phase-ferme .phase-etat::after { content: attr(data-ferme); }

.verdict-console {
  margin-top: 26px; padding: 16px 20px; border-radius: 9px;
  border-left: 3px solid var(--line-strong); background: var(--paper);
  font-size: 15.5px; line-height: 1.55; color: var(--ink);
}
/* La couleur SUIT le resultat, sur le fond clair de son etat : posees sur
   la nuit, les couleurs d'etat tombent sous 3:1. Le vert est
   DEFINI, meme si aucune des 2 047 combinaisons ne l'atteint : toutes les
   phases determinees, lu sur les cartes elles-memes. */
.verdict-console[data-etat="rien"] {
  border-left-color: var(--rust); background: var(--rust-soft);
}
.verdict-console[data-etat="partiel"], .verdict-console[data-etat="large"] {
  border-left-color: var(--amber); background: var(--amber-soft);
}
.console:not(:has(.phase:not(.phase-ferme))) .verdict-console[data-etat] {
  border-left-color: var(--green); background: var(--green-soft);
}

/* ======================================================================
   CARTES, AU SURVOL
   ====================================================================== */
/* Au survol, la carte se leve d'un cheveu et son filet se fonce. Pas
   d'ombre portee : la charte l'interdit. */
.carte { transition: transform .22s, border-color .22s; }
.carte:hover { transform: translateY(-2px); border-color: var(--line-strong); }

/* ======================================================================
   NAVIGATION COLLANTE
   ----------------------------------------------------------------------
   Les proprietes collantes sont posees sur la regle `.nav` D'ORIGINE, plus
   haut, et non dans une seconde regle du meme nom : deux declarations de
   fond sur un meme selecteur simple sont le debut d'une derive, et un
   test les interdit desormais.
   ====================================================================== */
.nav-compacte { border-bottom-color: var(--line-strong); }
.nav-compacte .nav-interieur { min-height: 54px; }
.nav-interieur { transition: min-height .25s; }

@media (max-width: 640px) {
  .hero { padding: 62px 0 56px; }
  .phases { grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); }
}

/* ======================================================================
   ECRANS ETROITS
   ----------------------------------------------------------------------
   DEFAUT MESURE, puis corrige. En dessous d'environ 420 pixels, la
   barre de navigation debordait : « Prix et sources » etait coupe, et
   comme elle elargissait le corps de page, les TITRES ET LE TEXTE de
   toutes les pages l'etaient aussi. Un iPhone SE fait 375 pixels.

   La cause tient a la facon dont une boite flexible imbriquee se
   dimensionne : `.nav-liens` est elle-meme en `flex-wrap`, et elle se
   posait a sa largeur de contenu plutot qu'a celle de son conteneur.
   Baisser la taille de police, resserrer les ecarts, poser
   `width: 100%`, `min-width: 0` ou `margin-left: 0` - rien n'y faisait,
   chaque variante a ete essayee et photographiee.

   LA GRILLE, ELLE, EST CONTRAINTE PAR CONSTRUCTION. Deux colonnes en
   `1fr` ne peuvent pas depasser leur conteneur, quel que soit le
   contenu. C'est une garantie de la mise en page, pas un reglage a
   ajuster au jugé.

   Le seuil est a 480 pixels : la navigation en ligne tient jusqu'a 420,
   et cette marge evite de jouer sur le fil.
   ====================================================================== */
@media (max-width: 480px) {
  .enveloppe { padding: 0 18px; }

  .nav-interieur { gap: 14px; min-height: 58px; }
  .nav-liens {
    display: grid; grid-template-columns: 1fr 1fr;
    gap: 9px 14px; margin-left: 0; width: 100%;
  }
  .nav-liens a { font-size: 14px; }

  /* Le selecteur de langue passe a la ligne avec le reste plutot que
     de disputer sa place a la grille. */
  .langues { margin-left: 0; }

  /* Un titre de hero cale sur 19ch devient illisible sur 340 pixels
     utiles : on lui rend sa pleine largeur. */
  h1 { font-size: 40px; }
  .section { padding: 48px 0; }
}

/* ======================================================================
   IMPRESSION
   ----------------------------------------------------------------------
   Un navigateur n'imprime pas les fonds. Les sections sombres repassent
   donc en encre sur blanc, jeton par jeton : un texte clair sortirait
   blanc sur blanc.
   ====================================================================== */
@media print {
  .hero, .bande-nuit {
    --nuit: var(--bg); --nuit-claire: var(--bg); --cobalt-fonce: var(--bg);
    --nuit-texte: var(--ink); --nuit-fort: var(--ink);
    --nuit-muet: var(--muted); --nuit-faible: var(--muted);
    --nuit-filet: var(--line-strong); --bord-nuit: var(--line);
    --cobalt-clair: var(--cobalt);
  }
  .bouton, .el, .langues a {
    background: none !important; color: var(--ink) !important;
  }
  /* Une barre qui porte une MESURE s'imprime, meme sans les fonds. */
  .jauge-piste, .jauge-part {
    print-color-adjust: exact; -webkit-print-color-adjust: exact;
  }
  /* Le papier ne defile pas : le schema tient dans la largeur. */
  .procede { min-width: 0; }
  .graphe svg, .graphe figcaption { break-inside: avoid; }
}
"""


def feuille() -> str:
    """La feuille de style complete du site."""
    return racine() + "\n" + CORPS
