import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from Corpus import Corpus
from Document import Document
from SearchEngine import SearchEngine
from TextUtils import nettoyer_texte, supprimer_balises


class TestRecherche(unittest.TestCase):
    def setUp(self):
        self.corpus = Corpus()
        self.corpus.clear()
        for i, texte in enumerate(["Football football match", "Match tennis", "<b>Goal</b> football"], 1):
            self.corpus.add_document(i, Document(str(i), "Auteur", "", "", texte, "test"))

    def test_nettoyage(self):
        self.assertEqual(supprimer_balises('<a href="url">Goal</a>'), " Goal ")
        self.assertEqual(nettoyer_texte("<b>GOAL</b>\n12! Match"), "goal match")

    def test_recherche_concordance(self):
        self.assertEqual(len(self.corpus.search(r"\bfootball\b")), 3)
        tableau = self.corpus.concorde("tennis", 4)
        self.assertEqual(tableau.iloc[0]["motif trouvé"], "tennis")
        self.assertEqual(len(tableau.iloc[0]["contexte gauche"]), 4)
        self.assertTrue(self.corpus.concorde("absent").empty)

    def test_cache(self):
        self.corpus.joined_text()
        self.corpus.add_document(4, Document("4", "Auteur", "", "", "stadium", "test"))
        self.assertEqual(len(self.corpus.search("stadium")), 1)
        self.corpus.remove_short_documents(10)
        self.assertFalse(self.corpus.search("stadium"))
        self.corpus.clear()
        self.assertEqual(self.corpus.joined_text(), "")

    def test_frequences(self):
        with redirect_stdout(StringIO()):
            freq = self.corpus.stats().set_index("mot")
        self.assertEqual(freq.loc["football", "TF"], 3)
        self.assertEqual(freq.loc["football", "DF"], 2)

    def test_matrices(self):
        moteur = SearchEngine(self.corpus)
        i = moteur.vocab["football"]["id"]
        self.assertEqual(moteur.mat_TF.shape, (3, 4))
        self.assertEqual(moteur.mat_TF[0, i], 2)
        self.assertEqual(moteur.vocab["football"]["DF"], 2)
        self.assertGreater(moteur.mat_TFxIDF[0, i], 2)

    def test_classement(self):
        moteur = SearchEngine(self.corpus)
        resultats = moteur.search("football", 3)
        self.assertEqual(resultats["id"].tolist(), ["1", "3"])
        self.assertTrue(resultats["score"].between(0, 1).all())
        self.assertEqual(len(moteur.search("football", 1)), 1)
        self.assertTrue(moteur.search("inconnu").empty)
        self.assertTrue(moteur.search("").empty)

    def test_corpus_vide(self):
        self.corpus.clear()
        moteur = SearchEngine(self.corpus)
        self.assertEqual(moteur.mat_TF.shape, (0, 0))
        self.assertTrue(moteur.search("football").empty)

    def test_corpus_local(self):
        fichier = Path(__file__).parent / "data" / "football_corpus.tsv"
        if not fichier.exists():
            self.skipTest("Corpus local absent")
        self.corpus.load(fichier)
        moteur = SearchEngine(self.corpus)
        self.assertEqual(moteur.mat_TF.shape[0], self.corpus.ndoc)
        self.assertFalse(moteur.search("football").empty)


if __name__ == "__main__":
    unittest.main()
