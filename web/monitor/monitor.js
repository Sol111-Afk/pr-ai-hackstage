import { parseCSV, pregateste, platformaLa, intentie, alerte, dovezi, areTema, cuDecizii, consecinta } from "./logic.js";

const $ = (id) => document.getElementById(id);
const ORA = 3600e3, H = 168, DURATA = 30000;
const nr = new Intl.NumberFormat("ro-RO");
const zi = new Intl.DateTimeFormat("ro-RO", { weekday: "long", hour: "2-digit", minute: "2-digit" });
const PLATFORME = { youtube: ["YouTube", "vizualizări"], instagram: ["Instagram", "reach pe postări"], tiktok: ["TikTok", "vizualizări"], facebook: ["Facebook", "vizualizări"] };
const SURSE = { x: "X", reddit: "Reddit", presa: "Presă online", podcast: "Podcasturi", radio: "Radio", tv: "TV" };
const CREATORI = { c1: "Mara Vox", c2: "Trapzilla", c4: "StyleByAna", c8: "Festivalul Valul" };
const EVIDENTIAZA = {
  pret: /(c[aâ]t (?:e|cost[aă]|dau)|pre[tț])/i,
  raspandire: /(autobuz|taxi|transport(?:ul)? (?:de noapte|dup[aă])|ajunge? acas[aă]|pe jos)/i,
  transport: /(autobuz|taxi|transport(?:ul)? (?:de noapte|dup[aă])|ajung acas[aă]|pe jos|ma[sș]ina)/i,
};

// Titlul, motivul și pasul următor. Textele propuse sunt șabloane și nu se trimit nicăieri.
const ALERTE = {
  pret: (n, c) => [`${cu(n, "un om", "oameni")} întreabă de preț`, `Sub clipul publicat de ${c}.`,
    "Răspuns fixat în comentarii", "Biletele și prețurile sunt la linkul din bio. Întrebați aici dacă nu găsiți ceva, răspundem azi."],
  transport: (n, c) => [`${cu(n, "un om", "oameni")} se plâng de drumul spre casă`, `Sub clipul publicat de ${c}. NOD poate rezolva exact asta.`,
    "Reclama pe care au cerut-o", (n) => `${n} dintre voi ne-ați scris despre drumul spre casă. Dacă NOD pune un autobuz după ultimul artist, voi alegeți playlistul?`],
  raspandire: (n, _, a, d) => ["Drumul spre casă a ieșit din comentarii", `${n} mențiuni în ${[...new Set(d.map((m) => SURSE[m.source]))].join(", ")}.`,
    "Pas recomandat", "Anunțați azi dacă puneți autobuz de noapte. Subiectul e deja public, iar un răspuns clar vine mai bine de la voi."],
  coordonat: (n) => [`${cu(n, "un comentariu suspect", "comentarii suspecte")}, de pe conturi diferite`, "Texte aproape identice, venite în val. Le-am scos din cifra conservatoare.",
    "Verificare umană", "Uitați-vă peste comentarii înainte de raport. Un om decide dacă rămân scoase."],
  marcaj: (_, c) => ["O postare nu are marcaj de publicitate", `Publicată de ${c} pe Instagram.`,
    `Mesaj pentru ${c}`, "Te rugăm să adaugi un marcaj vizibil la începutul descrierii, de exemplu #PUBLICITATE."],
  crestere: (_, c, a) => [`Clipul crește de ${a.raport.toFixed(1).replace(".", ",")} ori mai repede`, `Publicat de ${c}. Comparăm ultimele 6 ore cu cele 6 dinainte.`,
    "Idee pentru azi", "Publicați continuarea cât timp clipul crește și răspundeți acolo la întrebările despre bilete."],
};

const cu = (n, unu, multe) => (n === 1 ? unu : `${nr.format(n)}${n >= 20 && (n % 100 === 0 || n % 100 >= 20) ? " de" : ""} ${multe}`);
const deOre = (n) => (n < 1 ? "mai puțin de o oră" : cu(n, "o oră", "ore"));
// Consecința fiecărei alerte, din cifrele calculate în logic.js.
const PIERDERE = {
  pret: (k) => `Prima întrebare a venit acum ${deOre(k.ore)}. Cine nu află prețul poate renunța.`,
  transport: (k) => `${nr.format(k.comentarii)} din ${cu(k.total, "un comentariu", "comentarii")} de sub clip sunt despre drum, nu despre campanie.`,
  raspandire: (k) => `În ${deOre(k.ore)} a ajuns la ${cu(k.publicatii, "o publicație sau un cont", "publicații și conturi")}. Nu mai ține doar de comentarii.`,
  coordonat: (k) => (k.brut === k.curat ? "Cifra de intenție rămâne aceeași și fără ele." : `Cu ele, raportul ar fi arătat ${cu(k.brut, "un comentariu", "comentarii")} cu intenție în loc de ${nr.format(k.curat)}.`),
  marcaj: (k) => (k.valoare ? `Are deja reach de ${nr.format(k.valoare)} fără ca oamenii să vadă că e reclamă.` : "Se poate corecta acum, înainte să ajungă la mulți oameni."),
  crestere: (k) => (k.pret ? `Sub el, ${cu(k.pret, "un om a întrebat", "oameni au întrebat")} deja de preț.` : "Dacă așteptați, creșterea poate trece."),
};

