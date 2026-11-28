// Ulusal raporlar: üst bardaki göstergeye ya da "Türkiye" yazısına tıklanınca barın altında açılan panel.
// Gösterge raporu: toplam, yıllara göre grafik, bölgelere dağılım, il sıralaması (toplam / kişi başı), haritada göster.

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";
import { sparkline } from "./spark.js";

// Gösterge → harita katmanı, ulusal zaman serisi, kişi başı biçimi
const YIELD_META = {
  population: { lens: "population", series: "population", per: null },
  gold: { lens: "gdp", series: "gdp_try_mn", per: "money" },
  food: { lens: "agri", series: "gva_agri_try_mn", per: "money" },
  production: { lens: "industry", series: "gva_ind_try_mn", per: "money" },
  culture: { lens: "museum_visitors", series: "museum_visitors_series", per: 1000 },
  science: { lens: "universities", series: null, per: 1e6 },
  faith: { lens: "heritage", series: null, per: 1e6 },
};

let state = { key: null, mode: "total", all: false };

export function initReports(ctx) {
  const panel = $("#yield-report");
  $("#yields").addEventListener("click", (e) => {
    const b = e.target.closest("[data-report]");
    if (b) toggle(b.dataset.report, ctx);
  });
  $("#btn-home").addEventListener("click", () => toggle("nation", ctx));
  panel.addEventListener("click", (e) => {
    const t = e.target.closest("[data-close], [data-mode], [data-more], [data-prov], [data-lens], [data-open]");
    if (!t) return;
    if (t.dataset.close !== undefined) close();
    else if (t.dataset.mode) { state.mode = t.dataset.mode; render(ctx); }
    else if (t.dataset.more !== undefined) { state.all = !state.all; render(ctx); }
    else if (t.dataset.prov) { close(); ctx.onSelect(Number(t.dataset.prov)); }
    else if (t.dataset.lens) { close(); ctx.onLens(t.dataset.lens); }
    else if (t.dataset.open) { state = { key: t.dataset.open, mode: "total", all: false }; render(ctx); }
  });
  // Dışarı tıklayınca kapan. composedPath tıklama anındaki yolu verir: panel içindeki düğme render() ile DOM'dan
  // kalkmış olsa da (Kişi başı, Tümünü göster) tıklama panelin içinden sayılır.
  document.addEventListener("click", (e) => {
    if (panel.hidden) return;
    const inside = e.composedPath().some((n) => n === panel || n.id === "yields" || n.id === "btn-home");
    if (!inside) close();
  });
}

export function reportOpen() {
  return !$("#yield-report").hidden;
}

export function closeReport() {
  close();
}

export function refreshReport(ctx) {
  if (state.key && reportOpen()) render(ctx);
}

function toggle(key, ctx) {
  if (state.key === key && reportOpen()) return close();
  state = { key, mode: "total", all: false };
  render(ctx);
}

function close() {
  $("#yield-report").hidden = true;
  for (const b of document.querySelectorAll("#yields [data-report], #btn-home")) b.classList.remove("open");
  state.key = null;
}

function render(ctx) {
  const panel = $("#yield-report");
  panel.innerHTML = state.key === "nation" ? nationHtml(ctx) : yieldHtml(state.key, ctx);
  panel.hidden = false;
  for (const b of document.querySelectorAll("#yields [data-report]")) b.classList.toggle("open", b.dataset.report === state.key);
  $("#btn-home").classList.toggle("open", state.key === "nation");
  anchor(panel, state.key === "nation" ? $("#btn-home") : document.querySelector(`#yields [data-report="${state.key}"]`));
}

function anchor(panel, btn) {
  if (!btn || window.innerWidth <= 720) { panel.style.left = panel.style.top = ""; return; } // mobilde CSS tam genişlik
  const r = btn.getBoundingClientRect();
  const left = Math.max(8, Math.min(r.left, window.innerWidth - panel.offsetWidth - 8));
  panel.style.left = `${Math.round(left)}px`;
  panel.style.top = `${Math.round(r.bottom + 6)}px`;
}

function valueText(y, v, year, money) {
  return y.money ? money.total(money.convert(v, year)) : `${fmt.int(v)}${y.unit ? " " + y.unit : ""}`;
}

