# Yol haritası

## v0.1: prototip

- [x] Veri hattı: geoBoundaries il sınırları, AWS Terrain Tiles rakımı, Natural Earth gölleri, Wikidata il merkezleri
- [x] ~14 bin altıgenlik ızgara (7 km yarıçap), kara/deniz/göl, 4 yer şekli sınıfı (dağ, tepelik, plato, ova)
- [x] 81 il "şehir" olarak: plakalı afişler, bölge renginde kültür sınırları, il paneli, 81 il içindeki sıralar
- [x] Arama (ad ya da plaka), Almanak (kaynak künyesi), paylaşılabilir URL, mobil düzen

## v0.2: bu sürüm

- [x] **İl düellosu:** iki ili yan yana karşılaştırma (`#il=06&vs=34`)
- [x] **Paylaşılabilir il kartı:** 1200×630 PNG (il ya da düello), bağlantı kopyalama
- [x] **Bitki örtüsü:** ESA WorldCover; arazi rengi örtü oranlarının karışımı, ağaç simgeleri; Orman, Tarım, Yapılaşma lensleri
- [x] **Resmî seriler:** nüfus ve GSYH Wikipedia yerine TÜİK/Eurostat (NUTS 3): nüfus 2024, GSYH 2024
- [x] **Zaman makinesi:** nüfus 2007–2024, GSYH 2004–2024; yıl kaydırıcısı, oynatma, nüfus değişimi lensi, il grafikleri
- [x] **Döviz ve altın:** GSYH'yi TL, dolar, euro ya da gram altın cinsinden gösterme (TCMB EVDS), yıllık kur tablosu
- [x] **Deprem:** USGS 1900+ deprem enerjisi, GEM diri fayları, büyük depremler haritada, il deprem istatistikleri

## Sıradaki adaylar

### Verimleri doldurmak (usaciv'in çekirdeği)

| Verim | Önerilen veri | Kaynak |
|---|---|---|
| 🌾 Yiyecek | Tarım istihdamı, bitkisel/hayvansal üretim değeri; kıyı illerinde su ürünleri | TÜİK, SGK, TÜİK Su Ürünleri |
| ⚙️ Üretim | Sanayi + inşaat istihdamı, OSB sayısı | SGK il istatistikleri, Sanayi ve Teknoloji Bak. |
| 🔬 Bilim | Ar-Ge harcaması, üniversite/öğrenci, patent | TÜİK Ar-Ge, YÖK, TÜRKPATENT |
| 🎭 Kültür | Müze ve ören yeri ziyaretçisi, tescilli taşınmaz kültür varlığı | Kültür ve Turizm Bak. |
| 🕌 İnanç | Tarihî ibadet yapıları | Vakıflar Genel Müdürlüğü |

### Katmanlar

- **Coğrafi işaretli ürünler = lüks kaynaklar** (TÜRKPATENT): Antep fıstığı, Malatya kayısısı, Rize çayı…
- **Harikalar:** UNESCO alanları ve antik kentler (Efes, Göbeklitepe, Truva…); ileride dönemlere göre sınırlar
- **İç göç akışları** (TÜİK il-il göç matrisi), oklarla
- **Resmî deprem tehlikesi:** AFAD TDTH (PGA), verisi erişilebilir olursa mevcut tarihsel lensin yanına
- **İklim lensi** (MGM normalleri: sıcaklık, yağış) · **Orman yangınları** (Copernicus EFFIS) · **Hava kalitesi** (Bakanlık izleme ağı)
- **Sağlık altyapısı** (yatak, hekim başına nüfus) · **Turizm** · **İlçe düzeyi** (973 ilçe merkezi)
- **Ulaşım** (otoyol, YHT, DHMİ, limanlar) · **Enerji ve madenler** (barajlar, RES/GES, santraller, MAPEG)
- **Baraj doluluk** (DSİ/İSKİ): sürekli güncelleme ister, statik siteye uyumu düşünülmeli
- **Taşkın riski** (DSİ havza haritaları): veri parçalı

### Etkileşim

- **Quiz / tahmin modu:** "Bu ilin nüfusu kaç?" (okullar için)
- **Rozetler:** "en hızlı büyüyen", "en ormanlık" gibi otomatik il rozetleri (zaman serileri artık hazır)
- **Sürüş süresi:** il-il önceden hesaplanmış OSM rota matrisi

### Hassas, önerilmiyor

- LGS/YKS il ortalamaları: bölgesel damgalama riski, veri erişimi tutarsız
