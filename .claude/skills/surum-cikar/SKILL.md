---
name: surum-cikar
description: turkciv için yeni sürüm çıkarır: belgeleri günceller, develop'u main'e birleştirir, vX.Y.Z etiketi atar, push eder ve GitHub Pages yayınını kontrol eder. "Sürüm çıkaralım", "main'e alalım", "yayınlayalım" isteklerinde kullan.
disable-model-invocation: true
---

# Sürüm çıkarma

## 1. Ön koşul

- `develop` temiz ve güncel: `git switch develop && git pull -q && git status --short` boş olmalı.
- `dogrula` skill'inin tamamı geçmiş olmalı (pytest, build, tüm tarayıcı senaryoları).

## 2. Sürüm numarası

Son etiket: `git describe --tags --abbrev=0`. Yeni özellik → küçük sürüm (`v0.3.0` → `v0.4.0`), yalnız düzeltme → yama (`v0.4.1`).

## 3. Belgeler (`chore/surum-vX.Y.Z` dalında)

- `docs/ROADMAP.md`: biten maddeleri işaretle, sürüm başlığı altına ekle.
- `README.md`: özellik listesi ve veri kaynakları tablosu.
- `docs/DATA_CONTRACTS.md`: yeni JSON dosyaları/alanları.
- `setup.py` ve `src/turkciv/__init__.py` içindeki sürüm numarası.
- `tasks/todo.md`: biten işleri "Sonuçlar"a taşı.
Commit → `develop`'a `--no-ff` birleştir → push.

## 4. Birleştir ve etiketle

```bash
git switch main && git pull -q
git merge --no-ff develop -m "Release vX.Y.Z"
git tag -a vX.Y.Z -m "vX.Y.Z: <tek satır özet>"
git push -q origin main --follow-tags
git switch develop
```

## 5. Yayını kontrol et

- Pages iş akışı (`gh` kurulu değil, herkese açık API yeterli):
  `curl -s "https://api.github.com/repos/cihatyldz/turkey_civilization/actions/runs?branch=main&per_page=2" | grep -E '"(name|status|conclusion)"'`
  → `completed` / `success` olmalı. Sürüyorsa birkaç dakika sonra tekrar bak.
- `curl -s -o /dev/null -w "%{http_code}" https://cihatyldz.github.io/turkey_civilization/data/nation.json` → 200.
- İsteğe bağlı: `TURKCIV_TEST_URL=https://cihatyldz.github.io/turkey_civilization/ node tests/browser/run.mjs report mobile`.

## 6. Kullanıcıya özet

Sürüm, öne çıkan özellikler (3–6 madde), yayın adresi. Başarısız bir adım varsa açıkça.
