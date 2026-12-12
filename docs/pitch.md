# Pitch: 5 slide-uri și 4 minute

Pe slide-uri, ștampila roșie marchează ce lipsește. Dacă nu avem cifra, scoatem propoziția, nu inventăm.

## Slide-uri
1. **Intro.** Bonul iese din imprimantă și primește ștampila ANULAT. Pornește la prima apăsare de tastă.
2. **Fiecare om, pe punctul lui forte.** Notorietate, vânzări, lansare. Îl arătăm doar dacă nu merge aplicația sau dacă întreabă cineva.
3. **Am întrebat trei oameni din PR.** Costurile au crescut, iar ei nu au cifre cu care să negocieze. Fraza e folosită cu acord, fără nume.
4. **Ce prindem și ce ne scapă.** Acuratețea pe comentarii sintetice, detectorul de boți și limita lui.
5. **Cine plătește.** Agenții și case de discuri, pe abonament. Cerem o campanie încheiată, ca pilot.

## Scenariul de 4 minute
Patru ecrane. Monitorizarea și ROI-ul le deschidem doar dacă întreabă juriul.

| Timp | Ce spunem | Ce se vede |
|---|---|---|
| 0:00 | Nimic. Apăsăm o tastă și lăsăm ștampila să cadă. | slide 1 |
| 0:07 | „Urmăritorii nu cumpără. Fanii cumpără.” | ultimul cadru, bonul ștampilat |
| 0:12 | „Aveți un buget și vreți vânzări. 910.000 de urmăritori sau 65.000? Mâna sus pentru primul.” | `/birou`, rosterul după urmăritori |
| 0:30 | „Așa se vinde azi. Acum întrebăm cât costă un comentariu de la cineva care vrea să cumpere.” | apăsăm „Vânzări”, ordinea se schimbă |
| 0:50 | „Vedeta nu e o alegere proastă. E bună la altceva.” | apăsăm „Notorietate” |
| 1:05 | „Vine un brand. Căutăm și deschidem dovada.” | top 3, apoi bonul se tipărește |
| 1:35 | „Ce e tăiat nu intră în cifre, și scrie de ce.” | comentariile suspecte, apoi costul |
| 1:50 | „Acum e rândul vostru. Aveți un minut să ne păcăliți.” | `/screen`, codul QR |
| 2:50 | „Asta a fost real, asta am anulat.” | bonul de pe ecranul mare |
| 3:00 | „O specialistă în PR ne-a zis azi: nu avem cum să combatem fără cifre. Noi îi dăm cifra.” | slide 3 |
| 3:15 | „Uitați și ce ne scapă.” | slide 4 |
| 3:35 | „Plătește agenția, pe abonament. Dați-ne o campanie încheiată și comparăm raportul nostru cu al vostru.” | slide 5 |
| 3:55 | „Urmăritorii nu cumpără. Fanii cumpără.” | slide 5 |

**Cine face ce:** unul vorbește, celălalt ține laptopul și urmărește timpul. Stabilim rolurile înainte de prima repetiție.

**Înainte să intrăm**
- [ ] serverul pornit, `/birou` și `/screen` deschise în două ferestre
- [ ] un comentariu trimis de pe un telefon, pe rețeaua din sală
- [ ] hotspot pregătit
- [ ] volumul verificat pe boxele din sală
- [ ] ordinea din roster verificată: exemplul de la 0:12 merge doar dacă Indie Doi iese peste Trapzilla la vânzări

**Dacă ceva nu merge**
- Nu scanează nimeni: trimitem noi două comentarii de pe telefoanele noastre.
- Pică internetul: sărim peste QR și rămânem pe bonul din `/birou`.
- Pică aplicația: slide 2, apoi video-ul de rezervă.
- Am depășit 3:00 la QR: sărim peste slide 3.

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
90% pe 318 comentarii sintetice care nu au fost la antrenare, cu interval între 86% și 93%. Modelul local singur are 73%; diferența vine de la un model extern, întrebat doar la comentariile nesigure. Pe comentarii din campanii reale nu am măsurat încă.

**De unde vin datele?**
Azi sunt sintetice și o spunem. În produs, din API-uri oficiale sau exporturi, cu acordul creatorului. Fără scraping.

**Datele pleacă undeva?**
Clasificarea începe local. Comentariile la care modelul e nesigur merg la un model extern, dacă e pusă cheia API; la test a fost cam jumătate din ele. Fără cheie, totul rămâne local, cu acuratețe mai mică.

**Și dacă vă păcălesc boții?**
Cei care copiază comentarii reale, de pe conturi cu nume normale, ne scapă. O scriem pe slide. Nu folosim cuvântul „imposibil”.

**Și dacă artistul pierde contracte din cauza voastră?**
Cifra arată la ce e bun, nu dacă e bun. Agenția decide ce trimite brandului.

**Ați vorbit cu cineva din piață?**
Da, cu trei oameni din PR. Ne-au spus că primesc print screen-uri, că rapoartele iau de la 2 ore la câteva zile și că le lipsesc cifrele la negociere.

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
