"""nation.json, lenses.json, sources.json: ülke toplamları, lens tanımları ve kaynak künyesi."""

from __future__ import annotations

YIELDS = [
    {"key": "population", "label": "Nüfus", "emoji": "👥", "color": "#e8d9b0", "unit": "kişi",
     "field": "population", "source": "wikipedia_population",
     "description": "Adrese Dayalı Nüfus Kayıt Sistemi'ne göre ilde ikamet eden nüfus (TÜİK ADNKS, 31.12.2023)."},
    {"key": "gold", "label": "Altın", "emoji": "💰", "color": "#f2c94c", "unit": "milyon TL",
     "field": "gdp_try_mn", "source": "wikipedia_gdp",
     "description": "İl bazında gayrisafi yurt içi hasıla, cari fiyatlarla (TÜİK Bölgesel Hesaplar, 2021)."},
]

# Planlanan verimler: arayüzde "yakında" olarak görünür (docs/ROADMAP.md).
PLANNED_YIELDS = [
    {"key": "food", "label": "Yiyecek", "emoji": "🌾", "note": "Tarım istihdamı / bitkisel üretim (TÜİK)"},
    {"key": "production", "label": "Üretim", "emoji": "⚙️", "note": "Sanayi + inşaat istihdamı (SGK / TÜİK)"},
    {"key": "science", "label": "Bilim", "emoji": "🔬", "note": "Ar-Ge harcaması, üniversite, patent (TÜİK, YÖK, TÜRKPATENT)"},
    {"key": "culture", "label": "Kültür", "emoji": "🎭", "note": "Müze ziyaretçisi, tescilli kültür varlığı (Kültür ve Turizm Bak.)"},
    {"key": "faith", "label": "İnanç", "emoji": "🕌", "note": "Tarihî ibadet yapıları (Vakıflar Gn. Md.)"},
]

LENSES = [
    {"id": "region", "group": "people", "name": "Bölgeler", "emoji": "🧭", "scope": "province", "field": "region",
     "kind": "category", "source": "wikipedia_population",
     "description": "Türkiye'nin 7 coğrafi bölgesi (1941 Birinci Coğrafya Kongresi). İller bölgelerine göre boyanır."},
    {"id": "population", "group": "people", "name": "Nüfus", "emoji": "👥", "scope": "province", "field": "population",
     "kind": "sequential", "scale": "log", "unit": "kişi", "format": "int", "ramp": "people",
     "source": "wikipedia_population", "description": "İlin toplam nüfusu (ADNKS 2023)."},
    {"id": "density", "group": "people", "name": "Yoğunluk", "emoji": "🏙️", "scope": "province", "field": "density",
     "kind": "sequential", "scale": "log", "unit": "kişi / km²", "format": "int", "ramp": "people",
     "source": "wikipedia_population",
     "description": "Nüfus (ADNKS 2023) bölü il yüzölçümü (geoBoundaries sınırından, küresel alan)."},
    {"id": "gdp_pc", "group": "economy", "name": "Kişi başı GSYH", "emoji": "💵", "scope": "province",
     "field": "gdp_pc_usd", "kind": "sequential", "scale": "linear", "unit": "US$ / kişi", "format": "usd",
     "ramp": "gold", "source": "wikipedia_gdp", "description": "İl kişi başı GSYH, ABD doları (TÜİK, 2024)."},
    {"id": "gdp", "group": "economy", "name": "GSYH", "emoji": "💰", "scope": "province", "field": "gdp_try_mn",
     "kind": "sequential", "scale": "log", "unit": "milyon TL", "format": "try_mn", "ramp": "gold",
     "source": "wikipedia_gdp", "description": "İl GSYH, cari fiyatlarla milyon TL (TÜİK, 2021)."},
    {"id": "forest", "group": "land", "name": "Orman", "emoji": "🌲", "scope": "cell", "field": "cover_pct.forest",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "forest", "source": "esa_worldcover",
     "description": "Altıgenin ağaç örtüsüyle kaplı payı (ESA WorldCover 2021, su hariç)."},
    {"id": "crop", "group": "land", "name": "Tarım", "emoji": "🌾", "scope": "cell", "field": "cover_pct.crop",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "crop", "source": "esa_worldcover",
     "description": "Altıgenin ekili tarım arazisi payı (ESA WorldCover 2021, su hariç)."},
    {"id": "built", "group": "land", "name": "Yapılaşma", "emoji": "🏘️", "scope": "cell", "field": "cover_pct.built",
     "kind": "sequential", "scale": "sqrt", "unit": "%", "format": "int", "ramp": "built", "source": "esa_worldcover",
     "description": "Altıgenin bina, yol ve diğer yapay yüzeylerle kaplı payı (ESA WorldCover 2021)."},
    {"id": "elevation", "group": "land", "name": "Rakım", "emoji": "⛰️", "scope": "cell", "field": "elev",
     "kind": "sequential", "scale": "linear", "unit": "m", "format": "int", "ramp": "elevation",
     "source": "terrain_tiles", "description": "Altıgenin ortalama kara rakımı (AWS Terrain Tiles, ~1 km örnekler)."},
    {"id": "relief", "group": "land", "name": "Engebe", "emoji": "🏔️", "scope": "cell", "field": "relief",
     "kind": "sequential", "scale": "sqrt", "unit": "m (std. sapma)", "format": "int", "ramp": "relief",
     "source": "terrain_tiles", "description": "Altıgen içindeki rakımın standart sapması: arazinin ne kadar kırıklı olduğu."},
]

LENS_GROUPS = [{"id": "people", "name": "Halk"}, {"id": "economy", "name": "Ekonomi"}, {"id": "land", "name": "Arazi"}]


def nation_json(cfg: dict, provinces: list[dict], world: dict) -> dict:
    land_cells = sum(1 for w, o in zip(world["water"], world["owner"]) if w == 0 and o >= 0)
    regions = [{**r} for r in cfg["regions"].values()]
    for r in regions:
        members = [p for p in provinces if p["region"] == r["id"]]
        r["provinces"] = len(members)
        r["population"] = sum(p["population"] for p in members)
    return {
        "name": cfg["map"]["name"],
        "population": sum(p["population"] for p in provinces),
        "population_year": provinces[0]["population_year"],
        "area_km2": round(sum(p["area_km2"] for p in provinces)),
        "gdp_try_mn": sum(p["gdp_try_mn"] for p in provinces),
        "gdp_usd_mn": sum(p["gdp_usd_mn"] for p in provinces),
        "gdp_year": 2021,
        "provinces": len(provinces),
        "land_cells": land_cells,
        "yields": YIELDS,
        "planned_yields": PLANNED_YIELDS,
        "regions": regions,
    }


def lenses_json() -> dict:
    return {"groups": LENS_GROUPS, "lenses": LENSES}


def sources_json(catalog: dict, provenance: dict[str, list[dict]]) -> list[dict]:
    out = []
    for sid, src in catalog.items():
        files = provenance.get(sid, [])
        entry = {k: src[k] for k in ("title", "publisher", "homepage", "license", "vintage", "used_for") if k in src}
        entry = {"id": sid, **entry, "file_count": len(files), "bytes": sum(f["bytes"] for f in files)}
        # Rakım karoları onlarca dosya: künyeye ilk birkaçı yeter, toplamlar yukarıda.
        entry["files"] = files if len(files) <= 5 else files[:3] + [{"note": f"… ve {len(files) - 3} dosya daha"}]
        out.append(entry)
    return out
