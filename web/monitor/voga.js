// „În vogă”: ce subiecte cresc într-o campanie. Doar numărători, fără DOM, ca să poată fi testate.
import { normalizeaza } from "./logic.js";

const ZI = 24 * 3600e3;
export const PRAG_VOGA = 5; // sub atâtea mențiuni în fereastră nu spunem că un subiect crește
export const DIFERENTA = 3; // o diferență mai mică înseamnă stabil

export const SUBIECTE = {
  transport: /\b(autobuz|taxi|transport(ul)?|ajung acasa|plecati|plecarea|pe jos|masina)\b/,
  pret: /\b(cat (e|costa|dau)|pret|scump|400 lei)\b/,
  cumparare: /\b(unde (iau|gasesc)|link la bilete|vreau (si eu )?bilet|comandat abonamentul|luat deja bilet)\b/,
  program: /\b(cine mai canta|la ce ora|lineup)\b/,
  reclama: /\breclama\b/,
  muzica: /\b(suna live|trupa asta|ce piesa)\b/,
};

// `aparitii`: comentarii și mențiuni cu text și t; cele suspecte nu intră.
// Comparăm ultimele `fereastra` zile până la `zi` cu tot atâtea zile dinainte.
export function inVoga(aparitii, start, zi = 7, fereastra = 2) {
  const reale = aparitii.filter((a) => a.flag !== "suspect").map((a) => ({ ...a, zi: Math.min(7, Math.max(1, Math.floor((a.t - start) / ZI) + 1)) }));
  return Object.entries(SUBIECTE).map(([id, tipar]) => {
    const gasite = reale.filter((a) => a.zi <= zi && tipar.test(normalizeaza(a.text)));
    const peZile = Array.from({ length: 7 }, (_, i) => gasite.filter((a) => a.zi === i + 1).length);
    const suma = (de, la) => peZile.slice(Math.max(0, de), Math.max(0, la)).reduce((s, n) => s + n, 0);
    const acum = suma(zi - fereastra, zi), inainte = suma(zi - 2 * fereastra, zi - fereastra);
    const diferenta = acum - inainte;
    const stare = diferenta >= DIFERENTA && acum >= PRAG_VOGA ? "creste" : diferenta <= -DIFERENTA ? "scade" : "stabil";
    return { id, gasite, peZile, acum, inainte, diferenta, stare };
  }).filter((s) => s.gasite.length).sort((a, b) => b.diferenta - a.diferenta || b.acum - a.acum);
}
