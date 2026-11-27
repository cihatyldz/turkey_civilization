# turkciv: Türkiye bir strateji oyunu haritası olarak

Gerçek Türkiye verisini Civilization tarzı bir 4X strateji haritası gibi çizen, sunucusuz statik bir site.
Altıgen arazi, 81 il "şehir" olarak, il sınırları "kültür sınırı" olarak çiziliyor; hepsi kamu verisinden üretiliyor.

Fikir Andrej Karpathy'nin [usaciv](https://karpathy.ai/usaciv/) projesinden geliyor. Bu depo kodunu kopyalamıyor;
aynı fikri Türkiye verisiyle, kendi kodumuzla ve usaciv'de olmayan katmanlarla yeniden kuruyor.

> Durum: **prototip (v0.1)**. Ayrıntılar için [docs/ROADMAP.md](docs/ROADMAP.md).

## Hızlı başlangıç

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"

turkciv serve          # http://localhost:8000: app/data hazır geldiği için hemen çalışır
turkciv build          # veriyi kaynaklardan yeniden üretir (ağ erişimi gerekir)
python -m pytest       # testler
```

Docker:

```bash
docker build -t turkciv .
docker run --rm -p 8080:8080 turkciv
```

## Klasör yapısı

| Klasör | İçerik |
|---|---|
| `app/` | Statik site (HTML, CSS, düz JS + canvas). `app/data/` veri hattının ürettiği JSON'lar. |
| `config/` | Ayarlar (`settings.yaml`) ve veri kaynakları kataloğu (`sources.yaml`). |
| `query/` | Dış kaynaklara giden sorgular (Wikidata SPARQL, …). |
| `src/turkciv/` | Python veri hattı: `sources/` (indiriciler), `geo/` (projeksiyon, altıgen ızgara), `pipeline/` (katmanları üreten adımlar). |
| `scripts/` | Yardımcı betikler (iskelet kurulumu, derleme). |
| `tests/` | pytest testleri. |
| `docs/` | Mimari, veri sözleşmeleri, branch akışı, yol haritası. |
| `docs_untracked/` | Kişisel notlar (depoya girmez). |

Branch düzeni ve katkı kuralları: [docs/BRANCHING.md](docs/BRANCHING.md).

## Veri kaynakları ve atıflar

| Katman | Kaynak | Lisans |
|---|---|---|
| İl sınırları | [geoBoundaries](https://www.geoboundaries.org/) gbOpen TUR ADM1 (OpenStreetMap kaynaklı) | CC BY-SA 2.0 / © OpenStreetMap katkıcıları |
| Rakım | [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen Terrarium; SRTM, ETOPO1 vd.) | Kaynak başına atıf ([liste](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)) |
| Göller | [Natural Earth](https://www.naturalearthdata.com/) 1:10m lakes | Kamu malı |
| Nüfus | TÜİK ADNKS 2023 ([Wikipedia tablosu](https://en.wikipedia.org/wiki/Provinces_of_Turkey_by_population) üzerinden) | Veri: TÜİK; tablo: CC BY-SA 4.0 |
| İl GSYH | TÜİK il bazında GSYH 2021 ([Wikipedia tablosu](https://en.wikipedia.org/wiki/List_of_Turkish_provinces_by_GDP) üzerinden) | Veri: TÜİK; tablo: CC BY-SA 4.0 |
| İl merkezi koordinatları, yüzölçümü | [Wikidata](https://www.wikidata.org/) | CC0 |

Tüm kaynakların ayrıntısı (URL, indirme tarihi, SHA-256) derleme sırasında `app/data/sources.json`'a yazılır ve sitedeki
**Almanak** penceresinde görünür.
