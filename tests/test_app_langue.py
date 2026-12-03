"""
Langue x fonction : l'application reste dans la langue choisie, sur la
fonction choisie (bug bloquant du 3 decembre 2026).

LA CAUSE. Streamlit renvoie du navigateur le LIBELLE affiche d'un
selecteur, pas sa valeur. Le selecteur de langue traduit ses propres
libelles : apres le passage en anglais, le navigateur tenait encore
« Anglais », que l'execution suivante (libelles anglais) ne savait plus
relire. La langue retombait sur le francais, le menu reconstruit en
francais ne contenait plus « Prices », et retombait sur Analyse.

POURQUOI UN SIMULATEUR. Le testeur standard de Streamlit (AppTest) ne
renvoie pas le libelle tenu par le navigateur : il NE REPRODUIT PAS ce bug.
`Navigateur` ci-dessous fait ce que fait le frontend reel : chaque
selecteur garde la chaine affichee, la renvoie a chaque execution, et ne la
change que sur un clic ou sur ordre du serveur (`set_value`).
"""
from __future__ import annotations

import pathlib

import pytest

from klastos import i18n

APP = str(pathlib.Path(__file__).resolve().parents[1] / "klastos" / "app.py")

st_testing = pytest.importorskip("streamlit.testing.v1")
from streamlit.proto.WidgetStates_pb2 import WidgetState  # noqa: E402
from streamlit.testing.v1 import element_tree as et  # noqa: E402


class Navigateur:
    """Le frontend : un libelle par selecteur, renvoye tel quel."""

    def __init__(self, monkeypatch):
        self.memoire: dict[str, str] = {}
        memoire = self.memoire

        def etat(noeud):
            p = noeud.proto
            w = WidgetState()
            w.id = p.id
            w.string_value = memoire.get(
                p.id, p.options[p.default] if p.options else "")
            return w

        monkeypatch.setattr(et.Selectbox, "_widget_state", property(etat))
        monkeypatch.setattr(et.Radio, "_widget_state", property(etat))
        self.at = st_testing.AppTest.from_file(APP, default_timeout=120)
        self._executer()

    def _selecteurs(self):
        at = self.at
        return [*at.sidebar.selectbox, *at.sidebar.radio,
                *at.main.selectbox, *at.main.radio]

    def _executer(self):
        self.at.run()
        assert not self.at.exception, self.at.exception
        vus = set()
        for n in self._selecteurs():
            p = n.proto
            vus.add(p.id)
            if p.set_value and p.raw_value:
                self.memoire[p.id] = p.raw_value
            elif p.id not in self.memoire:
                self.memoire[p.id] = p.options[p.default] if p.options else ""
        for k in [k for k in self.memoire if k not in vus]:
            del self.memoire[k]

    # -- ce que l'utilisateur voit et fait --------------------------------
    @property
    def langue(self):
        return self.at.sidebar.selectbox(key="langue")

    @property
    def menu(self):
        return self.at.sidebar.radio(key="page")

    def affiche(self, selecteur) -> str:
        return self.memoire[selecteur.proto.id]

    def cliquer(self, selecteur, libelle: str):
        assert libelle in list(selecteur.proto.options), (
            libelle, list(selecteur.proto.options))
        self.memoire[selecteur.proto.id] = libelle
        self._executer()

    def choisir_langue(self, lg: str):
        # Le libelle tel qu'il est AFFICHE, dans la langue courante.
        courante = i18n.langue_valide(self.at.session_state["langue"])
        self.cliquer(self.langue, i18n.t(f"ui.langue.nom.{lg}", courante))

    def choisir_page(self, page: str, lg: str):
        self.cliquer(self.menu, i18n.t(f"ui.page.{page}", lg))

    def verifier(self, lg: str, page: str):
        at = self.at
        # La fonction et la langue actives.
        assert at.session_state["page"] == page
        assert at.session_state["langue"] == lg
        # Les deux selecteurs affichent ce qui est actif.
        assert self.affiche(self.menu) == i18n.t(f"ui.page.{page}", lg)
        assert self.affiche(self.langue) == i18n.t(f"ui.langue.nom.{lg}", lg)
        assert list(self.menu.proto.options) == [
            i18n.t(f"ui.page.{p}", lg) for p in ("analyse", "prix",
                                                 "historique", "aide")]
        # Le contenu rendu est dans la langue choisie : un texte propre a la
        # page, qui differe d'une langue a l'autre.
        textes = " ".join(m.value for m in at.markdown)
        assert i18n.t(TEXTE_DE_PAGE[page], lg) in textes, (lg, page)


#: Un texte propre a chaque fonction, cherche dans le rendu.
TEXTE_DE_PAGE = {
    "analyse": "ui.import.titre",
    "prix": "ui.prix.aucun_titre",
    "historique": "ui.histo.titre",
    "aide": "ui.aide.domaine_titre",
}
PAGES = list(TEXTE_DE_PAGE)


def test_le_texte_de_chaque_page_differe_d_une_langue_a_l_autre():
    """Sans quoi le test de langue du contenu ne prouverait rien."""
    for cle in TEXTE_DE_PAGE.values():
        assert len({i18n.t(cle, lg) for lg in i18n.LANGUES}) == len(
            i18n.LANGUES), cle


@pytest.mark.parametrize("lg", i18n.LANGUES)
def test_chaque_fonction_reste_dans_la_langue_choisie(monkeypatch, lg):
    """Langue, puis CHAQUE fonction tour a tour, Analyse comprise."""
    nav = Navigateur(monkeypatch)
    nav.choisir_langue(lg)
    nav.verifier(lg, "analyse")
    for page in [*PAGES[1:], "analyse"]:
        nav.choisir_page(page, lg)
        nav.verifier(lg, page)
        # Un second clic ailleurs : c'est au deuxieme passage que la
        # langue retombait.
    nav.choisir_page("aide", lg)
    nav.verifier(lg, "aide")


@pytest.mark.parametrize("page", PAGES)
def test_changer_de_langue_garde_la_fonction(monkeypatch, page):
    """Sur chaque fonction, aller-retour de langue : la fonction reste."""
    nav = Navigateur(monkeypatch)
    nav.choisir_page(page, i18n.DEFAUT)
    for lg in [*[x for x in i18n.LANGUES if x != i18n.DEFAUT], i18n.DEFAUT]:
        nav.choisir_langue(lg)
        nav.verifier(lg, page)
