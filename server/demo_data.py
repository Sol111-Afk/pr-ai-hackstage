import csv, json, random, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ROSTER = [
    {"id": "c1", "name": "Mara Vox", "type": "artist", "niche": "pop", "followers": 480_000, "profile": {"intentie": .06, "pozitiv": .55, "plangere": .08, "intrebare": .15, "neutru": .16}},
    {"id": "c2", "name": "Trapzilla", "type": "artist", "niche": "trap", "followers": 910_000, "profile": {"intentie": .04, "pozitiv": .60, "plangere": .10, "intrebare": .10, "neutru": .16}},
    {"id": "c3", "name": "Indie Doi", "type": "artist", "niche": "indie", "followers": 65_000, "profile": {"intentie": .18, "pozitiv": .45, "plangere": .07, "intrebare": .15, "neutru": .15}},
    {"id": "c4", "name": "StyleByAna", "type": "creator", "niche": "fashion", "followers": 40_000, "profile": {"intentie": .32, "pozitiv": .30, "plangere": .08, "intrebare": .15, "neutru": .15}},
    {"id": "c5", "name": "GameOnRO", "type": "creator", "niche": "gaming", "followers": 520_000, "profile": {"intentie": .05, "pozitiv": .40, "plangere": .25, "intrebare": .12, "neutru": .18}},
    {"id": "c6", "name": "Bucătăria lui Vlad", "type": "creator", "niche": "food", "followers": 120_000, "profile": {"intentie": .22, "pozitiv": .40, "plangere": .10, "intrebare": .15, "neutru": .13}},
    {"id": "c7", "name": "FitCu Ioana", "type": "creator", "niche": "fitness", "followers": 75_000, "profile": {"intentie": .27, "pozitiv": .35, "plangere": .06, "intrebare": .20, "neutru": .12}},
    {"id": "c8", "name": "Festivalul Valul", "type": "eveniment", "niche": "festival", "followers": 300_000, "profile": {"intentie": .20, "pozitiv": .40, "plangere": .15, "intrebare": .15, "neutru": .10}},
]

CAMPANII = {
    "c1": "un parfum nou", "c2": "o bautura energizanta", "c3": "tricouri cu designul trupei",
    "c4": "o geaca de iarna", "c5": "niste casti de gaming", "c6": "o aplicatie de livrare de mancare",
    "c7": "proteina pudra", "c8": "abonamentele pentru festival",
}

BOT_TEXTS = ["super produs 🔥🔥", "wow ce tare!!!", "trebuie sa am asta 😍"]
MOB_TEXT = "Echipa Mara 💜"


def pool():
    by = {}
    for r in csv.DictReader(open(ROOT / "data" / "train.csv")):
        by.setdefault(r["label"], []).append(r["text"])
    return by


def pool_postari():
    f = ROOT / "server" / "demo" / "comentarii.json"
    return json.loads(f.read_text()) if f.exists() else {}


def build(seed=7):
    rnd = random.Random(seed)
    p = pool()
    pp = pool_postari()
    t0 = time.time() - 7 * 86400
    posts, comments = [], []
    for c in ROSTER:
        for k in range(3):
            pid = f"{c['id']}-p{k}"
            posted = t0 + k * 86400
            n = rnd.randint(120, 260)
            posts.append({"post_id": pid, "creator_id": c["id"], "posted_at": posted, "cta": "scrieti Echipa Mara in comentarii" if pid == "c1-p1" else "", "views": int(c["followers"] * rnd.uniform(.2, .9)),
                          "sponsored": k == 1, "product": CAMPANII.get(c["id"]) if k == 1 else None, "has_ad_label": not (c["id"] == "c5" and k == 1)})
            i = 0
            for lab, w in c["profile"].items():
                sursa = list(dict.fromkeys((pp.get(pid) or {}).get(lab) or p[lab]))
                k = min(len(sursa), max(1, round(n * w)))
                for t in rnd.sample(sursa, k):
                    comments.append({"post_id": pid, "comment_id": f"{pid}-{i}", "username": f"user{rnd.randint(1000, 99999)}",
                                     "text": t, "ts": posted + rnd.expovariate(1 / 7200), "truth": lab})
                    i += 1
    for i in range(60):
        comments.append({"post_id": "c2-p1", "comment_id": f"bot-{i}", "username": f"ro_fan{1000 + i}",
                         "text": rnd.choice(BOT_TEXTS), "ts": posts[4]["posted_at"] + 300 + i * 2, "truth": "bot"})
    varied = ["omg trebuie sa il am", "cel mai bun produs ever", "am comandat deja 2", "recomand 100%", "super calitate", "wow arata genial", "il vreau si eu", "cine mai are asta?", "perfect pentru iarna", "cumparat, nu regret"]
    for i in range(25):
        comments.append({"post_id": "c6-p1", "comment_id": f"vbot-{i}", "username": f"promo.fan{2000 + i}",
                         "text": rnd.choice(varied), "ts": posts[16]["posted_at"] + 900 + i * 15, "truth": "bot"})
    # Boți care încearcă să umfle intenția pe postarea sponsorizată a lui StyleByAna: conturi în serie, în 4 minute.
    umflate = ["unde o gasesc?? 😍", "link pls!!", "unde o gasesc??", "link pls 🔥", "vreau si eu link!!"]
    for i in range(12):
        comments.append({"post_id": "c4-p1", "comment_id": f"ibot-{i}", "username": f"ana.style.fan{3100 + i}",
                         "text": rnd.choice(umflate), "ts": posts[10]["posted_at"] + 1500 + i * 20, "truth": "bot"})
    for i in range(40):
        comments.append({"post_id": "c1-p1", "comment_id": f"mob-{i}", "username": f"user{rnd.randint(1000, 99999)}",
                         "text": MOB_TEXT + rnd.choice(["", "!!", " 💜💜", " forever"]), "ts": posts[1]["posted_at"] + 600 + i * 20, "truth": "mobilizare"})
    return posts, comments
