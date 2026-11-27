// İl karşılaştırma: iki ili yan yana gösteren panel.

import { METRICS, TERRAIN_COLORS, terrainShares } from "../metrics.js";
import { $, esc } from "./dom.js";
import { radarSvg } from "./radar.js";

export function openDuelPanel(a, b, ctx) {
  const { nation, world, onClose, onSwap, onCard, onLink } = ctx;
  const color = (p) => nation.regions.find((r) => r.id === p.region)?.color || "#888";
  const side = (p) => `
    <div class="duel-side" style="--rc:${color(p)}">
      <div class="pn-plate">${esc(p.plate)}</div>
      <div class="duel-name">${esc(p.name)}</div>
      <div class="pn-sub">${esc(p.regionName)}</div>
    </div>`;
  const rows = METRICS.filter((m) => m.get(a) != null && m.get(b) != null).map((m) => {
    const va = m.get(a), vb = m.get(b);
    const share = va + vb > 0 ? va / (va + vb) : 0.5;
    const win = va === vb ? 0 : va > vb ? -1 : 1;
    return `
      <div class="duel-row">
        <div class="duel-label">${m.emoji} ${esc(m.label)}</div>
        <div class="duel-vals">
          <span class="${win < 0 ? "win" : ""}">${esc(m.fmt(va))}</span>
          <span class="${win > 0 ? "win" : ""}">${esc(m.fmt(vb))}</span>
        </div>
        <div class="duel-bar" title="${esc(a.name)} %${Math.round(share * 100)}">
          <i style="flex:${share};background:${color(a)}"></i><i style="flex:${1 - share};background:${color(b)}"></i>
        </div>
      </div>`;
  }).join("");
  const terrain = (p) => `<div class="terrain-bar" title="${esc(p.name)}">${terrainShares(p, world)
    .map((t) => `<span style="flex:${t.share};background:${t.color}" title="${esc(t.name)}"></span>`).join("")}</div>`;

  const el = $("#panel");
  el.innerHTML = `
    <header class="duel-head">
      ${side(a)}<div class="duel-vs" aria-hidden="true">⚔</div>${side(b)}
      <button class="icon-btn duel-close" data-close aria-label="Karşılaştırmayı kapat">✕</button>
    </header>
    <div class="pn-body">
      <div class="pn-actions">
        <button class="btn" data-swap>⇄ Yer değiştir</button>
        <button class="btn" data-card>🖼️ Kart indir</button>
        <button class="btn" data-link>🔗 Bağlantı</button>
      </div>
      <h3>Profil</h3>
      ${radarSvg(a, b, color(a), color(b) === color(a) ? "#bfe3ff" : color(b))}
      ${rows}
      <h3>Yer şekli</h3>
      <div class="duel-terrain"><span>${esc(a.name)}</span>${terrain(a)}<span>${esc(b.name)}</span>${terrain(b)}</div>
      <ul class="terrain-legend">${world.tables.terrain.map((t) => `<li><i style="background:${TERRAIN_COLORS[t.key]}"></i>${esc(t.name)}</li>`).join("")}</ul>
      <p class="pn-foot">Çubuklar iki ilin toplamı içindeki payı gösterir; altın renkli değer daha büyük olandır.</p>
    </div>`;
  el.hidden = false;
  el.querySelector("[data-close]").onclick = onClose;
  el.querySelector("[data-swap]").onclick = onSwap;
  el.querySelector("[data-card]").onclick = onCard;
  el.querySelector("[data-link]").onclick = onLink;
}
