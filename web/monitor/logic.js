// Toate cifrele și alertele se calculează aici. Fără DOM, ca să poată fi testate.
const ORA = 3600e3;
export const PRAG = { pret: 12, transport: 20, copii: 8, crestere: 2.5, crestereMin: 8000, surse: 3 };

export function parseCSV(text) {
  const rows = [];
  let row = [], cell = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { cell += '"'; i++; }
      else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") { row.push(cell); cell = ""; }
    else if (ch === "\n") { row.push(cell); rows.push(row); row = []; cell = ""; }
    else if (ch !== "\r") cell += ch;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const head = rows.shift();
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ""])));
}

export const normalizeaza = (t) =>
  t.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();

// Are mențiunea legătură cu campania? Aceleași reguli ca în server/relevanta.py.
export function relevanta(text, outlet, reguli) {
  const t = normalizeaza(text), are = (k, s = t) => s.match(new RegExp(reguli[k]));
  if (are("nume_complet")) return ["da", "apare numele complet"];
  const alt = are("alt_sens");
  if (alt) return ["nu", `aici e vorba despre „${alt[0]}”`];
  if (!are("nume_ambiguu")) return ["verifica", "nu apare numele campaniei"];
  if (are("context", `${t} ${normalizeaza(outlet)}`)) return ["da", "apar numele și un cuvânt din campanie"];
  return ["verifica", "numele poate avea și alt sens"];
}

// Decizia omului bate regula. Doar mențiunile cu legătură intră în cifre și alerte.
export function cuDecizii(data, decizii) {
  const legata = (m) => decizii.get(m.mention_id) ?? m.relevanta === "da";
  return { ...data, mentions: data.toateMentiunile.filter(legata), lasate: data.toateMentiunile.filter((m) => !legata(m)) };
}

const TEME = {
  pret: /\b(cat (e|costa|dau)|pret)\b/,
  transport: /\b(autobuz|taxi|transport(ul)? (de noapte|dupa)|ajung acasa|pe jos|masina)\b/,
};
export const areTema = (text, tema) => TEME[tema].test(normalizeaza(text));

// Același text (minimum 4 cuvinte) de pe cel puțin 8 conturi diferite, într-o oră.
export function gasesteCoordonate(comments) {
  const grupuri = new Map();
  for (const c of comments) {
    const cheie = normalizeaza(c.text);
    if (cheie.split(" ").length < 4) continue;
    if (!grupuri.has(cheie)) grupuri.set(cheie, []);
    grupuri.get(cheie).push(c);
  }
  const suspecte = new Map();
  for (const g of grupuri.values()) {
    g.sort((a, b) => a.t - b.t);
    for (let i = 0, j = 0; j < g.length; j++) {
      while (g[j].t - g[i].t > ORA) i++;
      const val = g.slice(i, j + 1);
      if (new Set(val.map((c) => c.username)).size >= PRAG.copii) val.forEach((c) => suspecte.set(c.comment_id, val[0].t));
    }
  }
  return suspecte;
}

// Din backend vin steaguri gata calculate; din CSV aplicăm regula locală de mai sus.
// Un comentariu devine suspect abia când valul are destule conturi, nu retroactiv.
function suspecteLa(comments) {
  if (!comments.some((c) => "flag" in c)) return gasesteCoordonate(comments);
  const perPostare = new Map();
  for (const c of comments) if (c.flag === "suspect") perPostare.set(c.post_id, [...(perPostare.get(c.post_id) ?? []), c]);
  const out = new Map();
  for (const g of perPostare.values()) if (g.length >= PRAG.copii) g.forEach((c) => out.set(c.comment_id, g[0].t));
  return out;
}

export function pregateste({ posts, comments, metrics, mentions = [], reguli, ...rest }) {
  const cuTimp = (x, k) => ({ ...x, t: x.t ?? Date.parse(x[k]) });
  const toateMentiunile = mentions.map((m) => {
    const [r, motiv] = m.relevanta ? [m.relevanta, m.motiv] : relevanta(m.text, m.outlet, reguli);
    return { ...cuTimp(m, "timestamp"), relevanta: r, motiv };
  }).sort((a, b) => a.t - b.t);
  return cuDecizii({
    ...rest, toateMentiunile,
    posts: posts.map((p) => cuTimp(p, "posted_at")).sort((a, b) => a.t - b.t),
    comments: comments.map((c) => cuTimp(c, "timestamp")).sort((a, b) => a.t - b.t),
    metrics: metrics.map((m) => ({ ...cuTimp(m, "timestamp"), views: +m.views, reach: +m.reach }))
      .sort((a, b) => a.t - b.t),
  }, new Map());
}

// Instagram raportează reach, celelalte vizualizări. Nu le adunăm între platforme.
export const metrica = (platform) => (platform === "instagram" ? "reach" : "views");

