// İl paneli: seçili ilin "şehir ekranı".

import * as fmt from "../format.js";
import { coverShares, terrainShares } from "../metrics.js";
import { $, esc } from "./dom.js";
import { climograph, sparkline } from "./spark.js";

export function openProvincePanel(p, ctx) {
  const { nation, world, onClose, onGuide, onCompare, onCard, onLink, series, year, money, badges = [], symbols = [], registry, birthplace, provinces: all } = ctx;
  const gdpMain = money ? money.total(money.convert(p.gdp_try_mn, p.gdp_year)) : fmt.tryMn(p.gdp_try_mn);
  const pcMain = money ? money.perCapita(money.convert(p.gdp_pc_try, p.gdp_pc_year)) : `${fmt.int(p.gdp_pc_try)} ₺`;
  const gdpOther = money ? money.others(p.gdp_try_mn, p.gdp_year, "total") : [];
  const pcOther = money ? money.others(p.gdp_pc_try, p.gdp_pc_year, "pc") : [];
  const cur = money?.currency || "try";
  const pcSeries = series?.gdp_pc_try && money ? {
    years: series.gdp_pc_try.years,
    values: series.gdp_pc_try.values.map((v, k) => money.convert(v, series.gdp_pc_try.years[k])),
  } : null;
  const curName = { try: "₺, cari", usd: "$", eur: "€", gold: "gram altın" }[cur];
  const region = nation.regions.find((r) => r.id === p.region);
  const rank = (k) => `<span class="rank" title="81 il içinde sıra">${p.ranks[k]}.</span>`;
  const expMain = p.exports_try_mn == null ? "" : money ? money.total(money.convert(p.exports_try_mn, p.exports_year)) : fmt.tryMn(p.exports_try_mn);
  const gdpShare = p.gdp_try_mn / nation.gdp_try_mn;
  const terrain = terrainShares(p, world);
  const cover = coverShares(p, world);

  const el = $("#panel");
  el.innerHTML = `
    <header class="pn-head" style="--rc:${region?.color || "#888"}">
      <div class="pn-plate">${esc(p.plate)}</div>
      <div class="pn-titles">
        <h2>${esc(p.name)}${p.plate === "06" ? ' <span class="capital" title="Başkent">★</span>' : ""}</h2>
        <div class="pn-sub"><span class="dot"></span>${esc(region?.name || "")} Bölgesi · merkez ${esc(p.capital.name)}</div>
      </div>
      <button class="icon-btn" data-close aria-label="Paneli kapat">✕</button>
    </header>
    <div class="pn-body">
      ${badges.length ? `<div class="badges">${badges.map((b) => `<span class="badge">${b.emoji} ${esc(b.text)}</span>`).join("")}</div>` : ""}
      <div class="pn-actions">
        <button class="btn" data-compare title="Başka bir ille yan yana karşılaştır">⚔️ Karşılaştır</button>
        <button class="btn" data-card title="Paylaşılabilir PNG kart indir">🖼️ Kart</button>
        <button class="btn" data-link title="Bu görünümün bağlantısını kopyala">🔗 Bağlantı</button>
      </div>
      <dl class="stats">
        <div><dt>👥 Nüfus <small>${p.population_year}</small></dt><dd>${fmt.int(p.population)} ${rank("population")}</dd></div>
        <div><dt>📐 Yüzölçümü</dt><dd>${fmt.km2(p.area_km2)} ${rank("area_km2")}</dd></div>
        <div><dt>🏙️ Yoğunluk</dt><dd>${fmt.int(p.density)} kişi/km² ${rank("density")}</dd></div>
        <div><dt>💰 GSYH <small>${p.gdp_year}</small></dt><dd>${esc(gdpMain)} ${rank("gdp_try_mn")}
          <span class="muted">${esc([...gdpOther, `Türkiye payı ${fmt.pct(gdpShare)}`].join(" · "))}</span></dd></div>
        <div><dt>💵 Kişi başı GSYH <small>${p.gdp_pc_year}</small></dt><dd>${esc(pcMain)} ${rank("gdp_pc_eur")}
          <span class="muted">${esc(pcOther.join(" · "))}</span></dd></div>
        ${p.burned_ha != null ? `<div><dt>🔥 Yangınlar <small>${esc(p.burned_years)}</small></dt><dd>${fmt.int(p.burned_ha)} ha ${rank("burned_ha")}
          <span class="muted">${p.largest_fire ? `en büyük ${fmt.int(p.largest_fire.ha)} ha (${new Date(p.largest_fire.date).toLocaleDateString("tr-TR")})` : "100 ha üstü yangın kaydı yok"}${p.burned_worst_year ? ` · en kötü yıl ${p.burned_worst_year}` : ""}</span></dd></div>` : ""}
        ${p.air_year != null ? `<div><dt>💨 Hava <small>${p.air_year}</small></dt><dd>${p.air_pm10 != null ? `PM10 ${fmt.int(p.air_pm10)} µg/m³` : "ölçüm yok"}
          <span class="muted">${p.air_pm10 != null ? `${fmt.int(p.air_stations)} istasyonun yıllık ortalaması · sınır değer 40, DSÖ önerisi 15` : "ilde yıllık kapsamı yeterli istasyon yok"}</span></dd></div>` : ""}
        ${p.quakes_m5 != null ? `<div><dt>⚠️ Deprem <small>1900+</small></dt><dd>${fmt.int(p.quakes_m5)} adet M≥5 ${rank("quakes_m5")}
          <span class="muted">${p.quake_max ? `en büyük M${p.quake_max.mag.toLocaleString("tr-TR", { maximumFractionDigits: 1 })} (${new Date(p.quake_max.date).toLocaleDateString("tr-TR")})` : "il içinde M≥5 kaydı yok"}${p.fault_km_min == null || p.fault_km_min < 0 ? "" : p.fault_km_min === 0 ? " · il içinden diri fay geçiyor" : ` · en yakın diri fay ~${fmt.int(p.fault_km_min)} km`}${p.hazard_pga_mean != null ? ` · tehlike PGA ort. ${p.hazard_pga_mean.toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} g, en yüksek ${p.hazard_pga_max.toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} g (${p.ranks.hazard_pga_mean}.; ESHM20, 475 yıl)` : ""}</span></dd></div>` : ""}
        <div><dt>⛰️ Rakım</dt><dd>ort. ${p.elev_mean != null ? fmt.m(p.elev_mean) : "—"}
          <span class="muted" title="~1 km'lik rakım örneklerinin en yükseği; gerçek zirve daha yüksektir">en yüksek ≈ ${p.elev_max != null ? fmt.m(p.elev_max) : "—"}</span></dd></div>
      </dl>
      ${p.agri_share != null ? `<h3>Ekonomik yapı <small class="muted">${p.gdp_year}</small></h3>
        <div class="terrain-bar" role="img" aria-label="Katma değerin sektörlere dağılımı">
          <span style="flex:${p.agri_share};background:#9fcf6a" title="Tarım %${fmt.int(p.agri_share * 100)}"></span>
          <span style="flex:${p.ind_share};background:#d9a066" title="Sanayi ve inşaat %${fmt.int(p.ind_share * 100)}"></span>
          <span style="flex:${p.serv_share};background:#7fa7d9" title="Hizmetler %${fmt.int(p.serv_share * 100)}"></span>
        </div>
        <ul class="terrain-legend">
          <li><i style="background:#9fcf6a"></i>🌾 Tarım <b>${fmt.pct(p.agri_share)}</b></li>
          <li><i style="background:#d9a066"></i>⚙️ Sanayi + inşaat <b>${fmt.pct(p.ind_share)}</b></li>
          <li><i style="background:#7fa7d9"></i>🛎️ Hizmetler <b>${fmt.pct(p.serv_share)}</b></li>
        </ul>
        <p class="muted small">Tarım katma değeri ${esc(money ? money.total(money.convert(p.gva_agri_try_mn, p.gdp_year)) : fmt.tryMn(p.gva_agri_try_mn))} (${p.ranks.gva_agri_try_mn}.),
          sanayi ${esc(money ? money.total(money.convert(p.gva_ind_try_mn, p.gdp_year)) : fmt.tryMn(p.gva_ind_try_mn))} (${p.ranks.gva_ind_try_mn}.)</p>` : ""}
      ${p.hdi != null ? `<h3>Toplum ve kültür</h3>
        <dl class="stats">
          <div><dt>🎓 İnsani gelişme <small>${p.hdi_year}</small></dt><dd>${p.hdi.toLocaleString("tr-TR", { minimumFractionDigits: 3 })} ${rank("hdi")}
            <span class="muted">eğitim ${p.hdi_edu.toLocaleString("tr-TR")} · gelir ${p.hdi_income.toLocaleString("tr-TR")} · yaşam ${p.hdi_life.toLocaleString("tr-TR")}</span></dd></div>
          ${p.infant_mortality != null ? `<div><dt>🍼 Bebek ölümü <small>${p.infant_year}</small></dt><dd>‰${p.infant_mortality.toLocaleString("tr-TR")} ${rank("infant_mortality")}
            <span class="muted">bin canlı doğumda; sıra yüksekten düşüğe</span></dd></div>` : ""}
          ${p.beds_per_10k != null ? `<div><dt>🏥 Sağlık <small>${p.health_year}</small></dt><dd>${p.beds_per_10k.toLocaleString("tr-TR", { minimumFractionDigits: 1 })} yatak / 10 bin kişi ${rank("beds_per_10k")}
            <span class="muted">${fmt.int(p.hospitals)} hastane · ${fmt.int(p.icu_beds)} yoğun bakım yatağı · 🩺 ${p.physicians_per_100k.toLocaleString("tr-TR", { minimumFractionDigits: 1 })} hekim / 100 bin kişi (${p.ranks.physicians_per_100k}.)</span></dd></div>` : ""}
          ${p.fertility != null ? `<div><dt>👶 Doğurganlık <small>${p.fertility_year}</small></dt><dd>${p.fertility.toLocaleString("tr-TR", { minimumFractionDigits: 2 })} çocuk ${rank("fertility")}
            <span class="muted">kadın başına; yenilenme düzeyi ≈ 2,1</span></dd></div>` : ""}
          ${p.median_age != null ? `<div><dt>🧓 Medyan yaş <small>${p.median_age_year}</small></dt><dd>${p.median_age.toLocaleString("tr-TR", { minimumFractionDigits: 1 })} ${rank("median_age")}</dd></div>` : ""}
          ${p.school_life != null ? `<div><dt>🏫 Okullaşma süresi <small>${p.school_life_year}</small></dt><dd>${p.school_life.toLocaleString("tr-TR", { minimumFractionDigits: 1 })} yıl ${rank("school_life")}
            <span class="muted">ilkokuldan yükseköğretime beklenen</span></dd></div>` : ""}
          ${p.brain_drain != null ? `<div><dt>✈️ Beyin göçü <small>${p.brain_drain_year}</small></dt><dd>${fmt.pct(p.brain_drain)} ${rank("brain_drain")}
            <span class="muted">yurt dışına göç eden mezunlar${p.brain_drain_cohort ? `, ${esc(p.brain_drain_cohort)} mezunları` : ""}</span></dd></div>` : ""}
          ${p.universities != null ? `<div><dt>🔬 Bilim</dt><dd>${fmt.int(p.universities)} üniversite ${rank("universities")}
            <span class="muted">Wikidata kayıtları</span></dd></div>
          <div><dt>🕌 İnanç</dt><dd>${fmt.int(p.historic_worship)} tarihî ibadet yeri ${rank("historic_worship")}
            <span class="muted">1900 öncesi; UNESCO ${fmt.int(p.unesco)} · antik kent ${fmt.int(p.ancient_cities)}</span></dd></div>` : ""}
          <div><dt>🎭 Müze <small>${p.museum_year}</small></dt><dd>${fmt.int(p.museums)} müze ${rank("museums")}
            <span class="muted">${fmt.int(p.museum_visitors)} ziyaretçi (${p.ranks.museum_visitors}.)</span></dd></div>
          ${p.geo_indications != null ? `<div><dt>🏷️ Coğrafi işaret</dt><dd>${fmt.int(p.geo_indications)} ürün ${rank("geo_indications")}
            <span class="muted">${p.geo_origin ? `${fmt.int(p.geo_origin)} menşe adı · ` : ""}${p.geo_top.map((g) => esc(g.name)).join(", ")}${p.geo_indications > p.geo_top.length ? "…" : ""}</span></dd></div>` : ""}
          ${p.drive_ankara_min != null ? `<div><dt>🚙 Ulaşım</dt><dd>${p.plate === "06" ? "Başkent" : `Ankara'ya ${fmt.lensValue({ format: "duration" }, p.drive_ankara_min)}`}
            <span class="muted">diğer illere ortalama ${fmt.lensValue({ format: "duration" }, p.drive_mean_min)}${p.airports ? ` · ${fmt.int(p.airports)} havalimanı, ${fmt.compact(p.airport_passengers)} yolcu (${esc(p.airport_period)})` : " · havalimanı yok"}</span></dd></div>` : ""}
          ${p.exports_try_mn != null ? `<div><dt>🚢 İhracat <small>${p.exports_year}</small></dt><dd>${esc(expMain)} ${rank("exports_try_mn")}
            <span class="muted">${expMain.endsWith("$") ? "" : `${esc(fmt.usdMn(p.exports_usd_mn))} · `}il toplamının ${fmt.pct(p.exports_share)}${p.exports_change != null ? ` · önceki yıla göre ${fmt.signedPct(p.exports_change)}` : ""}; firma merkezine göre</span></dd></div>` : ""}
          ${p.tourism_nights != null ? `<div><dt>🏨 Turizm <small>${p.tourism_year}</small></dt><dd>${fmt.compact(p.tourism_nights)} geceleme ${rank("tourism_nights")}
            <span class="muted">${fmt.compact(p.tourism_arrivals)} geliş${p.tourism_foreign_share != null ? ` · yabancı payı ${fmt.pct(p.tourism_foreign_share)}` : ""}${p.tourism_occupancy != null ? ` · doluluk ${fmt.pct(p.tourism_occupancy)}` : ""}; Bakanlık belgeli tesisler</span></dd></div>` : ""}
          ${p.power_mw != null ? `<div><dt>⚡ Enerji</dt><dd>${fmt.int(p.power_mw)} MW ${rank("power_mw")}
            <span class="muted">${fmt.int(p.power_plants)} santral${p.renewable_share != null ? ` · yenilenebilir ${fmt.pct(p.renewable_share)}` : ""}${p.mine_sites ? ` · ⛏️ ${fmt.int(p.mine_sites)} maden yatağı (${esc(p.mine_commodities.join(", "))})` : ""}${p.tech_parks ? ` · 🧪 ${fmt.int(p.tech_parks)} teknopark` : ""}${p.dams ? ` · 💧 ${fmt.int(p.dams)} baraj` : ""}</span></dd></div>` : ""}
          ${p.vehicles_per_1000 != null ? `<div><dt>🚗 Araç sahipliği</dt><dd>${fmt.int(p.vehicles_per_1000)} / 1000 kişi ${rank("vehicles_per_1000")}
            <span class="muted">otomobil ${fmt.int(p.cars_per_1000)} / 1000 · ${esc(p.vehicles_month)}</span></dd></div>` : ""}
        </dl>` : ""}
      ${p.climate_temp != null ? `<h3>İklim <small class="muted">1991–2020 · NASA POWER</small></h3>
        <dl class="stats">
          <div><dt>🌡️ Sıcaklık</dt><dd>${p.climate_temp.toLocaleString("tr-TR")} °C ${rank("climate_temp")}
            <span class="muted">Ocak ${p.climate_jan.toLocaleString("tr-TR")} °C · Temmuz ${p.climate_jul.toLocaleString("tr-TR")} °C</span></dd></div>
          <div><dt>🌧️ Yağış</dt><dd>${fmt.int(p.climate_prec)} mm/yıl ${rank("climate_prec")}
            <span class="muted">${fmt.int(p.climate_frost_days)} don günü / yıl · ~50 km ızgara, il merkezi</span></dd></div>
        </dl>
        ${climograph(p.climate_monthly)}` : ""}
      ${series ? `<h3>Zaman içinde</h3>
        ${series.population ? sparkline(series.population, { label: "👥 Nüfus", fmt: fmt.compact, mark: year }) : ""}
        ${pcSeries ? sparkline(pcSeries, { label: `💵 Kişi başı GSYH (${curName})`, fmt: (v) => money.perCapita(v), mark: year, color: "#7fc4b4" }) : ""}` : ""}
      ${p.top_districts ? `<h3>İlçeler <small class="muted">${fmt.int(p.districts)} ilçe</small></h3>
        <ul class="sym-list">${p.top_districts.map((d) => `<li>🏘️ <b>${esc(d.name)}</b> · ${fmt.int(d.population)} kişi</li>`).join("")}</ul>` : ""}
      ${registry && all ? originHtml(p, registry, all, ORIGIN.registry) : ""}
      ${birthplace && all ? originHtml(p, birthplace, all, ORIGIN.birthplace) : ""}
      ${symbols.length ? `<h3>Simgeler</h3><ul class="sym-list">${symbols.map((s) => `<li>${s.layer.emoji} <b>${fmt.int(s.count)}</b> ${esc(s.layer.name)}${
        s.sum != null ? ` · ${fmt.int(s.sum)} ${esc(s.layer.sum_label)}` : ""}
        <span class="muted">${s.top.map((t) => esc(t.n)).join(" · ")}${s.count > 3 ? " …" : ""}</span></li>`).join("")}</ul>` : ""}
      <h3>Arazi örtüsü</h3>
      <div class="terrain-bar" role="img" aria-label="Arazi örtüsü">
        ${cover.map((c) => `<span style="flex:${c.share};background:${c.color}" title="${esc(c.name)} ${fmt.pct(c.share)}"></span>`).join("")}
      </div>
      <ul class="terrain-legend">
        ${cover.slice(0, 6).map((c) => `<li><i style="background:${c.color}"></i>${esc(c.name)} <b>${fmt.pct(c.share)}</b></li>`).join("")}
      </ul>
      <p class="muted small">Orman payında 81 il içinde ${p.ranks.forest_pct}., tarım arazisinde ${p.ranks.crop_pct}.</p>
      <h3>Yer şekli</h3>
      <div class="terrain-bar" role="img" aria-label="Arazi bileşimi">
        ${terrain.map((t) => `<span style="flex:${t.share};background:${t.color}" title="${esc(t.name)} ${fmt.pct(t.share)}"></span>`).join("")}
      </div>
      <ul class="terrain-legend">
        ${terrain.map((t) => `<li><i style="background:${t.color}"></i>${esc(t.name)} <b>${fmt.pct(t.share)}</b></li>`).join("")}
      </ul>
      ${nation.planned_yields.length ? `<h3>Yakında</h3>
      <div class="planned">
        ${nation.planned_yields.map((y) => `<span class="chip" title="${esc(y.note)}">${y.emoji} ${esc(y.label)}</span>`).join("")}
      </div>` : ""}
      <p class="pn-foot">${p.cells} altıgen · Kaynak: TÜİK (ADNKS ${p.population_year}, il GSYH ${p.gdp_year}${p.hdi != null ? "" : "; Eurostat üzerinden"}), geoBoundaries, AWS Terrain Tiles, ESA WorldCover, Wikidata.
        <button class="link" data-guide>Rehberde kaynaklar ve yöntem</button></p>
    </div>`;
  el.hidden = false;
  el.querySelector("[data-close]").onclick = onClose;
  el.querySelector("[data-guide]").onclick = onGuide;
  el.querySelector("[data-compare]").onclick = onCompare;
  el.querySelector("[data-card]").onclick = onCard;
  el.querySelector("[data-link]").onclick = onLink;
}

export function closeProvincePanel() {
  $("#panel").hidden = true;
}

// İl × il matrisleri (TÜİK): memleket (nüfusa kayıtlı il × ikamet ili) ve doğum yeri (doğum ili × ikamet ili).
const ORIGIN = {
  registry: { title: "Memleket bağları", what: "nüfusuna kayıtlı", away: "diaspora_share", local: "native_share",
              out: "🧳 Hemşehriler nerede?", inn: "🏡 Burada yaşayanlar nereli?" },
  birthplace: { title: "Göç (doğum yeri)", what: "doğumlu", away: "born_away_share", local: "born_here_share",
                out: "🧭 Burada doğanlar nerede?", inn: "🚚 Buraya kimler göçtü?" },
};

function originHtml(p, reg, provinces, o) {
  const self = provinces.indexOf(p);
  const top = (arr) => arr.map((v, j) => ({ j, v })).filter((x) => x.j !== self && x.v > 0).sort((a, b) => b.v - a.v).slice(0, 5);
  const out = top(reg.row), inn = top(reg.col);
  const regTotal = reg.row.reduce((a, b) => a + b, 0);
  const resTotal = reg.col.reduce((a, b) => a + b, 0);
  const li = (x, total) => `<li>${esc(provinces[x.j].name)} <b>${fmt.compact(x.v)}</b> <span class="muted">${fmt.pct(x.v / total)}</span></li>`;
  return `<h3>${o.title} <small class="muted">${reg.year}</small></h3>
    <p class="muted small">${esc(p.name)} ${o.what} ${fmt.compact(regTotal)} kişi: başka illerde yaşayanların payı ${fmt.pct(p[o.away])}.
      İlde yaşayanlar içinde ${esc(p.name)} ${o.what} olanların payı ${fmt.pct(p[o.local])}.</p>
    <div class="reg-cols"><div><b class="reg-h">${o.out}</b><ol class="reg-list">${out.map((x) => li(x, regTotal)).join("")}</ol></div>
      <div><b class="reg-h">${o.inn}</b><ol class="reg-list">${inn.map((x) => li(x, resTotal)).join("")}</ol></div></div>`;
}
