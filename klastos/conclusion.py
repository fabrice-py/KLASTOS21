"""
KLASTOS21 - La conclusion de premiere page, et la suite a donner.

QUATRE BLOCS, AUCUN CALCUL NOUVEAU SUR LE LOT
---------------------------------------------
Ce que le bulletin etablit, ce qu'il ne determine pas, ce qui leverait
l'indetermination, ce qui en decoule. Tout vient de grandeurs deja
calculees, ou de l'algebre de la matrice des phases : aucune estimation.

DES CONSEQUENCES, JAMAIS UN CONSEIL
-----------------------------------
Aucune phrase ne porte sur l'opportunite d'acheter, de vendre ou de payer.
« Un prix fonde sur une hypothese de grade n'est pas soutenable » est un
constat ; « nous recommandons de... » nous engagerait. Un test le verrouille
dans les deux langues.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import i18n
from .elements import ELEMENTS
from .identifiability import degeneracy_dimension, null_space
from .phases import GROUP_NMC, PHASES, stoichiometry_matrix
from .provenance import PROVENANCE_PROFILES, ProvenanceDeclaration

#: Un agregat est « borne » si son maximum ne depasse pas deux fois son
#: minimum. En dessous, dire qu'il est « etabli » serait exagere : 0,76 -
#: 29,18 % ne l'est pas, 20,89 - 30,83 % l'est.
RAPPORT_BORNE = 2.0

#: Sous cette teneur, une borne basse vaut « zero » : elle s'imprime 0.00.
ZERO = 5e-5

#: L'HYDROGENE N'EST PAS UN LEVIER. Sur le papier il separe le liant ; en
#: pratique il pese quelques centiemes de pour-cent, et l'humidite en
#: apporte davantage. Le proposer serait vendre une mesure qui ne dira rien.
MESURABLES: list[str] = [e for e in ELEMENTS if e != "H"]

_TOL = 1e-9

#: Les teneurs affichees les premieres.
EN_TETE = ("Ni", "Co", "Li", "Mn")


@dataclass
class Conclusion:
    etabli: list[str] = field(default_factory=list)
    indetermine: list[str] = field(default_factory=list)
    leviers: list[str] = field(default_factory=list)
    consequences: list[str] = field(default_factory=list)
    #: (element, teneur), dans l'ordre d'affichage.
    teneurs: list[tuple[str, str]] = field(default_factory=list)

    def blocs(self) -> list[tuple[str, list[str]]]:
        return [(c, getattr(self, c)) for c in
                ("etabli", "indetermine", "leviers", "consequences")
                if getattr(self, c)]


def _determinees(cles: list[str], elements: list[str]) -> set[str]:
    """Les phases que ces dosages determinent : ligne nulle du noyau."""
    A, _, _ = stoichiometry_matrix(phase_keys=cles, elements=elements)
    N = null_space(A)
    if N.size == 0:
        return set(cles)
    return {c for c, ligne in zip(cles, N) if np.abs(ligne).max() < _TOL}


def _directions(cles: list[str], elements: list[str]) -> int:
    A, _, _ = stoichiometry_matrix(phase_keys=cles, elements=elements)
    return degeneracy_dimension(A)


def dosages(cles: list[str], doses: list[str]
            ) -> tuple[list[str], int, dict[str, list[str]]]:
    """
    Ce qu'un dosage de plus apporterait : (a faire ensemble, directions
    libres apres, {element: phases determinees}).

    Les elements de ROUTINE manquants se jugent ENSEMBLE : seuls, P et F ne
    determinent rien ; a deux, ils levent des directions. L'oxygene se juge
    apres eux. Une liste vide dit au client de ne pas depenser.
    """
    routine = [e for e in MESURABLES if e not in doses and e != "O"]
    base = [e for e in MESURABLES if e in doses or e in routine]
    # Un element qui ne leve rien, les autres etant doses, ne sert a rien.
    utiles = [e for e in routine if _directions(cles, base)
              < _directions(cles, [x for x in base if x != e])]
    seuls = {e: [] for e in routine if e not in utiles}
    if "O" not in doses:
        seuls["O"] = sorted(_determinees(cles, [*base, "O"])
                            - _determinees(cles, base))
    return utiles, _directions(cles, base), seuls


def insolubles(cles: list[str]) -> set[str]:
    """Les phases qu'aucun bulletin, oxygene compris, ne determine."""
    return set(cles) - _determinees(cles, MESURABLES)


def degres_par_profil(doses: list[str]) -> dict[str, int]:
    """Les directions libres restantes, pour chaque profil attestable."""
    out = {}
    for cle in PROVENANCE_PROFILES:
        d = ProvenanceDeclaration(profile_key=cle, attested=True)
        if not d.atteste_effectivement:
            continue
        retenues, _, _ = d.resolve()
        out[cle] = _directions(retenues, doses)
    return out


def _court(r) -> str:
    """« NMC 811 » et non « NMC 811 (LiNi0.8Mn0.1Co0.1O2) »."""
    return r.label.split(" (")[0]


def _plage(r, lg: str) -> str:
    return (f"{i18n.nombre(r.total_lower * 100, '.2f', lg)} – "
            f"{i18n.nombre(r.total_upper * 100, '.2f', lg)} %")


