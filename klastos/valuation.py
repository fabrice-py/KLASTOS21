"""
KLASTOS21 - Valorisation d'un lot et prix maximal a payer.

Ce module consomme des prix, il n'en produit aucun. Les prix arrivent par
`klastos.providers`, sous la forme d'un `PriceSet` de `klastos.market`.

REGLE FONDATRICE
----------------
La valorisation ne s'appuie QUE sur des grandeurs fermes (cf. PROTOCOLE.md
section 2.1). Les teneurs elementaires sont identifiables ; la ventilation
par grade ne l'est pas. Un prix ne doit donc jamais dependre d'une
repartition NMC 622 / NMC 811.

CONVENTION DE MARCHE
--------------------
Un payable de black mass ne s'exprime pas en euros mais en POURCENTAGE d'un
prix de reference publie :

  nickel   -> LME Nickel cash official price
  cobalt   -> Fastmarkets cobalt standard grade, in-whs Rotterdam (point bas)
  lithium  -> carbonate de lithium qualite batterie, prix spot

Le manganese, le cuivre et l'aluminium ne sont generalement PAS payables :
ce sont des impuretes soumises a des teneurs maximales et a des penalites.

`value_lot()` n'a AUCUN jeu de prix par defaut. L'appelant doit declarer
explicitement d'ou viennent ses chiffres.
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field

#: Ecart relatif entre le dosage et la reconstruction a partir duquel le
#: rapport le signale. ARBITRE, et il ne pilote qu'un AVERTISSEMENT : la
#: valorisation retient le dosage dans tous les cas, ce seuil ne change
#: aucun chiffre.
#:
#: MESURE, sur six lots portant une phase absente du modele, l'ecart
#: relatif entre dosage et reconstruction pour les elements payables :
#:
#:     Li2CO3  3 %    Li 13,8   Ni  3,9   Co  4,6   Cu 0,0
#:     Li2CO3  5 %    Li 22,3   Ni  5,7   Co  6,8   Cu 0,0
#:     Li2CO3 10 %    Li 40,9   Ni  8,1   Co  9,7   Cu 0,0
#:     NiO     4 %    Li  4,3   Ni 11,5   Co  5,5   Cu 0,0
#:     NiO     8 %    Li  7,5   Ni 23,2   Co  9,6   Cu 0,0
#:     delithiee      Li 16,3   Ni 13,7   Co  2,0   Cu 0,0
#:
#: Un seuil a 5 % signale les ecarts qui portent la valeur - le lithium
#: dans les cas de carbonate, le nickel dans ceux d'oxyde - et laisse
#: passer les plus petits. IL N'EN ATTRAPE PAS LA TOTALITE : sur les
#: dix-huit ecarts portant un element reellement affecte, quatre restent
#: sous le seuil. Le cuivre, lui, n'est jamais touche, et ne pas le
#: signaler est juste.
#:
#: Une premiere redaction de ce commentaire annoncait « de 6 a 23 % » et
#: « un seuil a 5 % les attrape tous ». Les deux etaient faux, et aucun
#: test ne les gardait. `test_base_valorisation.py` verifie desormais
#: cette table.
ECART_DOSAGE_MODELE = 0.05

from .market import (LI_FRACTION_IN_LI2CO3, MAX_PRICE_AGE_DAYS,
                     NotAProductionSourceError, PayableTerms, PriceSet,
                     Specification, StalePriceError)


# ==========================================================================
# Valorisation
# ==========================================================================

@dataclass
class MetalContribution:
    """Apport d'un element a la valeur du lot, par tonne de matiere."""

    element: str
    grade_low: float
    grade_high: float
    price_per_tonne: float
    payable: float
    reference_name: str
    value_low: float
    value_high: float

    @property
    def value_mid(self) -> float:
        return 0.5 * (self.value_low + self.value_high)


