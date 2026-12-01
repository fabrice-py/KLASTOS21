"""
Le site affiche le bulletin OREAS, lu dans le moteur (site/oreas.py).

L'ancien lot « 2026-RA-04871 » portait des chiffres ecrits a la main
qu'aucun fichier du depot ne reproduisait (audit du 29 novembre 2026). Ces
tests empechent son retour et verifient que les chiffres affiches sont
ceux du moteur.
"""

from __future__ import annotations

import pathlib
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import construire      # noqa: E402
import contenu         # noqa: E402
import oreas           # noqa: E402


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_oreas")
    construire.construire(sortie)
    return sortie


def test_le_verdict_est_coherent():
    v = oreas.verdict()
    assert v["totaux"][0] == v["totaux"][1] > 0
    assert 0 <= v["phases"][0] <= v["phases"][1]
    assert v["degenerescence"] >= 0
    # Personne n'a atteste la provenance de ce materiau.
    assert not oreas.analyse().demande.attestee
    assert not v["opposable"]
    # Les textes accordent « phase » au singulier.
    assert v["phases"][0] == 1 and v["mal"] <= 1


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_aucune_page_ne_parle_de_l_ancien_lot(site, langue):
    for page in (site / langue).glob("*.html"):
        html = page.read_text(encoding="utf-8")
        for interdit in ("04871", "authentique", "genuine",
                         "{phases}", "{deg}", "{totaux}", "{n_phases}",
                         "{ignores}"):
            assert interdit not in html, f"{page.name} : {interdit}"


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_l_accueil_affiche_les_chiffres_du_moteur(site, langue):
    v = oreas.verdict()
    html = (site / langue / "index.html").read_text(encoding="utf-8")
    assert f'data-compteur="{v["phases"][0]}"' in html
    assert f'data-compteur="{v["degenerescence"]}"' in html


def test_le_rapport_affiche_l_ecart_du_moteur(site):
    v = oreas.verdict()
    html = (site / "fr" / "rapport.html").read_text(encoding="utf-8")
    assert f'{v["inexpliquee"]:.2f}'.replace(".", ",") + " %" in html
    assert "{} / {}".format(*v["phases"]) in html


# ==========================================================================
# Page Validation (point 2.2)
# ==========================================================================

@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_la_page_de_validation_existe_et_est_liee(site, langue):
    assert (site / langue / "validation.html").exists()
    for page in ("index", "methode"):
        html = (site / langue / f"{page}.html").read_text(encoding="utf-8")
        assert 'href="validation.html"' in html, f"{page} ne lie pas"


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_la_page_de_validation_affiche_les_chiffres_du_depot(site, langue):
    v = oreas.validation()
    html = (site / langue / "validation.html").read_text(encoding="utf-8")
    assert v["sha256"] == oreas.SHA256_DOCUMENTE
    assert v["sha256"] in html
    sep = "," if langue == "fr" else "."
    assert f'{v["bouclage"]:.2f}'.replace(".", sep) in html
    assert html.count('<td class="num">') == 3 * v["retenus"]
    for repere in ("{sha256}", "{retenus}", "{ignores}", "{bouclage}",
                   "{ecart_max}", "{el_max}", "{date}", "{statut}"):
        assert repere not in html
    assert "-0,00" not in html and "-0.00" not in html


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_l_apercu_affiche_le_bouclage_du_moteur(site, langue):
    """L'apercu disait « conforme » sur un lot que le moteur met en alerte."""
    statut = oreas.verdict()["statut_bouclage"]
    html = (site / langue / "index.html").read_text(encoding="utf-8")
    assert f'class="ape-etat-{statut}"' in html
    assert contenu.t(f"apercu.verdict.{statut}", langue) in html
    if statut != "ok":
        assert contenu.t("apercu.verdict.ok", langue) not in html
