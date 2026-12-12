"""Unește etichetele puse separat de două persoane în data/eval_manual.csv.

Rulare: python3 model/merge_eval.py etichete_A.csv etichete_B.csv
Intră doar comentariile la care amândoi au ales aceeași etichetă. Restul se discută
și se adaugă după aceea, din data/eval_dezacorduri.csv.
"""
import csv, sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LABELS = ["intentie", "intrebare", "pozitiv", "plangere", "neutru"]


def citeste(cale):
    with open(cale, encoding="utf-8", newline="") as f:
        return {r["text"]: r["label"] for r in csv.DictReader(f)}


def kappa(perechi):
    """Acordul dintre două persoane, corectat pentru nimereală (Cohen)."""
    n = len(perechi)
    if not n:
        return 0.0
    po = sum(a == b for a, b in perechi) / n
    ca, cb = Counter(a for a, _ in perechi), Counter(b for _, b in perechi)
    pe = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def uneste(a, b, antrenare=frozenset()):
    comune = [t for t in a if t in b and t not in antrenare]
    clare = [t for t in comune if a[t] in LABELS and b[t] in LABELS]
    acord = [(t, a[t]) for t in clare if a[t] == b[t]]
    dezacord = [(t, a[t], b[t]) for t in comune if (t, a[t]) not in set(acord)]
    return acord, dezacord, kappa([(a[t], b[t]) for t in clare])


def scrie(cale, antet, randuri):
    with open(cale, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(antet)
        w.writerows(randuri)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    antrenare = set(citeste(DATA / "train.csv")) if (DATA / "train.csv").exists() else set()
    acord, dezacord, k = uneste(citeste(sys.argv[1]), citeste(sys.argv[2]), antrenare)
    DATA.mkdir(exist_ok=True)
    scrie(DATA / "eval_manual.csv", ["text", "label"], acord)
    scrie(DATA / "eval_dezacorduri.csv", ["text", "A", "B"], dezacord)
    print(f"{len(acord)} de acord, {len(dezacord)} de discutat sau neclare, kappa {k:.2f}")
    print(dict(Counter(l for _, l in acord)))
    if len(acord) < 300:
        print(f"Mai trebuie {300 - len(acord)} până la 300.")
