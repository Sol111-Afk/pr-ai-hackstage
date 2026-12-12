import json, joblib
from functools import lru_cache
from sentence_transformers import SentenceTransformer
from common import ROOT

ART = ROOT / "model" / "artifacts"


@lru_cache(maxsize=1)
def _load():
    meta = json.loads((ART / "meta.json").read_text())
    return SentenceTransformer(meta["embedder"]), joblib.load(ART / "clf.joblib")


def classify(texts):
    enc, clf = _load()
    E = enc.encode(["query: " + t for t in texts], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    probs = clf.predict_proba(E)
    out = []
    for p in probs:
        i = p.argmax()
        out.append({"label": clf.classes_[i], "confidence": round(float(p[i]), 3)})
    return out


if __name__ == "__main__":
    import sys
    for t, r in zip(sys.argv[1:], classify(sys.argv[1:])):
        print(r["label"], r["confidence"], "|", t)
