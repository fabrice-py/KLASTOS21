"""
KLASTOS21 - Assemblage du rapport client.

Ce module ne calcule rien. Il assemble les sorties des modules amont en un
livrable, et il fait respecter les engagements du protocole au moment ou le
resultat quitte le systeme.

Trois responsabilites, et trois seulement
-----------------------------------------
1. SEPARER ce qui est ferme de ce qui ne l'est pas. Un client ne doit jamais
   avoir a deviner quel chiffre il peut opposer a son fournisseur.
2. PORTER les mentions normalisees du protocole : non-identifiabilite, note
   carbone, piege du sommet, limite de detection des attestations.
3. REFUSER de sortir. Une donnee synthetique, une source de prix de
   demonstration ou un bulletin hors tolerance ne doivent pas produire de
   livrable presentable.

Ce que le rapport ne fait jamais
--------------------------------
- Afficher une valeur ponctuelle pour une grandeur non identifiable.
- Presenter une valorisation sans sa fourchette.
- Omettre la provenance d'un prix ou le texte d'une attestation.
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field

from . import i18n
from .identifiability import NOTE_CARBONE, NOTE_NON_IDENTIFIABLE
from .elements import ELEMENTS
from .solver import (CLOSURE_ALERT, CLOSURE_REJECT, CLOSURE_REJECT_OVER,
                     RESIDU_ALERTE, RESIDU_REJET, STATUT_ALERTE, STATUT_OK)
from .uncertainty import (SOURCE_STRUCTURELLE, WELL_DETERMINED_ABS_FLOOR,
                          UncertaintyReport)
from .valuation import ECART_DOSAGE_MODELE, Valuation

# Mentions reprises telles quelles du protocole. Vue francaise du catalogue.
MENTION_DETECTION = i18n.t("rapport.mention.detection", "fr")

MENTION_VALORISATION = i18n.t("rapport.mention.valorisation", "fr")

MENTION_FOURCHETTE = i18n.t("rapport.mention.fourchette", "fr")

#: Destinataires possibles d'un rapport. Le systeme ne devine pas si un
#: document sort de la maison : il le demande.
DESTINATAIRE_TIERS = "tiers"
DESTINATAIRE_INTERNE = "interne"

#: Les textes du rapport vivent desormais au catalogue i18n. Les constantes
#: ci-dessous en sont la VUE FRANCAISE, conservee parce qu'une quinzaine
#: d'appelants et de tests les importent par leur nom. Le rendu, lui, ne les
#: utilise pas : il demande la langue du rapport au catalogue.
REFUS_REDIFFUSION = i18n.CATALOGUE["rapport.mention.refus_rediffusion"]["fr"]

#: Titre de la section de scenario. Le rendu HTML s'y reconnait, donc il est
#: nomme une fois et reutilise.
TITRE_SCENARIO = i18n.t("rapport.section.scenario", "fr")

TITRE_DRX = i18n.t("rapport.section.drx", "fr")

MENTION_DRX = i18n.t("rapport.mention.drx", "fr")

MENTION_DRX_CONFLIT = i18n.t("rapport.mention.drx_conflit", "fr")

#: Au-dela de cette part de tirages en conflit, le rapport avertit.
DRX_CONFLIT_ALERTE = 0.20

TITRE_CONSEIL = i18n.t("rapport.section.conseil", "fr")

#: Identifiants stables des sections. Ils remplacent le titre comme cle :
#: `LIBELLES_STATUT_PAR_SECTION` etait indexe par le TITRE francais, donc
#: traduire un titre vidait la colonne « statut » sans lever. Voir i18n.py.
SECTION_DIAGNOSTIC = "diagnostic"
SECTION_FERMES = "grandeurs_fermes"
SECTION_MAL_DETERMINEES = "mal_determinees"
SECTION_VENTILATION = "ventilation"
SECTION_REDUIRE = "reduire"
SECTION_SENSIBLES = "sensibles"
SECTION_SCENARIO = "scenario"
SECTION_DRX = "drx"
SECTION_CONSEIL = "conseil"
SECTION_VALORISATION = "valorisation"
SECTION_SPECIFICATION = "specification"

#: Identifiants stables des lignes nommees de la section valorisation. Ce
#: sont les seules lignes qu'un rendu doit pouvoir retrouver : les autres
#: sont une par element payable et se parcourent en bloc.
LIGNE_COUT = "valorisation_cout"
LIGNE_MARGE = "valorisation_marge"
LIGNE_PAYABLE = "valorisation_payable"
LIGNE_PAYABLE_HUMIDE = "valorisation_payable_humide"
#: Bouclage apres conversion sur matiere seche. Il INFORME ; le verdict
#: reste porte par le bouclage du bulletin tel que lu.
LIGNE_BOUCLAGE_SEC = "diagnostic_bouclage_sec"

#: Adequation du modele. Portee par une CLE et non par son libelle :
#: le rendu la cherche pour la peindre, et un libelle traduit ne se
#: retrouve pas en anglais.
LIGNE_RESIDU = "diagnostic_residu"
LIGNE_BOUCLAGE = "diagnostic_bouclage"
LIGNE_MASSE = "valorisation_masse_inexpliquee"
LIGNE_INEXPLIQUEE = "diagnostic_masse_inexpliquee"
#: N'apparait QUE si l'appelant a declare des couts. Le logiciel n'en
#: invente aucun.
LIGNE_PRIX_NET = "valorisation_prix_net"

#: Statut -> cle i18n, par defaut : le statut repond alors a la question
#: "cette grandeur est-elle determinee ?".
STATUT_DEFAUT: dict[str, str] = {
    "ferme": "rapport.statut.ferme",
    "ferme_large": "rapport.statut.ferme_large",
    "ouvert": "rapport.statut.ouvert",
}

#: Sections ou le statut repond a une AUTRE question, parce que leurs valeurs
#: sont des largeurs et non des positions. Table unique, consommee par les
#: deux rendus : sans elle, le Markdown disait "ferme" la ou le HTML disait
#: "reductible", et les deux documents se contredisaient sur la meme ligne.
STATUT_PAR_SECTION: dict[str, dict[str, str]] = {
    SECTION_MAL_DETERMINEES: {
        "ferme_large": "rapport.statut.mal_determinee",
    },
    SECTION_REDUIRE: {
        "ferme": "rapport.statut.reductible",
        "ferme_large": "rapport.statut.reductible",
        "ouvert": "rapport.statut.irreductible",
    },
    SECTION_SENSIBLES: {
        "ferme": "rapport.statut.reductible",
        "ferme_large": "rapport.statut.reductible",
        "ouvert": "rapport.statut.irreductible",
    },
    SECTION_SCENARIO: {
        "ferme": "rapport.statut.deviendrait_ferme",
        "ferme_large": "rapport.statut.deviendrait_ferme",
        "ouvert": "rapport.statut.resterait_ouverte",
    },
    SECTION_DRX: {
        "ferme": "rapport.statut.resserree",
        "ferme_large": "rapport.statut.resserree",
        "ouvert": "rapport.statut.inchangee",
    },
    SECTION_CONSEIL: {
        "ferme": "rapport.statut.gain_pire_cas",
        "ferme_large": "rapport.statut.gain_pire_cas",
        "ouvert": "rapport.statut.sans_effet",
    },
}

#: Titres -> cle de section. Transitoire : il existe pour que les appelants
#: qui designent encore une section par son titre francais continuent de
#: fonctionner le temps de la migration. Toute nouvelle ecriture passe par
#: les constantes SECTION_*.
_CLE_PAR_TITRE: dict[str, str] = {
    i18n.t(f"rapport.section.{c}", "fr"): c
    for c in (SECTION_DIAGNOSTIC, SECTION_FERMES, SECTION_MAL_DETERMINEES,
              SECTION_VENTILATION,
              SECTION_REDUIRE, SECTION_SENSIBLES, SECTION_SCENARIO,
              SECTION_DRX, SECTION_CONSEIL, SECTION_VALORISATION,
              SECTION_SPECIFICATION)
}


def libelle_statut(section: str, status: str,
                   langue: str = i18n.DEFAUT) -> str:
    """
    Libelle du statut, selon la question que pose la section.

    `section` est une cle SECTION_*. Un titre francais est encore accepte,
    le temps de la migration, et traduit en cle.
    """
    cle_section = section if section in STATUT_PAR_SECTION else \
        _CLE_PAR_TITRE.get(section, section)
    table = STATUT_PAR_SECTION.get(cle_section, STATUT_DEFAUT)
    cle = table.get(status)
    return i18n.t(cle, langue) if cle else ""

MENTION_CONSEIL = i18n.t("rapport.mention.conseil", "fr")

MENTION_SCENARIO = i18n.t("rapport.mention.scenario", "fr")

#: Base de mesure des largeurs du scenario. Sans cette mention, le client lit
#: deux largeurs differentes pour la meme grandeur dans deux sections, sans
#: comprendre qu'elles ne mesurent pas la meme chose.
MENTION_SCENARIO_BASE = i18n.t("rapport.mention.scenario_base", "fr")

#: Avertissement de fond, verrouille par un test. Il interdit la seule
#: facon simple - et fausse - de produire cette section.
MENTION_SCENARIO_PIEGE = i18n.t("rapport.mention.scenario_piege", "fr")


class ReportRefused(RuntimeError):
    """Le rapport ne peut pas etre emis en l'etat."""


