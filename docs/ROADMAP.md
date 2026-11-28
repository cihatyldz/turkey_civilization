# Yol haritası

## v0.1: prototip

- [x] Veri hattı: geoBoundaries il sınırları, AWS Terrain Tiles rakımı, Natural Earth gölleri, Wikidata il merkezleri
- [x] ~14 bin altıgenlik ızgara (7 km yarıçap), kara/deniz/göl, 4 yer şekli sınıfı (dağ, tepelik, plato, ova)
- [x] 81 il "şehir" olarak: plakalı sancaklar, bölge renginde kültür sınırları, il paneli, 81 il içindeki sıralar
- [x] Arama (ad ya da plaka), Rehber (kaynak künyesi), paylaşılabilir URL, mobil düzen

## v0.2

- [x] İl karşılaştırma (`#il=06&vs=34`) ve paylaşılabilir 1200×630 PNG il kartı
- [x] Bitki örtüsü (ESA WorldCover): orman, tarım, yapılaşma katmanları
- [x] Zaman makinesi (nüfus, GSYH), döviz ve altın (TCMB EVDS)
- [x] Deprem: USGS 1900+ deprem enerjisi, GEM diri fayları, büyük depremler

## v0.3

- [x] **TÜİK SDMX:** nüfus 2025, sektörel GSYH, insani gelişme, müze, bebek ölümü, araçlar (Eurostat yedek)
- [x] **Yedi gösterge** üst çubukta: Nüfus, GSYH, Yiyecek, Üretim, Kültür, Bilim, İnanç
- [x] **Harikalar ve simgeler:** UNESCO, antik kentler, müzeler, tarihî ibadet yerleri, üniversiteler
- [x] **Ulaşım:** otoyol, demiryolu, feribot, havalimanları (DHMİ yolcuları), limanlar, OSRM sürüş süresi
- [x] **Enerji ve sanayi:** santraller ve kurulu güç (OSM), madenler (USGS MRDS), teknoparklar
- [x] **İklim** (NASA POWER 1991–2020) ve iklim grafiği; il rozetleri; karşılaştırmada radar
- [x] Katman grupları, Türkçe terimler (Rehber, Katmanlar), il adları her zaman görünür

## v0.4

- [x] **973 ilçe:** sınırlar, ad ve nüfus yakın görünümde, ilçe yoğunluğu katmanı, il panelinde en kalabalık ilçeler
- [x] **Memleket bağları** (TÜİK nüfusa kayıtlı il × ikamet ili): oklar, yerlilik katmanı, il panelinde iki yönlü liste
- [x] **Yangınlar** (Copernicus EFFIS 2016–2026): büyük yangın simgeleri, hücre ve il yanan alanı, yıl yıl
- [x] **Üst çubuk usaciv gibi:** göstergeler tıklanınca altlarında ulusal rapor; üzerine gelince ipucu kutusu yok
- [x] Tarayıcı senaryoları depoda (`tests/browser/`), Claude Code yapılandırması (`CLAUDE.md`, ajanlar, skill'ler)

## v0.5: bu sürüm

- [x] **Toplum katmanları** (TÜİK): doğurganlık, medyan yaş, beklenen okullaşma süresi, beyin göçü; rozetler
- [x] **Coğrafi işaretler** (TÜRKPATENT, 1.915 tescil): katman, il panelinde öne çıkan ürünler, rozet
- [x] **İl ihracatı** (TİM 2019–2025): katman, zaman makinesi, para birimi çevirisi, il paneli
- [x] **Barajlar** (Wikidata, 648): simgeler, kurulu güç, akarsu; il panelinde baraj sayısı
- [x] Katman satırı sığmadığında kenar solması ve tekerlekle kaydırma; Kültür grubu "Kültür ve eğitim"

## Sonraki sürüm (develop)

- [x] **Turizm** (Kültür ve Turizm Bakanlığı 2025): geceleme katmanı, il panelinde yabancı payı ve doluluk
- [x] **Sağlık** (Sağlık Bakanlığı yıllığı 2024): hastane yatağı ve hekim katmanları, il paneli
- [x] **Hava kalitesi** (EEA 2022): 152 istasyon, PM10 düzeyine göre renkli simgeler, il panelinde istasyon ortalaması
- [x] **Deprem tehlikesi** (ESHM20, 475 yıllık PGA): altıgen katmanı, il panelinde ortalama ve en yüksek PGA
- [x] **Göç (doğum yeri)** (TÜİK doğum ili × ikamet ili 2025): katman, oklar, il panelinde iki yönlü liste
- [x] İl paneli açıkken katman satırı aktif katmana kayar

## Sıradaki adaylar

### Yapılabilirliği araştırılıyor

| Fikir | Durum |
|---|---|
| Kütüphaneler | TÜİK SDMX'te yok; OSM'de ~800 kayıt (resmî sayının altında), il sıralaması yanıltıcı olur |
| Tarım ürün çeşitliliği | TÜİK bitkisel üretim SDMX'te yok |
| Baraj doluluğu | Yalnız bazı şehirlerde (İSKİ, İZSU), sürekli güncelleme ister |
| Sulama (DSİ), taşkın riski (JRC) | Açık il verisi sınırlı |

### Diğer

- **Resmî deprem tehlikesi:** AFAD TDTH (sunucu otomatik erişime bağlantıyı kapatıyor; şimdilik ESHM20 kullanılıyor)
- **Yıllık iç göç akışları:** TÜİK API'sinde il-il yıllık göç matrisi yok (DF_ICGOC_T01 yalnız Türkiye); ömür boyu göç doğum yeri matrisiyle gösteriliyor

### Hassas, önerilmiyor

- LGS/YKS il ortalamaları, suç istatistikleri: bölgesel damgalama riski
