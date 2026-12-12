import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { parseCSV, pregateste, gasesteCoordonate, intentie, alerte, platformaLa, dovezi, areTema, cuDecizii, consecinta } from "./logic.js";

const citeste = (n) => parseCSV(readFileSync(new URL(`campanie/${n}.csv`, import.meta.url), "utf8"));
const reguli = JSON.parse(readFileSync(new URL("campanie/reguli.json", import.meta.url), "utf8"));
const data = pregateste({ posts: citeste("posts"), comments: citeste("comments"), metrics: citeste("metrics"), mentions: citeste("mentions"), reguli });
const final = Math.max(...data.metrics.map((m) => m.t));
const c = (i, text, min, username = `u${i}`) => ({ comment_id: `c${i}`, text, username, t: min * 60e3 });

test("CSV cu virgule și ghilimele", () => {
  assert.deepEqual(parseCSV('a,b\n"x, ""y""",2\n'), [{ a: 'x, "y"', b: "2" }]);
});
test("8 conturi cu același text într-o oră sunt suspecte", () => {
  assert.equal(gasesteCoordonate(Array.from({ length: 8 }, (_, i) => c(i, "De unde iau bilete?", i))).size, 8);
});
test("un singur cont, texte scurte sau timp lung nu sunt un val coordonat", () => {
  assert.equal(gasesteCoordonate(Array.from({ length: 8 }, (_, i) => c(i, "de unde iau bilete", i, "x"))).size, 0);
  assert.equal(gasesteCoordonate(Array.from({ length: 20 }, (_, i) => c(i, "cea mai tare", i))).size, 0);
  assert.equal(gasesteCoordonate(Array.from({ length: 20 }, (_, i) => c(i, "de unde iau bilete", i * 30))).size, 0);
});
test("temele prind româna fără diacritice", () => {
  assert.ok(areTema("cat e biletu", "pret"));
  assert.ok(areTema("Cât costă?", "pret"));
  assert.ok(!areTema("ce bine suna", "pret"));
});
test("cifra conservatoare scoate exact cele 60 de comentarii din val", () => {
  const r = intentie(data, final);
  assert.equal(r.suspecte.size, 60);
  assert.equal(r.brut - r.conservator, 60);
});
test("înainte de val, brut și conservator sunt egale", () => {
  const r = intentie(data, Date.parse("2026-06-06T05:00:00"));
  assert.equal(r.brut, r.conservator);
});
test("apar toate cele șase tipuri de alertă, fiecare cu dovezi la momentul ei", () => {
  const a = alerte(data);
  assert.deepEqual(new Set(a.map((x) => x.tip)), new Set(["marcaj", "pret", "transport", "coordonat", "crestere", "raspandire"]));
  for (const x of a) if (!["marcaj", "crestere", "raspandire"].includes(x.tip)) assert.ok(dovezi(data, x, x.t).length >= 8, x.id);
});
test("Instagram arată ora ultimei citiri, nu ora curentă", () => {
  const t = Date.parse("2026-06-03T20:00:00");
  assert.equal(platformaLa(data, "instagram", t).actualizat, Date.parse("2026-06-03T00:00:00"));
});
test("subiectul e răspândit abia la a treia sursă", () => {
  const a = alerte(data).find((x) => x.tip === "raspandire");
  assert.equal(new Set(dovezi(data, a, a.t).map((m) => m.source)).size, 3);
  assert.equal(new Set(dovezi(data, a, a.t - 1).map((m) => m.source)).size, 2);
});
test("steagurile din backend au prioritate, dar nu se aplică înainte de prag", () => {
  const rand = (i, extra) => ({ post_id: "p", ...c(i, `text diferit ${i}`, i), label: "intentie", flag: null, ...extra });
  const d = pregateste({ posts: [], metrics: [], comments: [
    ...Array.from({ length: 8 }, (_, i) => rand(i, { flag: "suspect" })), rand(20), rand(21, { flag: "mobilizare" })] });
  assert.equal(intentie(d, 6 * 60e3).conservator, 7);
  assert.equal(intentie(d, 99 * 60e3).conservator, 1);
  assert.equal(intentie(d, 99 * 60e3).brut, 10);
});
test("anunțul parteneriatului nu e o nemulțumire despre transport", () => {
  assert.ok(!areTema("NOD devine partenerul de transport al Festivalului Valul", "transport"));
  assert.ok(areTema("Transport după festival: ce spun organizatorii", "transport"));
});
test("linkurile fără legătură ies, cele nesigure așteaptă un om", () => {
  for (const m of data.toateMentiunile) assert.equal(m.relevanta, m.asteptat, m.text);
  assert.ok(data.mentions.every((m) => m.asteptat === "da"));
  assert.ok(data.lasate.every((m) => m.motiv));
});
test("decizia omului bate regula în ambele sensuri", () => {
  const scos = data.lasate[0], pastrat = data.mentions[0];
  const d = cuDecizii(data, new Map([[scos.mention_id, true], [pastrat.mention_id, false]]));
  assert.ok(d.mentions.includes(scos) && d.lasate.includes(pastrat));
  assert.equal(cuDecizii(d, new Map()).mentions.length, data.mentions.length);
});

test("consecința fiecărei alerte iese din date, la momentul ei", () => {
  for (const a of alerte(data)) for (const v of Object.values(consecinta(data, a, a.t))) assert.ok(Number.isFinite(v) && v >= 0, a.id);
  const val = alerte(data).find((a) => a.tip === "coordonat"), k = consecinta(data, val, final);
  const i = data.comments.filter((x) => x.post_id === val.post_id && x.label === "intentie").length;
  assert.equal(k.brut, i);
  assert.equal(k.brut - k.curat, 60);
});
