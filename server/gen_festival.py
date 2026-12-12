"""Generează comentariile sintetice pentru postările de festival (server/demo/festival.json)."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "model"))
sys.path.insert(0, str(ROOT / "server"))
from common import HAIKU, text_of
from demo_data import ROSTER
from festival import FESTIVAL, LINEUP, CHEI, pid

client = anthropic.Anthropic()
PROMPT = """Construim un set de date SINTETIC (marcat ca sintetic, nu se posteaza nicaieri) pentru demo-ul unui clasificator de comentarii la un hackathon.
Postarea: {descriere}
Scrie comentarii in stilul utilizatorilor romani de 16-30 de ani: multe fara diacritice, argou, emoji, greseli, prescurtari, uneori ironie. Fara nume reale de persoane sau branduri reale. Toate comentariile trebuie sa aiba sens pentru ACEASTA postare.
Raspunde DOAR cu JSON de forma {{"bilete": [...], "produs": [...], "intrebare": [...], "pozitiv": [...], "plangere": [...], "neutru": [...]}}, cu {n} comentarii diferite in fiecare lista.
- bilete: vor bilet sau abonament, intreaba de pret, de cum cumpara, de early bird, daca mai sunt locuri
- produs: vor sa incerce sau sa cumpere limonada sponsorului ({produs}), intreaba unde o gasesc, cat costa, daca e la stand
- intrebare: intrebari care NU tin de cumparare (ora concertului, scena, line-up, vremea, transport)
- pozitiv: laude, entuziasm pentru artist sau festival
- plangere: critica, pret, reclama, organizare
- neutru: tag-uri de prieteni, glume, comentarii fara legatura"""


def descriere(c):
    if c["type"] == "eveniment":
        return f"Contul {FESTIVAL['nume']} anunta line-up-ul si spune ca la toate barurile se gaseste {FESTIVAL['produs']}, sponsorul festivalului. Postare SPONSORIZATA."
    return f"{c['name']} (artist {c['niche']}) anunta ca va canta la {FESTIVAL['nume']} si apare in clip cu {FESTIVAL['produs']}, sponsorul festivalului. Postare SPONSORIZATA."


def gen(c, tries=3):
    for _ in range(tries):
        msg = client.messages.create(model=HAIKU, max_tokens=16000,
            messages=[{"role": "user", "content": PROMPT.format(descriere=descriere(c), produs=FESTIVAL["produs"], n=22)}])
        t = text_of(msg)
        try:
            d = json.loads(t[t.find("{"): t.rfind("}") + 1])
            d = {k: [x for x in d.get(k, []) if isinstance(x, str) and x.strip()] for k in CHEI}
            if all(len(v) >= 10 for v in d.values()):
                return pid(c["id"]), d
        except Exception:
            pass
    return pid(c["id"]), None


if __name__ == "__main__":
    f = ROOT / "server" / "demo" / "festival.json"
    out = json.loads(f.read_text()) if f.exists() else {}
    jobs = [c for c in ROSTER if c["id"] in LINEUP and pid(c["id"]) not in out]
    with ThreadPoolExecutor(4) as ex:
        for p, d in ex.map(gen, jobs):
            print(p, "ok" if d else "esuat", flush=True)
            if d:
                out[p] = d
                f.write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n")
