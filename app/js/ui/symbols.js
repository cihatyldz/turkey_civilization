// "Simgeler" menüsü: harita üstü nokta ve çizgi katmanlarını açıp kapatır.

import { $, esc } from "./dom.js";

export function initSymbols(markers, onChange) {
  const btn = $("#btn-symbols");
  const pop = $("#symbols-pop");
  if (!markers.layers.length) {
    btn.hidden = true;
    return;
  }
  const groups = {};
  for (const l of markers.layers) (groups[l.group_name || "Diğer"] ||= []).push(l);
  pop.innerHTML = `<div class="sy-title">Simgeler</div>` + Object.entries(groups).map(([g, ls]) => `
    <div class="sy-group">${esc(g)}</div>
    ${ls.map((l) => `<label class="sy-item" title="${esc(l.description || "")}">
      <input type="checkbox" value="${l.id}"><span class="sy-ic" style="--c:${l.color}">${l.emoji}</span>
      ${esc(l.name)} <span class="muted">${l.kind === "point" ? l.items.length : ""}</span></label>`).join("")}`).join("");
  btn.addEventListener("click", (e) => {
    e.stopPropagation();
    pop.hidden = !pop.hidden;
    btn.setAttribute("aria-expanded", String(!pop.hidden));
  });
  pop.addEventListener("change", () => onChange([...pop.querySelectorAll("input:checked")].map((i) => i.value)));
  document.addEventListener("click", (e) => {
    if (!pop.hidden && !e.target.closest("#symbols-pop, #btn-symbols")) {
      pop.hidden = true;
      btn.setAttribute("aria-expanded", "false");
    }
  });
}

export function setSymbolsChecked(ids) {
  for (const i of document.querySelectorAll("#symbols-pop input")) i.checked = ids.includes(i.value);
  const n = ids.length;
  $("#btn-symbols .sy-count").textContent = n ? String(n) : "";
}
