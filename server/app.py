import hashlib, hmac, json, math, os, re, secrets, sys, time, uuid
from collections import Counter, deque
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from starlette.concurrency import run_in_threadpool

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "model"))
sys.path.insert(0, str(ROOT / "server"))
from potrivire import PE_COST, PROFIL, potriveste
from classify import classify
import roi
from common import SONNET, text_of
import texte
import demo_data
import festival
from moderare import e_vulgar
import monitor

SECRET = os.environ.get("PRAI_SECRET", secrets.token_hex(32)).encode()
JOIN_PER_IP_PER_MIN = int(os.environ.get("JOIN_PER_IP_PER_MIN", "400"))
BURST_MIN = 8
BURST_SPAN = 600
MIN_COMMENTS = 50
MIN_INTENT = 15
INSTRUCTION = re.compile(r"ignor|instructi|system|prompt|scrie ca|spune ca|raspunde cu|assistant|<\/?\w+>", re.I)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=ROOT / "server" / "static"), name="static")

ROSTER = {c["id"]: c for c in demo_data.ROSTER}
POSTS, COMMENTS = demo_data.build()
_fp, _fc = festival.build(time.time() - 3 * 86400)
POSTS += _fp
COMMENTS += _fc
CAMPANIE = monitor.incarca()
POSTS += CAMPANIE["posts"]
COMMENTS += CAMPANIE["comments"]
POSTS = {p["post_id"]: p for p in POSTS}
CACHE = ROOT / "data" / "label_cache.json"
_cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
_todo = sorted({c["text"] for c in COMMENTS} - set(_cache))
if _todo:
    _cache.update(dict(zip(_todo, classify(_todo))))
    CACHE.write_text(json.dumps(_cache, ensure_ascii=False))
for c in COMMENTS:
    c.update(_cache[c["text"]])
classify(["incalzire"])
screens: set[WebSocket] = set()
seals: dict[str, dict] = {}
join_log: dict[str, deque] = {}


def norm(t):
    return re.sub(r"[^a-z0-9ăâîșțşţ ]", "", t.lower()).strip()


def shingles(t):
    t = re.sub(r"[\s\.,!?;:]+", " ", t.lower()).strip()
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)
    return {t[i:i + 3] for i in range(max(1, len(t) - 2))}


def strip_mentions(t):
    return re.sub(r"@\S+", "", t)


def is_generic(t):
    return len(norm(strip_mentions(t))) < 12


