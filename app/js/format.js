// Türkçe sayı biçimleri.

const nf0 = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 0 });
const nf1 = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 1, minimumFractionDigits: 1 });
const nf2 = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 2, minimumFractionDigits: 2 });

export const int = (v) => nf0.format(Math.round(v));

// 15655924 → "15,7 mn", 287625 → "288 bin"
export function compact(v) {
  const a = Math.abs(v);
  if (a >= 1e12) return `${nf2.format(v / 1e12)} trilyon`;
  if (a >= 1e9) return `${nf1.format(v / 1e9)} milyar`;
  if (a >= 1e6) return `${nf1.format(v / 1e6)} mn`;
  if (a >= 1e4) return `${nf0.format(v / 1e3)} bin`;
  return nf0.format(v);
}

// milyon TL → "2,20 trilyon ₺", "667,1 milyar ₺"
export const tryMn = (mn) => `${compact(mn * 1e6)} ₺`;
export const usdMn = (mn) => `${compact(mn * 1e6)} $`;
export const usd = (v) => `${nf0.format(v)} $`;
export const eur = (v) => `${nf0.format(v)} €`;
export const eurMn = (mn) => `${compact(mn * 1e6)} €`;
export const pct = (v) => `%${nf1.format(v * 100)}`;
export const signedPct = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}%${nf1.format(Math.abs(v) * 100)}`;
export const km2 = (v) => `${nf0.format(v)} km²`;
export const m = (v) => `${nf0.format(v)} m`;

export function lensValue(lens, v) {
  if (v == null || Number.isNaN(v)) return "—";
  if (lens.format === "money" && lens.moneyFmt) return lens.moneyFmt(v);
  if (lens.format === "usd") return usd(v);
  if (lens.format === "eur") return eur(v);
  if (lens.format === "mw") return `M ${nf1.format(v)}`;
  if (lens.format === "pct") return signedPct(v);
  if (lens.format === "try_mn") return tryMn(v);
  if (lens.format === "duration") return v >= 60 ? `${Math.floor(v / 60)} sa ${Math.round(v % 60)} dk` : `${Math.round(v)} dk`;
  if (lens.format === "share") return `%${nf1.format(v * 100)}`;
  if (lens.format === "dec2") return `${v.toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}${lens.unit ? " " + lens.unit : ""}`;
  if (lens.format === "dec3") return v.toLocaleString("tr-TR", { minimumFractionDigits: 3, maximumFractionDigits: 3 });
  if (lens.format === "dec1") return `${nf1.format(v)}${lens.unit ? " " + lens.unit : ""}`;
  const s = Math.abs(v) >= 1e5 ? compact(v) : int(v);
  return lens.unit ? `${s} ${lens.unit}` : s;
}
