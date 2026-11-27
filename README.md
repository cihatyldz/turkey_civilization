# turkciv: Türkiye bir strateji oyunu haritası olarak

Gerçek Türkiye verisini Civilization tarzı bir 4X strateji haritası gibi çizen, sunucusuz statik bir site.
Altıgen arazi, 81 il "şehir" olarak, il sınırları "kültür sınırı" olarak çiziliyor; hepsi kamu verisinden üretiliyor.

Fikir Andrej Karpathy'nin [usaciv](https://karpathy.ai/usaciv/) projesinden geliyor. Bu depo kodunu kopyalamıyor;
aynı fikri Türkiye verisiyle, kendi kodumuzla ve usaciv'de olmayan katmanlarla yeniden kuruyor.

> Durum: **v0.2**. Ayrıntılar ve sıradaki işler için [docs/ROADMAP.md](docs/ROADMAP.md).

![turkciv önizleme: Türkiye'nin altıgen strateji haritası](docs/img/onizleme.png)

**Neler var:**

- ~14 bin altıgenlik arazi: rakımdan yer şekli (dağ, tepelik, plato, ova), ESA WorldCover'dan bitki örtüsü (orman,
  tarım, bozkır…), göller, deniz derinliği; dağ, tepe ve ağaç simgeleri
- 81 il plakalı şehir afişleriyle, bölge renginde il sınırları; il paneli (nüfus, GSYH, kişi başı GSYH, arazi örtüsü,
  deprem, 81 il içindeki sıralar, zaman grafikleri)
- 14 lens: bölgeler, nüfus, yoğunluk, nüfus değişimi, GSYH, kişi başı GSYH, orman, tarım, yapılaşma, deprem, diri fay, rakım, engebe…
- **Zaman makinesi:** nüfus 2007–2024, GSYH 2004–2024; yıl kaydırıcısı ve oynatma
- **Para birimi:** GSYH'yi TL, dolar, euro ya da gram altın cinsinden (TCMB EVDS yıllık ortalama kurları)
- **İl karşılaştırma** ve paylaşılabilir **PNG il kartı**; deprem katmanında büyük depremler ve diri faylar
- Arama, kaynakları ve yöntemi anlatan Rehber, paylaşılabilir bağlantı (`#il=06&vs=34&katman=gdp_pc&yil=2015&para=usd`)

![Deprem lensi: 1900'den beri deprem enerjisi, diri faylar ve büyük depremler](docs/img/deprem.png)

## Hızlı başlangıç

Windows'ta tek komut: `powershell -ExecutionPolicy Bypass -File scripts/setup_dev.ps1`

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

turkciv serve          # http://localhost:8000: app/data hazır geldiği için hemen çalışır
turkciv build          # veriyi kaynaklardan yeniden üretir (ağ erişimi; .env'de TURKCIV_TUIK_KEY ve TURKCIV_EVDS_KEY önerilir)
python -m pytest       # testler
```

Yayınlama: `main`'e her birleşmede `.github/workflows/pages.yml` `app/` klasörünü GitHub Pages'e yükler
(bir kez Settings → Pages → Source: **GitHub Actions** seçin). Her push ve PR'da `ci.yml` testleri çalıştırır.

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
| `query/` | Dış kaynaklara giden sorgular (Wikidata SPARQL, …). |
| `src/turkciv/` | Python veri hattı: `sources/` (indiriciler), `geo/` (projeksiyon, altıgen ızgara), `pipeline/` (katmanları üreten adımlar). |
| `scripts/` | Yardımcı betikler (iskelet kurulumu, derleme). |
| `tests/` | pytest testleri. |
| `docs/` | Mimari, veri sözleşmeleri, branch akışı, yol haritası. |
| `docs_untracked/` | Kişisel notlar (depoya girmez). |

Branch düzeni ve katkı kuralları: [docs/BRANCHING.md](docs/BRANCHING.md).

## Veri kaynakları ve atıflar

| Katman | Kaynak | Lisans |
|---|---|---|
| İl sınırları | [geoBoundaries](https://www.geoboundaries.org/) gbOpen TUR ADM1 (OpenStreetMap kaynaklı) | CC BY-SA 2.0 / © OpenStreetMap katkıcıları |
| Rakım | [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen Terrarium; SRTM, ETOPO1 vd.) | Kaynak başına atıf ([liste](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)) |
| Göller | [Natural Earth](https://www.naturalearthdata.com/) 1:10m lakes | Kamu malı |
| Nüfus, il GSYH ve sektörler, insani gelişme, müze, bebek ölümü, araçlar | [TÜİK Veri Portalı SDMX](https://veriportali.tuik.gov.tr/) (API anahtarı gerekir; nüfus 2007–2025) | Kaynak gösterilerek |
| Nüfus (yedek, anahtar yoksa) | TÜİK ADNKS, [Eurostat demo_r_pjanaggr3](https://ec.europa.eu/eurostat/databrowser/view/demo_r_pjanaggr3/default/table) (NUTS 3) üzerinden | Eurostat yeniden kullanım politikası (kaynak gösterilerek) |
| İl GSYH (yedek) | TÜİK Bölgesel Hesaplar, [Eurostat nama_10r_3gdp](https://ec.europa.eu/eurostat/databrowser/view/nama_10r_3gdp/default/table) üzerinden | Eurostat yeniden kullanım politikası (kaynak gösterilerek) |
| Arazi örtüsü | [ESA WorldCover 10 m 2021 v200](https://esa-worldcover.org/) (AWS Open Data, COG önizleme katmanı) | CC BY 4.0 · © ESA WorldCover project 2021 |
| Depremler | [USGS ComCat](https://earthquake.usgs.gov/data/comcat/) (1900+, M≥4,5) | Kamu malı |
| Diri faylar | [GEM Global Active Faults](https://github.com/GEMScienceTools/gem-global-active-faults) (EMME) | CC BY-SA 4.0 |
| Döviz kurları, gram altın | [TCMB EVDS](https://evds3.tcmb.gov.tr/) (yıllık ortalama; API anahtarı gerekir) · yedek: [ECB referans kurları](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) | Kaynak gösterilerek |
| İl merkezi koordinatları | [Wikidata](https://www.wikidata.org/) | CC0 |

Tüm kaynakların ayrıntısı (URL, indirme tarihi, SHA-256) derleme sırasında `app/data/sources.json`'a yazılır ve sitedeki
**Rehber** penceresinde görünür.
