// Hücre renkleri: arazi görünümü ve lensler. Her lens için hücre başına CSS rengi üretir (gruplu çizim için nicelenmiş).

import { css, desaturate, hex, mix, noise, ramp, shade } from "../color.js";

export const TERRAIN = {
  plain: hex("#8fae5a"),
  plateau: hex("#c4ad6e"),
  hills: hex("#a19a5f"),
  mountain: hex("#8c806f"),
};
export const SNOW_LINE = 2900; // elev_max bunun üstündeyse dağ simgesinde kar
const LAKE = hex("#5aa7c9");
const SEA_SHALLOW = hex("#4f93b4");
const SEA_MID = hex("#2d6990");
const SEA_DEEP = hex("#1b3f60");
export const OCEAN_BG = "#1b3f60";
export const LENS_BG = "#1a242f"; // lens modunda derin denizin rengi (ızgara dışı arka plan)
const FOREIGN = hex("#3d4247");
const NO_DATA = hex("#55575a");
const LENS_WATER = hex("#0e1620"); // lens modunda su ve yurt dışı geri plana çekilir
const LENS_FOREIGN = hex("#2c3036");

export const RAMPS = {
  people: ["#26304d", "#2e5a8c", "#3a8bb6", "#5fc0b2", "#b5df86", "#f5e46b"].map(hex),
  gold: ["#2b2414", "#5f4517", "#97701f", "#cba02e", "#ecca52", "#fff2b3"].map(hex),
  elevation: ["#4f8a4b", "#93b05a", "#d8cd88", "#c9a262", "#9c6d43", "#7c5c4b", "#ece7df"].map(hex),
  relief: ["#22303f", "#465a66", "#7f8a72", "#c2ad76", "#f2e2b4"].map(hex),
  forest: ["#2a2f25", "#3c4f2c", "#4f7034", "#69933f", "#8fbd52", "#c6e58a"].map(hex),
  crop: ["#2b2818", "#58502a", "#8d7e38", "#bfa94a", "#e3cf68", "#fff1a8"].map(hex),
  built: ["#24262b", "#4a4549", "#7a6660", "#b2826d", "#e09a74", "#ffd2a6"].map(hex),
  diverging: ["#9c3d2c", "#d07a45", "#efd9a8", "#79c0b0", "#2b7f8c"].map(hex), // azalış ← 0 → artış
  temperature: ["#2b4c8c", "#4f8fc4", "#9fd0d9", "#f2e6a6", "#f0a35a", "#d2543a"].map(hex),
  rain: ["#c9b27a", "#a7b77d", "#6fae8f", "#3f8fb0", "#2c5f9e", "#1f3a73"].map(hex),
  quake: ["#1f2532", "#3a3347", "#6c3a4b", "#a9433f", "#e0653a", "#ffb04a", "#fff0a6"].map(hex),
  fault: ["#ffd27a", "#f08a4b", "#b8483f", "#5b3346", "#262c38"].map(hex), // yakın (sıcak) → uzak
};
const STEPPE = hex("#c3ad72"); // yüksek platolardaki otlak: bozkır tonu

// "cover_pct.forest" gibi noktalı alan adlarını çözer.
export function field(world, path) {
  return path.split(".").reduce((o, k) => o?.[k], world);
}

const q = (c) => css(c.map((v) => Math.round(v / 3) * 3)); // nicemleme: daha az renk grubu

// Kuzeybatıdan ışık: güneydoğu komşusu kuzeybatıdakinden yüksekse yüzey ışığa bakar.
export function hillshade(grid, world) {
  const out = new Float32Array(grid.size);
  const { elev, water } = world;
  for (let i = 0; i < grid.size; i++) {
    if (water[i] !== 0) continue;
    const se = grid.neighbor(i, 1), nw = grid.neighbor(i, 4);
    const a = se >= 0 && water[se] === 0 ? elev[se] : elev[i];
    const b = nw >= 0 && water[nw] === 0 ? elev[nw] : elev[i];
    out[i] = Math.max(-1, Math.min(1, (a - b) / 350));
  }
  return out;
}

function seaColor(depth) {
  const t = Math.min(1, Math.log10(1 + Math.max(0, depth)) / 3.4); // 0 m → 0, ~2500 m → 1
  return t < 0.5 ? mix(SEA_SHALLOW, SEA_MID, t * 2) : mix(SEA_MID, SEA_DEEP, (t - 0.5) * 2);
}

function waterColor(world, i) {
  return world.water[i] === 2 ? LAKE : seaColor(-world.elev[i]);
}

