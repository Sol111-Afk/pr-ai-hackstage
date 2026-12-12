# Detector de boți: rezultate pe 15 scenarii (seed 42)

```

scenariu                                boti prinsi   fani reali FP  verdict
----------------------------------------------------------------------------
01 text identic, burst 5 min                  25/25           0/150  PRINS
02 text identic + nume seriale                20/20           0/150  PRINS
03 parafraze (template)                       24/30           0/150  PRINS
04 doar emoji                                 30/30           0/150  PRINS
05 identic, intins pe 1h                      24/25           0/150  PRINS
06 identic, intins pe 6h                      39/40           0/150  PRINS
07 seriale cu pas 7 (>3)                      25/25           0/150  PRINS
08 seriale cu pas 1, texte diferite           25/25           0/150  PRINS
09 loturi de 6 (<MIN) x6 orar                 35/36           0/150  PRINS
10 copiaza comentarii reale                    0/30           0/150  SCAPA
11 3 valuri, user+cifre                       36/36           0/150  PRINS
12 [real] mobilizare CTA                          -           0/210  OK (mobilizare etichetata: 60)
13 [real] val viral 600 fani                      -           0/600  OK
14 [real] viral cu texte scurte                   -           0/380  OK
15 [real] giveaway @tag                           -           0/300  OK
----------------------------------------------------------------------------
Rata de prindere boti: 283/322 = 87.9%
Rata fals-pozitive (fani reali marcati suspect): 0/3140 = 0.00%
```

## Evoluție
- prima versiune: 31% boți prinși, 0,32% fani marcați greșit
- acum: 88% boți prinși, 0% fani marcați greșit

## Semnale folosite
- texte aproape identice (n-grame de caractere), pe ferestre glisante de 10 min, raportat la ritmul normal al postării
- aceeași propoziție lungă copiată de 5+ conturi, oricând
- comentarii generice (emoji, foarte scurte) în rafală, fără alte reacții în jur
- conturi create în serie (lanț de numere apropiate)
- intervale de timp prea regulate
- excepții: răspunsuri la îndemnul creatorului (mobilizare), tag-uri @prieten (giveaway)

## Limite (de spus pe scenă)
- boții care copiază comentarii reale, cu nume care par umane, nu se pot distinge din export (avem doar nume, text, oră)
- scenariile și datele sunt scrise de noi