function perText(meta, v, pop, year, money) {
  if (!meta.per || !pop) return null;
  if (meta.per === "money") return money.perCapita(money.convert((v * 1e6) / pop, year));
  const label = meta.per === 1000 ? "bin kişide" : "milyon kişide";
  return `${(v / pop * meta.per).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} / ${label}`;
}

// Değer yılının ortalama nüfusu (önceki ve bu yılın yıl sonu ortalaması), veri hattındaki kişi başı GSYH ile aynı yöntem.
// Seri yoksa güncel nüfus. i < 0: Türkiye.
function popAt(ctx, i, year) {
  const s = ctx.timeseries?.population;
  const fallback = i < 0 ? ctx.nation.population : ctx.provinces[i].population;
  if (!s) return fallback;
  const a = s.years.indexOf(year - 1), b = s.years.indexOf(year);
  if (a < 0 || b < 0) return fallback;
  const row = i < 0 ? s.national : s.values[i];
  return (row[a] + row[b]) / 2;
}

function yieldHtml(key, ctx) {
  const { nation, provinces, timeseries, money } = ctx;
  const y = nation.yields.find((v) => v.key === key);
  const meta = YIELD_META[key] || {};
  const year = nation[y.year_field] ?? nation.population_year;
  const total = nation[y.field];
  const pop = popAt(ctx, -1, year);

  // zaman serisi (ulusal)
  let chart = "";
  const s = meta.series && timeseries?.[meta.series];
  if (s?.national) {
    const values = s.national.map((v, k) => (y.money ? money.convert(v, s.years[k]) : v));
    chart = sparkline({ years: s.years, values }, {
      label: `${y.emoji} ${y.label}, Türkiye`, fmt: (v) => (y.money ? money.total(v) : fmt.compact(v)), mark: year, color: y.color,
    });
  }

  // bölgeler
  const regions = nation.regions.map((r) => {
    const v = provinces.filter((p) => p.region === r.id).reduce((a, p) => a + (p[y.field] || 0), 0);
    return { ...r, v };
  }).sort((a, b) => b.v - a.v);
  const rmax = Math.max(...regions.map((r) => r.v)) || 1;
  const regionBars = regions.map((r) => `<div class="yr-bar"><span class="yr-bl"><i class="dot" style="background:${r.color}"></i>${esc(r.name)}</span>
    <span class="yr-bv">${esc(valueText(y, r.v, year, money))} <span class="muted">${fmt.pct(r.v / (total || 1))}</span></span>
    <span class="yr-track"><i style="width:${(r.v / rmax) * 100}%;background:${r.color}"></i></span></div>`).join("");

  // il sıralaması
  const perMode = state.mode === "per" && meta.per;
  const rows = provinces.map((p, i) => {
    const v = p[y.field] || 0;
    const ppop = perMode ? popAt(ctx, i, year) : 0;
    const sortV = perMode ? v / ppop : v;
    const text = perMode ? perText(meta, v, ppop, year, money) : valueText(y, v, year, money);
    return { i, p, sortV, text, share: v / (total || 1) };
  }).sort((a, b) => b.sortV - a.sortV);
  const top = state.all ? rows : rows.slice(0, 10);
  const vmax = rows[0]?.sortV || 1;
  const list = top.map((r, k) => `<li><button class="yr-row" data-prov="${r.i}" title="${esc(r.p.name)} ilini aç">
      <span class="yr-rk">${k + 1}</span><span class="yr-nm">${esc(r.p.name)} <span class="muted">${r.p.plate}</span></span>
      <span class="yr-v">${esc(r.text)}${perMode ? "" : ` <span class="muted">${fmt.pct(r.share)}</span>`}</span>
      <span class="yr-track"><i style="width:${(r.sortV / vmax) * 100}%"></i></span></button></li>`).join("");

  const per = perText(meta, total, pop, year, money);
  const ctxItems = [`${year} yılı`, per ? `kişi başı ${per}` : null, s?.national ? trendText(s, y, money) : null].filter(Boolean);
  return `
    <div class="yr-head">
      <span class="yr-ic" aria-hidden="true">${y.emoji}</span>
      <div class="yr-titles"><div class="yr-kind">Ulusal rapor</div><h2>${esc(y.label)}</h2></div>
      <button class="icon-btn" data-close aria-label="Raporu kapat">✕</button>
    </div>
    <div class="yr-total"><b style="color:${y.color}">${esc(valueText(y, total, year, money))}</b>
      <ul class="yr-ctx">${ctxItems.map((c) => `<li>${esc(c)}</li>`).join("")}</ul></div>
    <p class="yr-def">${esc(y.description)}</p>
    ${chart}
    <section class="yr-sec"><h3>Bölgelere göre</h3><div class="yr-bars">${regionBars}</div></section>
    <section class="yr-sec"><h3>İller</h3>
      ${meta.per ? `<div class="yr-modes" role="group" aria-label="Sıralama">
        <button data-mode="total" aria-pressed="${!perMode}">Toplam</button>
        <button data-mode="per" aria-pressed="${!!perMode}">${meta.per === "money" ? "Kişi başı" : "Nüfusa göre"}</button></div>` : ""}
      <ol class="yr-list">${list}</ol>
      <button class="yr-more" data-more>${state.all ? "İlk 10'u göster" : "81 ilin tümünü göster"}</button>
    </section>
    <div class="yr-foot">${ctx.hasLens(meta.lens) ? `<button class="btn" data-lens="${meta.lens}">🗺️ Haritada göster</button>` : ""}
      <span class="muted">Kaynak: Rehber → Kaynaklar</span></div>`;
}

