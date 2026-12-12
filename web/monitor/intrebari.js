// „Ask & Buy”: întrebările din comentarii, grupate după ce trebuie să răspundă brandul. Fără DOM, ca să poată fi testate.
// Eticheta (intenție, întrebare) vine de la AI; tipul întrebării vine din regulile de mai jos, în ordinea lor.
import { normalizeaza } from "./logic.js";

export const TIPURI = [
  ["comanda", /\b(am comandat|comanda mea|nr de urmarire|am platit|coletul)\b/],
  ["livrare", /\b(livra\w*|transport(ul)?|curier|ramburs|rate|trimite(ti)? si)\b/],
  ["pret", /\b(cat (e|costa|dau|vine|face|is|sunt)|pret(ul)?|reducere|reducerea|cod(ul)?|oferta)\b/],
  ["marime", /\b(marime|marimi|marimea|stoc|culoare|culori|disponibil\w*|mai (e|sunt|aveti))\b/],
  ["unde", /\b(unde|link(ul|u)?|site|magazin(ul)?|cum (comand|cumpar|fac comanda)|gasesc|bilete?)\b/],
];

export function tipul(text, label) {
  const t = normalizeaza(text);
  // O întrebare fără intenție („ce piesă e?”) rămâne generală, chiar dacă are cuvinte ca „unde”.
  if (label === "intrebare") return "general";
  return TIPURI.find(([, tipar]) => tipar.test(t))?.[0] ?? null;
}

// Doar intenții și întrebări de la conturi nesuspecte, fără texte repetate; grupul cel mai mare e primul.
export function deRaspuns(comentarii) {
  const grupuri = new Map(), vazut = new Set();
  for (const c of comentarii) {
    if (c.flag === "suspect" || !["intentie", "intrebare"].includes(c.label)) continue;
    const tip = tipul(c.text, c.label), cheie = normalizeaza(c.text);
    if (!tip || vazut.has(cheie)) continue;
    vazut.add(cheie);
    grupuri.set(tip, [...(grupuri.get(tip) ?? []), c]);
  }
  // Întrebările generale nu aduc vânzări direct, deci stau la final.
  return [...grupuri].map(([tip, lista]) => ({ tip, lista })).sort((a, b) => (a.tip === "general") - (b.tip === "general") || b.lista.length - a.lista.length);
}
