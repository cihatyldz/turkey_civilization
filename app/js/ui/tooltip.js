// Fare altındaki altıgenin özeti.

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";

const tip = () => $("#tooltip");

export function showCellTooltip(sx, sy, i, ctx) {
  const { world, provinces, lens } = ctx;
  const w = world.water[i], o = world.owner[i];
  let title, lines = [];
  if (w === 1) {
    title = "Deniz";
    if (world.elev[i] < -5) lines.push(`Derinlik ≈ ${fmt.m(-world.elev[i])}`);
  } else {
    const p = o >= 0 ? provinces[o] : null;
    title = p ? `${p.name} <span class="muted">${p.plate}</span>` : "Yurt dışı";
    if (w === 2) lines.push(esc(world.lake_names[world.lake[i]] || "Göl"));
    else {
      const t = world.tables.terrain[world.terrain[i]];
      if (t) lines.push(`${esc(t.name)} · ${fmt.m(world.elev[i])}`);
    }
    if (lens && p && lens.scope === "province") lines.push(`${esc(lens.name)}: <b>${esc(lensText(lens, p))}</b>`);
    if (lens && lens.scope === "cell" && w === 0) lines.push(`${esc(lens.name)}: <b>${esc(fmt.lensValue(lens, world[lens.field][i]))}</b>`);
  }
  const el = tip();
  el.innerHTML = `<div class="tt-title">${title}</div>${lines.map((l) => `<div>${l}</div>`).join("")}`;
  el.hidden = false;
  place(el, sx, sy);
}

export function lensText(lens, p) {
  if (lens.kind === "category") return p.regionName || p[lens.field];
  return fmt.lensValue(lens, p[lens.field]);
}

export function hideTooltip() {
  tip().hidden = true;
}

function place(el, sx, sy) {
  const pad = 14;
  const r = el.getBoundingClientRect();
  let x = sx + pad, y = sy + pad;
  if (x + r.width > innerWidth - 8) x = sx - r.width - pad;
  if (y + r.height > innerHeight - 8) y = sy - r.height - pad;
  el.style.transform = `translate(${Math.max(4, x)}px, ${Math.max(4, y)}px)`;
}
