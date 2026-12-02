"""
KLASTOS21 - Illustrations techniques, dessinees plutot que photographiees.

POURQUOI CE MODULE EXISTE
-------------------------
Le site demandait des images de black mass et de batteries avant broyage.
Cinq banques libres ont ete fouillees - Unsplash, Pexels, Pixabay,
Wikimedia Commons, Openverse - et chaque candidat verifie un par un. Le
resultat est sans appel :

  - les seules bonnes images sont payantes : metal broye en benne et
    cellules Li-ion sont sous licence Unsplash+ ou Getty ;
  - les images libres montrent le MAUVAIS MATERIAU - piles alcalines
    Varta et Philips, batteries de demarrage au plomb, figurines
    miniatures, rendus 3D.

La raison est structurelle. La black mass est photographiee dans des
usines privees, par les entreprises qui la manipulent et par la presse
specialisee. Personne ne place ces photos sous licence libre.

Or une pile alcaline sur un site de black mass, c'est une photo de
charbon sur un site de minerai de fer : l'interlocuteur le voit
immediatement. Sur un produit dont tout l'argument est « ce que le
bulletin prouve », c'est le pire endroit ou mentir.

On dessine donc, et on assume le dessin : ces illustrations ne se font
pas passer pour des photographies.

CE QU'ELLES ONT EN COMMUN AVEC LE RESTE
---------------------------------------
SVG ecrit a la main, aucune bibliotheque, aucune requete, aucun fichier
image. Les couleurs viennent des jetons de la charte. La texture
granulaire est tiree au sort, mais avec une GRAINE FIXE : deux
constructions du site donnent le meme dessin, sinon le depot
changerait a chaque `git diff` sans raison.
"""

from __future__ import annotations

import math
import random

import figure
import oreas

# --------------------------------------------------------------------------
# La texture de black mass
# --------------------------------------------------------------------------
#: Graine du tirage. FIXE, et c'est le point : une texture retiree a
#: chaque construction ferait apparaitre un diff dans le depot a chaque
#: `python site/construire.py`, et le site publie ne serait jamais deux
#: fois le meme.
GRAINE = 21

#: Nombre de grains. Une premiere version en posait 460, gros et clairs :
#: le rendu ressemblait a un CIEL ETOILE, pas a une poudre. Il en faut
#: beaucoup, petits, et surtout groupes.
#: Deuxieme correction : 1 300 grains fins et espaces lisaient encore
#: comme un ciel. Il faut qu'ils SE RECOUVRENT pour former une matiere -
#: une black mass est une masse dense et mate, pas des particules
#: eparses sur du noir.
GRAINS = 2300

#: Foyers d'agglomeration. C'est ce qui separe une poudre d'un bruit
#: uniforme : les grains se touchent et forment des amas. Sans eux, la
#: repartition au hasard donne une trame de television.
FOYERS = 54

#: Part des grains tires autour d'un foyer, le reste etant disperse.
PART_AMAS = 0.72

#: Trois tailles, et leur part. Une poudre reelle n'est pas monodisperse,
#: mais les fines dominent largement - d'ou des calibres resserres par
#: rapport a la premiere version.
CALIBRES: tuple[tuple[float, float, float], ...] = (
    (1.1, 2.4, 0.62),      # fines
    (2.4, 4.0, 0.31),      # intermediaires
    (4.0, 6.0, 0.07),      # agglomerats
)


