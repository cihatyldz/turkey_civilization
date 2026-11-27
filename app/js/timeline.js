// Zaman makinesi verisi: timeseries.json'dan lens değerleri ve renk alanları.
// Lens tanımındaki "time" alanı hangi serinin kullanılacağını söyler:
//   population · gdp_try_mn · gdp_pc_try · gdp_eur_mn · gdp_pc_eur: doğrudan seri
//   (lens.money varsa TL serisi, money.currency birimine o yılın ortalama kuruyla çevrilir)
//   density: nüfus ÷ yüzölçümü
//   pop_change: nüfusun serinin ilk yılına göre değişimi (oran)

import { scaleFn } from "./render/palette.js";

const DERIVED = { density: "population", pop_change: "population" };

export class Timeline {
  constructor(ts, provinces, money = null) {
    this.ts = ts;
    this.provinces = provinces;
    this.money = money;
    this.domainCache = new Map();
  }

  seriesKey(lens) {
    return lens?.time ? DERIVED[lens.time] || lens.time : null;
  }

  supports(lens) {
    const k = this.seriesKey(lens);
    return !!(k && this.ts[k]);
  }

  years(lens) {
    return this.ts[this.seriesKey(lens)].years;
  }

  clampYear(lens, year) {
    const ys = this.years(lens);
    if (year == null) return ys[ys.length - 1];
    return Math.min(ys[ys.length - 1], Math.max(ys[0], year));
  }

  // İl i'nin yıl için lens değeri.
  value(lens, i, year) {
    const s = this.ts[this.seriesKey(lens)];
    const k = s.years.indexOf(year);
    const v = s.values[i][k];
    if (v == null) return null;
    if (lens.time === "density") return v / this.provinces[i].area_km2;
    if (lens.time === "pop_change") return v / s.values[i][0] - 1;
    if (lens.money && this.money) return this.money.convert(v, year);
    return v;
  }

  values(lens, year) {
    return this.provinces.map((_, i) => this.value(lens, i, year));
  }

  // Renk alanı: "global" lenslerde tüm yıllar (renkler yıllar arası karşılaştırılabilir),
  // "year" lenslerde yalnızca o yıl (ör. nominal TL: enflasyon yıllar arası karşılaştırmayı anlamsız kılar).
  domain(lens, year) {
    const cur = lens.money && this.money ? this.money.currency : "";
    const key = `${lens.id}:${cur}:${lens.time_domain === "year" ? year : "*"}`;
    if (this.domainCache.has(key)) return this.domainCache.get(key);
    const years = lens.time_domain === "year" ? [year] : this.years(lens);
    const all = years.flatMap((y) => this.values(lens, y)).filter((v) => v != null);
    let lo = Math.min(...all), hi = Math.max(...all);
    if (lens.kind === "diverging") { const m = Math.max(Math.abs(lo), Math.abs(hi)); lo = -m; hi = m; }
    const dom = { lo, hi, norm: scaleFn(lens.scale, lo, hi) };
    this.domainCache.set(key, dom);
    return dom;
  }

  // İl paneli için ham seriler.
  provinceSeries(i) {
    const pick = (k) => (this.ts[k] ? { years: this.ts[k].years, values: this.ts[k].values[i], national: this.ts[k].national } : null);
    return { population: pick("population"), gdp_pc_try: pick("gdp_pc_try") };
  }
}
