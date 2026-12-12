# Pitch: 6 slide-uri, 3 sau 4 minute

## Slide-uri
1. **Intro.** Bonul iese din imprimantă și primește ștampila ANULAT. Pornește la prima apăsare de tastă.
2. **Atenția nu plătește chiria.** Doar propoziția, pe tot ecranul. De aici începem să vorbim.
3. **Contractele o plătesc.** Ce facem înainte, în timpul și după campanie, pe PR și pe marketing.
4. **Am vorbit cu mai mulți oameni din PR.** Costurile au crescut, iar ei nu au cifre cu care să negocieze. Fraza e folosită cu acord, fără nume.
5. **Ce prindem și ce ne scapă.** Acuratețea pe comentarii sintetice, detectorul de boți și limita lui.
6. **Cine plătește.** Agenții și case de discuri, pe abonament. Cerem o campanie încheiată, ca pilot.

## Pitch-ul

PR-ul e centrul: ascultăm ce spun oamenii. Marketingul vine din el: ce auzim devine campanie.

> **Atenția nu plătește chiria.**
>
> *(două secunde de tăcere, apoi apăsăm)*
>
> Contractele o plătesc.
>
> Un artist poate avea un milion de vizualizări și niciun contract. Între el și brand ar trebui să fie o agenție, dar agențiile bune costă mult și nu pot citi fiecare comentariu.
>
> **Noi am construit una care poate.** PR.AI: agenția de PR cu AI pentru artiști, creatori și festivaluri.
>
> **Înainte de campanie**, îți spune pe cine să alegi. Nu după câți îl urmăresc, ci după câți vor să cumpere.
>
> **În timpul ei**, ascultă. La festivalul din demo, 48 de oameni se plâng că nu au cu ce să ajungă acasă. Un om de PR vede o problemă. Un om de marketing vede o campanie. *(pauză)* **PR.AI le vede pe amândouă:** îi spune festivalului ce să anunțe, iar sponsorului, o aplicație de transport, ce reclamă îi cere publicul.
>
> **După**, arată ce a adus fiecare om, fără boți și cu dovadă.
>
> AI-ul ascultă. Omul decide. **Atenția devine contract.**
>
> Azi vedeți primul pas, pe date simulate. Mâine, fiecare artist din România poate avea o agenție în spate, nu doar cei care și-o permit.
>
> **Urmăritorii nu cumpără. Fanii cumpără. Noi îi găsim.**

## Ce arătăm
Prejurizarea are 3 minute și 2 de întrebări, la masă. Finala are 4 minute și 3 de întrebări.

| Ce spunem | Ce se vede |
|---|---|
| „Atenția nu plătește chiria.” | slide 2, doar propoziția (`/web/pitch/#2`) |
| „Contractele o plătesc.” | slide 3, apoi pagina de start |
| „Înainte de campanie” | `/birou`, apăsăm „Vânzări” și tăcem două secunde |
| „În timpul ei, ascultă” | Monitorizare, alerta cu drumul spre casă |
| „După, cu dovadă” | dovada StyleByAna, comentariile anulate cu motiv |
| „Atenția devine contract” | festivalul, Mara Vox și cei 46 de fani mobilizați |

**Doar la finală:** Ask & Buy și slide-ul „Ce prindem și ce ne scapă”.

**Codul QR** stă tipărit pe masă, pentru întrebări. Nu intră în timpul de pitch.

**Cine face ce:** unul vorbește, celălalt ține laptopul și urmărește timpul. Stabilim rolurile înainte de prima repetiție.

**Înainte să intrăm**
- [ ] serverul pornit; pagina de start, `/birou`, Monitorizarea și `/screen` deschise în file separate
- [ ] `tests/inainte_de_scena.py` rulat; la final șterge comentariile de test
- [ ] ordinea de la „Vânzări” și cifrele de mai sus verificate pe modelul final
- [ ] hotspot pregătit și un comentariu trimis de pe un telefon

**Dacă ceva nu merge**
- Pică internetul: pitch-ul merge întreg, fără codul QR.
- Pică aplicația: slide-urile, apoi video-ul de rezervă.
- Suntem în întârziere: sărim peste festival.

