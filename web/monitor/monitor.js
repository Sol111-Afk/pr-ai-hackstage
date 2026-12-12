import { parseCSV, pregateste, platformaLa, intentie, alerte, dovezi, metrica } from "./logic.js";

const $ = (id) => document.getElementById(id);
const ORA = 3600e3, H = 168, DURATA = 30000;
const nr = new Intl.NumberFormat("ro-RO");
const zi = new Intl.DateTimeFormat("ro-RO", { weekday: "long", hour: "2-digit", minute: "2-digit" });
const PLATFORME = { youtube: ["YouTube", "vizualizări"], instagram: ["Instagram", "reach pe postări"], tiktok: ["TikTok", "vizualizări"] };
const CREATORI = { mara: "Mara din Spate", ilinca: "Ilinca Umblă", bas: "Unchiu' Bas" };
const EVIDENTIAZA = {
  pret: /(c[aâ]t (?:e|cost[aă]|dau)|pre[tț])/i,
  transport: /(autobuz|taxi|transportul|ajung acas[aă]|pe jos|ma[sș]ina)/i,
};

// Titlul, motivul și pasul următor. Textele propuse sunt șabloane și nu se trimit nicăieri.
const ALERTE = {
  pret: (n, c) => [`${n} oameni întreabă de preț`, `Sub clipul publicat de ${c}. Niciun răspuns până acum.`,
    "Răspuns fixat în comentarii", "Biletele și prețurile sunt la linkul din bio. Întrebați aici dacă nu găsiți ceva, răspundem azi."],
  transport: (n, c) => [`${n} oameni se plâng de drumul spre casă`, `Sub clipul publicat de ${c}. NOD poate rezolva exact asta.`,
    "Reclama pe care au cerut-o", (n) => `${n} dintre voi ne-ați scris despre drumul spre casă. Dacă NOD pune un autobuz după ultimul artist, voi alegeți playlistul?`],
  coordonat: (n) => [`${n} comentarii identice, de pe conturi diferite`, "Au venit în mai puțin de o oră. Le-am scos din cifra conservatoare.",
    "Verificare umană", "Uitați-vă peste comentarii înainte de raport. Un om decide dacă rămân scoase."],
  marcaj: (_, c) => ["O postare nu are marcaj de publicitate", `Publicată de ${c} pe Instagram.`,
    `Mesaj pentru ${c}`, "Te rugăm să adaugi un marcaj vizibil la începutul descrierii, de exemplu #PUBLICITATE."],
  crestere: (_, c, a) => [`Clipul crește de ${a.raport.toFixed(1).replace(".", ",")} ori mai repede`, `Publicat de ${c}. Comparăm ultimele 6 ore cu cele 6 dinainte.`,
    "Idee pentru azi", "Publicați continuarea cât timp clipul crește și răspundeți acolo la întrebările despre bilete."],
};

let data, toate, start, t = 0, ales = null, manual = false, cadru = null, ultimaCheie = "";
const aprobate = new Set();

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
const acum = () => start + t * ORA;
const gataText = (a) => (a.tip === "coordonat" ? "Verificat" : "Aprobat");
// „Oameni” înseamnă conturi diferite, nu comentarii.
const cati = (a, d) => (a.tip === "coordonat" ? d.length : new Set(d.map((c) => c.username)).size);
const creator = (postId) => CREATORI[data.posts.find((p) => p.post_id === postId).creator_id];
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
    const W = g.getBoundingClientRect().width, x = (h) => (h / H) * W, y = (v) => 88 - (v / max) * 72;
    for (let d = 0; d < 7; d++) {
      g.append(svg("line", { class: "zi", x1: x(d * 24), x2: x(d * 24), y1: 8, y2: 88 }));
      if (p === "tiktok") g.append(svg("text", { x: x(d * 24) + 4, y: 103 }, W < 500 ? `Z${d + 1}` : `Ziua ${d + 1}`));
    }
    const arie = svg("path", { class: "arie" }), linia = svg("path", { class: "linia" });
    const cap = svg("line", { class: "cap", y1: 4, y2: 88 });
    g.append(arie, linia, cap);
    const puncte = data.posts.filter((q) => q.platform === p).map((q) => {
      const c = svg("circle", { class: "postare", r: 5, cx: x((q.t - start) / ORA), cy: 88 }, svg("title", {}, `Postare: ${creator(q.post_id)}`));
      g.append(c);
      return [q, c];
    });
    const steaguri = toate.filter((a) => data.posts.find((q) => q.post_id === a.post_id).platform === p).map((a) => {
      const h = (a.t - start) / ORA, px = x(h), py = y(serii[p][Math.floor(h)]);
      const s = svg("g", { class: "steag" }, svg("path", { d: `M${px} ${py}v-20h15l-4 5.5 4 5.5h-15` }), svg("title", {}, ALERTE[a.tip](cati(a, dovezi(data, a, a.t)), creator(a.post_id), a)[0]));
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
      arie.setAttribute("d", `M0 88L${pct.join("L")}L${x(n)} 88Z`);
      cap.setAttribute("x1", x(t)); cap.setAttribute("x2", x(t));
      for (const [q, c] of puncte) c.style.display = q.t <= acum() ? "" : "none";
      for (const [a, s] of steaguri) { s.style.display = a.t <= acum() ? "" : "none"; s.classList.toggle("ales", a.id === ales); }
      const stare = platformaLa(data, p, acum());
      $(`v-${p}`).textContent = stare.postari ? nr.format(stare.valoare) : "0";
      $(`u-${p}`).textContent = stare.actualizat === null ? (stare.postari ? "așteptăm prima actualizare" : "nicio postare încă") : `${unitate}, ${deAcum(stare.actualizat)}`;
    };
  }
}

