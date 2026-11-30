"""
KLASTOS21 - Generateur du site vitrine.

Six pages, deux langues, douze fichiers. Les maintenir a la main avec la
navigation et le pied dupliques douze fois est exactement la facon dont on
fabrique une derive : ce depot en a deja attrape trois. Le site est donc
genere, comme le rapport l'est par `klastos/render_html.py`.

Usage
-----
    python site/construire.py            # ecrit dans site/public/
    python site/construire.py --sortie X # ecrit ailleurs

Sortie
------
    public/klastos.css
    public/index.html        redirection vers la langue par defaut
    public/fr/<page>.html
    public/en/<page>.html
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from html import escape

if __name__ == "__main__" and __package__ is None:      # execution directe
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from klastos import marque                              # noqa: E402

import charte                                           # noqa: E402
import mouvement                                        # noqa: E402
import oreas                                            # noqa: E402
import contenu                                          # noqa: E402
import cotations                                        # noqa: E402
import illustrations                                    # noqa: E402
import procede                                          # noqa: E402
from contenu import PAGES, t                            # noqa: E402

#: Hauteur de l'axe des figures, en pourcentage de masse. Les quatre
#: grandeurs de la page d'accueil se lisent sur la meme echelle - c'est
#: toute la demonstration, donc l'echelle est une constante et non un
#: cadrage automatique par ligne.
AXE_MAX = 60.0     # le NMC 811 d'OREAS depasse 50 %

#: Source des declinaisons matricielles de la marque. Elle vit HORS du
#: dossier de sortie : `site/public` est un produit de construction, pas
#: un endroit ou deposer des sources.
MARQUE_SOURCE = pathlib.Path(__file__).resolve().parent / "marque"

#: Domaine servi. GitHub Pages lit ce nom dans un fichier `CNAME` a la
#: racine du site publie, et le reclame a CHAQUE deploiement : pose a la
#: main dans les reglages, il saute au deploiement suivant et le site
#: repart sur l'adresse en github.io. Il est donc ECRIT PAR LA
#: CONSTRUCTION, comme le reste.
DOMAINE = "klastos21.fr"

#: Adresse publiee sur le site. Elle est ECRITE EN CLAIR autant que posee
#: en lien : beaucoup de visiteurs lisent leur courrier dans un navigateur,
#: ou un `mailto:` n'ouvre rien du tout. Une adresse qu'on ne peut que
#: cliquer est une adresse perdue pour eux.
COURRIEL = f"contact@{DOMAINE}"

#: Adresse du Google Apps Script qui recoit le formulaire. Elle s'obtient
#: en deployant `site/google/formulaire.gs` comme application Web (voir
#: `site/google/LISEZMOI.md`). VIDE, la construction s'arrete : publier
#: un formulaire qui n'envoie rien serait pire que de ne pas en avoir,
#: le visiteur croirait son bulletin parti.
FORMULAIRE_URL = "https://script.google.com/macros/s/AKfycbzX-3-bqreyqtvo_v_btyRPS2jpPD-SFF-nau6lz1S1pI8DRF7d_k6GcqvKIhpDzbFaiQ/exec"

#: Poids maximal d'un bulletin joint, en octets. Le meme chiffre est ecrit
#: dans l'indice du champ (« 10 Mo au plus ») et verifie par le script
#: Google, qui refuse au-dela.
TAILLE_MAX_BULLETIN = 10 * 1024 * 1024


# ==========================================================================
# Briques
# ==========================================================================

def _lien_page(page: str, langue: str) -> str:
    """Chemin relatif d'une page, depuis une autre page de la meme langue."""
    del langue
    return f"{page}.html"


def logotype(langue: str) -> str:
    """
    Le logotype : le nom, dont les chiffres de fin passent en gris.

    La coupure est derivee du nom et non ecrite en dur. Un `<span>21</span>`
    en litteral dans le gabarit donnait « KLASTOS21 21 », parce que le nom
    complet venait deja de la cle.
    """
    nom = escape(t("marque.nom", langue))
    coupe = re.match(r"(.*?)(\d+)$", nom)
    mot = nom if coupe is None else f"{coupe[1]}<span>{coupe[2]}</span>"
    # Le verrouillage du logo : le cube, puis le mot au-dessus de la
    # signature. Le cube est VECTORIEL - net a toute taille, et il ne
    # coute pas une requete de plus.
    return (f'{marque.cube_svg(hauteur="2.1em")}'
            f'<span class="marque-texte">'
            f'<span class="mot">{mot}</span>'
            f'<span class="marque-signature">{marque.SIGNATURE}</span>'
            f'</span>')



def nav(page: str, langue: str) -> str:
    """
    La barre de navigation, avec la page courante marquee.

    « Contact » n'y est PAS un lien de page : il ouvre directement la
    messagerie du visiteur, objet et corps pre-remplis. Un onglet qui
    menait a une page expliquant comment ecrire ajoutait une etape a qui
    voulait simplement ecrire.

    La page de contact reste publiee et reste atteignable par le pied :
    elle detaille ce qu'un bulletin doit contenir, et le plan du site la
    declare.
    """
    liens = []
    for p in PAGES:
        if p == "contact":
            liens.append(
                f'<a class="nav-contact"'
                f' href="{escape(lien_courriel(langue))}">'
                f'{escape(t(f"nav.{p}", langue))}</a>')
            continue
        courant = ' aria-current="page"' if p == page else ""
        liens.append(
            f'<a href="{_lien_page(p, langue)}"{courant}>'
            f'{escape(t(f"nav.{p}", langue))}</a>')

    bascules = []
    for lg in contenu.LANGUES:
        actif = ' aria-current="true"' if lg == langue else ""
        bascules.append(
            f'<a href="../{lg}/{page}.html" hreflang="{lg}"{actif}>'
            f'{lg}</a>')

    return f"""<nav class="nav">
  <div class="enveloppe nav-interieur">
    <a class="marque" href="index.html">{logotype(langue)}</a>
    <div class="nav-liens">{"".join(liens)}</div>
    <div class="langues">{"".join(bascules)}</div>
  </div>
</nav>"""


def pied(langue: str) -> str:
    """Le pied de page : navigation secondaire et mention de portee."""
    produit = "".join(
        f'<li><a href="{_lien_page(p, langue)}">'
        f'{escape(t(f"nav.{p}", langue))}</a></li>'
        for p in ("methode", "rapport", "validation", "prix"))
    maison = "".join(
        f'<li><a href="{_lien_page(p, langue)}">'
        f'{escape(t(f"nav.{p}", langue))}</a></li>'
        for p in ("missions", "contact"))
    legal = "".join(
        f'<li><a href="{_lien_page(p, langue)}">'
        f'{escape(t(f"{p}.surtitre", langue))}</a></li>'
        for p in PAGES_LEGALES)
    return f"""<footer class="pied">
  <div class="enveloppe">
    <div class="pied-interieur">
      <div class="pied-bloc" style="min-width:200px">
        <h4>{escape(t("marque.nom", langue))}</h4>
        <p class="pied-signature">{escape(marque.SIGNATURE)}</p>
        <p>{escape(t("marque.sous", langue))}</p>
        {adresse(langue, "adresse adresse-pied")}
      </div>
      <div class="pied-bloc">
        <h4>{escape(t("pied.produit", langue))}</h4>
        <ul>{produit}</ul>
      </div>
      <div class="pied-bloc">
        <h4>{escape(t("pied.maison", langue))}</h4>
        <ul>{maison}</ul>
      </div>
      <div class="pied-bloc">
        <h4>{escape(t("pied.legal", langue))}</h4>
        <ul>{legal}</ul>
      </div>
    </div>
    <p class="pied-mention">{escape(t("pied.mention", langue))}</p>
  </div>
</footer>"""


#: Sections deja porteuses d'un rythme de revelation propre. On ne les
#: retouche pas : la console se revele d'un bloc, et le hero doit etre
#: lisible a l'instant ou la page s'ouvre.
_SANS_REVELATION = ('class="hero"', 'id="console"')


def rythmer(corps: str) -> str:
    """
    Donne a chaque section un rang de revelation.

    Pose a la main sur la seule page d'accueil, l'attribut aurait manque
    partout ailleurs et le site serait reste immobile sur cinq pages sur
    six. Il est donc ajoute ICI, une fois, pour toutes les sections qui
    n'en declarent pas deja un.
    """
    rang = 0
    sorties: list[str] = []
    for morceau in re.split(r"(<section\b[^>]*>)", corps):
        if (morceau.startswith("<section")
                and "data-reveler" not in morceau
                and not any(m in morceau for m in _SANS_REVELATION)):
            rang += 1
            morceau = morceau[:-1] + f' data-reveler="{rang % 3}">'
        sorties.append(morceau)
    return "".join(sorties)


