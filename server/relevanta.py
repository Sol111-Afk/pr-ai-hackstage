"""Are mențiunea legătură cu campania? Aceleași reguli ca în web/monitor/logic.js, citite din reguli.json."""
import json, re, unicodedata


def normalizeaza(t):
    t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c)).lower()
    return re.sub(r"[\W_]+", " ", t).strip()


def citeste_reguli(cale):
    return {k: re.compile(v) for k, v in json.loads(cale.read_text(encoding="utf-8")).items()}


def relevanta(text, outlet, reguli):
    """„da”, „nu” sau „verifica”, cu motivul. Ce nu e sigur ajunge la un om, nu dispare."""
    t = normalizeaza(text)
    if reguli["nume_complet"].search(t):
        return "da", "apare numele complet"
    alt = reguli["alt_sens"].search(t)
    if alt:
        return "nu", f"aici e vorba despre „{alt.group()}”"
    if not reguli["nume_ambiguu"].search(t):
        return "verifica", "nu apare numele campaniei"
    if reguli["context"].search(f"{t} {normalizeaza(outlet)}"):
        return "da", "apar numele și un cuvânt din campanie"
    return "verifica", "numele poate avea și alt sens"
