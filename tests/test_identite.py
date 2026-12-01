"""
L'identite du rapport, l'epreuve, et sa mise en page a l'impression.
"""

import dataclasses
import datetime as dt
import pathlib
import re

import pytest

from klastos import i18n, identite, pdf
from klastos.market import demo_payable_terms
from klastos.render_html import LIGNES_INSECABLES, to_html
from klastos.report import SECTION_FERMES, SECTION_MAL_DETERMINEES
from klastos.service import Demande, analyser, charger_prix

RACINE = pathlib.Path(__file__).resolve().parent.parent
EX = RACINE / "data" / "exemples"
JOUR = dt.date(2026, 11, 5)
B = dict(bulletin=EX / "Bulletin_reel_OREAS 2.csv", tirages=30,
         provenance="vehicule_electrique", attestee=True, client="Essai",
         emis_le=JOUR)


def _a(**kw):
    return analyser(Demande(**{**B, **kw}))


def _prix():
    return dict(prix=charger_prix(EX / "bareme_client.csv"),
                termes=dataclasses.replace(
                    demo_payable_terms()["cif_coree_sud"], as_of=JOUR,
                    validated=True))


def _code(**kw):
    return _a(**kw).rapport.meta["numero"].split("-")[2]


# ==========================================================================
# 1. Le numero
# ==========================================================================

def test_le_format_et_l_alphabet():
    assert len(identite.ALPHABET) == len(set(identite.ALPHABET)) == 32
    assert not set("ILOU") & set(identite.ALPHABET)
    n = _a().rapport.meta["numero"]
    assert re.fullmatch(rf"K21-20261105-[{identite.ALPHABET}]{{6}}", n)


@pytest.mark.parametrize("kw", [
    dict(), dict(emis_le=dt.date(2026, 11, 6)), dict(langue="en"),
    dict(revision=1)], ids=str)
def test_ni_date_ni_langue_ni_revision_dans_le_code(kw):
    assert _code(**kw) == _code()


@pytest.mark.parametrize("kw", [
    dict(client="Autre"), dict(graine=1), dict(tirages=31),
    dict(attestee=False), dict(lot_id="L2"), dict(humidite=1.0),
    dict(bulletin=EX / "bulletin_reel_OREAS_brut.csv"), _prix()],
    ids=lambda k: next(iter(k)))
def test_toute_entree_change_le_code(kw):
    assert _code(**kw) != _code()


def test_la_version_change_le_code(monkeypatch):
    avant = _code()
    monkeypatch.setattr(identite, "VERSION", "9.9.9")
    assert _code() != avant


