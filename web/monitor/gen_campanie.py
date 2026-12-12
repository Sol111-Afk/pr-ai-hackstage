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
    ("yt1", "c1", "youtube", 9, 64000, 40, True),
    ("ig1", "c4", "instagram", 18, 38000, 22, True),
    ("tt1", "c2", "tiktok", 30, 92000, 18, True),
    ("ig2", "c1", "instagram", 66, 29000, 20, False),
    ("tt2", "c4", "tiktok", 88, 148000, 14, True),
    ("yt2", "c2", "youtube", 110, 41000, 24, True),
    ("fb1", "c8", "facebook", 50, 33000, 30, True),
]

# sursă, publicație fictivă, ora, text, dacă are legătură cu campania (pus de mână, pentru teste)
MENTIUNI = [
    ("presa", "Gazeta de Litoral", 8, "NOD devine partenerul de transport al Festivalului Valul", "da"),
    ("presa", "Orașul Azi", 20, "Festivalul Valul anunță primii artiști și partenerii ediției", "da"),
    ("x", "@serile_de_vara", 12, "mara vox la valul, iunie e salvat", "da"),
    ("x", "@bilet_in_plus", 33, "stie cineva cat costa 3 zile la valul?", "da"),
    ("reddit", "r/festivaluri_ro", 37, "Merită Valul anul ăsta? Anul trecut a fost fain, mai puțin plecarea", "da"),
    ("podcast", "Ora de Sunet", 45, "Despre lineup-ul de la Valul și de ce revin trupele locale", "da"),
    ("radio", "Radio Mal", 56, "Concurs cu invitații la Festivalul Valul", "da"),
    ("x", "@cort_si_bocanci", 71, "clipul cu trapzilla la valul e peste tot azi", "da"),
    ("x", "@andreea_pe_drum", 92, "cum ajung acasa de la valul la 2 noaptea, intreb serios", "da"),
    ("reddit", "r/festivaluri_ro", 96, "Cum plecați de la Valul după ultimul artist? Nu găsești taxi", "da"),
    ("x", "@noaptea_tarziu", 99, "inca un an fara autobuz dupa concert", "verifica"),
    ("reddit", "r/litoral", 104, "Autobuz de noapte la festival, cine trebuie să îl pună?", "verifica"),
    ("x", "@bilet_in_plus", 107, "partenerul e o aplicatie de transport si nu avem autobuz 💀", "verifica"),
    ("presa", "Gazeta de Litoral", 112, "Fanii Festivalului Valul cer autobuz de noapte", "da"),
    ("podcast", "Coada la Bere", 118, "Povestea plecării pe jos de la festival, cu ascultători la telefon", "verifica"),
    ("radio", "Radio Mal", 121, "Ascultătorii întreabă cum ajung acasă după concerte", "verifica"),
    ("tv", "Litoral TV", 132, "Reportaj: autobuz de noapte la Festivalul Valul, cerut de public", "da"),
    ("presa", "Orașul Azi", 139, "Transport după festival: ce spun organizatorii", "verifica"),
    ("x", "@serile_de_vara", 146, "abia astept valul, ne vedem in fata", "verifica"),
    ("reddit", "r/festivaluri_ro", 155, "Vreau bilet de sâmbătă la Valul, vinde cineva?", "da"),
    # Zgomot: linkuri prinse doar fiindcă au „valul” sau „nod” în titlu.
    ("presa", "Orașul Azi", 15, "Nod rutier nou la intrarea în oraș, trafic blocat o lună", "nu"),
    ("presa", "Gazeta de Litoral", 28, "Valul de căldură ajunge pe litoral în weekend", "nu"),
    ("podcast", "Bani și Birou", 40, "Valul de concedieri, explicat pe înțelesul tuturor", "nu"),
    ("tv", "Litoral TV", 62, "Cod galben: valul de căldură ține până duminică", "nu"),
    ("x", "@filme_si_ceai", 78, "am un nod in gat dupa filmul asta", "nu"),
    ("presa", "Orașul Azi", 86, "Valul de scumpiri ajunge la biletele de tren", "nu"),
    ("reddit", "r/intrebari_ro", 115, "Cum fac un nod de cravată care să nu se desfacă?", "nu"),
    ("radio", "Radio Mal", 127, "Valul de turiști aduce cozi la case de bilete", "nu"),
    ("presa", "Gazeta de Litoral", 150, "Valul care a schimbat surful pe litoral", "verifica"),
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
        ["cea mai tare", "abia astept", "ce bine suna live", "te iubim", "trupa asta e legenda", "am plans de ras",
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
    "fb1": [8, 6, 9, 12, 8, 7, 6],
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

scrie("mentions.csv", ["mention_id", "source", "outlet", "timestamp", "text", "asteptat"],
      [[f"m{i:02d}", s, o, ora(h), t, r] for i, (s, o, h, t, r) in enumerate(sorted(MENTIUNI, key=lambda m: m[2]), 1)])

final = {m[0]: m for m in metrici}
scrie("posts.csv",
      ["post_id", "creator_id", "platform", "posted_at", "views", "likes", "comments", "shares", "sponsored", "has_ad_label"],
      [[p[0], p[1], p[2], ora(p[3]), final[p[0]][2], final[p[0]][4], final[p[0]][5], final[p[0]][6], "true",
        str(p[6]).lower()] for p in POSTS])
print(f"{len(POSTS)} postări, {len(comentarii)} comentarii, {len(metrici)} măsurători, {len(MENTIUNI)} mențiuni")
