import csv, json, os, sys
import numpy as np
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from transformers import AutoTokenizer, AutoModelForSequenceClassification, get_linear_schedule_with_warmup
from common import ROOT, LABELS

BASE = os.environ.get("BASE", "dumitrescustefan/bert-base-romanian-cased-v1")
OUT = ROOT / "model" / "artifacts_ft"
EPOCHS, BS, LR, MAXLEN = 3, 32, 3e-5, 64
torch.set_num_threads(os.cpu_count())

rows = [r for r in csv.DictReader(open(ROOT / "data" / "train.csv")) if r["label"] in LABELS]
X = [r["text"] for r in rows]
y = [LABELS.index(r["label"]) for r in rows]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)

tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForSequenceClassification.from_pretrained(BASE, num_labels=len(LABELS))


def batches(xs, ys, shuffle):
    idx = np.random.permutation(len(xs)) if shuffle else np.arange(len(xs))
    for i in range(0, len(xs), BS):
        b = idx[i:i + BS]
        enc = tok([xs[j] for j in b], truncation=True, max_length=MAXLEN, padding=True, return_tensors="pt")
        yield enc, torch.tensor([ys[j] for j in b])


def predict(xs):
    model.eval(); out = []
    with torch.no_grad():
        for enc, _ in batches(xs, [0] * len(xs), False):
            out += model(**enc).logits.argmax(-1).tolist()
    return out


opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01)
steps = EPOCHS * ((len(Xtr) + BS - 1) // BS)
sch = get_linear_schedule_with_warmup(opt, int(0.1 * steps), steps)
for ep in range(EPOCHS):
    model.train(); tot = 0
    for k, (enc, lab) in enumerate(batches(Xtr, ytr, True)):
        loss = model(**enc, labels=lab).loss
        loss.backward(); opt.step(); sch.step(); opt.zero_grad(); tot += loss.item()
        if k % 20 == 0:
            print(f"epoca {ep + 1} pas {k} loss {loss.item():.3f}", flush=True)
    pred = predict(Xte)
    print(f"\n== epoca {ep + 1} validare ==\n" + classification_report([LABELS[i] for i in yte], [LABELS[i] for i in pred], labels=LABELS, zero_division=0), flush=True)

OUT.mkdir(exist_ok=True)
model.save_pretrained(OUT); tok.save_pretrained(OUT)
(OUT / "meta.json").write_text(json.dumps({"base": BASE, "labels": LABELS, "n_train": len(Xtr)}))
print("salvat in", OUT)
