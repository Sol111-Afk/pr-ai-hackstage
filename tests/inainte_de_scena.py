"""Verificare înainte de pitch: serverul pornit, codul QR cu IP-ul din rețea, ecranul mare primește comentariile live.

Rulare (cu serverul pornit): .venv/bin/python tests/inainte_de_scena.py [http://localhost:8000]
"""
import asyncio, json, re, sys, urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
ok = True


def verifica(nume, conditie, detaliu=""):
    global ok
    ok &= bool(conditie)
    print(("OK   " if conditie else "PICĂ ") + nume + (f": {detaliu}" if detaliu and not conditie else ""))


def cere(cale, corp=None):
    r = urllib.request.Request(BASE + cale, data=None if corp is None else json.dumps(corp).encode(),
                               headers={"content-type": "application/json"}, method="GET" if corp is None else "POST")
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.read()


for p in ["/", "/birou", "/festival", "/screen?post=c4-p1", "/live/c4-p1", "/web/monitor/"]:
    try:
        cere(p); verifica(f"pagina {p}", True)
    except Exception as e:
        verifica(f"pagina {p}", False, str(e))

svg = cere("/api/qr/c4-p1?host=" + BASE.replace(":", "%3A").replace("/", "%2F")).decode()
verifica("codul QR se generează", "<svg" in svg)

try:
    import websockets
except ImportError:
    websockets = None
verifica("biblioteca websockets e instalată (fără ea ecranul mare nu primește nimic)", websockets is not None,
         "rulează: uv pip install --python .venv/bin/python -r requirements.txt")


async def ecran():
    async with websockets.connect(re.sub(r"^http", "ws", BASE) + "/ws/screen") as ws:
        j = json.loads(cere("/api/join", {}))
        cere("/api/live/c4-p1", {**j, "text": "test inainte de scena: de unde iau bilet?"})
        m = json.loads(await asyncio.wait_for(ws.recv(), 30))
        return m.get("type") == "comment" and "test inainte de scena" in m.get("text", "")

if websockets:
    try:
        verifica("ecranul mare primește un comentariu live", asyncio.run(ecran()))
    except Exception as e:
        verifica("ecranul mare primește un comentariu live", False, str(e))

# Ecranul trebuie să plece de la cifrele din dovadă: ștergem comentariul de test și orice comentariu live rămas.
try:
    verifica("ecranul pornește de la zero (comentariile live șterse)", "sterse" in json.loads(cere("/api/live/c4-p1/reset", {})))
except Exception as e:
    verifica("ecranul pornește de la zero (comentariile live șterse)", False, str(e))

print("\nTotul e gata de scenă." if ok else "\nRepară ce a picat înainte de pitch.")
sys.exit(0 if ok else 1)
