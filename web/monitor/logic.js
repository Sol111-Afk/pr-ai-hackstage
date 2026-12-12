// Toate cifrele și alertele se calculează aici. Fără DOM, ca să poată fi testate.
const ORA = 3600e3;
export const PRAG = { pret: 12, transport: 20, copii: 8, crestere: 2.5, crestereMin: 8000 };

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

const TEME = {
  pret: /\b(cat (e|costa|dau)|pret)\b/,
  transport: /\b(autobuz|taxi|transportul|ajung acasa|pe jos|masina)\b/,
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

export function pregateste({ posts, comments, metrics }) {
  const cuTimp = (x, k) => ({ ...x, t: Date.parse(x[k]) });
  return {
    posts: posts.map((p) => cuTimp(p, "posted_at")).sort((a, b) => a.t - b.t),
    comments: comments.map((c) => cuTimp(c, "timestamp")).sort((a, b) => a.t - b.t),
    metrics: metrics.map((m) => ({ ...cuTimp(m, "timestamp"), views: +m.views, reach: +m.reach }))
      .sort((a, b) => a.t - b.t),
  };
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
  const suspecte = gasesteCoordonate(c);
  const brut = c.filter((x) => x.label === "intentie");
  return { total: c.length, brut: brut.length, conservator: brut.filter((x) => !suspecte.has(x.comment_id)).length, suspecte };
}

// Alertele apar la momentul în care pragul este atins, nu mai devreme.
export function alerte(data) {
  const out = [];
  const adauga = (a) => out.push({ id: `${a.tip}-${a.post_id}`, ...a });
  for (const p of data.posts) {
    if (p.sponsored === "true" && p.has_ad_label !== "true") adauga({ tip: "marcaj", post_id: p.post_id, t: p.t });
    const c = data.comments.filter((x) => x.post_id === p.post_id);
    for (const tema of ["pret", "transport"]) {
      const gasite = c.filter((x) => areTema(x.text, tema));
      if (gasite.length >= PRAG[tema]) adauga({ tip: tema, post_id: p.post_id, t: gasite[PRAG[tema] - 1].t });
    }
    const suspecte = gasesteCoordonate(c);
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
  return out.sort((a, b) => a.t - b.t);
}

export function dovezi(data, alerta, t) {
  const c = data.comments.filter((x) => x.post_id === alerta.post_id && x.t <= t);
  if (alerta.tip === "coordonat") {
    const s = gasesteCoordonate(c);
    return c.filter((x) => s.has(x.comment_id));
  }
  if (TEME[alerta.tip]) return c.filter((x) => areTema(x.text, alerta.tip));
  return alerta.tip === "crestere" ? c.filter((x) => x.t >= alerta.t - 6 * ORA) : [];
}