function alege(id) { ales = id; manual = true; ultimaCheie = ""; arata(); }

function evidentiaza(text, tip) {
  const re = EVIDENTIAZA[tip], m = re && text.match(re);
  if (!m) return [text];
  return [text.slice(0, m.index), el("mark", { textContent: m[0] }), text.slice(m.index + m[0].length)];
}

function arataAlerte(vizibile) {
  const numarate = vizibile.map((a) => [a, dovezi(data, a, acum())]);
  const cheie = JSON.stringify([ales, [...aprobate], numarate.map(([a, d]) => [a.id, d.length])]);
  if (cheie === ultimaCheie) return;
  ultimaCheie = cheie;
  const focus = document.activeElement?.dataset?.id;
  $("alerte").replaceChildren(...(numarate.length ? numarate.toReversed().map(([a, d]) => {
    const [titlu, motiv] = ALERTE[a.tip](cati(a, d), creator(a.post_id), a);
    const b = el("button", { type: "button", className: "alerta", onclick: () => alege(a.id) }, el("strong", { textContent: titlu }),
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
  const [a, d] = curenta, [, , pas, text] = ALERTE[a.tip](cati(a, d), creator(a.post_id), a);
  const gata = aprobate.has(a.id);
  const buton = el("button", { type: "button", textContent: gata ? gataText(a) : a.tip === "coordonat" ? "Am verificat" : "Aprobă", disabled: gata,
    onclick: () => { aprobate.add(a.id); ultimaCheie = ""; arata(); } });
  const bloc = el("div", { className: "pas" }, el("p", {}, el("strong", { textContent: pas })),
    el("p", { textContent: typeof text === "function" ? text(cati(a, d)) : text }),
    el("small", { textContent: "Text generat cu AI. În această demonstrație nu se trimite nimic." }), el("br"), buton);
  const lista = el("div", { className: "taieturi" }, ...d.slice(-8).toReversed().map((c) =>
    el("article", { className: `taietura${a.tip === "coordonat" ? " scos" : ""}` }, el("q", {}, ...evidentiaza(c.text, a.tip)),
      el("footer", { textContent: `${c.username}, ${zi.format(c.t)}` }))));
  $("dovezi").replaceChildren(bloc, ...(d.length ? [lista] : []),
    ...(d.length > 8 ? [el("p", { className: "gol", textContent: `Cele mai noi 8 din ${d.length}.` })] : []));
}

function arata() {
  $("moment").textContent = `Ziua ${Math.min(Math.floor(t / 24) + 1, 7)} din 7, ${zi.format(acum())}`;
  $("timp").value = t;
  document.querySelectorAll(".banda").forEach((b) => b.actualizeaza());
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

try {
  const ia = async (n) => {
    const r = await fetch(`campanie/${n}.csv`);
    if (!r.ok) throw new Error(n);
    return parseCSV(await r.text());
  };
  const [posts, comments, metrics] = await Promise.all(["posts", "comments", "metrics"].map(ia));
  data = pregateste({ posts, comments, metrics });
  start = new Date(data.posts[0].t).setHours(0, 0, 0, 0);
  toate = alerte(data);
  const ora = Number(new URLSearchParams(location.search).get("ora"));
  if (ora > 0) t = Math.min(ora, H);
  deseneazaBenzi();
  arata();
  opreste();
  $("ruleaza").addEventListener("click", ruleaza);
  $("timp").addEventListener("input", (e) => { if (cadru) opreste(); t = +e.target.value; arata(); if (!cadru) opreste(); });
  addEventListener("resize", () => { deseneazaBenzi(); arata(); });
} catch (e) {
  console.error(e);
  $("alerte").replaceChildren(el("p", { className: "gol", textContent: "Datele campaniei nu s-au încărcat. Pornește serverul din rădăcina proiectului, apoi deschide /web/monitor/." }));
}
