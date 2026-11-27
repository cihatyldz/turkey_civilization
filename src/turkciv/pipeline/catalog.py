"""nation.json, lenses.json, sources.json: ülke toplamları, lens tanımları ve kaynak künyesi."""

from __future__ import annotations

YIELDS = [
    {"key": "population", "label": "Nüfus", "emoji": "👥", "color": "#e8d9b0", "unit": "kişi",
     "field": "population", "source": "eurostat_population",
     "description": "Adrese Dayalı Nüfus Kayıt Sistemi'ne göre ilde ikamet eden nüfus, yıl sonu (TÜİK ADNKS, Eurostat üzerinden)."},
    {"key": "gold", "label": "GSYH", "emoji": "💰", "color": "#f2c94c", "unit": "milyon TL",
     "field": "gdp_try_mn", "source": "eurostat_gdp",
     "description": "İl bazında gayrisafi yurt içi hasıla, cari fiyatlarla (TÜİK Bölgesel Hesaplar, Eurostat üzerinden)."},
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
     "kind": "category", "source": None,
     "description": "Türkiye'nin 7 coğrafi bölgesi (1941 Birinci Coğrafya Kongresi). İller bölgelerine göre boyanır."},
    {"id": "population", "group": "people", "name": "Nüfus", "emoji": "👥", "scope": "province", "field": "population",
     "kind": "sequential", "scale": "log", "unit": "kişi", "format": "int", "ramp": "people",
     "source": "eurostat_population", "time": "population", "description": "İlin toplam nüfusu (ADNKS, yıl sonu)."},
    {"id": "density", "group": "people", "name": "Yoğunluk", "emoji": "🏙️", "scope": "province", "field": "density",
     "kind": "sequential", "scale": "log", "unit": "kişi / km²", "format": "int", "ramp": "people",
     "source": "eurostat_population", "time": "density",
     "description": "Nüfus (ADNKS) bölü il yüzölçümü (geoBoundaries sınırından, küresel alan)."},
    {"id": "gdp_pc", "group": "economy", "name": "Kişi başı GSYH", "emoji": "💵", "scope": "province",
     "field": "gdp_pc_try", "kind": "sequential", "scale": "linear", "unit": "kişi başı", "format": "money",
     "money": "per_capita", "ramp": "gold", "source": "eurostat_gdp", "time": "gdp_pc_try",
     "description": "İl kişi başı GSYH (TÜİK Bölgesel Hesaplar), üst bardan seçilen para biriminde; kur ve altın için yıllık ortalama (TCMB EVDS)."},
    {"id": "gdp", "group": "economy", "name": "GSYH", "emoji": "💰", "scope": "province", "field": "gdp_try_mn",
     "kind": "sequential", "scale": "log", "unit": "toplam", "format": "money", "money": "total", "ramp": "gold",
     "source": "eurostat_gdp", "time": "gdp_try_mn",
     "description": "İl GSYH (TÜİK Bölgesel Hesaplar), seçilen para biriminde. TL'de renkler her yılın kendi dağılımına göredir (enflasyon); dolar, euro ve altında yıllar karşılaştırılabilir."},
    {"id": "pop_change", "group": "people", "name": "Nüfus değişimi", "emoji": "📈", "scope": "province",
     "field": "population", "kind": "diverging", "scale": "linear", "unit": "%", "format": "pct", "ramp": "diverging",
     "source": "eurostat_population", "time": "pop_change",
     "description": "Seçili yıldaki nüfusun 2007'ye (ADNKS'nin ilk yılı) göre değişimi."},
    {"id": "forest", "group": "land", "name": "Orman", "emoji": "🌲", "scope": "cell", "field": "cover_pct.forest",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "forest", "source": "esa_worldcover",
     "description": "Altıgenin ağaç örtüsüyle kaplı payı (ESA WorldCover 2021, su hariç)."},
    {"id": "crop", "group": "land", "name": "Tarım", "emoji": "🌾", "scope": "cell", "field": "cover_pct.crop",
     "kind": "sequential", "scale": "linear", "unit": "%", "format": "int", "ramp": "crop", "source": "esa_worldcover",
     "description": "Altıgenin ekili tarım arazisi payı (ESA WorldCover 2021, su hariç)."},
    {"id": "built", "group": "land", "name": "Yapılaşma", "emoji": "🏘️", "scope": "cell", "field": "cover_pct.built",
     "kind": "sequential", "scale": "sqrt", "unit": "%", "format": "int", "ramp": "built", "source": "esa_worldcover",
     "description": "Altıgenin bina, yol ve diğer yapay yüzeylerle kaplı payı (ESA WorldCover 2021)."},
    {"id": "quake", "group": "hazard", "name": "Deprem", "emoji": "⚠️", "scope": "cell", "field": "quake_mw",
     "kind": "sequential", "scale": "linear", "unit": "eşdeğer büyüklük (Mw)", "format": "mw", "ramp": "quake", "source": "usgs_comcat",
     "overlay": "quakes",
     "description": "1900'den beri M≥4,5 depremlerin altıgen çevresinde (30 km) açığa çıkardığı toplam enerji, tek bir depremin büyüklüğü olarak. Resmî tehlike haritası değildir (bkz. AFAD TDTH)."},
    {"id": "fault", "group": "hazard", "name": "Diri fay", "emoji": "〰️", "scope": "cell", "field": "fault_km",
     "kind": "sequential", "scale": "sqrt", "unit": "km", "format": "int", "ramp": "fault", "source": "gem_faults",
     "overlay": "faults",
     "description": "Altıgenden en yakın diri fay izine uzaklık (GEM Global Active Faults, altıgen adımıyla ~12 km çözünürlük)."},
    {"id": "elevation", "group": "land", "name": "Rakım", "emoji": "⛰️", "scope": "cell", "field": "elev",
     "kind": "sequential", "scale": "linear", "unit": "m", "format": "int", "ramp": "elevation",
     "source": "terrain_tiles", "description": "Altıgenin ortalama kara rakımı (AWS Terrain Tiles, ~1 km örnekler)."},
    {"id": "relief", "group": "land", "name": "Engebe", "emoji": "🏔️", "scope": "cell", "field": "relief",
     "kind": "sequential", "scale": "sqrt", "unit": "m (std. sapma)", "format": "int", "ramp": "relief",
     "source": "terrain_tiles", "description": "Altıgen içindeki rakımın standart sapması: arazinin ne kadar kırıklı olduğu."},
]

