// İl rozetleri: mevcut veriden otomatik çıkar (81 il içinde öne çıkan özellikler).

const RULES = [
  { emoji: "👥", text: "En kalabalık 5 il", test: (p) => p.ranks.population <= 5 },
  { emoji: "🏙️", text: "En yoğun 5 il", test: (p) => p.ranks.density <= 5 },
  { emoji: "🏜️", text: "En seyrek 5 il", test: (p, n) => p.ranks.density > n - 5 },
  { emoji: "💵", text: "Kişi başı GSYH'de ilk 10", test: (p) => p.ranks.gdp_pc_eur <= 10 },
  { emoji: "📐", text: "En geniş 5 il", test: (p) => p.ranks.area_km2 <= 5 },
  { emoji: "🌲", text: "En ormanlık 5 il", test: (p) => p.ranks.forest_pct <= 5 },
  { emoji: "🌾", text: "Tarım arazisinde ilk 5", test: (p) => p.ranks.crop_pct <= 5 },
  { emoji: "⚠️", text: "M≥5 depremde ilk 10", test: (p) => p.ranks.quakes_m5 <= 10 },
  { emoji: "🏔️", text: "Ortalama rakımı 1.500 m üstü", test: (p) => p.elev_mean >= 1500 },
  { emoji: "🌊", text: "Kıyı ili", test: (p) => p.coastal },
  { emoji: "🎓", text: "İnsani gelişmede ilk 5", test: (p) => p.ranks.hdi <= 5 },
  { emoji: "🏭", text: "Sanayi payında ilk 5", test: (p) => p.ranks.ind_share <= 5 },
  { emoji: "🚜", text: "Tarım payında ilk 5", test: (p) => p.ranks.agri_share <= 5 },
  { emoji: "🌧️", text: "En yağışlı 5 il", test: (p) => p.ranks.climate_prec <= 5 },
  { emoji: "🔥", text: "En sıcak 5 il", test: (p) => p.ranks.climate_temp <= 5 },
  { emoji: "🥶", text: "En soğuk 5 il", test: (p, n) => p.ranks.climate_temp > n - 5 },
  { emoji: "🔥", text: "Yanan alanda ilk 5 (2016+)", test: (p) => p.ranks.burned_ha <= 5 },
  { emoji: "🧓", text: "Medyan yaşı en yüksek 5 il", test: (p) => p.ranks.median_age <= 5 },
  { emoji: "🧒", text: "En genç nüfuslu 5 il", test: (p, n) => p.ranks.median_age > n - 5 },
  { emoji: "✈️", text: "Beyin göçünde ilk 5", test: (p) => p.ranks.brain_drain <= 5 },
  { emoji: "⚡", text: "Kurulu güçte ilk 5", test: (p) => p.ranks.power_mw <= 5 },
  { emoji: "🧪", text: "Teknoparkta ilk 5", test: (p) => p.ranks.tech_parks <= 5 },
  { emoji: "🏷️", text: "Coğrafi işarette ilk 5", test: (p) => p.ranks.geo_indications <= 5 },
  { emoji: "🎭", text: "Müze ziyaretçisinde ilk 5", test: (p) => p.ranks.museum_visitors <= 5 },
];

export function badgesFor(p, provinces, extra = {}) {
  const n = provinces.length;
  const out = RULES.filter((r) => r.test(p, n)).map(({ emoji, text }) => ({ emoji, text }));
  if (extra.growthRank != null) {
    if (extra.growthRank <= 5) out.push({ emoji: "📈", text: "2007'den beri en hızlı büyüyen 5 il" });
    if (extra.growthRank > n - 5) out.push({ emoji: "📉", text: "2007'den beri en çok nüfus kaybeden 5 il" });
  }
  return out;
}

// Nüfus değişimi sırası (timeseries'ten): 1 = en hızlı büyüyen
export function growthRanks(ts) {
  if (!ts?.population) return null;
  const v = ts.population.values.map((s) => s[s.length - 1] / s[0] - 1);
  const order = v.map((_, i) => i).sort((a, b) => v[b] - v[a]);
  const ranks = new Array(v.length);
  order.forEach((i, k) => (ranks[i] = k + 1));
  return ranks;
}
