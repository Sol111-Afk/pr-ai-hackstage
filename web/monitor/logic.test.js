import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { parseCSV, pregateste, gasesteCoordonate, intentie, alerte, platformaLa, dovezi, areTema } from "./logic.js";

const citeste = (n) => parseCSV(readFileSync(new URL(`campanie/${n}.csv`, import.meta.url), "utf8"));
const data = pregateste({ posts: citeste("posts"), comments: citeste("comments"), metrics: citeste("metrics") });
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
test("apar toate cele cinci tipuri de alertă, fiecare cu dovezi la momentul ei", () => {
  const a = alerte(data);
  assert.deepEqual(new Set(a.map((x) => x.tip)), new Set(["marcaj", "pret", "transport", "coordonat", "crestere"]));
  for (const x of a) if (!["marcaj", "crestere"].includes(x.tip)) assert.ok(dovezi(data, x, x.t).length >= 8, x.id);
});
test("Instagram arată ora ultimei citiri, nu ora curentă", () => {
  const t = Date.parse("2026-06-03T20:00:00");
  assert.equal(platformaLa(data, "instagram", t).actualizat, Date.parse("2026-06-03T00:00:00"));
});