@dataclass
class ReportRow:
    """
    Une ligne du rapport.

    `value` est le texte deja formate, ce qui suffit au rendu Markdown. Les
    bornes NUMERIQUES sont conservees en plus, car le rendu HTML dessine des
    barres d'intervalle : c'est la seule maniere de montrer d'un coup d'oeil
    qu'une grandeur ferme est un trait fin et qu'un domaine compatible est
    une bande large. Un tableau de chiffres ne le fait pas voir.
    """

    label: str
    value: str
    status: str = ""   # "ferme" | "ferme_large" | "ouvert" | ""
    note: str = ""
    low: float | None = None       # borne basse, en fraction massique
    high: float | None = None      # borne haute
    point: float | None = None     # valeur centrale, si elle a un sens

    # Identifiant stable, independant de la langue, sur le modele de
    # `ReportSection.cle`. `label` est du TEXTE AFFICHE.
    #
    # Il existe parce que `render_html._verdict()` retrouvait la ligne du
    # prix en cherchant la chaine « MAXIMAL » dans le libelle francais.
    # Renommer ce libelle faisait disparaitre l'encadre de tete du rapport
    # SANS RIEN LEVER, et le rapport anglais ne portait deja pas ce mot.
    cle: str = ""

    # Gravite du diagnostic porte par la ligne : "" | "ok" | "alerte" |
    # "rejet". C'est une DONNEE, pas une mise en forme. Elle existe parce
    # qu'un rendu ne doit jamais deduire la gravite en cherchant un mot dans
    # une phrase francaise : le message de bouclage degrade ne contient pas
    # le mot "alerte", et une telle heuristique affichait un lot en alerte
    # comme conforme.
    severity: str = ""

    @property
    def has_bar(self) -> bool:
        return self.low is not None and self.high is not None


@dataclass
class ReportSection:
    title: str
    intro: str = ""
    rows: list[ReportRow] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    # Identifiant stable, independant de la langue. `title` est du TEXTE
    # AFFICHE : il change avec la langue du rapport, donc il ne peut pas
    # servir a reconnaitre une section. Les rendus s'appuient sur `cle`.
    cle: str = ""

    def ligne(self, cle: str) -> ReportRow | None:
        """
        Rend une ligne par sa CLE, jamais par son libelle.

        `render_html._verdict()` cherchait la ligne du prix avec
        « "MAXIMAL" in r.label.upper() ». Le libelle etant traduit, le
        rapport anglais ne portait deja pas ce mot, et le renommer faisait
        disparaitre l'encadre de tete sans rien lever.
        """
        return next((r for r in self.rows if r.cle and r.cle == cle), None)


@dataclass
class LotReport:
    """Le livrable assemble."""

    lot_id: str
    client: str
    issued_on: _dt.date
    sections: list[ReportSection] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
    traceability: list[str] = field(default_factory=list)
    is_demo: bool = False
    meta: dict = field(default_factory=dict)

    #: Langue du document. Le protocole n'etant pas traduit, un rapport
    #: anglais le cite en declarant sa langue : voir i18n.py.
    langue: str = i18n.DEFAUT

    @property
    def estampille(self) -> str:
        """
        « exemple », « epreuve » ou rien. Sans client, le document ne nomme
        personne : il n'est pas livrable, et il le DIT. La demonstration du
        site remplit la meme condition ; son mode est nomme, il ne la
        contourne pas.
        """
        if self.meta.get("exemple"):
            return "exemple"
        return "" if self.client.strip() else "epreuve"

    def identite(self) -> list[tuple[str, str]]:
        """Les lignes d'en-tete : (libelle, valeur). Lues par les rendus."""
        lg = i18n.langue_valide(self.langue)

        def t(cle: str) -> str:
            return i18n.t(f"rapport.doc.{cle}", lg)
        # Un rapport assemble a la main n'a pas de numero : rien n'est invente.
        return [(lib, v) for lib, v in (
            (t("numero"), self.meta.get("numero", "")),
            (t("reference"), self.meta.get("reference", self.lot_id)
             or t("reference_vide")),
            (t("client"), self.client if self.client.strip()
             else t("client_vide")),
            (t("emis_le"), self.issued_on.isoformat()),
            (t("moteur"), self.meta.get("version", ""))) if v]

    def section(self, ref: str) -> ReportSection | None:
        """
        Rend une section par sa CLE, ou par son titre.

        La recherche par cle d'abord : c'est la seule qui survive a un
        changement de langue. La recherche par titre reste acceptee pour les
        appelants ecrits avant l'introduction des cles.
        """
        par_cle = next((s for s in self.sections if s.cle and s.cle == ref),
                       None)
        if par_cle is not None:
            return par_cle
        return next((s for s in self.sections if s.title == ref), None)

    # ------------------------------------------------------------------
    def to_markdown(self) -> str:
        lg = i18n.langue_valide(self.langue)

        def tr(cle: str, **champs: object) -> str:
            return i18n.t(cle, lg, **champs)

        L: list[str] = []
        L += [f"# {tr('rapport.doc.titre_nu')}", ""]
        L += [f"**{k}** : {v}  " for k, v in self.identite()] + [""]

        # La mention ouvre le document. `is_demo` pose a la main reste
        # honore : un rapport de demonstration ne peut pas perdre la sienne.
        for titre, texte, remedes in mentions_de_statut(self):
            L += [f"> **{titre.upper()}** {texte}", ""]
        for titre, lignes in blocs_de_conclusion(self):
            L += [f"**{titre}**", ""] + [f"- {x}" for x in lignes] + [""]

        entete = (f"| {tr('rapport.doc.col_grandeur')} "
                  f"| {tr('rapport.doc.col_valeur')} "
                  f"| {tr('rapport.doc.col_statut')} |")
        for s in self.sections:
            L += [f"## {s.title}", ""]
            if s.intro:
                L += [s.intro, ""]
            if s.rows:
                L += [entete, "|---|---|---|"]
                for r in s.rows:
                    # Par la CLE, jamais par le titre : le titre est traduit.
                    statut = libelle_statut(s.cle or s.title, r.status, lg)
                    L.append(f"| {r.label} | {r.value} | {statut} |")
                L.append("")
            for n in s.notes:
                L += [f"*{n}*", ""]

        if self.warnings:
            L += [f"## {tr('rapport.section.avertissements')}", ""]
            L += [f"- {w}" for w in self.warnings] + [""]

        if self.limitations:
            L += [f"## {tr('rapport.section.limites')}", ""]
            L += [f"- {m}" for m in self.limitations] + [""]

        prix = lignes_de_prix(self)
        if prix:
            cols = [tr(f"rapport.prix.col_{c}") for c in COLONNES_PRIX]
            L += [f"## {tr('rapport.section.prix')}", "",
                  "| " + " | ".join(cols) + " |",
                  "|" + "---|" * len(cols)]
            L += ["| " + " | ".join(p) + " |" for p in prix] + [""]
            L += [f"*{tr('rapport.prix.note')}*", ""]

        if self.traceability:
            L += [f"## {tr('rapport.section.tracabilite')}", ""]
            L += [f"- {t}" for t in self.traceability] + [""]

        # Le document se termine sur une action, jamais sur une reserve.
        suite = suite_a_donner(self)
        if suite:
            L += [f"## {tr('rapport.section.suite')}", ""]
            for titre, lignes in suite:
                L += [titre, ""] + [f"- {x}" for x in lignes] + [""]

        L += ["---", "",
              f"*{tr('rapport.doc.pied')} {tr('rapport.protocole.renvoi')}*"]
        return "\n".join(L)


