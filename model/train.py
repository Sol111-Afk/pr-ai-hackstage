import csv, sys, joblib, json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from common import ROOT, LABELS

import os
EMB = os.environ.get("EMB", "intfloat/multilingual-e5-small")
OUT = ROOT / "model" / "artifacts"


def load(path):
    rows = [r for r in csv.DictReader(open(path)) if r.get("label") in LABELS]
    return [r["text"] for r in rows], [r["label"] for r in rows]


def embed(enc, texts):
    return enc.encode(["query: " + t for t in texts], batch_size=64, normalize_embeddings=True, show_progress_bar=False)


def report(name, y_true, y_pred):
    print(f"\n== {name} ==")
    print(classification_report(y_true, y_pred, labels=LABELS, zero_division=0))
    print("matrice (randuri=adevar, coloane=prezis):", LABELS)
    print(confusion_matrix(y_true, y_pred, labels=LABELS))


if __name__ == "__main__":
    X, y = load(ROOT / "data" / "train.csv")
    enc = SentenceTransformer(EMB)
    E = embed(enc, X)
    Etr, Ete, ytr, yte = train_test_split(E, y, test_size=0.2, stratify=y, random_state=0)
    clf = LogisticRegression(max_iter=2000, class_weight="balanced", C=4.0).fit(Etr, ytr)
    report("validare (sintetic)", yte, clf.predict(Ete))

    clf = LogisticRegression(max_iter=2000, class_weight="balanced", C=4.0).fit(E, y)
    OUT.mkdir(exist_ok=True)
    joblib.dump(clf, OUT / "clf.joblib")
    (OUT / "meta.json").write_text(json.dumps({"embedder": EMB, "labels": LABELS, "n_train": len(y)}))
    print(f"\nmodel salvat in {OUT} ({len(y)} exemple)")

    eval_path = ROOT / "data" / "eval_manual.csv"
    if eval_path.exists():
        Xe, ye = load(eval_path)
        report(f"EVAL MANUAL ({len(ye)} comentarii scrise de mana)", ye, clf.predict(embed(enc, Xe)))
