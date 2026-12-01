"""
Un seul terme anglais par terme francais, partout.

La meme derive que « < 1 mm » : le rapport disait « poorly constrained », le
site « poorly determined ». Le glossaire ci-dessous fait foi ; tout texte
francais qui emploie un de ses termes doit porter le terme anglais.
"""

import pathlib
import re
import sys

import pytest

RACINE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "site"))

import contenu                                             # noqa: E402
from klastos import i18n                                   # noqa: E402

#: francais -> (anglais, variantes interdites)
GLOSSAIRE = {
    r"mal d[ée]termin": (r"poorly determined",
                         r"(poorly|badly|weakly) constrained|"
                         r"(badly|weakly|ill)[- ]determined"),
    r"non[- ]identifi": (r"non-identifi",
                         r"\bnot identifi|\bunidentifi|\bnon identifi"),
    # UN TERME ANGLAIS PAR CONCEPT, pas par mot francais :
    #   statut du CHIFFRE, opposable a un tiers        -> defensible
    #   effet juridique du DOCUMENT, qui n'oblige pas  -> non-binding
    # Le second n'existe que dans les textes juridiques (JURIDIQUES), qui ne
    # se reecrivent pas pour harmoniser du vocabulaire.
    # Ni « compliant » (une norme), ni « in alert ».
    r"opposable": (r"defensible", r"\bbinding\b"),
    r"\bfermes?\b": (r"\bdetermined\b|\bpoorly determined\b", r"\bfirm\b"),
    r"sous le seuil(?! de d)": (r"within threshold", r"\bcompliant\b|within tolerance"),
    r"en alerte": (r"\balert\b", r"\bin alert\b"),
    r"bouclage": (r"mass balance", r"\bclosure\b"),
    r"domaines? compatible": (r"compatible range", r"compatible domain"),
}


def test_range_seul_ne_traduit_jamais_domaine():
    """
    « Range » traduit « fourchette » ; « domaine » se dit TOUJOURS
    « compatible range », en entier. Deux mots francais ne partagent pas un
    mot anglais.
    """
    vus = 0
    for cle, e in TEXTES:
        if not re.search(r"\bdomaines?\b", e["fr"], re.I):
            continue
        vus += 1
        assert re.search(r"compatible ranges?", e["en"], re.I), cle
        reste = re.sub(r"compatible ranges?", "", e["en"], flags=re.I)
        if not re.search(r"fourchette", e["fr"], re.I):
            assert not re.search(r"\branges?\b|\bdomains?\b", reste, re.I), (
                cle, e["en"])
    assert vus >= 15

#: Effet juridique : « non-binding », terme consacre. A ne pas toucher.
JURIDIQUES = {"site:pied.mention"}

#: Mots BANNIS du francais. « Plage » se traduisait par « range », comme
#: « fourchette » : deux mots francais pour un mot anglais.
INTERDITS_FR = r"\bconforme\b|\bplages?\b|\bdemi-plage\b"

PLAGE = r"\bplages?\b|\bdemi-plage\b"

TEXTES = [(f"site:{k}", e) for k, e in contenu.TEXTES.items()] + [
    (f"moteur:{k}", e) for k, e in i18n.CATALOGUE.items()]


@pytest.mark.parametrize("fr", GLOSSAIRE)
def test_un_terme_francais_n_a_qu_un_terme_anglais(fr):
    en, _ = GLOSSAIRE[fr]
    vus, fautes = 0, []
    for cle, e in TEXTES:
        if cle in JURIDIQUES:
            continue
        if re.search(fr, re.sub(r"{[^}]*}", "", e["fr"]), re.I):
            vus += 1
            if not re.search(en, e["en"], re.I):
                fautes.append((cle, e["en"]))
    assert vus >= 2, "le glossaire ne trouve plus ses termes"
    assert not fautes, fautes


@pytest.mark.parametrize("fr", GLOSSAIRE)
def test_aucune_variante_interdite(fr):
    _, interdit = GLOSSAIRE[fr]
    assert not [(k, e["en"]) for k, e in TEXTES if k not in JURIDIQUES
                and re.search(interdit, e["en"], re.I)]
    for doc in [*RACINE.glob("*.md"), *RACINE.glob("docs/**/*.md"),
                *RACINE.glob("data/**/*.md")]:
        texte = doc.read_text(encoding="utf-8")
        assert not re.search(interdit.replace("non identifi", "$^"), texte,
                             re.I), doc.name


def test_le_rapport_anglais_emploie_le_glossaire():
    from klastos.service import Demande, analyser
    r = analyser(Demande(
        bulletin=RACINE / "data" / "exemples" / "Bulletin_reel_OREAS 2.csv",
        provenance="vehicule_electrique", attestee=True, tirages=30,
        langue="en", client="Test")).rapport
    md = r.to_markdown()
    assert "non-identifiable" in md and "poorly determined" in md
    for _, interdit in GLOSSAIRE.values():
        assert not re.search(interdit, md, re.I)


