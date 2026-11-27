// Harita çizici: altıgenler, arazi simgeleri, kıyılar, sınırlar, vurgular, deniz ve göl adları.

import { hexPath } from "../hex.js";
import { drawHills, drawMountain, drawTrees } from "./glyphs.js";
import { LENS_BG, OCEAN_BG, SNOW_LINE } from "./palette.js";

const SEA_LABELS = [
  { name: "KARADENİZ", lon: 34.6, lat: 42.25, size: 1.0 },
  { name: "AKDENİZ", lon: 30.6, lat: 35.2, size: 1.0 },
  { name: "EGE DENİZİ", lon: 25.55, lat: 39.55, size: 0.8, vertical: true },
  { name: "Marmara Denizi", lon: 28.2, lat: 40.73, size: 0.55, minR: 9 },
];

export class MapRenderer {
  constructor({ grid, world, provinces, edges, proj }) {
    this.grid = grid;
    this.world = world;
    this.provinces = provinces;
    this.edges = edges;
    this.seaLabels = SEA_LABELS.map((s) => ({ ...s, xy: proj.toWorld(s.lon, s.lat) }));
    this.lakeLabels = lakeLabelPositions(grid, world);
    this.mountainKey = world.tables.terrain.findIndex((t) => t.key === "mountain");
    this.hillsKey = world.tables.terrain.findIndex((t) => t.key === "hills");
    this.forest = world.cover_pct?.forest || null;
  }

