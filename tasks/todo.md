# Yapılacaklar

Plan burada işaretlenebilir maddelerle yazılır, ilerledikçe işaretlenir; iş bitince altına kısa bir "Sonuç" eklenir.
Uzun vadeli yol haritası: `docs/ROADMAP.md`.

## Şu an

- [x] Rapor düğmeleri (Kişi başı, Tümünü göster) ve kişi başı tutarlılığı → v0.4.1
- [x] TÜİK toplum katmanları: doğurganlık, medyan yaş, beklenen okullaşma süresi, beyin göçü (feature/tuik-toplum)
- [x] Barajlar simge katmanı (Wikidata, 648 baraj)
- [x] TİM il ihracatı 2019–2025 (feature/ihracat)
- [x] TÜRKPATENT coğrafi işaretler (1.915 tescil, 81 il)
- [x] Sürüm v0.5.0 (main'de, v0.5.0 etiketi)
- [ ] v0.5.0 Pages yayını: ilk run'da deploy-pages yüklenmiş paketi "bulamadı" (GitHub tarafı); yeniden çalıştırmalar aynı run'a
      paket biriktirdiği için "2 paket" hatası verdi. Yeni run için main'e birleştirildi; sonra canlıda senaryolar

- [x] İlçeler (973) ve memleket bağları (TÜİK ADNKS) → `develop`
- [x] Yangınlar ve yanan alan (Copernicus EFFIS 2016–2026) → `develop`
- [x] Claude Code yapılandırması: CLAUDE.md'ler, agent'lar, skill'ler, `tests/browser/` depoya
- [ ] Kalan fikirlerin fizibilitesi (engelliyse nedenini raporla):
  - [ ] Kütüphaneler (TÜİK / OSM)
  - [ ] İl dış ticareti (TÜİK / TİM)
  - [ ] Tarım ürün çeşitliliği (TÜİK bitkisel üretim)
  - [ ] Coğrafi işaretli ürünler (TÜRKPATENT)
  - [ ] Barajlar ve doluluk (Wikidata/OSM, İSKİ/İZSU)
  - [ ] Sulama (DSİ), taşkın riski (JRC)
- [x] ROADMAP, README, DATA_CONTRACTS güncelle (v0.3 ve v0.4 dahil)
- [x] Üst çubuk: üzerine gelince ipucu yok, rapor tıklanan göstergenin altında
- [x] Sürüm v0.4.0 yayında (Pages ve CI başarılı, canlı sitede 4 senaryo geçti)

## Sonuçlar

### İlçeler ve memleket bağları
- 973 ilçe; ilçe toplamları il nüfuslarıyla birebir. En kalabalık Esenyurt (1.003.905), en yoğun Gaziosmanpaşa.
- Diaspora payı en yüksek Ardahan (%86,3), yerlilik en düşük İstanbul (%14).

### Yangınlar
- 2016–2025 toplam ≈ 955 bin ha; en kötü yıl 2021 (206 bin ha), en büyük tek yangın Manavgat 28.07.2021 (54.769 ha).
