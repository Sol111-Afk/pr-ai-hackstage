# Dorința: modul PR.AI pentru evenimente

Status: propunere de modul, de discutat în echipă. **Ideea principală rămâne cea din README:** PR.AI citește ce spun fanii reali, potrivește pe brief înainte de deal și dovedește rezultatul după campanie.

Dorința nu înlocuiește nimic. Aduce aceeași idee la evenimente:

| Ideea principală (README) | Ce adaugă modulul |
|---|---|
| Citește comentariile fanilor | Primește și mesaje live, prin QR |
| Potrivire pe brief | Cererile publicului ajută la alegerea artistului, influencerului sau creatorului |
| Separă fanii reali de mesajele suspecte | Aceeași verificare, arătată live |
| Proof | Adaugă câți au cerut, acceptat și primit |

## Modulul într-o frază
**PR.AI ascultă ce vor oamenii la un eveniment și îi leagă pe loc de brandul, creatorul sau omul care le poate îndeplini dorința.**

Reclama nu mai întrerupe. Reclama este dorința îndeplinită.

## Pentru cine
- **Plătește:** organizatorul evenimentului sau agenția care vinde sponsorizări
- **Îndeplinește:** brandul, singur sau împreună cu un artist, influencer, creator sau partener local
- **Cere:** omul din public

Începem cu evenimente din România: festivaluri, concerte, conferințe, târguri.

## Un singur flux, patru pași
### 1. Ascultă
Omul scanează un QR și scrie ce vrea sau ce caută. Se pot importa și comentarii din exporturi oficiale. PR.AI grupează cererile și trimite alerte, după modelul monitorizării media:

> „Transport după concert” a crescut de la 12 la 86 de voci în 10 minute.

Un cont înseamnă o voce. Mesajele repetate sau coordonate nu cresc dorința.

### 2. Leagă
| Legătură | Exemplu |
|---|---|
| om ↔ brand | 86 de oameni vor transport → aplicație de mobilitate |
| brand ↔ creator | brandul îndeplinește dorința împreună cu creatorul potrivit publicului |
| om ↔ companie | „caut job în design” → firma care angajează la eveniment |
| om ↔ om | „caut pe cineva cu care să fac un proiect” → cineva care caută același lucru |

Pentru networking, ambele persoane spun „da” înainte să afle ceva una despre alta. Primesc o culoare și un loc de întâlnire: telefoanele se aprind la fel și se găsesc în mulțime. Nu cerem telefon sau email. Legăturile om ↔ om sunt doar pentru adulți.

### 3. Reclama pe care ai cerut-o
AI-ul scrie 3 variante pornind de la cuvintele publicului, iar publicul o alege pe cea care merge mai departe. Fiecare trebuie să treacă patru întrebări:
1. Dă ceva concret, nu doar un slogan?
2. Răspunde la o cerere reală?
3. Ar fi amuzantă sau utilă și fără logo?
4. Se vede clar că este publicitate și că a fost făcută cu AI?

Exemplu, cu brand fictiv:

> **Cerere:** „după concert stăm o oră după taxi”
> **Reclamă obișnuită:** „Mergi mai inteligent cu NOD.”
> **Reclama cerută:** „86 dintre voi ați zis că urâți drumul spre casă. Și noi. Primul autobuz pleacă la 00:30, iar playlistul îl votați voi.” `#PUBLICITATE · text generat cu AI`

Brandul aprobă oferta și textul înainte să apară. AI-ul nu promite nimic ce brandul nu a confirmat.

### 4. Dovedește
Proof arată câți au cerut, câți au acceptat, câți au primit și câte legături au fost confirmate de ambele părți. Ținta se fixează înainte, ca în `pariul.md`. Numărăm acțiuni confirmate, nu afișări.

## Demo de modul
Variantă completă, de 4 minute. În prezentarea finală intră doar momentul cu QR-ul, între brief și Proof, ca în README.

1. **0:00** Jurații scanează QR-ul și scriu ce vor de la un festival fictiv.
2. **0:40** Mesajele zboară pe ecranul mare și se adună în 3–4 dorințe. Apare prima alertă.
3. **1:20** Cineva trimite 50 de mesaje. Dorința nu crește.
4. **1:45** PR.AI propune brandul și creatorul fictiv, plus 3 reclame. Sala votează.
5. **2:40** Un jurat apasă „Îndeplinește”. Telefoanele celor care au cerut se aprind.
6. **3:10** Doi oameni care caută același lucru primesc aceeași culoare și se găsesc în sală.
7. **3:35** Proof: cerut, acceptat, primit.

Rezervă: date pregătite și video, dacă pică internetul.

## Ce construim
**Obligatoriu pentru modul, după ce merge fluxul din README**
- pagina de telefon: scrie, votează, primește
- ecranul mare: dorințe grupate live, alertă, buton „Îndeplinește”
- gruparea cererilor și regula „un cont, o voce”
- potrivirea cu 5–6 branduri și 8–10 creatori fictivi
- 3 reclame generate și Proof simplu

**Doar dacă rămâne timp**
- perechile om ↔ om cu telefoane colorate
- importul de comentarii CSV
- bonusul din `pariul.md`

**Nu construim:** monitorizare TV, radio sau presă, scraping, video generat, plăți, profiluri publice.

## Ce e diferit
Există unelte separate pentru monitorizare media, networking la evenimente și activări de brand cu AI. Noi le legăm printr-un singur lucru: dorința omului. La o căutare rapidă (12 dec.) nu am găsit același flux complet, dar nu putem spune că suntem primii.

## Ce se schimbă în date
- comentariu: câmp nou `dorinta` (da/nu), separat de eticheta principală
- `dorinte`: id, text scurt, categorie, voci unice, stare
- `oferte`: dorință, brand, creator, ce se oferă, cost, stare
- `legaturi`: participant A, participant sau companie B, acord A, acord B

Categorii de pornire: transport, mâncare și apă, confort, experiență, produs, oameni și joburi.

## Replica pentru momentul cu QR
„La fiecare eveniment, mii de oameni vor ceva. Brandurile plătesc ca să le spună altceva. PR.AI le leagă. Scanați și cereți.”
