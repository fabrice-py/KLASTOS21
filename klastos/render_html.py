"""
KLASTOS21 - Rendu HTML du rapport, pensé pour l'impression.

Pourquoi un rendu dédié
-----------------------
Le Markdown suffit à un relecteur technique. Il ne suffit pas à un négociant
qui décide d'engager 80 000 € sur une cargaison : un tableau de chiffres ne
montre pas qu'une grandeur ferme est un trait fin et qu'un domaine compatible
est une bande large. C'est précisément la distinction que KLASTOS21 vend.

D'où les BARRES D'INTERVALLE. Elles portent l'argument du produit mieux que
n'importe quelle phrase : on voit, d'un coup d'œil, ce qui est déterminé et
ce qui ne l'est pas.

Ce module ne calcule rien et ne décide rien. Il met en forme un `LotReport`
déjà assemblé.

Impression
----------
Le fichier s'ouvre dans un navigateur et s'imprime en PDF. Le format A4, les
sauts de page et les couleurs d'impression sont réglés en CSS. Volontairement
en thème clair uniquement : un rapport client sur fond sombre déconcerte, et
l'impression se fait toujours sur blanc.

Aucune dépendance : les polices web sont chargées depuis Google Fonts avec
une pile de repli système, et le fichier reste lisible hors ligne.
"""

from __future__ import annotations

import html as _html
import re as _re

from . import i18n, marque
from .conclusion import EN_TETE
from .report import (LIGNE_PAYABLE, SECTION_CONSEIL, SECTION_DIAGNOSTIC,
                     SECTION_DRX, SECTION_FERMES,
                     SECTION_MAL_DETERMINEES, SECTION_REDUIRE, SECTION_SCENARIO,
                     SECTION_SENSIBLES, SECTION_VALORISATION, TITRE_CONSEIL,
                     TITRE_DRX, TITRE_SCENARIO, LotReport, ReportRow,
                     ReportSection, COLONNES_PRIX, STATUT_OPPOSABLE,
                     blocs_de_conclusion, lignes_de_prix,
                     mentions_de_statut, suite_a_donner)

# Statuts tels que le client les lit. Les tables portent desormais une CLE
# i18n et non le texte : le libelle est resolu au rendu, dans la langue du
# document. Les classes CSS, elles, sont de la presentation et ne se
# traduisent pas.
STATUTS = {
    "ferme": ("rapport.statut.html_ferme", "st-ferme"),
    "ferme_large": ("rapport.statut.html_ferme_large", "st-large"),
    "ouvert": ("rapport.statut.html_ouvert", "st-ouvert"),
}

# Sections dont les valeurs sont des largeurs, pas des positions : la barre
# part alors de zéro et la légende change. Construit a partir du vocabulaire,
# plus bas, pour que les deux ne puissent pas diverger.

# Dans une section de largeurs, `status` ne dit plus si la grandeur est
# identifiable : il dit si la largeur est RÉDUCTIBLE. Le vocabulaire doit
# donc changer, sans quoi le document affiche « ferme » en regard d'une
# fourchette de 20 points — exactement l'inverse de ce qu'il faut lire.
#
#   status "ferme"  -> largeur d'origine analytique, donc réductible
#   status "ouvert" -> largeur d'origine structurale, donc irréductible
STATUTS_LARGEUR = {
    "ferme": ("rapport.statut.html_reductible", "st-ferme", "b-ferme"),
    "ferme_large": ("rapport.statut.html_reductible", "st-ferme", "b-ferme"),
    "ouvert": ("rapport.statut.html_irreductible", "st-ouvert", "b-irr"),
}

# La section de scénario rapporte elle aussi des largeurs, mais le statut y
# répond à une troisième question : le dosage déterminerait-il la grandeur ?
STATUTS_SCENARIO = {
    "ferme": ("rapport.statut.deviendrait_ferme", "st-ferme", "b-ferme"),
    "ferme_large": ("rapport.statut.deviendrait_ferme", "st-ferme", "b-ferme"),
    "ouvert": ("rapport.statut.resterait_ouverte", "st-ouvert", "b-irr"),
}

# La section de quantification structurale rapporte un resserrement DEJA
# acquis, pas un potentiel : le statut y repond a une quatrieme question.
STATUTS_DRX = {
    "ferme": ("rapport.statut.resserree", "st-ferme", "b-ferme"),
    "ferme_large": ("rapport.statut.resserree", "st-ferme", "b-ferme"),
    "ouvert": ("rapport.statut.inchangee", "st-ouvert", "b-irr"),
}

# La section de conseil rapporte un gain a venir, conditionne a une mesure
# que le client n'a pas encore commandee.
STATUTS_CONSEIL = {
    "ferme": ("rapport.statut.gain_pire_cas", "st-ferme", "b-ferme"),
    "ferme_large": ("rapport.statut.gain_pire_cas", "st-ferme", "b-ferme"),
    "ouvert": ("rapport.statut.sans_effet", "st-ouvert", "b-irr"),
}

#: Vocabulaire applique a chaque section de largeurs. Une section absente de
#: cette table est une section de positions, pas de largeurs.
# Indexe par CLE de section, jamais par titre : le titre est du texte
# affiche, donc traduit. Indexe par titre, cette table se vidait
# silencieusement des que le document changeait de langue.
VOCABULAIRE_LARGEUR = {
    SECTION_REDUIRE: STATUTS_LARGEUR,
    SECTION_SENSIBLES: STATUTS_LARGEUR,
    SECTION_SCENARIO: STATUTS_SCENARIO,
    SECTION_DRX: STATUTS_DRX,
    SECTION_CONSEIL: STATUTS_CONSEIL,
}

SECTIONS_LARGEUR = frozenset(VOCABULAIRE_LARGEUR)

