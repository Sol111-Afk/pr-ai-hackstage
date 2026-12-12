# PR.AI: ideea finală (Hackstage 2026, Brand Partnerships)


## Problema
Brandurile aleg creatorii, artiștii și partenerii după numărul de urmăritori. Urmăritorii nu arată însă cine chiar ascultă și cumpără. După campanie, agenția face raportul de mână, din screenshot-uri, în câteva zile, iar brandul nu poate verifica ce a primit pe banii dați.

## Soluția
PR.AI e unealta internă a agenției sau a label-ului (de exemplu WBT sau The Drop) care citește ce spun fanii reali în comentarii și folosește asta în două momente.

**1. Înainte de deal: potrivire pe brief**
- Brandul trimite un brief cu obiectivul lui: vânzări, bilete, notorietate sau lansare.
- PR.AI ordonează rosterul agenției pentru acel obiectiv. Artiștii sunt comparați doar cu artiști, creatorii doar cu creatori.
- Semnale: intenție declarată („de unde iau?”, „unde găsesc bilete?”), atașamentul fanilor și folosirea sunetului pe TikTok (din datele label-ului).
- Rezultatul e intern, fără clasament public.

**2. După campanie: Proof**
- PR.AI citește comentariile campaniei și le separă în:
  - intenție declarată, cu citate
  - întrebări fără răspuns, care devin brief pentru campania următoare
  - mobilizare de fani (verde): rafale venite după un îndemn al artistului
  - coordonat-suspect (roșu): boți, texte identice
- Arată două cifre: brut și conservator, adică fără comentariile suspecte, cu motivul pentru fiecare comentariu scos.
- Artistul vede raportul primul și poate comenta. Agenția decide dacă îl trimite brandului ca link Proof, împreună cu propunerea de reînnoire.

## Ce e diferit
- Model propriu, local, antrenat pe româna fanilor (argou, fără diacritice). Nu e un wrapper peste ChatGPT, rezistă la manipulare și datele nu pleacă nicăieri.
- Acuratețe măsurată și arătată deschis: peste 300 de comentarii etichetate de mână, cu greșelile modelului la vedere.
- Merge pe orice parteneriat: artiști, influenceri, festivaluri, evenimente, sponsori.
- Totul legal: fără scraping, doar datele pe care agenția și creatorii le au deja.

## Demo (4 minute)
1. Un brand fictiv trimite un brief și primește top 3 din roster, cu motivele.
2. Jurații scanează un QR și încearcă să „umfle” scorul unui creator scriind „de unde iau”. Ecranul arată că sistemul nu se lasă păcălit.
3. Raportul Proof cu cele două cifre, apoi link-ul trimis brandului.
4. Cronometru pe scenă: 2 zile de muncă devin 4 minute.

## Business
- Agențiile și label-urile plătesc abonament (aprox. €500–2.000 pe lună).
- Piața: influencer marketingul din România are €121M pe an. Pasul următor e Europa Centrală și de Est.

## Roadmap
Validare pe vânzări reale (coduri promo), alerte în timpul campaniei, Deal Radar, video, comunicate de presă.

**Pitch:** „Fanii reali se văd în comentarii. PR.AI îi găsește pentru agenție și o dovedește brandului.”

## Status (12 dec)
- Direcția curentă: **PR.AI Proof + potrivire internă pe brief** (descrierea de mai sus).
- Propunerea „Dorința” a fost abandonată și scoasă din repo.
- În discuție: un strat de **monitorizare** peste Proof, în stilul monitorizării media (menționări + alerte).
