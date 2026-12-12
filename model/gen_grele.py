"""Exemple sintetice de antrenare pentru cazurile pe care modelul le încurcă (preț criticat / preț cerut, dorințe fără
legătură, întrebări fără cumpărare). Scrie data/train_grele.csv; nu folosește comentarii din demo sau din setul de evaluare.
Rulare: python model/gen_grele.py"""
import csv, random
from common import ROOT

PRODUSE = ["geaca", "parfumul", "castile", "telefonul", "crema", "hanoracul", "adidasii", "ceasul", "rucsacul", "bautura", "meniul", "abonamentul", "biletul", "rochia", "tricoul", "pudra", "tastatura", "rujul"]
ORASE = ["iasi", "timisoara", "constanta", "craiova", "oradea", "brasov", "sibiu", "galati"]
PRIETENI = ["andra", "mihai", "vlad", "ioana", "alex", "bianca"]
SUME = ["15", "30", "60", "120", "200", "350", "500", "900"]
COADA = ["", "", "", "", " pls", " va rog", " ms", " serios", " frate", " lol", " 😅", "??", "!!"]

TIPARE = {
"intentie": """de unde pot comanda {p}
unde se gaseste {p} in {o}
cat costa {p}
cat e {p} acum
ce pret are {p} la voi
pret {p}?
pret?
link la {p}
pune si tu link
da link
trimite-mi linkul in privat
mai e pe stoc {p}
mai aveti {p} pe negru
aveti marimea m la {p}
ce marimi mai sunt disponibile
livrati si in {o}
cat e transportul pana in {o}
se poate plati ramburs
pot plati in rate
tocmai am comandat {p}
mi-am comandat si eu {p} aseara
am dat comanda azi dimineata
mi-am luat {p} saptamana trecuta si mai iau unul
vreau si eu {p}
il vreau, unde il gasesc
o vreau neaparat, de unde o iau
il iau la salariu sigur
imi iau {p} luna asta
gata, m-ai convins, comand
m-ai convins, il cumpar
mai e valabil codul de reducere
merge codul si la {p}
cum folosesc codul la comanda
cand intra iar in stoc {p}
cand se pun biletele in vanzare
mai sunt bilete la {o}
de unde luam bilete pt sambata
cat e biletul la intrare
vreau 2 bilete, unde platesc
mergem si noi, unde rezerv
exista magazin si in {o}
se gaseste si in farmacii
se poate comanda din moldova
cum fac comanda de pe telefon
rezervati-mi si mie unul
pun deoparte bani pt {p}
asta imi trebuie, cat e
am comandat, in cat timp ajunge
comanda mea cand se livreaza, abia astept
am platit deja, primesc mail de confirmare?
cand ajunge {p}, am comandat luni
aveti si varianta mai mica de cumparat
vine si la noi in {o}? vin sigur
unde ma inscriu
vreau sa incerc si eu {p}, de unde
cat tine oferta, vreau sa apuc
pana cand e reducerea la {p}
fac cadou {p}, aveti ambalaj
cat costa doua bucati
iau si eu unul daca mai sunt""",
"intrebare": """ce melodie e pe fundal
cum se numeste piesa
unde ati filmat asta
unde e locul asta
e filmat afara sau in casa
ce camera folosesti la filmare
cu ce telefon filmezi
cu ce program editezi
cat ti-a luat sa editezi
cati ani ai
de unde esti de fel
ce inaltime ai
cum il cheama pe catel
cine e tipul din spate
cine a regizat clipul
ce filtru ai pus
ce tunsoare e asta
cum iti faci parul asa
cand scoti piesa noua
cand apare episodul urmator
mai faci live diseara
la ce ora e live-ul
cine canta partea a doua
e adevarat ca te muti in {o}
de ce ai sters clipul vechi
ce faci cu restul pozelor
asta e vocea ta reala
cum ai invatat sa dansezi
cate ore dormi
ce mananci dimineata
la ce sala mergi
ce joc e in fundal
ce scaun e ala din spate
fundalul e real sau ecran verde
decorul e facut de tine
cine ti-a facut machiajul
de cand colaborezi cu ei
cat a durat filmarea
ai mai fost in {o}
poti face un tutorial de montaj
raspunzi si la mesaje
ce inseamna cuvantul ala de la final
cine e fata din clip
masina din clip e a ta
asta e {o} sau alt oras
de ce e poza alb negru
ce lumina folosesti
cum se joaca nivelul asta
cati oameni sunt in echipa
ce ai studiat la facultate""",
"pozitiv": """ce frumos arati
esti cea mai buna
esti genial
imi place maxim
super tare clipul
ce voce ai
m-ai facut sa zambesc azi
cel mai bun cont de aici
te urmaresc de ani de zile si nu dezamagesti
bravo, se vede munca
felicitari pentru colaborare
ce bine iti sta
arati superb in clip
piesa asta e pe repeat
nu ma satur de piesa
asta da reclama, bine facuta
prima reclama la care nu dau skip
ador cum vorbesti
esti o inspiratie
jos palaria
ai talent
ce editare buna
🔥🔥🔥
😍😍
❤️❤️❤️
👏👏👏
mor de ras, esti prea tare
rad de 10 minute
nu ma enerveaza deloc reclama asta
chiar buna reclama
goated
slay
w clip
trupa voastra e preferata mea
ce concert ati facut, inca am pielea de gaina
v-am vazut in {o}, ati rupt
cel mai bun lucru de pe feed azi
mereu cu vibe bun
am {p} de un an si e excelent
{p} chiar e bun, il am si eu
calitate top la {p}, recomand
mi-a venit {p} si e superb
merita toti banii {p}
sunt foarte multumita de {p}
ce dragut esti
pupici din {o}
asteptam de mult clipul asta, perfect
regina
legenda
ma bucur mult pentru tine""",
"plangere": """prea scump {p}
{s} lei pe asa ceva, nu multumesc
{s} lei? sunteti nebuni
cu {s} lei imi iau mancare o saptamana
la {s} lei mai bine stau fara
pt banii astia mai bine imi iau altceva
mai bine beau apa decat sa dau {s} lei
de banii astia prefer o cafea buna
ambalajul e mult prea mic pt cat costa
portia e mica si pretul mare
cantitate mica, pret mare
pretul e o gluma
ce preturi aveti, ireal
ce ieftin, doar {s} lei 💀
da sigur, {s} lei, imediat 🙄
cine da {s} lei pe {p}
nu merita {p}
nu merita banii
am luat {p} si s-a stricat in doua zile
mi-a venit {p} rupt
nu mi-a mai ajuns comanda nici acum
am comandat acum o luna si nu a venit nimic
astept de doua saptamani coletul si nu raspunde nimeni
unde e comanda mea, am platit si tac
vreau banii inapoi
am cerut retur si ma ignora
nu raspunde nimeni la telefon
{p} nu face nimic, bani aruncati
teapa
iar reclama
alta reclama, unfollow
numai reclame de la tine
te-ai vandut pe bani
inainte faceai continut, acum doar reclame
nici tu nu folosesti {p}
se vede ca citesti textul
cat te-au platit sa zici asta
nu te mai cred
m-ai dezamagit
ce clip slab
nu mai esti ce erai
sunetul e oribil
piesa asta e slaba
organizare jalnica anul trecut
am stat doua ore la coada
iar nu se aude nimic la concert
mi-a facut alergie {p}
miroase urat {p}
marimile sunt gresite, nu ma incape
site-ul nu merge deloc
codul nu functioneaza, bataie de joc
ati marit preturile iar
anul trecut era la jumatate
calitate proasta pt {s} lei""",
"neutru": """first
primul
@{f}
@{f} uite
@{f} vezi asta
{f} asta esti tu
salut din {o}
noroc tuturor
buna dimineata
cine mai e treaz la ora asta
cine se uita in decembrie
am ajuns aici din greseala
ma uit in timp ce mananc
mi-e foame
mi-e somn
vreau acasa
vreau vacanta
vreau o ciorba acum
as manca un burger
mor dupa o shaorma acum 🌯
eu vreau doar sa dorm
eu vreau doar sa fie vineri
vreau zapada
maine am examen
am tema la mate
azi ploua in {o}
la noi ninge
pisica mea face la fel
bunica mea zice la fel
si eu am un frate
asdfgh
...
ok
hmm
😂
💀
👀
😶
algoritmul m-a adus aici
pov: esti la ora de istorie
bateria mea are 2 la suta
trece autobuzul si eu scriu aici
hai steaua
cine stie cunoaste
nu am inteles nimic dar ok
revin maine
semn ca am fost aici
lasati un like daca cititi asta
al 37-lea comentariu
ma duc sa imi fac un ceai""",
}

if __name__ == "__main__":
    rnd = random.Random(7)
    randuri = {}
    for eticheta, texte in TIPARE.items():
        for tipar in texte.split("\n"):
            for _ in range(8 if "{" in tipar else 4):
                t = tipar.format(p=rnd.choice(PRODUSE), o=rnd.choice(ORASE), f=rnd.choice(PRIETENI), s=rnd.choice(SUME))
                randuri[t + (rnd.choice(COADA) if any(c.isalpha() for c in t) else "")] = eticheta
    out = ROOT / "data" / "train_grele.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["text", "label"]); w.writerows(randuri.items())
    print(f"{len(randuri)} exemple sintetice -> {out}")