let data, toate, start, dinApi = false, t = 0, ales = null, manual = false, cadru = null, ultimaCheie = "";
const aprobate = new Set(), decizii = new Map();

function el(tag, props = {}, ...copii) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...copii);
  return e;
}
function svg(tag, attrs, ...copii) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  e.append(...copii);
  return e;
}
// La capătul campaniei intră și comentariile venite live după ea.
const acum = () => (t >= H ? Math.max(start + H * ORA, data.comments.at(-1)?.t ?? 0) : start + t * ORA);
const gataText = (a) => (a.tip === "coordonat" ? "Verificat" : "Aprobat");
// „Oameni” înseamnă conturi diferite, nu comentarii.
const cati = (a, d) => (["coordonat", "raspandire"].includes(a.tip) ? d.length : new Set(d.map((c) => c.username)).size);
const postare = (id) => data.posts.find((p) => p.post_id === id);
const creator = (id) => (id ? postare(id).creator ?? CREATORI[postare(id).creator_id] : "");
const texte = (a, d) => ALERTE[a.tip](cati(a, d), creator(a.post_id), a, d);
const deAcum = (ms) => {
  const h = Math.floor((acum() - ms) / ORA);
  return h < 1 ? "actualizat acum" : h === 1 ? "actualizat acum o oră" : `actualizat acum ${h}${h >= 20 ? " de" : ""} ore`;
};

// Seriile se calculează o singură dată; la redare doar se taie până la momentul curent.
const serii = {};
function deseneazaBenzi() {
  const gazda = $("benzi");
  gazda.replaceChildren();
  for (const [p, [nume, unitate]] of Object.entries(PLATFORME)) {
    serii[p] ??= Array.from({ length: H + 1 }, (_, h) => platformaLa(data, p, start + h * ORA).valoare);
    const max = Math.max(...serii[p]) * 1.12;
    const g = svg("svg", { role: "img", "aria-label": `${nume}: ${unitate} pe 7 zile` });
    const rand = el("div", { className: "banda" },
      el("div", {}, el("h3", { textContent: nume }), el("b", { id: `v-${p}` }), el("small", { id: `u-${p}` })), g);
    gazda.append(rand);
    const W = g.getBoundingClientRect().width, x = (h) => (h / H) * W, y = (v) => 74 - (v / max) * 60;
    for (let d = 0; d < 7; d++) {
      g.append(svg("line", { class: "zi", x1: x(d * 24), x2: x(d * 24), y1: 2, y2: 74 }));
      if (p === "facebook") g.append(svg("text", { x: x(d * 24) + 4, y: 89 }, W < 500 ? `Z${d + 1}` : `Ziua ${d + 1}`));
    }
    const arie = svg("path", { class: "arie" }), linia = svg("path", { class: "linia" });
    const cap = svg("line", { class: "cap", y1: 0, y2: 74 });
    g.append(arie, linia, cap);
    const puncte = data.posts.filter((q) => q.platform === p).map((q) => {
      const c = svg("circle", { class: "postare", r: 5, cx: x((q.t - start) / ORA), cy: 74 }, svg("title", {}, `Postare: ${creator(q.post_id)}`));
      g.append(c);
      return [q, c];
    });
    const steaguri = toate.filter((a) => a.post_id && postare(a.post_id).platform === p).map((a) => {
      const h = (a.t - start) / ORA, px = x(h), py = y(serii[p][Math.floor(h)]);
      const s = svg("g", { class: "steag" }, svg("path", { d: `M${px} ${py}v-20h15l-4 5.5 4 5.5h-15` }), svg("title", {}, texte(a, dovezi(data, a, a.t))[0]));
      s.addEventListener("click", () => alege(a.id));
      g.append(s);
      return [a, s];
    });
    g.addEventListener("pointermove", (e) => {
      const r = g.getBoundingClientRect(), h = Math.max(0, Math.min(Math.floor(((e.clientX - r.left) / r.width) * H), Math.floor(t)));
      const tip = $("tooltip");
      tip.textContent = `${zi.format(start + h * ORA)}: ${nr.format(serii[p][h])} ${unitate}`;
      tip.hidden = false;
      tip.style.left = `${Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8)}px`;
      tip.style.top = `${e.clientY - 42}px`;
    });
    g.addEventListener("pointerleave", () => ($("tooltip").hidden = true));
    rand.actualizeaza = () => {
      const n = Math.floor(t), pct = serii[p].slice(0, n + 1).map((v, h) => `${x(h).toFixed(1)} ${y(v).toFixed(1)}`);
      linia.setAttribute("d", "M" + pct.join("L"));
      arie.setAttribute("d", `M0 74L${pct.join("L")}L${x(n)} 74Z`);
      cap.setAttribute("x1", x(t)); cap.setAttribute("x2", x(t));
      for (const [q, c] of puncte) c.style.display = q.t <= acum() ? "" : "none";
      for (const [a, s] of steaguri) { s.style.display = a.t <= acum() ? "" : "none"; s.classList.toggle("ales", a.id === ales); }
      const stare = platformaLa(data, p, acum());
      $(`v-${p}`).textContent = stare.postari ? nr.format(stare.valoare) : "0";
      $(`u-${p}`).textContent = stare.actualizat === null ? (stare.postari ? "așteptăm prima actualizare" : "nicio postare încă") : `${unitate}, ${deAcum(stare.actualizat)}`;
    };
  }
}

