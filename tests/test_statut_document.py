"""
Le statut du document, en premiere page.

Le site promet « aucun rapport opposable sans attestation de provenance ».
Avant le 30 novembre 2026, rien dans le moteur ne l'imposait : un rapport
sans attestation sortait sans aucune mention, et une cotation datee d'un an
en avance etait acceptee comme fraiche.
"""

import dataclasses
import functools
import tempfile
import datetime as dt
import pathlib

import pytest

from klastos.market import StalePriceError, demo_payable_terms, demo_price_set
from klastos.phases import stoichiometry_matrix
from klastos.providers import USGS_ATTRIBUTION
from klastos.render_html import to_html
from klastos.service import Demande, analyser, charger_prix

MELANGE = {"NMC622": .45, "C_total": .36, "Cu_metal": .05, "Al_metal": .05,
           "PVDF": .03, "LiPF6": .01, "Fe_metal": .02, "LFP": .03}

RACINE = pathlib.Path(__file__).resolve().parent.parent
JOUR = dt.date(2026, 11, 5)
CLIENT = charger_prix(RACINE / "data" / "exemples" / "bareme_client.csv")
TERMES = dataclasses.replace(demo_payable_terms()["cif_coree_sud"],
                             as_of=JOUR, validated=True)
PUBLIC = dataclasses.replace(CLIENT, is_production_source=False,
                             origin=USGS_ATTRIBUTION, label="USGS")


def _rapport(prix=CLIENT, termes=TERMES, **kw):
    base = dict(bulletin=_conforme(),
                provenance="vehicule_electrique", attestee=True, tirages=30,
                emis_le=JOUR)
    return analyser(Demande(prix=prix, termes=termes, **{**base, **kw})).rapport


@functools.lru_cache
def _conforme(sans=()):
    # Un bulletin CONFORME, calcule depuis un melange qui somme a 1. Aucun
    # bulletin du depot ne boucle sous 6 % : celui-ci est simule, et ne
    # sert qu'aux tests.
    A, els, _ = stoichiometry_matrix(phase_keys=list(MELANGE))
    b = A @ [*MELANGE.values()]
    paires = [(f"{el} (%)", f"{100 * v:.4f}") for el, v in zip(els, b)
              if el not in "OH" and el not in sans]
    f = pathlib.Path(tempfile.mkdtemp()) / "conforme.csv"
    f.write_text(",".join(k for k, _ in paires) + chr(10)
                 + ",".join(v for _, v in paires), encoding="utf-8")
    return f


def _jeu(**kw):
    return dataclasses.replace(CLIENT, prices={
        m: dataclasses.replace(p, **kw) for m, p in CLIENT.prices.items()})


def test_toutes_les_conditions_reunies_le_document_est_opposable():
    r = _rapport()
    assert r.meta["statut"] == "opposable" and r.meta["motifs"] == []
    assert "Valorisation opposable" in to_html(r)


@pytest.mark.parametrize("kw", [
    dict(attestee=False),
    # Une case cochee sur un profil qui n'atteste rien ne compte pas.
    dict(provenance="non_declaree"),
    dict(prix=None, termes=None, attestee=False),
    dict(termes=dataclasses.replace(TERMES, validated=False)),
])
def test_une_seule_condition_manquante_et_le_document_le_dit_en_tete(kw):
    r = _rapport(**kw)
    assert r.meta["statut"] == "non_opposable" and r.meta["motifs"]
    html = to_html(r)
    assert 0 < html.index("Document non opposable") < html.index("<section>")
    md = r.to_markdown()
    assert 0 < md.index("NON OPPOSABLE") < md.index("## ")
    assert "Valorisation opposable" not in html


def test_des_moyennes_publiques_donnent_une_valorisation_indicative():
    r = _rapport(prix=PUBLIC, autoriser_demo=True)
    assert r.meta["statut"] == "indicatif" and r.is_demo
    html = to_html(r)
    assert "Valorisation indicative, non opposable" in html
    assert "monstration" not in html


def test_un_instantane_de_demonstration_reste_une_demonstration():
    r = _rapport(prix=demo_price_set(), autoriser_demo=True)
    assert r.meta["statut"] == "demonstration" and r.is_demo


def test_un_controle_force_marque_le_document():
    r = _rapport(bulletin=COHERENT, seuil_rejet=0.01, autoriser_demo=True)
    assert r.meta["statut"] == "demonstration" and r.is_demo


def test_des_prix_perimes_toleres_ne_sont_jamais_opposables():
    r = _rapport(prix=_jeu(as_of=JOUR - dt.timedelta(30)),
                 autoriser_demo=True)
    assert r.meta["statut"] == "indicatif"


@pytest.mark.parametrize("age, accepte", [(0, True), (7, True), (8, False),
                                          (-1, False)])
