// Săgeți, spațiu sau click. Adresa ține minte slide-ul, ca o reîncărcare să nu te ducă la început.
const slide = [...document.querySelectorAll("section")];
let n = 0;
function arata(k) {
  n = Math.max(0, Math.min(slide.length - 1, k));
  slide.forEach((s, i) => s.classList.toggle("acum", i === n));
  history.replaceState(null, "", `#${n + 1}`);
}
addEventListener("keydown", (e) => {
  if (["ArrowRight", "PageDown", " ", "Enter"].includes(e.key)) { e.preventDefault(); arata(n + 1); }
  else if (["ArrowLeft", "PageUp"].includes(e.key)) { e.preventDefault(); arata(n - 1); }
  else if (e.key === "Home") arata(0);
  else if (e.key === "End") arata(slide.length - 1);
});
addEventListener("click", (e) => arata(n + (e.clientX < innerWidth / 3 ? -1 : 1)));
addEventListener("hashchange", () => arata(Number(location.hash.slice(1)) - 1 || 0));
arata(Number(location.hash.slice(1)) - 1 || 0);