# ==========================================================================
# Assemblage
# ==========================================================================


STATUT_DEMONSTRATION = "demonstration"
STATUT_INDICATIF = "indicatif"
STATUT_NON_OPPOSABLE = "non_opposable"
STATUT_OPPOSABLE = "opposable"

COLONNES_PRIX = ("metal", "reference", "valeur", "date", "age", "source",
                 "payable")


def _diagnostics_en_alerte(section) -> list[str]:
    """
    Les motifs que le DIAGNOSTIC impose au document.

    Le statut se lit sur les lignes memes que le client voit : il ne peut
    pas les contredire. Une ligne de diagnostic ajoutee demain, en alerte,
    interdit donc « opposable » sans que personne ait a y penser.
    """
    motifs = []
    for r in section.rows:
        if r.severity in ("", "neutre", STATUT_OK):
            continue
        # Un bouclage en ALERTE n'interdit pas : il se voit, et il elargit la
        # fourchette. Seul son rejet interdit.
        if (r.cle in (LIGNE_BOUCLAGE, LIGNE_INEXPLIQUEE)
                and r.severity == STATUT_ALERTE):
            continue
        motifs.append({LIGNE_BOUCLAGE: "bouclage",
                       LIGNE_RESIDU: "residu"}.get(r.cle, "diagnostic"))
    return motifs


#: Avertissements qui signalent des prix de demonstration.
AVERT_DEMONSTRATION = ("prix_demo", "prix_perimes_demo")


def _prix_de_demonstration(valuation) -> bool:
    """
    Vrai si la valorisation repose sur des prix de demonstration.

    Lu sur la CLE de l'avertissement, plus sur son texte : chercher
    « demonstration » dans la phrase interdisait de lui rendre ses accents
    (3 decembre 2026). Une valorisation construite a la main, sans cles,
    est encore lue sur le texte, avec ou sans accent.
    """
    cles = valuation.meta.get("avertissements")
    if cles is not None:
        return any(c in AVERT_DEMONSTRATION for c, _ in cles)
    return any(m in w.lower() for w in valuation.warnings
               for m in ("demonstration", "démonstration"))


def _statut_document(valuation, attestee: bool, diagnostics: list[str],
                     demonstration: bool,
                     estampille: str = "") -> tuple[str, list[str]]:
    """
    Le statut du document, et ses motifs. Le doute va au plus contraignant.

    « Opposable » exige TOUT : une source de production, des prix et des
    conditions commerciales dans leurs delais, des conditions validees, et
    une attestation de provenance appliquee.
    """
    m = valuation.meta if valuation is not None else {}
    motifs = list(dict.fromkeys(diagnostics))
    if not attestee:
        motifs.append("sans_attestation")
    if m.get("moyenne_publique"):
        motifs.append("moyenne_publique")
    elif m.get("prix_perimes"):
        motifs.append("prix_perimes")
    if m.get("taux_indicatifs"):
        motifs.append("taux_bce")
    if m.get("termes_perimes"):
        motifs.append("termes_perimes")
    elif valuation is not None and not m["terms"].validated:
        motifs.append("termes_non_valides")
    # Un document qui ne nomme aucune partie ne peut etre oppose a personne.
    if estampille and valuation is not None:
        motifs.append({"epreuve": "sans_client"}.get(estampille, estampille))

    if demonstration or (m and not m.get("source_production")
                         and not m.get("moyenne_publique")):
        statut = STATUT_DEMONSTRATION
    elif (m.get("moyenne_publique") or m.get("prix_perimes")
          or m.get("taux_indicatifs")):
        statut = STATUT_INDICATIF
    elif motifs:
        statut = STATUT_NON_OPPOSABLE
    else:
        # Sans valorisation, il n'y a rien dont declarer l'opposabilite.
        statut = STATUT_OPPOSABLE if valuation is not None else ""
    return statut, motifs


def _seuil_rejet(bouclage) -> float:
    """Le seuil de REFERENCE, dans le sens de l'ecart."""
    return CLOSURE_REJECT_OVER if bouclage.signed_gap > 0 else CLOSURE_REJECT


def _pistes_bouclage(bouclage, uncertainty, lg: str) -> list[str]:
    """Ce qui peut reduire l'ecart. Rien n'est promis."""
    doses = {r.key[3:] for r in uncertainty.results
             if r.key.startswith("el_") and r.assay_lower is not None}
    # Ni oxygene ni hydrogene : aucun bulletin de routine ne les dose, et
    # le bouclage se juge sur les phases, qui les portent deja.
    manquants = [e for e in ELEMENTS if e not in doses and e not in "OH"]
    if manquants:
        return [i18n.t("rapport.statut.remede.doser", lg,
                       liste=", ".join(manquants))]
    if bouclage.signed_gap < 0:
        return [i18n.t("rapport.statut.remede.masse", lg)]
    return []


def _liste_hors_modele(hors: dict[str, float], maxi: int = 6,
                       lg: str = i18n.DEFAUT) -> str:
    """
    Les elements hors modele, par masse. Une teneur fausse resserrerait la
    fourchette : la plus lourde doit donc se lire, en premiere page.
    """
    tri = sorted(hors.items(), key=lambda kv: -kv[1])
    vus = [f"{el} {i18n.nombre(v * 100, '.2f', lg)}" for el, v in tri[:maxi]]
    return ", ".join(vus) + (f", +{len(tri) - maxi}" if len(tri) > maxi
                             else "")


def _alerte_bouclage(bouclage, uncertainty, valorise: bool, lg: str):
    """
    L'alerte de bouclage, OBLIGATOIRE et en tete, quel que soit le statut.
    Le seuil de reference compte autant que celui de la demande : le
    relacher a la main n'efface pas l'alerte.
    """
    if bouclage is None:
        return None
    hors = uncertainty.meta.get("hors_modele", {})
    reste = uncertainty.meta.get("masse_inexpliquee", bouclage.gap)
    if bouclage.status == STATUT_OK and reste < CLOSURE_ALERT:
        return None
    phrases = [i18n.t("rapport.alerte.ecart", lg,
                      ecart=f"{i18n.nombre(bouclage.gap * 100, '.2f', lg)}")]
    if hors:
        phrases.append(i18n.t("rapport.alerte.hors_modele", lg,
                              part=f"{i18n.nombre(sum(hors.values()) * 100, '.2f', lg)}",
                              liste=_liste_hors_modele(hors, lg=lg)))
    phrases.append(i18n.t("rapport.alerte.reste", lg,
                          part=f"{i18n.nombre(reste * 100, '.2f', lg)}"))
    if valorise:
        phrases.append(i18n.t("rapport.alerte.repercutee", lg))
    return (i18n.t("rapport.statut.motif.alerte_bouclage", lg),
            " ".join(phrases), _pistes_bouclage(bouclage, uncertainty, lg))


