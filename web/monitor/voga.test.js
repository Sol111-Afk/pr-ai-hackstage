import test from "node:test";
import assert from "node:assert/strict";
import { inVoga } from "./voga.js";

const ZI = 24 * 3600e3;
const pune = (text, zi, n, extra = {}) => Array.from({ length: n }, () => ({ text, t: (zi - 1) * ZI + 1000, ...extra }));

test("subiectul care crește e primul, cu diferența față de zilele dinainte", () => {
  const [primul] = inVoga([...pune("puneți un autobuz", 2, 2), ...pune("iar taxi", 4, 9), ...pune("cât costă biletul", 2, 8)], 0, 4);
  assert.equal(primul.id, "transport");
  assert.deepEqual([primul.acum, primul.inainte, primul.stare], [9, 2, "creste"]);
});
test("comentariile suspecte nu pot pune un subiect în vogă", () => {
  assert.deepEqual(inVoga(pune("cât costă biletul", 4, 30, { flag: "suspect" }), 0, 4), []);
});
test("sub prag nu spunem că un subiect crește", () => {
  assert.equal(inVoga(pune("iar reclamă", 4, 4), 0, 4)[0].stare, "stabil");
});
test("nu se uită în zilele de după cea aleasă", () => {
  assert.deepEqual(inVoga(pune("un autobuz", 6, 10), 0, 4), []);
});
