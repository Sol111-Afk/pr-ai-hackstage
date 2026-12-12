# Pariul: propunere de dezvoltare a ideii PR.AI

Status: modul opțional pentru Proof. Ideea principală rămâne cea din README.

## De ce
Există deja unelte care caută intenție de cumpărare în comentarii, detectează boți sau potrivesc artiști cu branduri. Dacă spunem doar „citim comentariile și scoatem boții”, semănăm cu ele.

Ce nu am găsit la o căutare rapidă (12 dec.) este legătura dintre cele două momente: o promisiune făcută înainte de campanie, verificată după ea și legată de bani.

## Ideea într-o frază
**Agenția pariază pe fanii artistului, iar PR.AI arată dacă a câștigat. Bonusul crește doar din reacții care trec de filtre.**

## Cum merge
1. **Brief.** Brandul spune ce vrea: vânzări, bilete, notorietate sau lansare.
2. **Pariul.** PR.AI propune top 3 din roster. Pentru artistul ales, agenția fixează o țintă, de exemplu „120 de comentarii cu intenție, cifra conservatoare”, plus o plată fixă și un bonus.
3. **Sigiliul.** Ținta, regulile de numărare și versiunea modelului se salvează cu dată și amprentă (hash). Orice modificare ulterioară se vede.
4. **Campania.** Comentariile intră și se calculează două cifre: brut și conservator. Doar cifra conservatoare mișcă bonusul.
5. **Verdictul.** Proof arată promis vs. livrat, citatele și motivul fiecărei excluderi. Artistul îl vede primul și poate contesta o excludere, iar un om decide.
6. **Revanșa.** Întrebările fără răspuns ale fanilor devin brief-ul următoarei campanii. Rezultatul pariului ajustează următoarea potrivire.

## România întâi
**Client de pornire:** echipa de branduri a unui label sau a unei agenții din România care lucrează cu artiști. Demo-ul are un artist fictiv, un brand fictiv și obiectivul „bilete” pentru un festival fictiv.

| Ce se vede în piață | Ce facem noi |
|---|---|
| Piață estimată la 121 mil. € în 2026, +8% [1] | Rămânem pe România; regiunea e doar roadmap |
| O campanie medie are peste 30 de influenceri, față de 6–8 acum câțiva ani [2] | Citim toate comentariile campaniei și scoatem doar ce trebuie verificat de om |
| Platformele locale au deja rapoarte automate [3] | Nu vindem „raport automat”, ci promisiune sigilată, verificată în comentarii |
| În studiul din 2020, aproape o treime dintre influencerii analizați pe Instagram aveau comentarii neautentice [4] | Arătăm separat brut și conservator, cu motiv. Cifra e veche și o spunem |
| ANPC a verificat 10 influenceri în 2026 și a găsit mențiuni comerciale insuficient evidențiate; dintre cei care foloseau conținut AI, 70% nu anunțau [5] | Verificăm marcajul înainte ca bonusul să fie propus spre plată |

### Româna din comentarii
Setul de date acoperă ce scriu fanii de fapt:
- fără diacritice și prescurtat: „d unde iau”, „cat e biletu”, „vreau si eu”
- intenție fără cuvântul „cumpăr”: „ne vedem acolo”, „mi am luat deja”
- ironie: „da da, fix acum dau 300 lei”
- amestec cu engleza: „need asta”, „shut up and take my money”
- regionalisme și română din Republica Moldova

### Semaforul de marcaj
Pentru fiecare postare verificăm, cu reguli în cod:
- **verde:** mențiune clară la început, de exemplu `#PUBLICITATE` sau „parteneriat plătit”
- **galben:** mențiune ascunsă la final sau neclară
- **roșu:** lipsește

La galben și roșu, bonusul rămâne „în așteptare” până verifică un om. Pentru conținutul făcut cu AI există un câmp separat, completat de creator. Este un ajutor de verificare, nu o garanție de conformitate sau consultanță juridică.

### Ce validăm azi cu oameni din agenții
1. Cât durează acum un raport și cine îl face?
2. Aveți plăți variabile pentru artiști sau creatori? Pe ce se calculează?
3. Ați accepta o țintă pe comentarii cu intenție, pe lângă vizualizări și coduri promo?
4. Ce vă cere brandul și nu puteți dovedi?

Abonamentul de 500–2.000 € pe lună din README rămâne ipoteză până la aceste răspunsuri.

### Surse
1. https://www.iqads.ro/articol/76892/studiu-influencer-marketing-romania-2026
2. https://www.zf.ro/zf-it-generation/zf-it-generation-florin-grozea-fondatorul-ceo-ul-mocapp-platforma-influencer-marketing-piata-romania-ajunge-121-mil-euro-2026-circa-sase-ori-mult-inainte-pandemie-8-peste-2025-cresterea-franeaza-23240678
3. https://www.mocapp.net/ro/platforma-influencer-marketing/
4. https://www.mediafax.ro/life-inedit/studiu-ingrijorator-aproape-jumatate-din-influencerii-din-romania-sunt-implicati-in-fraude-19760827
5. https://www.profit.ro/povesti-cu-profit/it-c/influenceri-romani-verificati-de-comisarii-anpc-70-dintre-ei-folosesc-ai-si-nu-anunta-22502699

## Momentul din demo: „Furați bonusul”
Pe ecran sunt două contoare mari: **comentarii brute** și **bonus în euro**. Jurații scanează QR-ul și încearcă să umfle bonusul. Brutul sare, bonusul rămâne aproape pe loc, iar lângă fiecare comentariu scos apare motivul.

Dacă un comentariu fals trece, îl arătăm deschis. Un singur mesaj scris credibil de un om nu poate fi deosebit sigur de unul real. Promitem că manipularea în masă e greu de făcut, nu că sistemul e imposibil de păcălit. Limita pe cont și pe rafală ține pierderea mică.

## Ce construim în plus față de planul actual
- `pariu`: obiectiv, țintă, plată fixă, bonus maxim, reguli, versiune model, dată, hash
- calculul bonusului, în cod: `bonus_maxim * min(conservator / tinta, 1)`
- contorul de bonus pe ecranul cu QR
- secțiunea „promis vs. livrat” în Proof
- semaforul de marcaj pentru fiecare postare

Nu construim plăți reale, contracte juridice sau blockchain. Un hash salvat e destul pentru demo.

## Ce tăiem dacă rămânem fără timp
1. Ajustarea automată a potrivirii
2. Contestația, care rămâne doar buton și stare
3. Propunerea de reînnoire generată, înlocuită cu lista de întrebări fără răspuns

Nu tăiem: pariul sigilat, cele două cifre, contorul de bonus.

## Riscuri și răspunsuri pentru juriu
- **„Intenția nu înseamnă vânzare.”** Corect. Este un semnal măsurabil; codurile promo se adaugă când brandul le oferă.
- **„Artistul poate pierde bani pe nedrept.”** De aceea există plată fixă, motiv la fiecare excludere și contestație.
- **„Artistul își poate pune fanii să comenteze.”** Mobilizarea se numără separat. Pariul spune dinainte dacă intră la bonus.
- **„De unde știți ținta?”** În demo e fictivă. În realitate vine din campaniile anterioare ale agenției.

## Pitch
„În România, o campanie medie are peste 30 de influenceri. Cine citește toate comentariile? Cu PR.AI, agenția pariază pe fanii adevărați și arată ce a livrat. Aveți 30 de secunde să ne furați bonusul.”