def alternatives(page: str, langue: str) -> str:
    """
    Adresse canonique de la page, et ses versions dans l'autre langue.

    Le site publie chaque page DEUX FOIS, une par langue. Sans ces liens,
    un moteur les traite comme deux pages concurrentes sur le meme sujet,
    n'en retient qu'une au hasard, et le visiteur allemand tombe sur la
    version francaise.

    `x-default` designe la version servie a qui ne demande aucune des deux
    langues : l'anglais, comme dans `_redirects`.
    """
    liens = [f'<link rel="canonical"'
             f' href="https://{DOMAINE}/{langue}/{page}.html">']
    for autre in contenu.LANGUES:
        liens.append(f'<link rel="alternate" hreflang="{autre}"'
                     f' href="https://{DOMAINE}/{autre}/{page}.html">')
    liens.append(f'<link rel="alternate" hreflang="x-default"'
                 f' href="https://{DOMAINE}/en/{page}.html">')
    return "\n".join(liens)


#: Pages tenues HORS des moteurs. Elles ne repondent a aucune recherche :
#: on n'y arrive que par un envoi de formulaire, et une page de
#: remerciement dans les resultats n'aide personne - ni celui qui cherche
#: KLASTOS21, ni nous. Les tenir hors du plan du site ne suffit pas :
#: Google indexe ce qu'il trouve, pas seulement ce qu'on lui declare.
_HORS_MOTEURS = ("merci",)


#: Locale Open Graph de chaque langue.
_LOCALE_OG = {"fr": "fr_FR", "en": "en_GB"}

#: Taille de l'image de partage, celle que LinkedIn recommande.
PARTAGE_TAILLE = (1200, 630)


