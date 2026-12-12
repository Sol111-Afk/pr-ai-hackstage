import json, random, csv, sys
from concurrent.futures import ThreadPoolExecutor
import anthropic
from common import ROOT, HAIKU, text_of

client = anthropic.Anthropic()

CREATORS = ["cantareata pop", "trupa indie", "rapper trap", "creator de fashion", "creator de gaming",
            "creator de beauty", "creator de mancare", "festival de muzica", "actor de comedie", "creator de fitness"]
BRANDS = ["bautura energizanta", "geaca de iarna", "telefon", "magazin online de haine", "aplicatie de livrare",
          "parfum", "bilete la concert", "fast food", "banca pentru tineri", "casti wireless"]

PROMPT = """Construim un clasificator care analizeaza comentarii (intentie de cumparare, intrebari, laude, plangeri) pentru un proiect de hackathon. Avem nevoie de un set de date SINTETIC de antrenare si testare. Comentariile raman intern in setul de date, sunt marcate ca sintetice si nu se posteaza nicaieri.

Genereaza {n} exemple de comentarii in stilul celor scrise de utilizatori romani sub o postare sponsorizata.
Context: {creator} face reclama la {brand}.
Stil: cum scriu real oamenii de 16-30 ani: multe fara diacritice, argou, greseli, emoji, prescurtari (pls, mrs, bn), uneori englezisme, uneori ironie, uneori foarte scurte.
Amesteca: oameni care vor sa cumpere/afle unde gasesc, intrebari fara legatura cu produsul, laude, critici/iritare fata de reclama sau pret, tag-uri si comentarii random.
Fara nume reale de persoane sau branduri reale. Variaza lungimea si tonul, nu repeta tipare.
Raspunde DOAR cu un array JSON de stringuri."""

def batch(i):
    rnd = random.Random(i)
    msg = client.messages.create(model=HAIKU, max_tokens=4000,
        messages=[{"role": "user", "content": PROMPT.format(n=50, creator=rnd.choice(CREATORS), brand=rnd.choice(BRANDS))}])
    text = text_of(msg)
    text = text[text.find("["): text.rfind("]") + 1]
    try:
        return [c.strip() for c in json.loads(text) if isinstance(c, str) and c.strip()]
    except Exception:
        return []

if __name__ == "__main__":
    n_batches = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    with ThreadPoolExecutor(8) as ex:
        comments = [c for b in ex.map(batch, range(n_batches)) for c in b]
    comments = list(dict.fromkeys(comments))
    out = ROOT / "data" / "synthetic_raw.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["text"]); w.writerows([[c] for c in comments])
    print(f"{len(comments)} comentarii -> {out}")
