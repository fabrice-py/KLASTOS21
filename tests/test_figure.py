"""
Le composant commun des graphiques : ce que chacun porte, sans exception,
et l'unique convention de forme.
"""

import pathlib
import re
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import charte          # noqa: E402
import construire      # noqa: E402
import contenu         # noqa: E402
import cotations       # noqa: E402
import figure          # noqa: E402

ATTENDUES = {"index": 2, "methode": 1, "rapport": 2, "prix": 1}
DESSINS = r"(?:g-accueil|illustration|procede|cotations)"


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_figures")
    construire.construire(sortie)
    return sortie


def _figures(site, langue, page):
    html = (site / langue / f"{page}.html").read_text(encoding="utf-8")
    return html, re.findall(r'<figure class="graphe.*?</figure>', html, re.S)


@pytest.mark.parametrize("langue", contenu.LANGUES)
@pytest.mark.parametrize("page", ATTENDUES)
def test_chaque_graphique_est_complet(site, langue, page):
    html, figures = _figures(site, langue, page)
    assert len(figures) == ATTENDUES[page]
    # Aucun graphique hors du composant.
    assert len(re.findall(rf'<svg class="{DESSINS}', html)) == len(figures)
    for f in figures:
        assert re.search(r'role="img" aria-label="[^"]{30,}"', f)
        assert re.search(r"<figcaption>[^<]{20,}", f)
        assert re.search(r'graphe-source">[^<]{20,}', f)
        if page == "index":
            # L'ACCUEIL n'a plus de depliant (decision du 2 decembre 2026) :
            # les valeurs sont ecrites dans le dessin, et lues a voix haute
            # dans sa description.
            assert "<details" not in f
            for valeur in ("22,9", "55,3", "2,3") if langue == "fr" else (
                    "22.9", "55.3", "2.3"):
                assert valeur in re.search(r'aria-label="([^"]*)"', f).group(1)
        else:
            # Le tableau des valeurs est VISIBLE, plus dans un depliant.
            assert f.count("<td>") >= 6 and "<details" not in f
            assert 'class="graphe-donnees"' in f
        assert not re.search(r"\[\w+\]", f), "repere non remplace"
        assert not re.search(r"#[0-9a-fA-F]{6}\b", f)


def _regles():
    """(selecteur, corps) des regles qui peignent un graphique."""
    css = re.sub(r"/\*.*?\*/", "", charte.CORPS, flags=re.S)
    return [(s.strip(), b) for s, b in re.findall(r"([^{}]+)\{([^{}]*)\}", css)
            if re.search(r"\.(g|ill|proc|cot|ape)-", s)
            and not re.search(r"\.(proc-lecon|ill-lecon|ill-duo|cot-)(?!"
                              r"grille|echelle|annee|trace|point|amorce|nom)",
                              s)]


@pytest.mark.parametrize("propriete, admises", [
    ("stroke-width", {"1", "2", "3"}),
    ("font-size", {"11px", "13px", "20px"}),
    ("font-weight", {"400", "600", "700"}),
])
def test_trois_valeurs_au_plus_par_echelle(propriete, admises):
    vues = {v for _, b in _regles()
            for v in re.findall(propriete + r":\s*([\d.]+(?:px)?)", b)}
    assert vues <= admises, vues - admises


def test_aucune_couleur_d_etat_hors_du_verdict():
    for s, b in _regles():
        if re.search(r"--(green|amber|rust)", b):
            assert "ape-verdict" in s, s


@pytest.mark.parametrize("statut, forme", [
    ("determine", "g-trait"), ("mal", "g-bande-mal"),
    ("domaine", "g-bande-domaine")])
def test_une_seule_convention_de_forme(statut, forme):
    assert forme in figure.marque(statut, 10, 60, 20)
    bande = charte.CORPS.split(".g-bande {", 1)[1].split("}")[0]
    assert "fill: none" in bande


@pytest.mark.parametrize("fond", ["nuit", "nuit-claire"])
def test_la_variante_sombre_est_lisible(fond):
    bloc = charte.CORPS.split(
        ".bande-nuit .graphe:not(.graphe-papier)", 1)[1].split("}")[0]
    jetons = dict(re.findall(r"--(g-\w+): var\(--([\w-]+)\)", bloc))
    assert set(jetons) == {"g-texte", "g-muet", "g-cadre", "g-grille",
                           "g-accent"}

    def lum(h):
        v = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4
             for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    for g, minimum in (("g-texte", 4.5), ("g-muet", 4.5), ("g-accent", 3)):
        a, b = sorted((lum(charte.JETONS[jetons[g]]),
                       lum(charte.JETONS[fond])), reverse=True)
        assert (a + .05) / (b + .05) >= minimum, g


def test_la_fenetre_de_sept_jours_est_a_l_echelle_et_vide():
    svg = cotations.graphique(cotations.lire_series(), "fr", contenu.t)
    x, l = map(float, re.search(
        r'cot-fenetre" x="([\d.]+)" y="\d+" width="([\d.]+)"', svg).groups())
    fin = cotations.LARGEUR - cotations.MARGE_D
    assert x + l == pytest.approx(fin, abs=.02)
    # 2021 -> 2025 : 1 461 jours.
    assert l / (fin - cotations.MARGE_G) == pytest.approx(7 / 1461, abs=1e-4)
    # Aucun point trace dedans, hors la borne : pas de donnee inventee.
    for pts in re.findall(r'points="([^"]+)"', svg):
        assert not [p for p in pts.split()
                    if x < float(p.split(",")[0]) < fin - .05]


def test_le_facteur_du_lithium_vient_de_la_source(site):
    d = cotations.lire_series()["Lithium"]
    assert d["valeurs"][1] / d["valeurs"][0] == pytest.approx(5.44, abs=.01)
    assert "multiplié par 5,4 entre 2021 et 2022" in (
        site / "fr" / "prix.html").read_text(encoding="utf-8")


def test_les_trois_etats_se_lisent_aussi_imprimes():
    """Un texte clair sur un fond sombre sortirait blanc sur blanc."""
    for etat in ("determine", "mal", "domaine"):
        bloc = charte.CORPS.split(f".pastille.forme-{etat} {{", 1)[1]
        assert "background" not in bloc.split("}")[0]


@pytest.mark.parametrize("langue", contenu.LANGUES)
def test_les_comptes_de_determination_sont_neutres(site, langue):
    html = (site / langue / "rapport.html").read_text(encoding="utf-8")
    for cle in ("rapport.verdict.l2", "rapport.verdict.l3"):
        apres = html.split(f"<td>{contenu.t(cle, langue)}</td>", 1)[1]
        assert "pastille-neutre" in apres.split("</tr>")[0], cle
