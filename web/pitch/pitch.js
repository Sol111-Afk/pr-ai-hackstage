// Prima apăsare pornește intro-ul cu sunet (browserele blochează sunetul pornit singur), următoarea merge mai departe.
// Săgeți, spațiu sau click. Adresa ține minte slide-ul, ca o reîncărcare să nu te ducă la început.
const slide = [...document.querySelectorAll("section")];
const intro = document.getElementById("intro"), cadruFinal = document.querySelector(".intro img");
let n = 0, pornit = false;
const fix = () => { pornit = true; intro.hidden = true; cadruFinal.hidden = false; };
intro.addEventListener("error", fix);
function inainte() {
  if (n === 0 && !pornit && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    pornit = true;
    intro.play().catch(fix);
  } else arata(n + 1);
}
function arata(k) {
  n = Math.max(0, Math.min(slide.length - 1, k));
  slide.forEach((s, i) => s.classList.toggle("acum", i === n));
  if (n !== 0) { intro.pause(); intro.currentTime = 0; pornit = false; }
  history.replaceState(null, "", `#${n + 1}`);
}
addEventListener("keydown", (e) => {
  if (["ArrowRight", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); inainte(); }
  else if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); arata(n - 1); }
  else if (e.key === "Home") arata(0);
  else if (e.key === "End") arata(slide.length - 1);
});
addEventListener("click", (e) => (e.clientX < innerWidth / 3 ? arata(n - 1) : inainte()));
addEventListener("hashchange", () => arata(Number(location.hash.slice(1)) - 1 || 0));
arata(Number(location.hash.slice(1)) - 1 || 0);
if (matchMedia("(prefers-reduced-motion: reduce)").matches) fix();
