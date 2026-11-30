"""
Le rythme des fonds : un moment sombre par page, jamais deux fonds
identiques cote a cote, et un texte lisible partout - a l'ecran comme a
l'impression, ou le navigateur retire les fonds.
"""

import json
import pathlib
import re
import sys
from html import escape

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import charte          # noqa: E402
import construire      # noqa: E402
import contenu         # noqa: E402

PAGES = (contenu.PAGES + construire.PAGES_ANNEXES
         + construire.PAGES_LEGALES)


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_fonds")
    construire.construire(sortie)
    return sortie


def _fonds(site, langue, page):
    html = (site / langue / f"{page}.html").read_text(encoding="utf-8")
    return [next((f for f in ("hero", "bande-nuit", "bande-entete",
                              "bande-lavee") if f in classes), "plain")
            for classes in re.findall(r'<section class="([^"]*)"', html)]


@pytest.mark.parametrize("langue", contenu.LANGUES)
@pytest.mark.parametrize("page", PAGES)
def test_le_rythme_des_fonds(site, langue, page):
    fonds = _fonds(site, langue, page)
    # Une page legale n'a pas de moment fort.
    nuits = 0 if page in construire.PAGES_LEGALES else 1
    assert fonds.count("bande-nuit") == nuits, fonds
    assert all(a != b for a, b in zip(fonds, fonds[1:])), fonds
    assert fonds[0] == ("hero" if page == "index" else "bande-entete")


def _contraste(a: str, b: str) -> float:
    def lum(h):
        v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4
             for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


@pytest.mark.parametrize("fond", ["nuit", "nuit-claire", "cobalt-fonce"])
@pytest.mark.parametrize("texte", ["nuit-texte", "nuit-muet", "nuit-fort"])
def test_chaque_texte_se_lit_sur_les_fonds_sombres(texte, fond):
    assert _contraste(charte.JETONS[texte], charte.JETONS[fond]) >= 4.5


def test_l_impression_remet_les_sections_sombres_en_encre():
    """Sans fond imprime, un texte clair sortirait blanc sur blanc."""
    bloc = charte.CORPS.rsplit("@media print {", 1)[1]
    for jeton in ("nuit-texte", "nuit-fort", "nuit-muet", "nuit-faible",
                  "cobalt-clair"):
        assert re.search(rf"--{jeton}: var\(--(ink|muted|cobalt)\)", bloc), jeton


def test_la_marque_est_reservee_au_logo():
    """
    Le cobalt est le seul accent de structure.
    """
    usages = re.findall(r"([^{}]+)\{[^{}]*var\(--marque\)", charte.CORPS)
    selecteurs = sorted(u.split("*/")[-1].strip() for u in usages)
    assert selecteurs == [".marque .mot span"]


def test_le_bouton_du_hero_se_voit_sur_la_nuit():
    j = charte.JETONS
    bloc = charte.CORPS.split(".hero .bouton:not(.bouton-creux) {", 1)[1]
    assert "background: var(--cobalt-clair)" in bloc.split("}")[0]
    assert _contraste(j["cobalt-clair"], j["nuit"]) >= 4.5


@pytest.mark.parametrize("etat", ["rust", "amber", "green"])
def test_le_verdict_de_la_console_se_lit_sur_le_fond_de_son_etat(etat):
    j = charte.JETONS
    assert _contraste(j[etat], j[f"{etat}-soft"]) >= 3
    assert _contraste(j["ink"], j[f"{etat}-soft"]) >= 4.5


def test_le_vert_est_defini_et_aucune_combinaison_ne_l_atteint(site):
    """Le jour ou l'une determine tout, son TEXTE devra aussi le dire."""
    assert ".console:not(:has(.phase:not(.phase-ferme)))" in charte.CORPS
    for langue in contenu.LANGUES:
        legende = contenu.t("console.verdict.legende", langue)
        page = (site / langue / "index.html").read_text(encoding="utf-8")
        assert escape(legende) in page and "12" in legende
    html = (site / "fr" / "index.html").read_text(encoding="utf-8")
    d = json.loads(re.search(r'id="demo-donnees">(.*?)</script>', html,
                             re.S).group(1))
    assert max(bin(e["f"]).count("1") for e in d["table"].values()) \
        < len(d["phases"]) == 12
    # Le nombre ecrit dans la legende est celui de la table.
    assert len(d["table"]) == 2047
    assert "2 047" in contenu.t("console.verdict.legende", "fr")
    assert "2,047" in contenu.t("console.verdict.legende", "en")


def test_le_graphique_des_cotations_n_emprunte_aucune_couleur_d_etat():
    import cotations
    assert len({s[3] for s in cotations.SERIES}) == 4
    for *_, classe in cotations.SERIES:
        assert f".cot-{classe}" in charte.CORPS
    assert not re.search(r"\.cot-[^{}]*\{[^}]*--(green|amber|rust|marque)",
                         charte.CORPS)


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_l_etiquette_oreas_n_invente_rien(langue):
    import illustrations
    svg = illustrations.echantillon(langue, contenu.t)
    assert "1 mm" not in svg
    assert svg.count('class="ill-pastille"') == 2
    bloc = charte.CORPS.split(".ill-pastille {", 1)[1].split("}")[0]
    assert "fill: none" in bloc and "var(--g-muet)" in bloc


def test_le_21_du_logo_passe_le_seuil_sans_dispense():
    assert _contraste(charte.JETONS["marque"], charte.JETONS["bg"]) >= 4.5


def test_l_impression_garde_les_barres_et_tout_le_schema():
    bloc = charte.CORPS.rsplit("@media print {", 1)[1]
    assert re.search(r"\.jauge-part[^}]*print-color-adjust: exact", bloc)
    assert ".procede { min-width: 0; }" in bloc
