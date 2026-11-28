// İlçe sınırları ve adları (yakın görünümde) ve memleket okları (seçili ilin hemşehrilerinin yaşadığı iller).

import { CORNERS } from "../hex.js";
import * as fmt from "../format.js";

export function buildDistrictEdges(grid, world) {
  const d = world.district, o = world.owner, R = grid.radius;
  const seg = [];
  if (!d) return new Float32Array(0);
  for (let i = 0; i < grid.size; i++) {
    if (d[i] < 0) continue;
    for (let k = 0; k < 3; k++) { // her kenar bir kez (komşu k ve k+3 simetrik)
      const n = grid.neighbor(i, k);
      if (n < 0 || d[n] < 0 || d[n] === d[i] || o[n] !== o[i]) continue; // il sınırları zaten çiziliyor
      const x = grid.cx[i], y = grid.cy[i];
      seg.push(x + CORNERS[k][0] * R, y + CORNERS[k][1] * R, x + CORNERS[(k + 1) % 6][0] * R, y + CORNERS[(k + 1) % 6][1] * R);
    }
  }
  return new Float32Array(seg);
}

export function drawDistrictEdges(ctx, cam, dpr, seg, rpx) {
  if (rpx < 7 || !seg.length) return;
  const s = cam.scale;
  ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cam.w / 2 - cam.cx * s), dpr * (cam.h / 2 - cam.cy * s));
  ctx.beginPath();
  for (let j = 0; j < seg.length; j += 4) { ctx.moveTo(seg[j], seg[j + 1]); ctx.lineTo(seg[j + 2], seg[j + 3]); }
  ctx.strokeStyle = `rgba(30,22,12,${Math.min(0.45, (rpx - 7) / 12 + 0.15)})`;
  ctx.lineWidth = 0.8 / s;
  ctx.setLineDash([3 / s, 3 / s]);
  ctx.stroke();
  ctx.setLineDash([]);
}

export function drawDistrictLabels(ctx, cam, dpr, districts, rpx, avoid) {
  if (rpx < 12 || !districts) return;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  const placed = avoid.map((b) => ({ ...b }));
  const list = districts.filter((d) => {
    const [sx, sy] = cam.toScreen(d.x, d.y);
    return sx > -60 && sy > -20 && sx < cam.w + 60 && sy < cam.h + 20;
  }).sort((a, b) => (b.population || 0) - (a.population || 0));
  for (const d of list) {
    const [sx, sy] = cam.toScreen(d.x, d.y);
    const name = d.name.replace(/ Merkez$/, " Mrk.");
    const pop = fmt.compact(d.population || 0);
    ctx.font = "600 10.5px Inter, system-ui, sans-serif";
    const w = Math.max(ctx.measureText(name).width, ctx.measureText(pop).width) + 6;
    const box = { x: sx - w / 2, y: sy - 12, w, h: 24 };
    if (placed.some((b) => box.x < b.x + b.w && b.x < box.x + box.w && box.y < b.y + b.h && b.y < box.y + box.h)) continue;
    placed.push(box);
    ctx.lineWidth = 3;
    ctx.lineJoin = "round";
    ctx.strokeStyle = "rgba(14,16,20,0.8)";
    ctx.fillStyle = "#f1e8d2";
    ctx.strokeText(name, sx, sy - 5);
    ctx.fillText(name, sx, sy - 5);
    ctx.font = "500 9.5px Inter, system-ui, sans-serif";
    ctx.fillStyle = "#d9bf7a";
    ctx.strokeText(pop, sx, sy + 7);
    ctx.fillText(pop, sx, sy + 7);
  }
}

// Seçili ilden hemşehrilerin en çok yaşadığı illere kavisli oklar.
export function drawRegistryArrows(ctx, cam, dpr, provinces, matrix, origin, top = 10) {
  if (origin < 0 || !matrix) return;
  const row = matrix[origin];
  const dests = row.map((v, j) => ({ j, v })).filter((d) => d.j !== origin && d.v > 0).sort((a, b) => b.v - a.v).slice(0, top);
  if (!dests.length) return;
  const vmax = dests[0].v;
  const [ox, oy] = cam.toScreen(provinces[origin].capital.x, provinces[origin].capital.y);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  for (const { j, v } of [...dests].reverse()) {
    const [tx, ty] = cam.toScreen(provinces[j].capital.x, provinces[j].capital.y);
    const mx = (ox + tx) / 2, my = (oy + ty) / 2, dx = tx - ox, dy = ty - oy;
    const cxp = mx - dy * 0.18, cyp = my + dx * 0.18; // kavis
    const w = 1.5 + 6 * Math.sqrt(v / vmax);
    ctx.beginPath();
    ctx.moveTo(ox, oy);
    ctx.quadraticCurveTo(cxp, cyp, tx, ty);
    ctx.strokeStyle = "rgba(20,12,6,0.6)";
    ctx.lineWidth = w + 2.5;
    ctx.stroke();
    ctx.strokeStyle = "rgba(240,213,140,0.9)";
    ctx.lineWidth = w;
    ctx.stroke();
    // ok ucu
    const ang = Math.atan2(ty - cyp, tx - cxp), a = 8 + w;
    ctx.beginPath();
    ctx.moveTo(tx, ty);
    ctx.lineTo(tx - a * Math.cos(ang - 0.4), ty - a * Math.sin(ang - 0.4));
    ctx.lineTo(tx - a * Math.cos(ang + 0.4), ty - a * Math.sin(ang + 0.4));
    ctx.closePath();
    ctx.fillStyle = "#f0d58c";
    ctx.fill();
    ctx.font = "600 11px Inter, system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.lineWidth = 3;
    ctx.strokeStyle = "rgba(14,16,20,0.85)";
    const label = fmt.compact(v);
    ctx.strokeText(label, tx + 8, ty - 12);
    ctx.fillStyle = "#ffe9b0";
    ctx.fillText(label, tx + 8, ty - 12);
  }
}