function deseneazaMentiuni() {
  const g = svg("svg", { role: "img", "aria-label": "Mențiuni în X, Reddit, presă, podcasturi, radio și TV" });
  const rand = el("div", { className: "banda" }, el("div", {}, el("h3", { textContent: "În alte surse" }), el("b", { id: "v-mentiuni" }),
    el("small", { textContent: "mențiuni ale campaniei" })), g);
  $("mentiuni").replaceChildren(rand);
  const W = g.getBoundingClientRect().width, x = (m) => ((m.t - start) / ORA / H) * W;
  Object.entries(SURSE).forEach(([, nume], i) => {
    const y = 20 + i * 29;
    g.append(svg("line", { class: "sursa", x1: 0, x2: W, y1: y, y2: y }), svg("text", { x: 0, y: y - 9 }, nume));
  });
  const puncte = data.mentions.map((m) => {
    const c = svg("circle", { class: `mentiune${areTema(m.text, "transport") ? " tema" : ""}`, r: 6, cx: x(m), cy: 20 + Object.keys(SURSE).indexOf(m.source) * 29 });
    c.addEventListener("pointerenter", (e) => {
      const tip = $("tooltip");
      tip.textContent = `${m.outlet}: ${m.text}`;
      tip.hidden = false;
      tip.style.left = `${Math.max(8, Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8))}px`;
      tip.style.top = `${e.clientY - 42}px`;
    });
    c.addEventListener("pointerleave", () => ($("tooltip").hidden = true));
    g.append(c);
    return [m, c];
  });
  const cap = svg("line", { class: "cap", y1: 0, y2: 172 });
  g.append(cap);
  rand.actualizeaza = () => {
    const px = (t / H) * W;
    cap.setAttribute("x1", px); cap.setAttribute("x2", px);
    let n = 0;
    for (const [m, c] of puncte) { const da = m.t <= acum(); n += da; c.style.display = da ? "" : "none"; }
    $("v-mentiuni").textContent = $("nrmentiuni").textContent = nr.format(n);
  };
}

