"""Rulare: python3 -m unittest tests/test_texte.py"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
from texte import cifre_straine, sablon, scrie

DATE = {"creator": "Indie Doi", "intent_quotes": ["vreau 2 bilete"], "open_questions": ["ce piesa e pe fundal?"], "ad_label_ok": False,
        "stats": {"raw": 1250, "conservative": 1190, "suspect": 60, "intent": 245, "intent_rate": .206, "intent_ci": [.184, .23], "enough_data": True}}


class Texte(unittest.TestCase):
    def test_accepta_cifrele_din_date_in_orice_scriere(self):
        for t in ["1.250 de comentarii", "1250 comentarii", "20,6% intenție", "21% intenție", "între 18,4% și 23%", "cineva vrea 2 bilete"]:
            self.assertEqual(cifre_straine(t, DATE), [], t)

    def test_prinde_cifre_si_marimi_inventate(self):
        self.assertEqual(cifre_straine("300 de vânzări", DATE), ["300"])
        self.assertEqual(cifre_straine("un milion de clienți", DATE), ["milion"])
        self.assertEqual(cifre_straine("35% intenție", DATE), ["35"])

    def test_reincearca_apoi_accepta(self):
        raspunsuri = iter(["Am avut 999 de clienți.", "Au rămas 1.190 de comentarii."])
        r = scrie(DATE, lambda i, m: next(raspunsuri))
        self.assertEqual((r["text"], r["label"]), ("Au rămas 1.190 de comentarii.", "text generat cu AI"))

    def test_sablon_daca_insista_sau_cade_modelul(self):
        def cade(i, m):
            raise RuntimeError
        for g in (lambda i, m: "999 de clienți", cade, lambda i, m: ""):
            self.assertEqual(scrie(DATE, g)["label"], "text din șablon")

    def test_sablonul_trece_propria_verificare(self):
        gol = {**DATE, "intent_quotes": [], "open_questions": []}
        for d in (DATE, gol):
            self.assertEqual(cifre_straine(sablon(d), d), [])
        self.assertIn("marcaj de publicitate", sablon(DATE))


if __name__ == "__main__":
    unittest.main()
