# Schițe și îmbunătățiri pe ecrane

Toate propunerile păstrează paleta și fonturile din `server/static/proof.css` și rezolvă problemele reale de prezentare live (proiector de la 10 metri + telefoane în sală).

## 1. Ecranul cu QR (`server/static/screen.html`) — calibrat pentru proiector
**Problemă actuală:** pe un ecran 16:9, lista de comentarii împinge QR-ul și totalurile în jos, iar QR-ul de `168px` e mic din rândurile din spate ale sălii.

**Layout propus pe desktop/proiector (`>= 960px`):**
```text
+----------------------------------+----------------------------------+
| BON DE DOVADĂ (flux live)        | TOTALURI & QR (fix above-fold)   |
|----------------------------------|----------------------------------|
| Creator / Postare / Urmăritori   |  INTENȚIE DECLARATĂ              |
| - - - - - - - - - - - - - - - -  |       42                         |
| "de unde iau??"         intenție |                                  |
| "link pls"    [ANULAT]  suspect  |  Comentarii primite:        128  |
| "vreau si eu"           intenție |  Anulate (suspecte):         31  |
| ...                              |  Fani mobilizați:            14  |
|                                  |  Motiv: rafală >3 / 10s          |
|                                  |  +------------+                  |
|                                  |  |  QR 240px  |  Scanează și     |
|                                  |  |  clar      |  încearcă să     |
|                                  |  +------------+  umfli intenția  |
+----------------------------------+----------------------------------+
```
- **Pe mobil / ecran îngust:** revine la o singură coloană.
- **Tehnic:** `font-variant-numeric: tabular-nums` pe toate numerele; `quiet zone` curată în jurul QR-ului.

## 2. Ecranul de telefon (`server/static/live.html`)
**Ce merge foarte bine deja:** metafora de bilet perforat (`.cotor`), formularul simplu, mesajul clar.
**Îmbunătățiri mici cu impact mare în demo:**
1. **Feedback cu ștampilă și la respingere:** acum arată `.stampila.valid` când trece ca `intentie`, dar la comentariile prinse ca suspecte arată doar text simplu. Adăugarea `.stampila.anulat` + motivul scurt pe telefon îi confirmă imediat celui din sală că a fost prins.
2. **2–3 sugestii rapide sub textarea (opțional, 1 tap):** dacă un jurat nu vrea să tasteze mult pe telefon, poate testa rapid și cu exemple de intenție vs. spam.

## 3. Biroul agenției (`server/static/birou.html`)
- Păstrăm bonul de comandă sus + cele 3 fișe ușor înclinate (`-1.2deg`, `0`, `1deg`).
- Adăugăm `tabular-nums` pe scoruri, bugete și tarife.
- Pe secțiunea „Nu se potrivesc acum” (`#scosi`), păstrăm liniile punctate și motivul scurt în roșu (`#C8102E`), exact ca pe un refuz ștampilat.

## 4. Raportul pentru brand (`server/static/raport.html`)
- Cifra mare tăiată cu linie roșie (`verdict s::after`) + cifra albastră validată e deja elementul memorabil al ecranului.
- **Verificare contrast:** pe textele secundare tipărite pe `--hartie` (`#ECEEE9`), preferăm `#555A55` în loc de `#7D827D` pentru tot ce e text informativ sub `16px`.
- Semaforul de marcaj comercial (`există` / `lipsește`) rămâne sub formă de `.stampila`, cu `mix-blend-mode: multiply`.

## 5. Monitorizare (`web/monitor/`)
- Păstrăm benzile pe hârtie și tăieturile de presă decupate (`.taietura`) pe fundalul de tejghea (`#3A3F3A`).
- Verificăm ca toate graficele SVG să aibă etichete lizibile la rezoluție de laptop/proiector (`>= 12px`) și hover/focus clar pe steagurile de alertă.

## 6. Textură discretă de hârtie (opțional în `proof.css`)
- Un singur `<svg>` ascuns cu `<filter id="fibra-hartie">` (`feTurbulence`, `baseFrequency="0.7"`, opacitate `0.04–0.05`) aplicat printr-un pseudo-element `pointer-events: none` pe `.bon` și `.hartie`, ca să dea senzația de hârtie termică/carton fără să afecteze lizibilitatea sau performanța.
