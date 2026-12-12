"""Rulare: python3 -m unittest tests/test_relevanta.py"""
import csv, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))
import monitor
from relevanta import relevanta


class Relevanta(unittest.TestCase):
    def test_la_fel_ca_in_browser_si_ca_omul(self):
        with open(ROOT / "web/monitor/campanie/mentions.csv", encoding="utf-8") as f:
            for m in csv.DictReader(f):
                self.assertEqual(relevanta(m["text"], m["outlet"], monitor.REGULI)[0], m["asteptat"], m["text"])

    def test_rezumatul_numara_doar_ce_are_legatura_si_respecta_omul(self):
        c = monitor.incarca()
        date = {"comments": [], "posts": [], "metrics": [], "mentions": c["mentions"]}
        n = lambda d=None: sum(monitor.cifre(date, float("inf"), d)["mentiuni_pe_sursa"].values())
        da = sum(m["relevanta"] == "da" for m in c["mentions"])
        scos = next(m for m in c["mentions"] if m["relevanta"] == "nu")
        self.assertEqual((n(), n({scos["mention_id"]: True})), (da, da + 1))


if __name__ == "__main__":
    unittest.main()
