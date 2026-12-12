"""Rulare: python3 -m unittest tests/test_moderare.py"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
from moderare import e_vulgar


class TestModerare(unittest.TestCase):
    def test_vulgar(self):
        for t in ["ce pula mea", "P.U.L.A", "p u l a", "pizdaaaa", "muie brandului", "f*ck this", "fuuuuck", "esti un handicapat", "c4cat de produs", "Dumnezeii mă-sii"]:
            with self.subTest(t=t):
                self.assertTrue(e_vulgar(t))

    def test_curat(self):
        for t in ["de unde iau geaca??", "cat costa?", "super produs 🔥", "curier rapid", "cursul de azi", "o vreau de craciun", "lapte cu cacao", "pulover frumos", "computer nou", "laborator"]:
            with self.subTest(t=t):
                self.assertFalse(e_vulgar(t))


if __name__ == "__main__":
    unittest.main()