CSS = """
/* Identité KLASTOS21. Thème clair uniquement : destiné à l'impression. */
:root {
  --bg: #FFFFFF;
  --paper: #F7F8FA;
  --ink: #13171E;
  --muted: #5A6472;
  --line: #DBE1E9;
  --line-strong: #BFC8D4;
  --accent: #1F45C8;
  --accent-soft: #E9EDFB;
  --amber: #8A5410;
  --amber-soft: #F8EFDF;
  --rust: #9D3A1C;
  --rust-soft: #F9E9E2;
  /* Vert de bouclage conforme. Il manquait, et son absence n'etait pas
     neutre : la tuile « ok » sortait en var(--accent), soit en COBALT - la
     couleur qui signifie « grandeur determinee » dans la charte. Elle
     portait donc deux sens sur le meme document, alors que l'ecran
     affichait bien du vert pour cet etat. */
  --green: #0E7A5F;
  --green-soft: #E6F4EF;
  /* ORANGE DE LA MARQUE. Il n'est PAS un statut : il habille le logotype
     et rien d'autre. Les quatre couleurs ci-dessus sont lues par le client
     comme des etats ; celle-ci ne veut dire que « KLASTOS21 ». Voir
     klastos/marque.py, et le test qui tient la separation. */
  --marque: #B4632B;
  /* Largeurs de colonnes. Les bornes de l'echelle en derivent, pour
     qu'elles graduent la piste et non le tableau entier. */
  --c-lab: 33%;
  --c-bar: 27%;
  /* TIMES NEW ROMAN pour tout le document. C'est la police des pieces
     contractuelles, et un rapport qui se discute en reunion gagne a en
     avoir l'allure. L'ecran, lui, reste en IBM Plex Sans : les deux
     supports partagent la PALETTE, qui porte le sens, et non la police,
     qui porte le registre. */
  --f-display: "Times New Roman", Times, Georgia, serif;
  --f-body: "Times New Roman", Times, Georgia, serif;
  /* Les COLONNES DE CHIFFRES restent en chasse fixe. Times New Roman n'a
     pas de chiffres tabulaires : un « 1 » y est plus etroit qu'un « 8 »,
     et les virgules decimales d'une colonne cessent de s'aligner. Sur un
     tableau de teneurs, cet alignement est ce qui permet de comparer deux
     lignes d'un coup d'oeil. */
  --f-mono: "IBM Plex Mono", ui-monospace, "SF Mono", Consolas, monospace;
}
* { box-sizing: border-box; }
html { background: var(--paper); }
body {
  margin: 0 auto; max-width: 196mm; padding: 14mm 12mm 18mm;
  background: var(--bg); color: var(--ink);
  font-family: var(--f-body); font-size: 11pt; line-height: 1.45;
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3 { font-family: var(--f-display); font-weight: 700; margin: 0; }
h1 { font-size: 20pt; letter-spacing: -0.02em; line-height: 1.1; }
h2 {
  font-size: 12pt; letter-spacing: -0.01em; margin: 0 0 6pt;
  padding-bottom: 4pt; border-bottom: 1.5pt solid var(--ink);
}
p { margin: 0; }
.mono { font-family: var(--f-mono); font-variant-numeric: tabular-nums; }

/* ---------- En-tête ---------- */
header { margin-bottom: 10mm; }
.marque {
  display: flex; align-items: center; gap: 3mm;
  font-family: var(--f-display); font-weight: 700; font-size: 13pt;
  letter-spacing: 0.02em;
}
.marque svg { display: block; flex: none; }
/* Le mot au-dessus de la signature, ALIGNES ENTRE EUX et non sous le
   cube : c'est la disposition du logo. */
.marque-texte { display: flex; flex-direction: column; gap: 1pt; }
.marque-nom { line-height: 1; }
.marque-signature {
  font-family: var(--f-mono); font-size: 5.5pt; font-weight: 400;
  letter-spacing: 0.2em; color: var(--muted);
}
/* Les deux chiffres passent à l'ORANGE DE LA MARQUE, et non plus à
   var(--accent). Le cobalt signifie « grandeur déterminée » dans ce
   document : porté aussi par le logotype, il disait deux choses à la fois.
   L'orange, lui, ne signifie que la marque — et c'est bien la couleur du
   logo. Voir klastos/marque.py. */
.marque-21 { color: var(--marque); }
.soustitre {
  font-family: var(--f-mono); font-size: 7.5pt; letter-spacing: 0.14em;
  text-transform: uppercase; color: var(--muted); margin-top: 4mm;
}
.titre-bloc {
  display: flex; justify-content: space-between; align-items: flex-end;
  gap: 10mm; margin-top: 7mm; padding-bottom: 4mm;
  border-bottom: 2pt solid var(--ink);
}
.meta {
  font-family: var(--f-mono); font-size: 8.5pt; color: var(--muted);
  text-align: right; white-space: nowrap;
}
.meta b { color: var(--ink); font-weight: 500; }

.banniere {
  margin: 6mm 0; padding: 4mm 5mm;
  background: var(--amber-soft); border-left: 3pt solid var(--amber);
  font-size: 9.5pt;
}
.banniere b { font-family: var(--f-display); }
.banniere-ok { background: var(--green-soft); border-left-color: var(--green); }
.epreuve { background: var(--rust-soft); border-left-color: var(--rust); }
.conclusion { margin: 4mm 0 5mm; break-inside: avoid; }
/* Le niveau le plus fort de la page, apres le titre du document. */
.conclusion h3 {
  font-size: 13.5pt; line-height: 1.15; letter-spacing: -0.01em;
  margin: 3.5mm 0 1.5mm; padding-top: 1.6mm; border-top: 1.5pt solid var(--ink);
}
.suite h3 { font-size: 9pt; margin: 2.5mm 0 1mm; }
.conclusion ul { font-size: 9pt; }
.grades { display: flex; flex-wrap: wrap; gap: 0 6mm; margin: 0 0 1.5mm; }
.grades span { font-family: var(--f-mono); font-size: 8.5pt; }
.grades i { font-style: normal; color: var(--muted); margin-right: 1.4mm; }
.grades-1 span { font-size: 12pt; font-weight: 500; }
.grades-n { font-size: 9pt; margin-bottom: 1mm; }
.suite { break-inside: avoid; }
.conclusion li { margin-bottom: .6mm; }
.prix-utilises { font-size: 8.5pt; }

/* ---------- Chiffre de tête ---------- */
.verdict {
  margin: 8mm 0; padding: 6mm 7mm;
  background: var(--accent-soft); border: 1pt solid var(--accent);
}
.verdict-k {
  font-family: var(--f-mono); font-size: 8pt; letter-spacing: 0.14em;
  text-transform: uppercase; color: var(--accent);
}
.verdict-v {
  font-family: var(--f-mono); font-size: 22pt; font-weight: 500;
  letter-spacing: -0.02em; color: var(--accent); margin-top: 2mm;
  font-variant-numeric: tabular-nums;
}
.verdict-n { font-size: 9pt; color: var(--muted); margin-top: 3mm; }

/* ---------- Tuiles de diagnostic ---------- */
/* Le cadre est volontairement plus fonce que les separateurs : une hairline
   en gris clair, posee au bord de la zone imprimable, disparait au tirage. */
.tuiles {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 1pt; background: var(--line-strong);
  border: 0.75pt solid var(--line-strong);
  margin-bottom: 8mm;
}
.tuile { background: var(--bg); padding: 4mm; }
.tuile-k {
  font-family: var(--f-mono); font-size: 7pt; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--muted);
}
.tuile-v {
  font-family: var(--f-mono); font-size: 13pt; font-weight: 500;
  margin-top: 1.5mm; font-variant-numeric: tabular-nums;
}
/* L'etat s'ecrit, avec une forme : la couleur seule ne se lit pas. */
.tuile-e { font-size: 8.5pt; margin-top: .8mm; }
.tuile.ok .tuile-e { color: var(--green); }
.tuile.alerte .tuile-e { color: var(--amber); }
.tuile.rejet .tuile-e { color: var(--rust); }
.tuile.neutre .tuile-e { color: var(--muted); }
.tuile.ok .tuile-v { color: var(--green); }
.tuile.alerte .tuile-v { color: var(--amber); }
.tuile.rejet .tuile-v { color: var(--rust); }
/* Tuile INFORMATIVE : elle ne porte aucun verdict. Sans elle, le bouclage
   apres conversion sur matiere seche sortait en VERT a cote d'un bouclage
   lu en ambre, et le lecteur prenait le vert pour la conclusion. */
.tuile.neutre .tuile-v { color: var(--ink); }

/* ---------- Sections ---------- */
section { margin-bottom: 9mm; }
.intro { font-size: 9.5pt; color: var(--muted); max-width: 110mm; }
.tete { margin-bottom: 3mm; }
.tete-barre { display: flex; justify-content: space-between; letter-spacing: .02em; }
.ident { display: grid; grid-template-columns: auto auto; gap: 0 3mm; text-align: left; }
tr.suite-t { display: none; }

table { width: 100%; border-collapse: collapse; font-size: 9.5pt; }
th {
  font-family: var(--f-mono); font-size: 7pt; font-weight: 500;
  letter-spacing: 0.1em; text-transform: uppercase; color: var(--muted);
  text-align: left; padding: 0 3mm 2mm 0; border-bottom: 1pt solid var(--line);
}
td { padding: 2.2mm 3mm 2.2mm 0; border-bottom: 0.5pt solid var(--line); vertical-align: middle; }
tr:last-child td { border-bottom: 0; }
.c-lab { width: var(--c-lab); }
.c-bar { width: var(--c-bar); }
.c-val { width: 20%; text-align: right; white-space: nowrap; }
/* La precision relative : « ± 10 % ». Elle repond a la seule question
   qu'un acheteur pose devant un tableau de teneurs, et elle se compare
   d'une ligne a l'autre sans calcul. */
.c-prec { width: 11%; text-align: right; white-space: nowrap; }
.c-st  { width: 9%;  text-align: right; white-space: nowrap; }
.prec {
  font-family: var(--f-mono); font-size: 8.5pt; color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.val {
  font-family: var(--f-mono); font-size: 9pt;
  font-variant-numeric: tabular-nums;
}
.st {
  font-family: var(--f-mono); font-size: 7pt; letter-spacing: 0.06em;
  text-transform: uppercase;
}
.st-ferme  { color: var(--accent); }
.st-large  { color: var(--accent); }
.st-ouvert { color: var(--rust); }

/* ---------- Barres d'intervalle ----------
   CE QUE LA BARRE DOIT DIRE, et ce qu'elle ne disait pas.
   L'acheteur n'a qu'une question : de combien ce chiffre peut-il bouger ?
   Donc la LARGEUR de l'intervalle, pas sa position.

   L'echelle est commune a la section - 0 a 50 % sur les teneurs - alors
   que les valeurs valent 2 a 5 %. La bande occupait donc 4 % de la piste,
   tassee a gauche, et l'intervalle d'une grandeur ferme - 0,66 point sur
   un axe de 50 - faisait moins d'un pixel. La barre ne disait rien de la
   fermete, qui est pourtant sa seule raison d'etre.

   Trois corrections. La piste est plus haute, donc une bande fine reste
   visible. Des reperes au quart, a la moitie et aux trois quarts rendent
   la position lisible sans lire l'echelle. Et toute bande recoit une
   largeur minimale : une grandeur ferme se lit alors comme un TRAIT NET,
   ce qui est exactement ce qu'elle est. */
.piste {
  position: relative; height: 11pt; background: var(--paper);
  border: 0.5pt solid var(--line-strong);
  /* Reperes au quart. Ils situent la valeur sans qu'on ait a lire les
     bornes de l'echelle sous le tableau. */
  background:
    linear-gradient(var(--line-strong), var(--line-strong)) 25% 0 / .5pt 100% no-repeat,
    linear-gradient(var(--line-strong), var(--line-strong)) 50% 0 / .5pt 100% no-repeat,
    linear-gradient(var(--line-strong), var(--line-strong)) 75% 0 / .5pt 100% no-repeat,
    var(--paper);
}
.bande {
  position: absolute; top: 1.5pt; bottom: 1.5pt;
  border-radius: 0.5pt;
}
/* Largeur avant dosage : un fantôme hachuré, sous la bande du « après ». */
.avant {
  position: absolute; left: 0; top: 0; bottom: 0;
  background: repeating-linear-gradient(
    -45deg, var(--line-strong) 0 1pt, transparent 1pt 3pt);
  border-right: 0.5pt solid var(--muted);
}
/* Une grandeur FERME est un trait net : largeur minimale genereuse, pour
   qu'elle se lise comme une certitude et non comme une bande ecrasee. */
.b-ferme  { background: var(--accent); min-width: 3pt; }
/* LA FORME DIT LA DETERMINATION : plein pour ferme, hachure pour mal
   determine, meme couleur. Se lit aussi en noir et blanc. */
.b-large  {
  background: repeating-linear-gradient(
    -45deg, var(--accent) 0 1.2pt, var(--bg) 1.2pt 2.8pt);
  border: 0.75pt solid var(--accent); min-width: 3pt;
}
/* Au-dela de l'echelle : la barre est pleine, et une fleche le dit. */
.deborde::after {
  content: "\203A"; position: absolute; right: 1pt; top: -3.5pt;
  font: 700 10pt var(--f-body); color: var(--ink); background: var(--bg);
  line-height: 1; padding: 0 1pt; top: 0;
}
/* Un DOMAINE COMPATIBLE est une bande pleine et translucide, pas un
   contour vide : « large et flou » doit se voir comme tel. Le contour
   seul se lisait comme une boite, donc comme une borne nette. */
.b-ouvert {
  background: var(--rust); opacity: 0.30;
  border: 0.5pt solid var(--rust); min-width: 3pt;
}
.b-irr    { background: var(--rust); min-width: 3pt; }
.echelle {
  display: flex; justify-content: space-between;
  font-family: var(--f-mono); font-size: 6.5pt; color: var(--muted);
}

.legende {
  display: flex; flex-wrap: wrap; gap: 5mm; margin-top: 4mm;
  font-family: var(--f-mono); font-size: 7pt; color: var(--muted);
}
.legende i {
  display: inline-block; width: 8pt; height: 6pt; margin-right: 1.5mm;
  vertical-align: -0.5pt;
}
.lg-ferme { background: var(--accent); }
.lg-large {
  background: repeating-linear-gradient(
    -45deg, var(--accent) 0 1.2pt, var(--bg) 1.2pt 2.8pt);
  border: 0.75pt solid var(--accent);
}
.lg-ouvert { background: var(--rust); opacity: 0.30;
             border: 0.5pt solid var(--rust); }
.lg-irr { background: var(--rust); }
.lg-avant {
  background: repeating-linear-gradient(
    -45deg, var(--line-strong) 0 1pt, transparent 1pt 3pt);
  border-right: 0.5pt solid var(--muted);
}

/* ---------- Notes, listes, annexes ---------- */
.note {
  font-size: 8.5pt; color: var(--muted); font-style: italic;
  max-width: 98mm;
  margin-top: 3mm; padding-left: 3mm; border-left: 1.5pt solid var(--line-strong);
}
ul { margin: 0; padding-left: 5mm; font-size: 9.5pt; }
li { margin-bottom: 1.5mm; }
.annexe { font-size: 8.5pt; }
.annexe li { color: var(--muted); }
.avert li { color: var(--amber); }

footer {
  margin-top: 10mm; padding-top: 4mm; border-top: 1pt solid var(--line);
  font-size: 8pt; color: var(--muted);
}

/* ---------- Impression ---------- */
/* NOS MARGES. Des qu'une page en declare, en haut ET en bas, Edge et Chrome
   retirent leur en-tete et leur pied - adresse du fichier, heure,
   pagination - y compris a l'impression manuelle. `__HAUT__` et `__PIED__`
   sont remplaces au rendu. */
@page {
  size: A4; margin: 14mm 12mm 16mm;
  @top-left { content: "__HAUT__"; font: bold 9pt "Times New Roman", serif; color: #9D3A1C; }
  @bottom-left { content: "__PIED__"; font: 7.5pt "Times New Roman", serif; color: #5A6472; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt "Times New Roman", serif; color: #5A6472; }
}
@media print {
  html, body { background: #FFF; }
  /* Le filet lateral de 0,75 pt n'est pas de la coquetterie : sans lui, les
     blocs encadres affleurent la zone imprimable et le navigateur rogne leur
     bordure droite. Le decalage est invisible, la bordure revient. */
  body { max-width: none; padding: 0 0.75pt; font-size: 9.5pt; }

  /* Les blocs courts restent d'un seul tenant. Les sections, elles, doivent
     pouvoir se couper : une section plus longue qu'une page, declaree
     insecable, est repoussee en entier et laisse une demi-page blanche. */
  .verdict, .tuiles, .banniere { break-inside: avoid; }
  tr, h2, .legende, .note, .intro { break-inside: avoid; }
  h2, h3, .intro, thead { break-after: avoid; }
  .legende { break-before: avoid; }
  table.entier { break-inside: avoid; }
  /* Trois lignes au moins de chaque cote d'une coupure. */
  tr.debut { break-after: avoid; }
  tr.fin { break-before: avoid; }
  /* LE TITRE « (suite) ». La ligne fait partie de l'en-tete, que le
     navigateur reprend sur chaque page ; sur la premiere, le bloc de titre,
     opaque, la recouvre. */
  .tete-suite { position: relative; z-index: 1; background: #FFF; padding-bottom: 6mm; margin-bottom: -6mm; break-after: avoid; }
  tr.suite-t { display: table-row; }
  tr.suite-t th {
    height: 6mm; padding: 0; vertical-align: top; border: 0;
    font: 700 12pt var(--f-display); letter-spacing: 0;
    text-transform: none; color: var(--ink);
  }
  section { margin-bottom: 6mm; }
  header { margin-bottom: 3mm; }
  .titre-bloc { margin-top: 0; padding-bottom: 2.5mm; }
  .soustitre { margin-top: 2.5mm; }
  .banniere { margin: 2mm 0; padding: 2.5mm 4mm; }
  .verdict { margin: 0 0 4mm; padding: 3mm 5mm; }
  .verdict-v { margin-top: 0; }
  .verdict-n { margin-top: .5mm; }
  .tuiles { margin-bottom: 4mm; }
  .tuile { padding: 2.5mm 4mm; }
  .conclusion { margin: 2mm 0 3mm; }
  .conclusion h3 { margin-top: 2.5mm; }
  thead { display: table-header-group; }   /* en-tetes repris apres un saut */
  a { color: inherit; text-decoration: none; }
}
"""