## Când vine cineva la noi
Începem cu o întrebare, nu cu produsul. Rosterul e deschis pe „Urmăritori”.

| Cine e | Prima întrebare |
|---|---|
| PR sau agenție | „Ultimul influencer ți-a trimis un print screen și o factură. De unde știi că a meritat?” |
| Brand | „Ai 5.000 de euro și vrei să vinzi. 910.000 de urmăritori sau 65.000?” |
| Creator | „Ai pierdut un contract fiindcă aveai prea puțini urmăritori?” |
| Jurat tehnic | „Ai un minut să ne umfli scorul. Reușești?” |

Îl lăsăm să răspundă, apoi apasă el pe „Vânzări” (sau pe „Notorietate”, dacă face campanii de imagine). Tăcem două secunde cât se schimbă ordinea. La final scanează codul QR.

Nu promitem că strângem print screen-urile sau că facem Excel și PowerPoint: azi nu facem asta.

## Întrebări grele
Răspundem în două propoziții. Detaliile doar dacă le cer.

**De ce ar plăti agenția?**
Pentru că își vinde fiecare om pe ce știe să facă: vedetele pe notorietate, micro-creatorii pe vânzări. Și are cu ce negocia când un influencer cere prea mult: costul pe comentariu cu intenție, nu o captură de ecran.

**Un comentariu nu e o vânzare.**
Corect, de aceea scriem „intenție declarată”. Vânzarea se vede din coduri promo și linkuri; calculul există deja în aplicație, pe date simulate, și are nevoie de comenzi reale.

**Cu ce sunteți diferiți de HypeAuditor și de platformele asemănătoare?**
Din câte știm, ele se uită în principal la cont și la audiență. Noi ne uităm la ce scriu oamenii sub o postare, în română, separăm fanii mobilizați de boți și scriem motivul fiecărei excluderi. Nu spunem că alții nu detectează boți: o fac.

**Cât de exact e?**
91% pe comentarii care nu au fost la antrenare, cu 94% precizie la intenția de cumpărare. Modelul local singur are 78,6%; diferența vine de la un model extern, întrebat doar la comentariile nesigure. Pe 200 de comentarii reale de pe YouTube, modelul local are 77,5%.

**De unde vin datele?**
Azi sunt sintetice și o spunem. În produs, din API-uri oficiale sau exporturi, cu acordul creatorului. Fără scraping.

**Datele pleacă undeva?**
Clasificarea începe local. Comentariile la care modelul e nesigur merg la un model extern, dacă e pusă cheia API; la test a fost cam jumătate din ele. Fără cheie, totul rămâne local, cu acuratețe mai mică.

**Și dacă vă păcălesc boții?**
Cei care copiază comentarii reale, de pe conturi cu nume normale, ne scapă. O scriem pe slide. Nu folosim cuvântul „imposibil”.

**Și dacă artistul pierde contracte din cauza voastră?**
Cifra arată la ce e bun, nu dacă e bun. Agenția decide ce trimite brandului.

**Ați vorbit cu cineva din piață?**
Da, trei discuții cu oameni din PR. Ne-au spus că primesc print screen-uri, că rapoartele iau de la 2 ore la câteva zile și că le lipsesc cifrele la negociere.

**V-a cerut cineva dovada că cifrele sunt reale?**
Nu, și o spunem: niciunul din cei trei nu ne-a zis că l-a întrebat vreun client. De aceea pornim de la negociere și de la timpul pierdut cu raportul, nu de la „clienții cer dovezi”.

**Și campaniile de imagine, unde nu se vinde nimic?**
Acolo folosim „Notorietate”: un cost estimat la 1.000 de oameni reali, după ce scoatem partea suspectă. Unul din cei trei lucrează exact așa, pe reach.

**Cum ați ajuns la 500–2.000 € pe lună?**
Este o ipoteză. O testăm cu primii clienți.

## De făcut
- [x] 2–3 discuții cu oameni din PR
- [ ] testul detectorului de boți, rulat din nou după ultimele schimbări
- [ ] repetiție cronometrată, de două ori
- [ ] video de rezervă
