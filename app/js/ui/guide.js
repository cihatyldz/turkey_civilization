// Rehber: her sayının ne olduğu ve nereden geldiği (kaynaklar ve yöntem). Yardım penceresi de burada.

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";

export function openGuide(ctx, page = "yields") {
  const { nation, lenses, world, sources, rates } = ctx;
  const pages = {
    yields: ["Göstergeler", () => `
      <p>Üst bardaki göstergeler, Civilization'daki şehir verimlerinin (yiyecek, üretim, altın…) gerçek hayattaki karşılıkları.</p>
      ${nation.yields.map((y) => `<h4>${y.emoji} ${esc(y.label)}</h4><p>${esc(y.description)}</p>`).join("")}
      <h4>Yakında</h4><ul>${nation.planned_yields.map((y) => `<li>${y.emoji} <b>${esc(y.label)}</b>: ${esc(y.note)}</li>`).join("")}</ul>`],
    lenses: ["Katmanlar", () => lenses.lenses.map((l) => `<h4>${l.emoji} ${esc(l.name)}</h4><p>${esc(l.description)}
      <span class="muted">${l.scope === "province" ? "İl düzeyinde" : "Altıgen düzeyinde"}${l.unit ? " · " + esc(l.unit) : ""}</span></p>`).join("")],
    terrain: ["Arazi", () => `
      <p>Her altıgen ≈ ${fmt.int(3 * Math.sqrt(3) / 2 * world.grid.radius ** 2)} km². Arazi sınıfı, altıgene düşen ~1 km'lik rakım örneklerinden
      (ortalama, en yüksek ve standart sapma) kurallarla çıkar; sırayla denenir, ilk tutan kazanır:</p>
      <ul>${world.tables.terrain.map((t) => `<li><b>${esc(t.name)}</b>: ${esc(t.rule)}</li>`).join("")}</ul>
      ${Object.entries(world.tables.notes).map(([k, v]) => `<p><b>${esc(k)}</b>: ${esc(v)}</p>`).join("")}
      <h4>Arazi örtüsü</h4>
      <p>ESA WorldCover 2021 haritasının (~590 m önizleme katmanı) altıgene düşen örneklerinden her sınıfın payı hesaplanır;
      arazi görünümündeki renk bu sınıf renklerinin oranlara göre karışımıdır. Yüksek platolardaki otlaklar bozkır tonuyla çizilir.</p>
      <ul>${(world.tables.cover || []).map((c) => `<li><i class="sw" style="background:${c.color}"></i> ${esc(c.name)}</li>`).join("")}</ul>`],
    quakes: ["Deprem", () => `
      <p><b>Bu bir tehlike haritası değildir.</b> Türkiye'nin resmî deprem tehlike haritası AFAD'ın
      <a href="https://tdth.afad.gov.tr/" target="_blank" rel="noopener">TDTH</a>'sidir. Buradaki katmanlar geçmişi gösterir:</p>
      <ul>
        <li><b>Deprem katmanı:</b> USGS ComCat kataloğundaki 1900'den beri M≥4,5 depremlerin sismik momentleri, altıgen merkezinden
          uzaklığa göre Gauss ağırlığıyla (30 km) toplanır ve tek bir depremin büyüklüğüne (eşdeğer büyüklük, Mw) çevrilir.</li>
        <li><b>Diri fay:</b> GEM Global Active Faults (Türkiye için EMME kataloğu) fay izlerine altıgen adımıyla uzaklık.</li>
        <li><b>İl istatistikleri</b> (M≥5 sayısı, en büyük deprem) katalogdaki merkez üssünün düştüğü ile göredir; büyük depremlerde
          merkez üssü il sınırına yakın olabilir (ör. 2023 Pazarcık depremi katalogda Gaziantep sınırı içinde).</li>
        <li>1964 öncesi kayıtlar (ISC-GEM) daha seyrek ve konumları daha belirsizdir.</li>
      </ul>`],
    rates: ["Kurlar", () => !rates ? "<p>Kur verisi yok.</p>" : `
      <p>GSYH'nin dolar, euro ve gram altın karşılıkları her yılın <b>yıllık ortalama</b> kuruyla hesaplanır
      (${rates.source === "tcmb_evds" ? "TCMB EVDS: döviz alış kuru, külçe altın satış fiyatı" : "ECB euro referans kurları"}).
      Nominal TL yıllar arasında enflasyon yüzünden karşılaştırılamaz; dolar, euro ya da altın daha tutarlı bir ölçü verir.</p>
      <table class="rates"><thead><tr><th>Yıl</th><th>1 $</th><th>1 €</th><th>1 gr altın</th></tr></thead><tbody>
      ${rates.years.map((y, k) => `<tr><td>${y}</td>${["usd_try", "eur_try", "gold_try_gram"].map((key) =>
        `<td>${rates[key][k] == null ? "—" : rates[key][k].toLocaleString("tr-TR", { maximumFractionDigits: 2 }) + " ₺"}</td>`).join("")}</tr>`).reverse().join("")}
      </tbody></table>`],
    sources: ["Kaynaklar", () => sources.map((s) => `
      <div class="src">
        <h4><a href="${esc(s.homepage)}" target="_blank" rel="noopener">${esc(s.title)}</a></h4>
        <div class="muted">${esc(s.publisher)} · ${esc(s.license)}</div>
        <div>Sürüm: ${esc(s.vintage)} · Kullanıldığı yer: ${s.used_for.map(esc).join(", ")}</div>
        <div class="muted">${s.file_count} dosya, ${fmt.int(s.bytes / 1024)} KB${s.files[0]?.retrieved ? " · indirildi " + esc(s.files[0].retrieved) : ""}${s.files[0]?.revision ? " · revizyon " + s.files[0].revision : ""}</div>
      </div>`).join("")],
  };
  $("#guide-nav").innerHTML = Object.entries(pages).map(([id, [name]]) =>
    `<button data-page="${id}" aria-current="${id === page}">${esc(name)}</button>`).join("");
  $("#guide-body").innerHTML = `<h2>${esc(pages[page][0])}</h2>${pages[page][1]()}`;
  $("#guide-nav").onclick = (e) => {
    const b = e.target.closest("[data-page]");
    if (b) openGuide(ctx, b.dataset.page);
  };
  openModal("#guide");
}