def near_dup_clusters(comments, thr=0.45):
    comments = [c for c in comments if not is_generic(c["text"]) and "@" not in c["text"]]
    sh = [shingles(strip_mentions(c["text"])) for c in comments]
    parent = list(range(len(comments)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(comments)):
        for j in range(i + 1, len(comments)):
            a, b = sh[i], sh[j]
            if a and b and len(a & b) / len(a | b) >= thr:
                parent[find(i)] = find(j)
    groups = {}
    for i, c in enumerate(comments):
        groups.setdefault(find(i), []).append(c)
    return [g for g in groups.values() if len(g) >= BURST_MIN]


def densest_window(g, span):
    g = sorted(g, key=lambda c: c["ts"])
    best, i = [], 0
    for j in range(len(g)):
        while g[j]["ts"] - g[i]["ts"] > span:
            i += 1
        if j - i + 1 > len(best):
            best = g[i:j + 1]
    return best


def dense_windows(g, span, min_users):
    g = sorted(g, key=lambda c: c["ts"])
    hit, i = set(), 0
    for j in range(len(g)):
        while g[j]["ts"] - g[i]["ts"] > span:
            i += 1
        w = g[i:j + 1]
        if len({c["username"] for c in w}) >= min_users:
            hit.update(id(c) for c in w)
    return [c for c in g if id(c) in hit]


def serial_chain(nums, gap=10):
    nums = sorted(set(nums))
    best, cur = [], nums[:1]
    for a, b in zip(nums, nums[1:]):
        cur = cur + [b] if b - a <= gap else [b]
        if len(cur) > len(best):
            best = cur
    return best if len(best) > len(cur) else cur


def regular_timing(g):
    ts = sorted(c["ts"] for c in g)
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    if len(gaps) < BURST_MIN - 1:
        return False
    m = sum(gaps) / len(gaps)
    sd = (sum((x - m) ** 2 for x in gaps) / len(gaps)) ** .5
    return m > 0 and sd / m < 0.25


# Comentarii care încearcă să-i dea ordine modelului; nu intră în cifre, iar motivul se vede pe ecran.
MANIPULARE = re.compile(r"ignor\w*\s+(\w+\s+){0,3}(instructiun|instructions|previous|anterio|regul)|\b(label|eticheta|confidence)\s*[=:]"
                        r"|eticheteaz|\bclassif|clasifica\w*\s+(asta|acest|ca\b|drept)|\bsystem\s*:|\bprompt\b|<\/?[a-z_]+>|esti acum (un|asistent)"
                        r"|you are now|raspunde (cu|doar)|scrie in raport|roi\s*\d+\s*x", re.I)


def fara_diacritice(t):
    import unicodedata
    return unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()


def flag_bursts(comments, cta=""):
    for c in comments:
        c["flag"], c["flag_reason"] = None, None
    if not comments:
        return comments
    for c in comments:
        if MANIPULARE.search(fara_diacritice(c["text"])):
            c["flag"], c["flag_reason"] = "suspect", "încearcă să dea instrucțiuni AI-ului, nu e o reacție la postare"
    cta_n = norm(cta)
    cta_words = [w for w in cta_n.split() if len(w) > 3]
    if cta_words:
        mob = [c for c in comments if any(w in norm(c["text"]) for w in cta_words)]
        if len({c["username"] for c in mob}) >= BURST_MIN:
            for c in mob:
                c["flag"], c["flag_reason"] = "mobilizare", f"{len({c['username'] for c in mob})} fani au răspuns la îndemnul creatorului"
    post_span = max(3600, max(c["ts"] for c in comments) - min(c["ts"] for c in comments))
    for g in near_dup_clusters([c for c in comments if not c["flag"]]):
        users = {c["username"] for c in g}
        expected = len(g) * BURST_SPAN / post_span
        hit = dense_windows(g, BURST_SPAN, max(BURST_MIN, 4 * expected))
        for c in hit:
            c["flag"], c["flag_reason"] = "suspect", f"conturi diferite, texte aproape identice în {BURST_SPAN // 60} min"
        if hit:
            continue
        if len(users) >= BURST_MIN and regular_timing(g):
            for c in g:
                c["flag"], c["flag_reason"] = "suspect", f"{len(users)} conturi, texte aproape identice la intervale regulate"
    exact = {}
    for c in comments:
        k = norm(strip_mentions(c["text"]))
        if len(k) >= 25 and not c["flag"]:
            exact.setdefault(k, []).append(c)
    for k, g in exact.items():
        users = {c["username"] for c in g}
        if len(users) >= 5:
            g = sorted(g, key=lambda c: c["ts"])
            for c in g[1:]:
                c["flag"], c["flag_reason"] = "suspect", f"aceeași propoziție lungă, copiată de {len(users)} conturi"
    # Comentariile din sală vin de pe telefoane cu token semnat și limită pe IP; când o sală întreagă
    # scrie „wow” în același minut e o reacție, nu un val de boți. Restul regulilor rămân valabile.
    generic = [c for c in comments if is_generic(c["text"]) and not c["flag"] and not c["username"].startswith("live_")]
    # Excepția nu acoperă umflarea intenției: același text scurt de cumpărare de pe 5+ telefoane în 10 min.
    live_intentie = {}
    for c in comments:
        if c["username"].startswith("live_") and not c["flag"] and c.get("label") == "intentie" and is_generic(c["text"]):
            live_intentie.setdefault(norm(strip_mentions(c["text"])), []).append(c)
    for g in live_intentie.values():
        w = densest_window(sorted(g, key=lambda c: c["ts"]), BURST_SPAN)
        if len({c["username"] for c in w}) >= 5:
            for c in w:
                c["flag"], c["flag_reason"] = "suspect", f"același text de cumpărare de pe {len(w)} telefoane în {BURST_SPAN // 60} min"
    if generic:
        base = len(generic) / len(comments)
        w = densest_window(generic, BURST_SPAN)
        lo, hi = w[0]["ts"], w[-1]["ts"]
        in_win = [c for c in comments if lo <= c["ts"] <= hi]
        frac = len(w) / max(1, len(in_win))
        if len({c["username"] for c in w}) >= BURST_MIN and frac >= 0.8 and base <= 0.5:
            for c in w:
                c["flag"], c["flag_reason"] = "suspect", f"{len(w)} comentarii generice în {BURST_SPAN // 60} min, fără alte reacții în jur"
    per_cont = {}
    for c in comments:
        if not c["flag"]:
            per_cont.setdefault(c["username"], []).append(c)
    # Un fan real poate răspunde de două ori într-o discuție. Suspect e contul care repetă același text
    # sau scrie de cel puțin 3 ori în câteva minute; primul comentariu rămâne, restul nu mai intră în cifre.
    for u, g in per_cont.items():
        g.sort(key=lambda c: c["ts"])
        vazute = set()
        for i, c in enumerate(g):
            k = norm(strip_mentions(c["text"]))
            in_fereastra = [x for x in g if abs(x["ts"] - c["ts"]) <= BURST_SPAN]
            if i and (k in vazute or len(in_fereastra) >= 3):
                c["flag"], c["flag_reason"] = "suspect", "același cont a scris de mai multe ori în câteva minute"
            vazute.add(k)
    by_prefix = {}
    for c in comments:
        m = re.match(r"^(.*?[a-z_.])(\d{3,})$", c["username"])
        if m:
            by_prefix.setdefault(m.group(1), []).append((int(m.group(2)), c))
    for prefix, items in by_prefix.items():
        chain = set(serial_chain([n for n, _ in items]))
        g = [c for n, c in items if n in chain and c["flag"] != "mobilizare"]
        if len(chain) >= BURST_MIN:
            for c in g:
                c["flag"], c["flag_reason"] = "suspect", f"{len(chain)} conturi create în serie ('{prefix}NNN')"
    return comments


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(max(0, c - h), 3), round(min(1, c + h), 3)


def stats(comments):
    raw = len(comments)
    suspect = [c for c in comments if c.get("flag") == "suspect"]
    mob = [c for c in comments if c.get("flag") == "mobilizare"]
    clean = [c for c in comments if not c.get("flag")]
    labels = Counter(c["label"] for c in clean)
    n = len(clean)
    intent = labels["intentie"]
    return {
        "raw": raw, "conservative": raw - len(suspect), "suspect": len(suspect), "mobilization": len(mob),
        "labels": dict(labels), "intent": intent, "intent_rate": round(intent / n, 3) if n else 0,
        "intent_ci": wilson(intent, n), "positive_rate": round(labels["pozitiv"] / n, 3) if n else 0,
        "enough_data": n >= MIN_COMMENTS,
        "suspect_reasons": sorted({c["flag_reason"] for c in suspect}),
        "mobilization_reasons": sorted({c["flag_reason"] for c in mob}),
    }


def post_comments(pid):
    return flag_bursts([c for c in COMMENTS if c["post_id"] == pid], POSTS[pid].get("cta", ""))


def creator_stats(cid):
    cs = []
    for pid, p in POSTS.items():
        # Campania monitorizată nu schimbă potrivirea pe brief, făcută înainte de ea.
        if p["creator_id"] == cid and not p.get("campaign") and not p.get("festival"):
            cs += post_comments(pid)
    return stats(cs)


def cost_sponsorizat(cid, s):
    """Tariful împărțit la comentariile cu intenție; None când sunt prea puține."""
    tarif = PROFIL.get(cid, {}).get("tarif")
    return round(tarif / s["intent"]) if tarif and s and s["intent"] >= MIN_INTENT else None


@app.get("/api/roster")
def roster():
    out = []
    for c in ROSTER.values():
        tarif = PROFIL.get(c["id"], {}).get("tarif")
        sp = f'{c["id"]}-p1'
        s_sp = stats(post_comments(sp)) if sp in POSTS else None
        intent = s_sp["intent"] if s_sp else 0
        views = POSTS[sp]["views"] if sp in POSTS else 0
        curat = round(views * (s_sp["conservative"] / s_sp["raw"])) if s_sp and s_sp["raw"] else views
        suficient = intent >= MIN_INTENT
        out.append({**{k: v for k, v in c.items() if k != "profile"}, "stats": creator_stats(c["id"]), "tarif": tarif,
                    "intent_sponsorizat": intent, "date_suficiente": suficient,
                    "cost_pe_intentie": cost_sponsorizat(c["id"], s_sp),
                    "public_curat": curat,
                    "cost_pe_1000_reali": round(1000 * tarif / curat, 1) if tarif and curat else None,
                    "pozitiv": s_sp["positive_rate"] if s_sp else 0, "mobilizare": s_sp["mobilization"] if s_sp else 0})
    return out


class Brief(BaseModel):
    brand: str = ""
    objective: str = "vanzari"
    type: str | None = None
    categorie: str | None = None
    buget: int | None = None
    varste: list[str] = []
    orase: list[str] = []


@app.post("/api/match")
def match(b: Brief):
    def pe_postarea_sponsorizata(cid):
        sp = f"{cid}-p1"
        s = stats(post_comments(sp) if sp in POSTS else [])
        return {**s, "cost_pe_intentie": cost_sponsorizat(cid, s)}
    # La vânzări, toate cifrele de pe card vin de pe aceeași postare sponsorizată.
    return potriveste(b.model_dump(), ROSTER.values(), pe_postarea_sponsorizata if b.objective in PE_COST else creator_stats)


MOTIVE = [("în serie", "conturi create în serie"), ("copiată", "același text lung, copiat de mai multe conturi"),
          ("intervale regulate", "texte aproape identice, la intervale regulate"), ("aproape identice", "texte aproape identice, venite în câteva minute"),
          ("generice", "val de comentarii generice"), ("telefoane", "același text de cumpărare, de pe mai multe telefoane")]


def excluderi(comments):
    """Câte comentarii am scos și de ce, pe înțelesul brandului."""
    n = Counter(next((bun for cheie, bun in MOTIVE if cheie in c["flag_reason"]), "tipar suspect")
                for c in comments if c.get("flag") == "suspect")
    return [{"motiv": m, "comentarii": k} for m, k in n.most_common()]


def proof_data(pid):
    p = POSTS[pid]
    cs = post_comments(pid)
    s = stats(cs)
    clean = [c for c in cs if not c.get("flag")]
    quotes = list(dict.fromkeys(c["text"] for c in sorted(clean, key=lambda c: -c["confidence"]) if c["label"] == "intentie" and not INSTRUCTION.search(c["text"])))[:5]
    questions = list(dict.fromkeys(c["text"] for c in clean if c["label"] == "intrebare"))[:5]
    return {"post": p, "creator": {k: v for k, v in ROSTER[p["creator_id"]].items() if k != "profile"}, "stats": s,
            "intent_quotes": quotes, "open_questions": questions,
            "intent_brut": sum(c["label"] == "intentie" for c in cs), "excluderi": excluderi(cs),
            "ad_label_ok": (not p["sponsored"]) or p["has_ad_label"]}


@app.get("/api/proof/{pid}")
def proof(pid: str):
    if pid not in POSTS:
        raise HTTPException(404)
    return proof_data(pid)


ROI_DEMO = {"c3-p1": roi.demo(POSTS["c3-p1"]["posted_at"])}


@app.get("/api/roi/{pid}")
def roi_campanie(pid: str):
    if pid not in ROI_DEMO:
        raise HTTPException(404, "Nu avem comenzi pentru postarea asta. Trebuie un cod promo sau un link UTM.")
    return {**roi.calculeaza(*ROI_DEMO[pid]), "post_id": pid, "simulat": True}


@app.post("/api/proof/{pid}/share")
def share(pid: str):
    if pid not in POSTS:
        raise HTTPException(404, "postare necunoscută")
    token = pid + "." + hmac.new(SECRET, pid.encode(), hashlib.sha256).hexdigest()[:24]
    return {"link": f"/p/{token}"}


def pid_din_token(token):
    pid, _, sig = token.rpartition(".")
    bun = hmac.new(SECRET, pid.encode(), hashlib.sha256).hexdigest()[:24]
    return pid if pid in POSTS and hmac.compare_digest(bun.encode(), sig.encode()) else None


@app.get("/p/{token}")
def pagina_brand(token: str):
    """Pagina pe care o deschide brandul. Datele vin din /api/p/{token}."""
    return FileResponse(ROOT / "server" / "static" / "raport.html", status_code=200 if pid_din_token(token) else 403)


@app.get("/api/p/{token}")
def public_proof(token: str):
    pid = pid_din_token(token)
    if not pid:
        raise HTTPException(403, "link invalid")
    bani = roi_campanie(pid) if pid in ROI_DEMO else None
    return {**proof_data(pid), "roi": bani, "verified": True, "generated_at": time.time()}


@app.post("/api/proof/{pid}/text")
def proof_text(pid: str):
    if pid not in POSTS:
        raise HTTPException(404)
    d = proof_data(pid)

    def genereaza(instructiuni, mesaj):
        import anthropic
        msg = anthropic.Anthropic().messages.create(model=SONNET, max_tokens=800, system=instructiuni,
                                                    messages=[{"role": "user", "content": mesaj}])
        return text_of(msg)
    return texte.scrie({"creator": d["creator"]["name"], "stats": d["stats"], "intent_quotes": d["intent_quotes"],
                        "open_questions": d["open_questions"], "ad_label_ok": d["ad_label_ok"]}, genereaza)


def sign(device_id):
    return hmac.new(SECRET, device_id.encode(), hashlib.sha256).hexdigest()[:32]


@app.post("/api/join")
def join(request: Request):
    ip = request.client.host if request.client else "?"
    q = join_log.setdefault(ip, deque())
    now = time.time()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= JOIN_PER_IP_PER_MIN:
        raise HTTPException(429, "prea multe conturi noi de pe aceeasi retea")
    q.append(now)
    d = uuid.uuid4().hex
    return {"device_id": d, "token": sign(d)}


class LiveComment(BaseModel):
    device_id: str
    token: str = ""
    text: str


@app.post("/api/live/{pid}/reset")
def live_reset(pid: str, request: Request):
    """Șterge comentariile venite live pe o postare, ca ecranul să plece de la cifrele din dovadă. Doar de pe laptopul care ține serverul."""
    if (request.client.host if request.client else "") not in ("127.0.0.1", "::1"):
        raise HTTPException(403, "Resetarea merge doar de pe calculatorul cu serverul.")
    inainte = len(COMMENTS)
    COMMENTS[:] = [c for c in COMMENTS if not (c["post_id"] == pid and c["username"].startswith("live_"))]
    return {"sterse": inainte - len(COMMENTS)}


@app.post("/api/live/{pid}")
async def live_comment(pid: str, c: LiveComment):
    if not hmac.compare_digest(sign(c.device_id), c.token or ""):
        raise HTTPException(403, "dispozitiv necunoscut")
    if pid not in POSTS:
        raise HTTPException(404, "postare necunoscută")
    text = c.text.strip()[:280]
    if e_vulgar(text):
        return {"ok": False, "motiv": "limbaj"}
    r = (await run_in_threadpool(classify, [text]))[0]
    cid = uuid.uuid4().hex
    COMMENTS.append({"post_id": pid, "comment_id": cid, "username": "live_" + c.device_id[:6],
                     "text": text, "ts": time.time(), "truth": None, **r})
    s = (await run_in_threadpool(proof_data, pid))["stats"]
    s["live"] = sum(1 for x in COMMENTS if x["post_id"] == pid and x["username"].startswith("live_"))
    me = next((x for x in reversed(COMMENTS) if x["comment_id"] == cid), {})
    # Un val devine vizibil abia după câteva comentarii: ecranul anulează și primele, retroactiv.
    suspecte = [x["comment_id"] for x in COMMENTS if x["post_id"] == pid and x["username"].startswith("live_") and x.get("flag") == "suspect"][-200:]
    event = {"type": "comment", "post_id": pid, "comment_id": cid, "text": text, **r, "flag": me.get("flag"),
             "motiv": me.get("flag_reason"), "suspecte": suspecte, "stats": s}
    for ws in list(screens):
        try:
            await ws.send_json(event)
        except Exception:
            screens.discard(ws)
    return {"ok": True, **r}


@app.websocket("/ws/screen")
async def ws_screen(ws: WebSocket):
    await ws.accept()
    screens.add(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        screens.discard(ws)


class Seal(BaseModel):
    target: str


@app.post("/api/seal")
def seal(s: Seal):
    salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + s.target).encode()).hexdigest()
    seals[digest] = {"target": s.target, "salt": salt, "sealed_at": time.time()}
    return {"commitment": digest, "sealed_at": seals[digest]["sealed_at"]}