LENS_GROUPS = [{"id": "people", "name": "Halk", "emoji": "👥"}, {"id": "economy", "name": "Ekonomi", "emoji": "💰"},
               {"id": "land", "name": "Doğa", "emoji": "🌿"}, {"id": "climate", "name": "İklim", "emoji": "🌡️"},
               {"id": "transport", "name": "Ulaşım", "emoji": "🛣️"}, {"id": "hazard", "name": "Afet", "emoji": "⚠️"}]


def nation_json(cfg: dict, provinces: list[dict], world: dict, stats: dict) -> dict:
    land_cells = sum(1 for w, o in zip(world["water"], world["owner"]) if w == 0 and o >= 0)
    nat, yp, yg = stats["national"], stats["latest_pop"], stats["latest_gdp"]
    regions = [{**r} for r in cfg["regions"]]
    for r in regions:
        members = [p for p in provinces if p["region"] == r["id"]]
        r["provinces"] = len(members)
        r["population"] = sum(p["population"] for p in members)
    return {
        "name": cfg["map"]["name"],
        "population": int(nat["population"][yp]),
        "population_year": yp,
        "area_km2": round(sum(p["area_km2"] for p in provinces)),
        "gdp_try_mn": round(nat["gdp_try_mn"][yg], 1),
        "gdp_eur_mn": round(nat["gdp_eur_mn"][yg], 1),
        "gdp_pc_eur": round(nat["gdp_pc_eur"][yg]),
        "gdp_year": yg,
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


def per_capita_try(stats: dict) -> dict:
    """Kişi başı GSYH (TL) serisi: GSYH ÷ yıllık ortalama nüfus; nüfusun olmadığı yıllarda Eurostat'ın kişi başı
    euro değeri × (TL GSYH ÷ euro GSYH)."""
    def series(gdp_try, gdp_eur, pc_eur, pop):
        out = {}
        for y, g in gdp_try.items():
            if y - 1 in pop and y in pop:
                out[y] = g * 1e6 / ((pop[y - 1] + pop[y]) / 2)
            elif y in pc_eur and gdp_eur.get(y):
                out[y] = pc_eur[y] * g / gdp_eur[y]
        return out

    by_plate = {plate: series(stats["gdp_try_mn"][plate], stats["gdp_eur_mn"][plate], stats["gdp_pc_eur"][plate],
                              stats["population"][plate]) for plate in stats["gdp_try_mn"]}
    nat = stats["national"]
    return {"by_plate": by_plate,
            "national": series(nat["gdp_try_mn"], nat["gdp_eur_mn"], nat["gdp_pc_eur"], nat["population"])}


def timeseries_json(provinces: list[dict], stats: dict, rates: dict | None = None) -> dict:
    """Zaman makinesi serileri: her alan için {years, values: [il][yıl], national: [yıl]} (il sırası provinces.json)."""
    out = {"note": "Nüfus yılı ADNKS yıl sonudur (Eurostat 1 Ocak Y = ADNKS Y-1). GSYH cari fiyatlarla."}
    if "gdp_pc_try" not in stats:
        pc = per_capita_try(stats)
        stats = {**stats, "gdp_pc_try": pc["by_plate"], "national": {**stats["national"], "gdp_pc_try": pc["national"]}}
    for key in ("population", "gdp_try_mn", "gdp_eur_mn", "gdp_pc_eur", "gdp_pc_try"):
        series = stats[key]
        years = sorted(set.intersection(*(set(series[p["plate"]]) for p in provinces)))
        nat = stats["national"][key]
        digits = 0 if key in ("population", "gdp_pc_eur", "gdp_pc_try") else 1
        out[key] = {
            "years": years,
            "values": [[round(series[p["plate"]][y], digits) for y in years] for p in provinces],
            "national": [round(nat[y], digits) if y in nat else None for y in years],
        }
    if rates:
        out["rates"] = rates
    return out