def _sans_commentaires(css: str) -> str:
    """
    La feuille de style, debarrassee de ses commentaires.

    POURQUOI. Les commentaires de `CSS` sont ecrits en francais et
    expliquent des choix de rendu : ils s'adressent a qui maintient le
    module, pas au destinataire du rapport. Ils partaient pourtant dans
    CHAQUE document livre, y compris les rapports anglais - ou le test de
    fuite de vocabulaire les a trouves, sur le mot « largeur ».

    Les retirer regle trois choses d'un coup : plus de francais dans un
    document anglais, un fichier plus leger, et un client qui ouvre la
    source ne lit pas nos notes de travail.

    La constante `CSS` garde ses commentaires : c'est elle que lisent les
    tests de charte et les relecteurs.
    """
    return _re.sub(r"/\*.*?\*/", "", css, flags=_re.S)


#: Ce qui part reellement dans le document livre. Calcule une fois.
CSS_LIVRE = _sans_commentaires(CSS)


def _css(rapport: LotReport, lg: str) -> str:
    """La feuille livree, marges de page comprises."""
    num = rapport.meta.get("numero", "")
    pied = "KLASTOS21" + (f" \u00b7 {num}" if num else "")
    e = rapport.estampille
    haut = i18n.t(f"rapport.{e}.page", lg) if e else ""
    return CSS_LIVRE.replace("__HAUT__", haut).replace("__PIED__", pied)


