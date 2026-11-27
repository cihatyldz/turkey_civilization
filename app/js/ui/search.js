// İl arama: ada ya da plaka koduna göre ("34", "izmir", "kahraman").

import { $, esc, searchKey } from "./dom.js";

export function initSearch(provinces, onSelect) {
  const input = $("#search-input");
  const list = $("#search-results");
  const keys = provinces.map((p) => searchKey(p.name));
  let items = [], active = 0;

  function render() {
    const q = searchKey(input.value.trim());
    if (!q) { list.hidden = true; input.setAttribute("aria-expanded", "false"); return; }
    items = provinces
      .map((p, i) => ({ p, i, score: p.plate === q.padStart(2, "0") ? 0 : keys[i].startsWith(q) ? 1 : keys[i].includes(q) ? 2 : 9 }))
      .filter((x) => x.score < 9)
      .sort((a, b) => a.score - b.score || b.p.population - a.p.population)
      .slice(0, 8);
    active = 0;
    list.innerHTML = items.length
      ? items.map((x, k) => `<div role="option" class="sr-item" data-k="${k}" aria-selected="${k === active}">
          <span class="sr-plate">${x.p.plate}</span>${esc(x.p.name)}</div>`).join("")
      : `<div class="sr-empty">Sonuç yok</div>`;
    list.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function pick(k) {
    const x = items[k];
    if (!x) return;
    onSelect(x.i);
    input.value = "";
    list.hidden = true;
    input.blur();
  }

  input.addEventListener("input", render);
  input.addEventListener("keydown", (e) => {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      active = (active + (e.key === "ArrowDown" ? 1 : items.length - 1)) % Math.max(1, items.length);
      list.querySelectorAll(".sr-item").forEach((el, k) => el.setAttribute("aria-selected", String(k === active)));
    } else if (e.key === "Enter") pick(active);
    else if (e.key === "Escape") { input.value = ""; render(); input.blur(); }
  });
  list.addEventListener("mousedown", (e) => {
    const el = e.target.closest("[data-k]");
    if (el) { e.preventDefault(); pick(Number(el.dataset.k)); }
  });
  input.addEventListener("blur", () => setTimeout(() => (list.hidden = true), 120));
}
