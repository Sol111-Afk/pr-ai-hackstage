# Plan animație (Blender): bonul și ștampila

Aliniat la regulile de animație din proiect (fără aspect 3D generat, fără neon/holograme, referință fizică filmată mai întâi).

## Scop în demo
Scurtă secvență (4–5 secunde, 24/25 fps) care introduce vizual lumea PR.AI: **bonul termic iese din imprimantă pe tejgheaua verde-cenușie, iar ștampila cade ferm pe cifra umflată**.

## Referință fizică (de filmat cu telefonul înainte de randare)
1. Un bon sau o hârtie împinsă sacadat din imprimantă / pe masă.
2. O ștampilă de cauciuc lovind foaia (impact rapid, 1–2 cadre de apăsare, mic recul la ridicare).

## Compoziție și cameră
```text
+----------------------------------------------------+
|   tejghea mată (#3A3F3A), lumină caldă stânga-sus  |
|                                                    |
|         +-------------------------------+          |
|         |  BON DE DOVADĂ                |          |
|         |  Brut: 412   [ANULAT]         |          |
|         |  Conservator: 128             |          |
|         +~~~~~~~zimți~~~~~~~+           |          |
|                                                    |
+----------------------------------------------------+
```
- **Obiectiv:** 50–85 mm, unghi ușor de sus (~30–40°), fără orbită de cameră, fără zoom digital.
- **Profunzime de câmp:** discretă, focus pe textul și ștampila de pe bon.

## Materiale și culori (din `proof.css`)
- **Tejghea:** `#3A3F3A`, rugozitate neuniformă (urme ușoare de birou/mat, fără reflexii de oglindă).
- **Hârtie termică:** `#ECEEE9`, textură subtilă de fibră, margine ușor curbată natural după ieșirea din fantă.
- **Cerneală tipărită:** `#1C1B19` ușor absorbită în fibră (nu negru perfect lucios).
- **Ștampila (`ANULAT` / `VALID`):** cauciuc mat + tuș `#C8102E` sau `#1F4FA3`, cu micro-imperfecțiuni pe marginea literelor.

## Lumină și timing
- **Lumină:** o singură lampă caldă de birou (stânga-sus) + umplere slabă din reflexia mesei; umbre reale pe hârtie.
- **Timing (aprox. 4.5s la 24 fps = 108 cadre):**
  - `0–36`: bonul avansează în pași scurți (ritm mecanic de imprimantă termică, nu alunecare lină) și se oprește (`hold` scurt 6 cadre).
  - `42–54`: ștampila coboară rapid, lovește hârtia (1–2 cadre contact ferm, foaia cedează subțire), recul scurt și se ridică.
  - `55–108`: pauză curată pe bonul ștampilat, ca să se citească ușor cifra și ștampila.
- **Sunet:** înregistrare reală (zgomot de imprimantă + bufnitură scurtă de ștampilă pe masă), fără efecte sintetice „whoosh”.
