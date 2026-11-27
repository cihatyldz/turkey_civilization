// Arazi simgeleri (yakın görünümde): dağlar ve tepeler. Dünya dönüşümü altında, hücre merkezine göre çizilir.

import { noise } from "../color.js";

export function drawMountain(ctx, x, y, r, i, snowy) {
  const j = noise(i) - 0.5;
  const peaks = noise(i + 3) > 0.45 ? 2 : 1;
  for (let p = 0; p < peaks; p++) {
    const s = r * (p === 0 ? 0.62 : 0.44);
    const px = x + (peaks === 2 ? (p === 0 ? -0.18 : 0.3) * r : j * 0.2 * r);
    const by = y + r * (p === 0 ? 0.38 : 0.42);
    const ty = by - s * 1.15;
    // aydınlık (sol) ve gölge (sağ) yüzler
    ctx.fillStyle = "rgba(236,226,206,0.92)";
    ctx.beginPath(); ctx.moveTo(px - s, by); ctx.lineTo(px, ty); ctx.lineTo(px + s * 0.1, by); ctx.closePath(); ctx.fill();
    ctx.fillStyle = "rgba(92,78,64,0.95)";
    ctx.beginPath(); ctx.moveTo(px + s * 0.1, by); ctx.lineTo(px, ty); ctx.lineTo(px + s, by); ctx.closePath(); ctx.fill();
    if (snowy) {
      ctx.fillStyle = "#fbfbf7";
      ctx.beginPath();
      ctx.moveTo(px, ty); ctx.lineTo(px - s * 0.34, ty + s * 0.4); ctx.lineTo(px - s * 0.08, ty + s * 0.3);
      ctx.lineTo(px + s * 0.06, ty + s * 0.42); ctx.lineTo(px + s * 0.34, ty + s * 0.4); ctx.closePath(); ctx.fill();
    }
  }
}

export function drawHills(ctx, x, y, r, i) {
  const j = (noise(i + 11) - 0.5) * 0.3 * r;
  ctx.strokeStyle = "rgba(70,62,36,0.55)";
  ctx.lineWidth = r * 0.09;
  ctx.beginPath();
  ctx.arc(x - r * 0.25 + j, y + r * 0.22, r * 0.26, Math.PI * 1.1, Math.PI * 1.9);
  ctx.moveTo(x + r * 0.52 + j, y + r * 0.02);
  ctx.arc(x + r * 0.3 + j, y + r * 0.08, r * 0.22, Math.PI * 1.1, Math.PI * 1.9);
  ctx.stroke();
}
