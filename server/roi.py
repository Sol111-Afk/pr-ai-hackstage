"""ROI-ul campaniei, din comenzi legate de ea prin cod promo sau link UTM.

Două cifre, ca în Proof: brută (toate comenzile legate de campanie) și conservatoare
(fără cele excluse, fiecare cu motiv). Intenția din comentarii nu se transformă în bani.
ROI = (venit × marjă − cost) / cost. Folosim marja, fiindcă venitul singur ascunde costul produsului.
"""
import random
from collections import Counter

ZI = 86400
CUPOANE = {"site-cupoane"}


def motiv_excludere(o, c, vazute):
    if o["id"] in vazute:
        return "comandă numărată de două ori"
    if o["status"] in ("anulata", "returnata"):
        return "comandă anulată sau returnată"
    if not c["start"] <= o["ts"] <= c["start"] + c["zile"] * ZI:
        return "comandă din afara perioadei campaniei"
    if o.get("sursa") in CUPOANE:
        return "cod luat de pe un site de cupoane"
    return None


def legata(o, c):
    return o.get("cod") == c["cod"] or o.get("utm") == c["utm"]


def suma(comenzi, marja, cost):
    venit = sum(o["valoare"] for o in comenzi)
    return {"comenzi": len(comenzi), "venit": round(venit, 2),
            "roi": round((venit * marja - cost) / cost, 3) if cost > 0 else None,
            "venit_la_1_euro": round(venit / cost, 2) if cost > 0 else None}


def calculeaza(c, comenzi):
    if not 0 < c["marja"] <= 1:
        raise ValueError("Marja trebuie să fie între 0 și 1.")
    cost = sum(c["costuri"].values())
    ale_campaniei = [o for o in comenzi if legata(o, c)]
    bune, motive, vazute = [], Counter(), set()
    for o in ale_campaniei:
        m = motiv_excludere(o, c, vazute)
        vazute.add(o["id"])
        if m:
            motive[m] += 1
        else:
            bune.append(o)
    conservator = suma(bune, c["marja"], cost)
    lipsa = cost - conservator["venit"] * c["marja"]
    medie = conservator["venit"] * c["marja"] / len(bune) if bune else 0
    din_link = sum(o.get("utm") == c["utm"] for o in bune)
    return {
        "cost_total": cost, "costuri": c["costuri"], "marja": c["marja"],
        "brut": suma(ale_campaniei, c["marja"], cost), "conservator": conservator,
        "excluderi": [{"motiv": m, "comenzi": n} for m, n in motive.most_common()],
        "vizite": c["vizite"], "cereri": c["cereri"],
        "conversie_link": round(din_link / c["vizite"], 4) if c["vizite"] else None,
        "cost_pe_cerere": round(cost / c["cereri"], 2) if c["cereri"] else None,
        # Câte comenzi medii mai trebuie ca să acoperim costul; None dacă nu avem din ce estima.
        "comenzi_pana_la_zero": 0 if lipsa <= 0 else (int(-(-lipsa // medie)) if medie else None),
        "limite": "Vedem doar comenzile cu cod sau link. Cine a cumpărat altfel nu apare, iar unii ar fi cumpărat oricum.",
    }


def demo(start, seed=11):
    """Campanie fictivă cu comenzi simulate, pentru o postare din demo."""
    rnd = random.Random(seed)
    c = {"cod": "INDIE10", "utm": "indie-doi", "start": start, "zile": 14, "marja": .45,
         "costuri": {"onorariu": 1800, "producție": 450, "agenție": 350}, "vizite": 2140, "cereri": 96}
    comenzi = []

    def adauga(n, **extra):
        for _ in range(n):
            canal = rnd.choice([{"cod": c["cod"]}, {"utm": c["utm"]}, {"cod": c["cod"], "utm": c["utm"]}])
            comenzi.append({"id": f"cmd-{len(comenzi)}", "valoare": rnd.choice([39, 49, 49, 78, 98, 147]),
                            "status": "livrata", "ts": start + rnd.uniform(0, 13) * ZI, **canal, **extra})
    adauga(118)
    adauga(11, status="returnata")
    adauga(4, status="anulata")
    adauga(17, sursa="site-cupoane")
    adauga(5, ts=start + 20 * ZI)
    comenzi += [dict(o) for o in comenzi[:6]]
    adauga(40, cod=None, utm=None)  # comenzi fără legătură cu campania
    return c, comenzi
