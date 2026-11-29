"""
Pages legales : mentions (LCEN art. 6-III) et confidentialite.

Elles existent dans les deux langues, sont liees depuis le pied de chaque
page qui en porte un, et figurent au plan du site.
"""

from __future__ import annotations

import pathlib
import re
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import construire      # noqa: E402
import contenu         # noqa: E402

LEGALES = ("mentions-legales", "confidentialite")


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_legal")
    construire.construire(sortie)
    return sortie


def test_les_pages_legales_sont_celles_attendues():
    assert construire.PAGES_LEGALES == LEGALES


@pytest.mark.parametrize("langue", contenu.LANGUES)
@pytest.mark.parametrize("page", LEGALES)
def test_chaque_page_legale_existe_dans_chaque_langue(site, page, langue):
    html = (site / langue / f"{page}.html").read_text(encoding="utf-8")
    assert f'<html lang="{langue}">' in html
    assert "{courriel}" not in html, "adresse non substituee"
    assert f"mailto:{construire.COURRIEL}" in html


def test_chaque_pied_de_page_lie_les_pages_legales(site):
    pages = [p for p in site.rglob("*.html") if "<footer" in
             p.read_text(encoding="utf-8")]
    assert len(pages) >= 2 * (len(contenu.PAGES) + len(LEGALES))
    for chemin in pages:
        pied = chemin.read_text(encoding="utf-8").split("<footer", 1)[1]
        for page in LEGALES:
            assert re.search(rf'href="(/\w+/)?{page}\.html"', pied), \
                f"{chemin.name} : {page}"


def test_la_page_d_erreur_lie_les_pages_legales_des_deux_langues(site):
    pied = (site / "404.html").read_text(encoding="utf-8")
    pied = pied.split("<footer", 1)[1]
    for langue in contenu.LANGUES:
        for page in LEGALES:
            assert f'href="/{langue}/{page}.html"' in pied


def test_les_pages_legales_sont_au_plan_du_site(site):
    plan = (site / "sitemap.xml").read_text(encoding="utf-8")
    for langue in contenu.LANGUES:
        for page in LEGALES:
            assert f"/{langue}/{page}.html</loc>" in plan


def test_les_pages_legales_restent_hors_de_la_navigation(site):
    html = (site / "fr" / "index.html").read_text(encoding="utf-8")
    nav = re.search(r'<nav class="nav">.*?</nav>', html, re.S)[0]
    for page in LEGALES:
        assert f"{page}.html" not in nav.split('class="langues"')[0]


def test_la_duree_affichee_est_celle_que_le_script_de_purge_tient(site):
    """« 60 jours » sur la page n'est vrai que si le script Google le fait."""
    gs = (RACINE / "site" / "google" / "formulaire.gs").read_text(
        encoding="utf-8")
    assert "var JOURS_CHAMPS = 60;" in gs
    assert "var JOURS_NOTIFICATION_CORBEILLE = 30;" in gs
    assert "purgerEnvois_();" in gs and "purgerNotifications_();" in gs
    page = (site / "fr" / "confidentialite.html").read_text(encoding="utf-8")
    assert "effacés 60 jours" in page and "corbeille 30 jours" in page


def test_aucune_page_construite_ne_porte_de_todo(site):
    """
    Un « TODO » marque une donnee manquante, jamais devinee. Il ne doit
    pas partir en ligne : la CI bloque la publication tant qu'il en reste.
    """
    restes = [p.relative_to(site).as_posix() for p in site.rglob("*.html")
              if "TODO" in p.read_text(encoding="utf-8")]
    assert restes == [], f"pages avec TODO : {restes}"