@dataclass
class Valuation:
    """
    Valeur d'un lot et prix maximal a payer, exprimes en fourchette.

    La fourchette provient de l'incertitude sur les teneurs FERMES. Elle
    n'incorpore aucune grandeur non identifiable, par construction.
    """

    contributions: list[MetalContribution]
    currency: str
    gross_low: float
    gross_high: float
    processing_cost: float
    margin_rate: float
    max_price_low: float
    max_price_high: float

    #: Base commerciale de la valeur, reprise telle quelle de
    #: `PayableTerms.market` : « EXW Europe », « CIF Coree du Sud »...
    #: Elle est REPRISE, jamais devinee ni ecrite en dur : un payable de
    #: 57,75 % EXW et un payable de 72 % CIF ne decrivent pas le meme
    #: perimetre de frais, et afficher la mauvaise base donnerait un
    #: chiffre juste sous un intitule faux.
    incoterm: str = ""

    #: Humidite retenue, en POUR-CENT, ou None si elle n'a pas ete mesuree.
    #: Les teneurs etant sur matiere seche, la valeur calculee est une
    #: valeur par tonne SECHE. Le lot, lui, est pese humide.
    humidite: float | None = None
    spec_deviations: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    provenance: list[str] = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    @property
    def gross_mid(self) -> float:
        return 0.5 * (self.gross_low + self.gross_high)

    @property
    def max_price_mid(self) -> float:
        return 0.5 * (self.max_price_low + self.max_price_high)

    @property
    def spread(self) -> float:
        """Largeur de la fourchette de prix maximal, en unites monetaires."""
        return self.max_price_high - self.max_price_low

    @property
    def is_conforme(self) -> bool:
        return not self.spec_deviations

    def format_max_price(self) -> str:
        return (
            f"{self.max_price_low:,.0f} \u2013 {self.max_price_high:,.0f} "
            f"{self.currency}/t"
        )

    def format_gross(self) -> str:
        """
        La VALEUR PAYABLE : teneur x pourcentage payable x cours du metal.

        C'est ce chiffre, et non `max_price`, que le rapport met en tete.
        Les deux coincident tant qu'aucun cout n'est declare - c'est le cas
        par defaut - mais les confondre reviendrait a appeler \u00ab valeur
        payable \u00bb un montant dont on a soustrait des frais.
        """
        return (
            f"{self.gross_low:,.0f} \u2013 {self.gross_high:,.0f} "
            f"{self.currency}/t"
        )

    @property
    def couts_declares(self) -> bool:
        """Vrai si l'appelant a declare des couts ou une marge."""
        return bool(self.processing_cost) or bool(self.margin_rate)

    @property
    def part_seche(self) -> float:
        """Fraction seche du lot pese : 1 - h. Vaut 1 sans humidite."""
        return 1.0 if self.humidite is None else 1.0 - self.humidite / 100.0

    @property
    def gross_humide_low(self) -> float:
        return self.gross_low * self.part_seche

    @property
    def gross_humide_high(self) -> float:
        return self.gross_high * self.part_seche

    def format_gross_humide(self) -> str:
        """
        La valeur par tonne HUMIDE, c'est-a-dire par tonne pesee.

        Les teneurs portent sur la matiere seche ; le lot se pese et se
        transporte humide. Payer la valeur seche au tonnage humide revient
        a payer l'eau au prix du nickel.
        """
        return (
            f"{self.gross_humide_low:,.0f} – {self.gross_humide_high:,.0f} "
            f"{self.currency}/t"
        )


