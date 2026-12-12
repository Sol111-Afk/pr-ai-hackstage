# Schema datelor (design, fără cod)

## Etichete per comentariu (o singură etichetă)
| Etichetă | Exemple |
|---|---|
| `intentie` | „de unde iau?”, „link?”, „cat costa”, „am comandat”, „unde gasesc bilete” |
| `intrebare` | întrebări care nu țin de cumpărare: „ce piesa e pe fundal?” |
| `pozitiv` | „🔥🔥”, „cea mai tare”, „te iubim” |
| `plangere` | „prea scump”, „iar reclama”, „nu mai e original” |
| `neutru` | restul |

## Steaguri pe grupuri de comentarii (se calculează în cod)
- `mobilizare`: rafală care vine după un îndemn al creatorului („scrieți X”). Contează la viral, NU la intenție.
- `coordonat_suspect`: texte aproape identice de pe conturi diferite, rafale anormale, tipare de username. Scos din cifra conservatoare, cu motivul.

## CSV comentarii
`post_id, comment_id, username, text, timestamp, likes`

## CSV postări
`post_id, creator_id, platform, posted_at, views, likes, comments, shares, sponsored, has_ad_label`

## Roster
`creator_id, nume, tip (artist|creator|eveniment), nisa, orase, varsta_audienta`
