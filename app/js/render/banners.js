// İl merkezi afişleri (Civ tarzı şehir şeritleri): plaka dairesi, il adı, nüfus. Çakışanlar gizlenir (büyük il önce).

import * as fmt from "../format.js";

const H = 20; // afiş yüksekliği (css px)

export class Banners {
  constructor(provinces, nation) {
    this.provinces = provinces;
    this.order = provinces.map((_, i) => i).sort((a, b) => provinces[b].population - provinces[a].population);
    this.regionColor = Object.fromEntries(nation.regions.map((r) => [r.id, r.color]));
    this.boxes = []; // son çizimdeki tıklanabilir kutular
    this.widthCache = new Map();
    this.popValues = null; // zaman makinesi: il başına gösterilecek nüfus (yoksa güncel)
  }

  limitFor(rpx) {
    if (rpx < 3) return 10;
    if (rpx < 4.5) return 22;
    if (rpx < 7) return 45;
    return 81;
  }

  draw(ctx, cam, dpr, rpx, selected, compare = -1) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const limit = this.limitFor(rpx);
    const placed = [];
    const big = rpx >= 7;
    ctx.textBaseline = "middle";
    const pinned = [selected, compare].filter((i) => i >= 0); // seçili iller her zaman görünür
    const order = [...pinned, ...this.order.filter((i) => !pinned.includes(i))];
    let shown = 0;
    for (const i of order) {
      const isPinned = pinned.includes(i);
      if (shown >= limit && !isPinned) continue;
      const p = this.provinces[i];
      const [sx, sy] = cam.toScreen(p.capital.x, p.capital.y);
      if (sx < -150 || sy < -50 || sx > cam.w + 150 || sy > cam.h + 50) continue;
      const name = (p.plate === "06" ? "★ " : "") + p.name;
      const pop = fmt.compact(this.popValues ? this.popValues[i] : p.population);
      const nameW = this.measure(ctx, name, "600 12.5px Inter, system-ui, sans-serif");
      const popW = big ? this.measure(ctx, pop, "500 10.5px Inter, system-ui, sans-serif") + 10 : 0;
      const w = H + 8 + nameW + popW + 10;
      const box = { x: sx - w / 2, y: sy - H - 9, w, h: H, i };
      if (!isPinned && placed.some((b) => overlap(b, box))) continue;
      placed.push(box);
      shown++;
      this.drawOne(ctx, box, p, name, pop, nameW, big, sx, sy, isPinned);
    }
    this.boxes = placed;
  }

  drawOne(ctx, b, p, name, pop, nameW, big, sx, sy, isSel) {
    const color = this.regionColor[p.region] || "#888";
    // merkez işareti
    ctx.beginPath();
    ctx.arc(sx, sy, 3.2, 0, Math.PI * 2);
    ctx.fillStyle = "#f6edd6";
    ctx.fill();
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = "#1a140c";
    ctx.stroke();
    // bağlantı çizgisi
    ctx.beginPath();
    ctx.moveTo(sx, sy - 3);
    ctx.lineTo(sx, b.y + b.h);
    ctx.strokeStyle = "rgba(20,16,10,0.8)";
    ctx.lineWidth = 1;
    ctx.stroke();
    // gövde
    roundRect(ctx, b.x, b.y, b.w, b.h, b.h / 2);
    ctx.fillStyle = isSel ? "rgba(32,26,14,0.96)" : "rgba(16,22,30,0.88)";
    ctx.fill();
    ctx.lineWidth = isSel ? 2 : 1.25;
    ctx.strokeStyle = isSel ? "#f0d58c" : color;
    ctx.stroke();
    // plaka dairesi
    const cx = b.x + b.h / 2, cy = b.y + b.h / 2;
    ctx.beginPath();
    ctx.arc(cx, cy, b.h / 2 - 1.5, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.fillStyle = "#11161d";
    ctx.font = "700 9.5px Inter, system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(p.plate, cx, cy + 0.5);
    // ad ve nüfus
    ctx.textAlign = "left";
    ctx.font = "600 12.5px Inter, system-ui, sans-serif";
    ctx.fillStyle = "#f4ecd8";
    ctx.fillText(name, b.x + b.h + 6, cy + 0.5);
    if (big) {
      ctx.font = "500 10.5px Inter, system-ui, sans-serif";
      ctx.fillStyle = "#d9bf7a";
      ctx.fillText(pop, b.x + b.h + 6 + nameW + 8, cy + 0.5);
    }
  }

  measure(ctx, text, font) {
    const key = font + text;
    let w = this.widthCache.get(key);
    if (w === undefined) {
      ctx.font = font;
      w = ctx.measureText(text).width;
      this.widthCache.set(key, w);
    }
    return w;
  }

  hit(x, y) {
    for (let k = this.boxes.length - 1; k >= 0; k--) {
      const b = this.boxes[k];
      if (x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h) return b.i;
    }
    return -1;
  }
}

function overlap(a, b) {
  return a.x < b.x + b.w + 4 && b.x < a.x + a.w + 4 && a.y < b.y + b.h + 3 && b.y < a.y + a.h + 3;
}

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r);
  ctx.arcTo(x, y + h, x, y, r);
  ctx.arcTo(x, y, x + w, y, r);
  ctx.closePath();
}
