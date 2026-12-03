"""
KLASTOS21 - Catalogue de messages, francais et anglais.

Pourquoi un catalogue explicite
-------------------------------
Pas de gettext, pas de fichiers .po, aucune dependance. Le projet se relit
en entier dans la source : un `.mo` compile romprait cette propriete, et une
chaine traduite qui se lirait seulement dans un outil externe ne serait plus
verifiable par un test.

Le catalogue est donc un dictionnaire `{cle: {"fr": ..., "en": ...}}`. Il se
lit, il se teste, il se diffe.

Principe directeur
------------------
UNE CLE N'EST JAMAIS UN TEXTE AFFICHE. C'est la faute que ce module existe
pour empecher. `report.py` indexait ses libelles de statut par le TITRE
francais de la section - « Comment reduire l'incertitude » servait a la fois
d'en-tete imprime et de cle de dictionnaire. Traduire le titre cassait
silencieusement la recherche, et la colonne « statut » du rapport anglais se
serait videe sans qu'aucune exception ne soit levee.

Les cles sont donc des identifiants ASCII stables, hierarchises par couche :

    rapport.section.*     titres des sections du livrable
    rapport.intro.*       prose d'introduction de section
    rapport.statut.*      libelles de statut, par section
    ui.*                  interface Streamlit
    journal.*             journaux de lecture, de provenance et de bouclage
    provenance.*          etiquettes de domaine : libelles des profils
    cli.*                 ligne de commande

Le protocole reste en francais
------------------------------
Arbitrage assume : `protocole.md` porte les engagements methodologiques et
n'est pas traduit. Un rapport anglais le cite donc en signalant sa langue,
plutot que de laisser croire a une version anglaise opposable qui n'existe
pas. Voir `rapport.protocole.renvoi`.
"""

from __future__ import annotations

import string

#: Langues servies. L'ordre fixe celui des tests de completude.
LANGUES: tuple[str, ...] = ("fr", "en")

#: Langue de repli. Le francais, parce que c'est la langue de redaction du
#: protocole et celle dans laquelle les arbitrages ont ete pris.
DEFAUT = "fr"


class CleInconnue(KeyError):
    """
    Cle absente du catalogue. C'est un bug, pas un resultat.

    Meme correction que `market.MissingPriceError`, et pour la meme raison :
    la base reste `KeyError` - une cle absente du catalogue est bien une cle
    absente - mais `KeyError.__str__` entourerait le message de guillemets,
    alors que ce message est une phrase destinee a celui qui releve le code.
    """

    def __str__(self) -> str:
        if len(self.args) == 1 and isinstance(self.args[0], str):
            return self.args[0]
        return super().__str__()


# ==========================================================================
# Catalogue
# ==========================================================================
# Regle de redaction : le francais porte ses accents. Une chaine affichee
# sans accent est un defaut, pas un choix - les commentaires et docstrings du
# projet sont en ASCII, les textes VISIBLES ne le sont pas.

