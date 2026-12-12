# Sourcing de design și referințe

Referințe alese exact pe estetica de **bon termic, dosar birocratic și tăietură editorială pe tejghea**.

## 1. Referințe reale și ce luăm din fiecare

### Teenage Engineering (`teenage.engineering`)
- **De ce se potrivește:** disciplină industrială, zero colțuri rotunjite gratuite, tabele și specificații aliniate ca o fișă tehnică, contrast dur între titluri și micro-text.
- **Ce preluăm:**
  - alinierea strictă etichetă-stânga / valoare-dreapta pe `tabular-nums` (pentru `birou.html` și calculele de ROI);
  - lipsa umbrelor grele și a cardurilor „pufoase”; structura vine din linii punctate (`dashed`) și spațiere.

### MSCHF (formulare, acte și drop-uri birocratice)
- **De ce se potrivește:** tratează interfața web ca pe un act oficial, o chitanță sau un formular ștampilat, cu umor sec.
- **Ce preluăm:**
  - contrastul dintre „promisiune” și „realitate” printr-o ștampilă scurtă, tăioasă (`ANULAT`, `EXISTĂ`, `LIPSEȘTE`, `VALID`);
  - nota de sinceritate de la subsolul bonului/raportului (ce scapă detectorului, ce e simulat).

### Newspaper Club (`newspaperclub.com`) și arhive de presă
- **De ce se potrivește:** hârtie caldă de ziar, tăieturi asimetrice, evidențiere cu marker galben fluorescent pe cerneală închisă.
- **Ce preluăm:**
  - tăieturile de presă din `web/monitor/` (`.taietura` cu `clip-path` ușor neregulat și `<mark>` pe cuvântul-cheie);
  - păstrarea colajului aerisit pe două coloane, cu text ușor de scanat.

### Stripe Press (`press.stripe.com`)
- **De ce se potrivește:** claritate editorială în rapoarte serioase; cifrele și notele metodologice stau la vedere, nu ascunse în tooltip-uri decorative.
- **Ce preluăm:**
  - ierarhia din `raport.html`: verdict mare sus $\rightarrow$ defalcare exactă a excluderilor $\rightarrow$ citate din comentarii $\rightarrow$ întrebări rămase fără răspuns $\rightarrow$ limitele metodei jos.

### Bonuri termice POS (Epson / Star Micronics) și `Thermal Receipt UI`
- **De ce se potrivește:** lumea fizică a „bonului de dovadă” din demo.
- **Ce preluăm:**
  - marginea zimțată jos (`.dinti` / `.bon`), linii separatoare din cratime sau `dashed`, cod de identificare scurt la final, QR imprimat cu `mix-blend-mode: multiply` ca să pară tipărit direct pe hârtie termică;
  - textură discretă de hârtie mată, nu alb pur `#FFFFFF`.

## 2. Termeni rapizi de căutare pentru inspirație vizuală (Dribbble / Behance)
- `thermal receipt UI`
- `DailyUI 017 receipt`
- `newspaper clippings editorial web`
- `swiss grid monospace UI`
- `rubber stamp typography`
- `pos receipt branding`

## 3. Ce evităm explicit
- Orice temă „cyber / neon / purple-dark SaaS”.
- Iconițe generice puse decorativ lângă fiecare rând.
- Carduri rotunjite cu glow sau fundaluri blurate.
