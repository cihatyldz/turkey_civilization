// Lens çubuğu ve gösterge (legend).

import { css, ramp } from "../color.js";
import * as fmt from "../format.js";
import { lensDomain, RAMPS } from "../render/palette.js";
import { $, esc } from "./dom.js";

const TERRAIN_LENS = { id: "terrain", name: "Arazi", emoji: "🗺️" };

export function initLensDock(lenses, onPick) {
  const all = [TERRAIN_LENS, ...lenses];
  $("#lens-dock").innerHTML = all.map((l) =>
    `<button class="lens-btn" data-lens="${l.id}" title="${esc(l.description || "Arazi görünümü: dağlar, tepeler, platolar ve ovalar")}">
      <span aria-hidden="true">${l.emoji}</span><span class="lens-name">${esc(l.name)}</span></button>`).join("");
  $("#lens-dock").addEventListener("click", (e) => {
    const b = e.target.closest("[data-lens]");
    if (b) onPick(b.dataset.lens === "terrain" ? null : b.dataset.lens);
  });
  return all.map((l) => l.id);
}

export function setActiveLens(id) {
  for (const b of document.querySelectorAll("#lens-dock [data-lens]")) {
    b.setAttribute("aria-pressed", String(b.dataset.lens === (id || "terrain")));
  }
}

export function renderLegend(lens, ctx) {
  const el = $("#legend");
  if (!lens) {
    const terr = ctx.world.tables.terrain;
    const colors = { mountain: "#8c806f", hills: "#a19a5f", plateau: "#c4ad6e", plain: "#8fae5a" };
    el.innerHTML = `<div class="lg-title">Arazi</div>
      <ul class="lg-cats">${terr.map((t) => `<li title="${esc(t.rule)}"><i style="background:${colors[t.key]}"></i>${esc(t.name)}</li>`).join("")}
      <li><i style="background:#5aa7c9"></i>Göl</li><li><i class="foreign"></i>Yurt dışı</li></ul>`;
    el.hidden = false;
    return;
  }
  if (lens.kind === "category") {
    el.innerHTML = `<div class="lg-title">${esc(lens.name)}</div>
      <ul class="lg-cats">${ctx.nation.regions.map((r) => `<li><i style="background:${r.color}"></i>${esc(r.name)} <span class="muted">${r.provinces}</span></li>`).join("")}</ul>`;
    el.hidden = false;
    return;
  }
  const { lo, hi } = lensDomain(lens, ctx.world, ctx.provinces);
  const stops = RAMPS[lens.ramp] || RAMPS.people;
  const grad = Array.from({ length: 11 }, (_, k) => css(ramp(stops, k / 10))).join(",");
  el.innerHTML = `<div class="lg-title">${esc(lens.name)} <span class="muted">${esc(lens.unit || "")}</span></div>
    <div class="lg-ramp" style="background:linear-gradient(90deg,${grad})"></div>
    <div class="lg-ticks"><span>${esc(fmt.lensValue({ ...lens, unit: "" }, lo))}</span>
      <span class="muted">${lens.scale === "log" ? "log ölçek" : lens.scale === "sqrt" ? "karekök ölçek" : ""}</span>
      <span>${esc(fmt.lensValue({ ...lens, unit: "" }, hi))}</span></div>
    <p class="lg-desc">${esc(lens.description)}</p>`;
  el.hidden = false;
}