def value_lot(
    uncertainty_report,
    prices: PriceSet,
    terms: PayableTerms,
    spec: Specification | None = None,
    processing_cost: float = 0.0,
    margin_rate: float = 0.0,
    moisture: float | None = None,
    today: _dt.date | None = None,
    allow_stale: bool = False,
) -> Valuation:
    """
    Valorise un lot a partir d'un rapport d'incertitude.

    Parameters
    ----------
    uncertainty_report : sortie de klastos.uncertainty.propagate().
    prices : jeu de prix, OBLIGATOIRE et sans valeur par defaut. L'appelant
        doit declarer explicitement d'ou viennent ses chiffres.
    terms : conditions commerciales, egalement obligatoires.
    processing_cost : cout de traitement par tonne, meme devise que `prices`.
    margin_rate : marge visee, en fraction de la valeur brute.
    moisture : humidite du lot en POUR-CENT, ou None si elle n'a pas ete
        mesuree. Elle ne change AUCUN calcul de teneur : les teneurs sont
        deja sur matiere seche a ce stade. Elle sert a exprimer la meme
        valeur par tonne pesee.
    allow_stale : leve les verrous de fraicheur et de source. Reserve a la
        demonstration et aux tests. Jamais en production.

    Raises
    ------
    StalePriceError si un prix ou des conditions sont perimes.
    NotAProductionSourceError si le jeu de prix n'est pas declare comme
        source de production.
    """
    today = today or _dt.date.today()
    prices.check_currency()

    if not prices.is_production_source and not allow_stale:
        raise NotAProductionSourceError(
            f"Le jeu de prix {prices.label!r} (origine : {prices.origin or 'inconnue'}) "
            "n'est pas declare comme source de production. Brancher un flux via "
            "PriceProvider, ou passer allow_stale=True pour une demonstration."
        )

    avertissements: list[str] = []
    provenance: list[str] = []
    prix_utilises: list[dict] = []

    # Une MOYENNE PUBLIQUE n'est pas une demonstration : c'est une vraie
    # donnee, sourcee et datee, trop large pour etre opposee.
    from .providers import PINK_SHEET_ATTRIBUTION, USGS_ATTRIBUTION
    moyenne_publique = (not prices.is_production_source
                        and prices.origin in (PINK_SHEET_ATTRIBUTION,
                                              USGS_ATTRIBUTION))
    if not prices.is_production_source:
        avertissements.append(
            (f"Moyennes publiques : {prices.label}. "
             if moyenne_publique
             else f"Jeu de prix de demonstration : {prices.label}. ")
            + "Resultat non opposable."
        )

    # UNE COTATION FUTURE N'EXISTE PAS. Seul l'age maximal etait controle :
    # une date d'un an en avance donnait un age negatif, donc « frais ».
    # `allow_stale` ne leve pas ce refus : ce n'est pas un prix ancien.
    futurs = prices.futures(today)
    if futurs:
        raise StalePriceError(
            f"Cotations datees apres l'analyse pour {futurs}. "
            "Corriger la date dans le fichier de prix."
        )
    if terms.age_days(today) < 0:
        raise StalePriceError(
            f"Conditions commerciales datees apres l'analyse : "
            f"{terms.market}, {terms.as_of.isoformat()}."
        )

    perimes = prices.stale(today)
    if perimes and not allow_stale:
        raise StalePriceError(
            f"Prix perimes pour {perimes} (plus de {MAX_PRICE_AGE_DAYS} jours). "
            "Actualiser le flux avant toute valorisation opposable."
        )
    if perimes:
        avertissements.append(
            (f"Moyennes de plus de {MAX_PRICE_AGE_DAYS} jours : "
             if moyenne_publique
             else "Prix perimes utilises en mode demonstration : ")
            + f"{', '.join(perimes)}."
        )

    if terms.is_stale(today):
        msg = (
            f"Conditions commerciales perimees : {terms.market}, "
            f"datees du {terms.as_of.isoformat()} "
            f"({terms.age_days(today)} jours). Valeur indicative uniquement."
        )
        if not allow_stale:
            raise StalePriceError(msg)
        avertissements.append(msg)
    if not terms.validated:
        avertissements.append(
            f"Conditions commerciales non validees : {terms.market}. {terms.note}"
        )

    # --- teneurs fermes uniquement ----------------------------------------
    par_cle = uncertainty_report.by_key()
    teneurs_basses: dict[str, float] = {}
    teneurs_hautes: dict[str, float] = {}
    teneurs_med: dict[str, float] = {}
    for cle, r in par_cle.items():
        if not cle.startswith("el_"):
            continue
        el = cle[3:]
        if not r.identifiable:
            avertissements.append(
                f"Teneur en {el} non identifiable : exclue de la valorisation."
            )
            continue
        # ON VALORISE LE DOSAGE, PAS LA RECONSTRUCTION.
        #
        # `total_*` porte la teneur que le modele RECONSTRUIT apres
        # deconvolution, (A @ x). Tant que l'ajustement est bon, elle
        # coincide avec le dosage au millieme pres et le choix est sans
        # effet. Des qu'une phase manque au modele, les deux divergent :
        # nickel reconstruit a 15,3 % quand le bulletin en dit 17,6 %.
        #
        # Or un contrat de raffinage paie sur le DOSAGE. Valoriser la
        # reconstruction revient a facturer le lot sur un nombre que le
        # laboratoire n'a jamais mesure, et qu'aucune contrepartie
        # n'acceptera d'opposer.
        #
        # `assay_*` est renseigne pour les teneurs elementaires et pour
        # elles seules. Le repli sur `total_*` couvre le cas ou il ne
        # l'est pas - un rapport ancien, ou une grandeur sans dosage.
        if r.assay_lower is not None and r.assay_upper is not None:
            teneurs_basses[el] = max(0.0, r.assay_lower)
            teneurs_hautes[el] = max(0.0, r.assay_upper)
            # L'ECART EST RAPPORTE, jamais tu. C'est le seul endroit ou
            # le client peut voir que le modele et le bulletin ne disent
            # pas la meme chose sur un element qu'il paie.
            milieu_dose = 0.5 * (r.assay_lower + r.assay_upper)
            milieu_recons = 0.5 * ((r.total_lower or 0.0)
                                   + (r.total_upper or 0.0))
            if milieu_dose > 0:
                ecart = abs(milieu_recons - milieu_dose) / milieu_dose
                if ecart >= ECART_DOSAGE_MODELE:
                    avertissements.append(
                        f"{el} : le modele reconstruit "
                        f"{milieu_recons * 100:.2f} % la ou le bulletin "
                        f"dose {milieu_dose * 100:.2f} %, soit "
                        f"{ecart * 100:.0f} % d'ecart. La valorisation "
                        f"retient le dosage. Un ecart de cette ampleur "
                        f"signale une phase absente du modele."
                    )
        else:
            teneurs_basses[el] = max(0.0, r.total_lower)
            teneurs_hautes[el] = max(0.0, r.total_upper)
        teneurs_med[el] = max(0.0, r.median or 0.0)

    # --- contributions -----------------------------------------------------
    contributions: list[MetalContribution] = []
    brut_bas = brut_haut = 0.0

    for el, payable in terms.payables.items():
        if el not in teneurs_basses:
            avertissements.append(
                f"Element payable {el} absent du rapport : ignore."
            )
            continue
        p = prices.get(el)

        # Un prix cote en carbonate est ramene au lithium contenu.
        # La base est declaree dans le fichier de prix, pas devinee du nom.
        prix_effectif = p.value_per_tonne
        if p.basis == "Li2CO3":
            prix_effectif = p.value_per_tonne / LI_FRACTION_IN_LI2CO3

        v_bas = teneurs_basses[el] * prix_effectif * payable
        v_haut = teneurs_hautes[el] * prix_effectif * payable
        brut_bas += v_bas
        brut_haut += v_haut

        contributions.append(
            MetalContribution(
                element=el,
                grade_low=teneurs_basses[el],
                grade_high=teneurs_hautes[el],
                price_per_tonne=prix_effectif,
                payable=payable,
                reference_name=p.reference_name,
                value_low=v_bas,
                value_high=v_haut,
            )
        )
        provenance.append(
            f"{el} : {payable*100:.2f} % de {p.reference_name} "
            f"({p.value_per_tonne:,.0f} {p.currency}/t, {p.as_of.isoformat()}, "
            f"{p.source})"
        )
        prix_utilises.append({
            "metal": el, "reference": p.reference_name, "basis": p.basis,
            "valeur": p.value_per_tonne, "unite": f"{p.currency}/t",
            "date": p.as_of, "age": p.age_days(today), "source": p.source,
            "payable": payable,
        })

    if terms.lithium_included_in_ni_co and "Li" not in terms.payables:
        avertissements.append(
            "La valeur du lithium est reputee incluse dans les payables nickel "
            "et cobalt : elle n'est pas valorisee separement."
        )

    # --- masse inexpliquee -------------------------------------------------
    #
    # LE BULLETIN NE DIT PAS si la masse manquante est inerte ou si le
    # laboratoire a sous-dose : dans le second cas, la fourchette des seuls
    # dosages rate la vraie valeur (mesure : 78 % puis 22 % de couverture a
    # 6 et 11 % d'ecart). On elargit donc des DEUX cotes, toujours, et sans
    # seuil - un seuil ferait sauter le prix a 5,99 %. L'ecart contient deja
    # du bruit analytique : ce double compte joue vers la prudence.
    meta_amont = getattr(uncertainty_report, "meta", {})
    inexpliquee = meta_amont.get("masse_inexpliquee")
    if inexpliquee is None:
        c = meta_amont.get("closure")
        inexpliquee = c.gap if c is not None else 0.0
    brut_bas *= max(0.0, 1.0 - inexpliquee)
    brut_haut *= 1.0 + inexpliquee

    # --- conformite --------------------------------------------------------
    ecarts: list[str] = []
    if spec is not None:
        ecarts = spec.check(teneurs_med)
        if ecarts:
            avertissements.append(
                f"Lot non conforme a la specification {spec.name} : "
                "decote ou refus a prevoir, non chiffres en v0."
            )

    # --- prix maximal a payer ---------------------------------------------
    facteur = 1.0 - margin_rate
    pmax_bas = brut_bas * facteur - processing_cost
    pmax_haut = brut_haut * facteur - processing_cost

    # --- diagnostics amont -------------------------------------------------
    # LE MESSAGE DE BOUCLAGE N'EST PAS REPRIS ICI. `report.py` le rend deja
    # depuis le statut, dans la langue du document : le reprendre produisait
    # un avertissement EN DOUBLE, en francais dans un rapport anglais, et
    # begayant - « Bouclage massique : Bouclage massique degrade : ... ».
    # Le statut passe dans `meta`, pour qui en a besoin sans la prose.
    bouclage = getattr(uncertainty_report, "meta", {}).get("closure")

    if uncertainty_report.degeneracy > 0:
        avertissements.append(
            f"Systeme degenere ({uncertainty_report.degeneracy} degre(s) de "
            "liberte). La valorisation ne repose que sur les teneurs "
            "elementaires, qui restent fermes."
        )

    return Valuation(
        contributions=contributions,
        currency=prices.currency,
        gross_low=brut_bas,
        gross_high=brut_haut,
        processing_cost=processing_cost,
        margin_rate=margin_rate,
        max_price_low=pmax_bas,
        max_price_high=pmax_haut,
        incoterm=terms.market,
        humidite=moisture,
        spec_deviations=ecarts,
        warnings=avertissements,
        provenance=provenance,
        meta={
            "terms": terms,
            "prix_utilises": prix_utilises,
            "masse_inexpliquee": inexpliquee,
            "source_production": prices.is_production_source,
            "moyenne_publique": moyenne_publique,
            "prix_perimes": perimes,
            "termes_perimes": terms.is_stale(today),
            "prices_label": prices.label,
            "prices_origin": prices.origin,
            # Statut de bouclage, sans sa prose : le rendu appartient au
            # rapport, qui connait la langue du document.
            "closure_status": getattr(bouclage, "status", None),
            "moisture": moisture,
            # Conversion de devises, si le jeu de prix en porte une. On lit
            # un attribut optionnel plutot que d'importer `fx` : `valuation`
            # n'a aucune raison de dependre de la conversion, et un jeu non
            # converti doit continuer de passer sans rien savoir d'elle.
            "fx": tuple(
                c for _, c in sorted(getattr(prices, "conversions", {}).items())
                if c.convertie
            ),
            # Droit d'afficher ces prix a un tiers. Transporte jusqu'au
            # rapport, qui est le seul endroit ou la question se pose.
            "redistribution_licensed": prices.redistribution_licensed,
            "as_of": today,
            "grades_median": teneurs_med,
        },
    )
