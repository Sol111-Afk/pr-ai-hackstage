"""Generează o campanie complet fictivă de 7 zile pentru ecranul de monitorizare.

Rulare: python3 web/monitor/gen_campanie.py
Aceeași sămânță dă mereu aceleași fișiere. Nimic nu vine de pe platforme reale.
"""
import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

rnd = random.Random(2026)
OUT = Path(__file__).resolve().parent / "campanie"
START = datetime(2026, 6, 1)
HOURS = 168

# post_id, creator, platformă, ora publicării, vizualizări finale, viteza de creștere, marcaj de publicitate
POSTS = [
    ("yt1", "mara", "youtube", 9, 64000, 40, True),
    ("ig1", "ilinca", "instagram", 18, 38000, 22, True),
    ("tt1", "bas", "tiktok", 30, 92000, 18, True),
    ("ig2", "mara", "instagram", 66, 29000, 20, False),
    ("tt2", "ilinca", "tiktok", 88, 148000, 14, True),
    ("yt2", "bas", "youtube", 110, 41000, 24, True),
]

TEXTE = {
    ("intentie", "pret"): (
        ["cat e biletu", "cat costa un abonament", "ce pret au biletele", "cat costa 3 zile", "pret bilet?",
         "cat dau pe un abonament", "cat e intrarea", "stie cineva cat costa biletul"],
        ["", " ca vreau si eu", " la festival", " pt 2 persoane", " de student", " acum", " si unde platesc"]),
    ("intentie", "cumpara"): (
        ["de unde iau bilete", "d unde iau abonament", "link la bilete?", "mi am luat deja bilet", "vreau si eu bilet",
         "ne vedem acolo", "tocmai am comandat abonamentul", "unde gasesc bilete"],
        ["", " ms", " va rog", " pt sambata", " cu tot grupul", " 🙏", " anul asta"]),
    ("plangere", "transport"): (
        ["de ce nu e autobuz dupa concert", "iar stam o ora dupa taxi", "cum ajung acasa la 2 noaptea",
         "anu trecut am mers pe jos pana in oras", "puneti naibii un autobuz", "nu gasesti masina dupa ultimul artist",
         "transportul de noapte e jale"],
        ["", " serios", " ca nu vin altfel", " 😭", " va rog frumos", " si anul asta?", " pt cei din oras"]),
    ("pozitiv", "general"): (
        ["cea mai tare", "abia astept", "ce bine suna live", "te iubim mara", "unchiu bas legenda", "am plans de ras",
         "asa reclama mai zic si eu", "super clipul"],
        ["", " 🔥", " 🔥🔥", " frate", " ca de obicei", " ❤️", " anul asta"]),
    ("intrebare", "general"): (
        ["ce piesa e pe fundal", "unde e filmat", "cine mai canta sambata", "ce camera folosesti", "la ce ora incepe"],
        ["", "?", " stie cineva?", " ca nu gasesc", " pls"]),
    ("plangere", "general"): (
        ["iar reclama", "prea scump fata de anu trecut", "da da fix acum dau 400 lei", "nu mai e ce a fost"],
        ["", " 💀", " serios", " sincer"]),
    ("neutru", "general"): (
        ["first", "@ andra uite", "salut din iasi", "cine e aici in iunie", "hai noroc"],
        ["", " 😂", " lol", " :)"]),
}
GREUTATI = {
    "yt1": [5, 8, 4, 22, 9, 4, 8], "ig1": [7, 9, 4, 20, 7, 3, 7], "tt1": [26, 14, 8, 16, 6, 5, 7],
    "ig2": [5, 7, 6, 18, 5, 4, 6], "tt2": [10, 13, 48, 16, 7, 5, 8], "yt2": [5, 8, 12, 16, 7, 3, 6],
}


def ora(h):
    return (START + timedelta(hours=h)).isoformat(timespec="seconds")


def crestere(h, tau):
    return 1 - math.exp(-h / tau) if h > 0 else 0


def vizualizari(post, h):
    pid, _, _, start, total, tau, _ = post
    if h <= start:
        return 0
    v = total * crestere(h - start, tau)
    if pid == "tt1":  # al doilea val, după 60 de ore
        v += 120000 / (1 + math.exp(-(h - 96) / 4)) if h > 78 else 0
    return int(v)


def scrie(nume, antet, randuri):
    with open(OUT / nume, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(antet)
        w.writerows(randuri)


OUT.mkdir(exist_ok=True)
comentarii = []
for post in POSTS:
    pid, _, _, start, _, tau, _ = post
    for tema, n in zip(TEXTE, GREUTATI[pid]):
        baze, cozi = TEXTE[tema]
        for _ in range(n):
            h = start + min(rnd.expovariate(1 / tau), HOURS - start - 0.1)
            comentarii.append([pid, f"fan_{rnd.randrange(16**5):05x}", rnd.choice(baze) + rnd.choice(cozi),
                               ora(h), rnd.randrange(0, 30), tema[0]])

# Val coordonat: același text, 60 de conturi diferite, 25 de minute.
for i in range(60):
    comentarii.append(["tt2", f"user{rnd.randrange(10**7):07d}", "Super oferta, de unde iau bilete acum?",
                       ora(126 + rnd.random() * 0.42), 0, "intentie"])

comentarii.sort(key=lambda c: c[3])
scrie("comments.csv", ["post_id", "comment_id", "username", "text", "timestamp", "likes", "label"],
      [[c[0], f"c{i:04d}", *c[1:]] for i, c in enumerate(comentarii, 1)])

metrici = []
for post in POSTS:
    pid, _, platforma, start, *_ = post
    # Instagram se actualizează rar; celelalte, din oră în oră.
    pas = 24 if platforma == "instagram" else 1
    for h in range(0, HOURS + 1, pas):
        if h < start:
            continue
        v = vizualizari(post, h)
        nr = sum(c[0] == pid and c[3] <= ora(h) for c in comentarii)
        reach = int(v * 0.71) if platforma == "instagram" else ""
        metrici.append([pid, ora(h), v, reach, int(v * 0.052), nr, int(v * 0.006)])
scrie("metrics.csv", ["post_id", "timestamp", "views", "reach", "likes", "comments", "shares"], metrici)

final = {m[0]: m for m in metrici}
scrie("posts.csv",
      ["post_id", "creator_id", "platform", "posted_at", "views", "likes", "comments", "shares", "sponsored", "has_ad_label"],
      [[p[0], p[1], p[2], ora(p[3]), final[p[0]][2], final[p[0]][4], final[p[0]][5], final[p[0]][6], "true",
        str(p[6]).lower()] for p in POSTS])
print(f"{len(POSTS)} postări, {len(comentarii)} comentarii, {len(metrici)} măsurători")