def test_le_contenu_d_un_fichier_compte_pas_son_chemin(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    for p in (a, b):
        p.write_bytes((EX / "drx_coherent.csv").read_bytes())
    kw = dict(bulletin=EX / "bulletin_coherent.csv")
    assert _code(drx=a, **kw) == _code(drx=b, **kw) != _code(**kw)


def test_la_revision_se_lit_en_suffixe():
    assert _a(revision=2).rapport.meta["numero"].endswith("-R2")


def test_la_tracabilite_dit_ce_que_le_code_permet_et_rien_de_plus():
    r = _a().rapport
    texte = next(x for x in r.traceability if _code() in x)
    assert "en le comparant à une nouvelle exécution" in texte
    assert any(identite.VERSION in x for x in r.traceability)


def test_la_version_est_celle_du_projet():
    assert f'version = "{identite.VERSION}"' in (
        RACINE / "pyproject.toml").read_text(encoding="utf-8")


# ==========================================================================
# 2. L'epreuve
# ==========================================================================

@pytest.mark.parametrize("langue", ["fr", "en"])
@pytest.mark.parametrize("client", ["", "   "])
def test_sans_client_le_document_est_une_epreuve(langue, client):
    r = _a(client=client, langue=langue).rapport
    titre = i18n.t("rapport.epreuve.titre", langue)
    assert titre in r.to_markdown()
    html = to_html(r)
    assert titre in html.split("</style>")[1]
    # Sur CHAQUE page : la marge la repete.
    assert i18n.t("rapport.epreuve.page", langue) in html.split("</style>")[0]


def test_avec_client_rien_ne_dit_epreuve():
    assert "PREUVE" not in to_html(_a().rapport)


def test_epreuve_et_opposable_jamais_ensemble():
    kw = dict(bulletin=EX / "bulletin_reel_OREAS_brut.csv", **_prix())
    assert _a(**kw).rapport.meta["statut"] == "opposable"
    r = _a(client="", **kw).rapport
    assert r.meta["statut"] == "non_opposable"
    assert r.meta["motifs"] == ["sans_client"]
    assert "Valorisation opposable" not in to_html(r)


def test_le_nom_du_fichier_n_est_qu_en_tracabilite():
    html = to_html(_a().rapport)
    assert html.count("Bulletin_reel_OREAS 2") == 1
    assert "non renseignée" in html


# ==========================================================================
# 3. Aucune grandeur perdue, aucune valeur trompeuse
# ==========================================================================

@pytest.mark.parametrize("kw", [dict(), dict(provenance="deee"),
                                dict(attestee=False)], ids=str)
def test_toute_grandeur_est_dans_un_tableau_de_valeurs(kw):
    a = _a(tirages=100, **kw)
    vus = [r.label for s in a.rapport.sections
           if s.cle in (SECTION_FERMES, SECTION_MAL_DETERMINEES,
                        "ventilation") for r in s.rows]
    attendus = [r.label for r in a.incertitude.results]
    assert sorted(vus) == sorted(attendus)


def test_l_avertissement_compte_la_liste_des_tableaux():
    a = _a(tirages=200)
    lignes = [r for s in a.rapport.sections
              if s.cle in (SECTION_FERMES, SECTION_MAL_DETERMINEES)
              for r in s.rows if r.status == "ferme_large"]
    texte = next(w for w in a.rapport.warnings if "mal déterminée" in w)
    assert texte.startswith(f"{len(lignes)} ")
    assert all(r.label in texte for r in lignes)


def test_crochets_et_precision_parlent_du_meme_intervalle():
    for r in _a().incertitude.results:
        if r.identifiable and r.median:
            assert f"{r.total_upper * 100:.2f}]" in r.format_value()


def test_au_dela_de_cent_pour_cent_pas_de_valeur_centrale():
    a = _a(tirages=200)
    s = a.rapport.section(SECTION_MAL_DETERMINEES)
    assert {x.label.split(" (")[0] for x in s.rows} == {"NCA", "NMC 532"}
    assert all("[" not in x.value and x.point is None for x in s.rows)


@pytest.mark.parametrize("attestee, dit", [
    (True, "déjà été prise en compte"), (False, "attestation de provenance")])
def test_la_note_1_une_seule_fois(attestee, dit):
    md = _a(attestee=attestee).rapport.to_markdown()
    assert md.count("Note 1.") == 1
    assert dit in md[md.index("Note 1."):md.index("Note 1.") + 400]


# ==========================================================================
# 4. L'impression, sans l'option qui coupe les en-tetes du navigateur
# ==========================================================================

@pytest.mark.skipif(not pdf.pdf_disponible(), reason="aucun navigateur")
def test_les_marges_de_page_sont_les_notres():
    """
    Une page dont le HAUT ou le BAS n'est pas declare reprend l'adresse du
    fichier et l'heure du navigateur : c'est ce qu'un client avait recu.
    """
    css = to_html(_a().rapport).split("</style>")[0]
    page = css[css.index("@page"):]
    for coin in ("@top-left", "@bottom-left", "@bottom-right"):
        assert coin in page
    assert "counter(page)" in page and "counter(pages)" in page
    assert "__" not in page[:600]


def test_un_petit_tableau_ne_se_coupe_pas_et_un_grand_annonce_sa_suite():
    r = _a(tirages=100).rapport
    html = to_html(r)
    for s in r.sections:
        bloc = html[html.find(f"<h2>{s.title}</h2>"):].split("</section>")[0]
        if not s.rows or "<table" not in bloc or s.cle == "diagnostic":
            continue
        if len(s.rows) < LIGNES_INSECABLES or s.cle == "reduire":
            assert 'class="entier"' in bloc and "suite-t" not in bloc, s.cle
        else:
            assert f"{s.title} (suite)" in bloc, s.cle


# ==========================================================================
# 5. La demonstration est un mode nomme, pas une exception silencieuse
# ==========================================================================

@pytest.mark.parametrize("langue", ["fr", "en"])
def test_la_demonstration_s_estampille(langue):
    html = to_html(_a(client="", exemple=True, langue=langue).rapport)
    assert i18n.t("rapport.exemple.titre", langue) in html.split("</style>")[1]
    assert i18n.t("rapport.exemple.page", langue) in html.split("</style>")[0]
    assert i18n.t("rapport.epreuve.titre", langue) not in html


@pytest.mark.parametrize("client", ["", "Essai"])
def test_une_demonstration_n_est_jamais_opposable(client):
    r = _a(client=client, exemple=True, **_prix(),
           bulletin=EX / "bulletin_reel_OREAS_brut.csv").rapport
    assert (r.meta["statut"], r.meta["motifs"]) == ("non_opposable",
                                                   ["exemple"])


@pytest.mark.parametrize("langue", ["fr", "en"])
def test_l_accueil_affiche_l_estampille_et_le_statut(langue):
    import sys
    sys.path.insert(0, str(RACINE / "site"))
    import oreas
    assert oreas.analyse().rapport.estampille == "exemple"
    assert oreas.estampille(langue) == i18n.t("rapport.exemple.page", langue)
    assert oreas.statut_document(langue) + "." == i18n.t(
        "rapport.statut.non_opposable.titre", langue)


def test_l_estampille_de_demonstration_ne_ment_pas():
    """Elle affirme « materiau de reference certifie »."""
    with pytest.raises(ValueError):
        _a(exemple=True, bulletin=EX / "bulletin_coherent.csv")


@pytest.mark.parametrize("langue, dit", [
    ("fr", "Prix illustratifs : la valorisation ne porte aucun statut"),
    ("en", "Illustrative prices: the valuation carries no defensible status")])
def test_un_document_de_demonstration_nomme_la_cause(langue, dit):
    p = dataclasses.replace(_prix()["prix"], is_production_source=False)
    r = _a(prix=p, termes=_prix()["termes"], autoriser_demo=True,
           langue=langue).rapport
    assert r.meta["statut"] == "demonstration"
    md = r.to_markdown()
    assert dit in md
    assert "not defensible" not in md


def test_un_controle_force_ne_parle_pas_de_prix():
    """Rien n'y serait repare par de vrais prix : on ne le promet pas."""
    r = _a(**_prix(), autoriser_demo=True, seuil_rejet=.05,
           bulletin=EX / "Bulletin_reel_OREAS 2.csv").rapport
    assert r.meta["statut"] == "demonstration"
    assert "Prix illustratifs" not in r.to_markdown()
