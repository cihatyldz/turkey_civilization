// Karşılaştırma için radar grafiği (SVG): her eksen 81 il içindeki yüzdelik (sıra tabanlı, 0-1).

import { esc } from "./dom.js";

const AXES = [
  { key: "population", label: "Nüfus" },
  { key: "gdp_pc_eur", label: "Kişi başı GSYH" },
  { key: "density", label: "Yoğunluk" },
  { key: "forest_pct", label: "Orman" },
  { key: "crop_pct", label: "Tarım" },
  { key: "quakes_m5", label: "Deprem" },
];

export function radarSvg(a, b, colorA, colorB, n = 81) {
  const S = 300, C = S / 2, R = 104;
  const axes = AXES.filter((ax) => a.ranks[ax.key] != null && b.ranks[ax.key] != null);
  const pt = (k, v) => {
    const ang = -Math.PI / 2 + (k / axes.length) * Math.PI * 2;
    return [C + Math.cos(ang) * R * v, C + Math.sin(ang) * R * v];
  };
  const score = (p, ax) => (n - p.ranks[ax.key]) / (n - 1); // 1. sıra → 1
  const poly = (p) => axes.map((ax, k) => pt(k, score(p, ax)).map((v) => v.toFixed(1)).join(",")).join(" ");
  const rings = [0.25, 0.5, 0.75, 1].map((f) => `<polygon points="${axes.map((_, k) => pt(k, f).join(",")).join(" ")}" class="rd-ring"/>`).join("");
  const spokes = axes.map((ax, k) => {
    const [x, y] = pt(k, 1), [lx, ly] = pt(k, 1.22);
    return `<line x1="${C}" y1="${C}" x2="${x}" y2="${y}" class="rd-ring"/>
      <text x="${lx}" y="${ly}" text-anchor="middle" dominant-baseline="middle" class="rd-label">${esc(ax.label)}</text>`;
  }).join("");
  return `<svg viewBox="0 0 ${S} ${S}" class="radar" role="img" aria-label="${esc(a.name)} ve ${esc(b.name)} radar grafiği">
    ${rings}${spokes}
    <polygon points="${poly(a)}" fill="${colorA}" fill-opacity="0.28" stroke="${colorA}" stroke-width="2"/>
    <polygon points="${poly(b)}" fill="${colorB}" fill-opacity="0.22" stroke="${colorB}" stroke-width="2" stroke-dasharray="5 3"/>
  </svg>
  <p class="pn-foot">Her eksen 81 il içindeki sıradır: dışa doğru daha yüksek (ör. en kalabalık il en dışta).</p>`;
}
