// İl metrikleri: panel, karşılaştırma ve il kartı aynı listeyi kullanır.

import * as fmt from "./format.js";

// Para birimi bağlamı: main.js para birimi değişince günceller (varsayılan TL).
export const moneyCtx = {
  convert: (tryValue) => tryValue,
  total: fmt.tryMn,
  perCapita: (v) => `${fmt.int(v)} ₺`,
};

export const METRICS = [
  { key: "population", label: "Nüfus", emoji: "👥", get: (p) => p.population, fmt: fmt.int, rank: "population" },
  { key: "area", label: "Yüzölçümü", emoji: "📐", get: (p) => p.area_km2, fmt: fmt.km2, rank: "area_km2" },
  { key: "density", label: "Yoğunluk", emoji: "🏙️", get: (p) => p.density, fmt: (v) => `${fmt.int(v)} kişi/km²`, rank: "density" },
  { key: "gdp", label: "GSYH", emoji: "💰", get: (p) => moneyCtx.convert(p.gdp_try_mn, p.gdp_year), fmt: (v) => moneyCtx.total(v), rank: "gdp_try_mn" },
  { key: "gdp_pc", label: "Kişi başı GSYH", emoji: "💵", get: (p) => moneyCtx.convert(p.gdp_pc_try, p.gdp_pc_year), fmt: (v) => moneyCtx.perCapita(v), rank: "gdp_pc_eur" },
  { key: "forest", label: "Orman", emoji: "🌲", get: (p) => p.forest_pct, fmt: (v) => `%${fmt.int(v)}`, rank: "forest_pct" },
  { key: "crop", label: "Tarım arazisi", emoji: "🌾", get: (p) => p.crop_pct, fmt: (v) => `%${fmt.int(v)}`, rank: "crop_pct" },
  { key: "hdi", label: "İnsani gelişme", emoji: "🎓", get: (p) => p.hdi, fmt: (v) => v.toLocaleString("tr-TR", { minimumFractionDigits: 3 }), rank: "hdi" },
  { key: "agri", label: "Tarım katma değeri", emoji: "🌾", get: (p) => p.gva_agri_try_mn == null ? null : moneyCtx.convert(p.gva_agri_try_mn, p.gdp_year), fmt: (v) => moneyCtx.total(v), rank: "gva_agri_try_mn" },
  { key: "industry", label: "Sanayi katma değeri", emoji: "⚙️", get: (p) => p.gva_ind_try_mn == null ? null : moneyCtx.convert(p.gva_ind_try_mn, p.gdp_year), fmt: (v) => moneyCtx.total(v), rank: "gva_ind_try_mn" },
  { key: "museum_visitors", label: "Müze ziyaretçisi", emoji: "🎭", get: (p) => p.museum_visitors, fmt: fmt.compact, rank: "museum_visitors" },
  { key: "quakes", label: "M≥5 deprem (1900+)", emoji: "⚠️", get: (p) => p.quakes_m5, fmt: fmt.int, rank: "quakes_m5" },
  { key: "elev", label: "Ortalama rakım", emoji: "⛰️", get: (p) => p.elev_mean, fmt: fmt.m },
];

export function coverShares(p, world) {
  return (world.tables.cover || [])
    .map((c) => ({ key: c.key, name: c.name, share: p.cover_share?.[c.key] || 0, color: c.color }))
    .filter((c) => c.share >= 0.005)
    .sort((a, b) => b.share - a.share);
}

export const TERRAIN_COLORS = { mountain: "#8c806f", hills: "#a19a5f", plateau: "#c4ad6e", plain: "#8fae5a" };

export function terrainShares(p, world) {
  return world.tables.terrain
    .map((t) => ({ key: t.key, name: t.name, share: p.terrain_share[t.key] || 0, color: TERRAIN_COLORS[t.key] }))
    .filter((t) => t.share > 0);
}

export function slug(s) {
  return s.replace(/[İIı]/g, "i").replace(/[Şş]/g, "s").replace(/[Ğğ]/g, "g").replace(/[Üü]/g, "u")
    .replace(/[Öö]/g, "o").replace(/[Çç]/g, "c").replace(/[Ââ]/g, "a").toLowerCase().replace(/[^a-z0-9]+/g, "-");
}
