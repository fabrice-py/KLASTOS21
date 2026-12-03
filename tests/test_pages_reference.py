"""
Chaque page du site, comparee mot pour mot a sa reference.

Le 1er decembre 2026, un lot qui ne touchait que le rapport remplacait
« Document non opposable » par « EPREUVE » sur l'accueil. 1 920 tests ne l'ont
pas vu ; un diff fait a la main, si. Le voici en test : tout changement de
texte visible, voulu ou non, se lit dans le diff du commit.

Mettre a jour apres un changement VOULU :
    python tests/test_pages_reference.py
"""

import difflib
import html
import pathlib
import re
import sys
import tempfile

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
REFERENCE = RACINE / "tests" / "reference_site"
sys.path[:0] = [str(RACINE), str(RACINE / "site")]


def visible(page: str) -> str:
    """Le texte lu par un visiteur, un bloc par ligne, SVG compris."""
    page = re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.S)
    page = re.sub(r"</?(b|i|em|strong|sub|sup|span|a|code)\b[^>]*>", "",
                  page)
    lignes = html.unescape(re.sub(r"<[^>]+>", "\n", page)).split("\n")
    texte = "\n".join(x for x in (re.sub(r"\s+", " ", l).strip()
                                 for l in lignes) if x) + "\n"
    # La date du dernier calcul est celle de la construction : la garder
    # faisait echouer ce test chaque nouveau jour (3 decembre 2026). Elle
    # seule est neutralisee ; toute autre date reste comparee.
    return re.sub(r"((?:Dernier calcul :|Last computed:) )\d{4}-\d{2}-\d{2}",
                  r"\1AAAA-MM-JJ", texte)


def pages(dossier: pathlib.Path) -> dict[str, str]:
    return {p.relative_to(dossier).as_posix().replace("/", "_")[:-5] + ".txt":
            visible(p.read_text(encoding="utf-8"))
            for p in sorted(dossier.rglob("*.html"))}


@pytest.fixture(scope="module")
def produites(tmp_path_factory):
    import construire
    d = tmp_path_factory.mktemp("site")
    construire.construire(d)
    return pages(d)


def test_aucune_page_ajoutee_ni_perdue(produites):
    assert set(produites) == {p.name for p in REFERENCE.glob("*.txt")}
    assert len(produites) >= 18


@pytest.mark.parametrize("nom", sorted(p.name
                                       for p in REFERENCE.glob("*.txt")))
def test_la_page_est_celle_de_la_reference(nom, produites):
    attendu = (REFERENCE / nom).read_text(encoding="utf-8").replace("\r", "")
    ecart = list(difflib.unified_diff(attendu.split("\n"),
                                      produites[nom].split("\n"), "reference",
                                      "produite", lineterm="", n=0))
    assert not ecart, "\n".join(ecart[:40])


if __name__ == "__main__":
    import construire
    with tempfile.TemporaryDirectory() as d:
        construire.construire(pathlib.Path(d))
        REFERENCE.mkdir(exist_ok=True)
        for f in REFERENCE.glob("*.txt"):
            f.unlink()
        for nom, texte in pages(pathlib.Path(d)).items():
            (REFERENCE / nom).write_text(texte, encoding="utf-8",
                                         newline="\n")
