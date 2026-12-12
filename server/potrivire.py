"""Potrivirea pe brief: întâi regulile care exclud, apoi scorul, mereu cu motive.

Profilurile sunt fictive. Scorul ordonează rosterul agenției; nu prezice vânzări.
"""

# Public pe vârste și orașe (cotă din urmăritori), tarif în euro pe postare, ce refuză
# și colaborările care blochează concurența (categorie: zile rămase).
PROFIL = {
    "c1": {"varste": {"13-17": .22, "18-24": .41, "25-34": .25, "35+": .12}, "orase": {"București": .31, "Cluj": .12, "Iași": .09}, "tarif": 6500, "refuza": ["pariuri"], "exclusiv": {"telefonie": 40}},
    "c2": {"varste": {"13-17": .38, "18-24": .40, "25-34": .16, "35+": .06}, "orase": {"București": .36, "Constanța": .11, "Craiova": .08}, "tarif": 11000, "refuza": [], "exclusiv": {"transport": 25}},
    "c3": {"varste": {"13-17": .06, "18-24": .37, "25-34": .42, "35+": .15}, "orase": {"Cluj": .27, "București": .25, "Timișoara": .14}, "tarif": 1800, "refuza": ["pariuri", "fast-food"], "exclusiv": {}},
    "c4": {"varste": {"13-17": .14, "18-24": .45, "25-34": .33, "35+": .08}, "orase": {"București": .39, "Iași": .10, "Brașov": .08}, "tarif": 900, "refuza": ["pariuri"], "exclusiv": {"modă": 15}},
    "c5": {"varste": {"13-17": .44, "18-24": .36, "25-34": .16, "35+": .04}, "orase": {"București": .24, "Timișoara": .10, "Cluj": .10}, "tarif": 5200, "refuza": [], "exclusiv": {"telefonie": 60}},
    "c6": {"varste": {"13-17": .05, "18-24": .22, "25-34": .41, "35+": .32}, "orase": {"București": .28, "Iași": .12, "Sibiu": .07}, "tarif": 2100, "refuza": ["pariuri"], "exclusiv": {}},
    "c7": {"varste": {"13-17": .08, "18-24": .38, "25-34": .40, "35+": .14}, "orase": {"București": .33, "Brașov": .11, "Cluj": .10}, "tarif": 1500, "refuza": ["pariuri", "fast-food", "alcool"], "exclusiv": {}},
    "c8": {"varste": {"13-17": .12, "18-24": .47, "25-34": .31, "35+": .10}, "orase": {"București": .34, "Constanța": .21, "Cluj": .08}, "tarif": 15000, "refuza": ["pariuri"], "exclusiv": {"băuturi": 200}},
}

OBIECTIVE = {
    "vanzari": lambda s, c: s["intent_ci"][0],
    "bilete": lambda s, c: s["intent_ci"][0],
    "notorietate": lambda s, c: 0.5 * min(c["followers"] / 1_000_000, 1) + 0.5 * s["positive_rate"],
    "lansare": lambda s, c: 0.6 * s["positive_rate"] + 0.4 * min(s["mobilization"] / 50, 1),
}


PE_COST = {"vanzari", "bilete"}


def numar(n, unu, multe):
    if n == 1:
        return unu
    de = "de " if n >= 20 and (n % 100 == 0 or n % 100 >= 20) else ""
    return f"{n:,}".replace(",", ".") + f" {de}{multe}"


def excluderi(brief, p):
    """De ce nu poate fi propus, indiferent de scor."""
    motive = []
    categorie = (brief.get("categorie") or "").strip().lower()
    if brief.get("buget") is not None and p["tarif"] > brief["buget"]:
        motive.append(f"Tariful de {numar(p['tarif'], 'un euro', 'euro')} depășește bugetul.")
    if categorie and categorie in p["refuza"]:
        motive.append(f"Nu acceptă campanii pentru {categorie}.")
    if categorie and p["exclusiv"].get(categorie, 0) > 0:
        motive.append(f"Are exclusivitate cu alt brand de {categorie} încă {numar(p['exclusiv'][categorie], 'o zi', 'zile')}.")
    return motive


def public_potrivit(brief, p):
    """Cota publicului cerut, între 0 și 1. Fără cerințe, publicul nu schimbă scorul."""
    varste, orase = brief.get("varste") or [], brief.get("orase") or []
    cv = sum(p["varste"].get(v, 0) for v in set(varste)) if varste else 1
    co = sum(p["orase"].get(o, 0) for o in set(orase)) if orase else 1
    return cv * co


def motive(brief, c, p, s):
    lo, hi = s["intent_ci"]
    out = [f"Între {lo:.0%} și {hi:.0%} dintre comentariile rămase după filtrare arată intenție."]
    if brief.get("objective", "vanzari") in PE_COST and "cost_pe_intentie" in s and s["cost_pe_intentie"] is None:
        out.append("Sunt prea puține comentarii cu intenție ca să calculăm un cost.")
    if brief.get("varste"):
        cota = sum(p["varste"].get(v, 0) for v in set(brief["varste"]))
        out.append(f"{cota:.0%} din public are vârsta cerută ({', '.join(brief['varste'])}).")
    if brief.get("orase"):
        cota = sum(p["orase"].get(o, 0) for o in set(brief["orase"]))
        out.append(f"{cota:.0%} din public este în {', '.join(brief['orase'])}.")
    if brief.get("buget") is not None:
        out.append(f"Costă {numar(p['tarif'], 'un euro', 'euro')} pe postare, în buget.")
    if s["suspect"]:
        out.append(f"Am scos din calcul {numar(s['suspect'], 'un comentariu suspect', 'comentarii suspecte')}.")
    if s["mobilization"]:
        out.append(f"{numar(s['mobilization'], 'Un fan a', 'fani au')} răspuns la îndemnul creatorului. Arată atașament, nu cumpărare.")
    if not s["enough_data"]:
        out.append("Sunt prea puține comentarii pentru o concluzie.")
    return out


def potriveste(brief, roster, statistici):
    """Întoarce cine poate fi propus, în ordine, și cine a fost exclus, cu motive."""
    scor = OBIECTIVE.get(brief.get("objective"), OBIECTIVE["vanzari"])
    pe_cost = brief.get("objective", "vanzari") in PE_COST
    ranking, exclusi = [], []
    for c in roster:
        if brief.get("type") and c["type"] != brief["type"]:
            continue
        p = PROFIL[c["id"]]
        baza = {"id": c["id"], "name": c["name"], "type": c["type"], "followers": c["followers"], "tarif": p["tarif"]}
        blocaje = excluderi(brief, p)
        if blocaje:
            exclusi.append({**baza, "reasons": blocaje})
            continue
        s = statistici(c["id"])
        cost = s.get("cost_pe_intentie") if pe_cost else None
        # La vânzări contează câtă intenție din publicul cerut aduce un euro, nu doar procentul.
        valoare = 1 / cost if cost else scor(s, c)
        ranking.append({**baza, "score": round(valoare * public_potrivit(brief, p), 6), "are_cost": bool(cost),
                        "reasons": motive(brief, c, p, s), "stats": s})
    ranking.sort(key=lambda x: (x["stats"]["enough_data"], x["are_cost"], x["score"]), reverse=True)
    return {"objective": brief.get("objective"), "ranking": ranking, "excluded": exclusi}
