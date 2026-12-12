"""Rulare: python3 -m unittest tests/test_roi.py"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
from roi import ZI, calculeaza, demo

C = {"cod": "X10", "utm": "x", "start": 0, "zile": 10, "marja": .5, "costuri": {"onorariu": 80, "agenție": 20}, "vizite": 50, "cereri": 4}


def cmd(i, **extra):
    return {"id": i, "valoare": 100, "status": "livrata", "ts": ZI, "cod": "X10", **extra}


class Roi(unittest.TestCase):
    def test_formula_foloseste_marja_si_toate_costurile(self):
        r = calculeaza(C, [cmd(i) for i in range(4)])
        self.assertEqual((r["cost_total"], r["conservator"]["venit"], r["conservator"]["roi"]), (100, 400, 1.0))
        self.assertEqual(r["cost_pe_cerere"], 25)

    def test_fiecare_excludere_are_motiv(self):
        r = calculeaza(C, [cmd(1), cmd(1), cmd(2, status="returnata"), cmd(3, ts=11 * ZI), cmd(4, sursa="site-cupoane")])
        self.assertEqual((r["brut"]["comenzi"], r["conservator"]["comenzi"]), (5, 1))
        self.assertEqual(len(r["excluderi"]), 4)
        self.assertEqual(sum(e["comenzi"] for e in r["excluderi"]), 4)

    def test_cod_si_link_pe_aceeasi_comanda_se_numara_o_data(self):
        self.assertEqual(calculeaza(C, [cmd(1, utm="x")])["brut"]["comenzi"], 1)

    def test_comenzile_fara_legatura_nu_intra(self):
        self.assertEqual(calculeaza(C, [cmd(1, cod=None), cmd(2, cod="ALT")])["brut"]["comenzi"], 0)

    def test_pierderea_se_vede(self):
        r = calculeaza(C, [cmd(1)])
        self.assertEqual((r["conservator"]["roi"], r["comenzi_pana_la_zero"]), (-.5, 1))

    def test_fara_comenzi_sau_costuri_nu_crapa(self):
        self.assertIsNone(calculeaza(C, [])["comenzi_pana_la_zero"])
        self.assertIsNone(calculeaza({**C, "costuri": {}, "vizite": 0, "cereri": 0}, [cmd(1)])["conservator"]["roi"])

    def test_marja_gresita(self):
        with self.assertRaises(ValueError):
            calculeaza({**C, "marja": 45}, [])

    def test_demo(self):
        r = calculeaza(*demo(0))
        self.assertEqual((r["brut"]["comenzi"], r["conservator"]["comenzi"]), (161, 118))
        self.assertLess(r["conservator"]["roi"], r["brut"]["roi"])


if __name__ == "__main__":
    unittest.main()
