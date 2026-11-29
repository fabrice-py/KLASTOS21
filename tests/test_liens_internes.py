"""
Tous les liens internes du site resolvent : page ET ancre.

Le test de liens morts de test_site.py ne portait que sur les six pages de
la navigation, et son expression ignorait tout lien porteur d'une ancre :
`contact.html#formulaire` n'etait jamais verifie (audit du 29 novembre
2026, point 3.1). Celui-ci parcourt CHAQUE fichier HTML construit - pages
legales, validation, accuse de reception et page d'erreur compris - et
exige pour chaque lien interne que le fichier existe, et que l'ancre, s'il
y en a une, existe dans le fichier cible.
"""

from __future__ import annotations

import pathlib
import re
import sys
from html import unescape
from urllib.parse import urlsplit

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import construire      # noqa: E402

_EXTERNES = ("http:", "https:", "mailto:", "tel:", "javascript:", "data:")


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    sortie = tmp_path_factory.mktemp("site_liens")
    construire.construire(sortie)
    return sortie


def _ancres(fichier: pathlib.Path) -> set[str]:
    html = fichier.read_text(encoding="utf-8")
    return set(re.findall(r'\b(?:id|name)="([^"]+)"', html))


def liens_casses(site: pathlib.Path) -> list[str]:
    casses = []
    cache: dict[pathlib.Path, set[str]] = {}
    for page in sorted(site.rglob("*.html")):
        html = page.read_text(encoding="utf-8")
        for brut in re.findall(r'<a\b[^>]*\bhref="([^"]*)"', html):
            lien = unescape(brut)
            if not lien or lien.startswith(_EXTERNES):
                continue
            parties = urlsplit(lien)
            if parties.path.startswith("/"):
                cible = site / parties.path.lstrip("/")
            elif parties.path:
                cible = page.parent / parties.path
            else:
                cible = page                    # « #ancre » : meme page
            if cible.is_dir() or str(parties.path).endswith("/"):
                cible = cible / "index.html"
            cible = cible.resolve()
            origine = page.relative_to(site).as_posix()
            if not cible.is_file():
                casses.append(f"{origine} -> {lien} : page absente")
                continue
            if parties.fragment:
                if cible not in cache:
                    cache[cible] = _ancres(cible)
                if parties.fragment not in cache[cible]:
                    casses.append(f"{origine} -> {lien} : ancre absente")
    return casses


def test_tous_les_liens_internes_resolvent(site):
    casses = liens_casses(site)
    assert casses == [], "liens internes casses :\n" + "\n".join(casses)


def test_le_controle_attrape_une_ancre_absente(site, tmp_path):
    """Le garde-fou doit mordre : une ancre retiree doit etre signalee."""
    import shutil
    copie = tmp_path / "copie"
    shutil.copytree(site, copie)
    contact = copie / "fr" / "contact.html"
    contact.write_text(contact.read_text(encoding="utf-8")
                       .replace('id="formulaire"', 'id="ailleurs"'),
                       encoding="utf-8")
    casses = liens_casses(copie)
    assert any("#formulaire : ancre absente" in c for c in casses)
