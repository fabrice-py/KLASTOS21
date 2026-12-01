"""
KLASTOS21 - L'identite d'un rapport : version du moteur et numero.

LE NUMERO EST UN CONDENSE DES ENTREES, PAS UNE SUITE. Une suite 001, 002
revele le volume d'activite. Un condense se recalcule : la meme analyse
redonne le meme code. Il porte sur les ENTREES : seul, il ne detecte aucune
alteration. Il faut relancer l'analyse et comparer.

Ni la date ni la langue n'y entrent : la date est le prefixe, et les deux
langues d'un rapport portent le meme numero.
"""

from __future__ import annotations

import dataclasses
import datetime as _dt
import functools
import hashlib
import json
import pathlib
import subprocess

#: Meme valeur que `pyproject.toml` : un test les compare.
VERSION = "0.1.0"

#: 32 signes : sans I, L, O ni U, qui se confondent a la lecture.
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
LONGUEUR = 6

#: Ce qui ne change pas l'analyse, ou qui est deja pris en compte ailleurs.
HORS_CONDENSE = frozenset({"bulletin", "lignes", "fichier", "emis_le",
                           "langue", "revision", "separateur"})


@functools.lru_cache(maxsize=1)
def commit() -> str:
    """Le commit du moteur, suivi de « + » s'il a ete modifie depuis."""
    racine = pathlib.Path(__file__).resolve().parent

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=racine, capture_output=True, text=True,
            timeout=10, check=True).stdout.strip()
    try:
        # Un depot qui CONTIENDRAIT le paquet sans le suivre n'est pas le
        # notre : son commit ne dirait rien du moteur.
        git("ls-files", "--error-unmatch", "identite.py")
        return (git("rev-parse", "--short=7", "HEAD")
                + ("+" if git("status", "--porcelain", "--", ".") else ""))
    except (OSError, subprocess.SubprocessError):
        return ""


def moteur() -> str:
    return f"{VERSION} ({commit()})" if commit() else VERSION


def _valeur(x):
    if isinstance(x, pathlib.PurePath) or (
            isinstance(x, str) and x and pathlib.Path(x).is_file()):
        # Le CONTENU du fichier, jamais son chemin.
        return hashlib.sha256(pathlib.Path(x).read_bytes()).hexdigest()
    if dataclasses.is_dataclass(x):
        return {f.name: _valeur(getattr(x, f.name))
                for f in dataclasses.fields(x)}
    if isinstance(x, dict):
        return {str(k): _valeur(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_valeur(v) for v in x]
    return x


def code(demande, lecture) -> str:
    """Les six caracteres : bulletin, options, client, version."""
    entrees = {
        # Huit decimales : celles que l'historique sait relire.
        "bulletin": {k: round(v, 8) for k, v in {
            **lecture.values, **lecture.meta.get("hors_modele", {})}.items()},
        "options": {f.name: _valeur(getattr(demande, f.name))
                    for f in dataclasses.fields(demande)
                    if f.name not in HORS_CONDENSE},
        "moteur": moteur(),
    }
    octets = json.dumps(entrees, sort_keys=True, default=str).encode()
    n = int.from_bytes(hashlib.sha256(octets).digest()[:8], "big")
    return "".join(ALPHABET[n >> 5 * k & 31] for k in range(LONGUEUR))


def numero(demande, lecture, emis_le: _dt.date) -> tuple[str, str]:
    """(numero complet, code). La revision se DECLARE : aucun registre."""
    c = code(demande, lecture)
    suffixe = f"-R{demande.revision}" if demande.revision else ""
    return f"K21-{emis_le:%Y%m%d}-{c}{suffixe}", c
