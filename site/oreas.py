"""
Les chiffres du bulletin OREAS affiches sur le site, LUS DANS LE MOTEUR.

POURQUOI CE MODULE EXISTE
-------------------------
Le site affichait un lot « 2026-RA-04871 » dont les chiffres (Ni 12,4 %,
Co 8,1 %, ecart de bouclage 10,35 %...) etaient ecrits a la main et ne
correspondaient a aucun fichier du depot. Audit du 29 novembre 2026.

Ils sont remplaces par le bulletin reel du materiau de reference OREAS
(`data/exemples/bulletin_reel_OREAS_brut.csv`, provenance documentee a
cote), analyse par le service qui produit les rapports clients. Si le
moteur change, le site change avec lui a la construction suivante, comme
pour la console (voir `demo.py`).

Configuration : provenance NON DECLAREE, non attestee (decision du 30
novembre 2026). Personne n'a atteste la provenance de ce materiau ; la
declarer attestee excluait LCO et LMO et changeait tous les resultats.
Tirages et graine : les valeurs par defaut du service.
"""

from __future__ import annotations

import functools
import pathlib

from klastos.service import Analyse, Demande, analyser

import demo

BULLETIN = (pathlib.Path(__file__).resolve().parent.parent
            / "data" / "exemples" / "bulletin_reel_OREAS_brut.csv")
PROVENANCE = "non_declaree"

#: Les quatre grandeurs de la figure : (cle de texte, cle du moteur).
_FIGURE = (
    ("index.figure.ni", "el_Ni"),
    ("index.figure.co", "el_Co"),
    ("index.figure.nmc", "NMC811"),
    ("index.figure.lfp", "LFP"),
)


@functools.lru_cache(maxsize=1)
def analyse() -> Analyse:
    return analyser(Demande(bulletin=BULLETIN, provenance=PROVENANCE,
                            attestee=False, exemple=True))


def _resultat(cle: str):
    for r in analyse().incertitude.results:
        if r.key == cle:
            return r
    raise KeyError(f"grandeur absente du rapport OREAS : {cle!r}")


def _pct(x: float) -> float:
    return round(100.0 * x, 1)


def grandeurs() -> tuple[tuple[str, float, float, str], ...]:
    """
    (cle, bas, haut, statut) pour la figure, comme le rapport les affiche :
    une grandeur identifiable et etroite est un trait a sa mediane ; une
    grandeur identifiable mais large est « mal determinee » ; une grandeur
    non identifiable est un domaine compatible. Bornes : `total_*`, celles
    du rapport client (klastos/report.py).
    """
    sortie = []
    for texte, cle in _FIGURE:
        r = _resultat(cle)
        if not r.identifiable:
            statut = "domaine"
        elif cle.startswith("el_"):
            statut = "determine"
        else:
            statut = "mal"
        if statut == "determine":
            v = _pct(r.median)
            sortie.append((texte, v, v, statut))
        else:
            sortie.append((texte, _pct(r.total_lower),
                           _pct(r.total_upper), statut))
    return tuple(sortie)


def verdict() -> dict:
    """Les lignes chiffrees du verdict de la page Rapport."""
    a = analyse()
    totaux = [r for r in a.incertitude.results if r.key.startswith("el_")]
    elements = tuple(r.key[3:] for r in totaux)
    cles = a.phases_retenues
    # Phases determinees : le critere exact de la console (espace nul).
    etat = demo._etat(cles, elements)
    determinees = [c for i, c in enumerate(cles) if etat["f"] >> i & 1]
    # « Determinee » et « mal determinee » : le classement est celui du
    # RAPPORT (statut `ferme` ou `ferme_large`), pas un seuil d'ici.
    statuts = {ligne.label: ligne.status for s in a.rapport.sections
               for ligne in s.rows}
    fermes = [c for c in determinees
              if statuts.get(_resultat(c).label) == "ferme"]
    cloture = a.incertitude.meta["closure"]
    return {
        "totaux": (sum(r.identifiable for r in totaux), len(totaux)),
        "phases": (len(fermes), len(cles)),
        "mal": len(determinees) - len(fermes),
        "degenerescence": a.systeme.degeneracy,
        "inexpliquee": round(
            100.0 * a.incertitude.meta["masse_inexpliquee"], 2),
        "statut_bouclage": cloture.status,
        "opposable": a.demande.attestee and not a.rapport.is_demo,
    }


#: Empreinte SHA-256 documentee dans bulletin_reel_OREAS_source.md. La
#: construction la recalcule et s'arrete si le fichier a change.
SHA256_DOCUMENTE = ("fb7fab6f2d106e8d6a5b78518c56f02e3617d51a37791c0c19921fa"
                    "4506e9364")


def statut_document(langue: str) -> str:
    """L'estampille, puis le statut, tels que le moteur les ecrit."""
    from klastos import i18n
    r = analyse().rapport
    statut = i18n.t(f"rapport.statut.{r.meta['statut']}.titre", langue)
    return statut.rstrip(".")


def estampille(langue: str) -> str:
    from klastos import i18n
    return i18n.t(f"rapport.{analyse().rapport.estampille}.page", langue)


def validation() -> dict:
    """
    Ce que la page Validation affiche, LU dans le depot et le moteur :
    empreinte du fichier, elements retenus et ignores, valeurs certifiees
    face a la reconstitution du moteur, bouclage. Aucun chiffre saisi.
    """
    import hashlib
    # Le fichier remis a des fins de ligne CRLF ; le depot les normalise
    # en LF (.gitattributes), et la CI Linux recoit donc la forme LF. On
    # ramene en CRLF avant de hacher : meme empreinte partout, celle du
    # fichier remis.
    brut = (BULLETIN.read_bytes().replace(b"\r\n", b"\n")
            .replace(b"\n", b"\r\n"))
    empreinte = hashlib.sha256(brut).hexdigest()
    if empreinte != SHA256_DOCUMENTE:
        raise SystemExit(
            "le fichier OREAS ne correspond plus a l'empreinte documentee : "
            "la page Validation decrirait un autre fichier.")
    a = analyse()
    c = a.incertitude.meta["central"]
    ignores = [w for w in a.lecture.warnings if "ignor" in str(w).lower()]
    lignes = [(el, 100.0 * c.b_input[i], 100.0 * c.b_fitted[i])
              for i, el in enumerate(c.elements)
              if el in a.lecture.measured_elements]
    return {
        "sha256": empreinte,
        "retenus": len(lignes),
        "ignores": len(ignores),
        "lignes": lignes,
        "bouclage": round(100.0 * a.incertitude.meta["closure"].total, 2),
        "statut_bouclage": a.incertitude.meta["closure"].status,
        "hors_modele": round(
            100.0 * sum(a.incertitude.meta["hors_modele"].values()), 2),
        "inexpliquee": round(
            100.0 * a.incertitude.meta["masse_inexpliquee"], 2),
    }
