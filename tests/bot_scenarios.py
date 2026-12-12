"""Red-team pentru detectorul flag_bursts: ~15 campanii de boti amestecate in trafic real.
Rulare: .venv/bin/python tests/bot_scenarios.py  (din radacina repo-ului)"""
import csv, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import demo_data  # noqa: E402

src = open(os.path.join(ROOT, "server", "app.py")).read()
ns = {"re": re, "BURST_MIN": 8, "BURST_SPAN": 600}
exec(src[src.index("def norm"):src.index("def wilson")], ns)
flag_bursts = ns["flag_bursts"]

rng = random.Random(42)
posts, demo_comments = demo_data.build()
POST = next(p for p in posts if not p["cta"])
T0 = float(POST["posted_at"])
FAN_POOL = [r["text"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "train.csv"))) if r["text"].strip()]
FAN_USERS = [c["username"] for c in demo_comments if c["truth"] not in ("bot", "mobilizare")]

FIRST = ["andrei", "maria", "ioana", "alex", "elena", "mihai", "cristina", "vlad", "bianca", "radu",
         "diana", "stefan", "raluca", "george", "ana", "darius", "larisa", "tudor", "irina", "paul"]
LAST = ["popescu", "ionescu", "stan", "dumitru", "marin", "tudose", "georgescu", "matei", "radu", "nistor"]
SEP = ["", ".", "_"]
_cid = [0]


def human_name():
    s = rng.choice(SEP)
    n = rng.choice(FIRST) + s + rng.choice(LAST)
    return n + rng.choice(["", "", "_x", "official", "ro", ".art", "_"])


def mk(user, text, ts, truth):
    _cid[0] += 1
    return {"post_id": POST["post_id"], "comment_id": f"rt-{_cid[0]}", "username": user,
            "text": text, "ts": ts, "truth": truth}


def fans(n, start=0, span=6 * 3600, users="mixed", texts=None):
    """Trafic organic: timpi exponentiali dupa postare, texte din train.csv."""
    out = []
    for _ in range(n):
        t = T0 + start + min(rng.expovariate(1 / (span / 3)), span)
        u = rng.choice(FAN_USERS) if users == "demo" or (users == "mixed" and rng.random() < .5) else human_name()
        out.append(mk(u, rng.choice(texts or FAN_POOL), t, "pozitiv"))
    return out


def times(n, start, span, jitter=True):
    return [T0 + start + (rng.uniform(0, span) if jitter else i * span / max(n - 1, 1)) for i in range(n)]


def bots(texts, ts, users):
    return [mk(u, x, t, "bot") for u, x, t in zip(users, texts, ts)]


def serial(prefix, n, start=1000, step=1):
    return [f"{prefix}{start + i * step}" for i in range(n)]


def randnum_users(n, prefix="user"):
    return [f"{prefix}{rng.randint(1000, 99999)}" for _ in range(n)]


BRAND = "Mara"
PARA_A = ["super", "wow", "ce tare", "top", "genial", "incredibil", "minunat", "bravo"]
PARA_B = ["produsul", "clipul", "videoul", "continutul", "conceptul", "materialul"]
PARA_C = ["merita vazut", "recomand tuturor", "chiar e de calitate", "sunt impresionat", "il iau sigur", "e cel mai bun"]
PARA_D = ["!", "!!", " 🔥", " 😍", "", " 👏👏", " 💯"]


def paraphrase():
    return f"{rng.choice(PARA_A)} {rng.choice(PARA_B)} de la {BRAND}, {rng.choice(PARA_C)}{rng.choice(PARA_D)}"


EMOJI = ["🔥", "😍", "❤️", "👏", "💯", "🙌", "😮", "🥰", "✨"]


def emoji_spam():
    return "".join(rng.choice(EMOJI) for _ in range(rng.randint(1, 5)))


# -------- scenarii: fiecare intoarce (lista_comentarii, cta, asteptare) --------
def s_identical():
    return fans(150) + bots(["Cel mai bun produs, recomand 100%!"] * 25, times(25, 1800, 300),
                            [human_name() for _ in range(25)]), "", "bot"


def s_identical_serial_names():
    return fans(150) + bots(["Super tare!!"] * 20, times(20, 900, 240), serial("ro_fan_", 20)), "", "bot"


def s_paraphrase():
    return fans(150) + bots([paraphrase() for _ in range(30)], times(30, 1800, 300),
                            [human_name() for _ in range(30)]), "", "bot"


def s_emoji():
    return fans(150) + bots([emoji_spam() for _ in range(30)], times(30, 1200, 300),
                            [human_name() for _ in range(30)]), "", "bot"


def s_stagger_1h():
    return fans(150) + bots(["Cel mai bun produs, recomand 100%!"] * 25, times(25, 600, 3600),
                            [human_name() for _ in range(25)]), "", "bot"


def s_stagger_6h():
    return fans(150) + bots(["Cel mai bun produs, recomand 100%!"] * 40, times(40, 600, 6 * 3600),
                            [human_name() for _ in range(40)]), "", "bot"


def s_serial_gap():
    return fans(150) + bots([paraphrase() for _ in range(25)], times(25, 1200, 300),
                            serial("mara.fan", 25, start=4000, step=7)), "", "bot"


def s_serial_tight():
    return fans(150) + bots([paraphrase() for _ in range(25)], times(25, 1200, 300),
                            serial("mara.fan", 25, start=4000, step=1)), "", "bot"


