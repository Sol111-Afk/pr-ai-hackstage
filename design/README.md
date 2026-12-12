# Design PR.AI: sistem vizual și reguli

Folder dedicat pentru decizii de design, referințe și schițe de ecrane, separat de codul din `server/`, `web/`, `model/` și `video/`.

## Lumea vizuală
**Dosar de agenție, bon termic, tăietură de presă și ștampilă pe tejghea.**
Nu folosim estetică generică de SaaS (carduri identice, gradient mov/neon, glassmorphism, fonturi implicite).

## Paleta (extrasă din `server/static/proof.css` și `web/monitor/monitor.css`)
| Token | Hex | Rol |
|---|---|---|
| `--tejghea` | `#3A3F3A` | Fundalul biroului / mesei pe care stau hârtiile |
| `--hartie` | `#ECEEE9` | Suprafața hârtiilor, bonurilor și tăieturilor |
| `--cerneala` | `#1C1B19` | Text principal, linii de tabel, butoane de tipar |
| `--albastru` | `#1F4FA3` | Cifre validate, ștampila `valid`, linii de grafic |
| `--rosu` | `#C8102E` | Excluderi, ștampila `anulat`, tăierea cifrei umflate |
| `--marker` | `#FFE24D` | Evidențiere selectivă de cuvinte-cheie și alerte (doar pe text/marcaje, nu pe fundaluri întregi) |

Text secundar pe hârtie: minim `#555A55` pentru lizibilitate pe proiector; `#7D827D` doar pentru linii deja tăiate sau metadate necritice.

## Tipografie (maxim 2 familii, deja locale în `server/static/fonts/`)
- **Titluri și ștampile:** `Archivo Black` (`400`), linie strânsă (`1.02–1.1`), fără decor inutil.
- **Corp, tabele, cifre și metadate:** `Plex Mono` (`400` și `600`).
- Pe toate contoarele live și tabelele cu valori financiare/procentuale se folosește `font-variant-numeric: tabular-nums` ca cifrele să nu sară pe orizontală la actualizare.

## Reguli de consecvență
1. **Un singur element memorabil per ecran:** de ex. ștampila `ANULAT` pe bonul live, cifra tăiată cu roșu pe raport, marcajul galben pe tăietura din monitorizare.
2. **O singură mișcare orchestrată per ecran:** căderea ștampilei când intră un comentariu suspect, linia roșie care taie cifra brută la încărcarea raportului, redarea pe zile în monitorizare. Respectăm `@media (prefers-reduced-motion: reduce)`.
3. **Micro-detalii tactile fără imagini grele:** margini zimțate (`conic-gradient` pe `.bon` / `.pas`), perforații de bilet pe `.cotor`, `mix-blend-mode: multiply` pe ștampile și cod QR, eventual un filtru SVG `<feTurbulence>` discret (opacitate 4–6%) pentru fibra hârtiei.
4. **Fără elemente „default”:** înainte de fiecare PR pe `web/` sau `server/static/`, screenshot pe desktop și telefon + verificare de contrast, focus la tastatură (`outline: 3px`) și lizibilitate de la 10 metri pe proiector.

## Fișiere în acest folder
- `sourcing.md` — referințe reale, ce preluăm din fiecare și termeni de căutare
- `ecrane.md` — schițe ASCII și îmbunătățiri propuse per ecran
- `blender.md` — plan vizual pentru animația cu bonul și ștampila
