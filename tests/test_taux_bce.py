"""
Taux de reference de la BCE (decision du 3 decembre 2026).

AUCUN APPEL RESEAU ICI : le flux est une fixture, au format exact de
eurofxref-daily.xml. Ses valeurs sont celles du flux du 2 decembre 2026
pour trois devises, relevees le 3 decembre.
"""

import datetime as dt
import urllib.error

import pytest

from klastos import taux_bce
from klastos.fx import RateError

FLUX = b"""<?xml version="1.0" encoding="UTF-8"?>
<gesmes:Envelope xmlns:gesmes="http://www.gesmes.org/xml/2002-08-01"
 xmlns="http://www.ecb.int/vocabulary/2002-08-01/eurofxref">
 <gesmes:subject>Reference rates</gesmes:subject>
 <gesmes:Sender><gesmes:name>European Central Bank</gesmes:name></gesmes:Sender>
 <Cube><Cube time='2026-12-02'>
  <Cube currency='USD' rate='1.0856'/>
  <Cube currency='JPY' rate='175.17'/>
  <Cube currency='KRW' rate='1441.01'/>
 </Cube></Cube>
</gesmes:Envelope>"""


def test_le_flux_donne_des_paires_eur_datees_et_indicatives():
    taux = taux_bce.lire_flux(FLUX)
    assert [(t.pair, t.rate) for t in taux] == [
        ("EUR/USD", 1.0856), ("EUR/JPY", 175.17), ("EUR/KRW", 1441.01)]
    assert {t.as_of for t in taux} == {dt.date(2026, 12, 2)}
    assert all(t.indicatif for t in taux)
    assert {t.source for t in taux} == {taux_bce.SOURCE_BCE}


@pytest.mark.parametrize("brut", [
    b"pas du xml",
    b"<Envelope><Cube time='2026-12-02'></Cube></Envelope>",
    b"<Envelope><Cube currency='USD' rate='1.08'/></Envelope>",
])
def test_un_flux_illisible_vide_ou_sans_date_est_refuse(brut):
    with pytest.raises(RateError):
        taux_bce.lire_flux(brut)


def test_on_propose_l_euro_et_les_29_devises_de_la_bce():
    assert len(taux_bce.DEVISES_BCE) == 29
    assert len(set(taux_bce.DEVISES_BCE)) == 29
    assert taux_bce.DEVISES_PROPOSEES[0] == "EUR"
    assert set(taux_bce.DEVISES_PROPOSEES) == {"EUR", *taux_bce.DEVISES_BCE}
    assert "EUR" not in taux_bce.DEVISES_BCE


def test_le_module_ne_contient_aucun_taux():
    """Des codes ISO, jamais une valeur : un taux en dur vieillit en silence."""
    import ast
    import inspect
    arbre = ast.parse(inspect.getsource(taux_bce))
    flottants = [n.value for n in ast.walk(arbre)
                 if isinstance(n, ast.Constant) and isinstance(n.value, float)]
    assert flottants == []


def test_bce_injoignable_leve_sans_taux_de_repli(monkeypatch):
    def panne(url):
        raise urllib.error.URLError("hors ligne")
    monkeypatch.setattr(taux_bce, "_telecharger", panne)
    monkeypatch.setattr(taux_bce, "_cache", {})
    with pytest.raises(RateError, match="injoignables"):
        taux_bce.taux_bce()


def test_le_flux_lu_est_garde_une_heure(monkeypatch):
    appels = []
    monkeypatch.setattr(taux_bce, "_telecharger",
                        lambda url: appels.append(url) or FLUX)
    monkeypatch.setattr(taux_bce, "_cache", {})
    taux_bce.taux_bce()
    taux_bce.taux_bce()
    assert len(appels) == 1


def test_un_echec_n_est_pas_garde(monkeypatch):
    """Une panne passagere ne doit pas bloquer l'heure suivante."""
    etat = {"panne": True}

    def flux(url):
        if etat["panne"]:
            raise urllib.error.URLError("hors ligne")
        return FLUX
    monkeypatch.setattr(taux_bce, "_telecharger", flux)
    monkeypatch.setattr(taux_bce, "_cache", {})
    with pytest.raises(RateError):
        taux_bce.taux_bce()
    etat["panne"] = False
    assert taux_bce.taux_bce()
