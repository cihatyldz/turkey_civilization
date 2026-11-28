---
name: veri-kaynagi-ekle
description: turkciv'e yeni bir açık veri kaynağı ekler (sources modülü, sources.yaml kaydı, pipeline bağlantısı, il alanları, katman, test, doğrulama). "X verisini ekleyelim", "Y kaynağından Z'yi çekelim" isteklerinde kullan.
---

# Yeni veri kaynağı ekleme

Yapılabilirlik belirsizse önce `kaynak-kasifi` ajanıyla ya da kendin bir örnek istekle yanıtı doğrula. Engelliyse kullanıcıya nedenini raporla, zorlamaya çalışma.

## 1. Dal ve plan

```bash
git switch develop && git pull -q && git switch -c feature/<konu>    # salt veri güncellemesiyse data/<kaynak>-<yıl>
```
`tasks/todo.md`'ye maddeleri yaz.

## 2. Kaynak kaydı: `config/sources.yaml`

```yaml
<kaynak_id>:
  title: …
  publisher: …
  homepage: …
  license: …            # yeniden dağıtıma izin vermiyorsa DURMA noktası
  vintage: …            # hangi yıllar
  used_for: [Katman adı, …]
  endpoint: https://…   # anahtar ASLA burada değil
```

## 3. İndirme ve ayrıştırma: `src/turkciv/sources/<kaynak>.py`

- `SOURCE_ID = "<kaynak_id>"`; indirme yalnızca `fetcher.get(SOURCE_ID, url, dosya_adı, params=…)` ile (önbellek + kaynakça).
- Ayrıştırıcı saf işlev olsun (metin/dict alır, liste döndürür) ki ağsız test edilebilsin.
- Yanıtı doğrula: beklenen alanlar yoksa anlamlı hata at. HTML hata sayfasını kabul etme.
- Anahtar gerekiyorsa `.env`'den okunur, başlık/POST gövdesinde gider, yoksa yedek kaynağa düşülür ya da adım atlanır.
  Örnek: `src/turkciv/sources/tuik_sdmx.py`, `rates.py`.

## 4. Boru hattı: `src/turkciv/pipeline/<konu>.py` + `build.py`

- İl eşlemesi `NameIndex.lookup(ad)` ile; eşleşmeyenleri listele, birden fazlaysa tek hata olarak at.
- Nokta verisi: `Placer` + `point_layer` (`pipeline/markers.py`). Hücre verisi: `layers["<alan>"] = np.array(..., int32/float32)`.
- İl alanları: `provinces[i]["<alan>"]`, sıralama `provinces[i]["ranks"]["<alan>"]`.
- Yıllık seri: `timeseries.json`'a `{years, values, national}`.
- `build.py`'de `step("…")` ile adım adı ve özet sayı bas (doğrulamada işe yarar).
- Ayar/eşik `config/settings.yaml`'a; kodda sihirli sayı yok.

## 5. Katman ve arayüz

`katman-ekle` skill'ini izle (catalog girdisi, panel satırı, rozet, senaryo).

## 6. Test ve doğrulama

- `tests/test_<kaynak>.py`: ayrıştırıcı için küçük sabit girdiyle test.
- `.venv/Scripts/turkciv build` → çıktıdaki özet sayıları gerçeklikle karşılaştır (en büyük 5 il, Türkiye toplamı).
- `dogrula` skill'i (pytest + tarayıcı + ekran görüntüsü). Gerekirse `veri-denetcisi` ajanı.
- `docs/DATA_CONTRACTS.md`'ye yeni alanları ekle.

## 7. Commit ve birleştirme

```bash
git add <değişen dosyalar> && git status --short    # -A değil: yalnızca bu işin dosyaları
git commit -m "feat(<konu>): … (<Kaynak>)" -m "- …"     # Türkçe gövde + Co-Authored-By satırı
git switch develop && git merge --no-ff feature/<konu> -m "Merge branch 'feature/<konu>' into develop" && git push -q origin develop
```
`git status` ile `.env` ya da `data/raw/` eklenmediğini kontrol et.