def _grains(largeur: float, hauteur: float, graine: int = GRAINE) -> str:
    """
    Un champ de grains, tire au sort mais reproductible.

    L'opacite passe par TROIS CLASSES et non par un attribut : la charte
    interdit les couleurs en dur, et une opacite inline echapperait au
    theme sombre comme au changement de palette.
    """
    rng = random.Random(graine)
    foyers = [(rng.uniform(0, largeur), rng.uniform(0, hauteur))
              for _ in range(FOYERS)]
    out = []
    for _ in range(GRAINS):
        tirage = rng.random()
        cumul = 0.0
        for mini, maxi, part in CALIBRES:
            cumul += part
            if tirage <= cumul:
                r = rng.uniform(mini, maxi)
                break
        else:
            r = rng.uniform(*CALIBRES[0][:2])

        if rng.random() < PART_AMAS:
            fx, fy = rng.choice(foyers)
            x = fx + rng.gauss(0.0, 22.0)
            y = fy + rng.gauss(0.0, 15.0)
        else:
            x = rng.uniform(0, largeur)
            y = rng.uniform(0, hauteur)
        x = min(max(x, r), largeur - r)
        y = min(max(y, r), hauteur - r)

        tier = "a" if r < 2.4 else ("b" if r < 4.0 else "c")
        # Balise auto-fermante et classe unique : le champ compte plus
        # de mille grains, et chaque caractere economise y pese mille
        # fois. Le poids transfere reste de toute facon derisoire une
        # fois compresse - 11 Ko pour 99 Ko bruts - mais un depot se
        # lit aussi.
        out.append(f'<circle class="ill-grain-{tier}" '
                   f'cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>')
    return "".join(out)


ECH_L, ECH_H = 320, 262
ECH_CHAMP = 170
#: Le titre se posait a `ECH_CHAMP + 2`, donc a cheval sur le
#: champ sombre. Il lui faut sa propre ligne de base.
ECH_TITRE = ECH_CHAMP + 24


def echantillon(langue: str, textes) -> str:
    """
    Une fiche d'echantillon : le champ de poudre, et son etiquette.

    ELLE RESSEMBLE A CE QU'ELLE EST. Un sachet de pulpe pose sur une
    paillasse, avec son numero de lot - pas une photographie truquee.
    L'etiquette ne porte que ce que le bulletin donne : le reste s'ecrit
    « non communiquee », dans un contour creux et neutre.
    """
    lignes = [
        ("ech.lot", "ech.lot.valeur"),
        ("ech.granulo", "ech.granulo.valeur"),
        ("ech.humidite", "ech.humidite.valeur"),
    ]

    def valeur(cle: str, y: int) -> str:
        texte = textes(cle, langue)
        if cle == "ech.lot.valeur":
            return (f'<text class="ill-val" x="{ECH_L - 16}" y="{y}" '
                    f'text-anchor="end">{texte}</text>')
        # IBM Plex Mono : 0,6 em par caractere, en 11 px.
        large = len(texte) * 6.6 + 14
        return (f'<rect class="ill-pastille" x="{ECH_L - 16 - large:.1f}" '
                f'y="{y - 11.5}" width="{large:.1f}" height="15" rx="7.5">'
                f'</rect><text class="ill-val ill-val-absente" '
                f'x="{ECH_L - 23}" y="{y}" text-anchor="end">{texte}</text>')

    etiquette = "".join(
        f'<text class="ill-cle" x="16" y="{ECH_TITRE + 22 + k * 17}">'
        f'{textes(cle, langue)}</text>'
        f'{valeur(val, ECH_TITRE + 22 + k * 17)}'
        for k, (cle, val) in enumerate(lignes))

    return (
        f'<svg class="illustration ill-echantillon" '
        f'viewBox="0 0 {ECH_L} {ECH_H}" role="img" '
        f'aria-label="{textes("ech.alt", langue)}">'
        f'<rect class="ill-cadre" x="0.5" y="0.5" width="{ECH_L - 1}" '
        f'height="{ECH_H - 1}" rx="5"></rect>'
        f'<clipPath id="ill-champ"><rect x="1" y="1" '
        f'width="{ECH_L - 2}" height="{ECH_CHAMP}" rx="4"></rect></clipPath>'
        f'<g clip-path="url(#ill-champ)">'
        f'<rect class="ill-fond" x="0" y="0" width="{ECH_L}" '
        f'height="{ECH_CHAMP}"></rect>'
        f'{_grains(ECH_L, ECH_CHAMP)}'
        f'</g>'
        f'<line class="ill-filet" x1="0" y1="{ECH_CHAMP}" x2="{ECH_L}" '
        f'y2="{ECH_CHAMP}"></line>'
        f'<text class="ill-titre" x="16" y="{ECH_TITRE}">'
        f'{textes("ech.titre", langue)}</text>'
        f'{etiquette}'
        f'</svg>'
    )


