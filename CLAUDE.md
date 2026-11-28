# turkciv: Claude Code çalışma kılavuzu

Türkiye'yi bir strateji oyunu haritası gibi gösteren statik site (karpathy.ai/usaciv'in Türkiye uyarlaması).
Python boru hattı açık kaynaklardan veriyi indirir, 7 km'lik altıgen ızgaraya işler ve `app/data/*.json` yazar.
`app/` bağımlılıksız vanilla JS + canvas ile bu JSON'ları çizer. GitHub Pages: https://cihatyldz.github.io/turkey_civilization/

Kullanıcıyla Türkçe konuşulur. Arayüz metinleri, kod yorumları ve commit mesajları Türkçedir.

## Komutlar

```bash
.venv/Scripts/turkciv build                 # tüm veriyi üret (önbellek: data/raw, ~70 sn)
.venv/Scripts/turkciv serve --port 8765     # yerel sunucu (tarayıcı testleri için açık olmalı)
.venv/Scripts/python -m pytest -q           # birim testleri
node tests/browser/run.mjs [senaryo …]      # tarayıcı senaryoları (Edge/Chrome headless, CDP)
```

## Yapı

| Yer | İçerik |
|---|---|
| `src/turkciv/sources/` | Tek kaynağa bir modül: indirme + ayrıştırma, hiçbir harita bilgisi yok |
| `src/turkciv/pipeline/` | Kaynakları ızgaraya/illere bağlar; `build.py` adımları sırayla çalıştırır, `catalog.py` katmanları tanımlar |
| `src/turkciv/geo/` | Projeksiyon (Lambert), altıgen ızgara, nokta-çokgen testleri |
| `config/settings.yaml` | Harita, eşleme ve eşik ayarları; `config/sources.yaml` her kaynağın lisans/uç noktası |
| `query/` | Wikidata SPARQL sorguları |
| `app/js/` | `main.js` bağlar; `render/` canvas çizimi, `ui/` paneller ve menüler |
| `tests/` | pytest; `tests/browser/` CDP senaryoları |
| `docs/` | `DATA_CONTRACTS.md` (JSON şemaları), `ROADMAP.md`, `BRANCHING.md` |
| `tasks/` | `todo.md` (plan ve ilerleme), `lessons.md` (düzeltmelerden çıkan kurallar) |

Katmana özel ayrıntılar: `src/turkciv/CLAUDE.md`, `app/CLAUDE.md`.

## Güvenlik kuralları (pazarlık konusu değil)

- `.env` içindeki anahtarları (`EVDS`, `TUIK`) **asla** yazdırma, commit etme, URL'ye ya da `sources.json`'a koyma.
  Yalnızca HTTP başlığı veya POST gövdesinde kullan. Dosyayı göstermen gerekirse: `sed -E 's/=.*/=<gizli>/' .env`.
- Kullanıcının e-posta adresini hiçbir dış servise (User-Agent dahil) gönderme. UA: `turkciv/0.x (+https://github.com/cihatyldz/turkey_civilization)`.
- Lisansı yeniden dağıtıma izin vermeyen veriyi (ör. WorldClim) `app/data`'ya koyma; `sources.yaml`'a lisansı yaz.
- Hassas/damgalayıcı katmanlar (suç, etnik köken vb.) eklenmez.

## Git akışı

Git Flow (`docs/BRANCHING.md`): `develop`'tan `feature/*`, `fix/*`, `data/*`, `chore/*` aç; bitince `--no-ff` ile `develop`'a birleştir ve push et.
Sürüm: `develop` → `main`, `vX.Y.Z` etiketi. Kullanıcı push yetkisi verdi; `main`'e sürüm çıkarmak yine de iş bitince yapılır.
Commit mesajları: `feat(alan): …`, `fix(alan): …`, `data(kaynak): …`, `chore: …` ve madde işaretli Türkçe gövde.

## Çalışma biçimi

1. **Önce plan.** 3+ adımlı ya da mimari karar içeren işte planı `tasks/todo.md`'ye işaretlenebilir maddelerle yaz.
   Bir şey ters giderse durmadan itme: dur, nedeni bul, planı güncelle.
2. **Ders döngüsü.** Kullanıcı bir şeyi düzelttiğinde ya da aynı hatayı ikinci kez yaptığında `tasks/lessons.md`'ye kural olarak ekle.
   Oturum başında ilgili dersleri oku.
3. **Bitti demeden kanıtla.** Veri işi: build çıktısındaki sayıları gerçeklikle karşılaştır (il toplamı = Türkiye toplamı,
   bilinen büyük değerler doğru mu). Arayüz işi: ilgili tarayıcı senaryosunu çalıştır **ve ekran görüntüsüne bak**.
   `pytest` + `node tests/browser/run.mjs` geçmeden commit yok. "Kıdemli bir mühendis bunu onaylar mı?"
4. **Kök neden.** Geçici yama yok. Sessizce atlanan kayıt yok: eşleşmeyen veriyi topla, tek hata olarak raporla.
5. **Sadelik, ama özensizlik değil.** En az kod değişikliği; mevcut idioma uy. Hacky bir çözüm hissi varsa
   "şimdi bildiklerimle zarif çözüm ne?" diye sor. Basit işte aşırı mühendislik yapma.
6. **Hata raporunda özerk ol.** Log, hata, başarısız test göster yeter; kullanıcıdan adım adım yönlendirme bekleme.
7. **Alt ajanlar** (`.claude/agents/`): kaynak araştırması, veri denetimi ve görsel doğrulama gibi bağlamı şişiren,
   paralel yürüyebilen işler için. Her ajana tek, net bir görev ver. Kullanıcı istemedikçe ajan açma.

## Bilinen tuzaklar (ayrıntı `tasks/lessons.md`)

- Bash heredoc'ta `\b`, `\n` ve kesme işareti bozulur: düzenleme betiklerini dosyaya yazıp çalıştır ya da Edit aracını kullan.
- Türkçe büyük/küçük harf: Python `.title()`/`.lower()` İ/ı'yı bozar; `names.normalize` ya da `districts.tr_title` kullan.
- TÜİK SDMX hata sayfalarını HTTP 200 + HTML ile döndürür: içerik türünü doğrula, önbelleğe HTML yazma.
- Türkçe ekleri sayıya bağlama (`%86'sı` / `%12'si`): cümleyi eksiz kur.
- Windows'ta 1970 öncesi `datetime.fromtimestamp` patlar: `epoch + timedelta` kullan.
