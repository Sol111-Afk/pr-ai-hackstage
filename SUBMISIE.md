# PR.AI: predare Hackstage 2026 (Brand Partnerships)

> Ciornă. Se completează la final cu linkurile și se verifică împreună.

## Ce este
Unealta internă a unei agenții sau a unui label care își vinde creatorii și artiștii către branduri. PR.AI citește comentariile reale de sub postări, scoate boții și arată pe ce e bun fiecare creator: vedetele pe notorietate, micro-creatorii pe vânzări. După campanie, îi dovedește brandului ce a primit pe bani.

## Linkuri
- Repo: https://github.com/Sol111-Afk/pr-ai-hackstage (public)
- Demo video: _de adăugat_
- Prezentare: `web/pitch/`

## Cum se pornește
```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env   # ANTHROPIC_API_KEY=...
.venv/bin/uvicorn server.app:app --host 0.0.0.0 --port 8000
```
Ecrane: `/birou` (agenția), `/screen` (ecranul mare cu QR), `/live/{postare}` (telefon), `/web/monitor/` (monitorizare), `/p/{token}` (raportul pentru brand).

## Ce e real și ce e simulat
- **Real, funcționează live:** clasificatorul de comentarii, detectorul de boți și de fani mobilizați, potrivirea pe obiectiv, bonul Proof, comentariile live de pe telefon, filtrul de limbaj, linkul semnat pentru brand.
- **Simulat, spus deschis:** creatorii, brandurile, postările și comentariile demo sunt fictive (sintetice). ROI-ul pe coduri promo și mențiunile din presă/radio/TV din monitorizare sunt simulate. Nu există conexiune la platforme.
- **Fără scraping.** În producție datele ar veni prin API-uri oficiale sau exporturi, cu acordul creatorilor.

## Cifre măsurate
- Clasificator pe **318 comentarii scrise și etichetate de mână de echipă** (nevăzute la antrenare): **90% acuratețe** (interval 95%: 86–93%), precizie la intenție de cumpărare 92% (84–96%). Doar modelul local: 73% (67–77%). Detalii: `model/evaluate.py`, issue #1.
- Detector de boți pe 15 scenarii scrise de echipă: **286 din 322 boți prinși (89%)**, **4 din 3.140 fani reali marcați greșit (0,13%)** (`tests/bot_scenarios.py`, rezultate în `tests/bot_scenarios_RESULTS.md`). Limită: boții care copiază comentarii reale cu nume umane nu se pot distinge din export.
- Teste de atac: 29/29 blocate (`tests/attacks_proof.py`).

## Date folosite
- ~3.000 de comentarii sintetice în română pentru antrenare, generate și etichetate cu un LLM (`model/gen_data.py`, `model/label_data.py`).
- 323 de comentarii sintetice etichetate de mână de echipă, pentru evaluare (`data/eval_manual.csv`).
- Comentarii demo sintetice pe produsul fiecărei campanii (`server/demo/comentarii.json`).
- Nicio dată personală reală.

## Biblioteci și modele
FastAPI, Uvicorn, scikit-learn, sentence-transformers cu `intfloat/multilingual-e5-base`, NumPy, joblib, qrcode, python-dotenv, SDK-ul Anthropic. Pentru încercarea de fine-tuning (respinsă pe cifre): PyTorch, Transformers, `dumitrescustefan/bert-base-romanian-cased-v1`. Fonturi: Inter, Archivo Black, IBM Plex Mono, Schibsted Grotesk (OFL). Animația de intro și ștampilele: Blender, cu scripturile din `video/blender/`.

## Unelte AI folosite (declarație cerută de regulament, Art. 5.2)
- **Claude Haiku:** generarea și etichetarea datelor sintetice; verificarea etichetelor nesigure în aplicație (sub 60% încredere la modelul local).
- **Claude Sonnet:** textul raportului pentru brand, scris doar din cifre calculate în cod, etichetat în interfață ca „text generat cu AI”.
- **Claude Opus 5.5 (prin Claude Code):** asistent de programare, folosit la scrierea unei părți din cod, a testelor, a documentației și la montajul video-ului. Codul a fost revizuit prin pull request-uri.
- **GPT-6.3 Astra, GPT Sol 6.1:** design, texte și research.
- **Gemini 4 Argon, Gemini 4 Hydrogen, Gemini 4 Neon:** design, texte și research.
- **Chatterbox (model open-source de voce):** vocea video-ului de prezentare este vocea unui membru al echipei, clonată cu AI; e etichetată „AI VOICE” în video.
- Conținutul generat de AI din aplicație e etichetat ca atare.

## Sunete (licențe)
- „Rubber seal dabbed on ink pad”, Subhashish Panigrahi, CC BY 3.0, Wikimedia Commons.
- „Atm printer prints statement of account”, stephan, domeniu public, Wikimedia Commons.
- „Book, Paper, Pages, assorted”, stephan, domeniu public, Wikimedia Commons.
Detalii și linkuri: `video/blender/sunet/CREDITE.md`.

## Echipa
Două persoane: tehnic/securitate și PR.