  draw(ctx, cam, dpr, st) {
    const { grid, world } = this;
    const s = cam.scale, R = grid.radius, rpx = R * s;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = st.terrainView ? OCEAN_BG : LENS_BG;
    ctx.fillRect(0, 0, cam.w, cam.h);

    const [x0, y0] = cam.toWorld(0, 0);
    const [x1, y1] = cam.toWorld(cam.w, cam.h);
    const { r0, r1, c0, c1 } = grid.range(x0, y0, x1, y1);
    ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cam.w / 2 - cam.cx * s), dpr * (cam.h / 2 - cam.cy * s));
    const px = 1 / s; // 1 css pikseli, dünya km cinsinden

    // 1) altıgen dolguları, renge göre gruplu
    const groups = new Map();
    const rr = R + 0.6 * px; // dikiş boşluklarını kapatmak için hafif taşma
    for (let r = r0; r <= r1; r++) {
      for (let c = c0; c <= c1; c++) {
        const i = r * grid.cols + c;
        const color = st.colors[i];
        let p = groups.get(color);
        if (!p) { p = new Path2D(); groups.set(color, p); }
        hexPath(p, grid.cx[i], grid.cy[i], rr);
      }
    }
    for (const [color, p] of groups) { ctx.fillStyle = color; ctx.fill(p); }

    // 2) yakında ızgara çizgileri
    if (rpx > 13) {
      const p = new Path2D();
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const i = r * grid.cols + c;
        if (world.water[i] === 0) hexPath(p, grid.cx[i], grid.cy[i], R);
      }
      ctx.strokeStyle = `rgba(20,16,8,${Math.min(0.16, (rpx - 13) / 60)})`;
      ctx.lineWidth = px;
      ctx.stroke(p);
    }

    // 3) arazi simgeleri (yalnız arazi görünümünde)
    if (st.terrainView && rpx > 7) {
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const i = r * grid.cols + c;
        if (world.water[i] !== 0) continue;
        const t = world.terrain[i];
        const forest = this.forest ? this.forest[i] / 100 : 0;
        if (t === this.mountainKey) drawMountain(ctx, grid.cx[i], grid.cy[i], R, i, world.elev_max[i] >= SNOW_LINE);
        else if (forest >= 0.5 && rpx > 9) drawTrees(ctx, grid.cx[i], grid.cy[i], R, i, forest);
        else if (t === this.hillsKey && rpx > 11) drawHills(ctx, grid.cx[i], grid.cy[i], R, i);
      }
    }

    // 4) kıyılar
    strokeSegments(ctx, this.edges.coast, "rgba(222,238,240,0.55)", Math.max(1, rpx * 0.08) * px);
    strokeSegments(ctx, this.edges.lakeshore, "rgba(222,238,240,0.45)", Math.max(0.8, rpx * 0.06) * px);

    // 5) il sınırları: iç şeritler + ince koyu çizgi; ulusal sınır
    const bandPx = Math.min(6, Math.max(1.2, rpx * 0.2));
    for (let o = 0; o < this.provinces.length; o++) {
      if (o === st.selected || o === st.compare) continue;
      strokeBands(ctx, this.edges.bands[o], st.bandColors[o], bandPx * px, st.dimBands ? 0.55 : 0.9);
    }
    strokeSegments(ctx, this.edges.province, "rgba(24,18,10,0.6)", Math.max(0.7, rpx * 0.05) * px);
    strokeSegments(ctx, this.edges.national, "rgba(20,10,6,0.85)", Math.max(2, rpx * 0.22) * px);
    strokeSegments(ctx, this.edges.national, "#d6b25e", Math.max(1, rpx * 0.09) * px);

    // 6) seçili il ve fare altındaki hücre
    // seçili il altın, karşılaştırmadaki ikinci il açık mavi parıltıyla
    for (const [o, glow] of [[st.selected, "255,244,214"], [st.compare ?? -1, "200,232,255"]]) {
      if (o < 0) continue;
      const b = this.edges.bands[o];
      strokeBands(ctx, b, "rgba(0,0,0,0.5)", (bandPx + 3) * px, 1);
      strokeBands(ctx, b, st.bandColors[o], bandPx * px, 1);
      strokeBands(ctx, b, `rgba(${glow},${0.55 + 0.3 * Math.sin(st.time / 300)})`, Math.max(1, bandPx * 0.45) * px, 1, bandPx * 0.5 * px);
    }
    if (st.hover >= 0 && rpx > 5) {
      const p = new Path2D();
      hexPath(p, grid.cx[st.hover], grid.cy[st.hover], R * 0.96);
      ctx.strokeStyle = "rgba(255,250,235,0.9)";
      ctx.lineWidth = Math.max(1.5, rpx * 0.08) * px;
      ctx.stroke(p);
    }

    // 7) deniz ve göl adları (ekran uzayında)
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.drawWaterLabels(ctx, cam, rpx);
  }

  drawWaterLabels(ctx, cam, rpx) {
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    for (const l of this.seaLabels) {
      if (l.minR && rpx < l.minR) continue;
      const [sx, sy] = cam.toScreen(...l.xy);
      const size = Math.max(10, Math.min(26, rpx * 2.2 * l.size));
      ctx.save();
      ctx.translate(sx, sy);
      if (l.vertical) ctx.rotate(-Math.PI / 2);
      ctx.font = `italic 500 ${size}px "Cormorant Garamond", Georgia, serif`;
      ctx.fillStyle = "rgba(190,220,235,0.55)";
      ctx.letterSpacing = `${size * 0.3}px`;
      ctx.fillText(l.name, 0, 0);
      ctx.restore();
    }
    if (rpx < 6) return;
    ctx.font = `italic 600 ${Math.max(11, Math.min(16, rpx * 1.3))}px "Cormorant Garamond", Georgia, serif`;
    ctx.fillStyle = "rgba(225,242,250,0.85)";
    for (const l of this.lakeLabels) {
      if (l.cells < 6 && rpx < 10) continue;
      const [sx, sy] = cam.toScreen(l.x, l.y);
      ctx.fillText(l.name, sx, sy);
    }
  }
}

function strokeSegments(ctx, seg, color, width) {
  if (!seg.length) return;
  ctx.beginPath();
  for (let j = 0; j < seg.length; j += 4) { ctx.moveTo(seg[j], seg[j + 1]); ctx.lineTo(seg[j + 2], seg[j + 3]); }
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineCap = "round";
  ctx.stroke();
}

// Şerit: kenarı hücre merkezine doğru yarım genişlik kadar içeri kaydırılmış çizgi.
function strokeBands(ctx, seg, color, width, alpha, inset = width / 2) {
  if (!seg || !seg.length) return;
  ctx.beginPath();
  for (let j = 0; j < seg.length; j += 6) {
    const nx = seg[j + 4] * inset, ny = seg[j + 5] * inset;
    ctx.moveTo(seg[j] + nx, seg[j + 1] + ny);
    ctx.lineTo(seg[j + 2] + nx, seg[j + 3] + ny);
  }
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.lineCap = "round";
  ctx.stroke();
  ctx.globalAlpha = 1;
}

