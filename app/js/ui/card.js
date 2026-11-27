// Paylaşılabilir il kartı (1200×630 PNG): solda harita görüntüsü, sağda il ya da karşılaştırma özeti.

import { METRICS, slug, terrainShares } from "../metrics.js";

const W = 1200, H = 630;
const GOLD = "#c9a45c", GOLD_HI = "#f0d58c", TEXT = "#ece4cf", MUTED = "#9aa3ad";
const DISPLAY = "Cinzel, Georgia, serif", BODY = "Inter, system-ui, sans-serif";

export async function downloadCard({ provinces, nation, world, snapshot, url }) {
  await Promise.all([document.fonts.load(`700 40px ${DISPLAY}`), document.fonts.load(`600 20px ${BODY}`)]).catch(() => {});
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d");
  const color = (p) => nation.regions.find((r) => r.id === p.region)?.color || "#888";

  g.fillStyle = "#121b26";
  g.fillRect(0, 0, W, H);
  // harita
  const mx = 28, my = 28, mw = 600, mh = H - 56;
  g.save();
  roundRect(g, mx, my, mw, mh, 12);
  g.clip();
  g.drawImage(snapshot(mw, mh), mx, my, mw, mh);
  g.restore();
  g.strokeStyle = "rgba(201,164,92,0.5)";
  g.lineWidth = 1.5;
  roundRect(g, mx, my, mw, mh, 12);
  g.stroke();
  // çerçeve
  g.strokeStyle = GOLD;
  g.lineWidth = 2;
  g.strokeRect(10, 10, W - 20, H - 20);

  const x0 = 660, x1 = W - 40;
  if (provinces.length === 1) drawSingle(g, provinces[0], world, color, x0, x1);
  else drawDuel(g, provinces[0], provinces[1], color, x0, x1);

  // alt bilgi
  g.font = `600 15px ${DISPLAY}`;
  g.fillStyle = GOLD_HI;
  g.textAlign = "left";
  g.fillText("TURKCIV · TÜRKİYE STRATEJİ HARİTASI", x0, H - 58);
  g.font = `400 12px ${BODY}`;
  g.fillStyle = MUTED;
  g.fillText("Kaynak: TÜİK (Eurostat), geoBoundaries (© OpenStreetMap), ESA WorldCover, AWS Terrain Tiles", x0, H - 38);
  g.fillText(url.length > 70 ? url.slice(0, 69) + "…" : url, x0, H - 22);

  const name = provinces.map((p) => `${p.plate}-${slug(p.name)}`).join("-vs-");
  await new Promise((resolve) => c.toBlob((blob) => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `turkciv-${name}.png`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    resolve();
  }, "image/png"));
}

function header(g, p, color, x, y) {
  g.beginPath();
  g.arc(x + 30, y + 30, 30, 0, Math.PI * 2);
  g.fillStyle = color(p);
  g.fill();
  g.lineWidth = 2.5;
  g.strokeStyle = GOLD;
  g.stroke();
  g.fillStyle = "#10151c";
  g.font = `700 22px ${BODY}`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(p.plate, x + 30, y + 31);
  g.textBaseline = "alphabetic";
}

function drawSingle(g, p, world, color, x0, x1) {
  header(g, p, color, x0, 40);
  g.textAlign = "left";
  g.fillStyle = GOLD_HI;
  g.font = `700 ${fitFont(g, p.name.toLocaleUpperCase("tr"), 46, x1 - x0 - 80, DISPLAY)}px ${DISPLAY}`;
  g.fillText(p.name.toLocaleUpperCase("tr"), x0 + 78, 78);
  g.fillStyle = MUTED;
  g.font = `400 16px ${BODY}`;
  g.fillText(`${p.regionName} Bölgesi · merkez ${p.capital.name}`, x0 + 80, 104);

  let y = 152;
  for (const m of METRICS) {
    const v = m.get(p);
    if (v == null) continue;
    g.textAlign = "left";
    g.fillStyle = MUTED;
    g.font = `400 18px ${BODY}`;
    g.fillText(`${m.emoji}  ${m.label}`, x0, y);
    g.textAlign = "right";
    g.fillStyle = TEXT;
    g.font = `600 19px ${BODY}`;
    const rank = m.rank ? `${p.ranks[m.rank]}.` : "";
    g.fillText(m.fmt(v), x1 - (rank ? 46 : 0), y);
    if (rank) {
      g.fillStyle = GOLD_HI;
      g.font = `600 14px ${BODY}`;
      g.fillText(rank, x1, y);
    }
    g.strokeStyle = "rgba(255,255,255,0.08)";
    g.beginPath();
    g.moveTo(x0, y + 12);
    g.lineTo(x1, y + 12);
    g.stroke();
    y += 44;
  }
  // yer şekli çubuğu
  y += 6;
  let x = x0;
  for (const t of terrainShares(p, world)) {
    const w = (x1 - x0) * t.share;
    g.fillStyle = t.color;
    g.fillRect(x, y, w, 12);
    x += w;
  }
  g.textAlign = "left";
  g.fillStyle = MUTED;
  g.font = `400 13px ${BODY}`;
  g.fillText(terrainShares(p, world).map((t) => `${t.name} %${Math.round(t.share * 100)}`).join(" · "), x0, y + 32);
}

function drawDuel(g, a, b, color, x0, x1) {
  const mid = (x0 + x1) / 2;
  header(g, a, color, x0, 36);
  header(g, b, color, x1 - 60, 36);
  g.fillStyle = GOLD;
  g.font = `700 30px ${BODY}`;
  g.textAlign = "center";
  g.fillText("⚔", mid, 76);
  g.fillStyle = GOLD_HI;
  g.font = `700 ${Math.min(fitFont(g, a.name, 26, 170, DISPLAY), fitFont(g, b.name, 26, 170, DISPLAY))}px ${DISPLAY}`;
  g.textAlign = "left";
  g.fillText(a.name, x0, 124);
  g.textAlign = "right";
  g.fillText(b.name, x1, 124);

  let y = 170;
  for (const m of METRICS) {
    const va = m.get(a), vb = m.get(b);
    if (va == null || vb == null) continue;
    g.textAlign = "center";
    g.fillStyle = MUTED;
    g.font = `400 14px ${BODY}`;
    g.fillText(`${m.emoji} ${m.label}`, mid, y);
    g.font = `600 17px ${BODY}`;
    g.textAlign = "left";
    g.fillStyle = va > vb ? GOLD_HI : TEXT;
    g.fillText(m.fmt(va), x0, y + 22);
    g.textAlign = "right";
    g.fillStyle = vb > va ? GOLD_HI : TEXT;
    g.fillText(m.fmt(vb), x1, y + 22);
    const share = va + vb > 0 ? va / (va + vb) : 0.5;
    const bw = x1 - x0;
    g.fillStyle = color(a);
    g.fillRect(x0, y + 32, bw * share, 6);
    g.fillStyle = color(b);
    g.fillRect(x0 + bw * share, y + 32, bw * (1 - share), 6);
    y += 60;
  }
}

function fitFont(g, text, size, maxW, family) {
  let s = size;
  for (; s > 14; s -= 2) {
    g.font = `700 ${s}px ${family}`;
    if (g.measureText(text).width <= maxW) break;
  }
  return s;
}

function roundRect(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}