def conclure(uncertainty, cles: list[str], doses: list[str], attestee: bool,
             statut: str, valuation, motifs: list[str],
             lg: str) -> Conclusion:
    def t(cle: str, **champs) -> str:
        return i18n.t(f"rapport.conclusion.{cle}", lg, **champs)

    c = Conclusion()
    res = uncertainty.results
    d = uncertainty.degeneracy

    # --- 1. Ce que ce bulletin etablit -----------------------------------
    teneurs = [r for r in res if r.key.startswith("el_") and r.identifiable
               and r.well_determined]
    if teneurs:
        # Les metaux payables d'abord, le reste dans l'ordre du bulletin.
        c.teneurs = sorted(
            ((r.key[3:], f"{i18n.nombre(r.median * 100, '.2f', lg)}") for r in teneurs),
            key=lambda x: (EN_TETE.index(x[0]) if x[0] in EN_TETE
                           else len(EN_TETE)))
        c.etabli.append(t("teneurs", n=len(teneurs), liste=", ".join(
            f"{el} {v}" for el, v in c.teneurs)))
    fermes = [r for r in res if not r.key.startswith("el_")
              and r.identifiable and r.well_determined]
    if fermes:
        c.etabli.append(t("phases", liste=", ".join(
            f"{_court(r)} {i18n.nombre(r.median * 100, '.2f', lg)} %" for r in fermes)))
    for r in res:
        if (r.block == "ferme_attendu" and not r.identifiable
                and r.total_lower > ZERO
                and r.total_upper <= RAPPORT_BORNE * r.total_lower):
            c.etabli.append(t("agregat", nom=_court(r), plage=_plage(r, lg)))

    # --- 2. Ce qu'il ne determine pas ------------------------------------
    ouvertes = [r for r in res if r.key in cles and not r.identifiable
                and r.total_lower <= ZERO]
    jamais = insolubles(cles)
    # « N'Y CHANGERA RIEN » EST UNE PROMESSE : elle ne vaut que si le
    # bulletin est complet et si le dosage d'oxygene, simule, ne resserre
    # rien. Les autres restent ouvertes, sans cette phrase.
    complet = all(e in doses for e in MESURABLES if e != "O")
    vaines = {r.key for s in uncertainty.meta.get("scenarios", [])
              if s.element == "O" for r in s.useless_rows}
    sans = [r for r in ouvertes if complet and r.key in jamais
            and ("O" in doses or r.key in vaines)]
    avec = [r for r in ouvertes if r not in sans]

    def liste(rs) -> str:
        return ", ".join(f"{_court(r)} 0 – {i18n.nombre(r.total_upper * 100, '.2f', lg)} %"
                         for r in sorted(rs, key=lambda x: -x.total_upper))
    if sans:
        c.indetermine.append(t("jamais", liste=liste(sans)))
    if avec:
        c.indetermine.append(f"{liste(avec)}.")
    larges = [r for r in res if r.domaine_seul]
    if larges:
        c.indetermine.append(t("trop_large", liste=", ".join(
            f"{_court(r)} " + ("0" if r.total_lower <= ZERO else
                               f"{i18n.nombre(r.total_lower * 100, '.2f', lg)}")
            + f" – {i18n.nombre(r.total_upper * 100, '.2f', lg)} %"
            for r in sorted(larges, key=lambda x: -x.total_upper))))

    # --- 3. Ce qui leverait l'indetermination, par rendement et cout -----
    if d > 0:
        if not attestee:
            restes = sorted(set(degres_par_profil(doses).values()))
            if restes and restes[0] < d:
                c.leviers.append(t("attestation", avant=d, apres=(
                    str(restes[0]) if len(restes) == 1
                    else t("plage", bas=restes[0], haut=restes[-1]))))
            else:
                c.leviers.append(t("attestation_seule"))
        c.leviers.append(t("drx", n=d))
    elif not attestee:
        c.leviers.append(t("attestation_seule"))
    reductibles = [r for r in res if r.identifiable and not r.well_determined
                   or (r.key.startswith("el_") and r.total_width >= 0.015)]
    if reductibles:
        c.leviers.append(t("laboratoire", liste=", ".join(
            r.key[3:] if r.key.startswith("el_") else _court(r)
            for r in sorted(reductibles, key=lambda x: -x.total_width)[:4])))
    if d > 0:
        utiles, apres, seuls = dosages(cles, doses)
        if utiles:
            c.leviers.append(t("dosage_groupe", liste=", ".join(utiles),
                               avant=d, apres=apres))
        noms = {r.key: _court(r) for r in res}
        for e, gagnees in seuls.items():
            if gagnees:
                c.leviers.append(t("dosage", element=e, liste=", ".join(
                    noms.get(g, g) for g in gagnees)))
        vains = [e for e, g in seuls.items() if not g]
        if vains:
            c.leviers.append(t("inutiles", liste=", ".join(vains)))

    # --- 4. Ce qui en decoule --------------------------------------------
    grades = [r for r in ouvertes
              if PHASES.get(r.key, {}).get("group") == GROUP_NMC]
    if grades:
        pire = max(grades, key=lambda r: r.total_upper)
        c.consequences.append(t("grade", nom=_court(pire),
                                haut=f"{i18n.nombre(pire.total_upper * 100, '.2f', lg)}"))
    if valuation is None:
        c.consequences.append(t("sans_prix"))
    else:
        c.consequences.append(t(
            "valeur", plage=valuation.format_gross(lg),
            masse=f"{i18n.nombre(valuation.meta['masse_inexpliquee'] * 100, '.2f', lg)}"))
    if statut and statut != "opposable":
        c.consequences.append(t("non_opposable", motifs=" ".join(
            i18n.t(f"rapport.statut.motif.{m}", lg) for m in motifs)))
    return c
