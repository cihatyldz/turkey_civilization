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

// İklim grafiği: aylık yağış çubukları ve sıcaklık çizgisi (12 ay).
export function climograph(m) {
  if (!m) return "";
  const W = 340, H = 92, L = 22, R = 22, T = 8, B = 16;
  const bw = (W - L - R) / 12;
  const pmax = Math.max(60, ...m.p);
  const tlo = Math.min(0, ...m.t), thi = Math.max(25, ...m.t);
  const x = (k) => L + bw * k + bw / 2;
  const yp = (v) => H - B - (v / pmax) * (H - T - B);
  const yt = (v) => H - B - ((v - tlo) / (thi - tlo)) * (H - T - B);
  const months = "OŞMNMHTAEEKA";
  const bars = m.p.map((v, k) => `<rect x="${(x(k) - bw * 0.32).toFixed(1)}" y="${yp(v).toFixed(1)}" width="${(bw * 0.64).toFixed(1)}" height="${(H - B - yp(v)).toFixed(1)}" fill="#3f8fb0" fill-opacity="0.75"><title>${v} mm</title></rect>`).join("");
  const line = m.t.map((v, k) => `${k ? "L" : "M"}${x(k).toFixed(1)},${yt(v).toFixed(1)}`).join("");
  const zero = tlo < 0 ? `<line x1="${L}" x2="${W - R}" y1="${yt(0)}" y2="${yt(0)}" stroke="#9fd0d9" stroke-opacity="0.35" stroke-dasharray="3 3"/>` : "";
  const labels = [...months].map((c, k) => `<text x="${x(k)}" y="${H - 3}" text-anchor="middle" class="cg-label">${c}</text>`).join("");
  return `<figure class="spark"><figcaption><span>Aylık iklim</span><span class="muted"><b style="color:#3f8fb0">▮</b> yağış (mm) · <b style="color:#f0a35a">—</b> sıcaklık (°C)</span></figcaption>
    <svg viewBox="0 0 ${W} ${H}" class="climograph" role="img" aria-label="Aylık yağış ve sıcaklık">
      ${bars}${zero}<path d="${line}" fill="none" stroke="#f0a35a" stroke-width="2"/>
      ${m.t.map((v, k) => `<circle cx="${x(k)}" cy="${yt(v)}" r="2.2" fill="#f0a35a"><title>${v} °C</title></circle>`).join("")}
      <text x="2" y="${T + 6}" class="cg-label">${pmax}</text><text x="${W - 2}" y="${T + 6}" text-anchor="end" class="cg-label">${Math.round(thi)}°</text>
      <text x="${W - 2}" y="${H - B}" text-anchor="end" class="cg-label">${Math.round(tlo)}°</text>
      ${labels}
    </svg></figure>`;
}
