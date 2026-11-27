// İl merkezi afişleri (Civ tarzı şehir şeritleri): plaka dairesi, il adı, nüfus.
// 81 ilin hepsi gösterilir: büyük il önce yerleşir; çakışan afiş için 8 konum denenir; hiçbiri sığmazsa
// yalnız gölgeli küçük ad yazılır. Uzak görünümde afişler küçülür ve nüfus düşer.

import * as fmt from "../format.js";

const FONT = "Inter, system-ui, sans-serif";

function style(rpx) {
  if (rpx >= 7) return { h: 20, name: 12.5, plate: 9.5, pop: true };
  if (rpx >= 4.5) return { h: 17, name: 11.5, plate: 8.5, pop: false };
  return { h: 15, name: 10.5, plate: 7.5, pop: false };
}

export class Banners {
  constructor(provinces, nation) {
    this.provinces = provinces;
    this.order = provinces.map((_, i) => i).sort((a, b) => provinces[b].population - provinces[a].population);
    this.regionColor = Object.fromEntries(nation.regions.map((r) => [r.id, r.color]));
    this.boxes = []; // son çizimdeki tıklanabilir kutular
    this.widthCache = new Map();
    this.popValues = null; // zaman makinesi: il başına gösterilecek nüfus (yoksa güncel)
  }

  draw(ctx, cam, dpr, rpx, selected, compare = -1) {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.textBaseline = "middle";
    const st = style(rpx);
    const pinned = [selected, compare].filter((i) => i >= 0); // seçili iller her zaman tam afişle
    const order = [...pinned, ...this.order.filter((i) => !pinned.includes(i))];
    const placed = [];
    const minis = [];
    for (const i of order) {
      const p = this.provinces[i];
      const [sx, sy] = cam.toScreen(p.capital.x, p.capital.y);
      if (sx < -150 || sy < -50 || sx > cam.w + 150 || sy > cam.h + 50) continue;
      const isPinned = pinned.includes(i);
      const name = (p.plate === "06" ? "★ " : "") + p.name;
      const pop = fmt.compact(this.popValues ? this.popValues[i] : p.population);
      const nameW = this.measure(ctx, name, `600 ${st.name}px ${FONT}`);
      const popW = st.pop ? this.measure(ctx, pop, `500 10.5px ${FONT}`) + 10 : 0;
      const w = st.h + 6 + nameW + popW + 9;
      const crowded = rpx < 3; // telefonda tüm Türkiye: yalnız 4 ana konum, yedek küçük ad yok
      const options = candidates(sx, sy, w, st.h).slice(0, crowded ? 4 : 8);
      const box = isPinned ? options[0] : options.find((b) => !placed.some((o) => overlap(o, b)));
      if (box) {
        box.i = i;
        placed.push(box);
        this.drawOne(ctx, box, p, name, pop, nameW, st, sx, sy, isPinned);
      } else if (!crowded) {
        minis.push({ i, p, sx, sy });
      } else {
        dot(ctx, sx, sy, 2.2);
      }
    }
    // Sığmayanlar: gölgeli küçük ad (o da sığmazsa yalnız merkez noktası)
    for (const m of minis) {
      const w = this.measure(ctx, m.p.name, `600 10px ${FONT}`) + 4;
      const box = candidates(m.sx, m.sy, w, 12, 4).find((b) => !placed.some((o) => overlap(o, b, 1)));
      dot(ctx, m.sx, m.sy, 2.5);
      if (!box) continue;
      box.i = m.i;
      placed.push(box);
      ctx.font = `600 10px ${FONT}`;
      ctx.textAlign = "left";
      ctx.lineWidth = 3;
      ctx.lineJoin = "round";
      ctx.strokeStyle = "rgba(10,14,20,0.85)";
      ctx.strokeText(m.p.name, box.x + 2, box.y + box.h / 2);
      ctx.fillStyle = "#efe6cf";
      ctx.fillText(m.p.name, box.x + 2, box.y + box.h / 2);
    }
    this.boxes = placed;
  }

  drawOne(ctx, b, p, name, pop, nameW, st, sx, sy, isSel) {
    const color = this.regionColor[p.region] || "#888";
    // bağlantı çizgisi: merkezden afişin en yakın kenarına
    const tx = Math.max(b.x, Math.min(sx, b.x + b.w)), ty = Math.max(b.y, Math.min(sy, b.y + b.h));
    ctx.beginPath();
    ctx.moveTo(sx, sy);
    ctx.lineTo(tx, ty);
    ctx.strokeStyle = "rgba(20,16,10,0.8)";
    ctx.lineWidth = 1;
    ctx.stroke();
    dot(ctx, sx, sy, st.h >= 20 ? 3.2 : 2.6);
    // gövde
    roundRect(ctx, b.x, b.y, b.w, b.h, b.h / 2);
    ctx.fillStyle = isSel ? "rgba(32,26,14,0.96)" : "rgba(16,22,30,0.88)";
    ctx.fill();
    ctx.lineWidth = isSel ? 2 : 1.2;
    ctx.strokeStyle = isSel ? "#f0d58c" : color;
    ctx.stroke();
    // plaka dairesi
    const cx = b.x + b.h / 2, cy = b.y + b.h / 2;
    ctx.beginPath();
    ctx.arc(cx, cy, b.h / 2 - 1.5, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.fillStyle = "#11161d";
    ctx.font = `700 ${st.plate}px ${FONT}`;
    ctx.textAlign = "center";
    ctx.fillText(p.plate, cx, cy + 0.5);
    // ad ve nüfus
    ctx.textAlign = "left";
    ctx.font = `600 ${st.name}px ${FONT}`;
    ctx.fillStyle = "#f4ecd8";
    ctx.fillText(name, b.x + b.h + 5, cy + 0.5);
    if (st.pop) {
      ctx.font = `500 10.5px ${FONT}`;
      ctx.fillStyle = "#d9bf7a";
      ctx.fillText(pop, b.x + b.h + 5 + nameW + 8, cy + 0.5);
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

// Afiş için aday konumlar: üst, alt, sağ, sol, sonra çaprazlar (gap: merkezden uzaklık).
function candidates(sx, sy, w, h, gap = 9) {
  const d = gap * 0.7;
  return [
    { x: sx - w / 2, y: sy - h - gap, w, h },
    { x: sx - w / 2, y: sy + gap, w, h },
    { x: sx + gap, y: sy - h / 2, w, h },
    { x: sx - w - gap, y: sy - h / 2, w, h },
    { x: sx + d, y: sy - h - d, w, h },
    { x: sx - w - d, y: sy - h - d, w, h },
    { x: sx + d, y: sy + d, w, h },
    { x: sx - w - d, y: sy + d, w, h },
  ];
}

function dot(ctx, x, y, r) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = "#f6edd6";
  ctx.fill();
  ctx.lineWidth = 1.4;
  ctx.strokeStyle = "#1a140c";
  ctx.stroke();
}

function overlap(a, b, pad = 3) {
  return a.x < b.x + b.w + pad && b.x < a.x + a.w + pad && a.y < b.y + b.h + pad && b.y < a.y + a.h + pad;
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