def test_les_bornes_de_date_d_une_cotation(age, accepte):
    prix = _jeu(as_of=JOUR - dt.timedelta(age))
    if accepte:
        assert _rapport(prix=prix).meta["statut"] == "opposable"
    else:
        with pytest.raises(StalePriceError):
            _rapport(prix=prix)


@pytest.mark.parametrize("ou", ["prix", "termes"])
def test_une_date_future_est_refusee_meme_en_demonstration(ou):
    demain = JOUR + dt.timedelta(1)
    kw = (dict(prix=_jeu(as_of=demain)) if ou == "prix"
          else dict(termes=dataclasses.replace(TERMES, as_of=demain)))
    with pytest.raises(StalePriceError, match="apres l'analyse"):
        _rapport(autoriser_demo=True, **kw)


@pytest.mark.parametrize("langue, titre", [("fr", "Prix utilisés"),
                                           ("en", "Prices used")])
def test_l_annexe_des_prix_porte_tout_ce_que_le_client_paie(langue, titre):
    r = _rapport(langue=langue)
    lignes = r.meta["prix_utilises"]
    assert {p["metal"] for p in lignes} == set(TERMES.payables)
    for doc in (to_html(r), r.to_markdown()):
        assert titre in doc
        annexe = doc.split(titre)[-1]
        for p in lignes:
            for x in (p["reference"], p["date"].isoformat(), p["source"],
                      f"{p['valeur']:,.0f} {p['unite']}"):
                assert x in annexe, x

# ==========================================================================
# Le statut DECOULE du diagnostic
# ==========================================================================

COHERENT = RACINE / "data/exemples/bulletin_coherent.csv"
OREAS = RACINE / "data/exemples/bulletin_reel_OREAS_brut.csv"


@pytest.mark.parametrize("bulletin", [COHERENT, OREAS])
def test_un_bouclage_en_alerte_n_est_jamais_opposable(bulletin):
    r = _rapport(bulletin=bulletin)
    assert r.meta["statut"] == "non_opposable"
    assert r.meta["motifs"] == ["bouclage"]
    html = to_html(r)
    assert "Bouclage en alerte." in html
    assert "Pour le rendre opposable" in html
    assert "Pour le rendre opposable" in r.to_markdown()


def test_un_seuil_relache_a_la_main_ne_rend_pas_opposable():
    r = _rapport(bulletin=COHERENT, seuil_alerte=0.19)
    assert r.section("diagnostic").rows[0].severity == "ok"
    assert r.meta["motifs"] == ["bouclage"]


@pytest.mark.parametrize("severite", ["alerte", "rejet", "inconnue"])
@pytest.mark.parametrize("cle", ["diagnostic_bouclage", "diagnostic_residu",
                                 "une_ligne_ajoutee_demain", ""])
def test_toute_ligne_de_diagnostic_en_alerte_interdit_opposable(
        cle, severite):
    from klastos.report import (ReportRow, ReportSection,
                                _diagnostics_en_alerte, _statut_document)
    from klastos import i18n
    v = analyser(Demande(bulletin=_conforme(), prix=CLIENT, termes=TERMES,
                         provenance="vehicule_electrique", attestee=True,
                         tirages=30, emis_le=JOUR)).valorisation
    s = ReportSection(title="", rows=[
        ReportRow(label="", value="", severity="ok"),
        ReportRow(label="", value="", cle=cle, severity=severite)])
    statut, motifs = _statut_document(v, True, _diagnostics_en_alerte(s),
                                      False)
    assert statut == "non_opposable" and len(motifs) == 1
    for lg in ("fr", "en"):
        assert i18n.t(f"rapport.statut.motif.{motifs[0]}", lg)
        assert i18n.t(f"rapport.statut.remede.{motifs[0]}", lg,
                      seuil="6", ecart="9") if motifs[0] == "bouclage"             else i18n.t(f"rapport.statut.remede.{motifs[0]}", lg)


@pytest.mark.parametrize("attestee", [True, False])
@pytest.mark.parametrize("seuil", [0.0001, 0.06, 0.15])
@pytest.mark.parametrize("bulletin", ["conforme", "coherent", "oreas"])
def test_le_document_ne_contredit_jamais_son_diagnostic(
        bulletin, seuil, attestee):
    b = {"conforme": _conforme(), "coherent": COHERENT,
         "oreas": OREAS}[bulletin]
    r = _rapport(bulletin=b, seuil_alerte=seuil, attestee=attestee)
    alerte = any(x.severity not in ("", "ok", "neutre")
                 for x in r.section("diagnostic").rows)
    vert = "banniere-ok" in to_html(r).split("</style>")[1]
    assert vert == (r.meta["statut"] == "opposable")
    assert not (vert and alerte)
    assert vert or r.meta["motifs"]


def test_le_remede_nomme_les_elements_que_le_bulletin_ne_donne_pas():
    r = _rapport(bulletin=_conforme(sans=("P", "F")), seuil_alerte=0.0001)
    assert any(": P, F." in x or ": F, P." in x for x in r.meta["remedes"])