// Linkurile lăsate pe dinafară rămân la vedere, cu motiv. Omul le poate muta în campanie și înapoi.
let cheieFiltru = "";
function arataFiltru() {
  const pana = data.toateMentiunile.filter((m) => m.t <= acum());
  const hotarate = pana.filter((m) => decizii.has(m.mention_id));
  const nesigure = pana.filter((m) => m.relevanta === "verifica" && !decizii.has(m.mention_id));
  const scoase = pana.filter((m) => m.relevanta === "nu" && !decizii.has(m.mention_id));
  const cheie = JSON.stringify([nesigure.length, scoase.length, [...decizii]]);
  if (cheie === cheieFiltru) return;
  cheieFiltru = cheie;
  $("filtru").hidden = !(nesigure.length + scoase.length + hotarate.length);
  $("filtru-titlu").textContent = `De verificat: ${nesigure.length}. Scoase, fără legătură: ${scoase.length}.`;
  const decide = (m, da) => { decizii.set(m.mention_id, da); aplicaDecizii(); $("filtru-titlu").focus(); };
  const buton = (m, da, text) => el("button", { type: "button", textContent: text, onclick: () => decide(m, da) });
  const rand = (m, motiv, ...butoane) => el("li", {}, el("p", {}, m.text, el("small", { textContent: `${SURSE[m.source]}, ${m.outlet}: ${motiv}` })), ...butoane);
  const grup = (titlu, lista, f) => (lista.length ? [el("h3", { textContent: titlu }), el("ul", {}, ...lista.toReversed().map(f))] : []);
  $("filtru-lista").replaceChildren(
    ...grup("Nu suntem siguri, hotărăște tu", nesigure, (m) => rand(m, m.motiv, buton(m, true, "Are legătură"), buton(m, false, "Nu are"))),
    ...grup("Scoase din campanie", scoase, (m) => rand(m, m.motiv, buton(m, true, "Are legătură"))),
    ...grup("Hotărâte de tine", hotarate, (m) => { const da = decizii.get(m.mention_id); return rand(m, da ? "are legătură" : "nu are legătură", buton(m, !da, da ? "Scoate" : "Pune înapoi")); }));
}
function aplicaDecizii() {
  data = cuDecizii(data, decizii);
  toate = alerte(data);
  ultimaCheie = "";
  deseneaza();
  arata();
}

function alege(id) { ales = id; manual = true; ultimaCheie = ""; arata(); }

function evidentiaza(text, tip) {
  const re = EVIDENTIAZA[tip], m = re && text.match(re);
  if (!m) return [text];
  return [text.slice(0, m.index), el("mark", { textContent: m[0] }), text.slice(m.index + m[0].length)];
}

function arataAlerte(vizibile) {
  const numarate = vizibile.map((a) => [a, dovezi(data, a, acum())]);
  const cheie = JSON.stringify([ales, [...aprobate], numarate.map(([a, d]) => [a.id, d.length, consecinta(data, a, acum())])]);
  if (cheie === ultimaCheie) return;
  ultimaCheie = cheie;
  const focus = document.activeElement?.dataset?.id;
  $("alerte").replaceChildren(...(numarate.length ? numarate.toReversed().map(([a, d]) => {
    const [titlu, motiv] = texte(a, d);
    const b = el("button", { type: "button", className: "alerta", onclick: () => alege(a.id) }, el("strong", { textContent: titlu }),
      el("span", { className: "pierdere", textContent: PIERDERE[a.tip](consecinta(data, a, acum())) }),
      el("span", {}, motiv, " ", el("em", { textContent: aprobate.has(a.id) ? `${gataText(a)}.` : "" })));
    b.dataset.id = a.id;
    b.setAttribute("aria-pressed", a.id === ales);
    return b;
  }) : [el("p", { className: "gol", textContent: "Nimic deocamdată. Rulează săptămâna ca să vezi alertele apărând." })]));
  if (focus) $("alerte").querySelector(`[data-id="${focus}"]`)?.focus();

  const curenta = numarate.find(([a]) => a.id === ales);
  if (!curenta) {
    $("dovezi").replaceChildren(el("p", { className: "gol", textContent: "Alege o alertă ca să vezi comentariile din spatele ei și ce poți face." }));
    return;
  }
  const [a, d] = curenta, [, , pas, text] = texte(a, d);
  const gata = aprobate.has(a.id);
  const buton = el("button", { type: "button", textContent: gata ? gataText(a) : a.tip === "coordonat" ? "Am verificat" : "Aprobă", disabled: gata,
    onclick: () => { aprobate.add(a.id); ultimaCheie = ""; arata(); } });
  const bloc = el("div", { className: "pas" }, el("p", {}, el("strong", { textContent: pas })),
    el("p", { textContent: typeof text === "function" ? text(cati(a, d)) : text }),
    el("small", { textContent: "Text generat cu AI. În această demonstrație nu se trimite nimic." }), el("br"), buton);
  const lista = el("div", { className: "taieturi" }, ...d.slice(-8).toReversed().map((c) =>
    el("article", { className: `taietura${a.tip === "coordonat" ? " scos" : ""}` }, el("q", {}, ...evidentiaza(c.text, a.tip)),
      el("footer", { textContent: `${c.source ? `${SURSE[c.source]}, ${c.outlet}` : c.username}, ${zi.format(c.t)}` }))));
  $("dovezi").replaceChildren(bloc, ...(d.length ? [lista] : []),
    ...(d.length > 8 ? [el("p", { className: "gol", textContent: `Cele mai noi 8 din ${d.length}.` })] : []));
}