def _e(texte: object) -> str:
    """Échappe tout texte inséré dans le document."""
    return _html.escape(str(texte if texte is not None else ""))


# Paliers d'échelle. L'ancienne série - 5, 10, 25, 50, 75, 100 % - était
# trop lâche : un pic à 26 % passait à 50 %, et la section de scénario
# n'occupait que la MOITIE de sa piste. Toutes ses bandes s'en trouvaient
# comprimées d'autant.
#
# Ce que garantit une série, c'est le RAPPORT de deux paliers voisins :
# c'est lui qui borne la piste perdue dans le pire des cas. Celle-ci tient
# 3/4 PARTOUT, bas de l'échelle compris - c'est là que la précédente
# lâchait, un pic à 1,1 % passant encore à 2 %.
#
# Les paliers restent des nombres ronds, au dixième de pour-cent près : les
# repères au quart doivent rester estimables de tête, puisque seules les
# deux bornes sont écrites sous le tableau.
PALIERS = (0.010, 0.012, 0.015, 0.020, 0.025, 0.030, 0.040, 0.050,
           0.060, 0.080, 0.100, 0.120, 0.150, 0.200, 0.250, 0.300,
           0.400, 0.500, 0.600, 0.750, 1.000)


def _echelle(section: ReportSection) -> float:
    """
    Échelle commune à une section, pour que les barres soient comparables
    entre elles. Arrondie au palier supérieur, jamais nulle.

    `point` entre dans le calcul : dans la section de scénario il porte la
    largeur AVANT dosage, qui est dessinée en fantôme derrière la largeur
    après. Sans lui, l'échelle serait réglée sur les seules largeurs
    restantes et le « avant » sortirait de la piste.
    """
    hauts = [r.high for r in section.rows if r.has_bar and r.high is not None]
    hauts += [r.point for r in section.rows if r.has_bar and r.point is not None]
    if not hauts:
        return 1.0
    pic = max(hauts)
    for palier in PALIERS:
        if pic <= palier:
            return palier
    return 1.0