# --------------------------------------------------------------------------
# Le module batterie, en vue eclatee
# --------------------------------------------------------------------------
MOD_L, MOD_H = 320, 190

#: Marge gauche, qui loge les etiquettes. ELLE EST UNE CONSTANTE
#: pour que le test la LISE au lieu de la supposer : une premiere
#: version du test ecrivait 98 en dur, et ne voyait donc pas qu'on
#: etait redescendu a 74 - la valeur qui coupait « Collecteur Al ».
MOD_MARGE = 98.0

#: Les couches d'un module a cellules souples, de haut en bas. Nom de
#: cle, hauteur, et s'il s'agit d'un empilement.
COUCHES: tuple[tuple[str, float, int], ...] = (
    ("mod.boitier", 14, 1),
    ("mod.collecteur", 8, 1),
    ("mod.cellules", 11, 4),
    ("mod.collecteur2", 8, 1),
    ("mod.boitier2", 14, 1),
)


def module(langue: str, textes) -> str:
    """
    Un module a cellules souples, separe en couches.

    POURQUOI CETTE FORME. C'est la ou part la black mass : les
    collecteurs de cuivre et d'aluminium partent avec elle en fines,
    et c'est pourquoi le modele les porte comme phases. La vue eclatee
    montre d'ou viennent les quatorze colonnes de la matrice.
    """
    y = 26.0
    pieces, reperes = [], []
    marge = MOD_MARGE
    largeur = MOD_L - marge - 20
    for cle, hauteur, n in COUCHES:
        if n == 1:
            pieces.append(
                f'<rect class="ill-piece" x="{marge}" y="{y:.1f}" '
                f'width="{largeur}" height="{hauteur}" rx="2.5"></rect>')
        else:
            ep = (hauteur - (n - 1) * 2.0) / n
            for k in range(n):
                pieces.append(
                    f'<rect class="ill-piece ill-cellule" x="{marge + 6}" '
                    f'y="{y + k * (ep + 2.0):.1f}" width="{largeur - 12}" '
                    f'height="{ep:.1f}" rx="1.5"></rect>')
        milieu = y + hauteur / 2
        reperes.append(
            f'<line class="ill-amorce" x1="{marge - 8}" y1="{milieu:.1f}" '
            f'x2="{marge - 2}" y2="{milieu:.1f}"></line>'
            f'<text class="ill-repere" x="{marge - 13}" '
            f'y="{milieu + 3.5:.1f}" text-anchor="end">'
            f'{textes(cle, langue)}</text>')
        y += hauteur + 22.0

    return (
        f'<svg class="illustration ill-module" viewBox="0 0 {MOD_L} {MOD_H}" '
        f'role="img" aria-label="{textes("mod.alt", langue)}">'
        f'<text class="ill-titre ill-titre-haut" x="0" y="12">'
        f'{textes("mod.titre", langue)}</text>'
        f'{"".join(pieces)}{"".join(reperes)}'
        f'</svg>'
    )


# --------------------------------------------------------------------------
# L'apercu du rapport
# --------------------------------------------------------------------------
#: Proportions d'une page A4 (1 : 1,414), a l'echelle du site.
APE_L, APE_H = 300, 424

#: Bord gauche et droit du contenu de la page.
APE_MARGE = 22

#: Fin de l'axe des grandeurs, en pourcentage de masse. LA MEME que celle
#: de la figure d'accueil (`construire.AXE_MAX`) : les quatre grandeurs
#: s'y lisent sur une echelle commune, c'est toute la demonstration.
#: 60 et non plus 50 : la borne haute du NMC 811 d'OREAS depasse 50 %.
APE_AXE = figure.AXE