export function openHelp() {
  $("#help .modal-card").innerHTML = `
    <button class="icon-btn close" data-close aria-label="Kapat">✕</button>
    <h2>Nasıl kullanılır</h2>
    <table class="keys">
      <tr><td>Sürükle</td><td>Haritayı kaydır</td></tr>
      <tr><td>Tekerlek · iki parmak</td><td>Yakınlaş / uzaklaş</td></tr>
      <tr><td>Tıkla</td><td>İli seç ve panelini aç</td></tr>
      <tr><td><kbd>/</kbd></td><td>İl ara (ad ya da plaka)</td></tr>
      <tr><td>⚔️ Karşılaştır</td><td>İl panelinden; sonra ikinci ili haritadan ya da aramadan seç</td></tr>
      <tr><td>🖼️ Kart</td><td>İlin ya da karşılaştırmanın paylaşılabilir PNG kartını indir</td></tr>
      <tr><td><kbd>L</kbd> · <kbd>Shift</kbd>+<kbd>L</kbd></td><td>Sonraki / önceki katman</td></tr>
      <tr><td><kbd>+</kbd> <kbd>−</kbd> · ok tuşları</td><td>Yakınlaş · kaydır</td></tr>
      <tr><td><kbd>0</kbd></td><td>Tüm Türkiye</td></tr>
      <tr><td><kbd>[</kbd> <kbd>]</kbd> · <kbd>boşluk</kbd></td><td>Zamanlı katmanlarda önceki / sonraki yıl · oynat</td></tr>
      <tr><td><kbd>Esc</kbd></td><td>Paneli / pencereyi kapat</td></tr>
    </table>
    <p class="muted">Bağlantı (URL) seçili ili, karşılaştırmadaki ikinci ili ve katmanı taşır (<code>#il=06&amp;vs=34&amp;katman=density</code>); paylaşırsanız aynı görünüm açılır.</p>`;
  openModal("#help");
}

function openModal(sel) {
  const m = $(sel);
  m.hidden = false;
  m.onclick = (e) => { if (e.target === m || e.target.closest("[data-close]")) m.hidden = true; };
}

export function closeModals() {
  let closed = false;
  for (const m of document.querySelectorAll(".modal")) if (!m.hidden) { m.hidden = true; closed = true; }
  return closed;
}
