"""La mesure de la barriere de publication."""

import duree
import pytest


def test_la_veille_est_l_ecart_entre_les_horloges(monkeypatch):
    c = duree.Chrono()
    # Deux heures ecoulees, vingt minutes eveille : 100 minutes de veille.
    t, e, p = c.depart
    monkeypatch.setattr(duree.time, "time", lambda: t + 7200)
    monkeypatch.setattr(duree, "eveille", lambda: e + 1200)
    monkeypatch.setattr(duree.time, "process_time", lambda: p + 900)
    # Au bit pres, la soustraction de grandes dates ne tombe pas juste.
    assert c.mesures() == pytest.approx((7200, 1200, 6000, 900), abs=.01)
    ligne = c.ligne(10, 2, "x;y")
    assert len(ligne.split(";")) == len(duree.ENTETE.split(";"))
    assert ligne.split(";")[2:8] == ["10", "2", "7200", "1200", "6000", "900"]


def test_l_horloge_d_eveil_avance():
    a = duree.eveille()
    for _ in range(10 ** 6):
        pass
    assert 0 <= duree.eveille() - a < 60


def test_une_ligne_par_execution(tmp_path, monkeypatch):
    monkeypatch.setattr(duree, "git", lambda *a: str(tmp_path))
    for k in range(2):
        duree.enregistrer(f"ligne{k}")
    assert (tmp_path / "durees_suite.csv").read_text(
        encoding="utf-8").split() == [duree.ENTETE, "ligne0", "ligne1"]


def test_chaque_execution_est_enregistree():
    """Le branchement : sans lui, rien n'est mesure."""
    texte = (duree.RACINE / "tests" / "conftest.py").read_text(
        encoding="utf-8")
    assert "pytest_terminal_summary" in texte and "enregistrer(" in texte