#: Les quatre grandeurs de la figure d'accueil. C'EST LEUR SEULE SOURCE :
#: la figure (`construire.page_index`), l'apercu ci-dessous et l'image de
#: partage (`site/partage.py`) les lisent ici. Trois copies finiraient par
#: dire trois choses sur la meme page. Elles sont LUES DANS LE MOTEUR, sur
#: le bulletin OREAS : voir `oreas.py`.
APE_GRANDEURS: tuple[tuple[str, float, float, str], ...] = oreas.grandeurs()


def pourcent(bas: float, haut: float, langue: str) -> str:
    """Une valeur ou une plage, a la typographie de la langue."""
    def nombre(v: float) -> str:
        texte = f"{v:g}"
        return texte.replace(".", ",") if langue == "fr" else texte
    corps = nombre(bas) if bas == haut else f"{nombre(bas)} – {nombre(haut)}"
    return f"{corps} %" if langue == "fr" else f"{corps}%"


def apercu(langue: str, textes) -> str:
    """
    La premiere page d'un rapport, dessinee.

    C'EST LA PHOTO PRODUIT DU SITE. Les sites de la filiere montrent leurs
    usines ; nous n'en avons pas, et une photo d'usine empruntee mentirait
    sur ce que nous vendons. Ce que nous vendons est ce document : on le
    montre donc, en dessin assume, avec les grandeurs de la figure
    d'accueil. Les lignes grises tiennent lieu de texte courant, elles ne
    pretendent pas en contenir.
    """
    g = APE_MARGE
    largeur = APE_L - 2 * g
    bouclage = oreas.verdict()["statut_bouclage"]
    morceaux = [
        f'<rect class="ape-page" x="0.5" y="0.5" width="{APE_L - 1}" '
        f'height="{APE_H - 1}" rx="3"></rect>',
        f'<text class="ape-marque" x="{g}" y="34">KLASTOS21</text>',
        f'<text class="ape-lot" x="{APE_L - g}" y="34" text-anchor="end">'
        f'{textes("ech.lot.valeur", langue)}</text>',
        f'<line class="ape-filet" x1="{g}" y1="46" x2="{APE_L - g}" '
        f'y2="46"></line>',
        f'<text class="ape-titre" x="{g}" y="76">'
        f'{textes("apercu.titre", langue)}</text>',
        # Le verdict : texte ET couleur suivent le statut du moteur. Vert,
        # bouclage accepte ; ambre, bouclage en alerte.
        f'<g class="ape-etat-{bouclage}">'
        f'<rect class="ape-verdict" x="{g}" y="94" width="{largeur}" '
        f'height="50"></rect>',
        f'<line class="ape-verdict-filet" x1="{g + 1.5}" y1="94" '
        f'x2="{g + 1.5}" y2="144"></line>',
        # La VRAIE premiere page : le statut du document, puis son motif.
        f'<text class="ape-statut" x="{g + 14}" y="114">'
        f'{oreas.statut_document(langue)}</text>',
        f'<text class="ape-estampille" x="{APE_L - g}" y="158" '
        f'text-anchor="end">{oreas.estampille(langue)}</text>',
        f'<text class="ape-verdict-texte" x="{g + 14}" y="132">'
        f'{textes(f"apercu.verdict.{bouclage}", langue)}</text></g>',
    ]

    # Les quatre grandeurs. Le nom au-dessus, la piste en dessous : sur
    # une page de 300 de large, nom et piste cote a cote ne tiennent pas.
    y = 176.0
    for cle, bas, haut, statut in APE_GRANDEURS:
        morceaux.append(figure.grandeur(
            textes(cle, langue), pourcent(bas, haut, langue), bas, haut,
            statut, g, y, largeur))
        y += 41.0

    # Le texte courant, en lignes grises de longueurs variees. Longueurs
    # FIXES : un tirage au sort ferait changer le site a chaque
    # construction, pour la meme raison que la graine des grains.
    for k, part in enumerate((1.0, 0.92, 0.97, 0.6, 1.0, 0.84)):
        morceaux.append(
            f'<rect class="ape-ligne" x="{g}" y="{y + 6 + k * 13:.0f}" '
            f'width="{largeur * part:.0f}" height="5" rx="1"></rect>')

    return (
        f'<svg class="illustration ill-apercu" viewBox="0 0 {APE_L} {APE_H}" '
        f'role="img" aria-label="{textes("apercu.alt", langue)}">'
        f'{"".join(morceaux)}'
        f'</svg>'
    )