CATALOGUE: dict[str, dict[str, str]] = {

    # ---------------------------------------------------------------- titres
    "rapport.section.diagnostic": {
        "fr": "Diagnostic du bulletin",
        "en": "Assay diagnostics",
    },
    "rapport.section.grandeurs_fermes": {
        "fr": "Grandeurs fermes",
        "en": "Determined quantities",
    },
    "rapport.section.ventilation": {
        "fr": "Ventilation par grade",
        "en": "Breakdown by grade",
    },
    "rapport.section.reduire": {
        "fr": "Comment réduire l'incertitude",
        "en": "How to reduce the uncertainty",
    },
    "rapport.section.sensibles": {
        "fr": "Grandeurs sensibles à la qualité du bulletin",
        "en": "Quantities sensitive to assay quality",
    },
    "rapport.section.scenario": {
        "fr": "Scénario : et si l'oxygène était dosé",
        "en": "Scenario: what if oxygen were assayed",
    },
    "rapport.section.drx": {
        "fr": "Quantification structurale (diffraction)",
        "en": "Structural quantification (diffraction)",
    },
    "rapport.section.conseil": {
        "fr": "Quelle quantification commander",
        "en": "Which quantification to order",
    },
    "rapport.section.valorisation": {
        "fr": "Valorisation",
        "en": "Valuation",
    },
    "rapport.section.specification": {
        "fr": "Conformité à la spécification",
        "en": "Compliance with the specification",
    },
    "rapport.section.avertissements": {
        "fr": "Avertissements",
        "en": "Warnings",
    },
    "rapport.section.prix": {
        "fr": 'Prix utilisés',
        "en": 'Prices used',
    },
    "rapport.prix.col_metal": {
        "fr": 'Métal',
        "en": 'Metal',
    },
    "rapport.prix.col_reference": {
        "fr": 'Cotation',
        "en": 'Quotation',
    },
    "rapport.prix.col_valeur": {
        "fr": 'Valeur',
        "en": 'Value',
    },
    "rapport.prix.col_date": {
        "fr": 'Date',
        "en": 'Date',
    },
    "rapport.prix.col_age": {
        "fr": 'Âge',
        "en": 'Age',
    },
    "rapport.prix.col_source": {
        "fr": 'Source',
        "en": 'Source',
    },
    "rapport.prix.col_payable": {
        "fr": 'Payable',
        "en": 'Payable',
    },
    "rapport.prix.age": {
        "fr": '{n} j',
        "en": '{n} d',
    },
    "rapport.prix.note": {
        "fr": 'Valeurs, dates et sources telles que déclarées dans le fichier de prix. KLASTOS21 contrôle leur âge et leur ordre de grandeur, pas leur exactitude.',
        "en": 'Values, dates and sources as declared in the price file. KLASTOS21 checks their age and order of magnitude, not their accuracy.',
    },
    "rapport.statut.demonstration.titre_prix": {
        "fr": "Document de démonstration.",
        "en": "Demonstration document.",
    },
    "rapport.statut.demonstration.texte_prix": {
        "fr": "Prix illustratifs : la valorisation ne porte aucun statut "
              "opposable.",
        "en": "Illustrative prices: the valuation carries no defensible "
              "status.",
    },
    "rapport.statut.limite_demonstration": {
        "fr": "Document de démonstration. Aucune valeur opposable.",
        "en": "Demonstration document. No defensible value.",
    },
    "rapport.statut.demonstration.titre": {
        "fr": 'Document de démonstration, non opposable.',
        "en": 'Demonstration document, not defensible.',
    },
    "rapport.statut.demonstration.texte": {
        "fr": 'Il repose sur des données ou des prix non destinés à la production, et ne constitue ni une offre commerciale ni une évaluation opposable.',
        "en": 'It rests on data or prices not intended for production, and is neither a commercial offer nor a defensible valuation.',
    },
    "rapport.statut.indicatif.titre": {
        "fr": 'Valorisation indicative, non opposable.',
        "en": 'Indicative valuation: it carries no defensible status.',
    },
    "rapport.statut.non_opposable.titre": {
        "fr": 'Document non opposable.',
        "en": 'Document not yet defensible.',
    },
    "rapport.statut.opposable.titre": {
        "fr": 'Valorisation opposable, aux conditions suivantes.',
        "en": 'Defensible valuation, on the following terms.',
    },
    "rapport.statut.opposable.texte": {
        "fr": "Provenance attestée par le client. Cotations de sept jours au plus, listées en annexe « Prix utilisés ». Conditions commerciales de soixante jours au plus. Masse inexpliquée comprise dans la fourchette. KLASTOS21 ne vérifie ni l'attestation ni l'exactitude des prix déclarés.",
        "en": 'Provenance attested by the client. Quotations no more than seven days old, listed in the "Prices used" annex. Commercial terms no more than sixty days old. Unexplained mass included in the range. KLASTOS21 verifies neither the attestation nor the accuracy of the declared prices.',
    },
    "rapport.statut.limite_indicative": {
        "fr": 'Valorisation indicative. Aucune valeur opposable.',
        "en": 'Indicative valuation. No defensible value.',
    },
    "rapport.statut.motif.sans_attestation": {
        "fr": 'Aucune attestation de provenance.',
        "en": 'No provenance attestation.',
    },
    "rapport.statut.motif.moyenne_publique": {
        "fr": 'Prix établis sur des moyennes publiques.',
        "en": 'Prices based on public averages.',
    },
    "rapport.statut.motif.taux_bce": {
        "fr": "Prix convertis au taux de référence de la BCE, publié à titre "
              "d'information.",
        "en": "Prices converted at the ECB reference rate, published for "
              "information only.",
    },
    "rapport.statut.motif.prix_perimes": {
        "fr": 'Cotations de plus de sept jours.',
        "en": 'Quotations more than seven days old.',
    },
    "rapport.statut.motif.termes_perimes": {
        "fr": 'Conditions commerciales de plus de soixante jours.',
        "en": 'Commercial terms more than sixty days old.',
    },
    "rapport.statut.motif.termes_non_valides": {
        "fr": 'Conditions commerciales non validées.',
        "en": 'Commercial terms not validated.',
    },
    "rapport.statut.motif.bouclage": {
        "fr": 'Bouclage au-delà du seuil de rejet.',
        "en": 'Mass balance beyond the rejection threshold.',
    },
    "rapport.statut.motif.residu": {
        "fr": 'Adéquation du modèle en alerte.',
        "en": 'Model adequacy: alert.',
    },
    "rapport.statut.motif.diagnostic": {
        "fr": 'Diagnostic en alerte.',
        "en": 'Diagnostic: alert.',
    },
    "rapport.statut.remede.titre": {
        "fr": 'Pour le rendre opposable :',
        "en": 'To make it defensible:',
    },
    "rapport.statut.remede.bouclage": {
        "fr": "Ramener l'écart de bouclage sous {seuil} % (ici {ecart} %). Aucune mesure ne le garantit d'avance.",
        "en": 'Bring the mass balance gap below {seuil} % (here {ecart} %). No measurement guarantees this in advance.',
    },
    "rapport.statut.remede.doser": {
        "fr": 'Doser les éléments du modèle que ce bulletin ne donne pas : {liste}.',
        "en": 'Assay the model elements this certificate does not give: {liste}.',
    },
    "rapport.statut.remede.masse": {
        "fr": "Tous les éléments attendus sont dosés : chercher la masse que le modèle n'explique pas (humidité, séparateur, liant, phase absente du modèle) et vérifier la provenance déclarée.",
        "en": 'All expected elements are assayed: look for the mass the model does not explain (moisture, separator, binder, a phase absent from the model) and check the declared provenance.',
    },
    "rapport.statut.remede.residu": {
        "fr": "Faire vérifier le bulletin : les teneurs dosées ne s'expliquent pas ensemble par les phases du modèle.",
        "en": 'Have the certificate checked: the assayed grades cannot be explained together by the phases of the model.',
    },
    "rapport.statut.remede.diagnostic": {
        "fr": "Lever l'alerte du diagnostic.",
        "en": 'Clear the diagnostic alert.',
    },
    "rapport.statut.remede.sans_attestation": {
        "fr": 'Fournir une attestation de provenance signée.',
        "en": 'Provide a signed provenance attestation.',
    },
    "rapport.statut.remede.moyenne_publique": {
        "fr": 'Fournir vos propres cotations, de sept jours au plus.',
        "en": 'Supply your own quotations, no more than seven days old.',
    },
    "rapport.statut.remede.taux_bce": {
        "fr": 'Fournir le taux de votre banque, celui de la transaction.',
        "en": "Supply your bank's rate, the one used for the transaction.",
    },
    "rapport.statut.remede.prix_perimes": {
        "fr": 'Fournir des cotations de sept jours au plus.',
        "en": 'Supply quotations no more than seven days old.',
    },
    "rapport.statut.remede.termes_perimes": {
        "fr": 'Fournir des conditions commerciales de soixante jours au plus.',
        "en": 'Supply commercial terms no more than sixty days old.',
    },
    "rapport.statut.remede.termes_non_valides": {
        "fr": 'Faire valider les conditions commerciales.',
        "en": 'Have the commercial terms validated.',
    },
    "rapport.statut.motif.alerte_bouclage": {
        "fr": 'Masse inexpliquée en alerte.',
        "en": 'Unexplained mass: alert.',
    },
    "rapport.alerte.ecart": {
        "fr": 'Écart de {ecart} % entre la masse du lot et celle que les phases expliquent.',
        "en": 'Gap of {ecart} % between the mass of the lot and the mass the phases explain.',
    },
    "rapport.alerte.hors_modele": {
        "fr": 'Dosés par le laboratoire mais hors du modèle : {part} % ({liste}).',
        "en": 'Assayed by the laboratory but outside the model: {part} % ({liste}).',
    },
    "rapport.alerte.reste": {
        "fr": 'Masse inexpliquée retenue : {part} %.',
        "en": 'Unexplained mass retained: {part} %.',
    },
    "rapport.alerte.repercutee": {
        "fr": "Elle élargit d'autant la fourchette de valorisation, des deux côtés.",
        "en": 'It widens the valuation range by as much, on both sides.',
    },
    "rapport.alerte.pistes": {
        "fr": 'Pour réduire cet écart :',
        "en": 'To reduce this gap:',
    },
    "rapport.ligne.masse_inexpliquee": {
        "fr": 'Masse inexpliquée, répercutée sur la valeur payable',
        "en": 'Unexplained mass, carried into the payable value',
    },
    "rapport.section.suite": {
        "fr": 'Suite à donner',
        "en": 'Next steps',
    },
    "rapport.conclusion.titre.etabli": {
        "fr": 'Ce que ce bulletin établit',
        "en": 'What this certificate establishes',
    },
    "rapport.conclusion.titre.indetermine": {
        "fr": "Ce qu'il ne détermine pas",
        "en": 'What it does not determine',
    },
    "rapport.conclusion.titre.leviers": {
        "fr": "Ce qui lèverait l'indétermination",
        "en": 'What would lift the indeterminacy',
    },
    "rapport.conclusion.titre.consequences": {
        "fr": 'Ce qui en découle pour une décision',
        "en": 'What follows for a decision',
    },
    "rapport.conclusion.teneurs": {
        "fr": '{n} teneurs fermes, en % : {liste}.',
        "en": '{n} determined grades, in %: {liste}.',
    },
    "rapport.conclusion.phases": {
        "fr": 'Phases déterminées : {liste}.',
        "en": 'Determined phases: {liste}.',
    },
    "rapport.conclusion.agregat": {
        "fr": '{nom} : {plage}, borné des deux côtés.',
        "en": '{nom}: {plage}, bounded on both sides.',
    },
    "rapport.conclusion.jamais": {
        "fr": "{liste}. Aucune analyse élémentaire n'y changera rien, oxygène compris.",
        "en": '{liste}. No elemental assay will change this, oxygen included.',
    },
    "rapport.conclusion.plage": {
        "fr": '{bas} à {haut}',
        "en": '{bas} to {haut}',
    },
    "rapport.conclusion.attestation": {
        "fr": "Attestation de provenance, gratuite : directions libres de {avant} à {apres} selon le profil attesté. Sans elle, le document n'est pas opposable.",
        "en": 'Provenance attestation, free: free directions from {avant} down to {apres} depending on the attested profile. Without it, the document is not defensible.',
    },
    "rapport.conclusion.attestation_seule": {
        "fr": "Attestation de provenance, gratuite : sans elle, le document n'est pas opposable.",
        "en": 'Provenance attestation, free: without it, the document is not defensible.',
    },
    "rapport.conclusion.drx": {
        "fr": 'DRX, payante : au moins {n} phases quantifiées indépendamment pour lever toutes les directions libres restantes.',
        "en": 'XRD, at a cost: at least {n} independently quantified phases to lift every remaining free direction.',
    },
    "rapport.conclusion.laboratoire": {
        "fr": 'Meilleur laboratoire ou réplicats : resserre {liste}, sans lever aucune direction libre.',
        "en": 'Better laboratory or replicates: narrows {liste}, without lifting any free direction.',
    },
    "rapport.conclusion.dosage_groupe": {
        "fr": "Doser ensemble {liste} : directions libres de {avant} à {apres}.",
        "en": "Assaying {liste} together: free directions from {avant} down to {apres}.",
    },
    "rapport.conclusion.dosage": {
        "fr": 'Doser {element} : déterminerait {liste}.',
        "en": 'Assaying {element}: would determine {liste}.',
    },
    "rapport.conclusion.inutiles": {
        "fr": "À ne pas commander pour cela : le dosage de {liste}. Aucune phase de plus n'en serait déterminée.",
        "en": 'Not worth ordering for this: assaying {liste}. No further phase would be determined.',
    },
    "rapport.conclusion.grade": {
        "fr": "Un prix fondé sur une hypothèse de grade n'est pas soutenable : {nom} peut valoir de 0 à {haut} %.",
        "en": 'A price based on an assumed grade is not sustainable: {nom} can be anywhere from 0 to {haut} %.',
    },
    "rapport.conclusion.sans_prix": {
        "fr": "Aucune valeur n'est énoncée : aucun prix n'a été fourni.",
        "en": 'No value is stated: no price was supplied.',
    },
    "rapport.conclusion.valeur": {
        "fr": "La valeur énoncée, {plage}, ne dépend d'aucune ventilation par grade et porte ± {masse} % de masse inexpliquée.",
        "en": 'The stated value, {plage}, depends on no breakdown by grade and carries ± {masse} % of unexplained mass.',
    },
    "rapport.conclusion.non_opposable": {
        "fr": 'Ce document ne peut pas être opposé à un tiers : {motifs}',
        "en": 'This document carries no defensible status against a third party: {motifs}',
    },
    "rapport.ligne.residu_echelle": {
        "fr": "Adéquation du modèle (alerte dès {seuil})",
        "en": "Model fit (alert from {seuil})",
    },
    "rapport.ligne.inexpliquee": {
        "fr": 'Masse inexpliquée',
        "en": 'Unexplained mass',
    },
    "rapport.trace.tirages": {
        "fr": 'Incertitude propagée par {n} tirages.',
        "en": 'Uncertainty propagated with {n} draws.',
    },
    "rapport.section.limites": {
        "fr": "Limites méthodologiques déclarées",
        "en": "Declared methodological limits",
    },
    "rapport.section.tracabilite": {
        "fr": "Traçabilité",
        "en": "Traceability",
    },

    # ----------------------------------------------------------- introductions
    "rapport.intro.grandeurs_fermes": {
        "fr": "Ces valeurs sont déterminées par l'analyse élémentaire, quelle "
              "que soit la ventilation retenue par le solveur.",
        "en": "These values are determined by the elemental assay, whatever "
              "breakdown the solver settles on.",
    },
    "rapport.intro.ventilation": {
        "fr": "Les valeurs ci-dessous sont des DOMAINES COMPATIBLES, pas des "
              "estimations. Toute valeur du domaine explique le bulletin "
              "aussi bien qu'une autre.",
        "en": "The values below are COMPATIBLE RANGES, not estimates. Any "
              "value within a compatible range explains the assay just as well as any "
              "other.",
    },
    "rapport.intro.reduire": {
        "fr": "Toute incertitude n'a pas le même remède. Le tableau distingue "
              "ce qu'une meilleure analyse résoudrait de ce qu'elle ne "
              "résoudra pas.",
        "en": "Not every uncertainty has the same remedy. The table "
              "separates what a better assay would resolve from what it "
              "will not.",
    },
    "rapport.intro.sensibles": {
        "fr": "Ces largeurs se réduiraient avec une analyse de meilleure "
              "qualité ou des réplicats.",
        "en": "These widths would narrow with a higher-quality assay or with "
              "replicates.",
    },
    "rapport.intro.specification": {
        "fr": "Écarts constatés par rapport à la spécification retenue.",
        "en": "Deviations observed against the selected specification.",
    },

    # --------------------------------------------------- libelles de statut
    # Question posee : « cette grandeur est-elle determinee ? »
    "rapport.statut.ferme": {"fr": "ferme", "en": "determined"},
    "rapport.statut.ferme_large": {
        "fr": "**mal déterminé**",
        "en": "**poorly determined**",
    },
    "rapport.statut.ouvert": {
        "fr": "**non identifiable**",
        "en": "**non-identifiable**",
    },

    # Question posee : « cette largeur se reduirait-elle ? »
    "rapport.statut.reductible": {"fr": "réductible", "en": "reducible"},
    "rapport.statut.irreductible": {
        "fr": "**irréductible**",
        "en": "**irreducible**",
    },

    # Question posee : « que deviendrait cette grandeur ? »
    "rapport.statut.deviendrait_ferme": {
        "fr": "deviendrait ferme",
        "en": "would become determined",
    },
    "rapport.statut.resterait_ouverte": {
        "fr": "resterait ouverte",
        "en": "would remain open",
    },

    # Question posee : « la diffraction a-t-elle resserre ? »
    "rapport.statut.resserree": {"fr": "resserrée", "en": "narrowed"},
    "rapport.statut.inchangee": {"fr": "inchangée", "en": "unchanged"},

    # Variantes du rendu HTML : meme vocabulaire, sans les marques d'emphase
    # Markdown. Les deux rendus doivent dire la meme chose - un test le
    # verifie - mais chacun garde ses conventions typographiques.
    "rapport.statut.html_ferme": {"fr": "ferme", "en": "determined"},
    "rapport.statut.html_ferme_large": {
        "fr": "mal déterminé",
        "en": "poorly determined",
    },
    "rapport.statut.html_ouvert": {
        "fr": "non identifiable",
        "en": "non-identifiable",
    },
    "rapport.statut.html_reductible": {
        "fr": "réductible", "en": "reducible",
    },
    "rapport.statut.html_irreductible": {
        "fr": "irréductible", "en": "irreducible",
    },

    # Question posee : « que rapporterait la quantification a commander ? »
    "rapport.statut.gain_pire_cas": {
        "fr": "gain acquis au pire cas",
        "en": "gain secured in the worst case",
    },
    "rapport.statut.sans_effet": {"fr": "sans effet", "en": "no effect"},

    # ------------------------------------------- structure du document rendu
    "rapport.doc.titre": {
        "fr": "Rapport de lot {lot}",
        "en": "Lot report {lot}",
    },
    #: Variante sans l'identifiant : le rendu HTML le pose sur sa propre
    #: ligne, donc le titre doit pouvoir s'ecrire seul.
    "rapport.doc.titre_nu": {"fr": "Rapport de lot", "en": "Lot report"},
    "rapport.doc.soustitre": {
        "fr": "Analyse prédictive des matières premières secondaires",
        "en": "Predictive analysis of secondary raw materials",
    },
    "rapport.doc.numero": {
        "fr": 'Rapport n°',
        "en": 'Report no.',
    },
    "rapport.doc.reference": {
        "fr": 'Référence du lot',
        "en": 'Lot reference',
    },
    "rapport.doc.moteur": {
        "fr": 'Moteur',
        "en": 'Engine',
    },
    "rapport.doc.client_vide": {
        "fr": 'non renseigné',
        "en": 'not stated',
    },
    "rapport.doc.reference_vide": {
        "fr": 'non renseignée',
        "en": 'not stated',
    },
    "rapport.doc.suite": {
        "fr": '{titre} (suite)',
        "en": '{titre} (continued)',
    },
    "rapport.doc.col_incertitude": {
        "fr": 'Incertitude',
        "en": 'Uncertainty',
    },
    "rapport.exemple.titre": {
        "fr": "Exemple de démonstration.",
        "en": "Demonstration example.",
    },
    "rapport.exemple.texte": {
        "fr": "Produit sur un matériau de référence certifié. Un rapport client porte en outre la référence du lot et l'identité du donneur d'ordre.",
        "en": 'Produced on a certified reference material. A client report additionally carries the lot reference and the name of the commissioning party.',
    },
    "rapport.exemple.page": {
        "fr": "Exemple de démonstration",
        "en": "Demonstration example",
    },
    "rapport.statut.motif.exemple": {
        "fr": "Exemple de démonstration.",
        "en": "Demonstration example.",
    },
    "rapport.statut.remede.exemple": {
        "fr": "Émettre le rapport pour un client.",
        "en": "Issue the report for a client.",
    },
    "rapport.epreuve.titre": {
        "fr": 'ÉPREUVE.',
        "en": 'PROOF.',
    },
    "rapport.epreuve.texte": {
        "fr": "Client non renseigné : ce document n'est pas livrable.",
        "en": 'Client not stated: this document is not deliverable.',
    },
    "rapport.epreuve.page": {
        "fr": 'ÉPREUVE : client non renseigné',
        "en": 'PROOF: client not stated',
    },
    "rapport.statut.motif.sans_client": {
        "fr": 'Client non renseigné.',
        "en": 'Client not stated.',
    },
    "rapport.statut.remede.sans_client": {
        "fr": 'Renseigner le client.',
        "en": 'State the client.',
    },
    "rapport.etat.ok": {
        "fr": 'sous le seuil',
        "en": 'within threshold',
    },
    "rapport.etat.alerte": {
        "fr": 'en alerte',
        "en": 'alert',
    },
    "rapport.etat.rejet": {
        "fr": 'rejet',
        "en": 'rejected',
    },
    "rapport.etat.neutre": {
        "fr": 'sans seuil',
        "en": 'no threshold',
    },
    "rapport.section.mal_determinees": {
        "fr": 'Grandeurs mal déterminées',
        "en": 'Poorly determined quantities',
    },
    "rapport.intro.mal_determinees": {
        "fr": 'Le bulletin les contraint, mais leur incertitude dépasse leur valeur : seul le domaine est donné.',
        "en": 'The certificate constrains them, but their uncertainty exceeds their value: only the compatible range is given.',
    },
    "rapport.statut.mal_determinee": {
        "fr": 'mal déterminé',
        "en": 'poorly determined',
    },
    "rapport.note.criteres": {
        "fr": "Ferme : fourchette de 25 % de la valeur au plus (soit "
              "± 12,5 %), ou de {plancher} point au plus. Mal déterminé : le "
              "bulletin contraint la grandeur, mais la fourchette est plus "
              "large ; au-delà de ± 100 %, seul le domaine est donné. Non "
              "identifiable : plusieurs compositions expliquent le bulletin "
              "aussi bien l'une que l'autre, et une analyse plus précise ne "
              "les départage pas. L'identifiabilité est binaire, le "
              "conditionnement est continu.",
        "en": "Determined: range of at most 25% of the value (i.e. ± 12.5%), "
              "or of at most {plancher} point. Poorly determined: the "
              "certificate constrains the quantity, but the range is wider; "
              "beyond ± 100%, only the compatible range is given. "
              "Non-identifiable: several compositions explain the certificate "
              "equally well, and a more precise assay does not separate them. "
              "Identifiability is binary, conditioning is continuous.",
    },
    "rapport.conclusion.trop_large": {
        "fr": '{liste} : contraints par le bulletin, mais leur incertitude dépasse leur valeur.',
        "en": '{liste}: constrained by the certificate, but their uncertainty exceeds their value.',
    },
    "rapport.conclusion.teneurs_tete": {
        "fr": '{n} teneurs fermes, en % :',
        "en": '{n} determined grades, in %:',
    },
    "rapport.note.structure": {
        "fr": 'Note 1. Ces largeurs viennent de la structure du système, pas du laboratoire : une analyse plus fine ne les réduira pas. Seule une donnée structurale (DRX) ou une attestation de provenance le ferait.',
        "en": 'Note 1. These widths come from the structure of the system, not from the laboratory: a finer assay will not reduce them. Only structural data (XRD) or a provenance attestation would.',
    },
    "rapport.note.structure_attestee": {
        "fr": "Note 1. Ces largeurs viennent de la structure du système, pas du laboratoire : une analyse plus fine ne les réduira pas. L'attestation fournie a déjà été prise en compte ; seule une donnée structurale (DRX) réduirait ce qui reste.",
        "en": 'Note 1. These widths come from the structure of the system, not from the laboratory: a finer assay will not reduce them. The attestation provided has already been taken into account; only structural data (XRD) would reduce what remains.',
    },
    "rapport.trace.bulletin": {
        "fr": 'Bulletin : {nom}.',
        "en": 'Certificate: {nom}.',
    },
    "rapport.trace.moteur": {
        "fr": 'Moteur {moteur}.',
        "en": 'Engine {moteur}.',
    },
    "rapport.trace.numero": {
        "fr": 'Le code {code} du numéro de rapport est calculé sur le bulletin, les options, le client et la version. Relancer la même analyse avec les mêmes entrées redonne ce code et les mêmes valeurs ; un rapport altéré se détecte en le comparant à une nouvelle exécution.',
        "en": 'The code {code} in the report number is computed from the certificate, the options, the client and the version. Running the same analysis again with the same inputs returns this code and the same values; an altered report is detected by comparing it with a new run.',
    },
    "cli.aide.client": {
        "fr": 'nom du client ; sans lui, le document sort en épreuve',
        "en": 'client name; without it, the document is issued as a proof',
    },
    "cli.aide.revision": {
        "fr": "numéro de révision d'une réémission (1, 2…), ajouté au numéro du rapport",
        "en": 'revision number of a reissue (1, 2…), appended to the report number',
    },
    "ui.lot.revision": {
        "fr": 'Révision (0 : première émission)',
        "en": 'Revision (0: first issue)',
    },
    "rapport.doc.client": {"fr": "Client", "en": "Client"},
    "rapport.doc.emis_le": {
        "fr": "Date d'émission",
        "en": "Issue date",
    },
    "rapport.doc.col_grandeur": {"fr": "Grandeur", "en": "Quantity"},
    "rapport.doc.col_precision": {
        "fr": "Précision",
        "en": "Precision",
    },
    "rapport.doc.precision_large": {
        "fr": "> 100 %",
        "en": "> 100%",
    },
    "rapport.doc.col_valeur": {"fr": "Valeur", "en": "Value"},
    "rapport.doc.col_statut": {"fr": "Statut", "en": "Status"},
    "rapport.doc.col_domaine": {"fr": "Domaine", "en": "Compatible range"},
    "rapport.doc.col_largeur": {
        "fr": "Largeur de la fourchette",
        "en": "Range width",
    },
    "rapport.doc.pied": {
        "fr": "Rapport produit par KLASTOS21. Les grandeurs marquées non "
              "identifiables sont des domaines compatibles : toute valeur du "
              "domaine explique le bulletin aussi bien qu'une autre.",
        "en": "Report produced by KLASTOS21. Quantities marked "
              "non-identifiable are compatible ranges: any value within a compatible range "
              "explains the assay just as well as any other.",
    },

    # ---------------------------------------------------- refus et messages
    "rapport.refus.prix_demo": {
        "fr": "Jeu de prix non destiné à la production ({label}). "
              "Brancher un flux avant émission.",
        "en": "Price set not intended for production use ({label}). "
              "Connect a live feed before issuing.",
    },
    "rapport.refus.taux_bce": {
        "fr": "Prix convertis au taux de référence de la BCE : la "
              "valorisation est indicative. Autorisez-la (case « Valorisation "
              "indicative autorisée », ou option --demo), ou fournissez le "
              "taux de votre banque.",
        "en": "Prices converted at the ECB reference rate: the valuation is "
              "indicative. Allow it (\"Indicative valuation allowed\" box, or "
              "the --demo option), or supply your bank's rate.",
    },
    "rapport.refus.bouclage": {
        "fr": "Bouclage massique hors tolérance ({ecart:.2f} %). Une analyse "
              "complémentaire est requise avant valorisation.",
        "en": "Mass balance out of tolerance ({ecart:.2f} %). A further "
              "assay is required before valuation.",
    },

    # ----------------------------------------------- lignes de diagnostic
    "rapport.ligne.degres": {
        "fr": "Degrés de liberté non contraints",
        "en": "Unconstrained degrees of freedom",
    },
    "rapport.note.bien_pose": {
        "fr": "Le système est bien posé.",
        "en": "The system is well posed.",
    },
    "rapport.note.degenere": {
        "fr": "Certaines grandeurs ne sont pas identifiables par analyse "
              "élémentaire seule.",
        "en": "Some quantities are non-identifiable from the elemental assay "
              "alone.",
    },
    "rapport.note.mal_determinees": {
        "fr": "{n} grandeur(s) identifiable(s) mais mal déterminée(s) : "
              "{liste}. Critère : fourchette de plus de 25 % de la valeur et "
              "de plus de {plancher} point.",
        "en": "{n} quantity(ies) identifiable but poorly determined: "
              "{liste}. Criterion: range above 25% of the value and above "
              "{plancher} point.",
    },

    # ------------------------------------------- conseil de quantification
    "rapport.valeur.gain_largeur": {
        "fr": "au moins {gain:.0f} % de largeur en moins",
        "en": "at least {gain:.0f} % less width",
    },
    "rapport.note.plage_pour_mesure": {
        "fr": 'domaine actuel {plage:.2f} points, pour une mesure à {u:.1f} point(s)',
        "en": 'current compatible range {plage:.2f} points, for a measurement at {u:.1f} point(s)',
    },
    "rapport.note.sans_gain": {
        "fr": 'Sans gain exploitable à cette incertitude : {liste}. Commander ces quantifications serait une dépense sans effet sur les domaines de ce lot.',
        "en": "No usable gain at this uncertainty: {liste}. Ordering these quantifications would be spending with no effect on this lot's compatible ranges.",
    },
    "rapport.note.aucun_conseil": {
        "fr": "Aucune quantification ne resserrerait utilement ce lot à "
              "{u:.1f} point(s) d'incertitude. Un laboratoire plus précis "
              "changerait la conclusion.",
        "en": "No quantification would usefully narrow this lot at "
              "{u:.1f} point(s) of uncertainty. A more precise laboratory "
              "would change the conclusion.",
    },
    "rapport.note.largeur_cumulee": {
        "fr": "Largeur cumulée actuelle des phases : {total:.2f} points.",
        "en": "Current cumulative width of the phases: {total:.2f} points.",
    },
    "rapport.aide.drx_sans_effet": {
        "fr": "La quantification fournie ne resserre aucun domaine de ce lot : les phases qu'elle désigne étaient déjà déterminées, ou elle ne contraint pas les directions non identifiables.",
        "en": 'The quantification provided narrows no compatible range for this lot: the phases it names were already determined, or it does not constrain the non-identifiable directions.',
    },
    "rapport.note.drx_conflit_compte": {
        "fr": "{n} tirage(s) sur {total} en conflit ({taux:.0f} %). ",
        "en": "{n} draw(s) out of {total} in conflict ({taux:.0f} %). ",
    },
    "rapport.valeur.drx_avant_apres": {
        "fr": "{avant:.2f} -> {apres:.2f} points",
        "en": "{avant:.2f} -> {apres:.2f} points",
    },
    "rapport.note.drx_gain": {
        "fr": "{gain:.0f} % de largeur en moins",
        "en": "{gain:.0f} % less width",
    },

    # ------------------------------------------------- scenario oxygene
    "rapport.intro.scenario": {
        "fr": "L'oxygène n'a pas été dosé. La reconstitution le contraint néanmoins entre {bas:.2f} % et {haut:.2f} %. Un dosage n'apporterait donc quelque chose que s'il était plus précis que ce domaine : son incertitude doit rester sous {umax:.2f} point. Au-delà, il confirmerait ce que le calcul donne déjà.",
        "en": 'Oxygen was not assayed. The reconstruction nonetheless constrains it between {bas:.2f} % and {haut:.2f} %. An assay would therefore add something only if it were more precise than that compatible range: its uncertainty must stay below {umax:.2f} point. Beyond that, it would confirm what the calculation already gives.',
    },
    "rapport.note.resterait_domaine": {
        "fr": "resterait un domaine compatible",
        "en": "would remain a compatible range",
    },
    "rapport.note.deviendraient_fermes": {
        "fr": "{n} grandeur(s) deviendraient fermes : {liste}.",
        "en": "{n} quantity(ies) would become determined: {liste}.",
    },
    "rapport.note.dosage_sans_effet": {
        "fr": "Le dosage n'apporterait RIEN à ces grandeurs ({liste}). Leur "
              "dégénérescence vit dans le sous-système fermé Li-Ni-Mn-Co-O, "
              "que l'oxygène ne contraint pas. Voir note 1.",
        "en": "The assay would add NOTHING to these quantities ({liste}). "
              "Their degeneracy lives in the closed Li-Ni-Mn-Co-O "
              "subsystem, which oxygen does not constrain. See note 1.",
    },

    # ----------------------------------------------------- valorisation
    "rapport.ligne.ecart": {"fr": "Écart", "en": "Deviation"},
    "rapport.ligne.cout": {
        "fr": "Coût de traitement retenu",
        "en": "Processing cost applied",
    },
    "rapport.ligne.marge": {
        "fr": "Marge visée", "en": "Target margin",
    },
    # N'apparait QUE si des couts ont ete declares par l'appelant. Sans
    # eux, il n'existe pas de prix maximal : il n'y a qu'une valeur payable.
    "rapport.ligne.prix_net": {
        "fr": "Prix maximal après vos coûts déclarés",
        "en": "Maximum price after your declared costs",
    },
    # ------------------------------------------------------------ humidité
    "rapport.ligne.valeur_payable_humide": {
        "fr": "Valeur payable par tonne humide, à {humidite} % d'humidité",
        "en": "Payable value per wet tonne, at {humidite} % moisture",
    },
    "rapport.ligne.bouclage_sec": {
        "fr": "Bouclage après conversion sur matière sèche",
        "en": "Mass balance after conversion to dry basis",
    },
    "rapport.mention.humidite_absente": {
        "fr": "Humidité non mesurée : la valeur est exprimée par tonne "
              "sèche. Le lot réel, pesé humide, vaut moins par tonne pesée.",
        "en": "Moisture not measured: the value is expressed per dry "
              "tonne. The actual lot, weighed wet, is worth less per "
              "weighed tonne.",
    },
    # Le verdict reste celui du bulletin TEL QUE LU. Une humidité déclarée
    # par le client, et non vérifiée, ne doit pas pouvoir faire passer un
    # lot d'« alerte » à « conforme » : ce serait un bouton pour éteindre
    # le contrôle de sécurité principal de l'outil.
    "rapport.mention.bouclage_double": {
        "fr": "Deux bouclages figurent ci-dessus. Le verdict porte sur le "
              "bulletin TEL QUE LU : l'humidité déclarée sert à exprimer "
              "les teneurs sur matière sèche, elle ne lève aucun seuil "
              "d'alerte ni de rejet.",
        "en": "Two mass balance figures appear above. The verdict rests on the "
              "bulletin AS READ: the declared moisture serves to express "
              "grades on a dry basis, it lifts no alert or rejection "
              "threshold.",
    },
    "rapport.trace.humidite": {
        "fr": "Humidité retenue : {valeur}. Teneurs du bulletin exprimées "
              "sur matière {base}.",
        "en": "Moisture applied: {valeur}. Bulletin grades expressed on "
              "a {base} basis.",
    },
    "rapport.trace.humidite_absente": {
        "fr": "non mesurée", "en": "not measured",
    },
    "rapport.base.sec": {"fr": "sèche", "en": "dry"},
    "rapport.base.humide": {"fr": "humide", "en": "wet"},
    # VALEUR PAYABLE, et non « prix maximal à payer ». Le chiffre est la
    # valeur brute payable : teneur × pourcentage payable × cours du métal.
    # Aucun coût n'en est déduit. L'ancien libellé promettait une déduction
    # qui n'avait jamais lieu, et trompait donc un acheteur.
    #
    # L'Incoterm vient de `PayableTerms.market`. Il n'est pas décoratif :
    # un payable de 57,75 % EXW et un payable de 72 % CIF ne couvrent pas
    # le même périmètre de frais.
    "rapport.ligne.valeur_payable": {
        "fr": "VALEUR PAYABLE, base {incoterm}",
        "en": "PAYABLE VALUE, {incoterm} basis",
    },
    "rapport.mention.pas_un_prix_max": {
        "fr": "Ce chiffre n'est pas un prix maximal d'achat. Il ne déduit "
              "ni le transport, ni les frais d'échantillonnage et "
              "d'analyse, ni la marge de l'acheteur, qui dépendent de "
              "chaque client. Aucun frais de traitement n'est retranché "
              "non plus : le pourcentage payable rémunère déjà le "
              "raffineur, et le déduire une seconde fois compterait ce "
              "coût deux fois.",
        "en": "This figure is not a maximum purchase price. It deducts "
              "neither freight, nor sampling and assay costs, nor the "
              "buyer's margin, all of which are client-specific. No "
              "treatment charge is deducted either: the payable "
              "percentage already remunerates the refiner, and deducting "
              "it a second time would count that cost twice.",
    },
    "rapport.note.teneurs_mal_determinees": {
        "fr": "Teneurs mal déterminées entrant dans le prix : {liste}. La "
              "fourchette de valorisation s'en trouve élargie.",
        "en": "Poorly determined grades entering the price: {liste}. The "
              "valuation range is widened accordingly.",
    },
    "rapport.note.decotes_non_chiffrees": {
        "fr": "Les décotes commerciales associées ne sont pas chiffrées "
              "dans cette version.",
        "en": "The associated commercial deductions are not quantified in "
              "this version.",
    },

    # ------------------------------------------- bloc de verdict, en tete
    "rapport.verdict.non_calculee": {
        "fr": "non calculée", "en": "not calculated",
    },
    "rapport.verdict.sans_prix": {
        "fr": "Aucun prix de référence n'a été fourni pour ce rapport. La "
              "reconstitution, les domaines compatibles et les diagnostics "
              "ci-dessous restent valides.",
        "en": "No reference price was supplied for this report. The "
              "reconstruction, the compatible ranges and the diagnostics "
              "below remain valid.",
    },
    "rapport.verdict.valeur_payable": {
        "fr": "Valeur payable, base {incoterm}",
        "en": "Payable value, {incoterm} basis",
    },
    "rapport.verdict.base_prix": {
        "fr": "Calculé sur les seules teneurs élémentaires, qui sont "
              "identifiables. Aucune ventilation par grade n'entre dans ce "
              "chiffre. La largeur de la fourchette reflète l'incertitude "
              "analytique et la masse inexpliquée.",
        "en": "Computed on the elemental grades alone, which are "
              "identifiable. No breakdown by grade enters this figure. The "
              "width of the range reflects the analytical uncertainty and "
              "the unexplained mass.",
    },

    # ------------------------------------- legendes des barres d'intervalle
    "rapport.doc.unite_points": {"fr": "points", "en": "points"},
    "rapport.legende.largeur_actuelle": {
        "fr": "largeur actuelle", "en": "current width",
    },
    "rapport.legende.ferme": {"fr": "ferme", "en": "determined"},
    "rapport.legende.mal_determine": {
        "fr": "mal déterminé", "en": "poorly determined",
    },
    "rapport.legende.domaine": {
        "fr": "domaine compatible", "en": "compatible range",
    },

    # ------------- notes heritees des modules amont, rendues a la langue
    # Elles sont produites par identifiability.py, qui ne connait pas la
    # langue du livrable. Le rapport les traduit au moment ou il les pose :
    # c'est lui qui sait pour qui le document sort.
    "rapport.note.non_identifiable": {
        "fr": "Ventilation non identifiable par analyse élémentaire seule.",
        "en": "Breakdown non-identifiable from the elemental assay alone.",
    },
    "rapport.note.carbone": {
        "fr": "La séparation graphite / noir de carbone nécessite des "
              "données texturales ou structurales, non prises en compte "
              "dans cette première version.",
        "en": "Separating graphite from carbon black requires textural or "
              "structural data, not accounted for in this first version.",
    },

    # ------------------------------------------------- mentions de fond
    "rapport.mention.detection": {
        "fr": "Le contrôle du résidu ne détecte pas une déclaration de "
              "provenance inexacte en dessous d'environ 5 % de phase non "
              "déclarée. Une absence d'alerte ne vaut pas certification de "
              "la déclaration.",
        "en": "The residual check does not detect an inaccurate provenance "
              "declaration below roughly 5 % of undeclared phase. The "
              "absence of a warning does not certify the declaration.",
    },
    "rapport.mention.valorisation": {
        "fr": "La valorisation ne repose que sur les teneurs élémentaires, "
              "qui sont identifiables. Aucune ventilation par grade n'entre "
              "dans le calcul du prix.",
        "en": "The valuation rests solely on the elemental grades, which are "
              "identifiable. No breakdown by grade enters the price "
              "calculation.",
    },
    "rapport.mention.fx_fournie": {
        "fr": "Le taux de change ci-dessus a été FOURNI avec le jeu de prix. "
              "KLASTOS21 n'intègre aucune source de taux : la valeur, sa "
              "source et sa date sont celles déclarées par le fournisseur, "
              "et c'est son taux qui engage la transaction.",
        "en": "The exchange rate above was SUPPLIED with the price set. "
              "KLASTOS21 integrates no rate source: the value, its source "
              "and its date are those declared by the supplier, and it is "
              "their rate that binds the transaction.",
    },
    "rapport.mention.fx_bce": {
        "fr": "Le taux de change ci-dessus est le taux de référence de la "
              "Banque centrale européenne du dernier jour ouvré. La BCE le "
              "publie à titre d'information : il ne règle aucune "
              "transaction, et la valorisation est donc indicative. Le taux "
              "de votre banque, s'il est fourni, passe avant.",
        "en": "The exchange rate above is the European Central Bank "
              "reference rate for the last business day. The ECB publishes "
              "it for information only: it settles no transaction, so the "
              "valuation is indicative. Your bank's rate, when supplied, "
              "takes precedence.",
    },
    # Avertissements de valorisation. Les prix de demonstration se
    # reconnaissent a la CLE (report._prix_de_demonstration), plus au texte.
    "rapport.avert.moyenne_publique": {
        "fr": "Moyennes publiques : {label}. Résultat non opposable.",
        "en": "Public averages: {label}. The result carries no defensible "
              "status.",
    },
    "rapport.avert.prix_demo": {
        "fr": "Jeu de prix de démonstration : {label}. Résultat non opposable.",
        "en": "Demonstration price set: {label}. The result carries no "
              "defensible status.",
    },
    "rapport.avert.moyennes_anciennes": {
        "fr": "Moyennes de plus de {jours} jours : {metaux}.",
        "en": "Averages more than {jours} days old: {metaux}.",
    },
    "rapport.avert.prix_perimes_demo": {
        "fr": "Prix périmés utilisés en mode démonstration : {metaux}.",
        "en": "Out-of-date prices used in demonstration mode: {metaux}.",
    },
    "rapport.avert.termes_perimes": {
        "fr": "Conditions commerciales périmées : {marche}, datées du {date} "
              "({jours} jours). Valeur indicative uniquement.",
        "en": "Commercial terms out of date: {marche}, dated {date} "
              "({jours} days). Indicative value only.",
    },
    "rapport.avert.termes_non_valides": {
        "fr": "Conditions commerciales non validées : {marche}. {note}",
        "en": "Commercial terms not validated: {marche}. {note}",
    },
    "rapport.avert.non_identifiable": {
        "fr": "Teneur en {el} non identifiable : exclue de la valorisation.",
        "en": "{el} grade non-identifiable: excluded from the valuation.",
    },
    "rapport.avert.ecart_dosage": {
        "fr": "{el} : le modèle reconstruit {recons:.2f} % là où le bulletin "
              "dose {dose:.2f} %, soit {ecart:.0f} % d'écart. La valorisation "
              "retient le dosage. Un écart de cette ampleur signale une phase "
              "absente du modèle.",
        "en": "{el}: the model reconstructs {recons:.2f} % where the assay "
              "gives {dose:.2f} %, a {ecart:.0f} % gap. The valuation uses "
              "the assay. A gap this large points to a phase missing from "
              "the model.",
    },
    "rapport.avert.payable_absent": {
        "fr": "Élément payable {el} absent du rapport : ignoré.",
        "en": "Payable element {el} absent from the report: ignored.",
    },
    "rapport.avert.lithium_inclus": {
        "fr": "La valeur du lithium est réputée incluse dans les payables "
              "nickel et cobalt : elle n'est pas valorisée séparément.",
        "en": "The lithium value is deemed included in the nickel and "
              "cobalt payables: it is not valued separately.",
    },
    "rapport.avert.non_conforme": {
        "fr": "Lot en écart avec la spécification {spec} : décote ou refus à "
              "prévoir, non chiffrés en v0.",
        "en": "Lot deviates from specification {spec}: discount or "
              "rejection to be expected, not quantified in v0.",
    },
    "rapport.avert.degenere": {
        "fr": "Système dégénéré ({n} degré(s) de liberté). La valorisation ne "
              "repose que sur les teneurs élémentaires, qui restent fermes.",
        "en": "Degenerate system ({n} degree(s) of freedom). The valuation "
              "rests only on the elemental grades, which remain determined.",
    },
    "rapport.trace.prix": {
        "fr": "{metal} : {payable} % de {reference} ({valeur} {unite}, "
              "{date}, {source})",
        "en": "{metal}: {payable} % of {reference} ({valeur} {unite}, "
              "{date}, {source})",
    },
    "rapport.fx.bce.source": {
        "fr": "Banque centrale européenne", "en": "European Central Bank",
    },
    "rapport.fx.bce.reference": {
        "fr": "taux de référence de l'euro",
        "en": "euro foreign exchange reference rate",
    },
    "rapport.fx.sans_conversion": {
        "fr": "{metal} : {origine} {devise_origine}/t, aucune conversion",
        "en": "{metal}: {origine} {devise_origine}/t, no conversion",
    },
    "rapport.fx.converti": {
        "fr": "{metal} : {origine} {devise_origine}/t converti en {cible} "
              "{devise_cible}/t par {chemin}",
        "en": "{metal}: {origine} {devise_origine}/t converted to {cible} "
              "{devise_cible}/t using {chemin}",
    },
    "rapport.fx.puis": {"fr": " puis ", "en": " then "},
    "rapport.fx.non_verifiee": {
        "fr": ". Bande de plausibilite NON VERIFIEE : la chaine de "
              "conversion ne produit aucune valeur en {devise}",
        "en": ". Plausibility band NOT CHECKED: the conversion chain "
              "produces no value in {devise}",
    },
    "rapport.fx.bce_refusee": {
        "fr": "Conversion en {devise} non effectuée : le taux de référence "
              "de la BCE était indisponible ou trop ancien. Les montants "
              "restent en {devise_prix}.",
        "en": "Conversion to {devise} not performed: the ECB reference rate "
              "was unavailable or too old. Amounts remain in {devise_prix}.",
    },
    "rapport.mention.fourchette": {
        "fr": "Les valeurs sont rapportées en fourchette. La largeur reflète "
              "l'incertitude analytique sur les teneurs fermes, et la masse "
              "inexpliquée.",
        "en": "Values are reported as ranges. The width reflects the "
              "analytical uncertainty on the determined grades, and the "
              "unexplained mass.",
    },
    "rapport.mention.drx": {
        "fr": 'Une quantification par diffraction est une MESURE, avec son incertitude. Elle entre donc en encadrement et non en égalité : elle resserre les domaines compatibles, elle ne rend aucune grandeur ferme. Le tableau donne le domaine avant et après.',
        "en": 'A diffraction quantification is a MEASUREMENT, with its own uncertainty. It therefore enters as a bound and not as an equality: it narrows the compatible ranges, it makes no quantity determined. The table gives the compatible range before and after.',
    },
    "rapport.mention.drx_conflit": {
        "fr": "Taux de conflit élevé entre la quantification et le bulletin : "
              "pour une part importante des tirages de bruit analytique, "
              "aucune répartition des phases ne satisfait les deux mesures. "
              "Ces tirages ont été CONSERVÉS avec leurs bornes non "
              "contraintes. Les écarter aurait resserré l'incertitude du "
              "laboratoire au motif d'une mesure qui ne porte pas sur elle. "
              "Un taux élevé signale une analyse chimique, une "
              "quantification ou un modèle de phases à reprendre.",
        "en": "High conflict rate between the quantification and the assay: "
              "for a sizeable share of the analytical-noise draws, no phase "
              "distribution satisfies both measurements. Those draws were "
              "KEPT with their bounds unconstrained. Discarding them would "
              "have narrowed the laboratory's uncertainty on the strength of "
              "a measurement that does not bear on it. A high rate points to "
              "a chemical assay, a quantification or a phase model that "
              "needs revisiting.",
    },
    "rapport.mention.conseil": {
        "fr": 'Une quantification par diffraction se paie, et toutes les phases ne la valent pas. Les gains annoncés sont des PLANCHERS : ils sont pris au pire placement de la valeur mesurée dans le domaine compatible, parce que cette valeur est inconnue avant la mesure.',
        "en": 'A diffraction quantification costs money, and not every phase is worth it. The stated gains are FLOORS: they are taken at the worst placement of the measured value within the compatible range, because that value is unknown before the measurement.',
    },
    "rapport.mention.scenario": {
        "fr": "Aucun chiffre de cette section n'est opposable. Ce sont des "
              "LARGEURS PROJETÉES sous l'hypothèse d'un dosage que vous ne "
              "possédez pas. Elles ne modifient en rien les résultats des "
              "sections précédentes, qui restent les seuls engagés.",
        "en": "No figure in this section is defensible. These are PROJECTED "
              "WIDTHS under the assumption of an assay you do not have. They "
              "change nothing in the results of the preceding sections, "
              "which remain the only ones committed to.",
    },
    "rapport.mention.scenario_base": {
        "fr": "Les largeurs de cette section sont les largeurs STRUCTURELLES "
              "du bulletin central : la part de l'incertitude qui vient de "
              "la dégénérescence, et elle seule. Elles sont plus étroites "
              "que les fourchettes des sections précédentes, qui ajoutent "
              "l'incertitude analytique du laboratoire. Un dosage d'oxygène "
              "ne réduit que la part structurelle ; la part analytique, elle, "
              "demande un meilleur laboratoire ou des réplicats.",
        "en": "The widths in this section are the STRUCTURAL widths of the "
              "central assay: the share of the uncertainty that comes from "
              "the degeneracy, and that share alone. They are narrower than "
              "the ranges in the preceding sections, which add the "
              "laboratory's analytical uncertainty. An oxygen assay reduces "
              "only the structural share; the analytical share calls for a "
              "better laboratory or for replicates.",
    },
    "rapport.mention.scenario_piege": {
        "fr": "Le scénario ne réinjecte jamais la teneur en oxygène prédite par la reconstitution : elle sort de la solution elle-même, donc elle n'apporterait aucune information et rendrait les grandeurs exactement déterminées pour la seule raison que le solveur a choisi ce point. Les largeurs ci-dessus sont obtenues en balayant tout le domaine compatible de l'oxygène.",
        "en": 'The scenario never feeds back the oxygen grade predicted by the reconstruction: that grade comes out of the solution itself, so it would carry no information and would make the quantities exactly determined for the sole reason that the solver picked that point. The widths above are obtained by sweeping the whole compatible range of oxygen.',
    },
    "rapport.mention.refus_rediffusion": {
        "fr": "Prix d'agence sans licence de rediffusion ({label}). Un "
              "abonnement d'agence couvre l'usage interne, pas l'affichage "
              "dans un document remis à un tiers. Trois issues : obtenir "
              "l'autorisation écrite de l'agence et relancer la "
              "récupération avec la licence, demander au client ses propres "
              "prix, ou émettre ce rapport en interne "
              "(destinataire='interne').",
        "en": "Agency prices without a redistribution licence ({label}). An "
              "agency subscription covers internal use, not display in a "
              "document handed to a third party. Three ways out: obtain the "
              "agency's written authorisation and re-run the retrieval with "
              "the licence, ask the client for their own prices, or issue "
              "this report internally (destinataire='interne').",
    },

    # ======================================================================
    # Ligne de commande
    # ======================================================================
    # L'aide d'argparse est construite AVANT que les arguments soient lus :
    # `_langue_demandee` balaie donc argv a la main pour que
    # « klastos rapport --help --langue en » rende une aide anglaise.
    "cli.erreur.bulletin": {
        "fr": "bulletin illisible : {e}",
        "en": "assay unreadable: {e}",
    },
    "cli.erreur.drx": {
        "fr": "quantification structurale refusée : {e}",
        "en": "structural quantification refused: {e}",
    },
    "cli.erreur.prix_manquant": {
        "fr": "prix manquant : {e}",
        "en": "missing price: {e}",
    },
    "cli.erreur.prix_inexploitables": {
        "fr": "prix inexploitables : {e}",
        "en": "prices unusable: {e}",
    },
    "cli.erreur.rapport_refuse": {
        "fr": "rapport refusé : {e}\n       Relancez avec --demo pour "
              "obtenir un document marqué non opposable.",
        "en": "report refused: {e}\n       Re-run with --demo to obtain a "
              "document marked as not defensible.",
    },
    "cli.erreur.marge": {
        "fr": "--marge doit être une fraction dans [0, 1[.",
        "en": "--marge must be a fraction in [0, 1[.",
    },
    "cli.erreur.prix_invraisemblable": {
        "fr": "prix invraisemblable, conversion d'unité suspecte : {e}",
        "en": "implausible price, unit conversion suspect: {e}",
    },
    "cli.rapport.navigateur": {
        "fr": "Ouvrez-le dans un navigateur. Pour un PDF : Ctrl+P, "
              "destination \u00ab Enregistrer au format PDF \u00bb.",
        "en": "Open it in a browser. For a PDF: Ctrl+P, destination "
              "\u201cSave as PDF\u201d.",
    },
    "cli.rapport.sans_valorisation": {
        "fr": "Aucune valorisation : relancez avec --prix pour l'inclure.",
        "en": "No valuation: re-run with --prix to include one.",
    },
    "cli.rapport.sans_valorisation_bloc": {
        "fr": "--- Aucune valorisation dans ce rapport : relancez avec "
              "--prix pour l'inclure.",
        "en": "--- No valuation in this report: re-run with --prix to "
              "include one.",
    },
    "cli.droits.absent": {
        "fr": "{agence} n'expose pas de catalogue de droits.",
        "en": "{agence} exposes no entitlement catalogue.",
    },
    "cli.droits.autorises": {
        "fr": "{n} symbole(s) autorisé(s) par votre abonnement :",
        "en": "{n} symbol(s) authorised by your subscription:",
    },
    "cli.droits.confronter": {
        "fr": "Confrontez cette liste à data/symboles_pra.json.",
        "en": "Compare this list against data/symboles_pra.json.",
    },
    "cli.prix.usage_interne": {
        "fr": "ATTENTION - ces prix sont marqués USAGE INTERNE. Un "
              "abonnement\n   d'agence n'autorise pas, par défaut, de les "
              "afficher dans un\n   rapport facturé à un tiers. Obtenez "
              "l'autorisation écrite de\n   l'agence, puis relancez avec "
              "--licence-rediffusion.",
        "en": "WARNING - these prices are marked INTERNAL USE. An agency\n"
              "   subscription does not, by default, allow displaying them "
              "in a\n   report invoiced to a third party. Obtain the "
              "agency's written\n   authorisation, then re-run with "
              "--licence-rediffusion.",
    },
    "cli.pink.telechargement": {
        "fr": "téléchargement impossible : {e}\n       L'URL du Pink Sheet "
              "porte un identifiant de document qui change à chaque "
              "édition.\n       Vérifiez l'adresse courante sur "
              "worldbank.org, puis relancez avec --url.",
        "en": "download failed: {e}\n       The Pink Sheet URL carries a "
              "document identifier that changes with each edition.\n"
              "       Check the current address on worldbank.org, then "
              "re-run with --url.",
    },
    "cli.pink.pas_xlsx": {
        "fr": "le fichier téléchargé n'est pas un classeur XLSX. L'URL a "
              "probablement changé d'édition.",
        "en": "the downloaded file is not an XLSX workbook. The URL has "
              "probably changed edition.",
    },
    "cli.pink.avertissement": {
        "fr": "MOYENNES MENSUELLES, pas des évaluations spot. Le cobalt, le "
              "lithium, le\nmanganèse et le graphite n'y figurent pas : ce "
              "sont des marchés de gré à gré.",
        "en": "MONTHLY AVERAGES, not spot assessments. Cobalt, lithium,\n"
              "manganese and graphite are not included: those are "
              "over-the-counter markets.",
    },
    "cli.ui.streamlit_absent": {
        "fr": "l'interface demande Streamlit, qui n'est pas installé.\n"
              "       Installez-le une fois :  pip install streamlit\n"
              "       Le reste de KLASTOS21 fonctionne sans lui.",
        "en": "the interface requires Streamlit, which is not installed.\n"
              "       Install it once:  pip install streamlit\n"
              "       The rest of KLASTOS21 works without it.",
    },
    "cli.ui.lancement": {
        "fr": "\nKLASTOS21 - interface sur http://localhost:{port}",
        "en": "\nKLASTOS21 - interface at http://localhost:{port}",
    },
    "cli.ui.arreter": {
        "fr": "Ctrl+C pour arrêter.\n",
        "en": "Ctrl+C to stop.\n",
    },

    # ---------------------------------------------------- aide des options
    # L'aide est du TEXTE AFFICHE : le francais y porte donc ses accents.
    # Les formulations sont celles d'origine, mot pour mot - traduire
    # n'autorise pas a reformuler, et une aide reecrite au passage fait
    # perdre la trace de ce qui a ete arbitre.
    #
    # Les « %% » sont l'echappement d'argparse pour un pourcent litteral :
    # les retirer ferait lever argparse au moment d'afficher l'aide.
    "cli.aide.bulletin": {
        "fr": "certificat d'analyse au format CSV",
        "en": "assay certificate in CSV format",
    },
    "cli.aide.unite": {
        "fr": "unité appliquée aux colonnes qui n'en déclarent pas "
              "(défaut : %%)",
        "en": "unit applied to columns that declare none (default: %%)",
    },
    "cli.aide.censure": {
        "fr": "traitement des valeurs sous la limite de détection "
              "(défaut : half, convention géochimique)",
        "en": "handling of values below the detection limit (default: "
              "half, the geochemical convention)",
    },
    "cli.aide.separateur": {
        "fr": "force le séparateur de colonnes du CSV. Par défaut il est "
              "DÉTECTÉ : virgule, point-virgule, tabulation ou barre",
        "en": "force the CSV column separator. By default it is DETECTED: "
              "comma, semicolon, tab or pipe",
    },
    "cli.aide.devise": {
        "fr": "convertit les prix vers cette devise avant valorisation, par "
              "exemple EUR. SANS CETTE OPTION, AUCUNE CONVERSION N'A LIEU : "
              "un jeu multi-devises reste refusé, et c'est voulu. Sans "
              "--taux, le taux de référence de la BCE du dernier jour ouvré "
              "est appliqué, et la valorisation devient indicative.",
        "en": "converts prices into this currency before valuation, for "
              "example EUR. WITHOUT THIS OPTION, NO CONVERSION TAKES "
              "PLACE: a multi-currency set stays refused, and that is "
              "deliberate. Without --taux, the ECB reference rate for the "
              "last business day is applied, and the valuation becomes "
              "indicative.",
    },
    "cli.aide.taux": {
        "fr": "fichier de taux de change, CSV ou JSON : le taux de votre "
              "banque, celui de votre transaction. Il passe avant le taux "
              "de référence de la BCE. Format documenté au README, exemple "
              "dans data/taux_exemple.json.",
        "en": "exchange-rate file, CSV or JSON: your bank's rate, the one "
              "used for your transaction. It takes precedence over the ECB "
              "reference rate. Format documented in the README, example in "
              "data/taux_exemple.json.",
    },
    "cli.aide.taux_age_max": {
        "fr": "âge maximal d'un taux, en jours (défaut : {defaut}, NON "
              "ARBITRÉ - voir klastos/fx.py)",
        "en": "maximum age of a rate, in days (default: {defaut}, NOT "
              "ARBITRATED - see klastos/fx.py)",
    },
    "cli.aide.langue": {
        "fr": "langue du rapport (défaut : {defaut}). Le protocole "
              "méthodologique reste en français et le rapport anglais le "
              "cite en déclarant sa langue.",
        "en": "report language (default: {defaut}). The methodological "
              "protocol remains in French, and the English report cites it "
              "while declaring its language.",
    },
    "cli.aide.provenance": {
        "fr": "provenance déclarée par le client (défaut : non_declaree)",
        "en": "provenance declared by the client (default: non_declaree)",
    },
    "cli.aide.atteste": {
        "fr": "le client a signé l'attestation. SANS CE DRAPEAU, aucune "
              "phase n'est exclue, quelle que soit la provenance déclarée.",
        "en": "the client has signed the attestation. WITHOUT THIS FLAG, no "
              "phase is excluded, whatever provenance is declared.",
    },
    "cli.aide.grades": {
        "fr": "grades de cathode produits, pour le profil "
              "chutes_gigafactory",
        "en": "cathode grades produced, for the chutes_gigafactory profile",
    },
    "cli.aide.drx": {
        "fr": "quantification par diffraction : CSV phase, valeur, "
              "incertitude. LA COLONNE D'INCERTITUDE EST OBLIGATOIRE - une "
              "mesure Rietveld est précise à 1 ou 3 points, et sans son "
              "incertitude elle passerait pour exacte.",
        "en": "diffraction quantification: CSV phase, value, uncertainty. "
              "THE UNCERTAINTY COLUMN IS MANDATORY - a Rietveld "
              "measurement is precise to 1 or 3 points, and without its "
              "uncertainty it would pass for exact.",
    },
    "cli.aide.base": {
        "fr": "base de normalisation de la quantification. 'absolue' : "
              "fraction de la masse totale, exige un standard interne. "
              "'cristalline' : fraction du seul cristallin, renormalisée - "
              "seuls les RAPPORTS entre phases sont alors exploitables, et "
              "il en faut une de plus. Défaut : absolue.",
        "en": "normalisation basis of the quantification. 'absolue': "
              "fraction of the total mass, requires an internal standard. "
              "'cristalline': fraction of the crystalline part only, "
              "renormalised - then only the RATIOS between phases are "
              "usable, and one more phase is needed. Default: absolue.",
    },
    "cli.aide.conseil_drx": {
        "fr": "classe les phases par le resserrement qu'une quantification "
              "apporterait, au pire placement de la mesure. Quelques "
              "secondes de calcul, donc hors du chemin par défaut.",
        "en": "ranks the phases by the narrowing a quantification would "
              "bring, at the worst placement of the measurement. A few "
              "seconds of computation, hence off the default path.",
    },
    "cli.aide.incertitude_drx": {
        "fr": "incertitude supposée du laboratoire pour --conseil-drx, en "
              "points de masse (défaut : 2).",
        "en": "assumed laboratory uncertainty for --conseil-drx, in mass "
              "points (default: 2).",
    },
    "cli.aide.seuil_alerte": {
        "fr": "écart de bouclage déclenchant une alerte, en fraction "
              "(défaut : {defaut}, ARBITRÉ contre le plancher de bruit)",
        "en": "mass balance gap triggering an alert, as a fraction (default: "
              "{defaut}, ARBITRATED against the noise floor)",
    },
    "cli.aide.seuil_rejet_sur": {
        "fr": "Écart de bouclage rendant le lot inexploitable dans le sens "
              "du SUR-bouclage, en fraction (défaut : {defaut}, ARBITRÉ "
              "contre le plancher de bruit)",
        "en": "Mass balance gap making the lot unusable in the OVER-explained "
              "direction, as a fraction (default: {defaut}, ARBITRATED "
              "against the noise floor)",
    },
    "cli.aide.seuil_rejet": {
        "fr": "écart de bouclage rendant le lot inexploitable (défaut : "
              "{defaut}, ARBITRÉ contre le plancher de bruit)",
        "en": "mass balance gap making the lot unusable (default: {defaut}, "
              "ARBITRATED against the noise floor)",
    },
    "cli.aide.lot": {
        "fr": "identifiant du lot (défaut : nom du fichier)",
        "en": "lot reference (default: the file name)",
    },
    "cli.aide.sortie": {
        "fr": "écrire le rapport dans ce fichier plutôt qu'à l'écran",
        "en": "write the report to this file rather than to the screen",
    },
    "cli.rapport.pdf_sans_sortie": {
        "fr": "le format pdf demande un fichier de sortie : ajoutez "
              "--sortie rapport.pdf. Un PDF ne s'affiche pas dans un "
              "terminal.",
        "en": "the pdf format needs an output file: add --sortie "
              "report.pdf. A PDF does not display in a terminal.",
    },
    "cli.rapport.pdf_ecrit": {
        "fr": "Rapport PDF écrit : {chemin}  ({octets:,} octets, imprimé "
              "par {moteur})",
        "en": "PDF report written: {chemin}  ({octets:,} bytes, printed by "
              "{moteur})",
    },
    "cli.aide.format": {
        "fr": "rendu du rapport. html produit un document autonome, avec "
              "des barres d'intervalle, prêt à imprimer en PDF depuis le "
              "navigateur. auto (défaut) : html si --sortie finit par "
              ".html, markdown sinon.",
        "en": "report rendering. html produces a self-contained document, "
              "with interval bars, ready to print to PDF from the browser. "
              "auto (default): html if --sortie ends in .html, markdown "
              "otherwise.",
    },
    "cli.aide.prix": {
        "fr": "prix du client, en CSV (format de "
              "data/prix_client_exemple.csv) ou en JSON. SANS CETTE "
              "OPTION, AUCUNE VALORISATION.",
        "en": "the client's prices, as CSV (format of "
              "data/prix_client_exemple.csv) or JSON. WITHOUT THIS OPTION, "
              "NO VALUATION.",
    },
    "cli.aide.payables": {
        "fr": "conditions commerciales au format JSON",
        "en": "commercial terms in JSON format",
    },
    "cli.aide.marche_payables": {
        "fr": "clé du marché dans le fichier de payables",
        "en": "market key in the payables file",
    },
    "cli.aide.marche_releve": {
        "fr": "relève aussi les payables de ce marché (exw_europe, "
              "cif_coree_sud...)",
        "en": "also retrieve the payables of this market (exw_europe, "
              "cif_coree_sud...)",
    },
    "cli.aide.spec": {
        "fr": "spécification commerciale à contrôler",
        "en": "commercial specification to check against",
    },
    "cli.aide.cout": {
        "fr": "coût de traitement par tonne",
        "en": "processing cost per tonne",
    },
    "cli.aide.marge": {
        "fr": "marge visée, en fraction (0.15 pour 15 %%)",
        "en": "target margin, as a fraction (0.15 for 15 %%)",
    },
    "cli.aide.tirages": {
        "fr": "tirages de propagation d'incertitude (défaut : 200)",
        "en": "uncertainty propagation draws (default: 200)",
    },
    "cli.aide.graine": {
        "fr": "graine aléatoire, pour un résultat reproductible",
        "en": "random seed, for a reproducible result",
    },
    "cli.aide.destinataire": {
        "fr": "qui reçoit ce document. tiers (défaut) : il sort de la "
              "maison, et des prix d'agence sans licence de rediffusion le "
              "font refuser. interne : il reste chez vous, le refus ne "
              "s'applique pas.",
        "en": "who receives this document. tiers (default): it leaves the "
              "company, and agency prices without a redistribution licence "
              "cause it to be refused. interne: it stays in house, the "
              "refusal does not apply.",
    },
    "cli.aide.demo": {
        "fr": "utilise l'instantané de prix de démonstration et produit un "
              "document marqué NON OPPOSABLE",
        "en": "uses the demonstration price snapshot and produces a "
              "document marked NOT DEFENSIBLE",
    },
    "cli.aide.catalogue": {
        "fr": "liste les symboles que votre abonnement autorise, sans rien "
              "écrire",
        "en": "lists the symbols your subscription authorises, without "
              "writing anything",
    },
    "cli.aide.licence": {
        "fr": "vous attestez détenir l'autorisation écrite de rediffuser "
              "ces prix à un tiers. Sans ce drapeau, l'instantané est "
              "marqué USAGE INTERNE.",
        "en": "you certify that you hold written authorisation to "
              "redistribute these prices to a third party. Without this "
              "flag, the snapshot is marked INTERNAL USE.",
    },
    "cli.aide.fichier": {
        "fr": "classeur local à lire (défaut : "
              "data/CMO-Historical-Data-Monthly.xlsx)",
        "en": "local workbook to read (default: "
              "data/CMO-Historical-Data-Monthly.xlsx)",
    },
    "cli.aide.url": {
        "fr": "adresse du classeur. CONFIGURABLE à dessein : l'identifiant "
              "de document a déjà changé entre les éditions 2025 et 2026.",
        "en": "address of the workbook. CONFIGURABLE by design: the "
              "document identifier has already changed between the 2025 "
              "and 2026 editions.",
    },
    "cli.aide.rafraichir": {
        "fr": "télécharge le classeur avant lecture. Action EXPLICITE et "
              "séparée de l'analyse : un lien mort ne doit jamais casser "
              "une valorisation.",
        "en": "downloads the workbook before reading. An EXPLICIT action, "
              "separate from the analysis: a dead link must never break a "
              "valuation.",
    },
    "cli.aide.sans_navigateur": {
        "fr": "n'ouvre pas le navigateur automatiquement",
        "en": "does not open the browser automatically",
    },

    # ------------------------------------------------- sous-commandes
    "cli.cmd.diag": {
        "fr": "diagnostic rapide d'un bulletin",
        "en": "quick diagnosis of an assay",
    },
    "cli.cmd.diag_description": {
        "fr": "Lit un bulletin, le reconstitue, et rapporte les "
              "diagnostics. Aucune valorisation.",
        "en": "Reads an assay, reconstructs it, and reports the "
              "diagnostics. No valuation.",
    },
    "cli.cmd.rapport": {
        "fr": "rapport complet, avec valorisation si des prix sont fournis",
        "en": "full report, with valuation if prices are supplied",
    },
    "cli.cmd.rapport_description": {
        "fr": "Produit le rapport client complet.",
        "en": "Produces the complete client report.",
    },
    "cli.cmd.prix": {
        "fr": "récupère les prix courants depuis un flux d'agence",
        "en": "retrieves current prices from an agency feed",
    },
    "cli.cmd.prix_description": {
        "fr": "Interroge Fastmarkets, Benchmark ou SMM et écrit un "
              "instantané de prix daté, utilisable ensuite par "
              "`rapport --prix`. Les identifiants sont lus dans "
              "l'environnement, jamais en argument.",
        "en": "Queries Fastmarkets, Benchmark or SMM and writes a dated "
              "price snapshot, usable afterwards by `rapport --prix`. "
              "Credentials are read from the environment, never from an "
              "argument.",
    },
    "cli.cmd.usgs": {
        "fr": "moyennes annuelles de l'USGS, gratuites et redistribuables "
              "(couvre le cobalt et le lithium)",
        "en": "USGS annual averages, free and redistributable (covers "
              "cobalt and lithium)",
    },
    "cli.cmd.usgs_description": {
        "fr": "Affiche ou rafraîchit les moyennes annuelles de l'USGS. "
              "Deuxième source gratuite et redistribuable du projet, et la "
              "première qui couvre le cobalt et le lithium. Ce sont des "
              "moyennes ANNUELLES : une valorisation opposable sera refusée "
              "sur ces prix, et c'est voulu. Elles servent à chiffrer un "
              "lot sans attendre le fichier de prix du client.",
        "en": "Show or refresh the USGS annual averages. The project's "
              "second free and redistributable source, and the first to "
              "cover cobalt and lithium. These are ANNUAL averages: a "
              "defensible valuation will be refused on them, and that is "
              "deliberate. They serve to price a lot without waiting for "
              "the client's price file.",
    },
    "cli.aide.mois": {
        "fr": "bulletin MENSUEL du cobalt, au format AAAAMM (exemple : "
              "202601). Plus récent que la moyenne annuelle, mais l'USGS a "
              "cessé de publier ce prix de façon lisible par machine après "
              "janvier 2026",
        "en": "MONTHLY cobalt bulletin, as YYYYMM (example: 202601). More "
              "recent than the annual average, but the USGS stopped "
              "publishing this price machine-readably after January 2026",
    },
    "cli.aide.annee": {
        "fr": "année de la moyenne voulue (défaut : la dernière renseignée)",
        "en": "year of the average wanted (default: the latest on file)",
    },
    "cli.cmd.pink": {
        "fr": "moyennes mensuelles de la Banque mondiale (source gratuite)",
        "en": "World Bank monthly averages (free source)",
    },
    "cli.cmd.pink_description": {
        "fr": "Affiche les moyennes mensuelles du Pink Sheet de la Banque "
              "mondiale, seule source de prix gratuite et REDIFFUSABLE du "
              "projet. Elle ne couvre que l'aluminium, le cuivre et le "
              "nickel, et ce sont des moyennes mensuelles : jamais des "
              "évaluations spot.",
        "en": "Displays the monthly averages of the World Bank Pink Sheet, "
              "the only free and REDISTRIBUTABLE price source in the "
              "project. It covers only aluminium, copper and nickel, and "
              "these are monthly averages: never spot assessments.",
    },
    "cli.cmd.ui": {
        "fr": "lance l'interface graphique dans le navigateur",
        "en": "launches the graphical interface in the browser",
    },
    "cli.cmd.ui_description": {
        "fr": "Ouvre l'interface d'exploitation : dépôt d'un bulletin, "
              "prix du jour, rapport, historique des lots.",
        "en": "Opens the working interface: dropping an assay, today's "
              "prices, the report, the lot history.",
    },

    "cli.description": {
        "fr": "KLASTOS21 - analyse prédictive des matières premières "
              "secondaires.",
        "en": "KLASTOS21 - predictive analysis of secondary raw materials.",
    },
    "cli.exemple": {
        "fr": "Exemple : klastos rapport bulletin.csv "
              "--provenance vehicule_electrique --atteste --demo",
        "en": "Example: klastos rapport bulletin.csv "
              "--provenance vehicule_electrique --atteste --demo",
    },

    # ======================================================================
    # Journal de lecture du bulletin
    # ======================================================================
    # Ces lignes partent dans la TRACABILITE du rapport client. Un rapport
    # anglais qui les porterait en francais serait un document a moitie
    # traduit - et c'est la moitie qui explique les decisions de lecture.

    "journal.colonne_ignoree": {
        "fr": "Colonne ignorée : {intitule!r} ({raison}).",
        "en": "Column ignored: {intitule!r} ({raison}).",
    },
    "journal.unite_non_declaree": {
        "fr": "{intitule} : unité non déclarée, {unite} appliqué.",
        "en": "{intitule}: unit not declared, {unite} applied.",
    },
    "journal.non_quantifie": {
        "fr": "{intitule} : non quantifié, sans seuil lisible. Retenu à 0.",
        "en": "{intitule}: not quantified, no readable threshold. Taken "
              "as 0.",
    },
    "journal.sous_le_seuil": {
        "fr": "{intitule} : sous le seuil de détection ({seuil} {unite}), "
              "retenu à {traitement}.",
        "en": "{intitule}: below the detection limit ({seuil} {unite}), "
              "taken as {traitement}.",
    },
    "journal.censure.zero": {"fr": "0", "en": "0"},
    "journal.censure.half": {
        "fr": "la moitié du seuil", "en": "half the threshold",
    },
    "journal.censure.threshold": {
        "fr": "le seuil entier", "en": "the full threshold",
    },
    "journal.oxyde_converti": {
        "fr": "{intitule} : oxyde {oxyde} converti en {element} "
              "(facteur {facteur:.4f}).",
        "en": "{intitule}: oxide {oxyde} converted to {element} "
              "(factor {facteur:.4f}).",
    },
    "journal.colonnes_multiples": {
        "fr": "{element} renseigné par plusieurs colonnes (dont "
              "{intitule!r}) : les contributions sont sommées.",
        "en": "{element} supplied by several columns (including "
              "{intitule!r}): the contributions are summed.",
    },
    "journal.somme_lue": {
        "fr": "Somme des teneurs lues : {total:.2f} %.",
        "en": "Sum of the grades read: {total:.2f} %.",
    },
    "journal.oxygene_absent": {
        "fr": "Oxygène non dosé, ce qui est le cas de tous les bulletins de "
              "routine. Il sera PRÉDIT à partir des phases reconstituées, et "
              "la somme des phases mesurera la part du lot que le modèle "
              "explique.",
        "en": "Oxygen not assayed, which is the case for every routine "
              "certificate. It will be PREDICTED from the reconstructed "
              "phases, and the sum of the phases will measure the share of "
              "the lot the model explains.",
    },
    "journal.oxygene_present": {
        "fr": "Oxygène présent dans le bulletin : inhabituel pour une "
              "analyse de routine. Vérifier qu'il s'agit d'un dosage et non "
              "d'un calcul par différence, qui fausserait le diagnostic de "
              "bouclage.",
        "en": "Oxygen present in the certificate: unusual for a routine "
              "assay. Check that it is a measurement and not a calculation "
              "by difference, which would distort the mass balance diagnosis.",
    },
    "journal.somme_excessive": {
        "fr": "La somme des teneurs atteint {total:.2f} %. Vérifier les "
              "unités : un mélange élément / oxyde non déclaré produit ce "
              "type de dépassement.",
        "en": "The grades sum to {total:.2f} %. Check the units: an "
              "undeclared mix of element and oxide produces this kind of "
              "overshoot.",
    },
    "journal.cathode_absente": {
        "fr": "Élément(s) de cathode absent(s) du bulletin : {manquants}. "
              "La déconvolution en sera d'autant moins contrainte.",
        "en": "Cathode element(s) missing from the certificate: "
              "{manquants}. The deconvolution will be that much less "
              "constrained.",
    },

    # ======================================================================
    # Journal de provenance
    # ======================================================================
    # Ces lignes ouvrent la section de tracabilite du rapport : c'est ce
    # qu'un acheteur lit en premier.
    #
    # LE TEXTE D'ATTESTATION N'EST PAS TRADUIT, et c'est une decision du
    # meme ordre que celle du protocole. C'est l'enonce que le client a
    # SIGNE : le traduire ferait dire a son engagement des mots qu'il n'a
    # pas signes, et un acheteur ne pourrait plus rapprocher la citation du
    # document qu'il detient. Le rapport le cite donc verbatim, en
    # declarant qu'il est reproduit tel que signe.

    "journal.provenance.declaree": {
        "fr": "Provenance déclarée : {profil}.",
        "en": "Declared provenance: {profil}.",
    },
    "journal.provenance.sans_exclusion": {
        "fr": "Aucune exclusion de phase. Liste large conservée, "
              "dégénérescence assumée et rapportée.",
        "en": "No phase excluded. The broad list is kept, the degeneracy "
              "accepted and reported.",
    },
    "journal.provenance.sans_attestation": {
        "fr": "ATTESTATION NON FOURNIE : aucune phase exclue. La "
              "ventilation par grade reste non identifiable. Exclusion "
              "possible sur attestation : {possibles}.",
        "en": "ATTESTATION NOT SUPPLIED: no phase excluded. The breakdown "
              "by grade remains non-identifiable. Exclusion available on "
              "attestation: {possibles}.",
    },
    "journal.provenance.attestation": {
        # Formulation d'ORIGINE, conservee mot pour mot.
        "fr": "Attestation client fournie : « {texte} »",
        "en": "Client attestation supplied: “{texte}”",
    },
    "journal.provenance.exclues": {
        "fr": "Phases exclues sur attestation : {phases}.",
        "en": "Phases excluded on attestation: {phases}.",
    },
    "journal.provenance.aucune_concernee": {
        "fr": "Aucune phase de la liste courante n'était concernée.",
        "en": "No phase in the current list was affected.",
    },
    "journal.provenance.profil_non_valide": {
        "fr": "AVERTISSEMENT : la liste d'exclusion de ce profil n'est pas "
              "validée métier à ce jour (statut À VALIDER).",
        "en": "WARNING: the exclusion list of this profile is not "
              "business-validated to date (status: TO BE VALIDATED).",
    },

    # Libelles des profils. Ce sont des etiquettes d'affichage, donc elles
    # se traduisent - contrairement au texte d'attestation ci-dessus.
    # Textes d'attestation. CE SONT NOS TEXTES, et ils se traduisent.
    #
    # Une premiere version avait decide le contraire, en les prenant pour
    # l'enonce que le client avait signe. Verification faite, la premisse
    # etait fausse : `attestation_text` n'apparait QU'A la ligne de journal,
    # n'est jamais presente au client, et vit dans `provenance.py` - c'est
    # donc une formulation que KLASTOS21 ecrit pour DECRIRE l'engagement,
    # et non la citation d'un document signe.
    #
    # Un acheteur anglophone doit comprendre a quoi son fournisseur s'est
    # engage. Le lui laisser en francais ne protegeait rien : il n'avait pas
    # davantage le document sous les yeux.
    "provenance.attestation.vehicule_electrique": {
        "fr": "J'atteste que ce lot provient de batteries de véhicules "
              "électriques et ne contient ni LCO ni LMO.",
        "en": "I certify that this lot comes from electric-vehicle "
              "batteries and contains neither LCO nor LMO.",
    },
    "provenance.attestation.stationnaire": {
        "fr": "J'atteste que ce lot provient de stockage stationnaire et ne "
              "contient ni LCO ni LMO.",
        "en": "I certify that this lot comes from stationary storage and "
              "contains neither LCO nor LMO.",
    },
    "provenance.attestation.deee": {
        "fr": "J'atteste que ce lot provient d'électronique grand public et "
              "ne contient ni NMC 532 ni NMC 811.",
        "en": "I certify that this lot comes from consumer electronics and "
              "contains neither NMC 532 nor NMC 811.",
    },
    "provenance.attestation.chutes_gigafactory": {
        "fr": "J'atteste que ce lot provient de chutes de production et ne "
              "contient que les grades de cathode déclarés ci-dessus.",
        "en": "I certify that this lot comes from production scrap and "
              "contains only the cathode grades declared above.",
    },

    "provenance.profil.non_declaree": {
        "fr": "Provenance non déclarée", "en": "Provenance not declared",
    },
    "provenance.profil.vehicule_electrique": {
        "fr": "Véhicule électrique (fin de vie)",
        "en": "Electric vehicle (end of life)",
    },
    "provenance.profil.chutes_gigafactory": {
        "fr": "Chutes de production (gigafactory)",
        "en": "Production scrap (gigafactory)",
    },
    "provenance.profil.stationnaire": {
        "fr": "Stockage stationnaire", "en": "Stationary storage",
    },
    "provenance.profil.deee": {
        "fr": "Électronique grand public (DEEE)",
        "en": "Consumer electronics (WEEE)",
    },

    # ======================================================================
    # Diagnostic de bouclage
    # ======================================================================
    # Source dominante de l'incertitude d'une grandeur. La CLE est produite
    # par `uncertainty.dominant_source` - « analytique », « structurelle »,
    # « negligeable » - et le texte en est le rendu : le module de calcul
    # n'a donc aucune langue a connaitre.
    # Le piege du sommet. Verrouille par un test du protocole : il interdit
    # la seule facon simple - et fausse - de lire une solution unique.
    "rapport.avertissement.sommet": {
        "fr": "Le solveur aboutit à une solution apparemment unique, mais "
              "cette unicité résulte de la contrainte de non-négativité sur "
              "le bulletin exact. Elle ne résiste pas au bruit analytique : "
              "seule l'enveloppe indiquée fait foi.",
        "en": "The solver reaches an apparently unique solution, but that "
              "uniqueness comes from the non-negativity constraint on the "
              "exact assay. It does not survive analytical noise: only the "
              "envelope shown is authoritative.",
    },
    "journal.source.analytique": {
        "fr": "Incertitude dominée par la précision du bulletin. Réductible "
              "par une analyse de meilleure qualité ou des réplicats.",
        "en": "Uncertainty dominated by the precision of the assay. "
              "Reducible by a higher-quality assay or by replicates.",
    },
    "journal.source.structurelle": {
        "fr": "Incertitude dominée par la non-identifiabilité structurelle. "
              "NON réductible par l'analyse élémentaire, quelle qu'en soit "
              "la précision. Nécessite une donnée structurale (DRX) ou une "
              "attestation de provenance.",
        "en": "Uncertainty dominated by structural non-identifiability. NOT "
              "reducible by elemental assay, however precise. Requires "
              "structural data (XRD) or a provenance attestation.",
    },
    "journal.source.negligeable": {
        "fr": "Incertitude négligeable.",
        "en": "Negligible uncertainty.",
    },

    # Prediction de composition hors bande de plausibilite. Defaut trouve
    # le 22 octobre 2026 : sur un lot reel ou ni P ni F n'etaient doses, le
    # solveur a predit 17,79 % de fluor contre 2,44 % sur le seul materiau
    # certifie disponible, et rien ne l'a signale.
    "rapport.avert.prediction_implausible": {
        "fr": "Teneur prédite implausible : {element} à {valeur:.2f} %, soit "
              "{facteur:.1f} fois la teneur du seul matériau certifié "
              "disponible ({ancrage:.2f} %). La phase porteuse en cause est "
              "{phase}, retenue à {part:.1f} % de la masse. Borne appliquée "
              "{borne:.2f} %, facteur {ecart:.1f} NON ARBITRÉ sur un unique "
              "certificat. Doser {element} lèverait l'ambiguïté.",
        "en": "Implausible predicted grade: {element} at {valeur:.2f} %, "
              "which is {facteur:.1f} times the grade of the only certified "
              "material available ({ancrage:.2f} %). The carrier phase "
              "responsible is {phase}, held at {part:.1f} % of the mass. "
              "Bound applied {borne:.2f} %, factor {ecart:.1f} NOT "
              "ARBITRATED, resting on a single certificate. Assaying "
              "{element} would lift the ambiguity.",
    },
    # ------------------------------------------------------------------
    # Adequation du modele. A cote du bouclage, et pour une question
    # differente : le bouclage demande si la masse est retrouvee, le
    # residu demande si ce sont les BONNES phases qui la retrouvent.
    #
    # Le texte du statut conforme est deliberement prudent. Ce controle
    # attrape les ecarts qui coutent cher et manque les petits : un lot
    # qui passe n'est pas un lot valide, c'est un lot sur lequel on n'a
    # rien vu. La formulation doit dire cela, et non l'inverse.
    # ------------------------------------------------------------------
    "rapport.note.dosage_vs_modele": {
        "fr": "Dosé au laboratoire : {dose:.2f} %. Reconstruit par le modèle : {reconstruit:.2f} %. La valorisation retient le dosage.",
        "en": "Assayed by the laboratory: {dose:.2f} %. Reconstructed by the model: {reconstruit:.2f} %. The valuation uses the assay.",
    },
    "journal.residu.valeur": {
        "fr": "Adéquation du modèle : {valeur:.2f} ({message})",
        "en": "Model fit: {valeur:.2f} ({message})",
    },
    "journal.residu.ok": {
        "fr": "aucun écart détectable entre le bulletin et les phases "
              "retenues",
        "en": "no detectable gap between the assay and the phases retained",
    },
    "journal.residu.alerte": {
        "fr": "les phases retenues expliquent mal le bulletin : une phase "
              "absente du modèle est probable",
        "en": "the phases retained explain the assay poorly: a phase "
              "missing from the model is likely",
    },
    "journal.residu.rejet": {
        "fr": "les phases retenues n'expliquent pas le bulletin",
        "en": "the phases retained do not explain the assay",
    },
    "rapport.refus.residu": {
        "fr": "Le modèle n'explique pas le bulletin (écart normalisé "
              "{valeur:.2f}, seuil {seuil:.2f}). Le lot contient "
              "vraisemblablement une phase absente du modèle. Transmettre "
              "une quantification DRX, ou déclarer la provenance du lot, "
              "lèverait l'ambiguïté.",
        "en": "The model does not explain the assay (normalised gap "
              "{valeur:.2f}, threshold {seuil:.2f}). The lot most likely "
              "contains a phase absent from the model. An XRD "
              "quantification, or a declared lot provenance, would lift "
              "the ambiguity.",
    },
    "rapport.mention.residu_alerte": {
        "fr": "Écart entre le bulletin et les phases retenues ({valeur:.2f}, "
              "seuil d'alerte {seuil:.2f}). Les teneurs restent publiées, "
              "mais une phase absente du modèle est probable : les lire "
              "comme un minorant.",
        "en": "Gap between the assay and the phases retained ({valeur:.2f}, "
              "alert threshold {seuil:.2f}). Grades are still published, "
              "but a phase missing from the model is likely: read them as "
              "a lower bound.",
    },
    "journal.bouclage.somme": {
        "fr": "Somme du bulletin : {total:.2f} % ({message})",
        "en": "Assay total: {total:.2f} % ({message})",
    },
    "journal.bouclage.ok": {
        "fr": "Bouclage massique sous le seuil.",
        "en": "Mass balance within threshold.",
    },
    # Un statut degrade porte DEUX messages, un par direction. Les causes
    # d'un sur-bouclage ne sont pas celles d'un sous-bouclage, et l'outil a
    # longtemps servi les secondes dans les deux cas : un lot a 110,45 %
    # s'entendait dire qu'une part de sa masse etait inexpliquee, et partait
    # enqueter sur une humidite residuelle qui n'existait pas.
    #
    # Les textes « _sous » sont les formulations d'ORIGINE, inchangees. Seule
    # la cle a gagne son suffixe.
    "journal.bouclage.alerte_sous": {
        "fr": "Bouclage massique dégradé : une part de la masse n'est pas "
              "expliquée par les phases du modèle. Causes possibles : "
              "analyse incomplète, phase absente du modèle, humidité "
              "résiduelle, déclaration de provenance inexacte.",
        "en": "Mass balance degraded: part of the mass is not explained by "
              "the phases of the model. Possible causes: incomplete assay, "
              "a phase absent from the model, residual moisture, an "
              "inaccurate provenance declaration.",
    },
    "journal.bouclage.alerte_sur": {
        "fr": "Bouclage massique dégradé : les phases du modèle expliquent "
              "plus de masse que le lot n'en contient. Cause possible : des "
              "éléments non dosés laissent leurs phases porteuses sans "
              "contrainte, et la résolution y déverse la masse manquante. "
              "Doser ces éléments est le seul moyen de refermer l'écart.",
        "en": "Mass balance degraded: the phases of the model explain more "
              "mass than the lot contains. Possible cause: unassayed "
              "elements leave the phases that carry them unconstrained, and "
              "the solve pours the missing mass into them. Assaying those "
              "elements is the only way to close the gap.",
    },
    "journal.bouclage.rejet_sous": {
        # Formulation d'ORIGINE, seulement accentuee. Une premiere version
        # l'avait reecrite - « Le lot n'est pas exploitable » au lieu de
        # « bulletin juge inexploitable » - et un test l'a attrape. Traduire
        # n'autorise pas a reformuler : le francais existant est la
        # reference, et le reecrire au passage fait perdre la trace de ce
        # qui a ete arbitre.
        "fr": "Bouclage massique hors tolérance : bulletin jugé "
              "inexploitable en l'état. Une analyse complémentaire est "
              "requise avant valorisation.",
        "en": "Mass balance out of tolerance: the assay is judged unusable "
              "as it stands. A further assay is required before valuation.",
    },
    "journal.bouclage.rejet_sur": {
        "fr": "Bouclage massique hors tolérance : les phases du modèle "
              "expliquent beaucoup plus de masse que le lot n'en contient. "
              "Un lot ne peut pas contenir plus que sa propre masse : le "
              "bulletin est jugé inexploitable en l'état. Des éléments "
              "porteurs ne sont pas dosés, et leur dosage est requis avant "
              "valorisation.",
        "en": "Mass balance out of tolerance: the phases of the model "
              "explain far more mass than the lot contains. A lot cannot "
              "hold more than its own mass: the assay is judged unusable as "
              "it stands. Carrier elements are not assayed, and assaying "
              "them is required before valuation.",
    },

    # ======================================================================
    # Interface
    # ======================================================================

    # ------------------------------------------------- choix de la langue
    "ui.langue.libelle": {"fr": "Langue", "en": "Language"},
    "ui.langue.aide": {
        "fr": "Langue de l'interface et du rapport produit. Le protocole "
              "méthodologique reste en français.",
        "en": "Language of the interface and of the report produced. The "
              "methodological protocol remains in French.",
    },
    "ui.langue.nom.fr": {"fr": "Français", "en": "French"},
    "ui.langue.nom.en": {"fr": "Anglais", "en": "English"},

    # --------------------------------------------- en-tete page d'analyse
    "ui.analyse.titre": {
        "fr": "Analyse minéralogique de black mass",
        "en": "Mineralogical analysis of black mass",
    },
    "ui.analyse.chapeau": {
        "fr": "Importez votre bulletin d'analyse et obtenez la "
              "reconstitution minéralogique de votre échantillon, avec ce "
              "qui est déterminé et ce qui ne peut pas l'être.",
        "en": "Import your assay certificate and obtain the mineralogical "
              "reconstruction of your sample, together with what is "
              "determined and what cannot be.",
    },
    "ui.analyse.garantie_titre": {
        "fr": "Ce que l'outil garantit", "en": "What the tool guarantees",
    },
    "ui.analyse.garantie": {
        "fr": "Aucun chiffre que la donnée ne porte. Une grandeur non "
              "identifiable sort en domaine, jamais en valeur unique.",
        "en": "No figure the data does not carry. A non-identifiable "
              "quantity comes out as a compatible range, never as a single value.",
    },

    # ----------------------------------------------------------------- DRX
    "ui.drx.titre": {
        "fr": "Quantification par diffraction",
        "en": "Diffraction quantification",
    },
    "ui.drx.facultatif": {
        "fr": "Facultatif. C'est le levier le plus puissant du lot.",
        "en": "Optional. It is the most powerful lever available.",
    },
    "ui.drx.fichier": {
        "fr": "Fichier de quantification DRX",
        "en": "XRD quantification file",
    },
    "ui.drx.aide": {
        "fr": "Une phase par ligne : phase, valeur, incertitude. La colonne "
              "d'incertitude est OBLIGATOIRE : une mesure Rietveld est "
              "précise à 1 ou 3 points, et sans son incertitude elle "
              "passerait pour exacte.",
        "en": "One phase per row: phase, value, uncertainty. The "
              "uncertainty column is MANDATORY: a Rietveld measurement is "
              "precise to 1 or 3 points, and without its uncertainty it "
              "would pass for exact.",
    },
    "ui.drx.base": {
        "fr": "Base de normalisation", "en": "Normalisation basis",
    },
    "ui.drx.base_aide": {
        "fr": "Un diffractogramme ne voit que le cristallin. Sur base "
              "cristalline, les niveaux ne sont pas contraints : seuls les "
              "rapports entre phases le sont, et il faut donc une phase de "
              "plus.",
        "en": "A diffractogram sees only the crystalline fraction. On a "
              "crystalline basis the levels are not constrained: only the "
              "ratios between phases are, so one more phase is needed.",
    },
    "ui.drx.conseil": {
        "fr": "Calculer quelle phase faire quantifier",
        "en": "Compute which phase to have quantified",
    },
    "ui.drx.conseil_aide": {
        "fr": "Classe les phases par le resserrement qu'une mesure "
              "apporterait, au pire placement. Quelques secondes.",
        "en": "Ranks the phases by the narrowing a measurement would bring, "
              "at its worst placement. A few seconds.",
    },
    "ui.drx.incertitude": {
        "fr": "Incertitude supposée du laboratoire (points)",
        "en": "Assumed laboratory uncertainty (points)",
    },

    # ------------------------------------------------- lancement et verdict
    "ui.prix.absent": {
        "fr": "Aucun prix chargé : le rapport sortira sans valorisation. "
              "Onglet **Prix** pour en fournir.",
        "en": "No prices loaded: the report will come out without a "
              "valuation. Use the **Prices** tab to supply some.",
    },
    "ui.prix.charge": {"fr": "Prix : {label}", "en": "Prices: {label}"},
    "ui.analyse.lancer": {
        "fr": "Lancer l'analyse", "en": "Run the analysis",
    },
    "ui.analyse.aucune": {
        "fr": "Aucune analyse en cours", "en": "No analysis in progress",
    },
    "ui.analyse.aucune_detail": {
        "fr": "Importez un bulletin à gauche, puis lancez l'analyse.",
        "en": "Import an assay on the left, then run the analysis.",
    },
    "ui.analyse.en_cours": {
        "fr": "Reconstitution et propagation d'incertitude…",
        "en": "Reconstruction and uncertainty propagation…",
    },
    "ui.verdict.ok": {"fr": "Analyse terminée", "en": "Analysis complete"},
    "ui.verdict.alerte": {
        "fr": "Analyse terminée, à vérifier",
        "en": "Analysis complete, needs checking",
    },
    "ui.verdict.rejet": {
        "fr": "Lot inexploitable en l'état",
        "en": "Lot unusable as it stands",
    },
    "ui.verdict.ok_sous": {
        "fr": "Votre rapport est prêt.", "en": "Your report is ready.",
    },
    "ui.verdict.alerte_sous": {
        "fr": "Le rapport est disponible, mais le bouclage massique demande "
              "une explication.",
        "en": "The report is available, but the mass balance calls for an "
              "explanation.",
    },
    "ui.verdict.rejet_sous": {
        "fr": "Le bouclage est hors tolérance.",
        "en": "The mass balance is out of tolerance.",
    },

    # -------------------------------------------------------------- onglets
    "ui.onglet.ensemble": {"fr": "Vue d'ensemble", "en": "Overview"},
    "ui.onglet.composition": {
        "fr": "Composition minéralogique", "en": "Mineralogical composition",
    },
    "ui.onglet.reduire": {
        "fr": "Réduire l'incertitude", "en": "Reduce the uncertainty",
    },
    "ui.onglet.rapport": {"fr": "Rapport", "en": "Report"},

    # --------------------------------------------- onglet « rapport »
    "ui.rapport.pdf_aide": {
        "fr": "Document A4 prêt à remettre, {octets:,} octets. Imprimé "
              "depuis le même rendu que la version HTML.",
        "en": "A4 document ready to hand over, {octets:,} bytes. Printed "
              "from the same rendering as the HTML version.",
    },
    "ui.rapport.pdf_telecharger": {
        "fr": "Télécharger le PDF",
        "en": "Download the PDF",
    },
    "ui.rapport.pdf_en_cours": {
        "fr": "Impression du document…",
        "en": "Printing the document…",
    },
    "ui.rapport.pdf_indisponible": {
        "fr": "PDF indisponible sur cette machine : aucun navigateur n'y a "
              "été trouvé. Téléchargez le HTML et imprimez-le par Ctrl+P, "
              "le document est conçu pour le papier et le résultat est "
              "identique.",
        "en": "PDF unavailable on this machine: no browser was found. "
              "Download the HTML and print it with Ctrl+P; the document is "
              "designed for paper and the result is identical.",
    },
    "ui.rapport.telecharger": {
        "fr": "Télécharger le rapport (HTML)",
        "en": "Download the report (HTML)",
    },
    "ui.rapport.telecharger_aide": {
        "fr": "Ouvrez-le dans un navigateur, puis Ctrl+P pour un PDF.",
        "en": "Open it in a browser, then Ctrl+P for a PDF.",
    },
    "ui.rapport.enregistre": {
        "fr": "Enregistré dans l'historique (#{i})",
        "en": "Recorded in the history (#{i})",
    },
    "ui.rapport.limites_courtes": {
        "fr": "Limites déclarées", "en": "Declared limits",
    },
    "ui.rapport.apercu": {
        "fr": "Aperçu du rapport imprimable",
        "en": "Preview of the printable report",
    },

    # ------------------------------------------------------- page « prix »
    "ui.prix.titre": {"fr": "Prix de référence", "en": "Reference prices"},
    "ui.prix.chapeau": {
        "fr": "Sans prix, pas de valorisation : le rapport reste complet "
              "mais ne porte aucun chiffre commercial. Il n'existe nulle "
              "part dans KLASTOS21 de jeu de prix par défaut.",
        "en": "Without prices there is no valuation: the report stays "
              "complete but carries no commercial figure. Nowhere in "
              "KLASTOS21 is there a default price set.",
    },
    "ui.prix.route_titre": {
        "fr": "Route prioritaire", "en": "Preferred route",
    },
    "ui.prix.route": {
        "fr": "Les prix fournis par le client. Ce sont ses données : aucune "
              "licence d'agence ne les restreint.",
        "en": "Prices supplied by the client. They are the client's own "
              "data: no agency licence restricts them.",
    },
    "ui.prix.source": {"fr": "Source", "en": "Source"},
    "ui.prix.mode_fichier": {"fr": "Fichier de prix", "en": "Price file"},
    "ui.prix.mode_agence": {"fr": "Flux d'agence", "en": "Agency feed"},
    "ui.prix.aucun_titre": {
        "fr": "Aucun prix chargé", "en": "No prices loaded",
    },
    "ui.prix.aucun_detail": {
        "fr": "Le rapport sortira sans valorisation.",
        "en": "The report will come out without a valuation.",
    },
    "ui.prix.col_metal": {"fr": "Métal", "en": "Metal"},
    "ui.prix.col_prix": {
        "fr": "Prix ({devise}/t)", "en": "Price ({devise}/t)",
    },
    "ui.prix.col_date": {"fr": "Date", "en": "Date"},
    "ui.prix.col_reference": {"fr": "Référence", "en": "Reference"},
    "ui.prix.col_source": {"fr": "Source", "en": "Source"},
    "ui.prix.usage_interne": {
        "fr": "**USAGE INTERNE.** Ces prix ne peuvent pas figurer dans un "
              "document remis à un tiers. Un rapport avec destinataire "
              "« tiers » sera refusé, et c'est voulu.",
        "en": "**INTERNAL USE.** These prices cannot appear in a document "
              "handed to a third party. A report addressed to a third party "
              "will be refused, and that is deliberate.",
    },
    "ui.prix.carte_fichier": {"fr": "Fichier", "en": "File"},
    "ui.prix.fichier": {
        "fr": "Prix au format CSV ou JSON", "en": "Prices as CSV or JSON",
    },
    "ui.prix.payables": {
        "fr": "Conditions commerciales (JSON)",
        "en": "Commercial terms (JSON)",
    },
    "ui.prix.marche": {"fr": "Marché", "en": "Market"},
    "ui.prix.charger": {"fr": "Charger ces prix", "en": "Load these prices"},
    # --------------------------------- sources gratuites de prix
    # Ajoutees le 25 octobre 2026. Les deux sources gratuites du projet
    # n'existaient que pour la ligne de commande : l'interface n'offrait
    # qu'un televersement de fichier et les flux d'agence payants. Un
    # utilisateur sans fichier de prix et sans abonnement voyait donc
    # « aucun prix fourni » sans qu'aucun ecran ne lui dise quoi faire.
    # Remede AFFICHABLE d'un refus de source non destinee a la production.
    # Le message de `valuation.py` dit « brancher un flux via PriceProvider,
    # ou passer allow_stale=True » : c'est juste, et c'est adresse a un
    # developpeur. A l'ecran il faut nommer la case a cocher.
    "ui.refus.source_prix_remede": {
        "fr": "Ces prix sont des MOYENNES publiques, pas des cotations de "
              "production. Pour obtenir une valorisation indicative, cochez "
              "« {case} » dans le volet « {volet} » de la barre latérale. "
              "Le rapport sortira alors marqué non opposable, ce qui est "
              "voulu.",
        "en": "These prices are public AVERAGES, not production quotes. To "
              "get an indicative valuation, tick \"{case}\" in the "
              "\"{volet}\" panel of the sidebar. The report will then be "
              "marked not defensible, which is intended.",
    },
    "ui.prix.indicatif_requis": {
        "fr": "Ces prix sont chargés, mais ce sont des moyennes : l'analyse "
              "refusera une valorisation opposable. Cochez « {case} » dans "
              "le volet « {volet} » de la barre latérale pour obtenir une "
              "estimation indicative.",
        "en": "These prices are loaded, but they are averages: the analysis "
              "will refuse a defensible valuation. Tick \"{case}\" in the "
              "\"{volet}\" sidebar panel to get an indicative estimate.",
    },
    "ui.prix.mode_gratuit": {
        "fr": "Source gratuite",
        "en": "Free source",
    },
    "ui.prix.carte_gratuite": {
        "fr": "Prix publics, sans abonnement",
        "en": "Public prices, no subscription",
    },
    "ui.prix.gratuite_usgs": {
        "fr": "USGS : cobalt, lithium, nickel, cuivre, aluminium",
        "en": "USGS: cobalt, lithium, nickel, copper, aluminium",
    },
    "ui.prix.gratuite_pink": {
        "fr": "Banque mondiale : aluminium, cuivre, nickel",
        "en": "World Bank: aluminium, copper, nickel",
    },
    "ui.prix.gratuite_aide": {
        "fr": "Données publiques, redistribuables dans un rapport client. "
              "Ce sont des MOYENNES, pas des cotations du jour : la "
              "valorisation sortira indicative et le document portera la "
              "mention. Cochez « valorisation indicative » dans le volet "
              "Valorisation pour l'autoriser.",
        "en": "Public data, redistributable in a client report. These are "
              "AVERAGES, not spot quotes: the valuation will be indicative "
              "and the document will say so. Tick \"indicative valuation\" "
              "in the Valuation panel to allow it.",
    },
    "ui.prix.gratuite_telecharger": {
        "fr": "Télécharger les prix publics",
        "en": "Download the public prices",
    },
    "ui.prix.gratuite_charger": {
        "fr": "Utiliser ces prix",
        "en": "Use these prices",
    },
    "ui.prix.gratuite_absente": {
        "fr": "Fichier absent. Cliquez sur « Télécharger les prix publics » "
              "une première fois.",
        "en": "File missing. Click \"Download the public prices\" once.",
    },
    "ui.prix.gratuite_telechargee": {
        "fr": "Téléchargé : {octets:,} octets.",
        "en": "Downloaded: {octets:,} bytes.",
    },
    "ui.demo.libelle": {
        "fr": "Valorisation indicative autorisée",
        "en": "Indicative valuation allowed",
    },
    "ui.demo.aide": {
        "fr": "Autorise une valorisation sur des prix qui ne sont pas des "
              "cotations de production, comme des moyennes publiques ou des "
              "prix périmés. "
              "Le rapport est alors marqué NON OPPOSABLE. Sans cette case, "
              "l'outil refuse, et c'est le comportement par défaut.",
        "en": "Allows a valuation on prices that are not production quotes "
              "such as public averages or stale prices. The report is then marked "
              "NOT DEFENSIBLE. Without this box the tool refuses, and that is "
              "the default.",
    },
    "ui.prix.carte_agence": {"fr": "Agence", "en": "Agency"},
    "ui.prix.agence": {"fr": "Agence", "en": "Agency"},
    "ui.prix.identifiants": {
        "fr": "Les identifiants sont lus dans les variables "
              "d'environnement, jamais saisis ici ni stockés.",
        "en": "Credentials are read from environment variables, never typed "
              "here and never stored.",
    },
    "ui.prix.licence": {
        "fr": "J'atteste détenir l'autorisation écrite de rediffuser ces "
              "prix à un tiers.",
        "en": "I certify that I hold written authorisation to redistribute "
              "these prices to a third party.",
    },
    "ui.prix.licence_aide": {
        "fr": "Un abonnement d'agence couvre l'usage interne, pas la "
              "rediffusion. Sans cette autorisation, un rapport destiné à "
              "un client sera refusé, et c'est voulu.",
        "en": "An agency subscription covers internal use, not "
              "redistribution. Without this authorisation, a report intended "
              "for a client will be refused, and that is deliberate.",
    },
    "ui.prix.marche_payables": {
        "fr": "Marché pour les payables", "en": "Market for payables",
    },
    "ui.prix.recuperer": {
        "fr": "Récupérer les prix du jour", "en": "Fetch today's prices",
    },
    "ui.prix.licence_ok": {
        "fr": "rediffusion autorisée", "en": "redistribution authorised",
    },
    "ui.prix.licence_non": {
        "fr": "USAGE INTERNE uniquement", "en": "INTERNAL USE only",
    },
    "ui.prix.releve_auto": {
        "fr": "{source}, relevé automatique",
        "en": "{source}, automatic retrieval",
    },
    "ui.prix.identifiants_absents": {
        "fr": "Identifiants absents", "en": "Credentials missing",
    },

    # ------------------------------------------------- page « historique »
    "ui.histo.titre": {"fr": "Lots analysés", "en": "Lots analysed"},
    "ui.histo.chapeau": {
        "fr": "Retrouver un lot, ressortir le rapport tel qu'il a été émis, "
              "rejouer une reconstitution contestée.",
        "en": "Find a lot again, reissue the report exactly as it was "
              "issued, replay a contested reconstruction.",
    },
    "ui.histo.locale_titre": {"fr": "Donnée locale", "en": "Local data"},
    "ui.histo.locale": {
        "fr": "L'historique reste sur cette machine. Un carnet de lots est "
              "une donnée commerciale.",
        "en": "The history stays on this machine. A book of lots is "
              "commercial data.",
    },
    "ui.histo.vide": {
        "fr": "Aucune analyse enregistrée", "en": "No analysis recorded",
    },
    "ui.histo.col_lot": {"fr": "Lot", "en": "Lot"},
    "ui.histo.col_client": {"fr": "Client", "en": "Client"},
    "ui.histo.col_analyse_le": {"fr": "Analysé le", "en": "Analysed on"},
    "ui.histo.col_bouclage": {"fr": "Bouclage", "en": "Mass balance"},
    "ui.histo.col_valeur_payable": {
        "fr": "Valeur payable", "en": "Payable value",
    },
    "ui.histo.col_destinataire": {"fr": "Destinataire", "en": "Recipient"},
    "ui.histo.col_demo": {"fr": "Démo", "en": "Demo"},
    "ui.histo.oui": {"fr": "oui", "en": "yes"},
    "ui.histo.ressortir": {
        "fr": "Ressortir une analyse", "en": "Reissue an analysis",
    },
    "ui.histo.afficher": {
        "fr": "Afficher le rapport émis", "en": "Show the issued report",
    },
    "ui.histo.rejouer": {
        "fr": "Rejouer la reconstitution", "en": "Replay the reconstruction",
    },
    "ui.histo.rejouer_aide": {
        "fr": "Mêmes teneurs, même provenance, même graine. Les prix ne sont "
              "pas restitués : ceux de l'époque seraient périmés.",
        "en": "Same grades, same provenance, same seed. Prices are not "
              "restored: those of the time would be stale.",
    },
    "ui.histo.rejoue": {
        "fr": "Reconstitution rejouée. Voir la page Analyse.",
        "en": "Reconstruction replayed. See the Analysis page.",
    },

    # ------------------------------------------------------- page « aide »
    "ui.aide.titre": {
        "fr": "Comment lire un rapport KLASTOS21",
        "en": "How to read a KLASTOS21 report",
    },
    "ui.aide.chapeau": {
        "fr": "Trois notions suffisent à exploiter l'outil sans se tromper.",
        "en": "Three notions are enough to use the tool without going wrong.",
    },
    "ui.aide.engagement_titre": {"fr": "Engagement", "en": "Commitment"},
    "ui.aide.engagement": {
        "fr": "Le protocole méthodologique complet accompagne chaque "
              "rapport.",
        "en": "The complete methodological protocol accompanies every "
              "report.",
    },
    "ui.aide.determinee_titre": {
        "fr": "Grandeur déterminée", "en": "Determined quantity",
    },
    "ui.aide.determinee": {
        "fr": "L'analyse élémentaire la contraint à une valeur unique, "
              "quelle que soit la ventilation retenue par le solveur. Ce "
              "sont les seules qui entrent dans le prix.",
        "en": "The elemental assay pins it to a single value, whatever "
              "breakdown the solver settles on. These are the only "
              "ones that enter the price.",
    },
    "ui.aide.mal_determinee_titre": {
        "fr": "Grandeur mal déterminée",
        "en": "Poorly determined quantity",
    },
    "ui.aide.mal_determinee": {
        "fr": "Déterminée en théorie, mais le conditionnement du système "
              "rend la fourchette trop large pour être exploitée. "
              "L'identifiabilité est binaire, le conditionnement est "
              "continu.",
        "en": "Determined in theory, but the conditioning of the system "
              "makes the range too wide to be used. Identifiability is "
              "binary, conditioning is continuous.",
    },
    "ui.aide.domaine_titre": {
        "fr": "Domaine compatible", "en": "Compatible range",
    },
    "ui.aide.domaine": {
        "fr": "Toute valeur du domaine explique le bulletin aussi bien "
              "qu'une autre. Ce n'est pas une imprécision de mesure : c'est "
              "une propriété du système. Une meilleure analyse chimique ne "
              "la réduit pas ; une donnée structurale ou une attestation de "
              "provenance, si.",
        "en": "Any value in the compatible range explains the assay just as well as any "
              "other. This is not measurement imprecision: it is a property "
              "of the system. A better chemical assay does not reduce it; "
              "structural data or a provenance attestation does.",
    },
    "ui.aide.bouclage_titre": {
        "fr": "Bouclage massique", "en": "Mass balance",
    },
    "ui.aide.bouclage": {
        "fr": "La somme des phases reconstituées. Ce qui manque pour "
              "atteindre 100 % n'est pas une erreur de calcul : c'est de "
              "l'humidité, une phase absente du modèle, ou une provenance "
              "mal déclarée.",
        "en": "The sum of the reconstructed phases. What is missing to "
              "reach 100 % is not a calculation error: it is moisture, a "
              "phase absent from the model, or a misdeclared provenance.",
    },

    # ---------------------------------------------- titres de refus
    "ui.refus.rapport": {"fr": "Rapport refusé", "en": "Report refused"},
    "ui.refus.source_prix": {
        "fr": "Source de prix non destinée à la production",
        "en": "Price source not intended for production use",
    },
    "ui.refus.prix_perimes": {"fr": "Prix périmés", "en": "Stale prices"},
    "ui.refus.prix_manquant": {
        "fr": "Prix manquant", "en": "Missing price",
    },
    "ui.refus.prix_invraisemblable": {
        "fr": "Prix invraisemblable", "en": "Implausible price",
    },
    "ui.refus.bulletin": {
        "fr": "Bulletin illisible", "en": "Assay unreadable",
    },
    "ui.refus.analyse": {
        "fr": "Analyse impossible", "en": "Analysis not possible",
    },

    # ------------------------------- onglet « reduire l'incertitude »
    "ui.carte.scenario": {
        "fr": "Ce qu'un dosage d'oxygène apporterait",
        "en": "What an oxygen assay would bring",
    },
    "ui.scenario.deja_dose": {
        "fr": "L'oxygène est dosé dans ce bulletin : il n'y a plus rien à "
              "projeter.",
        "en": "Oxygen is assayed in this certificate: there is nothing left "
              "to project.",
    },
    "ui.methode.scenario": {
        "fr": "La reconstitution contraint déjà l'oxygène entre "
              "<b>{bas:.2f} %</b> et <b>{haut:.2f} %</b>. Un dosage "
              "n'apporte donc quelque chose que si son incertitude reste "
              "sous <b>{umax:.2f} point</b>. Au-delà, il confirme ce que le "
              "calcul donne déjà. Ces largeurs sont des projections : aucune "
              "n'est opposable.",
        "en": "The reconstruction already constrains oxygen between "
              "<b>{bas:.2f} %</b> and <b>{haut:.2f} %</b>. An assay "
              "therefore adds something only if its uncertainty stays below "
              "<b>{umax:.2f} point</b>. Beyond that, it confirms what the "
              "calculation already gives. These widths are projections: none "
              "is defensible.",
    },
    "ui.carte.drx": {
        "fr": "Quantification par diffraction (DRX)",
        "en": "Diffraction quantification (XRD)",
    },
    "ui.methode.drx_posee": {
        "fr": '{n} phase(s) quantifiée(s), base <b>{base}</b>. Une mesure entre en <b>encadrement</b> et non en égalité : elle resserre les domaines, elle ne rend aucune grandeur ferme. Une inégalité borne une direction nulle, elle ne la supprime pas.',
        "en": '{n} phase(s) quantified, {base} basis. A measurement enters as a <b>bound</b> and not as an equality: it narrows the compatible ranges, it makes no quantity determined. An inequality bounds a null direction, it does not remove it.',
    },
    "ui.drx.sans_effet": {
        "fr": "Cette quantification ne resserre aucun domaine de ce lot : les phases qu'elle désigne étaient déjà déterminées, ou elle ne contraint pas les directions non identifiables.",
        "en": 'This quantification narrows no compatible range for this lot: the phases it names were already determined, or it does not constrain the non-identifiable directions.',
    },
    "ui.drx.conflit": {
        "fr": "**{n} tirage(s) sur {total} en conflit ({taux:.0f} %).** Pour "
              "cette part des tirages de bruit analytique, aucune "
              "répartition des phases ne satisfait à la fois le bulletin et "
              "la quantification. Ces tirages sont **conservés** avec leurs "
              "bornes non contraintes : les écarter aurait resserré "
              "l'incertitude du laboratoire au motif d'une mesure qui ne "
              "porte pas sur elle. Un taux élevé signale une analyse, une "
              "quantification ou un modèle de phases à reprendre.",
        "en": "**{n} draw(s) out of {total} in conflict ({taux:.0f} %).** "
              "For that share of the analytical-noise draws, no phase "
              "distribution satisfies both the assay and the "
              "quantification. Those draws are **kept** with their bounds "
              "unconstrained: discarding them would have narrowed the "
              "laboratory's uncertainty on the strength of a measurement "
              "that does not bear on it. A high rate points to an assay, a "
              "quantification or a phase model that needs revisiting.",
    },
    "ui.methode.drx_absente": {
        "fr": "Aucune quantification fournie. Déposez-en une dans la colonne "
              "de gauche. Mesuré sur un lot en provenance VE attestée : une "
              "seule phase quantifiée à <b>±2 points</b> retire <b>72 %</b> "
              "de la largeur cumulée. Mais toutes les phases ne se valent "
              "pas. Cochez le calcul du conseil pour savoir laquelle "
              "commander.",
        "en": "No quantification supplied. Drop one in the left-hand column. "
              "Measured on a lot with attested EV provenance: a single phase "
              "quantified to <b>±2 points</b> removes <b>72 %</b> of the "
              "cumulative width. But not every phase is worth the same. "
              "Tick the advice calculation to find out which one to order.",
    },
    "ui.carte.conseil": {
        "fr": "Quelle phase faire quantifier",
        "en": "Which phase to have quantified",
    },
    "ui.methode.conseil": {
        "fr": '{resume} Les gains sont des <b>planchers</b> : ils sont pris au pire placement de la valeur mesurée dans le domaine compatible, puisque cette valeur est inconnue avant la mesure.',
        "en": '{resume} The gains are <b>floors</b>: they are taken at the worst placement of the measured value within the compatible range, since that value is unknown before the measurement.',
    },
    "ui.conseil.col_phase": {"fr": "Phase", "en": "Phase"},
    "ui.conseil.col_plage": {
        "fr": 'Domaine actuel',
        "en": 'Current compatible range',
    },
    "ui.conseil.col_gain": {
        "fr": "Gain au pire cas", "en": "Worst-case gain",
    },
    "ui.conseil.col_verdict": {"fr": "Verdict", "en": "Verdict"},
    "ui.conseil.a_commander": {"fr": "à commander", "en": "worth ordering"},
    "ui.conseil.sans_effet": {"fr": "sans effet", "en": "no effect"},

    # ------------------------------------------- onglet « vue d'ensemble »
    # « Valeur payable », et non « prix maximal a payer » : aucun cout
    # n'est deduit de ce chiffre. L'ecran et le document doivent porter le
    # meme mot, sinon le client lit deux promesses differentes.
    "ui.tuile.valeur_payable": {
        "fr": "Valeur payable", "en": "Payable value",
    },
    "ui.tuile.par_tonne": {
        "fr": "{devise} par tonne", "en": "{devise} per tonne",
    },
    # Marqueur de valeur absente dans une tuile. Il valait un cadratin en
    # litteral, ce qui le rendait a la fois non traduit et visuellement
    # etranger au reste. Une abreviation dit la meme chose en le disant.
    "ui.tuile.sans_valeur": {
        "fr": "n.d.",
        "en": "n/a",
    },
    "ui.tuile.sans_prix": {
        # La tuile enoncait le probleme sans son remede. Ailleurs le
        # projet exige qu'un refus dise quoi faire ensuite ; celle-ci
        # laissait l'utilisateur devant « n.d. » sans adresse.
        "fr": "aucun prix : onglet Prix, source gratuite",
        "en": "no prices: Prices tab, free source",
    },
    "ui.tuile.degres": {
        "fr": "Degrés de liberté", "en": "Degrees of freedom",
    },
    "ui.tuile.degres_note": {
        "fr": "non contraints par l'analyse élémentaire",
        "en": "unconstrained by the elemental assay",
    },
    "ui.tuile.non_expliques": {
        "fr": "{part:.2f} % non expliqués",
        "en": "{part:.2f} % unexplained",
    },
    "ui.tuile.determinees": {
        "fr": "Grandeurs déterminées", "en": "Determined quantities",
    },
    "ui.tuile.en_domaine": {
        "fr": "{n} en domaine compatible",
        "en": "{n} as a compatible range",
    },
    "ui.carte.composition": {
        "fr": "Composition reconstituée", "en": "Reconstructed composition",
    },
    "ui.carte.teneurs": {
        "fr": "Teneurs élémentaires du bulletin",
        "en": "Elemental grades from the assay",
    },
    "ui.carte.bouclage": {"fr": "Bouclage massique", "en": "Mass balance"},
    "ui.methode.camembert_elements": {
        "fr": "Ce camembert porte la composition <b>élémentaire</b>, qui est "
              "déterminée, et non les phases minérales, qui ne le sont pas. "
              "Le gris est la masse que le modèle n'explique pas : humidité, "
              "phase absente du modèle, ou provenance mal déclarée. Il "
              "bascule automatiquement sur les phases le jour où celles-ci "
              "deviennent fermes.",
        "en": "This pie chart carries the <b>elemental</b> composition, "
              "which is determined, and not the mineral phases, which are "
              "not. The grey is the mass the model does not explain: "
              "moisture, a phase absent from the model, or a misdeclared "
              "provenance. It switches to phases automatically the day those "
              "become determined.",
    },
    "ui.methode.camembert_phases": {
        "fr": "Toutes les phases sont déterminées sur ce lot : le camembert "
              "porte donc directement la <b>minéralogie</b>.",
        "en": "Every phase is determined on this lot, so the pie chart "
              "carries the <b>mineralogy</b> directly.",
    },

    # ------------------------------------------- onglet « composition »
    "ui.carte.domaines": {
        "fr": "Domaines compatibles par phase",
        "en": "Compatible ranges by phase",
    },
    "ui.carte.detail_phases": {
        "fr": "Détail des phases", "en": "Phase detail",
    },
    "ui.methode.domaines": {
        "fr": "Un <b>trait fin</b> se lit « déterminé ». Une <b>bande "
              "large</b> se lit « toute valeur de cette bande explique le "
              "bulletin aussi bien qu'une autre ». Une quantification par "
              "diffraction (DRX) de deux phases suffirait à ramener toutes "
              "ces bandes à des traits.",
        "en": "A <b>thin line</b> reads as \"determined\". A <b>wide band</b> "
              "reads as \"any value in this band explains the assay just as "
              "well as any other\". An XRD quantification of two phases "
              "would be enough to bring every band back to a line.",
    },

    # ------------------------------------------- import du bulletin
    "ui.import.titre": {
        "fr": "Importer votre bulletin", "en": "Import your assay",
    },
    "ui.import.depot": {
        "fr": "Glissez-déposez votre fichier",
        "en": "Drag and drop your file",
    },
    "ui.import.aide": {
        "fr": "Format large (intitulés puis valeurs) ou long (élément, "
              "valeur). Les unités se déclarent dans l'intitulé : "
              "« Ni (%) », « Fe (mg/kg) ». L'oxygène n'est pas attendu, il "
              "est prédit.",
        "en": "Wide format (headers then values) or long format (element, "
              "value). Units are declared in the header: \"Ni (%)\", "
              "\"Fe (mg/kg)\". Oxygen is not expected, it is predicted.",
    },
    "ui.import.invite": {
        "fr": "Déposez un bulletin pour lancer une analyse. Un exemple est "
              "fourni dans <b>data/exemples/</b>.",
        "en": "Drop an assay to start an analysis. An example is provided in "
              "<b>data/exemples/</b>.",
    },
    "ui.import.lu": {
        "fr": "Ce que KLASTOS21 a lu dans votre fichier",
        "en": "What KLASTOS21 read in your file",
    },
    "ui.import.col_colonne": {"fr": "Colonne", "en": "Column"},
    "ui.import.col_valeur": {"fr": "Valeur lue", "en": "Value read"},

    # ------------------------------------------------- identification du lot
    "ui.lot.titre": {"fr": "Identifier le lot", "en": "Identify the lot"},
    "ui.lot.identifiant": {"fr": "Identifiant du lot", "en": "Lot reference"},
    "ui.lot.client": {"fr": "Client", "en": "Client"},
    "ui.lot.echantillon": {"fr": "Échantillon", "en": "Sample"},

    # -------------------------------------------------------- navigation
    "ui.nav.libelle": {"fr": "Navigation", "en": "Navigation"},
    "ui.page.analyse": {"fr": "Analyse", "en": "Analysis"},
    "ui.page.prix": {"fr": "Prix", "en": "Prices"},
    "ui.page.historique": {"fr": "Historique", "en": "History"},
    "ui.page.aide": {"fr": "Aide", "en": "Help"},

    # --------------------------------------------------------- provenance
    "ui.provenance.libelle": {
        "fr": "Provenance déclarée", "en": "Declared provenance",
    },
    "ui.provenance.non_arbitre": {
        "fr": "  (non arbitré)", "en": "  (not arbitrated)",
    },
    "ui.provenance.avert_non_arbitre": {
        "fr": "Ce profil d'exclusion n'a pas été arbitré métier. Les phases "
              "qu'il écarte relèvent d'une hypothèse, pas d'une décision.",
        "en": "This exclusion profile has not been arbitrated by the "
              "business. The phases it rules out rest on an assumption, not "
              "on a decision.",
    },
    "ui.attestation.libelle": {
        "fr": "Le client a signé l'attestation de provenance.",
        "en": "The client has signed the provenance attestation.",
    },
    "ui.attestation.aide": {
        "fr": "SANS CETTE ATTESTATION, AUCUNE PHASE N'EST EXCLUE, quelle que "
              "soit la provenance choisie. Exclure une phase sur une simple "
              "déclaration orale reviendrait à sous-estimer un lot sans "
              "trace.",
        "en": "WITHOUT THIS ATTESTATION, NO PHASE IS EXCLUDED, whatever "
              "provenance is chosen. Ruling out a phase on a spoken "
              "declaration alone would mean undervaluing a lot with no "
              "record of why.",
    },
    "ui.attestation.sans": {
        "fr": "Provenance renseignée sans attestation : aucune phase ne sera "
              "exclue. Le rapport le dira.",
        "en": "Provenance given without attestation: no phase will be "
              "excluded. The report will say so.",
    },
    "ui.grades.libelle": {
        "fr": "Grades produits sur le site",
        "en": "Grades produced on site",
    },

    # -------------------------------------------------------- destinataire
    "ui.destinataire.libelle": {
        "fr": "Destinataire du rapport", "en": "Report recipient",
    },
    "ui.destinataire.tiers": {
        "fr": "Un tiers (client)", "en": "A third party (client)",
    },
    "ui.destinataire.interne": {
        "fr": "Usage interne", "en": "Internal use",
    },
    "ui.destinataire.aide": {
        "fr": "Des prix d'agence sans licence de rediffusion font refuser un "
              "document destiné à un tiers.",
        "en": "Agency prices without a redistribution licence cause a "
              "document intended for a third party to be refused.",
    },

    # ------------------------------------------------- volets de reglages
    "ui.volet.valorisation": {"fr": "Valorisation", "en": "Valuation"},
    "ui.spec.libelle": {
        "fr": "Spécification à contrôler",
        "en": "Specification to check against",
    },
    "ui.spec.aucune": {"fr": "(aucune)", "en": "(none)"},
    "ui.devise.libelle": {"fr": "Devise du rapport", "en": "Report currency"},
    "ui.devise.origine": {
        "fr": "Devise des prix, sans conversion",
        "en": "Price currency, no conversion",
    },
    "ui.devise.aide": {
        "fr": "Convertit les prix au taux de référence de la Banque centrale "
              "européenne du dernier jour ouvré, et la valorisation devient "
              "indicative. Si vous fournissez le taux de votre banque, il "
              "passe avant.",
        "en": "Converts prices at the European Central Bank reference rate "
              "for the last business day, and the valuation becomes "
              "indicative. If you supply your bank's rate, it takes "
              "precedence.",
    },
    "ui.devise.taux_banque": {
        "fr": "Taux de votre banque (facultatif, CSV ou JSON)",
        "en": "Your bank's rate (optional, CSV or JSON)",
    },
    "ui.cout.libelle": {
        "fr": "Coût de traitement (par tonne)",
        "en": "Processing cost (per tonne)",
    },
    "ui.marge.libelle": {"fr": "Marge visée", "en": "Target margin"},

    "ui.volet.seuils": {
        "fr": "Seuils et calcul", "en": "Thresholds and computation",
    },
    "ui.seuils.arbitres": {
        "fr": "Seuils arbitrés : alerte {alerte:.0%}, rejet {rejet:.0%}.",
        "en": "Arbitrated thresholds: alert {alerte:.0%}, "
              "rejection {rejet:.0%}.",
    },
    "ui.seuil.alerte": {"fr": "Seuil d'alerte", "en": "Alert threshold"},
    "ui.seuil.rejet": {
        "fr": "Seuil de rejet", "en": "Rejection threshold",
    },
    "ui.tirages.libelle": {
        "fr": "Tirages de propagation", "en": "Propagation draws",
    },
    "ui.graine.libelle": {"fr": "Graine aléatoire", "en": "Random seed"},
    "ui.graine.aide": {
        "fr": "Même graine, même résultat.", "en": "Same seed, same result.",
    },
    "ui.separateur.libelle": {
        "fr": "Séparateur du CSV", "en": "CSV separator",
    },
    "ui.separateur.aide": {
        "fr": "Détecté automatiquement : virgule, point-virgule, "
              "tabulation ou barre verticale. Ne remplissez ce champ que "
              "pour forcer un séparateur particulier.",
        "en": "Detected automatically: comma, semicolon, tab or pipe. "
              "Fill this field only to force a particular separator.",
    },
    "ui.separateur.auto": {
        "fr": "détection automatique", "en": "auto-detected",
    },

    "ui.volet.historique": {"fr": "Historique", "en": "History"},
    "ui.historique.enregistrer": {
        "fr": "Enregistrer les analyses", "en": "Record analyses",
    },
    "ui.historique.fichier": {
        "fr": "Fichier d'historique", "en": "History file",
    },

    # ------------------------------------------------------ etat du systeme
    "ui.etat.pret": {"fr": "Système prêt", "en": "System ready"},
    "ui.etat.pret_detail": {
        "fr": "Prêt à traiter un nouveau bulletin.",
        "en": "Ready to process a new assay.",
    },

    # ------------------------------------------------------------- protocole
    "rapport.protocole.renvoi": {
        "fr": "Les engagements méthodologiques figurent au protocole joint.",
        "en": "The methodological commitments are set out in the "
              "accompanying protocol, which is available in French only "
              "(protocole.md). This report does not restate them in English. "
              "Only the French version of the protocol is authoritative.",
    },
}


