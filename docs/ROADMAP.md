# Yol haritası

## v0.1: prototip (bu sürüm)

- [x] Veri hattı: geoBoundaries il sınırları, AWS Terrain Tiles rakımı, Natural Earth gölleri, Wikidata il merkezleri,
      TÜİK ADNKS 2023 nüfusu, TÜİK il GSYH'si
- [x] ~14 bin altıgenlik ızgara (7 km yarıçap), kara/deniz/göl, 4 arazi sınıfı (dağ, tepelik, plato, ova)
- [x] 81 il "şehir" olarak: plakalı afişler, bölge renginde kültür sınırları, il paneli, 81 il içindeki sıralar
- [x] Lensler: bölgeler, nüfus, yoğunluk, kişi başı GSYH, GSYH, rakım, engebe
- [x] Arama (ad ya da plaka), Almanak (kaynak künyesi), paylaşılabilir URL (`#il=06&lens=density`), mobil düzen

## v0.2: verimleri doldurmak

usaciv'deki beş verimin Türkiye karşılıkları (il düzeyinde):

| Verim | Önerilen veri | Kaynak |
|---|---|---|
| 🌾 Yiyecek | Tarım istihdamı, bitkisel/hayvansal üretim değeri | TÜİK Bitkisel Üretim, SGK |
| ⚙️ Üretim | Sanayi + inşaat istihdamı, OSB sayısı | SGK il istatistikleri, Sanayi ve Teknoloji Bak. |
| 🔬 Bilim | Ar-Ge harcaması, üniversite/öğrenci, patent | TÜİK Ar-Ge, YÖK, TÜRKPATENT |
| 🎭 Kültür | Müze ve ören yeri ziyaretçisi, tescilli taşınmaz kültür varlığı | Kültür ve Turizm Bak. |
| 🕌 İnanç | Tarihî ibadet yapıları | Vakıflar Genel Müdürlüğü |

- [ ] Nüfus ve GSYH'yi Wikipedia yerine doğrudan TÜİK veri portalından çekmek
- [ ] Bitki örtüsü: ESA WorldCover ile orman, tarla, mera (arazi rengini gerçek örtüye bağlamak)

## usaciv'de olmayan, Türkiye'ye özgü fikirler

- **Coğrafi işaretli ürünler = lüks kaynaklar.** TÜRKPATENT coğrafi işaret tescilleri (1.500'ü aşkın): Antep fıstığı,
  Malatya kayısısı, Rize çayı, Afyon kaymağı… Civ'deki lüks kaynak simgeleri gibi haritada.
- **Deprem tehlikesi lensi.** AFAD Türkiye Deprem Tehlike Haritası (PGA) ve diri fay hatları; afet katmanı olarak.
- **Tarih kaydırıcısı.** Antik kentler (Efes, Göbeklitepe, Truva…) ve UNESCO alanları "harika" olarak; ileride
  dönemlere göre sınırlar (Roma, Bizans, Selçuklu, Osmanlı) için zaman çizelgesi.
- **İç göç akışları.** TÜİK il-il göç matrisi; usaciv'deki ticaret rotaları gibi oklarla.
- **Turizm.** Yabancı ziyaretçi ve konaklama (Kültür ve Turizm Bak.): kültür verimine katkı.
- **İlçe düzeyi.** 973 ilçe merkezi yakın görünümde küçük kasabalar olarak (ADNKS ilçe nüfusları).
- **Ulaşım.** Otoyol, YHT hatları (OSM), havalimanı yolcu sayıları (DHMİ), liman tonajları (UAB).
- **Enerji ve madenler.** Barajlar, RES/GES, termik santraller (EPDK, Global Energy Monitor), maden sahaları (MAPEG).

Önce yapılacak dört iş: bitki örtüsü, deprem lensi, coğrafi işaret kaynakları, harikalar (UNESCO + antik kentler).
