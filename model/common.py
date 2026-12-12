import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

LABELS = ["intentie", "intrebare", "pozitiv", "plangere", "neutru"]

LABEL_GUIDE = """Etichete (alege exact una):
- intentie: comentatorul vrea sa cumpere sau sa obtina produsul ori biletul din postare: "de unde iau?", "link?", "cat costa", "am comandat", "unde gasesc bilete", "vreau si eu una", "cand vine in cluj".
- intrebare: intrebare care NU tine de cumparare: "ce piesa e pe fundal?", "unde e filmat?", "ce telefon ai?".
- pozitiv: laude, entuziasm, emoji pozitive: "🔥🔥", "cea mai tare", "te iubim", "goated".
- plangere: critica, iritare, reclamatie: "prea scump", "iar reclama", "s-a vandut", "nu mai e original".
- neutru: orice altceva: tag-uri de prieteni, glume fara legatura, "first", text fara sens.
Atentie: "de unde iau X?" este INTENTIE, nu intrebare. Ironia ("ce ieftin, doar 500 lei 💀") este PLANGERE.
Nu e intentie daca nu e vorba de produs sau bilet: "@prietena cand mergem la cafea?" e NEUTRU, "vreau sa fiu si eu in poza cu tine" e POZITIV, "vreau si eu un iubit ca tine" e POZITIV."""

HAIKU = "claude-haiku-5-5"
SONNET = "claude-sonnet-5-5"


def text_of(msg):
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
