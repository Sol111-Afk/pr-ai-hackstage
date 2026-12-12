const $ = (id) => document.getElementById(id);
const ETICHETE = [
  ["intentie", "Intenție", "vrea să ia, să meargă sau a luat"],
  ["intrebare", "Întrebare", "fără legătură cu cumpăratul"],
  ["pozitiv", "Pozitiv", "laudă, entuziasm"],
  ["plangere", "Plângere", "critică, ironie, problemă"],
  ["neutru", "Neutru", "restul"],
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
  $("stare").textContent = `${n} din ${texte.length}, dintre care ${neclare} neclare`;
  $("sari").disabled = gata;
  $("inapoi").disabled = i === 0;
}
function pune(e) {
  if (i >= texte.length) return;
  facute[texte[i]] = e;
  salveaza();
  i++;
  arata();
}
const inapoi = () => { if (i > 0) { i--; arata(); } };

ETICHETE.forEach(([id, nume, ajutor], k) => {
  const b = document.createElement("button");
  const mic = document.createElement("small");
  mic.textContent = ajutor;
  b.type = "button";
  b.dataset.e = id;
  b.append(`${k + 1}. ${nume}`, mic);
  b.onclick = () => pune(id);
  $("etichete").append(b);
});
$("sari").onclick = () => pune(NECLAR);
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
  if (e.key >= "1" && e.key <= "5") pune(ETICHETE[e.key - 1][0]);
  else if (e.key === "0") pune(NECLAR);
  else if (e.key === "ArrowLeft") inapoi();
});
incarca();
