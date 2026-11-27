# Branch ve katkı akışı

Proje GitHub'da paylaşıldığı için basit bir **Git Flow** düzeni kullanıyoruz.

| Branch | Amaç | Kim / nasıl birleşir |
|---|---|---|
| `main` | Yayındaki, çalışan sürüm. Her birleşme bir sürüm etiketi alır (`v0.1.0`, …). | Yalnızca `develop` (veya `hotfix/*`) birleşir. |
| `develop` | Entegrasyon dalı. Bitmiş özellikler burada toplanır. | `feature/*` dalları PR ile birleşir. |
| `feature/<konu>` | Tek bir iş: yeni katman, lens, veri kaynağı, arayüz parçası. | `develop`'tan açılır, `develop`'a döner. |
| `fix/<konu>` | `develop` üzerindeki hata düzeltmesi. | `develop`'a döner. |
| `hotfix/<konu>` | Yayındaki (`main`) acil düzeltme. | `main`'e ve `develop`'a döner. |
| `data/<kaynak>-<yıl>` | Yalnızca veri güncellemesi (ör. `data/tuik-adnks-2025`). | `develop`'a döner. |

## Akış

```bash
git switch develop
git pull
git switch -c feature/deprem-lensi
# ... çalış, küçük ve anlamlı commit'ler at ...
git push -u origin feature/deprem-lensi
# GitHub'da develop'a Pull Request aç
```

Sürüm çıkarma:

```bash
git switch main
git merge --no-ff develop
git tag -a v0.2.0 -m "v0.2.0"
git push origin main --tags
```

## Commit mesajları

[Conventional Commits](https://www.conventionalcommits.org/) biçimi:

- `feat(lens): deprem tehlike lensi`
- `fix(map): kıyı altıgenlerinde yanlış renk`
- `data(tuik): ADNKS 2025 nüfusları`
- `docs: veri sözleşmesine trade.json eklendi`
- `test(hexgrid): komşuluk testleri`
- `chore: bağımlılık güncellemesi`

## Kurallar

- Üretilen `app/data/*.json` dosyaları depoya girer (site GitHub Pages'te ek adım olmadan çalışsın diye). Veri değiştiren PR'larda `turkciv build` çıktısını commit edin.
- `data/raw/` (indirilen ham veri) ve `docs_untracked/` depoya **girmez**.
- `.env` dosyası depoya girmez; yeni bir ayar eklerseniz `.env.example`'a da ekleyin.
- PR açmadan önce: `python -m pytest`.