def _barre(ligne: ReportRow, echelle: float, vocabulaire: dict | None = None) -> str:
    if not ligne.has_bar:
        return ""
    if vocabulaire is not None:
        classe = vocabulaire.get(ligne.status, ("", "", "b-irr"))[2]
    else:
        classe = {"ferme": "b-ferme", "ferme_large": "b-large"}.get(
            ligne.status, "b-ouvert"
        )
    gauche = max(0.0, min(100.0, (ligne.low / echelle) * 100.0))
    largeur = max(0.0, min(100.0 - gauche,
                           ((ligne.high - ligne.low) / echelle) * 100.0))

    # Fantôme du « avant ». Sans lui, une grandeur que le dosage détermine
    # s'affiche en barre vide : le lecteur voit ce qui reste, jamais ce qui
    # a disparu, c'est-à-dire exactement le gain que la section annonce.
    fantome = ""
    if ligne.point is not None and ligne.point > ligne.high:
        av = max(0.0, min(100.0, (ligne.point / echelle) * 100.0))
        fantome = f'<span class="avant" style="width:{av:.2f}%"></span>'

    return (f'<div class="piste">{fantome}<span class="bande {classe}" '
            f'style="left:{gauche:.2f}%;width:{largeur:.2f}%"></span></div>')


#: Echelle COMMUNE des barres de precision : ± 40 %.
ECHELLE_PRECISION = 0.40