// Arazi görünümü: altıgen rengi, arazi örtüsü sınıflarının renklerinin oranlara göre karışımı.
// Örtü verisi olmayan altıgenlerde (ör. veri dışı kenarlar) yer şekli rengi kullanılır.
export function terrainColors(grid, world, shadeArr) {
  const keys = world.tables.terrain.map((t) => t.key);
  const cover = (world.tables.cover || []).map((c) => ({ key: c.key, color: hex(c.color), pct: world.cover_pct?.[c.key] }));
  const out = new Array(grid.size);
  for (let i = 0; i < grid.size; i++) {
    if (world.water[i] !== 0) { out[i] = q(waterColor(world, i)); continue; }
    const e = world.elev[i];
    let c = null, total = 0;
    const acc = [0, 0, 0];
    for (const k of cover) {
      const w = k.pct ? k.pct[i] : 0;
      if (!w) continue;
      const col = k.key === "grass" ? mix(k.color, STEPPE, Math.min(0.8, Math.max(0, (e - 500) / 900))) : k.color;
      acc[0] += col[0] * w; acc[1] += col[1] * w; acc[2] += col[2] * w;
      total += w;
    }
    if (total > 0) c = [acc[0] / total, acc[1] / total, acc[2] / total];
    else c = TERRAIN[keys[world.terrain[i]]] || NO_DATA;
    c = shade(c, e < 400 ? 0.04 : -Math.min(0.18, (e - 400) / 14000)); // yükseldikçe hafif koyulaşır
    c = shade(c, shadeArr[i] * 0.22 + (noise(i) - 0.5) * 0.045);
    if (world.owner[i] < 0) c = mix(desaturate(c, 0.6), FOREIGN, 0.45);
    out[i] = q(c);
  }
  return out;
}

export function scaleFn(kind, lo, hi) {
  const f = kind === "log" ? (v) => Math.log10(Math.max(v, 1e-9)) : kind === "sqrt" ? (v) => Math.sqrt(Math.max(v, 0)) : (v) => v;
  const a = f(lo), b = f(hi);
  return (v) => (b === a ? 0.5 : (f(v) - a) / (b - a));
}

// Lensin değer alanı (min, max) ve 0-1 normalleştirici.
export function lensDomain(lens, world, provinces) {
  let vals;
  if (lens.scope === "province") vals = provinces.map((p) => p[lens.field]);
  else vals = field(world, lens.field).filter((_, i) => world.water[i] === 0 && world.owner[i] >= 0);
  const sorted = vals.filter((v) => v != null).sort((a, b) => a - b);
  // aşırı uçlar rampayı ezmesin: %1-%99 aralığı (il lenslerinde tüm aralık)
  const lo = lens.scope === "province" ? sorted[0] : sorted[Math.floor(sorted.length * 0.01)];
  const hi = lens.scope === "province" ? sorted[sorted.length - 1] : sorted[Math.floor(sorted.length * 0.99)];
  return { lo, hi, norm: scaleFn(lens.scale, lo, hi) };
}

// override: {values, dom}: il değerleri ve renk alanı dışarıdan (zaman makinesi) verilir.
export function lensColors(lens, grid, world, provinces, nation, shadeArr, override = null) {
  const out = new Array(grid.size);
  const regionColor = Object.fromEntries(nation.regions.map((r) => [r.id, hex(r.color)]));
  const dom = lens.kind === "category" ? null : override?.dom || lensDomain(lens, world, provinces);
  const stops = RAMPS[lens.ramp] || RAMPS.people;
  const cellValues = lens.scope === "cell" ? field(world, lens.field) : null;
  const provColor = provinces.map((p, k) => {
    if (lens.scope !== "province") return null;
    if (lens.kind === "category") return regionColor[p[lens.field]] || NO_DATA;
    const v = override ? override.values[k] : p[lens.field];
    return v == null ? NO_DATA : ramp(stops, dom.norm(v));
  });
  for (let i = 0; i < grid.size; i++) {
    const w = world.water[i], o = world.owner[i];
    if (w !== 0) { out[i] = q(mix(desaturate(waterColor(world, i), 0.6), LENS_WATER, w === 2 ? 0.25 : 0.6)); continue; }
    let c;
    if (o < 0) c = LENS_FOREIGN;
    else if (lens.scope === "province") c = provColor[o];
    else c = ramp(stops, dom.norm(cellValues[i]));
    c = shade(c, shadeArr[i] * (lens.scope === "cell" ? 0.18 : 0.1));
    out[i] = q(c);
  }
  return out;
}

// İl sınır şeritlerinin rengi: bölge rengi, il başına hafif açıklık farkıyla ayrışır.
export function provinceBandColors(provinces, nation) {
  const regionColor = Object.fromEntries(nation.regions.map((r) => [r.id, hex(r.color)]));
  return provinces.map((p, i) => css(shade(regionColor[p.region] || NO_DATA, (noise(i + 7) - 0.5) * 0.3)));
}
