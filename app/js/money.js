// Para birimleri: TL tutarları yıllık ortalama kurla dolar, euro ya da gram altına çevirir (timeseries.json → rates).

import * as fmt from "./format.js";

export const CURRENCIES = [
  { id: "try", label: "₺ TL", name: "TL" },
  { id: "usd", label: "$ Dolar", name: "dolar", key: "usd_try" },
  { id: "eur", label: "€ Euro", name: "euro", key: "eur_try" },
  { id: "gold", label: "🪙 Gram altın", name: "gram altın", key: "gold_try_gram" },
];

const nf1 = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 1 });

export class Money {
  constructor(rates) {
    this.rates = rates || null;
    this.currency = "try";
  }

  available() {
    return CURRENCIES.filter((c) => c.id === "try" || this.rates?.[c.key]?.some((v) => v != null));
  }

  // 1 birimin yıl ortalamasındaki TL karşılığı (TL için 1). Seri dışındaki yıllar en yakın uca sabitlenir.
  rate(cur, year) {
    if (cur === "try") return 1;
    const c = CURRENCIES.find((x) => x.id === cur);
    const r = this.rates;
    if (!c || !r?.[c.key]) return null;
    const ys = r.years;
    const k = Math.max(0, Math.min(ys.length - 1, ys.indexOf(year) >= 0 ? ys.indexOf(year) : year > ys[ys.length - 1] ? ys.length - 1 : 0));
    return r[c.key][k];
  }

  convert(tryValue, year, cur = this.currency) {
    if (tryValue == null) return null;
    const r = this.rate(cur, year);
    return r ? tryValue / r : null;
  }

  // Toplam (milyon birim): 4,67 trilyon ₺ · 142,5 milyar $ · 1.783 ton altın
  total(mn, cur = this.currency) {
    if (mn == null) return "—";
    if (cur === "try") return fmt.tryMn(mn);
    if (cur === "usd") return `${fmt.compact(mn * 1e6)} $`;
    if (cur === "eur") return `${fmt.compact(mn * 1e6)} €`;
    return `${mn >= 100 ? fmt.int(mn) : nf1.format(mn)} ton altın`; // milyon gram = ton
  }

  // Kişi başı: 801.000 ₺ · 24.428 $ · 306 gr altın
  perCapita(v, cur = this.currency) {
    if (v == null) return "—";
    if (cur === "try") return `${fmt.int(v)} ₺`;
    if (cur === "usd") return fmt.usd(v);
    if (cur === "eur") return fmt.eur(v);
    return `${v >= 100 ? fmt.int(v) : nf1.format(v)} gr altın`;
  }

  // Aynı TL tutarın diğer birimlerdeki karşılıkları (panelde ikincil satır).
  others(tryValue, year, kind) {
    return this.available()
      .filter((c) => c.id !== this.currency)
      .map((c) => {
        const v = this.convert(tryValue, year, c.id);
        return v == null ? null : kind === "total" ? this.total(v, c.id) : this.perCapita(v, c.id);
      })
      .filter(Boolean);
  }
}
