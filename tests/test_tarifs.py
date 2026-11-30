"""
La grille tarifaire dit, dans les deux langues, exactement les cinq montants
arretes le 30 novembre 2026, et aucun autre.
"""

import pathlib
import re
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import construire      # noqa: E402
import contenu         # noqa: E402

GRILLE = {
    "premier": ("Gratuit", "Free", "48 h ouvrées*", "2 working days*"),
    "criblage": ("490 €", "€490", "48 h ouvrées*", "2 working days*"),
    "client": ("950 €", "€950", "48 h ouvrées*", "2 working days*"),
    "methode": ("650 €", "€650", "1 jour", "1 day"),
    "contre": ("2 500 €", "€2,500", "2 semaines", "2 weeks"),
}


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_tarifs")
    construire.construire(sortie)
    return sortie


def test_la_grille_est_celle_qui_a_ete_arretee():
    assert construire.TARIFS == tuple(GRILLE)
    for cle, attendu in GRILLE.items():
        k = f"prix.tarif.{cle}"
        assert tuple(contenu.t(f"{k}.{c}", lg) for c in ("montant", "delai")
                     for lg in ("fr", "en")) == attendu


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_aucun_autre_montant_en_euros_sur_le_site(site, langue):
    admis = {"490", "950", "650", "2500"}
    for f in (site / langue).glob("*.html"):
        html = f.read_text(encoding="utf-8")
        vus = re.findall(r"(\d[\d ,]*) ?€|€ ?(\d[\d,]*)", html)
        montants = {re.sub(r"\D", "", a or b) for a, b in vus}
        assert montants <= admis, (f.name, montants - admis)
        if f.stem == "prix":
            assert montants == admis


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_les_notes_et_le_renvoi_suivent_la_grille(site, langue):
    from html import escape
    html = (site / langue / "prix.html").read_text(encoding="utf-8")
    for cle in ("prix.tarif.note_delai", "prix.tarif.note_opposable",
                "prix.tarif.note_ecart", "ml.editeur.tva"):
        assert escape(contenu.t(cle, langue)) in html, cle
    assert 'href="#licence"' in html and 'id="licence"' in html
