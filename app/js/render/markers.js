// Simge katmanları (markers.json): noktalar (harika, santral, maden, havalimanı…) ve çizgiler (yol, demiryolu).
// Noktalar Civ'deki kaynak simgeleri gibi koyu daire içinde emoji olarak; önemi (v) büyük olan önce yerleşir,
// çakışan atlanır. Çizgiler dünya uzayında, noktalardan önce çizilir.

const FONT = "Inter, system-ui, sans-serif";

export class Markers {
  constructor(data) {
    this.layers = data?.layers || [];
    this.byId = Object.fromEntries(this.layers.map((l) => [l.id, l]));
    this.drawn = []; // son çizimdeki noktalar (fare ile bulmak için)
    for (const l of this.layers) {
      if (l.kind === "point") l.items.sort((a, b) => (b.v || 0) - (a.v || 0));
    }
  }

  pointLayers() {
    return this.layers.filter((l) => l.kind === "point");
  }

  drawLines(ctx, cam, dpr, on) {
    const s = cam.scale, px = 1 / s;
    ctx.setTransform(dpr * s, 0, 0, dpr * s, dpr * (cam.w / 2 - cam.cx * s), dpr * (cam.h / 2 - cam.cy * s));
    ctx.lineJoin = ctx.lineCap = "round";
    for (const id of on) {
      const l = this.byId[id];
      if (!l || l.kind !== "line") continue;
      for (const [color, extra] of [["rgba(15,12,8,0.7)", 1.6], [l.color, 0]]) {
        ctx.beginPath();
        for (const pts of l.lines) {
          ctx.moveTo(pts[0], pts[1]);
          for (let k = 2; k < pts.length; k += 2) ctx.lineTo(pts[k], pts[k + 1]);
        }
        ctx.setLineDash(extra === 0 && l.dash ? l.dash.map((d) => d * px) : []);
        ctx.strokeStyle = color;
        ctx.lineWidth = (l.width + extra) * px;
        ctx.stroke();
      }
    }
    ctx.setLineDash([]);
  }

  drawPoints(ctx, cam, dpr, on, rpx) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const r = rpx >= 7 ? 10 : rpx >= 4.5 ? 8.5 : 7;
    const placed = [];
    this.drawn = [];
    // Uzak görünümde katman başına sınırlı sayıda (önemliler), yakında hepsi
    const cap = rpx >= 9 ? Infinity : rpx >= 6 ? 120 : rpx >= 4 ? 45 : 20;
    for (const id of on) {
      const l = this.byId[id];
      if (!l || l.kind !== "point") continue;
      let shown = 0;
      for (const it of l.items) {
        if (shown >= cap) break;
        const [sx, sy] = cam.toScreen(it.x, it.y);
        if (sx < -20 || sy < -20 || sx > cam.w + 20 || sy > cam.h + 20) continue;
        if (placed.some(([x, y]) => Math.abs(x - sx) < r * 1.9 && Math.abs(y - sy) < r * 1.9)) continue;
        placed.push([sx, sy]);
        shown++;
        ctx.beginPath();
        ctx.arc(sx, sy, r, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(14,18,26,0.88)";
        ctx.fill();
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = l.color;
        ctx.stroke();
        ctx.font = `${Math.round(r * 1.15)}px ${FONT}`;
        ctx.fillStyle = "#fff";
        ctx.fillText(it.e || l.emoji, sx, sy + 0.5);
        this.drawn.push({ sx, sy, r, item: it, layer: l });
      }
    }
  }

  hit(sx, sy) {
    let best = null, bd = Infinity;
    for (const d of this.drawn) {
      const dd = Math.hypot(d.sx - sx, d.sy - sy);
      if (dd <= d.r + 2 && dd < bd) { best = d; bd = dd; }
    }
    return best;
  }

  // İl başına özet: [{layer, count, sum}] (sum: katman "sum_label" taşıyorsa v toplamı)
  provinceSummary(index) {
    const out = [];
    for (const l of this.pointLayers()) {
      const mine = l.items.filter((it) => it.p === index);
      if (!mine.length) continue;
      out.push({ layer: l, count: mine.length, sum: l.sum_label ? mine.reduce((s, it) => s + (it.v || 0), 0) : null, top: mine.slice(0, 3) });
    }
    return out;
  }
}