def partage(page: str, langue: str) -> str:
    """
    Les balises de partage : Open Graph, et la carte Twitter.

    ELLES MANQUAIENT, et la prospection en a besoin. Un lien vers le site
    poste sur LinkedIn s'affichait sans image ni description choisie :
    le reseau devinait. L'image est un PNG pose dans `site/marque`, donc
    copie par la construction comme les favicons ; elle est produite par
    `site/partage.py`. Les adresses sont ABSOLUES : un robot de reseau
    social ne resout pas un chemin relatif.
    """
    largeur, hauteur = PARTAGE_TAILLE
    titre = escape(t(f"{page}.titre_onglet", langue))
    description = escape(t(f"{page}.description", langue))
    return "\n".join([
        '<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{escape(t("marque.nom", langue))}">',
        f'<meta property="og:title" content="{titre}">',
        f'<meta property="og:description" content="{description}">',
        f'<meta property="og:url" content="https://{DOMAINE}/{langue}/{page}.html">',
        f'<meta property="og:locale" content="{_LOCALE_OG[langue]}">',
        f'<meta property="og:image" content="https://{DOMAINE}/marque/partage-{langue}.png">',
        f'<meta property="og:image:width" content="{largeur}">',
        f'<meta property="og:image:height" content="{hauteur}">',
        f'<meta property="og:image:alt" content="{escape(t("partage.alt", langue))}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ])


def page_complete(page: str, langue: str, corps: str) -> str:
    """Enveloppe une page : en-tete, navigation, corps, pied."""
    corps = rythmer(corps)
    robots = ('\n<meta name="robots" content="noindex, follow">'
              if page in _HORS_MOTEURS else "")
    return f"""<!doctype html>
<html lang="{langue}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>document.documentElement.className+=" js";</script>
<title>{escape(t(f"{page}.titre_onglet", langue))}</title>
<meta name="description" content="{escape(t(f"{page}.description", langue))}">{robots}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{charte.LIEN_POLICES}">
<link rel="stylesheet" href="../klastos.css">
<link rel="icon" type="image/png" sizes="32x32"
      href="../marque/favicon-32.png">
<link rel="apple-touch-icon" href="../marque/favicon-180.png">
{alternatives(page, langue)}
{partage(page, langue)}
</head>
<body>
{nav(page, langue)}
<main>
{corps}
</main>
{pied(langue)}
<script>{mouvement.script()}</script>
</body>
</html>
"""


def entete(page: str, langue: str, boutons: str = "") -> str:
    """Le bloc de titre d'une page interieure."""
    cle = f"{page}.chapeau"
    chapeau = (plie(cle, langue, "chapeau") if cle in VISIBLES
               else f'<p class="chapeau">{escape(t(cle, langue))}</p>')
    return f"""<section class="bande bande-entete section">
  <div class="enveloppe mesure">
    <p class="surtitre">{escape(t(f"{page}.surtitre", langue))}</p>
    <h1>{escape(t(f"{page}.h1", langue))}</h1>
    {chapeau}
    {boutons}
  </div>
</section>"""


def faits(cles: list[str], langue: str) -> str:
    """
    Une liste de faits. Ces textes contiennent volontairement des `<b>` :
    ils ne sont donc pas echappes. C'est admis parce que le catalogue est
    ecrit par nous et jamais alimente par une saisie.
    """
    lignes = "".join(f"<li>{t(c, langue)}</li>" for c in cles)
    return f'<ul class="faits">{lignes}</ul>'


#: Ce qui reste VISIBLE de chaque texte plie : le rang de ses phrases, dans
#: les deux langues. Le reste descend dans « En detail ». Les textes du
#: catalogue ne sont ni recopies ni reecrits : on coupe des mots a l'ecran,
#: jamais des faits (30 novembre 2026).
VISIBLES: dict[str, tuple[int, ...]] = {
    "index.chapeau": (0, 1),
    "console.chapeau": (0,),
    "console.lecon.texte": (0, 1, 2),
    "index.pourqui.acheteur.texte": (0,),
    "index.pourqui.negociant.texte": (0,),
    "index.pourqui.labo.texte": (0,),
    "methode.un.texte": (0, 2, 3),
    "methode.deux.texte": (2, 3),
    "methode.trois.texte": (0, 1, 2),
    "index.refus.texte": (1, 2),
    "index.tri.determine.texte": (0,),
    "index.tri.mal.texte": (0,),
    "index.tri.domaine.texte": (0,),
    "index.attest.texte": (0, 3),
    "missions.un.texte": (0, 2),
    "missions.deux.texte": (0, 1),
    "missions.trois.texte": (0, 1),
}


def phrases(cle: str, langue: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+", t(cle, langue))


def detail(contenu_html: str, langue: str) -> str:
    """Un depliant « En detail ». Natif : il s'ouvre sans JavaScript."""
    return (f'<details class="detail"><summary>'
            f'{escape(t("detail", langue))}</summary>{contenu_html}</details>')


def plie(cle: str, langue: str, classe: str = "", suite: str = "") -> str:
    """Le texte de `cle` : les phrases VISIBLES, puis le reste replie."""
    toutes = phrases(cle, langue)
    vus = VISIBLES[cle]
    attr = f' class="{classe}"' if classe else ""
    haut = " ".join(toutes[i] for i in vus)
    bas = " ".join(p for i, p in enumerate(toutes) if i not in vus)
    return (f'<p{attr}>{escape(haut)}</p>'
            + detail(f"<p>{escape(bas)}</p>{suite}", langue))


def regles_pliees(cles: list[str], langue: str) -> str:
    """Comme `faits`, la regle en gras visible et son explication repliee."""
    lignes = ""
    for c in cles:
        regle, explication = t(c, langue).split("</b> ", 1)
        lignes += f"<li>{regle}</b>{detail(f'<p>{explication}</p>', langue)}</li>"
    return f'<ul class="faits">{lignes}</ul>'


def carte(titre_cle: str, texte_cle: str, langue: str,
          statut: str = "") -> str:
    """Une carte simple. `statut` colore le filet de gauche, si fourni."""
    classe = f"carte statut statut-{statut}" if statut else "carte"
    texte = (plie(texte_cle, langue) if texte_cle in VISIBLES
             else f"<p>{escape(t(texte_cle, langue))}</p>")
    return f"""<div class="{classe}">
      <h3>{escape(t(titre_cle, langue))}</h3>
      {texte}
    </div>"""


def ligne_regle(nom_cle: str, langue: str, bas: float, haut: float,
                teinte: str, valeur: str) -> str:
    """
    Une ligne de la figure : un trait fin si bas == haut, une bande sinon.

    La position est calculee et sort en style en ligne, parce que c'est une
    donnee et non une decision de style. Aucune couleur n'est posee ici :
    `teinte` nomme une classe, et la classe seule connait le hex.
    """
    gauche = 100.0 * bas / AXE_MAX
    if bas == haut:
        trace = (f'<span class="regle-trait {teinte}" '
                 f'style="left:{gauche:.2f}%"></span>')
    else:
        largeur = 100.0 * (haut - bas) / AXE_MAX
        trace = (f'<span class="regle-bande {teinte}" '
                 f'style="left:{gauche:.2f}%;width:{largeur:.2f}%"></span>')
    return f"""<div class="regle-ligne">
      <div class="regle-nom">{escape(t(nom_cle, langue))}</div>
      <div class="regle-piste">{trace}</div>
      <div class="regle-valeur">{escape(valeur)}</div>
    </div>"""


# ==========================================================================
# Les six pages
# ==========================================================================

def preuves(langue: str) -> str:
    """
    Trois chiffres sous le hero. Ils ne sont PAS decoratifs : les deux
    premiers sont LUS DANS LE MOTEUR sur le bulletin OREAS (voir
    `oreas.py`), le troisieme est le delai de rendu, un engagement repris
    sur la page Contact. Un chiffre invente ici contredirait tout ce que
    la page affirme.
    """
    v = oreas.verdict()
    lignes = [
        (str(v["phases"][0]), 0, "", "index.preuve.phases.cle"),
        (str(v["degenerescence"]), 0, "", "index.preuve.degen.cle"),
        ("48", 0, "", "index.preuve.delai.cle"),
    ]
    cartes = []
    for valeur, dec, suffixe, cle in lignes:
        cartes.append(
            f'<div class="preuve">'
            # La valeur FINALE est le contenu initial. Mise a zero, elle
            # restait a zero sans JavaScript : trois chiffres faux en tete
            # de page, sur un site qui vend l'exactitude. Le script part
            # de zero de lui-meme pour animer.
            f'<div class="preuve-val" data-compteur="{valeur}"'
            f' data-decimales="{dec}" data-suffixe="{suffixe}">'
            f'{valeur}{suffixe}</div>'
            f'<div class="preuve-cle">{escape(t(cle, langue))}</div></div>')
    # PAS de `data-reveler` ici. Le bandeau est dans le hero, dont
    # l'entree est deja animee au chargement. Porter les deux mecanismes
    # les faisait se contredire : l'entree finissait a l'opacite 1, puis
    # la regle de revelation la ramenait a 0 faute de classe `.vu`, et le
    # bandeau disparaissait.
    return f'<div class="preuves">{"".join(cartes)}</div>'


def renvoi(nom: str, cible: str, langue: str) -> str:
    """La trace qu'un bloc deplace laisse a sa place : une phrase, un lien."""
    return (f'<a class="lien-fleche" href="{cible}">'
            f'{escape(t(f"renvoi.{nom}", langue))}</a>')


def _phase(cle: str, champ: str, du_moteur: str, langue: str) -> str:
    """Nom ou formule d'une phase : le catalogue s'il la traduit, sinon le
    libelle du moteur (sigle ou formule, identique dans les deux langues)."""
    entree = f"phase.{cle}.{champ}"
    return t(entree, langue) if entree in contenu.TEXTES else du_moteur


def console(langue: str) -> str:
    """
    La console d'identifiabilite : le coeur de la page d'accueil.

    Le visiteur coche les elements que son bulletin dose et lit, en direct,
    ce que ce bulletin determinerait. Les reponses viennent de `demo.json`,
    produit a la construction par `klastos.identifiability` : voir
    site/demo.py. Rien n'est approxime en JavaScript.

    Le balisage est COMPLET sans le script. Sans JavaScript, le visiteur
    voit les douze phases et la selection de depart ; il perd
    l'interaction, pas l'information.
    """
    from demo import DEPART, ELEMENTS_DEMO, _phases_retenues
    from klastos.phases import PHASES

    boutons = "".join(
        f'<button type="button" class="el" data-element="{e}"'
        f' aria-pressed="{"true" if e in DEPART else "false"}">{e}</button>'
        for e in ELEMENTS_DEMO)

    cartes = []
    for cle in _phases_retenues():
        fiche = PHASES.get(cle, {})
        formule = escape(_phase(cle, "formule", fiche.get("formula", ""),
                                langue))
        cartes.append(
            f'<div class="phase" data-phase="{escape(cle)}">'
            f'<div class="phase-nom">'
            f'{escape(_phase(cle, "nom", fiche.get("label", cle), langue))}'
            f'</div>'
            + (f'<div class="phase-formule">{formule}</div>' if formule else "")
            + f'<div class="phase-etat"'
              f' data-ferme="{escape(t("console.etat.ferme", langue))}"'
              f' data-ouvert="{escape(t("console.etat.ouvert", langue))}">'
              f'</div></div>')

    mesures = "".join(
        f'<div class="console-mesure"><div class="console-mesure-val"'
        f' data-sortie="{sortie}">0</div>'
        f'<div class="console-mesure-cle">{escape(t(cle, langue))}</div></div>'
        for sortie, cle in (("dosees", "console.mesure.dosees"),
                            ("rang", "console.mesure.rang"),
                            ("deg", "console.mesure.deg"),
                            ("fermes", "console.mesure.fermes")))

    import json

    from demo import balayage

    # Les noms et formules des phases ne partent PAS dans le JSON : le
    # script ne les lit pas, et ils y etaient en francais sur la page
    # anglaise. Ils sont dans le balisage, traduits.
    table = balayage()
    table["phases"] = [{"cle": p["cle"], "groupe": p["groupe"]}
                       for p in table["phases"]]
    donnees = json.dumps(table, ensure_ascii=False, separators=(",", ":"))
    # Une chaine « </ » dans le JSON fermerait le <script> qui le
    # porte. On la neutralise, comme le veut la specification.
    donnees = donnees.replace("</", r"<\/")

    return f"""<section class="bande bande-nuit section" id="console">
  <script type="application/json" id="demo-donnees">{donnees}</script>
  <div class="enveloppe">
    <p class="surtitre" data-reveler="0">\
{escape(t("console.surtitre", langue))}</p>
    <h2 style="max-width:22ch" data-reveler="1">\
{escape(t("console.h2", langue))}</h2>
    <div data-reveler="2">{plie("console.chapeau", langue, "chapeau")}</div>

    <div class="console" data-console data-reveler="3">
      <p class="console-secours">\
{escape(t("console.indisponible", langue))}</p>
      <div class="console-corps">
        <p class="el-note">{escape(t("console.elements", langue))}</p>
        <div class="console-elements">{boutons}</div>
        <div class="console-actions">
          <button type="button" data-raz>\
{escape(t("console.raz", langue))}</button>
          <button type="button" data-tout>\
{escape(t("console.tout", langue))}</button>
        </div>
        <div class="console-mesures">{mesures}</div>
        <div class="jauge-piste"><div class="jauge-part" data-jauge></div></div>
        <p class="el-note">{escape(t("console.phases", langue))}</p>
        <div class="phases">{"".join(cartes)}</div>
        <p class="verdict-console" data-verdict
           data-rien="{escape(t("console.verdict.rien", langue))}"
           data-partiel="{escape(t("console.verdict.partiel", langue))}"
           data-large="{escape(t("console.verdict.large", langue))}"></p>
        <p class="el-note" style="margin-top:14px">\
{escape(t("console.verdict.legende", langue))}</p>
      </div>
    </div>
    <div class="mesure" data-reveler="1" style="margin-top:46px">
      <h3>{escape(t("console.lecon.titre", langue))}</h3>
      {plie("console.lecon.texte", langue, "chapeau")}
      <p class="renvois">{renvoi("refus", "methode.html#refus", langue)}</p>
    </div>
  </div>
</section>"""


def page_index(langue: str) -> str:
    boutons = f"""<div class="boutons">
      <a class="bouton" href="methode.html">\
{escape(t("index.bouton_methode", langue))}</a>
      <a class="bouton bouton-creux" href="rapport.html">\
{escape(t("index.bouton_rapport", langue))}</a>
    </div>"""

    # Les valeurs vivent dans `illustrations.APE_GRANDEURS`, une fois :
    # l'apercu du rapport et l'image de partage les dessinent aussi, et
    # trois copies finiraient par dire trois choses.
    regle = "".join(
        ligne_regle(cle, langue, bas, haut, statut,
                    illustrations.pourcent(bas, haut, langue))
        for cle, bas, haut, statut in illustrations.APE_GRANDEURS)

    return chiffres_oreas(f"""<section class="hero">
  <div class="enveloppe">
    <p class="surtitre">{escape(t("index.surtitre", langue))}</p>
    <h1>{escape(t("index.h1", langue))}</h1>
    {plie("index.chapeau", langue, "chapeau")}
    {boutons.replace('bouton-creux', 'bouton-creux bouton-nuit')}
    {preuves(langue)}
    <a class="vers-console" href="#console">{escape(t("index.vers_console", langue))}</a>
  </div>
</section>

{console(langue)}

{bloc_pour_qui(langue)}

<section class="bande bande-lavee section">
  <div class="enveloppe">
    <h2>{escape(t("index.figure.titre", langue))}</h2>
    <p class="chapeau" style="margin-bottom:34px">\
{escape(t("index.figure.chapeau", langue))}</p>
    <div class="regle">{regle}</div>
    <p class="regle-legende">{escape(t("index.figure.legende", langue))}</p>
    <p class="renvois">{renvoi("etats", "methode.html#etats", langue)}
    {renvoi("oreas", "validation.html#oreas", langue)}</p>
  </div>
</section>

{bloc_offre(langue)}""")


def chiffres_oreas(html: str) -> str:
    """
    Remplace les reperes `{phases}`, `{n_phases}`, `{deg}`, `{totaux}` des
    textes de l'accueil par les chiffres du moteur sur le bulletin OREAS.
    Un repere oublie dans un texte ARRETE la construction plutot que de
    s'afficher tel quel.
    """
    v = oreas.verdict()
    for repere, valeur in (("{phases}", v["phases"][0]),
                           ("{n_phases}", v["phases"][1]),
                           ("{mal}", v["mal"]),
                           ("{deg}", v["degenerescence"]),
                           ("{totaux}", v["totaux"][0])):
        html = html.replace(repere, str(valeur))
    reste = re.findall(r"\{(?:phases|n_phases|mal|deg|totaux)\}", html)
    if reste:
        raise SystemExit(f"reperes non remplaces : {sorted(set(reste))}")
    return html


#: Les quatre profils de la section « Pour qui ». L'ordre suit la chaine :
#: celui qui vend le lot, celui qui l'achete, celui qui s'interpose, celui
#: qui le mesure.
PROFILS: tuple[str, ...] = ("vendeur", "acheteur", "negociant", "labo")


def bloc_pour_qui(langue: str) -> str:
    """
    Quatre cartes, une par profil de visiteur.

    EMPRUNT ASSUME a cylib (« Recycle with us ») et a tozero (« Become a
    partner ») : un visiteur doit savoir en dix secondes si la page le
    concerne. Chaque carte mene au formulaire, pas a une page de plus.
    """
    def texte_profil(p: str) -> str:
        cle = f"index.pourqui.{p}.texte"
        return (plie(cle, langue) if cle in VISIBLES
                else f"<p>{escape(t(cle, langue))}</p>")

    cartes = "".join(
        f"""<div class="carte carte-profil">
      <h3>{escape(t(f"index.pourqui.{p}.titre", langue))}</h3>
      {texte_profil(p)}
      <a class="lien-fleche" href="contact.html#formulaire">\
{escape(t("index.pourqui.lien", langue))}</a>
    </div>""" for p in PROFILS)
    return f"""<section class="bande section">
  <div class="enveloppe">
    <p class="surtitre">{escape(t("index.pourqui.surtitre", langue))}</p>
    <h2 class="mesure">{escape(t("index.pourqui.titre", langue))}</h2>
    <div class="grille grille-4" style="margin-top:34px">{cartes}</div>
  </div>
</section>"""


def bloc_offre(langue: str) -> str:
    """
    Le bandeau de fin d'accueil : l'offre, et l'apercu du document.

    La page se terminait sur les attestations, sans rien proposer de
    faire. Les sites de la filiere ferment tous sur un appel ; le notre
    ferme sur ce que le visiteur recoit, dessine, et sur les trois
    engagements que la page Contact repete mot pour mot.
    """
    return f"""<section class="bande section">
  <div class="enveloppe">
    <div class="offre">
      <div>
        <p class="surtitre">{escape(t("index.offre.surtitre", langue))}</p>
        <h2>{escape(t("index.offre.titre", langue))}</h2>
        <p class="chapeau" style="margin-bottom:26px">\
{escape(t("index.offre.texte", langue))}</p>
        {faits(["index.offre.f1", "index.offre.f2", "index.offre.f3"], langue)}
        <p class="renvois">\
{renvoi("attestations", "methode.html#attestations", langue)}</p>
        <div class="boutons">
          <a class="bouton" href="contact.html#formulaire">\
{escape(t("index.offre.bouton", langue))}</a>
          <a class="bouton bouton-creux" href="rapport.html">\
{escape(t("index.bouton_rapport", langue))}</a>
        </div>
      </div>
      <figure class="offre-apercu">
        {illustrations.apercu(langue, t)}
        <figcaption>{escape(t("apercu.legende", langue))}</figcaption>
      </figure>
    </div>
  </div>
</section>"""


def page_methode(langue: str) -> str:
    def etape(n: str) -> str:
        return f"""<section class="bande section">
  <div class="enveloppe">
    {carte(f"methode.{n}.titre", f"methode.{n}.texte", langue)}
  </div>
</section>"""

    tri = "".join([
        f"""<div class="carte statut statut-determine">
      <span class="pastille pastille-determine">\
{escape(t("index.tri.determine.nom", langue))}</span>
      <div style="margin-top:14px">\
{plie("index.tri.determine.texte", langue)}</div>
    </div>""",
        f"""<div class="carte statut statut-mal">
      <span class="pastille pastille-mal">\
{escape(t("index.tri.mal.nom", langue))}</span>
      <div style="margin-top:14px">\
{plie("index.tri.mal.texte", langue)}</div>
    </div>""",
        f"""<div class="carte statut statut-domaine">
      <span class="pastille pastille-domaine">\
{escape(t("index.tri.domaine.nom", langue))}</span>
      <div style="margin-top:14px">\
{plie("index.tri.domaine.texte", langue)}</div>
    </div>""",
    ])

    return f"""{entete("methode", langue)}

{bloc_procede(langue)}

{etape("un")}

<section class="bande bande-lavee section" id="refus">
  <div class="enveloppe">
    <p class="surtitre">{escape(t("index.refus.surtitre", langue))}</p>
    <h2 class="mesure">{escape(t("index.refus.titre", langue))}</h2>
    <div class="mesure" style="margin-top:30px">
      {plie("index.refus.texte", langue, "", f"""<blockquote class="citation">
        {escape(t("index.refus.citation", langue))}
        <footer>{escape(t("index.refus.source", langue))}</footer>
      </blockquote>""")}
    </div>
  </div>
</section>

{etape("deux")}

<section class="bande bande-lavee section" id="etats">
  <div class="enveloppe">
    <p class="surtitre">{escape(t("index.tri.surtitre", langue))}</p>
    <h2 class="mesure">{escape(t("index.tri.titre", langue))}</h2>
    <div class="grille grille-3" style="margin-top:34px">{tri}</div>
  </div>
</section>

{etape("trois")}

<section class="bande bande-nuit section">
  <div class="enveloppe mesure">
    <h2>{escape(t("methode.quatre.titre", langue))}</h2>
    <div style="margin-top:26px">
    {regles_pliees(["methode.quatre.f1", "methode.quatre.f2",
                    "methode.quatre.f3", "methode.quatre.f4"], langue)}
    </div>
  </div>
</section>

<section class="bande section" id="attestations">
  <div class="enveloppe mesure">
    <p class="surtitre">{escape(t("index.attest.surtitre", langue))}</p>
    <h2>{escape(t("index.attest.titre", langue))}</h2>
    {plie("index.attest.texte", langue, "chapeau")}
  </div>
</section>

<section class="bande bande-lavee section">
  <div class="enveloppe mesure">
    <h2>{escape(t("validation.renvoi.titre", langue))}</h2>
    <p class="chapeau">{escape(t("validation.renvoi.texte", langue))}</p>
    <p class="boutons"><a class="bouton" href="validation.html">\
{escape(t("validation.lien", langue))}</a></p>
  </div>
</section>"""


def page_rapport(langue: str) -> str:
    #: Les cinq lignes du verdict, LUES DANS LE MOTEUR sur le bulletin
    #: OREAS (voir `oreas.py`). Elles etaient en litteral, et decrivaient
    #: un lot qu'aucun fichier du depot ne reproduisait.
    from klastos.solver import STATUT_OK
    v = oreas.verdict()
    if v["opposable"]:
        raise SystemExit("le rapport OREAS est devenu opposable : la ligne "
                         "« Rapport opposable : non » serait fausse.")
    ecart = f"{v['ecart']:.2f}"
    pct = f"{ecart.replace('.', ',')} %" if langue == "fr" else f"{ecart}%"
    verdict = [
        ("rapport.verdict.l1", "pastille-ok", "{} / {}".format(*v["totaux"])),
        ("rapport.verdict.l2", "pastille-mal", "{} / {}".format(*v["phases"])),
        ("rapport.verdict.l3", "pastille-domaine",
         str(v["degenerescence"])),
        # Vert seulement si le moteur accepte le bouclage : sur OREAS il
        # le met en ALERTE, et une pastille verte le contredirait.
        ("rapport.verdict.l4",
         "pastille-ok" if v["statut_bouclage"] == STATUT_OK
         else "pastille-mal", pct),
    ]
    lignes = "".join(
        f"""<tr>
      <td>{escape(t(cle, langue))}</td>
      <td><span class="pastille {teinte}">{escape(val)}</span></td>
    </tr>""" for cle, teinte, val in verdict)
    lignes += f"""<tr>
      <td>{escape(t("rapport.verdict.l5", langue))}</td>
      <td><span class="pastille pastille-domaine">\
{escape(t("rapport.verdict.v5", langue))}</span></td>
    </tr>"""

    return f"""{entete("rapport", langue)}

{bloc_illustrations(langue)}

<section class="bande bande-nuit section">
  <div class="enveloppe">
    <h2>{escape(t("rapport.verdict.titre", langue))}</h2>
    <div class="defilant" style="margin-top:26px;max-width:620px">
      <table class="tableau">
        <thead><tr>
          <th>{escape(t("rapport.verdict.col_grandeur", langue))}</th>
          <th>{escape(t("rapport.verdict.col_etat", langue))}</th>
        </tr></thead>
        <tbody>{lignes}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="bande section">
  <div class="enveloppe">
    <div class="grille grille-2" style="gap:40px">
      <div>
        <h2>{escape(t("rapport.manque.titre", langue))}</h2>
        <p class="chapeau">{escape(chiffres_oreas(t("rapport.manque.texte", langue)))}</p>
      </div>
      <div class="encart">
        <p class="carte-titre-mono">\
{escape(t("rapport.piege.titre", langue))}</p>
        <p>{escape(t("rapport.piege.texte", langue).replace(
            "{ignores}", str(oreas.validation()["ignores"])))}</p>
      </div>
    </div>
  </div>
</section>"""


def bloc_illustrations(langue: str) -> str:
    """
    Les deux illustrations techniques : l'echantillon et le module.

    ELLES SONT DESSINEES, ET LE DISENT. Cinq banques libres ont ete
    fouillees - Unsplash, Pexels, Pixabay, Wikimedia Commons, Openverse.
    Les seules bonnes images etaient payantes, et les images libres
    montraient le MAUVAIS MATERIAU : piles alcalines Varta et Philips,
    batteries de demarrage au plomb, figurines miniatures.

    Une pile alcaline sur un site de black mass, c'est une photo de
    charbon sur un site de minerai de fer. Sur un produit dont tout
    l'argument est « ce que le bulletin prouve », c'est le pire endroit
    ou mentir. Le chapeau de la section l'assume en toutes lettres.
    """
    return f"""<section class="bande section" id="illustrations">
  <div class="enveloppe">
    <h2>{escape(t("ill.titre", langue))}</h2>
    <p class="chapeau mesure">{escape(t("ill.chapeau", langue))}</p>
    <div class="ill-duo">
      <div>{illustrations.echantillon(langue, t)}</div>
      <div>{illustrations.module(langue, t)}</div>
    </div>
    <p class="ill-lecon">{escape(t("ill.lecon", langue))}</p>
  </div>
</section>"""


def bloc_procede(langue: str) -> str:
    """
    Le schema du procede : ou KLASTOS21 entre dans la chaine.

    IL REPOND A LA QUESTION QU'ON POSE TOUJOURS, au bout de deux minutes
    - « vous faites quoi, exactement ? » La reponse est une frontiere :
    l'outil ne broie pas, ne dose pas, ne raffine pas. Il entre apres le
    laboratoire, sur un bulletin.

    Et cette frontiere explique le reste du site : la provenance qu'il
    faut declarer, l'indetermination, la fourchette a la place d'un
    prix.
    """
    return f"""<section class="bande bande-lavee section" id="procede">
  <div class="enveloppe">
    <h2>{escape(t("proc.titre", langue))}</h2>
    <p class="chapeau mesure">{escape(t("proc.chapeau", langue))}</p>
    <div class="defilant" style="margin-top:28px">
      {procede.schema(langue, t)}
    </div>
    {detail(f'<p class="proc-lecon">{escape(t("proc.lecon", langue))}</p>', langue)}
  </div>
</section>"""


def bloc_cotations(langue: str) -> str:
    """
    Le graphique des cotations, et ce qu'il demontre.

    IL N'ILLUSTRE PAS, IL ARGUMENTE. Le verrou de sept jours du moteur
    parait severe tant qu'on n'a pas vu le lithium faire 5,4 fois son
    prix en un an puis redescendre sous son point de depart. Une image
    de stock aurait decore ; ces quatre courbes viennent de l'extrait
    USGS que le projet embarque, et portent leur source.
    """
    series = cotations.lire_series()
    return f"""<section class="bande bande-lavee section" id="cotations">
  <div class="enveloppe">
    <h2>{escape(t("cot.titre", langue))}</h2>
    <p class="chapeau mesure">{escape(t("cot.chapeau", langue))}</p>
    <div class="cot-cadre defilant" style="margin-top:26px">
      {cotations.graphique(series, langue, t)}
    </div>
    <p class="cot-note">{escape(t("cot.echelle", langue))}</p>
    <p class="cot-note">{escape(t("cot.source", langue))}</p>
    <p class="cot-lecon">{escape(t("cot.lecon", langue))}</p>
  </div>
</section>"""


#: Les lignes du bloc de prix : (prestation, montant). AUCUN MONTANT N'EST
#: PUBLIE SANS ACCORD (audit du 29 novembre 2026, point 2.4).
TARIFS: tuple[str, ...] = ("premier", "criblage", "client", "methode",
                           "contre")


def bloc_tarifs(langue: str) -> str:
    """Le prix de la prestation, avant les sources de cotation."""
    lignes = "".join(
        f"""<tr>
          <td><b>{escape(t(f"prix.tarif.{p}", langue))}</b></td>
          <td>{escape(t(f"prix.tarif.{p}.contenu", langue))}</td>
          <td class="num">{escape(t(f"prix.tarif.{p}.montant", langue))}</td>
          <td>{escape(t(f"prix.tarif.{p}.delai", langue))}</td>
        </tr>""" for p in TARIFS)
    return f"""<section class="bande section">
  <div class="enveloppe">
    <h2>{escape(t("prix.tarif.titre", langue))}</h2>
    <div class="defilant" style="margin-top:30px">
      <table class="tableau tableau-tarifs">
        <thead><tr>
          <th>{escape(t("prix.tarif.col_prestation", langue))}</th>
          <th>{escape(t("prix.tarif.col_contenu", langue))}</th>
          <th class="num">{escape(t("prix.tarif.col_prix", langue))}</th>
          <th>{escape(t("prix.tarif.col_delai", langue))}</th>
        </tr></thead>
        <tbody>{lignes}</tbody>
      </table>
    </div>
    <p class="regle-legende">{escape(t("prix.tarif.note_delai", langue))}</p>
    <p class="regle-legende">{escape(t("prix.tarif.note_opposable", langue))}</p>
    <p class="regle-legende">{escape(t("ml.editeur.tva", langue))}</p>
    <p style="margin-top:26px;max-width:68ch">\
{escape(t("prix.tarif.note_ecart", langue))}
      <a href="#licence">{escape(t("prix.licence.titre", langue))}</a></p>
  </div>
</section>"""


def page_prix(langue: str) -> str:
    sources = f"""<tr>
      <td>World Bank Pink Sheet</td>
      <td>{escape(t("prix.licence.pink_couv", langue))}</td>
      <td><span class="pastille pastille-ok">\
{escape(t("prix.licence.pink_lic", langue))}</span></td>
    </tr>
    <tr>
      <td>{escape(t("prix.licence.releve_nom", langue))}</td>
      <td>{escape(t("prix.licence.releve_couv", langue))}</td>
      <td><span class="pastille pastille-mal">\
{escape(t("prix.licence.releve_lic", langue))}</span></td>
    </tr>"""

    return f"""{entete("prix", langue)}

{bloc_tarifs(langue)}

{bloc_cotations(langue)}

<section class="bande section">
  <div class="enveloppe">
    <div class="grille grille-2" style="gap:40px">
      <div>
        <h2>{escape(t("prix.devise.titre", langue))}</h2>
        <p class="chapeau">{escape(t("prix.devise.texte", langue))}</p>
      </div>
      <div>
        <h2>{escape(t("prix.histo.titre", langue))}</h2>
        <p class="chapeau">{escape(t("prix.histo.texte", langue))}</p>
      </div>
    </div>
  </div>
</section>

<section class="bande bande-nuit section" id="licence">
  <div class="enveloppe">
    <h2>{escape(t("prix.licence.titre", langue))}</h2>
    <p class="chapeau">{escape(t("prix.licence.texte", langue))}</p>
    <div class="defilant" style="margin-top:30px">
      <table class="tableau">
        <thead><tr>
          <th>{escape(t("prix.licence.col_source", langue))}</th>
          <th>{escape(t("prix.licence.col_couv", langue))}</th>
          <th>{escape(t("prix.licence.col_lic", langue))}</th>
        </tr></thead>
        <tbody>{sources}</tbody>
      </table>
    </div>
  </div>
</section>"""


def page_missions(langue: str) -> str:
    blocs = "".join([
        carte("missions.deux.titre", "missions.deux.texte", langue,
              "neutre"),
        carte("missions.trois.titre", "missions.trois.texte", langue,
              "neutre"),
    ])
    return f"""{entete("missions", langue)}

<section class="bande bande-nuit section">
  <div class="enveloppe">
    <div class="statut statut-neutre mesure">
      <h2>{escape(t("missions.un.titre", langue))}</h2>
      {plie("missions.un.texte", langue, "chapeau")}
    </div>
  </div>
</section>

<section class="bande bande-lavee section">
  <div class="enveloppe">
    <div class="grille grille-2">{blocs}</div>
  </div>
</section>"""


def lien_courriel(langue: str) -> str:
    """
    Le lien `mailto:` complet : destinataire, objet et corps pre-remplis.

    L'encodage se fait par `urllib.parse.quote`, et non par un
    remplacement des espaces : un corps de message contient des retours a
    la ligne, des apostrophes et des accents, qui casseraient l'URL s'ils
    partaient tels quels.
    """
    from urllib.parse import quote

    objet = quote(t("contact.courriel.objet", langue))
    corps = quote(t("contact.courriel.corps", langue))
    return f"mailto:{COURRIEL}?subject={objet}&body={corps}"


def adresse(langue: str, classe: str = "adresse") -> str:
    """
    L'adresse de contact, ECRITE EN CLAIR et cliquable.

    Les deux, et pas seulement le lien. Beaucoup de visiteurs lisent leur
    courrier dans un navigateur : chez eux, un `mailto:` n'ouvre rien du
    tout. Une adresse qu'on ne peut que cliquer leur est inaccessible,
    alors qu'une adresse ecrite se copie toujours.

    L'objet est pre-rempli, parce qu'un courriel qui arrive avec son sujet
    se traite plus vite - et que le sujet rappelle au visiteur ce qu'il
    doit joindre.
    """
    return (f'<p class="{classe}">'
            f'<a href="{escape(lien_courriel(langue))}">'
            f'{escape(COURRIEL)}</a></p>')


def formulaire(langue: str) -> str:
    """
    Le formulaire, recu par un Google Apps Script (`site/google`).

    IL EXISTE POUR UNE RAISON MESUREE. Un lien `mailto:` ne mene nulle
    part chez une part notable des visiteurs : sur Windows 11, le
    gestionnaire pointe souvent sur l'application Courrier, retiree du
    systeme, et sa commande est vide. Le clic n'ouvre rien, et rien ne le
    signale. Le formulaire ne suppose aucun logiciel.

    POURQUOI APPS SCRIPT. Le site a quitte Netlify, dont le formulaire ne
    fonctionne que chez lui. Le script tourne dans le compte Google
    Workspace du proprietaire : chaque envoi est consigne dans une
    feuille, notifie par courriel, et le bulletin joint range dans Drive,
    d'ou une purge quotidienne le retire apres 30 jours - la promesse de
    la page Contact.

    COMMENT IL PART. Le script de page (`mouvement.py`) intercepte
    l'envoi, lit la piece jointe, et poste le tout en JSON. Le type
    `text/plain` n'est pas une negligence : c'est ce qui evite la requete
    de controle CORS, qu'Apps Script ne sait pas servir. En cas de succes
    il mene a NOTRE accuse de reception, nomme par `data-merci`. Sans
    JavaScript, le formulaire part quand meme, en envoi classique, mais
    sans la piece jointe : le script Google ne lit pas le multipart.

    Les messages d'etat (envoi, echec, fichier trop lourd) sont portes
    par des attributs `data-` : le script est le meme dans les deux
    langues, et un texte francais ecrit dedans partirait dans les pages
    anglaises.

    Le champ `bot-field` est un piege a robots : hors de l'ecran par la
    CSS, hors du parcours au clavier par `tabindex`, et hors de la lecture
    d'ecran par `aria-hidden`. Un visiteur ne peut donc ni le voir, ni
    l'atteindre, ni l'entendre ; un automate le remplit, et le script
    Google jette l'envoi sans rien consigner.
    """
    oblig = escape(t("form.obligatoire", langue))

    def champ(nom, cle, type_="text", requis=False, indice=None):
        marque = f' <span class="champ-oblig">({oblig})</span>' if requis else ""
        aide = (f'<span class="champ-indice">{escape(t(indice, langue))}</span>'
                if indice else "")
        if type_ == "textarea":
            saisie = (f'<textarea id="{nom}" name="{nom}" rows="6"'
                      f'{" required" if requis else ""}></textarea>')
        else:
            saisie = (f'<input id="{nom}" name="{nom}" type="{type_}"'
                      f'{" required" if requis else ""}>')
        return (f'<p class="champ"><label for="{nom}">'
                f'{escape(t(cle, langue))}{marque}</label>{aide}{saisie}</p>')

    # Le profil du visiteur. Facultatif : la valeur vide est la premiere,
    # et un envoi sans profil vaut mieux qu'un envoi abandonne.
    options = "".join(
        f'<option value="{p}">{escape(t(f"form.profil.{p}", langue))}'
        f'</option>' for p in PROFILS + ("autre",))
    profil = (f'<p class="champ"><label for="profil">'
              f'{escape(t("form.profil", langue))}</label>'
              f'<select id="profil" name="profil">'
              f'<option value="">{escape(t("form.profil.choisir", langue))}'
              f'</option>{options}</select></p>')

    etats = " ".join(
        f'data-{nom}="{escape(t(f"form.etat.{cle}", langue))}"'
        for nom, cle in (("envoi", "envoi"), ("erreur", "erreur"),
                         ("trop-gros", "trop_gros")))

    return f"""<section class="bande bande-lavee section" id="formulaire">
  <div class="enveloppe mesure">
    <h2>{escape(t("form.titre", langue))}</h2>
    <p class="chapeau" style="margin-bottom:30px">\
{escape(t("form.chapeau", langue))}</p>

    <form name="contact" method="POST" action="{escape(FORMULAIRE_URL)}"
          class="formulaire" data-formulaire
          data-merci="/{langue}/merci.html"
          data-taille-max="{TAILLE_MAX_BULLETIN}" {etats}>
      <input type="hidden" name="langue" value="{langue}">
      <p class="piege" aria-hidden="true">
        <label>{escape(t("form.nom", langue))}
          <input name="bot-field" tabindex="-1" autocomplete="off"></label>
      </p>
      {champ("nom", "form.nom", requis=True)}
      {champ("organisation", "form.organisation")}
      {profil}
      {champ("courriel", "form.courriel", type_="email", requis=True)}
      {champ("message", "form.message", type_="textarea", requis=True,
             indice="form.message.indice")}
      {champ("bulletin", "form.fichier", type_="file",
             indice="form.fichier.indice")}
      <p style="margin-top:26px">
        <button type="submit" class="bouton">\
{escape(t("form.envoyer", langue))}</button>
      </p>
      <p class="form-etat" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>"""


def pied_introuvable() -> str:
    """Le pied de la page d'erreur : les pages legales des deux langues,
    en adresses ABSOLUES (voir `page_introuvable`)."""
    blocs = "".join(
        f"""<div class="pied-bloc"{'' if lg == 'fr' else ' lang="en"'}>
        <h4>{escape(t("pied.legal", lg))}</h4>
        <ul>{"".join(
            f'<li><a href="/{lg}/{p}.html">'
            f'{escape(t(f"{p}.surtitre", lg))}</a></li>'
            for p in PAGES_LEGALES)}</ul>
      </div>""" for lg in contenu.LANGUES)
    return f"""<footer class="pied">
  <div class="enveloppe">
    <div class="pied-interieur">{blocs}</div>
  </div>
</footer>"""


def page_introuvable() -> str:
    """
    La page servie pour toute adresse inexistante, dans les deux langues.

    POURQUOI ELLE EXISTE, ET POURQUOI ELLE EST BILINGUE.

    Netlify sert sa propre page d'erreur quand aucune `404.html` n'est
    publiee : un titre anglais, un paragraphe generique, et un lien vers
    sa documentation. Un visiteur francophone y lit qu'il a suivi « a
    broken link », et rien de ce qu'il doit faire.

    Le cas qui coute cher n'est d'ailleurs pas le lien mort : c'est un
    ENVOI DE FORMULAIRE QUI N'ABOUTIT PAS. Netlify repond alors 404, et
    le prospect repart en pensant que le site est casse. La page traite
    donc ce cas en premier, et donne l'adresse de courriel - la voie qui
    ne depend d'aucun reglage.

    TOUTES LES ADRESSES SONT ABSOLUES. Une page d'erreur est servie pour
    n'importe quel chemin, y compris `/a/b/c/inconnu` : un lien relatif
    y pointerait dans le vide, et la feuille de style ne se chargerait
    pas. C'est le piege propre a ce document, et il justifie qu'il ne
    passe pas par `page_complete`.

    Elle est bilingue sur un seul document parce qu'on ne peut pas
    deviner la langue du visiteur a partir d'une adresse qui n'existe
    pas.
    """
    def bloc_langue(langue: str) -> str:
        return f"""<section class="bande section">
  <div class="enveloppe mesure">
    <p class="surtitre">404</p>
    <h1>{escape(t("err.h1", langue))}</h1>
    <p class="chapeau">{escape(t("err.chapeau", langue))}</p>
    <div class="carte" style="margin-top:30px">
      <p class="carte-titre-mono">{escape(t("err.envoi.titre", langue))}</p>
      <p>{escape(t("err.envoi.texte", langue))}</p>
      <p class="adresse"><a href="{escape(lien_courriel(langue))}">{escape(COURRIEL)}</a></p>
    </div>
    <p class="boutons" style="margin-top:30px">
      <a class="bouton" href="/{langue}/index.html">{escape(t("err.retour", langue))}</a>
    </p>
  </div>
</section>"""

    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(t("err.titre_onglet", "fr"))}</title>
<meta name="description" content="{escape(t("err.description", "fr"))}">
<meta name="robots" content="noindex, follow">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{charte.LIEN_POLICES}">
<link rel="stylesheet" href="/klastos.css">
<link rel="icon" type="image/png" sizes="32x32" href="/marque/favicon-32.png">
<link rel="apple-touch-icon" href="/marque/favicon-180.png">
</head>
<body>
<nav class="nav">
  <div class="enveloppe nav-interieur">
    <a class="marque" href="/">{logotype("fr")}</a>
  </div>
</nav>
<main>
{bloc_langue("fr")}
<div lang="en">{bloc_langue("en")}</div>
</main>
{pied_introuvable()}
</body>
</html>
"""


def page_merci(langue: str) -> str:
    """L'accuse de reception, ou Netlify renvoie apres l'envoi."""
    return f"""<section class="bande section">
  <div class="enveloppe mesure">
    <p class="surtitre">{escape(t("merci.surtitre", langue))}</p>
    <h1>{escape(t("merci.h1", langue))}</h1>
    <p class="chapeau">{escape(t("merci.chapeau", langue))}</p>
  </div>
</section>

<section class="bande bande-lavee section">
  <div class="enveloppe mesure">
    <div class="carte">
      <p class="carte-titre-mono">{escape(t("merci.oubli.titre", langue))}</p>
      <p>{escape(t("merci.oubli.texte", langue))}</p>
      {adresse(langue)}
    </div>
    <p class="boutons" style="margin-top:34px">
      <a class="bouton" href="index.html">\
{escape(t("merci.retour", langue))}</a>
    </p>
  </div>
</section>"""


def page_contact(langue: str) -> str:
    return f"""{entete("contact", langue)}

<section class="bande bande-lavee section">
  <div class="enveloppe">
    <h2>{escape(t("contact.quoi.titre", langue))}</h2>
    <div style="margin-top:26px;max-width:72ch">
    {faits(["contact.quoi.f1", "contact.quoi.f2",
            "contact.quoi.f3", "contact.quoi.f4"], langue)}
    </div>
  </div>
</section>

<section class="bande section">
  <div class="enveloppe">
    <div class="grille grille-2" style="gap:40px">
      <div class="carte">
        <p class="carte-titre-mono">\
{escape(t("contact.courriel.titre", langue))}</p>
        <p>{escape(t("contact.courriel.texte", langue))}</p>
        <p class="boutons" style="margin-top:22px">
          <a class="bouton" href="{escape(lien_courriel(langue))}">{escape(t("contact.courriel.bouton", langue))}</a>
          <button type="button" class="bouton bouton-creux bouton-copie" data-copier="{escape(COURRIEL)}" data-copie="{escape(t("contact.courriel.copie", langue))}">{escape(t("contact.courriel.copier", langue))}</button>
        </p>
        {adresse(langue)}
      </div>
      <div class="carte">
        <p class="carte-titre-mono">\
{escape(t("contact.modele.titre", langue))}</p>
        <p>{escape(t("contact.modele.texte", langue))}</p>
      </div>
    </div>
  </div>
</section>

<section class="bande bande-nuit section">
  <div class="enveloppe">
    <h2>{escape(t("contact.confiance.titre", langue))}</h2>
    <div style="margin-top:26px;max-width:72ch">
    {faits(["contact.confiance.f1", "contact.confiance.f2",
            "contact.confiance.f3", "contact.confiance.f4",
            "contact.confiance.f5"], langue)}
    </div>
  </div>
</section>

{formulaire(langue)}"""


#: Une fonction par page. La table sert aussi de garde : si `PAGES` gagne
#: une entree sans gagner sa fonction, la generation s'arrete.
CORPS_DE_PAGE = {
    "index": page_index,
    "methode": page_methode,
    "rapport": page_rapport,
    "prix": page_prix,
    "missions": page_missions,
    "contact": page_contact,
}


#: Les pages legales : hors navigation, liees depuis le pied de chaque
#: page, declarees au plan du site. Chacune est une suite de rubriques
#: (titre, faits). Le contenu est dans `contenu.py`.
_RUBRIQUES_LEGALES = {
    "mentions-legales": [
        ("ml.editeur.titre", ["ml.editeur.nom", "ml.editeur.adresse",
                              "ml.editeur.contact", "ml.editeur.immat",
                              "ml.editeur.tva"]),
        ("ml.directeur.titre", ["ml.directeur.nom"]),
        ("ml.hebergeur.titre", ["ml.hebergeur.nom"]),
    ],
    "confidentialite": [
        ("conf.responsable.titre", ["conf.responsable.texte"]),
        ("conf.donnees.titre", ["conf.donnees.texte"]),
        ("conf.finalite.titre", ["conf.finalite.texte",
                                 "conf.finalite.base"]),
        ("conf.stockage.titre", ["conf.stockage.texte",
                                 "conf.transfert.texte",
                                 "conf.polices.texte"]),
        ("conf.duree.titre", ["conf.duree.bulletin",
                              "conf.duree.formulaire"]),
        ("conf.droits.titre", ["conf.droits.texte", "conf.droits.cnil"]),
    ],
}
PAGES_LEGALES: tuple[str, ...] = tuple(_RUBRIQUES_LEGALES)


#: Pages hors navigation qui ne sont pas legales : liees depuis le pied
#: (bloc Produit) et depuis les pages qui les citent.
PAGES_ANNEXES: tuple[str, ...] = ("validation",)


def page_validation(langue: str) -> str:
    """
    Ce que le test OREAS etablit, et ce qu'il n'etablit pas (point 2.2).
    Tous les chiffres sont LUS dans le depot et le moteur : `oreas.py`.
    """
    import datetime
    v = oreas.validation()

    def nb(x: float, dec: int = 2) -> str:
        if round(x, dec) == 0:
            x = 0.0     # pas de « -0,00 » : un zero arrondi n'a pas de signe
        texte = f"{x:.{dec}f}"
        return texte.replace(".", ",") if langue == "fr" else texte

    lignes = "".join(
        f"""<tr>
          <td>{escape(el)}</td>
          <td class="num">{nb(cert)}</td>
          <td class="num">{nb(rec)}</td>
          <td class="num">{nb(rec - cert)}</td>
        </tr>""" for el, cert, rec in v["lignes"])
    _, cert_max, rec_max = max(v["lignes"],
                                    key=lambda l: abs(l[2] - l[1]))
    reperes = {
        "{sha256}": v["sha256"],
        "{retenus}": str(v["retenus"]),
        "{ignores}": str(v["ignores"]),
        "{bouclage}": nb(v["bouclage"]),
        "{ecart_max}": nb(abs(rec_max - cert_max)),
        "{date}": datetime.date.today().isoformat(),
        "{statut}": t(f"validation.statut.{v['statut_bouclage']}", langue),
    }
    corps = f"""{entete("validation", langue)}

<section class="bande section">
  <div class="enveloppe mesure">
    <h2>{escape(t("validation.materiau.titre", langue))}</h2>
    <div style="margin-top:26px">{faits(["validation.materiau.f1",
        "validation.materiau.f2", "validation.materiau.f3"], langue)}</div>
  </div>
</section>

<section class="bande bande-lavee section">
  <div class="enveloppe mesure">
    <h2>{escape(t("validation.lecture.titre", langue))}</h2>
    <div style="margin-top:26px">{faits(["rapport.piege.texte",
        "validation.lecture.f1"], langue)}</div>
  </div>
</section>

<section class="bande section">
  <div class="enveloppe">
    <h2>{escape(t("validation.table.titre", langue))}</h2>
    <p class="chapeau">{escape(t("validation.table.texte", langue))}</p>
    <div class="defilant" style="margin-top:30px">
      <table class="tableau">
        <thead><tr>
          <th>{escape(t("validation.col.el", langue))}</th>
          <th>{escape(t("validation.col.cert", langue))}</th>
          <th>{escape(t("validation.col.rec", langue))}</th>
          <th>{escape(t("validation.col.ecart", langue))}</th>
        </tr></thead>
        <tbody>{lignes}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="bande bande-lavee section">
  <div class="enveloppe mesure">
    <h2>{escape(t("validation.bouclage.titre", langue))}</h2>
    <p class="chapeau">{escape(t("validation.bouclage.texte", langue))}</p>
  </div>
</section>

<section class="bande section" id="oreas">
  <div class="enveloppe">
    <p class="surtitre">{escape(t("index.ferme.surtitre", langue))}</p>
    <h2 class="mesure">{escape(t("index.ferme.titre", langue))}</h2>
    <p class="chapeau" style="margin-bottom:30px">\
{escape(t("index.ferme.texte", langue))}</p>
    {faits(["index.ferme.f1", "index.ferme.f2", "index.ferme.f3"], langue)}
    <div class="boutons">
      <a class="bouton" href="rapport.html">\
{escape(t("index.bouton_rapport", langue))}</a>
    </div>
  </div>
</section>

<section class="bande bande-nuit section">
  <div class="enveloppe mesure">
    <h2>{escape(t("validation.limites.titre", langue))}</h2>
    <div style="margin-top:26px">{faits(["validation.limites.f1",
        "validation.limites.f2", "validation.limites.f3"], langue)}</div>
    <p class="el-note" style="margin-top:22px">\
{escape(t("validation.date", langue))}</p>
  </div>
</section>"""
    for repere, valeur in reperes.items():
        corps = corps.replace(repere, escape(valeur))
    return chiffres_oreas(corps)


def page_legale(page: str, langue: str) -> str:
    """Corps d'une page legale. `{courriel}` devient l'adresse en lien."""
    rubriques = "".join(
        f"""<section class="bande{("", " bande-lavee")[i % 2]} section">
  <div class="enveloppe mesure">
    <h2>{escape(t(titre, langue))}</h2>
    <div style="margin-top:26px">{faits(cles, langue)}</div>
  </div>
</section>
""" for i, (titre, cles) in enumerate(_RUBRIQUES_LEGALES[page]))
    corps = f"{entete(page, langue)}\n\n{rubriques}"
    return corps.replace(
        "{courriel}",
        f'<a href="mailto:{escape(COURRIEL)}">{escape(COURRIEL)}</a>')


# ==========================================================================
# Generation
# ==========================================================================

def redirection() -> str:
    """
    La racine renvoie vers la langue du visiteur.

    Chez Netlify, une regle de bord choisissait la langue sur l'en-tete
    `Accept-Language`, avant meme d'envoyer la page. Firebase Hosting ne
    sait pas conditionner une redirection a la langue : le choix se fait
    donc ICI, dans la page, sur la langue du navigateur. Un negociant
    allemand arrive toujours en anglais, un francais en francais.

    Le `meta refresh` reste en dessous : sans JavaScript, ou depuis un
    disque, la racine mene a la langue par defaut.
    """
    cible = f"{contenu.DEFAUT}/index.html"
    return f"""<!doctype html>
<html lang="{contenu.DEFAUT}">
<head>
<meta charset="utf-8">
<script>
(function () {{
  var l = ((navigator.languages && navigator.languages[0]) ||
           navigator.language || '').toLowerCase();
  location.replace((l.indexOf('fr') === 0 ? 'fr' : 'en') + '/index.html');
}})();
</script>
<meta http-equiv="refresh" content="0; url={cible}">
<link rel="canonical" href="{cible}">
<title>KLASTOS21</title>
</head>
<body><p><a href="{cible}">KLASTOS21</a></p></body>
</html>
"""


def construire(sortie: pathlib.Path) -> list[pathlib.Path]:
    """Ecrit le site complet dans `sortie`. Rend la liste des fichiers."""
    manquantes = set(PAGES) - set(CORPS_DE_PAGE)
    if manquantes:
        raise SystemExit(
            f"pages declarees sans fonction de corps : {sorted(manquantes)}")
    if not (FORMULAIRE_URL.startswith("https://script.google.com/macros/s/")
            and FORMULAIRE_URL.endswith("/exec")):
        raise SystemExit(
            "FORMULAIRE_URL n'est pas l'adresse d'un Google Apps Script "
            "deploye (https://script.google.com/macros/s/.../exec). Voir "
            "site/google/LISEZMOI.md. La construction refuse de publier un "
            "formulaire qui n'enverrait rien.")

    ecrits: list[pathlib.Path] = []
    sortie.mkdir(parents=True, exist_ok=True)

    css = sortie / "klastos.css"
    css.write_text(charte.feuille(), encoding="utf-8")
    ecrits.append(css)

    racine = sortie / "index.html"
    racine.write_text(redirection(), encoding="utf-8")
    ecrits.append(racine)

    # Le domaine servi. Voir la constante DOMAINE : GitHub Pages le
    # reclame a chaque deploiement, donc il appartient a la construction.
    cname = sortie / "CNAME"
    cname.write_text(DOMAINE + "\n", encoding="utf-8")
    ecrits.append(cname)

    # PLUS DE `_redirects`. Il servait a Netlify, que le site a quitte ;
    # Firebase Hosting ne le lit pas. Le choix de la langue a la racine
    # se fait desormais dans `redirection()`.

    # ROBOTS ET PLAN DU SITE. Ils manquaient, et leur absence a eu une
    # consequence visible : Google affichait « nous voudrions effectuer
    # une description ici mais le site ne nous en laisse pas la
    # possibilite ».
    #
    # La cause n'etait pas chez nous - le domaine servait encore la page
    # d'attente du registrar, qui porte un `noindex` et un robots.txt
    # fermant. Mais un site sans robots.txt ni plan laisse le moteur
    # redecouvrir les douze pages a tatons, langue par langue. Les ecrire
    # abrege l'attente et dit explicitement ce qui est public.
    robots = sortie / "robots.txt"
    robots.write_text(
        "# KLASTOS21 - site vitrine. Tout est public.\n"
        "User-agent: *\n"
        "Allow: /\n"
        f"\nSitemap: https://{DOMAINE}/sitemap.xml\n", encoding="utf-8")
    ecrits.append(robots)

    # Le plan declare les DEUX langues de chaque page comme alternatives
    # l'une de l'autre. Sans cela, le moteur traite les versions
    # francaise et anglaise comme deux pages concurrentes sur le meme
    # sujet, et n'en montre qu'une au hasard.
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
              ' xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for langue in contenu.LANGUES:
        for page in PAGES + PAGES_LEGALES + PAGES_ANNEXES:
            lignes.append("  <url>")
            lignes.append(f"    <loc>https://{DOMAINE}/{langue}/{page}.html</loc>")
            for autre in contenu.LANGUES:
                lignes.append(
                    f'    <xhtml:link rel="alternate" hreflang="{autre}"'
                    f' href="https://{DOMAINE}/{autre}/{page}.html"/>')
            lignes.append("  </url>")
    lignes.append("</urlset>")
    plan = sortie / "sitemap.xml"
    plan.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    ecrits.append(plan)

    # Pas de traitement Jekyll : le site est deja construit, et Jekyll
    # ignorerait tout dossier commencant par un tiret bas.
    nojekyll = sortie / ".nojekyll"
    nojekyll.write_text("", encoding="utf-8")
    ecrits.append(nojekyll)

    # Declinaisons de la marque. Elles sont COPIEES depuis `site/marque`,
    # qui est leur source, et non deposees a la main dans la sortie : une
    # construction neuve doit porter ses favicons, sinon le site n'en a que
    # sur la machine ou quelqu'un les a poses un jour. Un test de liens
    # morts l'a attrape.
    # La table de la demonstration n'est PAS ecrite a cote des pages :
    # elle est inseree dans la page d'accueil elle-meme. Un fichier
    # separe serait une copie que personne ne lit et qui derive.
    # Voir `console()`.

    if MARQUE_SOURCE.is_dir():
        cible = sortie / "marque"
        cible.mkdir(exist_ok=True)
        for fichier in sorted(MARQUE_SOURCE.glob("*.png")):
            copie = cible / fichier.name
            copie.write_bytes(fichier.read_bytes())
            ecrits.append(copie)

    for langue in contenu.LANGUES:
        dossier = sortie / langue
        dossier.mkdir(exist_ok=True)
        for page in PAGES:
            corps = CORPS_DE_PAGE[page](langue)
            chemin = dossier / f"{page}.html"
            chemin.write_text(page_complete(page, langue, corps),
                              encoding="utf-8")
            ecrits.append(chemin)

        chemin = dossier / "validation.html"
        chemin.write_text(
            page_complete("validation", langue, page_validation(langue)),
            encoding="utf-8")
        ecrits.append(chemin)

        for page in PAGES_LEGALES:
            chemin = dossier / f"{page}.html"
            chemin.write_text(
                page_complete(page, langue, page_legale(page, langue)),
                encoding="utf-8")
            ecrits.append(chemin)

        # L'accuse de reception vit HORS de `PAGES` : il ne doit paraitre
        # ni dans la navigation, ni dans le pied, ni au plan du site. On
        # n'y arrive que par un envoi de formulaire, et une page de
        # remerciement trouvee par un moteur ne vaut rien a personne.
        merci = dossier / "merci.html"
        merci.write_text(
            page_complete("merci", langue, page_merci(langue)),
            encoding="utf-8")
        ecrits.append(merci)

    # LA PAGE D'ERREUR VIT A LA RACINE, et pas dans un dossier de
    # langue : Netlify la sert pour n'importe quelle adresse inconnue,
    # y compris celles qui n'ont pas de langue. C'est aussi elle que
    # voit un visiteur dont l'envoi de formulaire n'aboutit pas.
    introuvable = sortie / "404.html"
    introuvable.write_text(page_introuvable(), encoding="utf-8")
    ecrits.append(introuvable)
    return ecrits


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="construire",
        description="Genere le site vitrine KLASTOS21.")
    p.add_argument("--sortie", default=None,
                   help="dossier de sortie (defaut : site/public)")
    args = p.parse_args(argv)

    defaut = pathlib.Path(__file__).resolve().parent / "public"
    sortie = pathlib.Path(args.sortie) if args.sortie else defaut
    ecrits = construire(sortie)
    print(f"{len(ecrits)} fichiers ecrits dans {sortie}")
    for f in ecrits:
        print(f"  {f.relative_to(sortie)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
