# Reguli pentru cod (oameni și agenți AI)

## Git
- Nimeni nu face push direct pe `main`. Fiecare lucrează pe branch-ul lui (`<utilizator>/...`) și deschide un PR către `main`.
- Orice PR îl aprobă @Sol111-Afk înainte de merge.
- Commit-uri mici, cu mesaje scurte în română care spun ce s-a schimbat.
- În commit-uri, PR-uri, cod și fișiere nu apar nume reale, emailuri personale, numele uneltelor AI folosite sau linii de tip `Co-Authored-By` / „Generated with”. Excepție: declarația uneltelor AI din `SUBMISIE.md`, cerută de regulament.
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

## Frontend: să NU arate generat de AI
Interfața trebuie să pară făcută de un designer pentru acest proiect, nu un șablon. Orice pagină trece prin regulile de mai jos înainte de PR.

**Înainte de cod:** un plan scurt (4–6 culori hex cu nume, fonturile și rolul lor, schița layout-ului în ASCII), aprobat de @Sol111-Afk. Identitatea vine din lumea proiectului (muzică, scenă, backstage, afișe de concert, brățări de festival, contracte cu branduri), nu din SaaS generic.

**Interzis (semne clasice de pagină generată):**
- gradient violet/indigo, glassmorphism, „glow” neon, gradient pe text
- fundal crem #F4F1EA cu serif mare și accent teracotă (#D97757); negru-nuanțat (#0B0B0B, #0F0F12, #111) cu un singur accent verde-acid sau violet
- totul în carduri identice, același border-radius peste tot, aceeași umbră gri sub fiecare card
- grila de 3 „features” cu iconițe, hero cu „cifră mare + etichetă mică + accent gradient”
- etichete ALL CAPS cu litere rășfirate deasupra fiecărui titlu; un singur cuvânt din titlu colorat/italic
- „A · B · C” cu puncte la mijloc, „CUVÂNT — fragment”, săgeata „→” lipită de butoane, font monospace pentru etichete mici
- numerotare 01 / 02 / 03 dacă nu e chiar o succesiune
- emoji ca iconițe, ✨, iconițe lucide puse peste tot din reflex
- animații fade-and-slide pe fiecare secțiune și hover pe fiecare card
- fonturile implicite (Inter, Roboto, Arial, system-ui) folosite doar fiindcă sunt la îndemână
- texte de marketing goale („Empower your brand”, „Unlock insights”), testimoniale și cifre inventate

**Obligatoriu:**
- fonturi alese pentru proiect, maxim două familii, scară tipografică clară; titlurile au personalitate prin tipografie, nu prin decor
- un singur element memorabil pe ecran; restul liniștit
- o singură mișcare orchestrată (de ex. când intră un comentariu live); restul doar ca răspuns la acțiuni
- structura vizuală (borduri, numere, etichete) are sens informațional, nu decorativ
- text în română simplă, din perspectiva utilizatorului; butonul spune exact ce face; erorile spun ce s-a întâmplat și ce faci
- responsive pe telefon, focus vizibil la tastatură, `prefers-reduced-motion` respectat, contrast suficient
- înainte de PR: screenshot și autocritică — ce element pare „default”? îl schimbi.

**Mai târziu:** animații făcute de mână (de ex. în Blender) pentru momentele cheie din demo.

## Animații (Blender): să NU arate generate de AI
Animațiile servesc un singur moment din demo, din lumea noastră: **bonul termic care se tipărește** și **ștampila care cade pe hârtie**. Nu facem „3D abstract”.

**Înainte de animație:** filmăm cu telefonul referința reală (o ștampilă lovind hârtie, un bon ieșind din imprimantă) și o folosim pentru timing și materiale. Planul (cadre, durată, cameră, lumină) îl aprobă @Sol111-Afk.

**Interzis (semne de 3D generat sau de începător):**
- materialul gri implicit, cubul/sfera implicite, o singură lumină implicită (sun/point) fără motiv
- fundal gol cu gradient, obiecte care plutesc în gol
- suprafețe lucioase, irizate, „holografice”, crom, sticlă, neon, bloom exagerat
- mișcare lentă și „visătoare”, slow-motion fără motiv (publicul o citește acum ca AI)
- camera care se rotește la nesfârșit în jurul obiectului; zoom digital
- aceeași curbă de easing pe tot, mișcare liniară, totul la fel de lin
- particule, sclipiri, glitch, interfețe holografice
- suprafețe perfect curate; text 3D extrudat și lucios

**Obligatoriu:**
- timing luat din referința reală: impact pe 1–2 cadre, mic recul, oprire; momente de pauză (hold)
- materiale cu imperfecțiuni: fibra hârtiei, cerneala care se întinde puțin, rugozitate variabilă, praf fin
- lumină motivată (o lampă de birou ca lumină principală + reflexie de la tejghea), umbre reale
- cameră ca un obiectiv real (50–85 mm), profunzime de câmp discretă, fără orbită
- culorile din `server/static/proof.css` (hârtie, cerneală, roșu și albastru de ștampilă, tejghea)
- scurt (3–6 s), un singur moment memorabil, 24/25 fps
- sunet real (bufnitura ștampilei, imprimanta), nu „whoosh” generic
- înainte de PR: randarea pusă lângă referința filmată; ce pare „implicit” se schimbă