def _remedes(motifs: list[str], bouclage, uncertainty, lg: str) -> list[str]:
    """
    Ce qui rendrait le document opposable, un remede par motif.

    Un document non opposable n'est pas un document rate : il dit quoi
    faire. Aucun remede de bouclage n'est promis - personne ne sait, avant
    de l'avoir mesuree, d'ou vient la masse manquante.
    """
    out = []
    for m in motifs:
        if m == "bouclage":
            if bouclage is None:
                continue
            champs = dict(ecart=f"{i18n.nombre(bouclage.gap * 100, '.2f', lg)}",
                          seuil=f"{i18n.nombre(_seuil_rejet(bouclage) * 100, 'g', lg)}")
            # Un seuil durci a la main peut alerter sous la reference : dire
            # « sous 6 % (ici 5,6 %) » n'aurait aucun sens.
            if bouclage.gap >= _seuil_rejet(bouclage):
                out.append(i18n.t("rapport.statut.remede.bouclage", lg,
                                  **champs))
            out += _pistes_bouclage(bouclage, uncertainty, lg)
        else:
            out.append(i18n.t(f"rapport.statut.remede.{m}", lg))
    return out


def mentions_de_statut(rapport) -> list[tuple[str, str, list[str]]]:
    """Les mentions de tete : (titre, motifs, remedes). Lues par les rendus."""
    lg = i18n.langue_valide(rapport.langue)
    statut = rapport.meta.get("statut", "")
    if rapport.is_demo and statut not in (STATUT_DEMONSTRATION,
                                          STATUT_INDICATIF):
        statut = STATUT_DEMONSTRATION
    # L'alerte de bouclage suit TOUJOURS le statut, opposable compris.
    alerte = rapport.meta.get("alerte_bouclage")
    suite = [alerte] if alerte else []
    e = rapport.estampille
    tete = ([(i18n.t(f"rapport.{e}.titre", lg),
              i18n.t(f"rapport.{e}.texte", lg), [])] if e else [])
    if not statut:
        return tete + suite
    # Les deux autres statuts s'expliquent par leurs seuls motifs.
    prix = "_prix" if (statut == STATUT_DEMONSTRATION and rapport.meta.get(
        "prix_illustratifs")) else ""
    texte = (i18n.t(f"rapport.statut.{statut}.texte{prix}", lg)
             if statut in (STATUT_DEMONSTRATION, STATUT_OPPOSABLE) else "")
    motifs = [i18n.t(f"rapport.statut.motif.{m}", lg)
              for m in rapport.meta.get("motifs", [])]
    remedes = (rapport.meta.get("remedes", [])
               if statut in (STATUT_INDICATIF, STATUT_NON_OPPOSABLE) else [])
    return tete + [(i18n.t(f"rapport.statut.{statut}.titre{prix}", lg),
             " ".join([texte] + motifs).strip(), remedes)] + suite


def cle_remedes(rapport, titre: str) -> str:
    """L'intitule de la liste : on rend opposable, ou on reduit l'ecart."""
    alerte = rapport.meta.get("alerte_bouclage")
    return ("rapport.alerte.pistes" if alerte and alerte[0] == titre
            else "rapport.statut.remede.titre")


def blocs_de_conclusion(rapport) -> list[tuple[str, list[str]]]:
    """La conclusion de premiere page : (titre, phrases)."""
    c = rapport.meta.get("conclusion")
    lg = i18n.langue_valide(rapport.langue)
    return [(i18n.t(f"rapport.conclusion.titre.{cle}", lg), lignes)
            for cle, lignes in (c.blocs() if c else [])]


def suite_a_donner(rapport) -> list[tuple[str, list[str]]]:
    """La DERNIERE section : ce qu'il reste a fournir ou a mesurer."""
    lg = i18n.langue_valide(rapport.langue)
    out = [(i18n.t(cle_remedes(rapport, titre), lg), remedes)
           for titre, _, remedes in mentions_de_statut(rapport) if remedes]
    c = rapport.meta.get("conclusion")
    if c and c.leviers:
        out.append((i18n.t("rapport.conclusion.titre.leviers", lg),
                    c.leviers))
    return out


def lignes_de_prix(rapport) -> list[tuple[str, ...]]:
    """L'annexe « Prix utilises », une ligne par metal PAYE."""
    lg = i18n.langue_valide(rapport.langue)
    return [(p["metal"],
             p["reference"] + (f" ({p['basis']})" if p["basis"] != "metal"
                               else ""),
             f"{i18n.montant(p['valeur'], 0, lg)} {p['unite']}",
             p["date"].isoformat(),
             i18n.t("rapport.prix.age", lg, n=p["age"]), p["source"],
             f"{i18n.nombre(p['payable'] * 100, '.2f', lg)} %")
            for p in rapport.meta.get("prix_utilises", [])]


def _remonter_les_notes(section: "ReportSection") -> None:
    """
    Fait remonter les notes de LIGNE en notes de SECTION, dedoublonnees.

    Pourquoi cette fonction existe
    ------------------------------
    `ReportRow.note` n'etait rendue nulle part : ni `to_markdown`, ni
    `to_html` ne la lisent. Mesure sur un lot reel : 26 notes de ligne
    posees, 7 seulement atteignaient un document - et seulement parce que
    cette fonction-ci existait en dur, pour la seule section des grandeurs
    fermes.

    Les rendre ligne par ligne aurait produit de la REPETITION plutot que de
    l'information : neuf lignes de la ventilation portaient la meme phrase,
    six de la section « reduire » une autre, et trois du scenario repetaient
    simplement leur colonne de statut. C'est vraisemblablement pour cela que
    le rendu ne les a jamais lues.

    On les remonte donc une fois par section, dedoublonnees, en sautant ce
    que la section dit deja. Une note distincte qui s'applique a une seule
    ligne garde son etiquette ; une note partagee par plusieurs lignes
    devient une phrase de section, sans etiquette - c'est devenu un fait sur
    la section, pas sur une ligne.
    """
    par_note: dict[str, list[str]] = {}
    for r in section.rows:
        if r.note:
            par_note.setdefault(r.note, []).append(r.label)

    deja = " ".join(section.notes) + " " + (section.intro or "")
    for note, labels in par_note.items():
        if note in deja:
            continue
        section.notes.append(f"{labels[0]} : {note}" if len(labels) == 1
                             else note)

def _note_dosage(r, lg: str) -> str:
    """
    Le dosage et la reconstruction, cote a cote, quand ils divergent.

    POURQUOI CETTE NOTE EXISTE. La valeur affichee pour une teneur
    elementaire est celle que le MODELE reconstruit apres deconvolution.
    Le laboratoire, lui, a rendu un dosage. Tant que l'ajustement est bon
    les deux coincident et il n'y a rien a dire ; des qu'une phase manque
    au modele, ils divergent - nickel reconstruit a 15,3 % quand le
    bulletin en dit 17,6 %.

    Le client ne pouvait pas voir cet ecart. Il paie dessus.

    La note ne parait QUE lorsque l'ecart depasse le seuil. Posee
    systematiquement, elle serait du bruit sur tous les lots sains, et
    plus personne ne la lirait le jour ou elle compte.
    """
    if r.assay_lower is None or r.assay_upper is None:
        return ""
    milieu_dose = 0.5 * (r.assay_lower + r.assay_upper)
    milieu_recons = 0.5 * ((r.total_lower or 0.0) + (r.total_upper or 0.0))
    if milieu_dose <= 0:
        return ""
    if abs(milieu_recons - milieu_dose) / milieu_dose < ECART_DOSAGE_MODELE:
        return ""
    return i18n.t("rapport.note.dosage_vs_modele", lg,
                  dose=milieu_dose * 100.0,
                  reconstruit=milieu_recons * 100.0)