@pytest.mark.parametrize("cle", sorted(JURIDIQUES))
def test_un_texte_juridique_garde_son_terme_consacre(cle):
    e = dict(TEXTES)[cle]
    assert "non-binding" in e["en"] and "defensible" not in e["en"]


def test_aucun_mot_francais_interdit():
    for cle, e in TEXTES:
        # Les noms de champs, entre accolades, ne s'affichent pas.
        assert not re.search(INTERDITS_FR, re.sub(r"{[^}]*}", "", e["fr"]),
                             re.I), (cle, e["fr"])
    for doc in [*RACINE.glob("*.md"), *RACINE.glob("docs/**/*.md"),
                *RACINE.glob("data/**/*.md")]:
        assert not re.search(PLAGE, doc.read_text(encoding="utf-8"),
                             re.I), doc.name


# ==========================================================================
# Le JOURNAL du moteur, et tout ce qu'il ecrit reellement dans un rapport
# ==========================================================================

CAS = {
    "atteste": dict(provenance="vehicule_electrique", attestee=True),
    "non declare": dict(),
    "deee": dict(provenance="deee", attestee=True),
    "oreas brut": dict(bulletin="bulletin_reel_OREAS_brut.csv"),
    "coherent": dict(bulletin="bulletin_coherent.csv"),
    "humide": dict(humidite=8.0, base_teneurs="humide"),
    "drx": dict(bulletin="bulletin_coherent.csv", drx="drx_coherent.csv",
                conseil_drx=True),
}


def _analyse(langue, **kw):
    from klastos.service import Demande, analyser
    ex = RACINE / "data" / "exemples"
    kw = {"bulletin": "Bulletin_reel_OREAS 2.csv", "client": "Test",
          "tirages": 30, **kw}
    for k in ("bulletin", "drx"):
        if k in kw:
            kw[k] = ex / kw[k]
    return analyser(Demande(langue=langue, **kw))


def _ecrits(a):
    """Tout ce que le moteur a ecrit, journal compris."""
    return [*a.journal, *a.rapport.warnings, *a.rapport.traceability,
            *a.rapport.limitations, a.rapport.to_markdown()]


@pytest.mark.parametrize("cas", CAS)
def test_le_journal_respecte_le_glossaire(cas):
    for x in _ecrits(_analyse("fr", **CAS[cas])):
        assert not re.search(INTERDITS_FR, x, re.I), x[:200]
    for x in _ecrits(_analyse("en", **CAS[cas])):
        for _, interdit in GLOSSAIRE.values():
            assert not re.search(interdit, x, re.I), x[:200]


def test_le_message_de_bouclage_sous_le_seuil():
    e = i18n.CATALOGUE["journal.bouclage.ok"]
    assert (e["fr"], e["en"]) == ("Bouclage massique sous le seuil.",
                                  "Mass balance within threshold.")


# ==========================================================================
# Les manques CONNUS : constates, dates, avec une echeance
# ==========================================================================

#: Noms restes en francais dans le rapport anglais. Constat : 1er decembre
#: 2026. Ils demandent une colonne de libelles bilingues (lot suivant). La
#: liste se vide ou le test echoue : ni ajout silencieux, ni oubli.
CONSTAT, ECHEANCE = "2026-12-01", "2026-12-31"
MANQUES = {"Cuivre métallique", "Aluminium métallique", "Fer métallique",
           "Sel d'électrolyte résiduel", "Carbone total", "PVDF (liant)",
           "Cathodes totales", "Bloc NMC + LCO"}


def test_les_manques_connus_sont_exactement_ceux_la():
    from klastos.phases import PHASES
    import inspect
    from klastos import identifiability
    francais = re.compile(r"[àâéèêîôûç]|\b(total|totales|bloc|liant)\b", re.I)
    sources = [p["label"] for p in PHASES.values()] + re.findall(
        r'label="([^"]+)"', inspect.getsource(identifiability))
    assert {x for x in sources if francais.search(x)
            and x != "NMC total"} == MANQUES


def test_l_echeance_des_manques_n_est_pas_depassee():
    import datetime as dt
    assert not MANQUES or dt.date.today().isoformat() <= ECHEANCE, (
        f"libelles francais constates le {CONSTAT}, a traduire avant le "
        f"{ECHEANCE} : {sorted(MANQUES)}")


def test_la_premiere_tuile_du_rapport_anglais_est_en_anglais():
    from klastos.render_html import to_html
    html = to_html(_analyse("en").rapport).split("</style>")[1]
    tuile = re.search(r'class="tuile-k">([^<]+)<', html).group(1)
    assert tuile == "Mass balance"
    assert "Bouclage" not in html
