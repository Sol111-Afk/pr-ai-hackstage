"""Sponsorizarea unui festival: care artist din line-up aduce fani care vor bilete și produsul sponsorului.
Datele sunt sintetice (server/demo/festival.json, generate cu server/gen_festival.py); biletele vândute cu cod promo sunt simulate, fixate de mână."""
import json, random, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FESTIVAL = {"id": "valul", "nume": "Festivalul Valul", "sponsor": "Zvâc", "produs": "limonada Zvâc",
            "onorariu": {"c1": 4000, "c2": 7000, "c3": 1500, "c8": 2500}}
LINEUP = ["c1", "c2", "c3", "c8"]
BILETE = re.compile(r"bilet|abonament|intrare|acces|camping|bratar|brățar|early|pre-?sale|sold out|mai sunt locuri", re.I)
PRODUS = re.compile(r"zv[aâ]c|limonad|doz[aă]|sticl|cutie|b[aă]utur|gust|lămâie|lamaie|la stand", re.I)
CHEI = ["bilete", "produs", "intrebare", "pozitiv", "plangere", "neutru"]
TRUTH = {"bilete": "intentie", "produs": "intentie"}


def pid(cid):
    return f"f-{cid}"


def build(t0, seed=21):
    """Postările de festival și comentariile lor, în același format ca demo_data.build()."""
    rnd = random.Random(seed)
    f = ROOT / "server" / "demo" / "festival.json"
    pool = json.loads(f.read_text()) if f.exists() else {}
    from demo_data import ROSTER
    nume = {c["id"]: c for c in ROSTER}
    posts, comments = [], []
    pondere = {"c1": {"bilete": .10, "produs": .05}, "c2": {"bilete": .06, "produs": .03},
               "c3": {"bilete": .16, "produs": .16}, "c8": {"bilete": .20, "produs": .10}}
    for i, cid in enumerate(LINEUP):
        p = pid(cid)
        posted = t0 + i * 3600
        posts.append({"post_id": p, "creator_id": cid, "posted_at": posted, "cta": "scrieti Echipa Mara in comentarii" if cid == "c1" else "",
                      "views": int(nume[cid]["followers"] * rnd.uniform(.25, .6)), "sponsored": True,
                      "product": f"{FESTIVAL['nume']}, cu {FESTIVAL['produs']}", "has_ad_label": True, "festival": FESTIVAL["id"]})
        rest = 1 - sum(pondere[cid].values())
        n = rnd.randint(150, 220)
        for cheie in CHEI:
            w = pondere[cid].get(cheie, rest / 4)
            sursa = list(dict.fromkeys((pool.get(p) or {}).get(cheie) or []))
            if not sursa:
                continue
            for t in rnd.sample(sursa, min(len(sursa), max(1, round(n * w)))):
                comments.append({"post_id": p, "comment_id": f"{p}-{len(comments)}", "username": f"user{rnd.randint(1000, 99999)}",
                                 "text": t, "ts": posted + rnd.expovariate(1 / 5400), "truth": TRUTH.get(cheie, cheie)})
    # Trapzilla: un val de boți care laudă și cer bilete, de pe conturi în serie.
    for i in range(45):
        comments.append({"post_id": pid("c2"), "comment_id": f"fbot-{i}", "username": f"valul.fan{4200 + i}",
                         "text": rnd.choice(["ne vedem la Valul 🔥🔥", "abia astept!!!", "cel mai tare festival 🔥", "vreau bilet!!"]),
                         "ts": posts[1]["posted_at"] + 600 + i * 6, "truth": "bot"})
    # Mara Vox: fanii răspund la îndemnul ei.
    for i in range(30):
        comments.append({"post_id": pid("c1"), "comment_id": f"fmob-{i}", "username": f"user{rnd.randint(1000, 99999)}",
                         "text": "Echipa Mara" + rnd.choice([" 💜", "!!", " la Valul", ""]), "ts": posts[0]["posted_at"] + 900 + i * 25, "truth": "mobilizare"})
    return posts, comments


# Bilete vândute cu codul fiecărui artist. SIMULATE și fixate de mână, independent de comentarii:
# nu le derivăm din intenție, ca să nu „dovedim” prin construcție că intenția aduce vânzări.
COMENZI = {"c1": ("VALUL-MARA", 34, 5), "c2": ("VALUL-TRAP", 12, 6), "c3": ("VALUL-INDIE", 27, 2), "c8": ("VALUL-VALUL", 41, 7)}


def comenzi_simulate(cid):
    cod, bune, cupoane = COMENZI[cid]
    return {"cod": cod, "bilete": bune, "excluse_cupoane": cupoane, "simulat": True}


def tipul_intentiei(text):
    if BILETE.search(text):
        return "bilete"
    if PRODUS.search(text):
        return "produs"
    return "alta"