def build_report(
    lot_id: str,
    client: str,
    uncertainty: UncertaintyReport,
    valuation: Valuation | None = None,
    provenance_journal: list[str] | None = None,
    lot=None,
    issued_on: _dt.date | None = None,
    allow_demo: bool = False,
    destinataire: str = DESTINATAIRE_TIERS,
    attestee: bool = False,
    phases: list[str] | None = None,
    doses: list[str] | None = None,
    conseil=None,
    plausibilite=None,
    langue: str = i18n.DEFAUT,
    exemple: bool = False,
) -> LotReport:
    """
    Assemble le rapport client.

    Parameters
    ----------
    lot : SyntheticLot eventuel. S'il provient du generateur de test, le
        rapport est refuse sauf `allow_demo=True`.
    allow_demo : autorise l'emission d'un document marque non opposable.
    destinataire : "tiers" (defaut) si le document sort de la maison,
        "interne" s'il reste chez vous. Le systeme ne peut pas le deviner,
        donc il le demande. Le defaut est le cas reel - un rapport se
        fabrique pour un client - et c'est aussi le plus contraignant.

    attestee : une attestation de provenance a ete fournie ET appliquee. Le
        defaut est le plus contraignant : sans elle, le document porte
        « non opposable » en premiere page.

    Raises
    ------
    ReportRefused si une donnee synthetique ou une source de prix de
    demonstration atteint un livrable sans autorisation explicite, si le
    bulletin est hors tolerance de bouclage, ou si des prix d'agence non
    couverts par une licence de rediffusion partiraient chez un tiers.
    """
    if destinataire not in (DESTINATAIRE_TIERS, DESTINATAIRE_INTERNE):
        raise ValueError(
            f"destinataire inconnu : {destinataire!r}. "
            f"Attendu {DESTINATAIRE_TIERS!r} ou {DESTINATAIRE_INTERNE!r}."
        )
    lg = i18n.langue_valide(langue)
    issued_on = issued_on or _dt.date.today()
    demo = False

    # --- verrous de sortie ------------------------------------------------
    if lot is not None:
        from .generator import DATA_CLASS, SYNTHETIC_WARNING

        if getattr(lot, "meta", {}).get("data_class") == DATA_CLASS:
            if not allow_demo:
                raise ReportRefused(SYNTHETIC_WARNING)
            demo = True

    if valuation is not None:
        label = valuation.meta.get("prices_label", "")
        # Une moyenne publique reste `is_demo` : le drapeau est lu par
        # l'historique et l'interface, et il veut dire « non opposable ».
        if (not valuation.meta.get("source_production", True)
                or _prix_de_demonstration(valuation)):
            if not allow_demo:
                raise ReportRefused(
                    i18n.t("rapport.refus.prix_demo", lg, label=label))
            demo = True

        # Un taux BCE rend la valorisation indicative : comme une moyenne
        # publique, elle exige l'autorisation explicite (decision du
        # 3 decembre 2026). Choisir la devise ne suffit pas.
        if valuation.meta.get("taux_indicatifs"):
            if not allow_demo:
                raise ReportRefused(i18n.t("rapport.refus.taux_bce", lg))
            demo = True

        # Un abonnement d'agence couvre l'usage interne, pas la rediffusion.
        # Le refus ne porte donc pas sur le calcul - qui reste licite - mais
        # sur la SORTIE du document. Un rapport interne passe.
        if (not valuation.meta.get("redistribution_licensed", True)
                and destinataire == DESTINATAIRE_TIERS):
            raise ReportRefused(
                i18n.t("rapport.mention.refus_rediffusion", lg,
                       label=label))

    bouclage = uncertainty.meta.get("closure")
    if bouclage is not None and not bouclage.is_exploitable and not allow_demo:
        raise ReportRefused(
            i18n.t("rapport.refus.bouclage", lg,
                   ecart=bouclage.total * 100))

    # ADEQUATION DU MODELE. Le bouclage ci-dessus verifie que la masse est
    # retrouvee ; il ne verifie pas que ce sont les BONNES phases qui la
    # retrouvent. Un lot contenant une phase absente du modele boucle
    # normalement pendant que le prix se trompe de plusieurs centaines
    # d'euros la tonne - c'etait l'angle mort de l'outil. Le refus nomme
    # son remede, comme tous les autres refus de ce module.
    residu = uncertainty.meta.get("residu")
    if residu is not None and not residu.is_exploitable and not allow_demo:
        raise ReportRefused(
            i18n.t("rapport.refus.residu", lg,
                   valeur=residu.reduced, seuil=RESIDU_REJET))

    # Un controle FORCE par `allow_demo` marque le document : il sortait
    # sinon sans aucune mention.
    force = any(c is not None and not c.is_exploitable
                for c in (bouclage, residu))
    demo = demo or force
    rapport = LotReport(
        lot_id=lot_id, client=client, issued_on=issued_on, is_demo=demo,
        langue=lg,
        meta={"exemple": exemple,
              "degeneracy": uncertainty.degeneracy,
              "n_draws": uncertainty.n_draws,
              "prix_utilises": (valuation.meta.get("prix_utilises", [])
                                if valuation is not None else [])},
    )

    def _statut(r) -> str:
        """
        Distingue identifiable et exploitable.

        Une grandeur peut etre mathematiquement determinee et rester
        inutilisable si le systeme est mal conditionne. L'afficher comme
        "ferme" sans reserve induirait le client en erreur.
        """
        if not r.identifiable:
            return "ouvert"
        return "ferme" if r.well_determined else "ferme_large"

    par_bloc = {"ferme_attendu": [], "phase": [], "ventilation": []}
    for r in uncertainty.results:
        par_bloc.setdefault(r.block, []).append(r)

    # --- 1. Diagnostic du bulletin ---------------------------------------
    diag = ReportSection(cle=SECTION_DIAGNOSTIC,
                         title=i18n.t("rapport.section.diagnostic", lg))
    if bouclage is not None:
        diag.rows.append(ReportRow(
            cle=LIGNE_BOUCLAGE,
            label=i18n.t("ui.carte.bouclage", lg),
            value=f"{i18n.nombre(bouclage.total * 100, '.2f', lg)} %",
            # PAS DE NOTE ICI : le message de bouclage est deja emis en
            # AVERTISSEMENT juste en dessous. Le porter aussi en note
            # produisait la meme phrase deux fois, et prefixee du libelle de
            # la ligne elle begayait : « Bouclage massique : Bouclage
            # massique degrade : ... ».
            severity=bouclage.status,
        ))
        if "masse_inexpliquee" in uncertainty.meta:
            diag.rows.append(ReportRow(
                cle=LIGNE_INEXPLIQUEE,
                label=i18n.t("rapport.ligne.inexpliquee", lg),
                value=f"{i18n.nombre(uncertainty.meta['masse_inexpliquee'] * 100, '.2f', lg)} %",
                # Elle PORTE l'alerte. Le rejet reste a la ligne du bouclage.
                severity=("neutre" if bouclage.status == "rejet"
                          else bouclage.status),
            ))
        if bouclage.status != "ok":
            # La cle vient de l'objet, pas d'une reconstruction locale : le
            # message depend aussi du SENS de l'ecart, et trois modules
            # fabriquaient cette cle chacun de son cote.
            rapport.warnings.append(i18n.t(bouclage.cle_message, lg))

    # ADEQUATION DU MODELE, juste sous le bouclage : les deux lignes se
    # lisent ensemble. Un lot peut boucler a 99 % avec les mauvaises
    # phases, et c'est le cas le plus couteux - il ne se voit que sur
    # cette ligne-la.
    if residu is not None:
        diag.rows.append(ReportRow(
            cle=LIGNE_RESIDU,
            # UN CHIFFRE SANS ECHELLE NE SE LIT PAS : zero est-il bon ?
            label=i18n.t("rapport.ligne.residu_echelle", lg,
                         seuil=f"{i18n.nombre(RESIDU_ALERTE, 'g', lg)}"),
            value=f"{i18n.nombre(residu.reduced, '.2f', lg)}",
            severity=residu.status,
        ))
        if residu.status != "ok":
            rapport.warnings.append(i18n.t(
                "rapport.mention.residu_alerte", lg,
                valeur=residu.reduced, seuil=RESIDU_ALERTE))

    # DOUBLE BOUCLAGE, quand le bulletin a ete ramene sur matiere seche.
    # Les deux chiffres figurent, et le rapport dit lequel porte le verdict.
    # Les seuils s'appliquent au bouclage TEL QUE LU : une humidite declaree
    # par le client, et non verifiee, ne doit pas pouvoir faire passer un
    # lot d'« alerte » a « conforme ». Sans cette regle, il suffirait
    # d'ajuster l'humidite jusqu'a ce que le voyant passe au vert.
    converti = uncertainty.meta.get("closure_converti")
    if converti is not None:
        diag.rows.append(ReportRow(
            cle=LIGNE_BOUCLAGE_SEC,
            label=i18n.t("rapport.ligne.bouclage_sec", lg),
            value=f"{i18n.nombre(converti.total * 100, '.2f', lg)} %",
            # NEUTRE, et surtout pas le statut du converti : cette ligne
            # informe, elle ne conclut pas. Peinte en vert a cote d'un
            # bouclage lu en ambre, elle se lisait comme le verdict.
            severity="neutre",
        ))
        diag.notes.append(i18n.t("rapport.mention.bouclage_double", lg))

    # Predictions hors bande de plausibilite. Posees ici, a cote du
    # bouclage : les deux disent la meme chose sous deux angles - le modele
    # attribue au lot une masse qu'il n'a pas.
    if plausibilite is not None:
        for d in plausibilite.depassements:
            rapport.warnings.append(i18n.t(
                "rapport.avert.prediction_implausible", lg,
                element=d.element,
                valeur=d.fraction * 100.0,
                facteur=d.facteur_observe,
                ancrage=d.ancrage * 100.0,
                phase=d.phase,
                part=d.phase_fraction * 100.0,
                borne=d.borne * 100.0,
                ecart=plausibilite.facteur,
            ))
    diag.rows.append(ReportRow(
        label=i18n.t("rapport.ligne.degres", lg),
        value=str(uncertainty.degeneracy),
        note=i18n.t("rapport.note.bien_pose" if uncertainty.degeneracy == 0
                    else "rapport.note.degenere", lg),
        # Une degenerescence non nulle n'est pas une anomalie : c'est la
        # realite du systeme Li-Ni-Mn-Co-O, et le rapport la rend visible
        # au lieu de la masquer. Ni conforme ni en alerte : une information.
        severity="neutre",
    ))
    # La masse dosee hors modele se lit TOUJOURS, alerte ou non : une teneur
    # gonflee y suffirait a eteindre l'alerte.
    hors = uncertainty.meta.get("hors_modele", {})
    if hors:
        rapport.meta["hors_modele"] = i18n.t(
            "rapport.alerte.hors_modele", lg,
            part=f"{i18n.nombre(sum(hors.values()) * 100, '.2f', lg)}",
            liste=_liste_hors_modele(hors, lg=lg))
        diag.notes.append(rapport.meta["hors_modele"])
    rapport.sections.append(diag)

    # --- 2. Grandeurs fermes ---------------------------------------------
    fermes = ReportSection(
        cle=SECTION_FERMES,
        title=i18n.t("rapport.section.grandeurs_fermes", lg),
        intro=i18n.t("rapport.intro.grandeurs_fermes", lg),
    )
    for r in sorted(par_bloc.get("ferme_attendu", []), key=lambda x: x.key):
        if not r.identifiable or r.domaine_seul:
            continue
        fermes.rows.append(ReportRow(
            label=r.label, value=r.format_value(lg=lg), status=_statut(r),
            low=r.total_lower, high=r.total_upper, point=r.median,
            note=_note_dosage(r, lg),
        ))
    for r in sorted(par_bloc.get("phase", []), key=lambda x: x.key):
        if not r.identifiable or r.domaine_seul:
            continue
        fermes.rows.append(ReportRow(
            label=r.label, value=r.format_value(lg=lg), status=_statut(r),
            note=r.note, low=r.total_lower, high=r.total_upper,
            point=r.median,
        ))

    # Identifiables, tous blocs confondus : une phase de la ventilation que
    # le bulletin contraint n'etait sinon dans AUCUN tableau de valeurs.
    domaines = ReportSection(
        cle=SECTION_MAL_DETERMINEES,
        title=i18n.t("rapport.section.mal_determinees", lg),
        intro=i18n.t("rapport.intro.mal_determinees", lg),
    )
    cles_fermes = {r.key for b in ("ferme_attendu", "phase")
                   for r in par_bloc.get(b, [])}
    for r in sorted(uncertainty.results, key=lambda x: x.key):
        if r.domaine_seul:
            domaines.rows.append(ReportRow(
                label=r.label, value=r.format_domaine(lg=lg), status="ferme_large",
                low=max(r.total_lower, 0.0), high=r.total_upper))
        elif r.identifiable and r.key not in cles_fermes:
            fermes.rows.append(ReportRow(
                label=r.label, value=r.format_value(lg=lg), status=_statut(r),
                low=r.total_lower, high=r.total_upper, point=r.median))

    # La liste qui remplit les tableaux est celle que l'avertissement compte.
    mal_determinees = [row for row in fermes.rows + domaines.rows
                       if row.status == "ferme_large"]
    plancher = f"{i18n.nombre(WELL_DETERMINED_ABS_FLOOR * 100, 'g', lg)}"
    if lg == "fr":
        plancher = plancher.replace(".", ",")
    if mal_determinees:
        fermes.notes.append(i18n.t("rapport.note.criteres", lg,
                                   plancher=plancher))
        rapport.warnings.append(
            i18n.t("rapport.note.mal_determinees", lg,
                   n=len(mal_determinees),
                   liste=", ".join(row.label for row in mal_determinees),
                   plancher=plancher)
        )
    rapport.sections.append(fermes)
    if domaines.rows:
        rapport.sections.append(domaines)

    # --- 3. Ventilation non identifiable ---------------------------------
    ouvertes = [r for r in uncertainty.results if not r.identifiable]
    if ouvertes:
        vent = ReportSection(
            cle=SECTION_VENTILATION,
            title=i18n.t("rapport.section.ventilation", lg),
            intro=i18n.t("rapport.intro.ventilation", lg),
        )
        for r in sorted(ouvertes, key=lambda x: x.key):
            # La note est rendue depuis une CONDITION STRUCTURELLE, et non
            # recopiee de `r.note` - qui porte une vue francaise figee par
            # `identifiability.py` et fuyait donc dans un rapport anglais.
            # Reconnaitre ces notes a leur texte aurait ete la faute meme
            # que le catalogue existe pour empecher.
            note = (i18n.t("rapport.note.carbone", lg)
                    if r.key == "C_total" else "")
            vent.rows.append(ReportRow(
                label=r.label, value=r.format_value(lg=lg), status="ouvert",
                note=note, low=r.total_lower, high=r.total_upper,
            ))
        vent.notes.append(i18n.t("rapport.note.non_identifiable", lg))
        if any(r.apparent_uniqueness_risk for r in ouvertes):
            sommet = i18n.t("rapport.avertissement.sommet", lg)
            vent.notes.append(sommet)
            rapport.warnings.append(sommet)
        rapport.sections.append(vent)

    # --- 3 bis. Ce que la quantification structurale a resserre -----------
    structurale = uncertainty.meta.get("structural")
    if structurale is not None and len(structurale):
        mesures = " ; ".join(
            f"{q.label} {i18n.nombre(q.value * 100, '.2f', lg)} +/- {i18n.nombre(q.uncertainty * 100, '.2f', lg)} %"
            for q in structurale.quantifications)
        drx = ReportSection(
            cle=SECTION_DRX,
            title=i18n.t("rapport.section.drx", lg),
            intro=(f'{i18n.t("rapport.mention.drx", lg)}\n\n'
                   f"Mesure(s) declaree(s), base "
                   f"{structurale.basis} : {mesures}."),
        )
        resserres = [r for r in uncertainty.results
                     if r.structural_gain is not None
                     and r.structural_gain > 0.01]
        resserres.sort(key=lambda r: -(r.structural_gain or 0.0))
        for r in resserres[:8]:
            apres = max(0.0, (r.struct_upper or 0.0) - (r.struct_lower or 0.0))
            drx.rows.append(ReportRow(
                label=r.label,
                value=i18n.t("rapport.valeur.drx_avant_apres", lg,
                             avant=r.open_width * 100, apres=apres * 100),
                status="ferme",
                note=i18n.t("rapport.note.drx_gain", lg,
                            gain=(r.structural_gain or 0.0) * 100),
                low=0.0, high=apres, point=r.open_width,
            ))
        if not resserres:
            drx.notes.append(i18n.t("rapport.aide.drx_sans_effet", lg))
        if uncertainty.structural_conflict_rate > DRX_CONFLIT_ALERTE:
            drx.notes.append(
                i18n.t("rapport.note.drx_conflit_compte", lg,
                       n=uncertainty.n_structural_conflicts,
                       total=uncertainty.n_draws,
                       taux=uncertainty.structural_conflict_rate * 100)
                + i18n.t("rapport.mention.drx_conflit", lg)
            )
        for ligne in structurale.journal:
            rapport.traceability.append(f"DRX : {ligne}")
        rapport.sections.append(drx)

    # --- 4. Levier d'amelioration ----------------------------------------
    goulots = uncertainty.structural_bottlenecks()
    if goulots:
        lev = ReportSection(
            cle=SECTION_REDUIRE,
            title=i18n.t("rapport.section.reduire", lg),
            intro=i18n.t("rapport.intro.reduire", lg),
        )
        note_1 = i18n.t("rapport.note.structure_attestee" if attestee
                        else "rapport.note.structure", lg)
        for r in goulots[:6]:
            lev.rows.append(ReportRow(
                label=r.label,
                value=f"{i18n.nombre(r.total_width * 100, '.2f', lg)} points",
                status="ouvert",
                note=note_1,
                low=0.0, high=r.total_width,
            ))
        lev.notes.append(note_1)
        rapport.sections.append(lev)

    # --- 4 ter. Quelle quantification commander ---------------------------
    if conseil is not None and conseil.rows:
        cs = ReportSection(
            cle=SECTION_CONSEIL,
            title=i18n.t("rapport.section.conseil", lg),
            intro=i18n.t("rapport.mention.conseil", lg))
        utiles = [r for r in conseil.rows if r.useful]
        for r in utiles[:6]:
            cs.rows.append(ReportRow(
                label=r.label,
                value=i18n.t("rapport.valeur.gain_largeur", lg,
                             gain=r.gain * 100),
                status="ferme",
                note=i18n.t("rapport.note.plage_pour_mesure", lg,
                            plage=r.width_open * 100,
                            u=conseil.uncertainty * 100),
                low=0.0, high=r.gain,
            ))
        inutiles = conseil.useless
        if inutiles:
            cs.notes.append(i18n.t(
                "rapport.note.sans_gain", lg,
                liste=", ".join(r.label for r in inutiles[:10])))
        if not utiles:
            cs.notes.append(i18n.t("rapport.note.aucun_conseil", lg,
                                   u=conseil.uncertainty * 100))
        cs.notes.append(i18n.t("rapport.note.largeur_cumulee", lg,
                               total=conseil.total_before * 100))
        rapport.sections.append(cs)

    analytiques = [r for r in uncertainty.analytic_bottlenecks()
                   if r.total_width > 0.01][:4]
    if analytiques:
        an = ReportSection(
            cle=SECTION_SENSIBLES,
            title=i18n.t("rapport.section.sensibles", lg),
            intro=i18n.t("rapport.intro.sensibles", lg),
        )
        for r in analytiques:
            an.rows.append(ReportRow(
                label=r.label, value=f"{i18n.nombre(r.total_width * 100, '.2f', lg)} points",
                status="ferme", low=0.0, high=r.total_width,
            ))
        rapport.sections.append(an)

    # --- 4 bis. Scenario : element non dose -------------------------------
    #
    # L'oxygene n'est presque jamais dose. Le calcul principal tourne donc
    # sans lui. Cette section ne corrige pas ce choix : elle chiffre ce que
    # le client gagnerait a commander le dosage, et - tout aussi utile - ce
    # qu'il n'y gagnerait pas.
    for sc in uncertainty.meta.get("scenarios", []):
        if not sc.rows:
            continue
        gagnantes = sc.firm_rows
        inutiles = sc.useless_rows
        sec = ReportSection(
            cle=SECTION_SCENARIO,
            title=i18n.t("rapport.section.scenario", lg),
            intro=i18n.t("rapport.intro.scenario", lg,
                         bas=sc.value_low * 100,
                         haut=sc.value_high * 100,
                         umax=sc.max_useful_uncertainty * 100),
        )
        for r in sc.rows:
            sec.rows.append(ReportRow(
                label=r.label,
                value=(f"{i18n.nombre(r.width_open * 100, '.2f', lg)} → "
                       f"{i18n.nombre(r.width_conditional * 100, '.2f', lg)} points"),
                status="ferme" if r.becomes_firm else "ouvert",
                # PAS DE NOTE ICI. Elle redisait mot pour mot la colonne de
                # statut - « deviendrait ferme » / « resterait ouverte » -
                # donc la remonter en note de section n'ajoutait rien et
                # encombrait. On ne produit pas un echo pour le filtrer
                # ensuite : on ne le produit pas.
                low=0.0, high=r.width_conditional,
                point=r.width_open,
            ))
        sec.notes.append(i18n.t("rapport.mention.scenario_base", lg))
        if gagnantes:
            sec.notes.append(i18n.t(
                "rapport.note.deviendraient_fermes", lg, n=len(gagnantes),
                liste=", ".join(r.label for r in gagnantes)))
        if inutiles:
            sec.notes.append(i18n.t(
                "rapport.note.dosage_sans_effet", lg,
                liste=", ".join(r.label for r in inutiles)))
        sec.notes.append(i18n.t("rapport.mention.scenario", lg))
        sec.notes.append(i18n.t("rapport.mention.scenario_piege", lg))
        rapport.sections.append(sec)

    # --- 5. Valorisation --------------------------------------------------
    if valuation is not None:
        val = ReportSection(
            cle=SECTION_VALORISATION,
            title=i18n.t("rapport.section.valorisation", lg),
            intro=i18n.t("rapport.mention.valorisation", lg))
        for c in valuation.contributions:
            val.rows.append(ReportRow(
                label=f"{c.element} ({i18n.nombre(c.payable * 100, '.2f', lg)} % payable)",
                value=valuation.format_fourchette(c.value_low, c.value_high, lg),
                status="ferme",
                note=c.reference_name,
            ))
        # Sans cette ligne, le total ne se retrouverait pas a partir des
        # metaux : il porte en plus la masse inexpliquee.
        val.rows.append(ReportRow(
            cle=LIGNE_MASSE,
            label=i18n.t("rapport.ligne.masse_inexpliquee", lg),
            value=f"± {i18n.nombre(valuation.meta['masse_inexpliquee'] * 100, '.2f', lg)} %",
            status="ferme",
        ))
        # VALEUR PAYABLE, et non \u00ab prix maximal a payer \u00bb. Le chiffre est la
        # valeur brute payable : teneur x pourcentage payable x cours du
        # metal. AUCUN cout n'en est deduit, parce que le logiciel ne
        # calcule que ce qui depend de la COMPOSITION du lot. Le transport,
        # l'echantillonnage et la marge de l'acheteur dependent de chaque
        # client et ne sont pas devinables. L'ancien libelle promettait une
        # deduction qui n'avait pas lieu.
        #
        # Il porte `gross` et non `max_price` : les deux coincident tant
        # qu'aucun cout n'est declare, mais appeler \u00ab valeur payable \u00bb un
        # montant dont on a soustrait des frais refaisait exactement la
        # faute qu'on corrige, dans l'autre sens.
        val.rows.append(ReportRow(
            cle=LIGNE_PAYABLE,
            label=i18n.t("rapport.ligne.valeur_payable", lg,
                         incoterm=valuation.incoterm),
            value=valuation.format_gross(lg),
            status="ferme",
        ))
        # Les couts ne sont JAMAIS devines : ces lignes n'existent que si
        # l'appelant les a declares. C'est le point d'ancrage de l'evolution
        # \u00ab vos couts \u00bb, qui n'aura qu'a enrichir cet objet.
        if valuation.processing_cost:
            val.rows.append(ReportRow(
                cle=LIGNE_COUT,
                label=i18n.t("rapport.ligne.cout", lg),
                value=(f"{i18n.montant(valuation.processing_cost, 0, lg)} "
                       f"{valuation.currency}/t"),
            ))
        if valuation.margin_rate:
            val.rows.append(ReportRow(
                cle=LIGNE_MARGE,
                label=i18n.t("rapport.ligne.marge", lg),
                value=f"{i18n.nombre(valuation.margin_rate * 100, '.1f', lg)} %",
            ))
        # HUMIDITE. Les teneurs portent sur la matiere SECHE ; le lot se
        # pese et se transporte humide. Payer la valeur seche au tonnage
        # humide revient a payer l'eau au prix du nickel.
        if valuation.humidite is not None:
            val.rows.append(ReportRow(
                cle=LIGNE_PAYABLE_HUMIDE,
                label=i18n.t("rapport.ligne.valeur_payable_humide", lg,
                             humidite=f"{i18n.nombre(valuation.humidite, 'g', lg)}"),
                value=valuation.format_gross_humide(lg),
                status="ferme",
            ))
        else:
            # Aucune humidite inventee : on dit qu'elle manque.
            val.notes.append(i18n.t("rapport.mention.humidite_absente", lg))

        if valuation.couts_declares:
            val.rows.append(ReportRow(
                cle=LIGNE_PRIX_NET,
                label=i18n.t("rapport.ligne.prix_net", lg),
                value=valuation.format_max_price(lg),
                status="ferme",
            ))
        val.notes.append(i18n.t("rapport.mention.pas_un_prix_max", lg))
        val.notes.append(i18n.t("rapport.mention.fourchette", lg))
        # L'encadre de tete le reclame, et il ne doit pas le deduire du
        # libelle : celui-ci est traduit.
        rapport.meta["incoterm"] = valuation.incoterm

        # MENTION DE CONVERSION. Une valorisation convertie doit dire dans
        # quelle devise les prix ont ete fournis, quel taux a ete applique,
        # d'ou il vient et de quand il date - tels que DECLARES par celui
        # qui les a fournis. Un chiffre converti sans son taux ne serait
        # verifiable par personne : l'acheteur ne saurait pas distinguer un
        # prix bas d'un taux faux.
        for conversion in valuation.meta.get("fx", ()):
            val.notes.append(conversion.libelle(lg))
        if valuation.meta.get("fx"):
            val.notes.append(i18n.t(
                "rapport.mention.fx_bce"
                if valuation.meta.get("taux_indicatifs")
                else "rapport.mention.fx_fournie", lg))

        teneurs = {f"el_{c.element}" for c in valuation.contributions}
        fragiles = [
            r.label for r in uncertainty.results
            if r.key in teneurs and r.identifiable and not r.well_determined
        ]
        if fragiles:
            val.notes.append(i18n.t(
                "rapport.note.teneurs_mal_determinees", lg,
                liste=", ".join(fragiles)))
        rapport.sections.append(val)

        if valuation.spec_deviations:
            conf = ReportSection(
                cle=SECTION_SPECIFICATION,
                title=i18n.t("rapport.section.specification", lg),
                intro=i18n.t("rapport.intro.specification", lg),
            )
            for e in valuation.spec_deviations:
                conf.rows.append(ReportRow(
                    label=i18n.t("rapport.ligne.ecart", lg), value=e))
            conf.notes.append(
                i18n.t("rapport.note.decotes_non_chiffrees", lg))
            rapport.sections.append(conf)

        # Dans la langue du document ; a defaut de cles (valorisation
        # construite a la main), le texte tel quel.
        cles = valuation.meta.get("avertissements")
        rapport.warnings.extend(
            [i18n.t(f"rapport.avert.{c}", lg, **ch) for c, ch in cles]
            if cles is not None else valuation.warnings)
        # Une ligne par metal paye, DANS LA LANGUE DU DOCUMENT. La phrase
        # de `valuation.provenance` est en francais : elle sortait telle
        # quelle dans le rapport anglais (corrige le 3 decembre 2026).
        rapport.traceability.extend(
            i18n.t("rapport.trace.prix", lg, metal=p["metal"],
                   payable=i18n.nombre(p["payable"] * 100, ".2f", lg),
                   reference=p["reference"],
                   valeur=i18n.montant(p["valeur"], 0, lg),
                   unite=p["unite"], date=p["date"].isoformat(),
                   source=p["source"])
            for p in valuation.meta.get("prix_utilises", []))

    # --- 6. Tracabilite et limites ---------------------------------------
    # L'HUMIDITE Y FIGURE TOUJOURS, mesuree ou non. Son absence est une
    # information : elle dit que la valeur annoncee est par tonne seche et
    # que le tonnage facture, lui, sera humide.
    humidite = uncertainty.meta.get("humidite")
    base = uncertainty.meta.get("base_teneurs", "sec")
    rapport.traceability.append(i18n.t(
        "rapport.trace.humidite", lg,
        valeur=(f"{i18n.nombre(humidite, 'g', lg)} %" if humidite is not None
                else i18n.t("rapport.trace.humidite_absente", lg)),
        base=i18n.t(f"rapport.base.{base}", lg)))

    if provenance_journal:
        rapport.traceability = list(provenance_journal) + rapport.traceability

    rapport.limitations = [
        i18n.t("rapport.note.carbone", lg),
        i18n.t("rapport.note.non_identifiable", lg),
        i18n.t("rapport.mention.detection", lg),
    ]
    # LE STATUT SE CALCULE EN DERNIER, sur le diagnostic deja ecrit. Il en
    # DECOULE : calcule a cote, il a produit un bandeau vert au-dessus d'un
    # bouclage en alerte a 87 %.
    diagnostics = _diagnostics_en_alerte(diag)
    # Un seuil de rejet relache a la main ne rend pas un lot opposable :
    # seuls les seuils de reference comptent pour cela.
    if (bouclage is not None and "bouclage" not in diagnostics
            and bouclage.gap >= _seuil_rejet(bouclage)):
        diagnostics.append("bouclage")
    statut, motifs = _statut_document(
        valuation, attestee, diagnostics,
        demonstration=force or (lot is not None and demo),
        estampille=rapport.estampille)
    # La CAUSE, quand ce sont les prix : avec de vrais prix dates, la
    # valorisation porterait un statut. Une donnee synthetique ou un controle
    # force n'a pas ce remede, et ne le promet pas.
    rapport.meta["prix_illustratifs"] = (
        valuation is not None and not force and lot is None
        and not valuation.meta.get("source_production"))
    rapport.meta.update(
        statut=statut, motifs=motifs,
        remedes=_remedes(motifs, bouclage, uncertainty, lg),
        alerte_bouclage=_alerte_bouclage(bouclage, uncertainty,
                                         valuation is not None, lg))
    rapport.traceability.append(i18n.t("rapport.trace.tirages", lg,
                                       n=uncertainty.n_draws))
    if phases and doses:
        from .conclusion import conclure
        rapport.meta["conclusion"] = conclure(
            uncertainty, list(phases), list(doses), attestee, statut,
            valuation, motifs, lg)

    if demo:
        rapport.limitations.insert(
            0, i18n.t("rapport.statut.limite_indicative", lg)
            if statut == STATUT_INDICATIF
            else i18n.t("rapport.statut.limite_demonstration", lg)
        )

    # Les notes de LIGNE remontent en notes de SECTION, dedoublonnees. Sans
    # ce passage, elles n'etaient rendues nulle part : voir
    # `_remonter_les_notes`. Fait ici, une fois, plutot qu'a chaque
    # construction de section - toutes les sections sont alors completes,
    # intro et notes comprises, donc le saut des redites fonctionne.
    for section in rapport.sections:
        _remonter_les_notes(section)

    # deduplication en conservant l'ordre
    vus: set[str] = set()
    rapport.warnings = [
        w for w in rapport.warnings if not (w in vus or vus.add(w))
    ]
    return rapport