import test from "node:test";
import assert from "node:assert/strict";
import { tipul, deRaspuns } from "./intrebari.js";

test("recunoaște ce trebuie să răspundă brandul", () => {
  assert.equal(tipul("cât costă hanoracul?", "intentie"), "pret");
  assert.equal(tipul("mai aveți mărimea M?", "intentie"), "marime");
  assert.equal(tipul("livrați și în Iași", "intentie"), "livrare");
  assert.equal(tipul("cât e transportul?", "intentie"), "livrare");
  assert.equal(tipul("de unde îl iau", "intentie"), "unde");
  assert.equal(tipul("am comandat luni, când ajunge?", "intentie"), "comanda");
});
test("întrebarea fără intenție rămâne generală", () => {
  assert.equal(tipul("unde ai filmat?", "intrebare"), "general");
});
test("nu propune răspunsuri la boți, laude sau texte repetate", () => {
  const g = deRaspuns([
    { text: "cât costă?", label: "intentie" }, { text: "Cat costa??", label: "intentie" },
    { text: "link?", label: "intentie", flag: "suspect" }, { text: "super tare", label: "pozitiv" },
  ]);
  assert.deepEqual(g.map((x) => [x.tip, x.lista.length]), [["pret", 1]]);
});
test("întrebările generale stau după cele de cumpărare", () => {
  const g = deRaspuns([{ text: "ce piesă e?", label: "intrebare" }, { text: "ce cameră ai?", label: "intrebare" }, { text: "link?", label: "intentie" }]);
  assert.deepEqual(g.map((x) => x.tip), ["unde", "general"]);
});
