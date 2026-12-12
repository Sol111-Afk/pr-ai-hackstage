import re
import unicodedata

RADACINI = [
    "pula", "pule", "pizd", "muie", "muist", "futu", "fute", "futai", "fut ", "cacat", "cur ", "curu", "coaie", "coaiel",
    "sugi", "suge pula", "bulangiu", "poponar", "labagiu", "laba", "tarfa", "curva", "curve", "zdreant", "handicapat",
    "retardat", "mortii", "dumnezeii", "jegos", "jeg ", "nesimtit", "tigan", "jidan",
    " idiot", " cretin", " imbecil", " bou ", " boule ", " dobitoc", " tampit", " prostule", " prostanac", " ratatule",
    "fuck", "shit", "bitch", "cunt", "dick", "pussy", "whore", "slut", "nigg", "fagg", "retard", "asshole",
]
LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s", "!": "i"})


def normalizeaza(text):
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch)).translate(LEET)
    t = re.sub(r"[^a-z ]", " ", t)
    t = re.sub(r"(.)\1{2,}", r"\1", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def lipite(text):
    return re.sub(r"\b(\w) (?=\w\b)", r"\1", text)


def mascat(text):
    cuvinte = re.findall(r"[a-z0-9@$!]*[*#][a-z0-9@$!*#]*", text.lower().translate(LEET))
    for w in cuvinte:
        tip = "^" + re.escape(w).replace(r"\*", "[a-z]").replace("\\#", "[a-z]").replace("#", "[a-z]") + "$"
        if any(re.match(tip, r.strip()) or re.match(tip, r.strip()[:len(w)]) for r in RADACINI):
            return True
    return False


def e_vulgar(text):
    if mascat(text):
        return True
    n = normalizeaza(text)
    variante = {n, lipite(n), " " + n.replace(" ", "") + " "}
    return any(r in v for v in variante for r in RADACINI)
