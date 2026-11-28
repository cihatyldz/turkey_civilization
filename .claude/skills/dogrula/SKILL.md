---
name: dogrula
description: Bir işi "bitti" saymadan önce turkciv'in doğrulama zincirini çalıştırır: pytest, build özeti, tarayıcı senaryoları ve ekran görüntüsü incelemesi, gizlilik taraması. Commit öncesi ve kullanıcıya "tamam" demeden önce kullan.
---

# Doğrulama

Hiçbir adımı atlama; atladıysan raporda açıkça söyle.

## 1. Birim testleri

```bash
.venv/Scripts/python -m pytest -q
```

## 2. Build (veri ya da boru hattı değiştiyse)

```bash
PYTHONIOENCODING=utf-8 .venv/Scripts/turkciv build 2>&1 | tail -25
```
Adım özetlerindeki sayıları kontrol et: kayıt sayısı önceki build'e göre beklenmedik düştü mü, toplamlar akla yatkın mı.
Değişen alan için en büyük 5 ili yazdır ve bilinen gerçeklerle karşılaştır.

## 3. Tarayıcı

Sunucu açık olmalı (`turkciv serve --port 8765`; zaten arka planda çalışıyorsa yeniden başlatma).

```bash
node tests/browser/run.mjs              # hepsi; tek tek: node tests/browser/run.mjs report fires
```
Tek seferlik `ERR_CONNECTION_REFUSED` → bir kez tekrar. İkinci kez düşerse gerçek hata.

## 4. Ekran görüntüleri

Değişen özelliğin `screenshots/*.png` görüntülerini Read ile **aç ve bak**: çakışma, taşma, boş harita, yanlış biçim, Türkçe ek hatası.
Mobil etkilenebiliyorsa `mobile` senaryosunun görüntüsüne de bak. Büyük arayüz değişikliğinde `gorsel-dogrulayici` ajanı.

## 5. Gizlilik

```bash
git status --short                                   # .env, data/raw/, screenshots/ listede olmamalı
git diff --cached | grep -nE "api_key=|key=[A-Za-z0-9]{8}|@gmail|Bearer " || echo temiz
grep -rnE "api_key|@gmail" app/data/sources.json || echo temiz
```

## 6. Rapor

Kısa ve sayılarla: "56 test geçti · build 70 sn, 973 ilçe · 14/14 senaryo · baktığım görüntüler: …".
Başarısız bir şey varsa çıktısıyla birlikte söyle; "muhtemelen çalışıyor" deme.
Kullanıcı bir hatayı düzelttiyse ya da aynı hata tekrarlandıysa `tasks/lessons.md`'ye kural ekle.
