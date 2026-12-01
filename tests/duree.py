"""
La duree de chaque execution de la suite, MESUREE et enregistree.

La suite est la barriere de publication. Le 1er decembre 2026 elle a pris
2 h 55 au lieu de 25 minutes, et il a fallu supposer pourquoi. Trois horloges
tranchent desormais : le temps ecoule, le temps ou la machine etait eveillee,
et le temps de calcul. Leur ecart est la veille, ou l'attente.

Une ligne par execution dans `durees_suite.csv`, au dossier Git COMMUN :
partage par les copies de travail, jamais publie.
"""

from __future__ import annotations

import ctypes
import datetime as _dt
import pathlib
import subprocess
import sys
import time

RACINE = pathlib.Path(__file__).resolve().parent.parent
ENTETE = ("debut;commit;tests;echecs;ecoule_s;eveille_s;veille_s;calcul_s;"
          "selection")


def eveille() -> float:
    """Secondes ou la machine etait EVEILLEE : s'arrete pendant la veille."""
    if sys.platform == "win32":
        n = ctypes.c_ulonglong()
        if ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(n)):
            return n.value / 1e7
    return time.monotonic()


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=RACINE, capture_output=True,
                              text=True, timeout=10, check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


class Chrono:
    def __init__(self) -> None:
        self.debut = _dt.datetime.now()
        self.depart = time.time(), eveille(), time.process_time()

    def mesures(self) -> tuple[float, float, float, float]:
        """(ecoule, eveille, veille, calcul), en secondes."""
        ecoule, ev, calcul = (b - a for a, b in zip(
            self.depart, (time.time(), eveille(), time.process_time())))
        return ecoule, ev, max(0.0, ecoule - ev), calcul

    def ligne(self, tests: int, echecs: int, selection: str) -> str:
        commit = git("rev-parse", "--short=7", "HEAD") + (
            "+" if git("status", "--porcelain") else "")
        return ";".join([self.debut.isoformat(timespec="seconds"), commit,
                         str(tests), str(echecs),
                         *(f"{x:.0f}" for x in self.mesures()),
                         selection.replace(";", ",")])


def resume(m: tuple[float, float, float, float]) -> str:
    return ("Duree : {:.1f} min ecoulees, {:.1f} min eveille, {:.1f} min de "
            "veille, {:.1f} min de calcul").format(*(x / 60 for x in m))


def enregistrer(ligne: str) -> pathlib.Path | None:
    commun = git("rev-parse", "--path-format=absolute", "--git-common-dir")
    if not commun:
        return None
    f = pathlib.Path(commun) / "durees_suite.csv"
    neuf = not f.exists()
    with f.open("a", encoding="utf-8") as fh:
        fh.write((ENTETE + "\n" if neuf else "") + ligne + "\n")
    return f
