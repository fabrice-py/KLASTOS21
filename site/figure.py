"""
KLASTOS21 - Le composant dont heritent tous les graphiques du site.

Il porte ce que chaque graphique doit avoir, pour qu'aucun ne puisse s'en
passer : une description lue par les lecteurs d'ecran, une legende qui dit
la LECTURE et non le sujet, une source datee, et les valeurs en texte.

UNE SEULE CONVENTION DE FORME
-----------------------------
    trait fin plein          grandeur determinee
    bande creuse tiretee     grandeur mal determinee
    bande creuse             domaine compatible

La FORME dit la determination, la couleur dit le verdict. Un graphique
n'emprunte donc aucune couleur d'etat, sauf la ou il dessine un verdict.

Les couleurs sont des variables CSS (`--g-…`, dans la charte), redefinies
sur fond sombre. Aucune n'est ecrite ici.
"""

from __future__ import annotations

from html import escape

#: Fin de l'axe des grandeurs, en % de masse : le NMC 811 d'OREAS depasse 50.
AXE = 60.0


def svg(classe: str, largeur: float, hauteur: float, alt: str,
        corps: str) -> str:
    return (f'<svg class="{classe}" viewBox="0 0 {largeur} {hauteur}" '
            f'role="img" aria-label="{alt}">{corps}</svg>')


def marque(statut: str, x_bas: float, x_haut: float, y: float) -> str:
    """Le trait ou la bande d'une grandeur, sur une piste centree en `y`."""
    # Bornes : un domaine court (LFP, 0 - 2,3 %) se lisait comme un
    # artefact. Deux taquets le donnent pour ce qu'il est, un intervalle.
    taquets = "".join(
        f'<line class="g-taquet" x1="{x:.1f}" y1="{y - 9:.0f}" '
        f'x2="{x:.1f}" y2="{y + 9:.0f}"></line>' for x in (x_bas, x_haut))
    if statut == "determine":
        return (f'<rect class="ape-trait g-trait" x="{x_bas - 1:.1f}" '
                f'y="{y - 7:.0f}" width="2" height="14"></rect>')
    return (f'<rect class="ape-bande g-bande g-bande-{statut}" '
            f'x="{x_bas:.1f}" y="{y - 6:.0f}" '
            f'width="{x_haut - x_bas:.1f}" height="12"></rect>' + taquets)


def grandeur(nom: str, valeur: str, bas: float, haut: float, statut: str,
             x: float, y: float, largeur: float) -> str:
    """Une grandeur : le nom, la valeur, et sa marque sur la piste."""
    piste = y + 16
    return (f'<text class="g-nom" x="{x}" y="{y:.0f}">{nom}</text>'
            f'<text class="g-val" x="{x + largeur}" y="{y:.0f}" '
            f'text-anchor="end">{valeur}</text>'
            f'<line class="g-grille" x1="{x}" y1="{piste:.0f}" '
            f'x2="{x + largeur}" y2="{piste:.0f}"></line>'
            + marque(statut, x + largeur * bas / AXE,
                     x + largeur * haut / AXE, piste))


def tableau(entetes: list[str], lignes: list[list[str]]) -> str:
    """Les valeurs du graphique, en texte."""
    return ('<div class="defilant"><table class="tableau"><thead><tr>'
            + "".join(f"<th>{escape(h)}</th>" for h in entetes)
            + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in l)
                      + "</tr>" for l in lignes)
            + "</tbody></table></div>")


def cadre(dessin: str, langue: str, textes, cle: str, entetes: list[str],
          lignes: list[list[str]], classe: str = "", tableau_visible: bool = True,
          a_cote: str = "", **champs: str) -> str:
    """
    La figure complete. `cle` nomme les textes : `fig.<cle>.lecture` et
    `fig.<cle>.source`. Il n'existe pas de chemin pour poser un graphique
    sans legende, sans source ou sans valeurs en texte.

    Le tableau des valeurs est VISIBLE : plus aucun depliant sur le site
    (2 decembre 2026). `a_cote` se place a sa droite, dans la largeur libre.
    """
    lecture = textes(f"fig.{cle}.lecture", langue)
    for nom, valeur in champs.items():
        lecture = lecture.replace(f"[{nom}]", valeur)
    return (f'<figure class="graphe {classe}">'
            f'<div class="defilant">{dessin}</div>'
            f'<figcaption>{escape(lecture)}'
            f'<span class="graphe-source">'
            f'{escape(textes(f"fig.{cle}.source", langue))}</span>'
            f'</figcaption>'
            + ((f'<div class="graphe-pied">'
                f'<div class="graphe-donnees">{tableau(entetes, lignes)}'
                f'</div>{a_cote}</div>') if tableau_visible and a_cote
               else f'<div class="graphe-donnees">'
                    f'{tableau(entetes, lignes)}</div>' if tableau_visible
               else "") + '</figure>')
