"""
La conclusion de premiere page, la suite a donner, et le critere d'alerte.
"""

import dataclasses
import datetime as dt
import pathlib
import re

import pytest

from klastos import conclusion, i18n
from klastos.market import demo_payable_terms
from klastos.render_html import to_html
from klastos.service import Demande, analyser, charger_prix

RACINE = pathlib.Path(__file__).resolve().parent.parent
EX = RACINE / "data" / "exemples"
OREAS = EX / "bulletin_reel_OREAS_brut.csv"
OREAS2 = EX / "Bulletin_reel_OREAS 2.csv"
COHERENT = EX / "bulletin_coherent.csv"
JOUR = dt.date(2026, 11, 5)
PRIX = dict(prix=charger_prix(EX / "bareme_client.csv"), emis_le=JOUR,
            termes=dataclasses.replace(demo_payable_terms()["cif_coree_sud"],
                                       as_of=JOUR, validated=True))
VE = dict(provenance="vehicule_electrique", attestee=True)
COMPLET = [e for e in conclusion.MESURABLES if e != "O"]


def _a(**kw):
    return analyser(Demande(**{**dict(bulletin=OREAS2, tirages=30), **kw}))


CAS = [dict(), dict(bulletin=OREAS), dict(**VE), dict(**VE, **PRIX),
       dict(bulletin=COHERENT, **PRIX), dict(langue="en"),
       dict(langue="en", **VE, **PRIX)]


# ==========================================================================
# 1. Des consequences, jamais un conseil
# ==========================================================================

INTERDITS = re.compile(
    r"\b(achet\w*|achat\w*|vend\w*|vente\w*|paye[rz]|payez|paiement|"
    r"recommand\w*|conseill\w*|opportun\w*|devriez|"
    r"buy\w*|purchas\w*|sell\w*|sale|pay|paid|recommend\w*|advis\w*|"
    r"should)\b", re.I)


def test_aucun_texte_de_conclusion_ne_conseille_la_transaction():
    vus = 0
    for cle, e in i18n.CATALOGUE.items():
        if cle.startswith("rapport.conclusion."):
            for texte in e.values():
                vus += 1
                assert not INTERDITS.search(texte), (cle, texte)
    assert vus > 30


@pytest.mark.parametrize("kw", CAS)
def test_aucune_phrase_rendue_ne_conseille_la_transaction(kw):
    for _, lignes in _a(**kw).rapport.meta["conclusion"].blocs():
        for x in lignes:
            assert not INTERDITS.search(x), x
            assert "{" not in x


# ==========================================================================
# 2. La place : page 1, et la derniere section
# ==========================================================================

@pytest.mark.parametrize("kw", CAS)
def test_la_conclusion_est_sous_les_bandeaux_et_avant_les_metriques(kw):
    html = to_html(_a(**kw).rapport).split("</style>")[1]
    assert html.rindex('class="banniere') < html.index('class="conclusion"') \
        < html.index('class="verdict"') < html.index('class="tuiles"')
    assert len(_a(**kw).rapport.meta["conclusion"].blocs()) == 4


@pytest.mark.parametrize("kw", CAS)
def test_le_document_se_termine_sur_la_suite_a_donner(kw):
    r = _a(**kw).rapport
    titre = i18n.t("rapport.section.suite", r.langue)
    html, md = to_html(r).split("</style>")[1], r.to_markdown()
    assert html.rindex("<h2>") == html.index(f"<h2>{titre}</h2>")
    assert md.rindex("## ") == md.index(f"## {titre}")


# ==========================================================================
# 3. Ce que disent les quatre blocs
# ==========================================================================

def test_oreas_2_dit_ce_qui_a_ete_demande():
    c = _a(tirages=200).rapport.meta["conclusion"]
    assert "Cathodes totales : 20.89 – 30.83 %, borné des deux côtés." in \
        c.etabli
    assert c.etabli[0].startswith("10 teneurs fermes")
    # Un agregat qui va presque de zero a son maximum n'est pas « etabli ».
    assert not any("Bloc NMC" in x for x in c.etabli)
    jamais = next(x for x in c.indetermine if "n'y changera rien" in x)
    for g in ("NMC 111", "NMC 532", "NMC 622", "NMC 811", "NCA", "LCO",
              "LMO"):
        assert f"{g} 0 – " in jamais
    assert [x.split(",")[0].split(" :")[0] for x in c.leviers] == [
        "Attestation de provenance", "DRX",
        "Meilleur laboratoire ou réplicats", "À ne pas commander pour cela"]
    assert "directions libres de 4 à 2" in c.leviers[0]
    assert "dosage de O" in c.leviers[-1]
    assert "n'est pas soutenable" in c.consequences[0]


def test_n_y_changera_rien_ne_se_promet_que_si_c_est_vrai():
    """Le dosage d'oxygene resserre LFP et LiPF6 : pas de phrase pour eux."""
    c = _a().rapport.meta["conclusion"]
    jamais = next(x for x in c.indetermine if "n'y changera rien" in x)
    assert "LFP" not in jamais and "électrolyte" not in jamais
    vaines = {r.key for s in _a().incertitude.meta["scenarios"]
              for r in s.useless_rows}
    assert "LFP" not in vaines and "NMC811" in vaines