function arata() {
  $("moment").textContent = `Ziua ${Math.min(Math.floor(t / 24) + 1, 7)} din 7, ${zi.format(acum())}`;
  $("timp").value = t;
  document.querySelectorAll(".banda").forEach((b) => b.actualizeaza());
  arataFiltru();
  const i = intentie(data, acum());
  $("conservator").textContent = nr.format(i.conservator);
  $("brut").textContent = nr.format(i.brut);
  $("total").textContent = nr.format(i.total);
  const vizibile = toate.filter((a) => a.t <= acum());
  if (!manual || !vizibile.some((a) => a.id === ales)) { ales = vizibile.at(-1)?.id ?? null; manual = false; }
  arataAlerte(vizibile);
}

function opreste() {
  cancelAnimationFrame(cadru);
  cadru = null;
  $("ruleaza").textContent = t >= H ? "Rulează din nou" : t > 0 ? "Continuă" : "Rulează săptămâna";
}
function ruleaza() {
  if (cadru) return opreste();
  if (t >= H) { t = 0; aprobate.clear(); ultimaCheie = ""; }
  manual = false;
  $("ruleaza").textContent = "Pauză";
  let inainte = performance.now();
  const pas = (n) => {
    t = Math.min(H, t + ((n - inainte) / DURATA) * H);
    inainte = n;
    arata();
    if (t >= H) opreste(); else cadru = requestAnimationFrame(pas);
  };
  cadru = requestAnimationFrame(pas);
}

function deseneaza() { deseneazaBenzi(); deseneazaMentiuni(); }

async function dinCsv() {
  const nume = ["posts", "comments", "metrics", "mentions"];
  const listele = await Promise.all(nume.map(async (n) => {
    const r = await fetch(`campanie/${n}.csv`);
    if (!r.ok) throw new Error(n);
    return parseCSV(await r.text());
  }));
  const r = await fetch("campanie/reguli.json");
  if (!r.ok) throw new Error("reguli");
  return { ...Object.fromEntries(nume.map((n, i) => [n, listele[i]])), reguli: await r.json() };
}
async function incarca() {
  let brut;
  try {
    const r = await fetch("/api/monitor");
    if (!r.ok) throw new Error(`API ${r.status}`);
    brut = await r.json();
    dinApi = true;
  } catch {
    brut = await dinCsv();
    dinApi = false;
  }
  data = cuDecizii(pregateste(brut), decizii);
  start = data.start ?? new Date(data.posts[0].t).setHours(0, 0, 0, 0);
  toate = alerte(data);
  $("sursa").textContent = dinApi ? "" : "Serverul nu răspunde: vezi fișierele demo, cu etichete puse la generare.";
  $("rezuma").disabled = !dinApi;
}

$("rezuma").addEventListener("click", async () => {
  if (cadru) opreste();
  const moment = $("moment").textContent;
  $("rezuma").disabled = true;
  $("rezumat").textContent = "Scriem rezumatul din cifrele de până acum.";
  try {
    const r = await fetch("/api/monitor/rezumat", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ t: acum() / 1000, decizii: Object.fromEntries(decizii) }) });
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    $("rezumat").replaceChildren(el("strong", { textContent: `${moment}. ` }), j.text, " ", el("small", { textContent: `(${j.label})` }));
  } catch {
    $("rezumat").textContent = "Rezumatul nu s-a generat. Verifică cheia API de pe server și încearcă din nou.";
  }
  $("rezuma").disabled = false;
});

// Comentariile trimise de pe telefon intră imediat; steagurile se recalculează pe server.
let asteapta = null;
function asculta() {
  const ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws/screen`);
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    if (m.type !== "comment" || !postare(m.post_id)) return;
    clearTimeout(asteapta);
    asteapta = setTimeout(async () => { await incarca(); ultimaCheie = ""; deseneaza(); arata(); }, 300);
  };
  ws.onclose = () => setTimeout(asculta, 2000);
}

try {
  await incarca();
  // Pagina se deschide cu săptămâna întreagă, ca alertele să se vadă din prima; ?ora=0 pornește de la zero, pentru animație.
  const q = new URLSearchParams(location.search);
  t = q.has("ora") ? Math.min(Math.max(Number(q.get("ora")) || 0, 0), H) : H;
  deseneaza();
  arata();
  opreste();
  $("ruleaza").addEventListener("click", ruleaza);
  $("timp").addEventListener("input", (e) => { t = +e.target.value; opreste(); arata(); });
  addEventListener("resize", () => { deseneaza(); arata(); });
  if (dinApi) asculta();
} catch (e) {
  console.error(e);
  $("alerte").replaceChildren(el("p", { className: "gol", textContent: "Datele campaniei nu s-au încărcat. Pornește serverul și reîncarcă pagina." }));
}
