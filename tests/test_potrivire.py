"""Rulare: python3 -m unittest tests/test_potrivire.py"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
from potrivire import PROFIL, numar, potriveste, public_potrivit

ROSTER = [{"id": "c1", "name": "Unu", "type": "artist", "followers": 480_000}, {"id": "c2", "name": "Doi", "type": "artist", "followers": 910_000},
          {"id": "c3", "name": "Trei", "type": "artist", "followers": 65_000}, {"id": "c4", "name": "Patru", "type": "creator", "followers": 40_000}]
INTENTIE = {"c1": (.04, .08), "c2": (.02, .05), "c3": (.12, .17), "c4": (.28, .36)}


def stat(cid, **extra):
    return {"intent_ci": INTENTIE[cid], "positive_rate": .5, "mobilization": 0, "suspect": 0, "enough_data": True, **extra}


class Potrivire(unittest.TestCase):
    def ordine(self, **brief):
        return [x["id"] for x in potriveste(brief, ROSTER, stat)["ranking"]]

    def test_intentia_bate_urmaritorii(self):
        self.assertEqual(self.ordine(objective="bilete", type="artist"), ["c3", "c1", "c2"])

    def test_notorietatea_tine_cont_de_urmaritori(self):
        self.assertEqual(self.ordine(objective="notorietate", type="artist")[0], "c2")

    def test_tipurile_nu_se_amesteca(self):
        self.assertEqual(self.ordine(objective="bilete", type="creator"), ["c4"])

    def test_bugetul_si_exclusivitatea_exclud_cu_motiv(self):
        r = potriveste({"objective": "bilete", "type": "artist", "buget": 7000, "categorie": "Transport"}, ROSTER, stat)
        self.assertEqual([x["id"] for x in r["ranking"]], ["c3", "c1"])
        self.assertEqual(len(r["excluded"][0]["reasons"]), 2)

    def test_bugetul_zero_nu_inseamna_fara_buget(self):
        self.assertEqual(self.ordine(objective="bilete", buget=0), [])

    def test_lista_rosie(self):
        self.assertEqual(self.ordine(objective="bilete", type="artist", categorie="pariuri"), ["c2"])

    def test_publicul_schimba_scorul_si_nu_se_numara_dublu(self):
        self.assertEqual(public_potrivit({}, PROFIL["c1"]), 1)
        self.assertAlmostEqual(public_potrivit({"varste": ["18-24", "18-24"], "orase": ["Cluj"]}, PROFIL["c1"]), .41 * .12)

    def test_prea_putine_comentarii_merg_la_final(self):
        r = potriveste({"objective": "bilete", "type": "artist"}, ROSTER, lambda c: stat(c, enough_data=c != "c3"))
        self.assertEqual(r["ranking"][-1]["id"], "c3")

    def test_la_vanzari_conteaza_costul_nu_procentul(self):
        cost = {"c1": 455, "c2": 90, "c3": 40, "c4": None}
        r = potriveste({"objective": "vanzari"}, ROSTER, lambda c: stat(c, cost_pe_intentie=cost[c]))["ranking"]
        self.assertEqual([x["id"] for x in r], ["c3", "c2", "c1", "c4"])
        self.assertIn("prea puține", " ".join(r[-1]["reasons"]))

    def test_costul_nu_schimba_notorietatea(self):
        r = potriveste({"objective": "notorietate", "type": "artist"}, ROSTER, lambda c: stat(c, cost_pe_intentie={"c2": 900}.get(c, 10)))
        self.assertEqual(r["ranking"][0]["id"], "c2")

    def test_profiluri_complete(self):
        for cid, p in PROFIL.items():
            self.assertAlmostEqual(sum(p["varste"].values()), 1, msg=cid)
            self.assertLessEqual(sum(p["orase"].values()), 1)

    def test_numerale(self):
        self.assertEqual([numar(n, "o zi", "zile") for n in (1, 15, 25, 101, 200)],
                         ["o zi", "15 zile", "25 de zile", "101 zile", "200 de zile"])


if __name__ == "__main__":
    unittest.main()