def _barre_precision(ligne: ReportRow) -> str:
    """
    Pour une grandeur ferme, la PRECISION et non la magnitude : sur une
    echelle de 0 a 60 %, P a 0,14 % et C a 54 % ne peuvent pas coexister.
    """
    if not ligne.has_bar or not ligne.point or ligne.point <= 0:
        return ""
    part = (ligne.high - ligne.low) / 2.0 / ligne.point / ECHELLE_PRECISION
    classe = "b-ferme" if ligne.status == "ferme" else "b-large"
    if part > 1.0:
        classe += " deborde"
    return (f'<div class="piste"><span class="bande {classe}" '
            f'style="left:0;width:{min(part, 1.0) * 100:.2f}%"></span></div>')


def _precision(ligne: ReportRow, lg: str) -> str:
    """
    La demi-largeur de l'intervalle, en pourcentage de la valeur centrale.

    POURQUOI CETTE COLONNE EXISTE. L'acheteur n'a qu'une question devant un
    tableau de teneurs : de combien ce chiffre peut-il bouger ? La reponse
    etait dans la colonne VALEUR - « 3,19 [2,86 - 3,52] % » - mais elle
    demandait un calcul mental, ligne par ligne, pour comparer deux
    elements.

    La barre ne la donnait pas davantage : l'echelle est commune a la
    section, 0 a 50 % sur les teneurs, et dix lignes sur quatorze valent
    moins de 5 %. Elles rendaient donc toutes la meme petite marque.

    « ± 10 % » se lit d'un coup d'oeil et se compare d'une ligne a l'autre.

    Rien n'est affiche quand la valeur centrale manque : un DOMAINE
    COMPATIBLE n'en a pas, et en inventer une - le milieu de la plage -
    serait exactement le representant arbitraire que ce rapport refuse de
    presenter comme une estimation.
    """
    if ligne.point is None or ligne.low is None or ligne.high is None:
        return ""
    if ligne.point <= 0:
        return ""
    relatif = (ligne.high - ligne.low) / 2.0 / ligne.point
    if relatif > 1.0:
        return i18n.t("rapport.doc.precision_large", lg)
    return f"± {relatif * 100:.0f} %"


#: En dessous, un tableau ne se coupe pas.
LIGNES_INSECABLES = 6


def _insecable(section: ReportSection) -> bool:
    return (len(section.rows) < LIGNES_INSECABLES
            or section.cle == SECTION_REDUIRE)


def _tableau(section: ReportSection, lg: str = i18n.DEFAUT) -> str:
    echelle = _echelle(section)
    avec_barres = any(r.has_bar for r in section.rows)
    # Par la CLE, jamais par le titre : le titre est traduit.
    vocabulaire = VOCABULAIRE_LARGEUR.get(section.cle)
    largeur = vocabulaire is not None

    prec = section.cle == SECTION_FERMES
    n = len(section.rows)
    cols = 3 + avec_barres + (not largeur and any(
        r.point is not None and r.low is not None for r in section.rows))
    entier = _insecable(section)
    suite = i18n.t("rapport.doc.suite", lg, titre=section.title)
    L: list[str] = ['<table class="entier">' if entier else "<table>",
                    "<thead>" + ("" if entier else
                     f'<tr class="suite-t" aria-hidden="true">'
                     f'<th colspan="{cols}">{_e(suite)}</th></tr>') + "<tr>",
                    f'<th class="c-lab">'
                    f'{_e(i18n.t("rapport.doc.col_grandeur", lg))}</th>']
    if avec_barres:
        entete = i18n.t("rapport.doc.col_incertitude" if prec
                        else "rapport.doc.col_largeur" if largeur
                        else "rapport.doc.col_domaine", lg)
        unite = i18n.t("rapport.doc.unite_points", lg) if largeur else "%"
        haut = (f"± {ECHELLE_PRECISION * 100:.0f} %" if prec
                else f"{echelle * 100:.0f} {unite}")
        # L'echelle est DANS la cellule d'en-tete de la piste : elle se lit
        # avant les barres, et son alignement ne depend d'aucun calcul.
        L.append(f'<th class="c-bar">{_e(entete)}'
                 f'<div class="echelle"><span>0</span>'
                 f'<span>{_e(haut)}</span></div></th>')
    # La colonne n'apparait que si la section porte de vraies VALEURS
    # CENTRALES. Deux cas l'excluent, et le second etait un piege.
    #
    # Une section de DOMAINES COMPATIBLES n'a pas de valeur centrale : une
    # colonne vide y suggererait qu'il manque quelque chose.
    #
    # Et dans les sections de LARGEUR - reduire, sensibles, scenario, drx,
    # conseil - le champ `point` ne porte PAS une valeur centrale mais la
    # largeur AVANT dosage, dessinee en fantome derriere la largeur apres.
    # La formule y rendait « ± 0 % », c'est-a-dire une precision parfaite,
    # sur des lignes qui mesurent une incertitude. Exactement l'inverse de
    # ce que le tableau dit.
    avec_precision = not largeur and any(
        r.point is not None and r.low is not None for r in section.rows)
    L.append(f'<th class="c-val">'
             f'{_e(i18n.t("rapport.doc.col_valeur", lg))}</th>')
    if avec_precision:
        L.append(f'<th class="c-prec">'
                 f'{_e(i18n.t("rapport.doc.col_precision", lg))}</th>')
    L += [f'<th class="c-st">{_e(i18n.t("rapport.doc.col_statut", lg))}</th>',
          "</tr></thead><tbody>"]

    for k, r in enumerate(section.rows):
        if largeur:
            cle_st, classe, _ = vocabulaire.get(r.status, ("", "", ""))
        else:
            cle_st, classe = STATUTS.get(r.status, ("", ""))
            if section.cle == SECTION_MAL_DETERMINEES:
                cle_st = "rapport.statut.mal_determinee"
        libelle = i18n.t(cle_st, lg) if cle_st else ""
        L.append('<tr class="debut">' if k < 2 else
                 '<tr class="fin">' if k >= n - 2 else "<tr>")
        L.append(f'<td class="c-lab">{_e(r.label)}</td>')
        if avec_barres:
            barre = (_barre_precision(r) if prec
                     else _barre(r, echelle, vocabulaire))
            L.append(f'<td class="c-bar">{barre}</td>')
        L.append(f'<td class="c-val val">{_e(r.value)}</td>')
        if avec_precision:
            L.append(f'<td class="c-prec prec">'
                     f'{_e(_precision(r, lg))}</td>')
        L.append(f'<td class="c-st"><span class="st {classe}">'
                 f'{_e(libelle)}</span></td>')
        L.append("</tr>")
    L.append("</tbody>")

    L.append("</table>")
    if avec_barres:
        statuts = {r.status for r in section.rows if r.has_bar}
        items = []
        if largeur:
            # La legende est DERIVEE du vocabulaire de la section : les deux
            # ne peuvent donc pas se contredire, ce qui est arrive.
            if any(r.point is not None and r.high is not None
                   and r.point > r.high for r in section.rows):
                items.append(
                    f'<span><i class="lg-avant"></i>'
                    f'{_e(i18n.t("rapport.legende.largeur_actuelle", lg))}'
                    f"</span>")
            vus: set[str] = set()
            for statut in ("ferme", "ferme_large", "ouvert"):
                if statut not in statuts or statut not in vocabulaire:
                    continue
                cle_lib, _, classe_barre = vocabulaire[statut]
                libelle = i18n.t(cle_lib, lg)
                if libelle in vus:
                    continue
                vus.add(libelle)
                pastille = "lg-" + classe_barre.removeprefix("b-")
                items.append(f'<span><i class="{pastille}"></i>'
                             f'{_e(libelle)}</span>')
        else:
            for statut, classe, cle_lib in (
                ("ferme", "lg-ferme", "rapport.legende.ferme"),
                ("ferme_large", "lg-large", "rapport.legende.mal_determine"),
                ("ouvert", "lg-ouvert", "rapport.legende.domaine"),
            ):
                if statut in statuts:
                    items.append(f'<span><i class="{classe}"></i>'
                                 f'{_e(i18n.t(cle_lib, lg))}</span>')
        if items:
            L.append(f'<div class="legende">{"".join(items)}</div>')
    return "".join(L)