function lakeLabelPositions(grid, world) {
  const acc = world.lake_names.map((name) => ({ name, x: 0, y: 0, cells: 0 }));
  world.lake.forEach((l, i) => {
    if (l < 0) return;
    acc[l].x += grid.cx[i];
    acc[l].y += grid.cy[i];
    acc[l].cells++;
  });
  return acc.filter((a) => a.cells > 0).map((a) => ({ ...a, x: a.x / a.cells, y: a.y / a.cells }));
}

// Deprem katmanı: diri fay çizgileri (dünya uzayında) ve büyük deprem daireleri + etiketler (ekran uzayında).
export function drawSeismic(ctx, cam, dpr, data, { faults, events, strong }) {
  const s = cam.scale, px = 1 / s;
  if (faults) {
    ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cam.w / 2 - cam.cx * s), dpr * (cam.h / 2 - cam.cy * s));
    ctx.lineJoin = ctx.lineCap = "round";
    for (const [color, w] of [["rgba(20,10,8,0.75)", strong ? 4 : 3], [strong ? "#ff5a3c" : "rgba(255,110,70,0.9)", strong ? 2 : 1.3]]) {
      ctx.beginPath();
      for (const f of data.faults) {
        const p = f.pts;
        ctx.moveTo(p[0], p[1]);
        for (let k = 2; k < p.length; k += 2) ctx.lineTo(p[k], p[k + 1]);
      }
      ctx.strokeStyle = color;
      ctx.lineWidth = w * px;
      ctx.stroke();
    }
  }
  if (!events) return;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const z = Math.min(1.7, Math.max(0.8, (16 * s) / 20));
  const minMag = s * 7 < 5 ? 6 : 5.5; // uzakta yalnız M≥6
  const list = data.events.filter((e) => e.mag >= minMag).sort((a, b) => a.mag - b.mag);
  for (const e of list) {
    const [sx, sy] = cam.toScreen(e.x, e.y);
    if (sx < -40 || sy < -40 || sx > cam.w + 40 || sy > cam.h + 40) continue;
    const r = (3 + (e.mag - 5.5) * 5) * z;
    ctx.beginPath();
    ctx.arc(sx, sy, r, 0, Math.PI * 2);
    ctx.fillStyle = e.mag >= 7 ? "rgba(255,80,50,0.45)" : "rgba(255,140,80,0.3)";
    ctx.fill();
    ctx.lineWidth = e.mag >= 7 ? 1.6 : 1;
    ctx.strokeStyle = e.mag >= 7 ? "#ffd2b0" : "rgba(255,200,160,0.8)";
    ctx.stroke();
  }
  // etiketler: M≥7 (yakında M≥6,5), çakışanlar atlanır
  ctx.font = "600 11.5px Inter, system-ui, sans-serif";
  ctx.textBaseline = "middle";
  const placed = [];
  for (const e of [...list].reverse()) {
    if (e.mag < (s * 7 > 8 ? 6.5 : 7)) continue;
    const [sx, sy] = cam.toScreen(e.x, e.y);
    const text = `${e.year} · M${e.mag.toFixed(1).replace(".", ",")}${e.name ? " · " + e.name.replace(/ depremi$/, "") : ""}`;
    const w = ctx.measureText(text).width + 10, h = 18;
    const box = { x: sx + 10, y: sy - h / 2, w, h };
    if (placed.some((b) => box.x < b.x + b.w && b.x < box.x + box.w && box.y < b.y + b.h && b.y < box.y + box.h)) continue;
    placed.push(box);
    ctx.fillStyle = "rgba(24,10,8,0.82)";
    ctx.fillRect(box.x, box.y, box.w, box.h);
    ctx.strokeStyle = "rgba(255,150,110,0.7)";
    ctx.lineWidth = 1;
    ctx.strokeRect(box.x + 0.5, box.y + 0.5, box.w - 1, box.h - 1);
    ctx.fillStyle = "#ffe2cf";
    ctx.textAlign = "left";
    ctx.fillText(text, box.x + 5, sy + 0.5);
  }
}
