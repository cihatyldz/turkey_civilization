// Yıl kaydırıcısı: zaman destekli bir lens açıkken görünür.

import { $ } from "./dom.js";

export function initTimebar({ onYear, onPlay }) {
  const el = $("#timebar");
  el.innerHTML = `
    <button class="btn btn-icon tb-play" data-play aria-label="Oynat" title="Oynat / durdur (boşluk)">▶</button>
    <div class="tb-year" aria-live="polite"></div>
    <input class="tb-range" type="range" step="1" aria-label="Yıl">
    <div class="tb-ends"><span data-min></span><span data-max></span></div>`;
  const range = el.querySelector(".tb-range");
  range.addEventListener("input", () => onYear(Number(range.value)));
  el.querySelector("[data-play]").addEventListener("click", onPlay);
}

export function renderTimebar(years, year, playing) {
  const el = $("#timebar");
  document.body.classList.toggle("has-timebar", !!years);
  if (!years) {
    el.hidden = true;
    return;
  }
  el.hidden = false;
  const range = el.querySelector(".tb-range");
  range.min = years[0];
  range.max = years[years.length - 1];
  range.value = year;
  el.querySelector(".tb-year").textContent = year;
  el.querySelector("[data-min]").textContent = years[0];
  el.querySelector("[data-max]").textContent = years[years.length - 1];
  const play = el.querySelector("[data-play]");
  play.textContent = playing ? "❚❚" : "▶";
  play.setAttribute("aria-label", playing ? "Durdur" : "Oynat");
}