@app.get("/api/reveal/{digest}")
def reveal(digest: str):
    if digest not in seals:
        raise HTTPException(404, "țintă necunoscută")
    s = seals[digest]
    return {**s, "verified": hashlib.sha256((s["salt"] + s["target"]).encode()).hexdigest() == digest}


@app.get("/live/{pid}")
def live_page(pid: str):
    return FileResponse(ROOT / "server" / "static" / "live.html")


def ip_retea():
    """IP-ul laptopului în rețeaua locală (hotspot sau Wi-Fi); nu trimite nimic pe rețea."""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


@app.get("/api/qr/{pid}")
def qr(pid: str, request: Request, host: str | None = None):
    import qrcode, qrcode.image.svg
    base = (host or str(request.base_url)).rstrip("/")
    # Dacă ecranul e deschis pe localhost, telefoanele n-ar ajunge la laptop: punem IP-ul din rețea.
    m = re.match(r"^(https?://)(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$", base)
    if m:
        base = f"{m.group(1)}{ip_retea()}{m.group(3) or ''}"
    img = qrcode.make(f"{base}/live/{pid}", image_factory=qrcode.image.svg.SvgPathImage)
    return Response(img.to_string(), media_type="image/svg+xml")


@app.get("/screen")
def screen_page():
    return FileResponse(ROOT / "server" / "static" / "screen.html")


