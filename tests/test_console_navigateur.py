"""
La console, executee dans un VRAI navigateur.

POURQUOI CE FICHIER EXISTE
--------------------------
Les autres tests de la console lisent le HTML genere. Aucun n'executait
le script : une console dont le JavaScript plante passait toute la suite
au vert. Le defaut « la console ne se charge pas » a ete releve deux fois
en audit (17 et 29 novembre 2026) ; il ne doit pas pouvoir passer une
troisieme.

Ici, le site est construit, servi en HTTP comme le sert Firebase, puis
chaque page d'accueil est executee par Chrome sans tete. Le test exige :
  - que la console ait rendu son PREMIER RESULTAT, et que ce resultat soit
    celui du moteur pour la selection de depart ;
  - zero message dans la console du navigateur (exception comprise) ;
  - zero requete locale en erreur (404, 500).

Sans Chrome, le test est saute en local mais ECHOUE en integration
continue (variable `CI` posee) : un garde-fou qui se saute tout seul la
ou il compte ne garde rien.
"""

from __future__ import annotations

import functools
import http.server
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import construire      # noqa: E402
import demo            # noqa: E402

_CANDIDATS = (
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
)


def _chrome() -> str | None:
    if os.environ.get("KLASTOS_CHROME"):
        return os.environ["KLASTOS_CHROME"]
    for c in _CANDIDATS:
        trouve = shutil.which(c) or (c if pathlib.Path(c).is_file() else None)
        if trouve:
            return trouve
    return None


@pytest.fixture(scope="module")
def chrome():
    chemin = _chrome()
    if chemin is None:
        if os.environ.get("CI"):
            pytest.fail("Chrome introuvable en integration continue : la "
                        "console ne serait plus verifiee.")
        pytest.skip("Chrome introuvable (poser KLASTOS_CHROME)")
    return chemin


@pytest.fixture(scope="module")
def serveur(tmp_path_factory):
    """Le site construit, servi en HTTP. Rend (adresse, erreurs HTTP)."""
    sortie = tmp_path_factory.mktemp("site_nav")
    construire.construire(sortie)
    erreurs: list[str] = []

    class Gestionnaire(http.server.SimpleHTTPRequestHandler):
        def log_request(self, code="-", size="-"):
            if str(code).isdigit() and int(code) >= 400:
                erreurs.append(f"{code} {self.path}")

        def log_message(self, *args):
            pass

    httpd = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0),
        functools.partial(Gestionnaire, directory=str(sortie)))
    fil = threading.Thread(target=httpd.serve_forever, daemon=True)
    fil.start()
    yield f"http://127.0.0.1:{httpd.server_port}", erreurs
    httpd.shutdown()


def _executer(chrome: str, url: str, profil: pathlib.Path) -> tuple[str, str]:
    """DOM apres execution du script, et journal du navigateur."""
    r = subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", "--no-first-run",
         "--no-sandbox", f"--user-data-dir={profil}",
         "--enable-logging=stderr", "--v=0",
         "--virtual-time-budget=5000", "--dump-dom", url],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=90)
    return r.stdout, r.stderr


def _attendu() -> dict[str, int]:
    """Ce que le moteur repond pour la selection de depart."""
    d = demo.balayage()
    masque = "".join("1" if e in d["depart"] else "0" for e in d["elements"])
    e = d["table"][masque]
    return {"dosees": len(d["depart"]), "rang": e["r"], "deg": e["d"],
            "fermes": bin(e["f"]).count("1")}


@pytest.mark.parametrize("langue", ["fr", "en"])
def test_la_console_rend_son_premier_resultat_dans_un_navigateur(
        chrome, serveur, langue, tmp_path):
    adresse, erreurs_http = serveur
    dom, journal = _executer(chrome, f"{adresse}/{langue}/index.html",
                             tmp_path / "profil")

    racine = re.search(r'<div class="([^"]*)" data-console', dom)
    assert racine, f"console absente du DOM ({langue})"
    classes = racine[1].split()
    assert "console-indisponible" not in classes, \
        f"le script a declare la console indisponible ({langue})"
    assert "console-prete" in classes, \
        f"le script de la console n'a pas abouti ({langue})"

    rendu = {k: int(v) for k, v in
             re.findall(r'data-sortie="(\w+)">(\d+)<', dom)}
    assert rendu == _attendu(), \
        f"la console n'affiche pas la reponse du moteur ({langue})"
    assert re.search(r'data-verdict[^>]*data-etat="\w+"[^>]*>[^<]+<', dom), \
        f"verdict non rendu ({langue})"

    messages = [l for l in journal.splitlines() if ":CONSOLE" in l]
    assert messages == [], f"console du navigateur ({langue}) :\n" + \
        "\n".join(messages)
    assert erreurs_http == [], f"requetes en erreur : {erreurs_http}"