# --------------------------------------------------------------------------
# Les figures completes : dessin, lecture, source, valeurs
# --------------------------------------------------------------------------

def _valeurs(langue: str, textes) -> list[list[str]]:
    return [[textes(cle, langue), pourcent(bas, haut, langue),
             textes(f"index.tri.{statut}.nom", langue)]
            for cle, bas, haut, statut in APE_GRANDEURS]


def _entetes(langue: str, textes, *cles: str) -> list[str]:
    return [textes(f"fig.col.{c}", langue) for c in cles]


def figure_accueil(langue: str, textes) -> str:
    """Les quatre grandeurs du meme bulletin, sur une echelle commune."""
    largeur, marge = 360, 4
    utile = largeur - 2 * marge
    # L'ECHELLE EN TETE : en bas, elle se lisait loin de la premiere barre.
    corps = ""
    for v in (0, 20, 40, 60):
        x = marge + utile * v / figure.AXE
        ancre = "start" if v == 0 else "end" if v == 60 else "middle"
        corps += (f'<text class="g-echelle" x="{x:.1f}" y="12" '
                  f'text-anchor="{ancre}">{pourcent(v, v, langue)}</text>')
    corps += "".join(
        figure.grandeur(textes(cle, langue), pourcent(bas, haut, langue),
                        bas, haut, statut, marge, 40 + 48 * k, utile)
        for k, (cle, bas, haut, statut) in enumerate(APE_GRANDEURS))
    bas_axe = 30 + 48 * len(APE_GRANDEURS)
    nmc = next(g for g in APE_GRANDEURS if g[0] == "index.figure.nmc")
    return figure.cadre(
        figure.svg("g-accueil", largeur, bas_axe + 8,
                   textes("fig.accueil.alt", langue), corps),
        langue, textes, "accueil",
        _entetes(langue, textes, "grandeur", "valeur", "etat"),
        _valeurs(langue, textes), "graphe-accueil", tableau_visible=False,
        bas=pourcent(nmc[1], nmc[1], "en").rstrip("%"),
        haut=pourcent(nmc[2], nmc[2], langue))


def figure_apercu(langue: str, textes) -> str:
    bouclage = oreas.verdict()["statut_bouclage"]
    verdict = textes(f"apercu.verdict.{bouclage}", langue)
    return figure.cadre(
        apercu(langue, textes), langue, textes, "apercu",
        _entetes(langue, textes, "grandeur", "valeur", "etat"),
        _valeurs(langue, textes), "offre-apercu graphe-papier",
        tableau_visible=False,
        verdict=verdict[0].lower() + verdict[1:])


def figure_echantillon(langue: str, textes) -> str:
    return figure.cadre(
        echantillon(langue, textes), langue, textes, "echantillon",
        _entetes(langue, textes, "grandeur", "valeur"),
        [[textes(f"ech.{c}", langue), textes(f"ech.{c}.valeur", langue)]
         for c in ("lot", "granulo", "humidite")])


def figure_module(langue: str, textes) -> str:
    return figure.cadre(
        module(langue, textes), langue, textes, "module",
        _entetes(langue, textes, "rang", "couche"),
        [[str(k), textes(cle, langue)]
         for k, (cle, _, _) in enumerate(COUCHES, 1)])
