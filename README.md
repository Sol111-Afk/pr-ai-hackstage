# PR.AI: ideea finală (Hackstage 2026, Brand Partnerships)


## Problema
Brandurile aleg creatorii, artiștii și partenerii după numărul de urmăritori. Urmăritorii nu arată însă cine chiar ascultă și cumpără. După campanie, rapoartele arată cifre, dar rar spun ce a fost scos din ele și de ce, așa că brandul nu poate verifica ce a primit pe banii dați.

## Soluția
PR.AI e unealta internă a agenției sau a label-ului (de exemplu WBT sau The Drop) care citește ce spun fanii reali în comentarii și folosește asta în trei momente.

**1. Înainte de deal: potrivire pe brief**
- Brandul trimite un brief cu obiectivul lui: vânzări, bilete, notorietate sau lansare.
- PR.AI ordonează rosterul agenției pentru acel obiectiv. Artiștii sunt comparați doar cu artiști, creatorii doar cu creatori.
- Semnale: intenție declarată („de unde iau?”, „unde găsesc bilete?”) și atașamentul fanilor. Contează și bugetul, publicul, ce refuză artistul și exclusivitățile cu alte branduri.
- Rezultatul e intern, fără clasament public.

**2. În timpul campaniei: monitorizare**
- Urmărește campania pe platforme, în presă, la radio și TV, și dă alerte cu dovezile lor.
- Scoate linkurile fără legătură cu campania și spune de ce. Cele nesigure ajung la un om.

**3. După campanie: Proof**
- PR.AI citește comentariile campaniei și le separă în:
  - intenție declarată, cu citate
  - întrebări fără răspuns, care devin brief pentru campania următoare
  - mobilizare de fani (verde): rafale venite după un îndemn al artistului
  - coordonat-suspect (roșu): boți, texte identice
- Arată două cifre: brut și conservator, adică fără comentariile suspecte, cu motivul pentru fiecare comentariu scos.
- Dacă brandul dă comenzile cu cod promo sau link, calculează și ROI-ul, tot în două variante.
- Artistul vede raportul primul și poate comenta. Agenția decide dacă îl trimite brandului ca link Proof, împreună cu propunerea de reînnoire.

## Ce e diferit
- Comentariile sunt clasificate local, de un model antrenat pe comentarii sintetice în româna fanilor (argou, fără diacritice).
- Pentru textul raportului și rezumatul monitorizării trimitem unui model extern doar cifre calculate și câteva citate sau titluri. Cifrele din raport sunt verificate în cod înainte să apară.
- Detectorul de boți e rezistent, nu infailibil: pe 15 scenarii scrise de noi prinde 283 din 322 de comentarii de boți și nu marchează greșit niciunul din 3.140 de fani. Îi scapă boții care copiază comentarii reale.
- Acuratețea clasificatorului o măsurăm pe comentarii sintetice, verificate de mână de doi oameni. Cifra o publicăm după ce terminăm etichetarea.
- Merge pe orice parteneriat: artiști, influenceri, festivaluri, evenimente, sponsori.
- Totul legal: fără scraping, doar datele pe care agenția și creatorii le au deja.

## Demo (4 minute)
1. Un brand fictiv trimite un brief și primește top 3 din roster, cu motivele.
2. Jurații scanează un QR și încearcă să „umfle” scorul unui creator scriind „de unde iau”. Ecranul arată ce comentarii sunt anulate și de ce.
3. Monitorizarea: șapte zile de campanie în 30 de secunde.
4. Raportul Proof cu cele două cifre, apoi link-ul trimis brandului.

## Business
- Agențiile și label-urile plătesc abonament (ipoteză de testat: €500–2.000 pe lună).
- Piața: influencer marketingul din România are €121M pe an. Pasul următor e Europa Centrală și de Est.

## Roadmap
Date reale din exporturi și API-uri oficiale, validare pe vânzări reale, Deal Radar, video, comunicate de presă.

**Pitch:** „Fanii reali se văd în comentarii. PR.AI îi găsește pentru agenție și o dovedește brandului.”

## Pornire
Python 3.12. Pe Mac cu procesor Intel, versiunile noi de `torch` nu mai sunt disponibile; folosiți un Mac Apple Silicon sau Linux.

```
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn server.app:app --port 8000
```

Serverul are nevoie de `data/train.csv` și de `model/artifacts/`, care nu sunt în repo. Se cer echipei sau se refac, cu o cheie API, rulând pe rând `model/gen_data.py`, `model/label_data.py`, `model/gen_grele.py` (cazuri grele, fără cheie API) și `model/train.py`. Pentru modelul mai mare: `EMB=intfloat/multilingual-e5-base python model/train.py`.

În `.env`:
- `ANTHROPIC_API_KEY`, pentru textele generate. Fără ea, raportul folosește un șablon.
- `PRAI_SECRET`, un text lung și aleatoriu. Fără el, linkurile trimise brandului nu mai merg după repornire.

| Ecran | Adresă |
|---|---|
| Biroul: brief, top 3, Proof | `/birou` |
| Monitorizare | `/web/monitor/` |
| Ecranul cu QR | `/screen?post=tt2` |
| Etichetare | `/web/etichetare/` |

## Teste
```
for t in tests/test_*.py; do python3 -m unittest $t; done
node --test web/monitor/logic.test.js
```

## Ce e simulat
Artiștii, brandurile, comentariile, comenzile, cifrele de pe platforme și mențiunile din presă sunt fictive sau sintetice. Nu suntem conectați încă la nicio platformă.
