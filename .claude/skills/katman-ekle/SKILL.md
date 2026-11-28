---
name: katman-ekle
description: Var olan bir il ya da hücre alanını haritada yeni bir katman (renklendirme) olarak gösterir; catalog.py girdisi, gösterge, panel satırı, rozet ve tarayıcı senaryosu dahil. "Bunu haritada gösterelim", "X katmanı ekle" isteklerinde kullan.
---

# Katman ekleme

Veri henüz yoksa önce `veri-kaynagi-ekle`.

## 1. `src/turkciv/pipeline/catalog.py` → `LENSES`

```python
{"id": "<id>", "group": "<people|economy|culture|land|climate|transport|hazard>",
 "name": "<Kısa Türkçe ad>", "emoji": "…", "scope": "province" | "cell", "field": "<alan>",
 "kind": "sequential" | "diverging", "scale": "linear" | "sqrt" | "log", "unit": "…", "format": "int" | "pct" | …,
 "ramp": "<palet>", "source": "<kaynak_id>",
 "time": "<timeseries anahtarı>",      # isteğe bağlı: zaman makinesi
 "overlay": "<seismic|registry>",       # isteğe bağlı: üst çizim
 "description": "Ne gösterir, kaynak, önemli uyarılar (kapsam, eksik yıllar)."}
```

- Grup ve sıra, katman çubuğunda görünen sırayı belirler. Mevcut paletleri yeniden kullan (`RAMPS`, `app/js/render/palette.js`).
- Çarpık dağılımda `sqrt`/`log` kullan; tek renge boğulan harita ölçek hatasıdır.
- Ad gerçeği söylesin (EFFIS → "Yangınlar", "Orman yangını" değil). Çeviri kokan terim yok.
- Verisi olmayan katman otomatik düşer; isteğe bağlı JSON gerekiyorsa `main.js`'teki `lenses.lenses.filter(...)` koşuluna ekle.

## 2. Para birimi ise

Katmana `"format": "money", "money": "total"` (ya da kişi başı için `"per_capita"`) ekle; değer TL olarak saklanır,
₺/$/€/altın çevirisini arayüz yapar. Panel/karşılaştırmada da görünecekse `app/js/metrics.js` `METRICS` listesine
`moneyCtx.convert(...)` kullanan bir girdi ekle.

## 3. İl paneli ve rozetler

- `app/js/ui/panel.js`: `<div><dt>emoji Ad <small>yıl</small></dt><dd>değer ${rank("<alan>")} <span class="muted">ayrıntı</span></dd></div>`.
- Anlamlıysa `app/js/ui/badges.js`'e "ilk 5" rozeti.
- Verim (üst çubuk) ise `catalog.py` `YIELDS` ve `app/js/ui/report.js` `YIELD_META`.

## 4. Senaryo

`tests/browser/<id>.mjs`: `go("#katman=<id>&il=<plaka>")`, gösterge metni/panel satırı `evaluate`, `shot`, `report`.

## 5. Doğrula

`.venv/Scripts/turkciv build` → `dogrula` skill'i. Ekran görüntüsünde: renk dağılımı, gösterge konumu, sancak çakışması.
