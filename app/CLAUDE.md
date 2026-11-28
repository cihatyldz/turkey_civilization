# Arayüz (app/)

Bağımlılık, derleme adımı ya da framework yok: ES modülleri + canvas. Yeni kütüphane ekleme.

## Akış

- `main.js` JSON'ları yükler (`loadJSON(ad, isteğe_bağlı)`), durumu (`state`) tutar, `draw()` ile her şeyi çizer
  ve URL hash'ini (`il`, `vs`, `katman`, `yil`, `para`, `simge`) okur/yazar. Eski `lens=` parametresi hâlâ desteklenir.
- `render/`: harita, kenarlar, sancaklar (il adları, 8 aday konum), simgeler, ilçeler. Ekran koordinatına `cam.toScreen`.
- `ui/`: panel (il), report (verim raporları), compare (radar), guide (Rehber), layers (gruplu katman çubuğu), timebar.
- `metrics.js` + `money.js`: para birimi (₺/$/€/altın) çevirisi; parasal değerler daima `moneyCtx` üzerinden biçimlenir.
- `format.js`: sayı biçimi (`fmt.int`, `fmt.compact`, `fmt.pct`) Türkçe yerel ayarla. Kendi biçimlendiricini yazma.

## Kurallar

- Arayüz metni Türkçe; "lens", "almanak" gibi çeviri kokan sözcük yok (Katmanlar, Rehber).
- İsteğe bağlı veri dosyası (ör. `districts.json`) yoksa site çalışmaya devam etmeli; ilgili katman gizlenir.
- İl adları her zaman görünür olmalı (yalnızca üzerine gelince değil). Yeni katman eklerken sancak çakışmasını ekran görüntüsünde kontrol et.
- Mobil: 390×844 dikey görünümde üst çubuk, gösterge ve katman çubuğu üst üste binmemeli (`tests/browser/mobile.mjs`).
- Göstergenin (`.legend`) konumu `body.has-sub` / `body.has-timebar` sınıflarına göre ayarlanır.

## Doğrulama

Değişiklikten sonra ilgili senaryoyu çalıştır ve `screenshots/`'taki görüntüye bak:
`node tests/browser/run.mjs report district` gibi. Yeni özellik için `tests/browser/<ad>.mjs` ekle
(şablon: `launch` → `view` → `go("#katman=…")` → `evaluate`/`shot` → `report`). Konsol hatası testi düşürür.
