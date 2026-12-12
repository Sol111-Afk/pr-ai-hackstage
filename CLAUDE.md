# Reguli pentru cod (oameni și agenți AI)

## Git
- Nimeni nu face push direct pe `main`. Fiecare lucrează pe branch-ul lui (`<utilizator>/...`) și deschide un PR către `main`.
- Orice PR îl aprobă @Sol111-Afk înainte de merge.
- Commit-uri mici, cu mesaje scurte în română care spun ce s-a schimbat.
- În commit-uri, PR-uri, cod și fișiere nu apar nume reale, emailuri personale, numele uneltelor AI folosite sau linii de tip `Co-Authored-By` / „Generated with”.
- Commit-urile se fac doar cu identitatea GitHub noreply.
- Fără secrete în repo: cheile API stau în `.env`, care e în `.gitignore`.

## Reguli Hackstage
- Tot codul se scrie la eveniment (12–13 dec). Înainte e voie doar cu idei, research și schițe.
- Doar date fictive sau sintetice, plus comentariile scrise de echipă. Fără date personale reale.
- Fără scraping TikTok, Instagram sau YouTube. Datele vin numai din exporturi sau API-uri oficiale.
- Conținutul generat de AI se etichetează ca atare.
- La predare declarăm bibliotecile, seturile de date și uneltele AI folosite.

## Structura
- `model/`: clasificatorul local, antrenarea și evaluarea
- `server/`: API, scoruri, link-ul Proof
- `web/`: ecranele
- `data/`: date sintetice și setul de evaluare etichetat

## Cod
- Simplu și lizibil, fără abstracții inutile.
- Cifrele se calculează în cod. LLM-ul doar etichetează sau scrie text pornind de la cifre deja calculate.
- Nu folosim formularea „imun la prompt injection”, ci „rezistent”, cu teste care o demonstrează.