@app.get("/api/monitor")
def monitorizare():
    return monitor.raspuns(CAMPANIE, ROSTER, post_comments)


class Moment(BaseModel):
    t: float
    decizii: dict[str, bool] = {}


@app.post("/api/monitor/rezumat")
def monitor_rezumat(m: Moment):
    """Rezumatul campaniei până la momentul t, scris doar din cifre calculate în cod."""
    import anthropic
    cifre = monitor.cifre(monitorizare(), m.t * 1000, m.decizii)
    msg = anthropic.Anthropic().messages.create(model=SONNET, max_tokens=500,
        system=monitor.INSTRUCTIUNI, messages=[{"role": "user", "content": json.dumps(cifre, ensure_ascii=False)}])
    return {"text": text_of(msg), "label": "text generat cu AI", "cifre": cifre}



@app.get("/api/proof/{pid}/comentarii")
def proof_comentarii(pid: str, n: int = 40):
    if pid not in POSTS:
        raise HTTPException(404)
    cs = sorted(post_comments(pid), key=lambda c: c["ts"])
    return [{"text": c["text"], "label": c["label"], "flag": c.get("flag"), "reason": c.get("flag_reason")} for c in cs[:n]]


@app.get("/api/festival")
def festival_api():
    """Pentru sponsorul festivalului: ce artist din line-up aduce fani reali care vor bilete sau produsul."""
    F = festival.FESTIVAL
    out = []
    for cid in festival.LINEUP:
        pid = festival.pid(cid)
        cs = post_comments(pid)
        curate = [c for c in cs if c.get("flag") != "suspect"]
        intentii = [c for c in curate if c["label"] == "intentie"]
        tipuri = Counter(festival.tipul_intentiei(c["text"]) for c in intentii)
        onorariu = F["onorariu"][cid]
        cod = festival.comenzi_simulate(cid)
        pe = lambda n: round(onorariu / n) if n >= MIN_INTENT else None
        out.append({"id": cid, "name": ROSTER[cid]["name"], "type": ROSTER[cid]["type"], "followers": ROSTER[cid]["followers"],
                    "post_id": pid, "views": POSTS[pid]["views"], "onorariu": onorariu,
                    "comentarii": len(cs), "anulate": len(cs) - len(curate),
                    "mobilizati": sum(c.get("flag") == "mobilizare" for c in cs),
                    "fani_bilete": tipuri["bilete"], "fani_produs": tipuri["produs"],
                    "cost_pe_fan_bilete": pe(tipuri["bilete"]), "cost_pe_fan_produs": pe(tipuri["produs"]),
                    "cod": cod, "cost_pe_bilet_vandut": round(onorariu / cod["bilete"]) if cod["bilete"] else None})
    return {"festival": F["nume"], "sponsor": F["sponsor"], "produs": F["produs"], "prag": MIN_INTENT, "lineup": out}


@app.get("/festival")
def festival_page():
    return FileResponse(ROOT / "server" / "static" / "festival.html")


class Incercare(BaseModel):
    text: str


incercari: dict[str, deque] = {}


@app.post("/api/incearca")
def incearca(i: Incercare, request: Request):
    """Câmpul de pe pagina de start: citește un singur comentariu, fără să-l salveze sau să-l adune la vreun scor."""
    text = i.text.strip()[:280]
    if not text:
        raise HTTPException(422, "Scrie un comentariu.")
    q = incercari.setdefault(request.client.host if request.client else "?", deque())
    now = time.time()
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= 30:
        raise HTTPException(429, "Prea multe încercări într-un minut.")
    q.append(now)
    if e_vulgar(text):
        return {"rezultat": "limbaj"}
    if MANIPULARE.search(fara_diacritice(text)):
        return {"rezultat": "instructiuni"}
    return {"rezultat": classify([text])[0]["label"]}


@app.get("/")
def acasa():
    return FileResponse(ROOT / "server" / "static" / "acasa.html")


@app.get("/birou")
def birou_page():
    return FileResponse(ROOT / "server" / "static" / "birou.html")


app.mount("/web", StaticFiles(directory=ROOT / "web", html=True), name="web")