def test_un_bulletin_incomplet_ne_promet_pas_que_rien_n_y_changera():
    lignes = {f"{e} (%)": v for e, v in zip(
        ("Li", "Ni", "Mn", "Co", "Al", "Fe", "Cu", "C"),
        ("1.81", "9.19", "2.84", "2.97", "4.57", "0.87", "0.56", "54.2"))}
    c = _a(bulletin=None, lignes=lignes).rapport.meta["conclusion"]
    assert not any("n'y changera rien" in x for x in c.indetermine)
    assert any(x.startswith("Doser ensemble P, F") for x in c.leviers)
    assert not any("dosage de P" in x for x in c.leviers)


@pytest.mark.parametrize("cles", [
    _ for _ in (["NMC111", "NMC532", "NMC622", "NMC811", "NCA", "LFP", "LMO",
                 "LCO", "C_total", "Cu_metal", "Al_metal", "PVDF", "LiPF6",
                 "Fe_metal"],)])
def test_un_dosage_declare_vain_n_apporte_vraiment_rien(cles):
    """Verifie par un calcul independant du rang, pas par le code teste."""
    import numpy as np
    from klastos.phases import stoichiometry_matrix

    def rang(els, sans=None):
        ks = [k for k in cles if k != sans]
        A, _, _ = stoichiometry_matrix(phase_keys=ks, elements=els)
        return np.linalg.matrix_rank(A)

    def determinees(els):
        # Une phase est determinee si la retirer fait perdre un rang.
        return {k for k in cles if rang(els) > rang(els, sans=k)}
    utiles, apres, seuls = conclusion.dosages(cles, COMPLET)
    assert utiles == []
    assert seuls == {"O": sorted(determinees([*COMPLET, "O"])
                                 - determinees(COMPLET))}
    assert conclusion.insolubles(cles) == set(cles) - determinees(
        conclusion.MESURABLES)
    assert apres == len(cles) - rang(COMPLET)


def test_l_hydrogene_n_est_jamais_propose():
    assert "H" not in conclusion.MESURABLES
    for kw in CAS:
        for x in _a(**kw).rapport.meta["conclusion"].leviers:
            assert not re.search(r"\bH\b", x), x


def test_attestee_l_attestation_n_est_plus_un_levier():
    assert not any("Attestation" in x for x in
                   _a(**VE).rapport.meta["conclusion"].leviers)


# ==========================================================================
# 4. L'alerte porte sur la masse inexpliquee
# ==========================================================================

@pytest.mark.parametrize("bulletin, statut", [(OREAS, "ok"),
                                              (OREAS2, "alerte"),
                                              (COHERENT, "alerte")])
@pytest.mark.parametrize("kw", [dict(), VE])
def test_l_alerte_suit_la_masse_inexpliquee(bulletin, statut, kw):
    a = _a(bulletin=bulletin, **kw)
    assert a.incertitude.meta["closure"].status == statut
    assert bool(a.rapport.meta["alerte_bouclage"]) is (statut == "alerte")


def test_le_seuil_n_a_pas_bouge():
    from klastos.solver import CLOSURE_ALERT
    assert CLOSURE_ALERT == 0.06


def test_le_rejet_reste_sur_l_ecart():
    from klastos.report import ReportRefused
    with pytest.raises(ReportRefused):
        _a(bulletin=OREAS, seuil_rejet=.05)


@pytest.mark.parametrize("bulletin", [OREAS, OREAS2])
def test_la_masse_hors_modele_se_lit_meme_sans_alerte(bulletin):
    """Une teneur gonflee y eteindrait l'alerte : elle doit se voir."""
    a = _a(bulletin=bulletin)
    assert "hors du modèle : " in a.rapport.to_markdown()
    assert any("hors du modèle" in n
               for n in a.rapport.section("diagnostic").notes)
    assert "Dosés par le laboratoire mais hors du modèle" in \
        to_html(a.rapport).split("</style>")[1].split("<section>")[0]


# ==========================================================================
# 5. Lisibilite
# ==========================================================================

@pytest.mark.parametrize("langue, dit", [("fr", "Adéquation du modèle (alerte dès 0.9)"),
                                         ("en", "Model fit (alert from 0.9)")])
def test_l_adequation_porte_son_echelle(langue, dit):
    assert dit in to_html(_a(langue=langue).rapport)


def test_les_degres_de_liberte_ne_sont_ecrits_qu_une_fois_en_tete():
    tete = to_html(_a().rapport).split("</style>")[1].split("<section>")[0]
    assert tete.lower().count("degrés de liberté") == 1


def test_les_tirages_sont_en_tracabilite():
    r = _a().rapport
    assert not any("irages" in x.label for x in r.section("diagnostic").rows)
    assert "Incertitude propagée par 30 tirages." in r.traceability
