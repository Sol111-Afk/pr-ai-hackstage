const $ = (id) => document.getElementById(id);
const ETICHETE = [
  ["intentie", "Intenție", "vrea să cumpere sau să meargă, ori a luat deja", "1"],
  ["intrebare", "Întrebare", "e curios, dar nu de cumpărat", "2"],
  ["pozitiv", "Pozitiv", "laudă sau se bucură", "3"],
  ["plangere", "Plângere", "se plânge, critică sau face mișto", "4"],
  ["neutru", "Neutru", "nimic din cele de sus", "5"],
  ["neclar", "Nu e clar", "nu mă pot hotărî, îl sar", "0"],
];
const NECLAR = "neclar";

// Ordine amestecată, dar aceeași pentru amândoi.
function amesteca(lista) {
  let s = 2026;
  const r = () => ((s = (s * 1103515245 + 12345) % 2147483648) / 2147483648);
  const a = [...lista];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

const raspuns = await fetch("candidati.txt");
const texte = amesteca((await raspuns.text()).split("\n").map((t) => t.trim()).filter(Boolean));
let i = 0, facute = {};
const cheie = () => `prai-etichete-${$("cine").value}`;
const salveaza = () => localStorage.setItem(cheie(), JSON.stringify(facute));

function incarca() {
  facute = JSON.parse(localStorage.getItem(cheie()) ?? "{}");
  i = texte.findIndex((t) => !facute[t]);
  if (i < 0) i = texte.length;
  arata();
}
function arata() {
  const gata = i >= texte.length;
  $("comentariu").textContent = gata ? "Gata. Descarcă fișierul CSV." : texte[i];
  document.querySelectorAll("#etichete button").forEach((b) => {
    b.disabled = gata;
    b.setAttribute("aria-pressed", !gata && facute[texte[i]] === b.dataset.e);
  });
  const n = texte.filter((t) => facute[t]).length, neclare = texte.filter((t) => facute[t] === NECLAR).length;
  $("bara").value = n / texte.length;
  const mare = document.createElement("b");
  mare.textContent = n;
  $("stare").replaceChildren(mare, `din ${texte.length} etichetate${neclare ? `, ${neclare} neclare` : ""}`);
  $("inapoi").disabled = i === 0;
}
// Ultimul comentariu rămâne sus, ștampilat, ca să observi o tastă greșită.
function stampileaza(text, e) {
  const s = $("ultimul-stampila");
  $("ultimul-text").textContent = text;
  s.textContent = ETICHETE.find(([id]) => id === e)[1];
  s.className = e;
  s.hidden = false;
  void s.offsetWidth;
  s.classList.add("cade");
}
function pune(e) {
  if (i >= texte.length) return;
  stampileaza(texte[i], e);
  facute[texte[i]] = e;
  salveaza();
  i++;
  arata();
}
const inapoi = () => { if (i > 0) { i--; arata(); } };

for (const [id, nume, ajutor, tasta] of ETICHETE) {
  const b = document.createElement("button");
  b.type = "button";
  b.dataset.e = id;
  for (const [tag, text] of [["kbd", tasta], ["b", nume], ["span", ajutor]]) b.append(Object.assign(document.createElement(tag), { textContent: text }));
  b.onclick = () => pune(id);
  $("etichete").append(b);
}
$("inapoi").onclick = inapoi;
$("cine").onchange = () => { $("cine").blur(); incarca(); };
$("descarca").onclick = () => {
  const csv = (s) => `"${s.replaceAll('"', '""')}"`;
  const randuri = texte.filter((t) => facute[t]).map((t) => `${csv(t)},${facute[t]}`);
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([["text,label", ...randuri].join("\n") + "\n"], { type: "text/csv" }));
  a.download = `etichete_${$("cine").value}.csv`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
addEventListener("keydown", (e) => {
  if (e.target.matches("select") || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  const ales = ETICHETE.find(([, , , tasta]) => tasta === e.key);
  if (ales) pune(ales[0]);
  else if (e.key === "ArrowLeft") inapoi();
});
incarca();