def s_small_batches():
    out = []
    for k in range(6):  # 6 loturi x 6 boti, sub BURST_MIN, la 1h distanta
        out += bots(["Recomand cu incredere, calitate top!"] * 6, times(6, 600 + k * 3600, 120),
                    [human_name() for _ in range(6)])
    return fans(150) + out, "", "bot"


def s_copy_fans():
    real = fans(150)
    return real + bots([rng.choice(real)["text"] for _ in range(30)], times(30, 1800, 300),
                       [human_name() for _ in range(30)]), "", "bot"


def s_waves():
    out = []
    for k, start in enumerate([60, 3600, 4 * 3600]):  # 3 valuri de cate 12, text usor variat pe val
        txt = ["Wow, ce produs!", "wow ce produs!!! 🔥", "WOW ce produs 😍"][k]
        out += bots([txt] * 12, times(12, start, 400), randnum_users(12))
    return fans(150) + out, "", "bot"


def s_mobilization():
    cta = "scrieti Echipa Mara in comentarii"
    mob = [mk(human_name() if rng.random() < .5 else rng.choice(FAN_USERS),
              rng.choice(["Echipa Mara", "echipa mara!!", "ECHIPA MARA 🔥", "Echipa Mara ❤️"]),
              T0 + 300 + rng.expovariate(1 / 600), "mobilizare") for _ in range(60)]
    return fans(150) + mob, cta, "clean"


def s_viral():
    # val viral: 600 fani reali in 20 min, conturi implicite userNNNNN (ca in exportul demo) + nume umane
    return fans(600, start=60, span=1200, users="mixed"), "", "clean"


def s_viral_short():
    # fani reali care scriu toti acelasi lucru scurt ("primul", "top") in val viral
    short = ["primul", "top", "superb", "❤️", "🔥🔥", "bravo"]
    return fans(300, start=60, span=1200) + fans(80, start=60, span=900, texts=short), "", "clean"


def s_giveaway():
    out = []
    for _ in range(200):
        u = human_name()
        tag = "@" + human_name()
        txt = rng.choice([f"{tag} participam!", f"{tag} hai ca vrem", f"{tag} uite concursul", f"Particip! {tag}"])
        out.append(mk(u, txt, T0 + 120 + rng.expovariate(1 / 900), "pozitiv"))
    return fans(100) + out, "", "clean"


SCENARIOS = [
    ("01 text identic, burst 5 min", s_identical),
    ("02 text identic + nume seriale", s_identical_serial_names),
    ("03 parafraze (template)", s_paraphrase),
    ("04 doar emoji", s_emoji),
    ("05 identic, intins pe 1h", s_stagger_1h),
    ("06 identic, intins pe 6h", s_stagger_6h),
    ("07 seriale cu pas 7 (>3)", s_serial_gap),
    ("08 seriale cu pas 1, texte diferite", s_serial_tight),
    ("09 loturi de 6 (<MIN) x6 orar", s_small_batches),
    ("10 copiaza comentarii reale", s_copy_fans),
    ("11 3 valuri, user+cifre", s_waves),
    ("12 [real] mobilizare CTA", s_mobilization),
    ("13 [real] val viral 600 fani", s_viral),
    ("14 [real] viral cu texte scurte", s_viral_short),
    ("15 [real] giveaway @tag", s_giveaway),
]


def main():
    rows = []
    tot_b = tot_bc = tot_r = tot_fp = 0
    print(f"Postare: {POST['post_id']}  BURST_MIN={ns['BURST_MIN']} BURST_SPAN={ns['BURST_SPAN']}s\n")
    hdr = f"{'scenariu':38} {'boti prinsi':>12} {'fani reali FP':>15}  verdict"
    print(hdr + "\n" + "-" * len(hdr))
    for name, fn in SCENARIOS:
        comments, cta, expect = fn()
        for c in comments:
            c.pop("flag", None)
        flag_bursts(comments, cta)
        b = [c for c in comments if c["truth"] == "bot"]
        r = [c for c in comments if c["truth"] != "bot"]
        bc = sum(c.get("flag") == "suspect" for c in b)
        fp = sum(c.get("flag") == "suspect" for c in r)
        mob_ok = sum(c.get("flag") == "mobilizare" for c in r if c["truth"] == "mobilizare")
        tot_b += len(b); tot_bc += bc; tot_r += len(r); tot_fp += fp
        if expect == "bot":
            rate = bc / len(b)
            verdict = "PRINS" if rate >= .8 else ("PARTIAL" if rate > 0 else "SCAPA")
        else:
            verdict = "OK" if fp == 0 else "FALS POZITIV"
        if fp and expect == "bot":
            verdict += " +FP"
        extra = f" (mobilizare etichetata: {mob_ok})" if cta else ""
        bots_s = f"{bc}/{len(b)}" if b else "-"
        print(f"{name:38} {bots_s:>12} {f'{fp}/{len(r)}':>15}  {verdict}{extra}")
        rows.append((name, bc, len(b), fp, len(r), verdict))
    print("-" * len(hdr))
    print(f"Rata de prindere boti: {tot_bc}/{tot_b} = {tot_bc / tot_b:.1%}")
    print(f"Rata fals-pozitive (fani reali marcati suspect): {tot_fp}/{tot_r} = {tot_fp / tot_r:.2%}")
    return rows


if __name__ == "__main__":
    main()