const ultima = (metrics, postId, t) => metrics.findLast((m) => m.post_id === postId && m.t <= t);

export function platformaLa(data, platform, t) {
  const posts = data.posts.filter((p) => p.platform === platform && p.t <= t);
  const citiri = posts.map((p) => ultima(data.metrics, p.post_id, t)).filter(Boolean);
  return {
    valoare: citiri.reduce((s, m) => s + m[metrica(platform)], 0),
    actualizat: citiri.length ? Math.max(...citiri.map((m) => m.t)) : null,
    postari: posts.length,
  };
}

export function intentie(data, t) {
  const c = data.comments.filter((x) => x.t <= t);
  const suspecte = suspecteLa(c);
  const brut = c.filter((x) => x.label === "intentie");
  return { total: c.length, brut: brut.length, conservator: brut.filter((x) => !suspecte.has(x.comment_id) && x.flag !== "mobilizare").length, suspecte };
}

// Alertele apar la momentul în care pragul este atins, nu mai devreme.
export function alerte(data) {
  const out = [];
  const adauga = (a) => out.push({ id: `${a.tip}-${a.post_id}`, ...a });
  for (const p of data.posts) {
    if (String(p.sponsored) === "true" && String(p.has_ad_label) !== "true") adauga({ tip: "marcaj", post_id: p.post_id, t: p.t });
    const c = data.comments.filter((x) => x.post_id === p.post_id);
    for (const tema of ["pret", "transport"]) {
      const gasite = c.filter((x) => areTema(x.text, tema));
      if (gasite.length >= PRAG[tema]) adauga({ tip: tema, post_id: p.post_id, t: gasite[PRAG[tema] - 1].t });
    }
    const suspecte = suspecteLa(c);
    if (suspecte.size) {
      const val = c.filter((x) => suspecte.has(x.comment_id));
      adauga({ tip: "coordonat", post_id: p.post_id, t: val[PRAG.copii - 1].t });
    }
    const m = data.metrics.filter((x) => x.post_id === p.post_id);
    if (p.platform !== "instagram") {
      for (let i = 12; i < m.length; i++) {
        const acum = m[i].views - m[i - 6].views, inainte = m[i - 6].views - m[i - 12].views;
        if (acum >= PRAG.crestereMin && acum >= PRAG.crestere * inainte) {
          adauga({ tip: "crestere", post_id: p.post_id, t: m[i].t, raport: acum / Math.max(inainte, 1) });
          break;
        }
      }
    }
  }
  // Un subiect a ieșit din comentarii când apare în cel puțin 3 tipuri de surse.
  const surse = new Set();
  for (const m of data.mentions) {
    if (!areTema(m.text, "transport")) continue;
    surse.add(m.source);
    if (surse.size >= PRAG.surse) { adauga({ tip: "raspandire", post_id: null, t: m.t }); break; }
  }
  return out.sort((a, b) => a.t - b.t);
}

export function dovezi(data, alerta, t) {
  if (alerta.tip === "raspandire") return data.mentions.filter((m) => m.t <= t && areTema(m.text, "transport"));
  const c = data.comments.filter((x) => x.post_id === alerta.post_id && x.t <= t);
  if (alerta.tip === "coordonat") {
    const s = suspecteLa(c);
    return c.filter((x) => s.has(x.comment_id));
  }
  if (TEME[alerta.tip]) return c.filter((x) => areTema(x.text, alerta.tip));
  return alerta.tip === "crestere" ? c.filter((x) => x.t >= alerta.t - 6 * ORA) : [];
}

// Ce pierde brandul dacă nu face nimic. Doar numărători din date; textul se scrie în monitor.js.
export function consecinta(data, alerta, t) {
  const d = dovezi(data, alerta, t), c = data.comments.filter((x) => x.post_id === alerta.post_id && x.t <= t);
  const ore = (x) => Math.floor((t - x) / ORA);
  if (alerta.tip === "pret") return { ore: ore(d[0].t) };
  if (alerta.tip === "transport") return { comentarii: d.length, total: c.length };
  if (alerta.tip === "raspandire") return { ore: Math.floor((d.at(-1).t - d[0].t) / ORA), publicatii: new Set(d.map((m) => m.outlet)).size };
  if (alerta.tip === "coordonat") {
    const suspecte = new Set(d.map((x) => x.comment_id)), intentii = c.filter((x) => x.label === "intentie");
    return { brut: intentii.length, curat: intentii.filter((x) => !suspecte.has(x.comment_id)).length };
  }
  if (alerta.tip === "marcaj") {
    const p = data.posts.find((x) => x.post_id === alerta.post_id);
    return { valoare: ultima(data.metrics, p.post_id, t)?.[metrica(p.platform)] ?? 0 };
  }
  return { pret: new Set(c.filter((x) => areTema(x.text, "pret")).map((x) => x.username)).size };
}