#: Une forme par etat : l'etat se lit sans la couleur.
FORME_ETAT = {"ok": "\u25cf", "alerte": "\u25b2", "rejet": "\u25a0",
              "neutre": "\u25cb"}


def _tuiles(rapport: LotReport) -> str:
    """
    Bandeau de diagnostic, extrait de la première section.

    La gravité est lue dans `ReportRow.severity`, qui est une donnée produite
    par `build_report`. Elle n'est jamais devinée en cherchant un mot dans le
    message : le message d'un bouclage dégradé ne contient pas le mot
    « alerte », et un lot en alerte s'affichait en bleu comme conforme.
    """
    diag = rapport.section(SECTION_DIAGNOSTIC)
    if diag is None or not diag.rows:
        return ""
    # « neutre » existe pour les tuiles qui INFORMENT sans conclure. Le
    # repli sur "ok" est une supposition silencieuse : il peignait en vert
    # le bouclage apres conversion, que le lecteur prenait alors pour le
    # verdict alors que celui-ci porte sur le bulletin tel que lu.
    autorisees = {"ok", "alerte", "rejet", "neutre"}
    lg = i18n.langue_valide(rapport.langue)
    colonnes = max(1, min(4, len(diag.rows)))
    L = [f'<div class="tuiles" style="grid-template-columns:'
         f'repeat({colonnes},1fr)">']
    for r in diag.rows:
        classe = r.severity if r.severity in autorisees else "ok"
        L.append(
            f'<div class="tuile {classe}">'
            f'<div class="tuile-k">{_e(r.label)}</div>'
            f'<div class="tuile-v">{_e(r.value)}</div>'
            f'<div class="tuile-e">{FORME_ETAT[classe]} '
            f'{_e(i18n.t(f"rapport.etat.{classe}", lg))}</div></div>'
        )
    L.append("</div>")
    return "".join(L)


def _verdict(rapport: LotReport) -> str:
    """Le prix maximal à payer, en tête : c'est ce que le lecteur cherche."""
    lg = i18n.langue_valide(rapport.langue)
    val = rapport.section(SECTION_VALORISATION)
    if val is None:
        return (
            '<div class="verdict"><div class="verdict-k">'
            f'{_e(i18n.t("rapport.section.valorisation", lg))}</div>'
            '<div class="verdict-v" style="font-size:13pt">'
            f'{_e(i18n.t("rapport.verdict.non_calculee", lg))}</div>'
            '<div class="verdict-n">'
            f'{_e(i18n.t("rapport.verdict.sans_prix", lg))}</div></div>'
        )
    # PAR LA CLE, jamais par le libelle. La recherche precedente testait
    # « "MAXIMAL" in r.label.upper() » : le libelle est traduit, donc le
    # rapport anglais ne portait deja pas ce mot, et tout renommage faisait
    # disparaitre l'encadre SANS RIEN LEVER.
    ligne = val.ligne(LIGNE_PAYABLE)
    if ligne is None:
        return ""
    incoterm = rapport.meta.get("incoterm", "")
    return (
        '<div class="verdict">'
        '<div class="verdict-k">'
        f'{_e(i18n.t("rapport.verdict.valeur_payable", lg, incoterm=incoterm))}'
        '</div>'
        f'<div class="verdict-v">{_e(ligne.value)}</div>'
        '<div class="verdict-n">'
        f'{_e(i18n.t("rapport.verdict.base_prix", lg))} '
        f'{_e(i18n.t("rapport.mention.pas_un_prix_max", lg))}</div></div>'
    )