# ==========================================================================
# Acces
# ==========================================================================

def t(cle: str, langue: str = DEFAUT, **champs: object) -> str:
    """
    Rend le message `cle` dans `langue`, champs de format appliques.

    Une cle absente leve. Le silence serait pire : un rapport client avec un
    trou a la place d'un titre part quand meme, et personne ne le voit avant
    le destinataire.

    Une langue inconnue retombe sur le francais sans lever : mieux vaut un
    rapport lisible dans la mauvaise langue qu'un rapport qui n'existe pas.
    """
    try:
        entree = CATALOGUE[cle]
    except KeyError:
        raise CleInconnue(
            f"{cle!r} n'est pas au catalogue i18n. Ajoutez-la dans "
            f"klastos/i18n.py plutot que d'ecrire le texte en clair."
        ) from None

    texte = entree.get(langue) or entree[DEFAUT]
    if not champs:
        return texte
    # En francais, les nombres des gabarits (« {ecart:.2f} % ») prennent la
    # virgule decimale et l'espace fine des milliers.
    return (_FORMAT_FR.format(texte, **champs) if langue_valide(langue) == "fr"
            else texte.format(**champs))


def nombre(valeur: float, spec: str, langue: str = DEFAUT) -> str:
    """
    `format(valeur, spec)` au format de la langue : « 22,90 » et
    « 16 000 » en francais, « 22.90 » et « 16,000 » en anglais.
    """
    texte = format(valeur, spec)
    if langue_valide(langue) == "fr":
        texte = texte.replace(",", " ").replace(".", ",")
    return texte


class _FormateurFr(string.Formatter):
    """Localise les champs NUMERIQUES dotes d'un format ; le reste passe."""

    def format_field(self, valeur, spec):
        if (spec and isinstance(valeur, (int, float))
                and not isinstance(valeur, bool)):
            return nombre(valeur, spec, "fr")
        return super().format_field(valeur, spec)


_FORMAT_FR = _FormateurFr()


def montant(valeur: float, decimales: int, langue: str = DEFAUT) -> str:
    """
    Un montant au format de la langue : « 16 000,00 » en francais (espace
    fine insecable, virgule decimale), « 16,000.00 » en anglais.
    """
    return nombre(valeur, f",.{decimales}f", langue)


def langue_valide(langue: str | None) -> str:
    """Normalise une langue d'entree vers une langue servie."""
    if not langue:
        return DEFAUT
    court = str(langue).strip().lower()[:2]
    return court if court in LANGUES else DEFAUT


def cles_par_prefixe(prefixe: str) -> list[str]:
    """Les cles d'une couche, triees. Sert aux tests de completude."""
    return sorted(c for c in CATALOGUE if c.startswith(prefixe))
