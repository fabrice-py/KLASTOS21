"""
Les commandes ecrites dans les documents publics fonctionnent.

Le 1er decembre 2026, `bareme_client.md` invitait un prospect a taper
« --bulletin », option qui n'existe pas. La retirer ne suffisait pas : la
commande butait ensuite sur des prix perimes, puis sur des conditions de
2024. Un controle de syntaxe ne l'aurait pas vu : on EXECUTE.

Les fichiers nommes par les documents sont crees, dates DU JOUR : sans cela,
ce test casserait tout seul une semaine plus tard.
"""

import contextlib
import datetime as dt
import io
import json
import pathlib
import re
import shlex
import subprocess

import pytest

from klastos import cli

RACINE = pathlib.Path(__file__).resolve().parent.parent
EX = RACINE / "data" / "exemples"


def _documents() -> list[pathlib.Path]:
    # Les fichiers SUIVIS par Git, donc publics : pas ceux d'un venv.
    noms = subprocess.run(["git", "ls-files", "*.md"], cwd=RACINE, text=True,
                          capture_output=True, check=True).stdout.split("\n")
    return [RACINE / n for n in noms if n]


def _commandes() -> list[tuple[str, str]]:
    out = []
    for doc in _documents():
        texte = doc.read_text(encoding="utf-8").replace("\r", "")
        for bloc in re.findall(r"```[a-z]*\n(.*?)```", texte, re.S):
            # Une commande coupee par ` (PowerShell) ou \ (bash).
            for ligne in re.sub(r"[`\\] *\n *", " ", bloc).split("\n"):
                m = re.match(r"\s*(?:python -m )?klastos\s+(.+)", ligne)
                if m:
                    out.append((doc.relative_to(RACINE).as_posix(),
                                m.group(1).strip()))
    return out


COMMANDES = _commandes()

#: Commandes qui appellent le reseau ou ouvrent une interface : on verifie
#: qu'elles se LISENT, sans les lancer. Liste fermee, par sous-commande.
SANS_EXECUTION = {"prix", "usgs", "pink-sheet", "ui"}


@pytest.fixture
def dossier(tmp_path, monkeypatch):
    """Tous les fichiers que les documents nomment, a la date du jour."""
    jour = dt.date.today().isoformat()
    bulletin = (EX / "bulletin_coherent.csv").read_text(encoding="utf-8")
    prix = re.sub(r"\d{4}-\d\d-\d\d", jour,
                  (EX / "bareme_client.csv").read_text(encoding="utf-8"))
    termes = json.dumps({"terms": {m: {
        "market": m, "payables": {"Ni": .72, "Co": .72}, "as_of": jour,
        "source": "contrat", "lithium_included_in_ni_co": True,
        "validated": True, "note": ""}
        for m in ("cif_coree_sud", "exw_europe")}})
    taux = re.sub(r"\d{4}-\d\d-\d\d", jour,
                  (RACINE / "data" / "taux_exemple.json").read_text(
                      encoding="utf-8"))
    instantane = json.dumps(_instantane(jour))
    (tmp_path / "data").mkdir()
    for nom, texte in {
            "bulletin.csv": bulletin, "mon_lot.csv": bulletin,
            "mes_prix.csv": prix, "bareme_client.csv": prix,
            "mes_conditions.json": termes, "mes_taux.json": taux,
            "data/prix_du_jour.json": instantane,
            "data/prix_du_jour_payables.json": termes,
            "quantification.csv": (EX / "drx_coherent.csv").read_text(
                encoding="utf-8")}.items():
        (tmp_path / nom).write_text(texte, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _instantane(jour: str) -> dict:
    src = next((RACINE / "data").glob("prices_snapshot_*.json"))
    d = json.loads(re.sub(r"\d{4}-\d\d-\d\d", jour,
                          src.read_text(encoding="utf-8")))
    # Un instantane d'agence, tel que `klastos prix` l'ecrit : production,
    # avec droit de rediffusion (sinon le rapport client est refuse).
    d["is_production_source"] = True
    d["redistribution_licensed"] = True
    d["label"] = "fastmarkets"
    return d


def test_les_documents_portent_bien_des_commandes():
    assert len(COMMANDES) >= 15
    assert {d for d, _ in COMMANDES} >= {
        "README.md", "data/exemples/bareme_client.md",
        "docs/demande_devis_agence.md"}


@pytest.mark.parametrize("doc, commande", COMMANDES,
                         ids=[f"{d}:{c[:50]}" for d, c in COMMANDES])
def test_la_commande_publiee_fonctionne(doc, commande, dossier):
    args = shlex.split(commande, comments=True)
    sortie = io.StringIO()
    try:
        with contextlib.redirect_stderr(sortie), \
                contextlib.redirect_stdout(sortie):
            if args[0] in SANS_EXECUTION:
                cli.build_parser().parse_args(args)
                return
            if "pdf" in " ".join(args):
                from klastos.pdf import pdf_disponible
                if not pdf_disponible():
                    pytest.skip("aucun navigateur pour le PDF")
            code = cli.main(args)
    except SystemExit as e:
        pytest.fail(f"{doc} : `klastos {commande}` ne se lit pas : "
                    f"{sortie.getvalue().strip()[-160:]} ({e.code})")
    assert code == cli.EXIT_OK, (
        f"{doc} : `klastos {commande}` echoue : "
        f"{sortie.getvalue().strip()[-240:]}")


@pytest.mark.parametrize("doc, commande", [
    c for c in COMMANDES if c[1].startswith("rapport") and "--prix" in c[1]])
def test_une_commande_avec_prix_fournit_ses_conditions(doc, commande):
    """
    Sans `--payables`, l'outil prend les conditions de demonstration, de
    juin 2024 : le rapport est refuse. `data/payable_terms.json` les porte.
    """
    assert "--payables" in commande, doc
    assert "data/payable_terms.json" not in commande, doc
