import csv, math
from collections import Counter
from sklearn.metrics import classification_report, confusion_matrix
from common import ROOT, LABELS
import classify as C


def wilson(k, n, z=1.96):
    if not n:
        return 0, 0
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


train = {r["text"].strip().lower() for r in csv.DictReader(open(ROOT / "data" / "train.csv"))}
ev = [r for r in csv.DictReader(open(ROOT / "data" / "eval_manual.csv")) if r["label"] in LABELS and r["text"].strip().lower() not in train]
X, y = [r["text"] for r in ev], [r["label"] for r in ev]
print(f"Set de evaluare: {len(y)} comentarii etichetate de mână (fără cele care apar și la antrenare)", dict(Counter(y)))

for nume, verifica in [("DOAR MODELUL LOCAL", False), ("LOCAL + VERIFICARE LLM SUB 60%", True)]:
    r = C.classify(X, verifica=verifica)
    p = [x["label"] for x in r]
    ok = sum(a == b for a, b in zip(y, p))
    lo, hi = wilson(ok, len(y))
    pi = [i for i, x in enumerate(p) if x == "intentie"]
    ki = sum(y[i] == "intentie" for i in pi)
    plo, phi = wilson(ki, len(pi))
    print(f"\n== {nume} ==")
    print(f"acuratețe {ok}/{len(y)} = {ok/len(y):.0%} (interval 95%: {lo:.0%}–{hi:.0%})")
    print(f"precizie la intenție {ki}/{len(pi)} = {ki/max(1,len(pi)):.0%} (interval 95%: {plo:.0%}–{phi:.0%})")
    if verifica:
        print(f"verificate de LLM: {sum(x['sursa']=='verificat' for x in r)}/{len(r)}")
    print(classification_report(y, p, labels=LABELS, zero_division=0))
    print("matrice (rânduri = adevăr, coloane = prezis):", LABELS)
    print(confusion_matrix(y, p, labels=LABELS))
    gres = [(t, a, b) for t, a, b in zip(X, y, p) if a != b][:8]
    print("exemple de greșeli:"); [print(f"  [{a} → {b}] {t}") for t, a, b in gres]
