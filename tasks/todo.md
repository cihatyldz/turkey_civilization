# Yapılacaklar

Plan burada işaretlenebilir maddelerle yazılır, ilerledikçe işaretlenir; iş bitince altına kısa bir "Sonuç" eklenir.
Uzun vadeli yol haritası: `docs/ROADMAP.md`.

## Şu an

- [x] Yeni fikirler (araştırma sonucu) → v0.6.0:
  - [x] Turizm: Kültür ve Turizm Bak. 2025 konaklama bülteni, il/ilçe geliş-geceleme-doluluk (Bakanlık belgeli tesisler)
  - [x] Sağlık: Sağlık İstatistikleri Yıllığı 2024 PDF, Tablo 7.20 (yatak) ve 10.12 (hekim), pypdf ile
  - [x] Hava kalitesi: EEA istasyon yıllık ortalamaları (Zenodo parquet, 2022 son yıl, 152 istasyon), pyarrow ile;
        81 ilde istasyon yok → simge + il paneli, il katmanı değil
  - [x] Deprem tehlikesi: AFAD TDTH bağlantıyı reddediyor → ESHM20 (EFEHR API, PGA 475 yıl, 0,1° ızgara, CC BY 4.0)
  - [x] İller arası göç: yıllık matris yok; doğum ili × ikamet ili (DF_ADNKS_T05) ile ömür boyu göç eklendi. TÜİK SDMX'te il-il matris yok (DF_ICGOC_T01 yalnız Türkiye); kardeş akışlar deneniyor

- [x] Rapor düğmeleri (Kişi başı, Tümünü göster) ve kişi başı tutarlılığı → v0.4.1
- [x] TÜİK toplum katmanları: doğurganlık, medyan yaş, beklenen okullaşma süresi, beyin göçü (feature/tuik-toplum)
- [x] Barajlar simge katmanı (Wikidata, 648 baraj)
- [x] TİM il ihracatı 2019–2025 (feature/ihracat)
- [x] TÜRKPATENT coğrafi işaretler (1.915 tescil, 81 il)
- [x] Sürüm v0.5.0 (main'de, v0.5.0 etiketi)
- [x] v0.5.0 Pages yayını: deploy-pages paketi göremiyordu (GitHub'da Kasım 2026'da yaygın); iş akışı build → deploy
      olarak bölündü, actions: read eklendi. Yayında; canlıda 8 senaryo geçti

- [x] İlçeler (973) ve memleket bağları (TÜİK ADNKS) → `develop`
- [x] Yangınlar ve yanan alan (Copernicus EFFIS 2016–2026) → `develop`
- [x] Claude Code yapılandırması: CLAUDE.md'ler, agent'lar, skill'ler, `tests/browser/` depoya
- [x] Kalan fikirlerin fizibilitesi:
  - [x] İl dış ticareti → TİM 2019–2025 (v0.5)
  - [x] Coğrafi işaretli ürünler → TÜRKPATENT (v0.5)
  - [x] Barajlar → Wikidata simgeleri (v0.5)
  - Engelli (açık il verisi yok): kütüphaneler (OSM eksik), tarım ürün çeşitliliği (TÜİK API'sinde yok),
    baraj doluluğu (yalnız İSKİ/İZSU), sulama (DSİ), taşkın riski (JRC, il düzeyi yok)
- [x] ROADMAP, README, DATA_CONTRACTS güncelle (v0.3 ve v0.4 dahil)
- [x] Üst çubuk: üzerine gelince ipucu yok, rapor tıklanan göstergenin altında
- [x] Sürüm v0.4.0 yayında (Pages ve CI başarılı, canlı sitede 4 senaryo geçti)

## Sonuçlar

### İlçeler ve memleket bağları
- 973 ilçe; ilçe toplamları il nüfuslarıyla birebir. En kalabalık Esenyurt (1.003.905), en yoğun Gaziosmanpaşa.
- Diaspora payı en yüksek Ardahan (%86,3), yerlilik en düşük İstanbul (%14).

### Yangınlar
- 2016–2025 toplam ≈ 955 bin ha; en kötü yıl 2021 (206 bin ha), en büyük tek yangın Manavgat 28.07.2021 (54.769 ha).
