// İl panelindeki küçük zaman serisi grafikleri (SVG).

import { esc } from "./dom.js";

const W = 340, H = 64, PAD = 4;

// series: {years, values}; fmt: değer biçimi; mark: vurgulanacak yıl (zaman makinesindeki yıl)
export function sparkline(series, { label, fmt, mark, color = "#f0d58c" }) {
  const pts = series.years.map((y, k) => [y, series.values[k]]).filter(([, v]) => v != null);
  if (pts.length < 2) return "";
  const vs = pts.map(([, v]) => v);
  const lo = Math.min(...vs), hi = Math.max(...vs);
  const x = (y) => PAD + ((y - pts[0][0]) / (pts[pts.length - 1][0] - pts[0][0])) * (W - 2 * PAD);
  const yv = (v) => H - PAD - (hi === lo ? 0.5 : (v - lo) / (hi - lo)) * (H - 2 * PAD);
  const d = pts.map(([y, v], k) => `${k ? "L" : "M"}${x(y).toFixed(1)},${yv(v).toFixed(1)}`).join("");
  const area = `${d}L${x(pts[pts.length - 1][0]).toFixed(1)},${H - PAD}L${x(pts[0][0]).toFixed(1)},${H - PAD}Z`;
  const first = pts[0], last = pts[pts.length - 1];
  const change = first[1] ? last[1] / first[1] - 1 : 0;
  const m = pts.find(([y]) => y === mark);
  const sign = change >= 0 ? "+" : "−";
  return `
    <figure class="spark">
      <figcaption><span>${esc(label)}</span>
        <span class="muted">${first[0]}→${last[0]}: <b class="${change >= 0 ? "up" : "down"}">${sign}%${Math.abs(change * 100).toLocaleString("tr-TR", { maximumFractionDigits: 1 })}</b></span>
      </figcaption>
      <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="${esc(label)} ${first[0]}–${last[0]}">
        <path d="${area}" fill="${color}" fill-opacity="0.12"/>
        <path d="${d}" fill="none" stroke="${color}" stroke-width="1.8" vector-effect="non-scaling-stroke"/>
        ${m ? `<line x1="${x(m[0])}" x2="${x(m[0])}" y1="${PAD}" y2="${H - PAD}" stroke="#ece4cf" stroke-opacity="0.35" vector-effect="non-scaling-stroke"/>
               <circle cx="${x(m[0])}" cy="${yv(m[1])}" r="3" fill="${color}"/>` : ""}
      </svg>
      <div class="spark-ends"><span>${esc(fmt(first[1]))}</span>${m && m !== last ? `<span class="muted">${m[0]}: ${esc(fmt(m[1]))}</span>` : ""}<span>${esc(fmt(last[1]))}</span></div>
    </figure>`;
}
