import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "model"))
sys.path.insert(0, str(ROOT / "server"))
from common import HAIKU, text_of
from demo_data import ROSTER, CAMPANII

client = anthropic.Anthropic()
PROMPT = """Construim un set de date SINTETIC (marcat ca sintetic, nu se posteaza nicaieri) pentru demo-ul unui clasificator de comentarii la un hackathon.
Postarea: {descriere}
Scrie comentarii in stilul utilizatorilor romani de 16-30 de ani: multe fara diacritice, argou, emoji, greseli, prescurtari, uneori ironie. Fara nume reale de persoane sau branduri reale. Toate comentariile trebuie sa aiba sens pentru ACEASTA postare si produs.
Raspunde DOAR cu JSON de forma {{"intentie": [...], "intrebare": [...], "pozitiv": [...], "plangere": [...], "neutru": [...]}}, cu {n} comentarii diferite in fiecare lista.
- intentie: vor sa cumpere / sa obtina / unde gasesc / cat costa / link / am comandat
- intrebare: intrebari care NU tin de cumparare (despre clip, locatie, muzica, creator)
- pozitiv: laude, entuziasm
- plangere: critica, iritare, pret, reclama
- neutru: tag-uri de prieteni, glume, comentarii fara legatura"""


def descriere(c, k):
    produs = CAMPANII.get(c["id"])
    if k == 1 and produs:
        return f"{c['name']} ({c['type']}, nisa {c['niche']}) face o postare SPONSORIZATA pentru {produs}."
    return f"{c['name']} ({c['type']}, nisa {c['niche']}) face o postare obisnuita, fara reclama, despre continutul lui de zi cu zi."


def gen(job, tries=3):
    for _ in range(tries):
        pid, d = gen_once(job)
        if d and all(len(v) >= 10 for v in d.values()):
            return pid, d
    return pid, None


def gen_once(job):
    c, k = job
    msg = client.messages.create(model=HAIKU, max_tokens=16000,
        messages=[{"role": "user", "content": PROMPT.format(descriere=descriere(c, k), n=22)}])
    t = text_of(msg)
    try:
        d = json.loads(t[t.find("{"): t.rfind("}") + 1])
    except Exception as e:
        print("parse", c["id"], k, repr(t[-80:]), file=sys.stderr)
        return f"{c['id']}-p{k}", None
    return f"{c['id']}-p{k}", {l: [x for x in d.get(l, []) if isinstance(x, str) and x.strip()] for l in ["intentie", "intrebare", "pozitiv", "plangere", "neutru"]}


if __name__ == "__main__":
    f = ROOT / "server" / "demo" / "comentarii.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    jobs = [(c, k) for c in ROSTER for k in range(3) if f"{c['id']}-p{k}" not in old]
    from concurrent.futures import as_completed
    out = dict(old)
    with ThreadPoolExecutor(4) as ex:
        for fut in as_completed([ex.submit(gen, j) for j in jobs]):
            pid, d = fut.result()
            if d:
                out[pid] = d
                f.write_text(json.dumps(out, ensure_ascii=False, indent=0))
            print(pid, "ok" if d else "esuat", flush=True)
    print(f"{len(out)} postari in total")