def _teneurs(teneurs, lg: str) -> str:
    """Les teneurs fermes, les metaux payables d'abord et en plus grand."""
    L = ['<p class="grades-n">'
         + _e(i18n.t("rapport.conclusion.teneurs_tete", lg, n=len(teneurs)))
         + "</p>"]
    for k, groupe in (
            (1, [x for x in teneurs if x[0] in EN_TETE]),
            (2, [x for x in teneurs if x[0] not in EN_TETE])):
        if groupe:
            L.append(f'<div class="grades grades-{k}">' + "".join(
                f"<span><i>{_e(el)}</i>{_e(v)}</span>" for el, v in groupe)
                + "</div>")
    return "".join(L)


def to_html(rapport: LotReport) -> str:
    """Rend le rapport en un document HTML autonome, prêt à imprimer."""
    lg = i18n.langue_valide(rapport.langue)
    L: list[str] = [
        "<!doctype html>", f'<html lang="{lg}">', "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>KLASTOS21 : "
        f"{_e(rapport.meta.get('numero') or rapport.lot_id)}</title>",
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Archivo:wght@600;700&family=IBM+Plex+Mono:wght@400;500&'
        'family=IBM+Plex+Sans:wght@400;500&display=swap">',
        "<style>" + _css(rapport, lg) + "</style>", "</head>", "<body>",
    ]

    # --- en-tête ---------------------------------------------------------
    L += [
        "<header>",
        '<div class="marque">'
        + marque.verrouillage_html(hauteur_cube="22pt") + '</div>',
        f'<div class="soustitre">'
        f'{_e(i18n.t("rapport.doc.soustitre", lg))}</div>',
        '<div class="titre-bloc">',
        f'<h1>{_e(i18n.t("rapport.doc.titre_nu", lg))}</h1>',
        '<div class="meta ident">' + "".join(
            f"<span>{_e(k)}</span><b>{_e(v)}</b>"
            for k, v in rapport.identite()) + "</div>",
        "</div>", "</header>",
    ]

    for k, (titre, texte, _) in enumerate(
            mentions_de_statut(rapport)):
        ok = (" banniere-ok" if k == 0 and rapport.meta.get("statut") == STATUT_OPPOSABLE
              and not rapport.is_demo else "")
        if k == 0 and rapport.estampille:
            ok = " epreuve"
        L.append(f'<div class="banniere{ok}"><b>{_e(titre)}</b> '
                 f'{_e(texte)}</div>')
    blocs = blocs_de_conclusion(rapport)
    if blocs:
        L.append('<div class="conclusion">')
        teneurs = rapport.meta["conclusion"].teneurs
        for k, (titre, lignes) in enumerate(blocs):
            L.append(f"<h3>{_e(titre)}</h3>")
            if k == 0 and teneurs:
                L.append(_teneurs(teneurs, lg))
                lignes = lignes[1:]        # la meme liste, en phrase
            L.append("<ul>" + "".join(f"<li>{_e(x)}</li>" for x in lignes)
                     + "</ul>")
        L.append("</div>")

    L.append(_verdict(rapport))
    L.append(_tuiles(rapport))
    # Sans bandeau d'alerte, la masse hors modele se lit sous les tuiles.
    if rapport.meta.get("hors_modele") and not rapport.meta.get(
            "alerte_bouclage"):
        L.append(f'<p class="note">{_e(rapport.meta["hors_modele"])}</p>')

    # --- sections --------------------------------------------------------
    for s in rapport.sections:
        if s.cle == SECTION_DIAGNOSTIC:
            continue                      # déjà rendu en tuiles
        L.append("<section>")
        recouvre = " tete-suite" if s.rows and not _insecable(s) else ""
        L.append(f'<div class="tete{recouvre}"><h2>{_e(s.title)}</h2>')
        if s.intro:
            L.append(f'<p class="intro">{_e(s.intro)}</p>')
        L.append("</div>")
        if s.rows:
            L.append(_tableau(s, lg))
        for n in s.notes:
            L.append(f'<p class="note">{_e(n)}</p>')
        L.append("</section>")

    # --- annexes ---------------------------------------------------------
    prix = lignes_de_prix(rapport)
    if prix:
        L.append("<section>")
        L.append(f'<h2>{_e(i18n.t("rapport.section.prix", lg))}</h2>')
        L.append('<table class="prix-utilises"><thead><tr>'
                 + "".join(f'<th>{_e(i18n.t(f"rapport.prix.col_{c}", lg))}</th>'
                           for c in COLONNES_PRIX)
                 + "</tr></thead><tbody>")
        L += ["<tr>" + "".join(f"<td>{_e(x)}</td>" for x in p) + "</tr>"
              for p in prix]
        L.append("</tbody></table>")
        L.append(f'<p class="note">{_e(i18n.t("rapport.prix.note", lg))}</p>')
        L.append("</section>")

    for cle_titre, elements, classe in (
        ("rapport.section.avertissements", rapport.warnings, "annexe avert"),
        ("rapport.section.limites", rapport.limitations, "annexe"),
        ("rapport.section.tracabilite", rapport.traceability, "annexe"),
    ):
        titre = i18n.t(cle_titre, lg)
        if not elements:
            continue
        L.append("<section>")
        L.append(f"<h2>{_e(titre)}</h2>")
        L.append(f'<ul class="{classe}">')
        L += [f"<li>{_e(x)}</li>" for x in elements]
        L.append("</ul></section>")

    # Le document se termine sur une action, jamais sur une reserve.
    suite = suite_a_donner(rapport)
    if suite:
        L.append('<section class="suite">')
        L.append(f'<h2>{_e(i18n.t("rapport.section.suite", lg))}</h2>')
        for titre, lignes in suite:
            L.append(f"<h3>{_e(titre)}</h3><ul>"
                     + "".join(f"<li>{_e(x)}</li>" for x in lignes) + "</ul>")
        L.append("</section>")

    L += [
        f'<footer>{_e(i18n.t("rapport.doc.pied", lg))} '
        f'{_e(i18n.t("rapport.protocole.renvoi", lg))}</footer>',
        "</body>", "</html>",
    ]
    return "\n".join(L)