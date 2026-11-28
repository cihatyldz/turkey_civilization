# turkciv: Türkiye bir strateji oyunu haritası olarak

Gerçek Türkiye verisini Civilization tarzı bir 4X strateji haritası gibi çizen, sunucusuz statik bir site.
Altıgen arazi, 81 il "şehir" olarak, il sınırları "kültür sınırı" olarak çiziliyor; hepsi kamu verisinden üretiliyor.

Fikir Andrej Karpathy'nin [usaciv](https://karpathy.ai/usaciv/) projesinden geliyor. Bu depo kodunu kopyalamıyor;
aynı fikri Türkiye verisiyle, kendi kodumuzla ve usaciv'de olmayan katmanlarla yeniden kuruyor.

**Canlı:** https://cihatyldz.github.io/turkey_civilization/

> Durum: **v0.5**. Ayrıntılar ve sıradaki işler için [docs/ROADMAP.md](docs/ROADMAP.md).

![turkciv önizleme: Türkiye'nin altıgen strateji haritası](docs/img/onizleme.png)

**Neler var:**

- ~14 bin altıgenlik arazi: rakımdan yer şekli, ESA WorldCover'dan bitki örtüsü, göller, deniz derinliği
- 81 il plakalı sancaklarla (adlar her zaman görünür), **973 ilçe** sınırı ve nüfusu yakın görünümde
- **Üst çubukta yedi gösterge** (Nüfus, GSYH, Yiyecek, Üretim, Kültür, Bilim, İnanç): her birine tıklayınca ulusal
  rapor (bölgelere ve illere göre sıralama, zaman grafiği); "Türkiye"ye tıklayınca ülke özeti
- **49 katman, yedi grupta:**
  - Halk: bölgeler, nüfus, yoğunluk, nüfus değişimi, ilçe yoğunluğu, **memleket bağları**, **göç (doğum yeri)**, yerlilik, insani gelişme, bebek ölümü,
    doğurganlık, medyan yaş, **hastane yatağı**, **hekim**
  - Ekonomi: GSYH, kişi başı GSYH, tarım ve sanayi katma değeri ve payları, **il ihracatı**, **turizm**, kurulu elektrik gücü
  - Kültür ve eğitim: müze ziyaretçisi ve sayısı, üniversiteler, tarihî miras, teknoparklar, **coğrafi işaretli ürünler**, okullaşma süresi, **beyin göçü**
  - Doğa: orman, tarım, yapılaşma, rakım, engebe
  - İklim (1991–2020): sıcaklık, yağış, ocak, temmuz, don günü
  - Ulaşım: seçili ilden **sürüş süresi**, havalimanı yolcusu, araç sahipliği
  - Afet: deprem, **deprem tehlikesi** (ESHM20), diri fay, **yangınlar** ve yıllık yanan alan
- **Simgeler:** UNESCO alanları, antik kentler, müzeler, tarihî ibadet yerleri, üniversiteler, otoyol/demiryolu/feribot,
  havalimanları, limanlar, 1.800 santral, 648 baraj, 152 hava kalitesi istasyonu, madenler, teknoparklar, 100 ha üstü yangınlar
- **Zaman makinesi:** nüfus 2007–2025, GSYH 2000–2024, ihracat 2019–2025, yanan alan 2016–2026; yıl kaydırıcısı ve oynatma
- **Para birimi:** parasal her değer TL, dolar, euro ya da gram altın cinsinden (TCMB EVDS yıllık ortalama kurları)
- **İl paneli:** sıralar, rozetler ("en kalabalık 5 il"…), ekonomik yapı, iklim grafiği, ilçeler, memleket bağları
  (hemşehriler nerede yaşıyor, ilde yaşayanlar nereli); **il karşılaştırma** radar grafiğiyle ve **PNG il kartı**
- Arama, kaynakları ve yöntemi anlatan **Rehber**, paylaşılabilir bağlantı (`#il=06&vs=34&katman=gdp_pc&yil=2015&para=usd`)

![Deprem katmanı: 1900'den beri deprem enerjisi, diri faylar ve büyük depremler](docs/img/deprem.png)

## Hızlı başlangıç

Windows'ta tek komut: `powershell -ExecutionPolicy Bypass -File scripts/setup_dev.ps1`

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

turkciv serve                  # http://localhost:8000: app/data hazır geldiği için hemen çalışır
turkciv build                  # veriyi kaynaklardan yeniden üretir (ağ erişimi; .env'de TURKCIV_TUIK_KEY ve TURKCIV_EVDS_KEY önerilir)
python -m pytest               # birim testleri
node tests/browser/run.mjs     # tarayıcı senaryoları (Edge/Chrome headless; önce: turkciv serve --port 8765)
```

TÜİK anahtarı yoksa nüfus ve GSYH Eurostat'tan gelir (TÜİK'e özgü katmanlar ve ilçeler düşer); EVDS anahtarı yoksa
kurlar ECB'den gelir (altın olmadan).

Yayınlama: `main`'e her birleşmede `.github/workflows/pages.yml` `app/` klasörünü GitHub Pages'e yükler.
Her push ve PR'da `ci.yml` testleri çalıştırır.

Docker:

```bash
docker build -t turkciv .
docker run --rm -p 8080:8080 turkciv
```

## Klasör yapısı

| Klasör | İçerik |
|---|---|
| `app/` | Statik site (HTML, CSS, düz JS + canvas). `app/data/` veri hattının ürettiği JSON'lar. |
| `config/` | Ayarlar (`settings.yaml`) ve veri kaynakları kataloğu (`sources.yaml`). |
| `query/` | Dış kaynaklara giden sorgular (Wikidata SPARQL). |
| `src/turkciv/` | Python veri hattı: `sources/` (indiriciler), `geo/` (projeksiyon, altıgen ızgara), `pipeline/` (katmanları üreten adımlar). |
| `scripts/` | Yardımcı betikler (iskelet kurulumu, geliştirme ortamı). |
| `tests/` | pytest testleri; `tests/browser/` tarayıcı senaryoları. |
| `docs/` | Veri sözleşmeleri, branch akışı, yol haritası. |
| `tasks/` | Yapılacaklar ve çalışırken çıkarılan dersler. |
| `.claude/` | Claude Code ajanları ve skill'leri (`CLAUDE.md` dosyalarıyla birlikte). |
| `docs_untracked/` | Kişisel notlar (depoya girmez). |

Branch düzeni ve katkı kuralları: [docs/BRANCHING.md](docs/BRANCHING.md).

## Veri kaynakları ve atıflar

| Katman | Kaynak | Lisans |
|---|---|---|
| İl ve ilçe sınırları | [geoBoundaries](https://www.geoboundaries.org/) gbOpen TUR ADM1/ADM2 (OpenStreetMap kaynaklı) | CC BY-SA 2.0 / © OpenStreetMap katkıcıları |
| Rakım | [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen Terrarium; SRTM, ETOPO1 vd.) | Kaynak başına atıf ([liste](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)) |
| Göller, yollar, demiryolları, limanlar | [Natural Earth](https://www.naturalearthdata.com/) 1:10m | Kamu malı |
| Nüfus (il, ilçe), memleket ve doğum yeri matrisleri, il GSYH ve sektörler, insani gelişme, müze, bebek ölümü, araçlar, doğurganlık, medyan yaş, okullaşma, beyin göçü | [TÜİK Veri Portalı SDMX](https://veriportali.tuik.gov.tr/) (API anahtarı gerekir) | Kaynak gösterilerek |
| Nüfus ve GSYH (yedek) | TÜİK verisi, [Eurostat](https://ec.europa.eu/eurostat/) NUTS 3 tabloları üzerinden | Eurostat yeniden kullanım politikası |
| Arazi örtüsü | [ESA WorldCover 10 m 2021 v200](https://esa-worldcover.org/) | CC BY 4.0 · © ESA WorldCover project 2021 |
| Depremler | [USGS ComCat](https://earthquake.usgs.gov/data/comcat/) (1900+, M≥4,5) | Kamu malı |
| Deprem tehlikesi (PGA, 475 yıl) | [ESHM20, EFEHR](https://www.efehr.org/earthquake-hazard/hazard-map/) (Türkiye'nin resmî haritası AFAD TDTH'dir) | CC BY 4.0 |
| Diri faylar | [GEM Global Active Faults](https://github.com/GEMScienceTools/gem-global-active-faults) | CC BY-SA 4.0 |
| Yangınlar | [Copernicus EFFIS](https://forest-fire.emergency.copernicus.eu/) yanan alan haritalaması | Copernicus veri politikası |
| İklim normalleri | [NASA POWER](https://power.larc.nasa.gov/) 1991–2020 | Kısıtlamasız, kaynak gösterilerek |
| Döviz kurları, gram altın | [TCMB EVDS](https://evds3.tcmb.gov.tr/) (API anahtarı gerekir) · yedek: [ECB](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) | Kaynak gösterilerek |
| UNESCO alanları | [UNESCO Dünya Mirası Listesi](https://whc.unesco.org/en/list/) | UNESCO kullanım koşulları |
| İl merkezleri, antik kentler, müzeler, üniversiteler, ibadet yerleri, barajlar | [Wikidata](https://www.wikidata.org/) | CC0 |
| Santraller, teknoparklar | [OpenStreetMap](https://www.openstreetmap.org/copyright) (Overpass) | ODbL 1.0 |
| Havalimanları ve yolcular | [OurAirports](https://ourairports.com/data/), [DHMİ istatistikleri](https://www.dhmi.gov.tr/Sayfalar/Istatistikler.aspx) | Kamu malı / kaynak gösterilerek |
| Sürüş süreleri | [OSRM](https://project-osrm.org/) (OpenStreetMap yol ağı) | ODbL |
| Maden yatakları | [USGS MRDS](https://mrdata.usgs.gov/mrds/) | Kamu malı |
| Coğrafi işaretli ürünler | [TÜRKPATENT Coğrafi İşaret Portalı](https://ci.turkpatent.gov.tr/cografi-isaretler) (tescil listesi) | Resmî sicil, kaynak gösterilerek |
| Hava kalitesi istasyonları (PM10, PM2,5, NO₂) | [EEA istasyon yıllık istatistikleri](https://zenodo.org/records/17085064) (Ulusal Hava Kalitesi İzleme Ağı) | CC BY 4.0 |
| Hastane yatağı, hekim | [Sağlık Bakanlığı Sağlık İstatistikleri Yıllığı](https://www.saglik.gov.tr/TR-114952/saglik-istatistikleri-yilligi-2024.html) (il tabloları) | Kaynak gösterilerek |
| Turizm (geceleme, doluluk) | [Kültür ve Turizm Bakanlığı konaklama istatistikleri](https://yigm.ktb.gov.tr/TR-201120/konaklama-istatistikleri.html) | Kaynak gösterilerek |
| İl ihracatı | [TİM iller bazında ihracat](https://tim.org.tr/tr/ihracat-rakamlari) (firmanın kanuni merkezine göre) | Kaynak gösterilerek |

Tüm kaynakların ayrıntısı (URL, indirme tarihi, SHA-256) derleme sırasında `app/data/sources.json`'a yazılır ve sitedeki
**Rehber** penceresinde görünür.
