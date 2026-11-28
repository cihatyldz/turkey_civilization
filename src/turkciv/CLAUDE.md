# Boru hattı (src/turkciv)

## Katman sınırları

- `sources/<kaynak>.py`: indir (her zaman `Fetcher.get` ile, önbellek + sha256 kaynakçası) ve sade Python yapılarına ayrıştır.
  Izgara, il listesi ya da ayar bilgisi bilmez. Uç nokta `config/sources.yaml`'dan gelir.
- `pipeline/<konu>.py`: kaynağı ızgaraya/illere bağlar, `layers[...]` (hücre başına numpy dizisi) ve `provinces[i][...]` alanlarını doldurur.
- `pipeline/build.py`: adımları sırayla çağırır, her adımda `step("…")` ile kısa özet sayı basar.
- `pipeline/catalog.py`: katmanların (`LENSES`, `LENS_GROUPS`) ve verimlerin (`YIELDS`) tek tanım yeri.
  Verisi olmayan katman `lenses_json` tarafından otomatik düşürülür.

## Yeni il alanı eklerken

- Sıralama gerekiyorsa `provinces[k]["ranks"][alan]` yaz (1 = en büyük); rozetler `app/js/ui/badges.js`'te.
- `docs/DATA_CONTRACTS.md`'ye alanı, birimi ve kaynağı ekle.
- Yıllık seri ise `timeseries.json`'a `{years, values[il][yıl], national}` biçiminde koy; katmanda `"time": "<anahtar>"`.

## Kaynak kuralları

- İstek başlığında anahtar: TÜİK token POST gövdesinde, EVDS `key` başlığında. URL'de anahtar yok.
- Anahtar yoksa çalışan bir yedek kaynak olmalı (TÜİK → Eurostat, EVDS → ECB).
- Yanıtı doğrula (içerik türü, beklenen sütunlar); HTML hata sayfasını önbelleğe yazma.
- İl adları kaynaktan kaynağa değişir: `NameIndex.lookup` kullan, eşleşmeyenleri topla ve tek hatada raporla.
- Wikidata: `UNION`'ı `OPTIONAL` içine koyma (zaman aşımı); ayrı `OPTIONAL` blokları kullan.
- Overpass: `maps.mail.ru` aynası (`overpass-api.de` 406 döndürdü).

## Doğrulama

Build sonrası hızlı kontrol: il toplamları Türkiye toplamına eşit mi, en büyük 5 değer akla yatkın mı
(ör. en kalabalık ilçe Esenyurt ≈ 1 mn, en büyük yangın 2021 Manavgat ≈ 55 bin ha).
Saf işlevler için `tests/test_*.py`'ye test ekle (ağ gerektirmeyen, küçük girdiler).
