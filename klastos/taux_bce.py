"""
KLASTOS21 - Taux de reference de l'euro, publies par la BCE.

DECISION DU 3 DECEMBRE 2026. Jusqu'ici, aucune source de taux n'etait
integree : le taux venait toujours d'un fichier fourni par l'utilisateur
(voir klastos/fx.py). Le client peut desormais recevoir son rapport dans
l'une des 29 devises publiees par la Banque centrale europeenne, ou en
euros, au taux du dernier jour ouvre.

Trois regles, arbitrees :

1. LE TAUX DE LA BANQUE PASSE AVANT. Un fichier de taux fourni par
   l'utilisateur est toujours prefere : c'est lui qui engage la transaction.
   La BCE ne sert qu'a defaut.
2. UNE CONVERSION AU TAUX BCE REND LA VALORISATION INDICATIVE. La BCE publie
   ces taux « a titre d'information » : ils ne reglent aucune transaction.
   Chaque taux porte donc `indicatif=True`, et le rapport en tire son statut.
3. PAS DE TAUX DE REPLI. Flux injoignable, illisible, ou taux de plus de
   MAX_RATE_AGE_DAYS jours : la conversion est REFUSEE, et le rapport reste
   dans la devise des prix. Aucune valeur n'est inventee ni gardee en dur.

Le reseau n'est appele que sur demande explicite d'une devise, jamais au
chargement du module. Le code ne contient aucun taux : seulement la liste
des codes ISO que la BCE publie, qui sert a proposer le choix sans
interroger le reseau.
"""

from __future__ import annotations

import datetime as _dt
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

from .fx import ExchangeRate, RateError

#: Le flux quotidien de la BCE : un fichier XML, sans cle ni abonnement.
URL_BCE = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"

#: Sentinelles de provenance. Le rapport les reconnait et les rend dans la
#: langue du document : voir `fx.ExchangeRate.libelle`.
SOURCE_BCE = "BCE"
REFERENCE_BCE = "eurofxref-daily"

#: Les devises que la BCE publie contre l'euro, verifiees sur le flux du
#: 2 decembre 2026. Des CODES, pas des taux : ils servent a proposer le
#: choix sans appel reseau. Une devise retiree par la BCE donnerait un refus
#: explicite (« la BCE ne publie pas ... »), jamais un taux invente.
DEVISES_BCE = (
    "AUD", "BRL", "CAD", "CHF", "CNY", "CZK", "DKK", "GBP", "HKD", "HUF",
    "IDR", "ILS", "INR", "ISK", "JPY", "KRW", "MXN", "MYR", "NOK", "NZD",
    "PHP", "PLN", "RON", "SEK", "SGD", "THB", "TRY", "USD", "ZAR",
)

#: Les devises proposees au client : l'euro, puis les 29 de la BCE.
DEVISES_PROPOSEES = ("EUR",) + tuple(d for d in DEVISES_BCE)

#: Delai de reponse du flux, en secondes. Au-dela, refus : un rapport ne
#: doit pas rester suspendu a un serveur.
DELAI_RESEAU = 10

#: Duree de conservation d'un flux lu, en secondes. La BCE publie une fois
#: par jour ouvre, vers 16 h, heure de Paris : relire a chaque analyse ne
#: servirait a rien, et une heure suffit pour prendre le taux du jour.
CACHE_SECONDES = 3600

_cache: dict[str, tuple[float, list[ExchangeRate]]] = {}


def lire_flux(xml: bytes | str) -> list[ExchangeRate]:
    """
    Les taux d'un flux BCE, en paires « EUR/XXX ».

    Fonction PURE, sans reseau : c'est elle qui est testee. Un flux sans
    date ou sans taux est une erreur, jamais une liste vide acceptee.
    """
    try:
        racine = ET.fromstring(xml)
    except ET.ParseError as e:
        raise RateError(f"Flux de la BCE illisible : {e}.") from None

    jour = None
    taux: list[ExchangeRate] = []
    for noeud in racine.iter():
        if noeud.tag.endswith("Cube") and noeud.get("time"):
            try:
                jour = _dt.date.fromisoformat(noeud.get("time"))
            except ValueError:
                raise RateError(
                    f"Flux de la BCE : date {noeud.get('time')!r} illisible."
                ) from None
        devise, valeur = noeud.get("currency"), noeud.get("rate")
        if devise and valeur:
            if jour is None:
                raise RateError("Flux de la BCE : taux sans date.")
            taux.append(ExchangeRate(
                pair=f"EUR/{devise.strip().upper()}",
                rate=float(valeur),
                as_of=jour,
                source=SOURCE_BCE,
                reference_name=REFERENCE_BCE,
                indicatif=True,
            ))
    if not taux:
        raise RateError("Flux de la BCE : aucun taux lu.")
    return taux


def _telecharger(url: str) -> bytes:
    requete = urllib.request.Request(url, headers={"User-Agent": "klastos21"})
    with urllib.request.urlopen(requete, timeout=DELAI_RESEAU) as reponse:
        return reponse.read()


def taux_bce(url: str = URL_BCE) -> list[ExchangeRate]:
    """
    Les taux du dernier jour ouvre, lus sur le flux de la BCE.

    Garde le flux une heure en memoire. En cas d'echec : RateError, sans
    taux de repli. L'age du taux est controle par `fx.convertir`, avec le
    meme seuil que pour un taux bancaire.
    """
    garde = _cache.get(url)
    if garde is not None and time.monotonic() - garde[0] < CACHE_SECONDES:
        return garde[1]
    try:
        brut = _telecharger(url)
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise RateError(
            f"Taux de la BCE injoignables ({e}). Aucune conversion : "
            "fournissez le taux de votre banque, ou gardez la devise des "
            "prix."
        ) from None
    taux = lire_flux(brut)
    _cache[url] = (time.monotonic(), taux)
    return taux