function trendText(s, y, money) {
  const first = y.money ? money.convert(s.national[0], s.years[0]) : s.national[0];
  const last = y.money ? money.convert(s.national.at(-1), s.years.at(-1)) : s.national.at(-1);
  if (!first || !last) return null;
  const ch = last / first - 1;
  return `${s.years[0]}–${s.years.at(-1)}: ${ch >= 0 ? "+" : "−"}%${Math.abs(ch * 100).toLocaleString("tr-TR", { maximumFractionDigits: 0 })}`;
}

function nationHtml(ctx) {
  const { nation, provinces, money } = ctx;
  const tiles = nation.yields.map((y) => {
    const year = nation[y.year_field] ?? nation.population_year;
    return `<button class="yield-tile" data-open="${y.key}" title="${esc(y.description)}">
      <span class="ico">${y.emoji}</span><span class="val" style="color:${y.color}">${esc((y.money ? valueText(y, nation[y.field], year, money) : fmt.compact(nation[y.field])).replace(" trilyon", " trn").replace(" milyar", " mlr"))}</span>
      <span class="lbl">${esc(y.label)}</span></button>`;
  }).join("");
  const regions = nation.regions.map((r) => `<div class="yr-bar"><span class="yr-bl"><i class="dot" style="background:${r.color}"></i>${esc(r.name)}</span>
    <span class="yr-bv">${fmt.int(r.provinces)} il · ${fmt.compact(r.population)}</span>
    <span class="yr-track"><i style="width:${(r.population / nation.population) * 100 * 2.5}%;background:${r.color}"></i></span></div>`).join("");
  const pc = nation.gdp_try_mn ? money.perCapita(money.convert((nation.gdp_try_mn * 1e6) / popAt(ctx, -1, nation.gdp_year), nation.gdp_year)) : null;
  return `
    <div class="yr-head">
      <span class="yr-ic brand-emblem" aria-hidden="true">☾</span>
      <div class="yr-titles"><div class="yr-kind">Ülke özeti</div><h2>${esc(nation.name)}</h2></div>
      <button class="icon-btn" data-close aria-label="Özeti kapat">✕</button>
    </div>
    <div class="yield-grid">${tiles}</div>
    <dl class="stats">
      <div><dt>👥 Nüfus <small>${nation.population_year}</small></dt><dd>${fmt.int(nation.population)}</dd></div>
      <div><dt>📐 Yüzölçümü</dt><dd>${fmt.km2(nation.area_km2)} <span class="muted">${fmt.int(nation.population / nation.area_km2)} kişi/km²</span></dd></div>
      <div><dt>💰 GSYH <small>${nation.gdp_year}</small></dt><dd>${esc(money.total(money.convert(nation.gdp_try_mn, nation.gdp_year)))}
        ${pc ? `<span class="muted">kişi başı ${esc(pc)}</span>` : ""}</dd></div>
      <div><dt>🗺️ İdari yapı</dt><dd>${fmt.int(provinces.length)} il · 7 coğrafi bölge</dd></div>
    </dl>
    <section class="yr-sec"><h3>Bölgeler</h3><div class="yr-bars">${regions}</div></section>
    <p class="yr-note">Göstergelere tıklayın: her biri için ulusal rapor, bölge dağılımı ve il sıralaması açılır.</p>`;
}
