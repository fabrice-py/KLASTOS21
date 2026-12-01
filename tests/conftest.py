"""
Reglages communs a la suite.

L'ADRESSE DU FORMULAIRE. `site/construire.py` refuse de construire tant
que `FORMULAIRE_URL` n'est pas l'adresse d'un Google Apps Script deploye :
publier un formulaire qui n'envoie rien serait pire que de ne pas en
avoir. Mais cette adresse n'existe qu'une fois le script deploye dans le
compte Google du proprietaire, et les tests du site doivent pouvoir
tourner avant.

On pose donc une adresse de forme valide PENDANT les tests, et seulement
si la vraie manque. Le manque, lui, n'est pas cache :
`tests/test_site.py::test_l_adresse_du_formulaire_est_renseignee` lit la
constante dans le SOURCE, et echoue tant qu'elle est vide.
"""

from __future__ import annotations

import pathlib
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parents[1]

#: Adresse de forme valide, qui ne mene nulle part. Le motif `TEST` la
#: rend reconnaissable si elle fuyait un jour dans une page publiee.
URL_DE_TEST = "https://script.google.com/macros/s/TEST-NE-PAS-PUBLIER/exec"


@pytest.fixture(scope="session", autouse=True)
def adresse_du_formulaire():
    sys.path.insert(0, str(RACINE / "site"))
    import construire
    if construire.FORMULAIRE_URL:
        yield construire.FORMULAIRE_URL
        return
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(construire, "FORMULAIRE_URL", URL_DE_TEST)
        yield URL_DE_TEST


# --------------------------------------------------------------------------
# La duree de la suite : voir tests/duree.py.
# --------------------------------------------------------------------------

import duree                                               # noqa: E402

_CHRONO = duree.Chrono()


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    s = terminalreporter.stats
    echecs = len(s.get("failed", [])) + len(s.get("error", []))
    selection = " ".join(str(a) for a in config.invocation_params.args
                         if not str(a).startswith("-")) or "suite complete"
    duree.enregistrer(_CHRONO.ligne(
        len(s.get("passed", [])) + echecs, echecs, selection))
    terminalreporter.write_line(duree.resume(_CHRONO.mesures()))
