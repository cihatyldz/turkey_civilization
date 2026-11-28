"""Tüm veri hattı: kaynakları indir → katmanları üret → app/data/*.json yaz."""

from __future__ import annotations

import json
import time
from pathlib import Path

from turkciv.geo.projection import make_projection
from turkciv.http import Fetcher
from turkciv.names import NameIndex
from turkciv.pipeline.catalog import lenses_json, nation_json, sources_json, timeseries_json
from turkciv.pipeline.cover import build_cover
from turkciv.pipeline.provinces import build_provinces
from turkciv.pipeline.seismic import build_seismic
from turkciv.pipeline.world import build_world, make_frame, world_json
from turkciv.settings import Settings
from turkciv.pipeline.culture import culture_layers
from turkciv.pipeline.districts import birthplace_json, build_districts, registry_json
from turkciv.pipeline.fires import fire_layers
from turkciv.pipeline.industry import industry_layers
from turkciv.pipeline.trade import add_exports
from turkciv.pipeline.geo_indications import add_geo_indications
from turkciv.pipeline.tourism import add_tourism
from turkciv.pipeline.health import add_health
from turkciv.pipeline.air_quality import air_layer
from turkciv.pipeline.hazard import hazard_layer
from turkciv.pipeline.transport import transport_layers
from turkciv.pipeline.provinces import add_climate
from turkciv.pipeline.stats import enrich_tuik
from turkciv.sources import climate as climate_src
from turkciv.sources import eurostat, geoboundaries, natural_earth, rates, seismic, terrain_tiles, tuik_stats, wikidata, worldcover
from turkciv.sources.tuik_sdmx import Tuik


def write_json(path: Path, data) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")
    return len(text.encode("utf-8"))


def build(settings: Settings, refresh: bool = False, log=print) -> dict[str, int]:
    cfg, catalog = settings.config, settings.sources
    fetcher = Fetcher(settings.cache_dir, settings.user_agent, refresh=refresh)
    t0 = time.time()

    def step(msg: str) -> None:
        log(f"[{time.time() - t0:5.1f}s] {msg}")

    step("İl sınırları (geoBoundaries)")
    geo = geoboundaries.load_provinces(fetcher, catalog)
    index = NameIndex({p["plate"]: p["name"] for p in geo}, cfg.get("name_aliases"))

    step("İl merkezleri (Wikidata)")
    capitals = wikidata.load_capitals(fetcher, catalog, settings.root)
    tuik = Tuik(fetcher, settings.tuik_key) if settings.tuik_key else None
    if tuik:
        step("Nüfus, GSYH ve il göstergeleri (TÜİK SDMX)")
        stats = tuik_stats.load(tuik, index)
    else:
        step("Nüfus ve GSYH (TÜİK verisi, Eurostat üzerinden; TÜİK anahtarı yok)")
        stats = eurostat.load(fetcher, catalog, index)
    step(f"  nüfus {stats['latest_pop']}, GSYH {stats['latest_gdp']}")
    step("Döviz kurları ve altın (TCMB EVDS)")
    gdp_years = sorted(stats["national"]["gdp_try_mn"])
    fx = rates.load_rates(fetcher, catalog, settings.evds_key, gdp_years[0], max(stats["latest_gdp"], stats["latest_pop"]), log=step)
    if tuik:
        stats = enrich_tuik(stats, fx)

    frame = make_frame(make_projection(cfg["projection"]), cfg["map"]["bbox"], cfg["grid"]["hex_radius_km"])
    step(f"Izgara {frame.grid.cols}×{frame.grid.rows} = {frame.grid.size} altıgen")
    step("Göller (Natural Earth)")
    lakes = natural_earth.load_lakes(fetcher, catalog, frame.lonlat_envelope(), cfg.get("lake_names"))
    step("Rakım karoları (AWS Terrain Tiles)")
    mosaic = terrain_tiles.load_mosaic(fetcher, catalog, frame.lonlat_envelope(), cfg["elevation"]["zoom"])

    step("Arazi örtüsü (ESA WorldCover)")
    cover_mosaic = worldcover.load_mosaic(fetcher, catalog, frame.lonlat_envelope(), cfg["landcover"]["overview_max_px"])

    step("Dünya katmanları")
    layers = build_world(frame, cfg, geo, lakes, mosaic)
    layers.update(build_cover(frame, cfg, layers, cover_mosaic))
    step("İller")
    provinces = build_provinces(frame, cfg, geo, capitals, stats, layers)
    step("Depremler (USGS) ve diri faylar (GEM)")
    quakes = seismic.load_quakes(fetcher, catalog, cfg["map"]["bbox"], cfg["quakes"])
    faults = seismic.load_faults(fetcher, catalog, cfg["map"]["bbox"])
    quake_data = build_seismic(frame, cfg, layers, provinces, quakes, faults)
    step(f"  {len(quakes)} deprem, {len(faults)} fay parçası, {len(quake_data['events'])} işaret")
    districts, registry, birthplace = [], None, None
    if tuik:
        step("İlçeler (geoBoundaries ADM2, TÜİK ADNKS) ve memleket matrisi (TÜİK)")
        districts, dlayers = build_districts(frame, cfg, geoboundaries.load_districts(fetcher, catalog),
                                             tuik_stats.load_districts(tuik), provinces, layers, geo)
        layers.update(dlayers)
        registry = registry_json(tuik_stats.load_registry(tuik, stats["nuts3"]), provinces)
        birthplace = birthplace_json(tuik_stats.load_birthplace(tuik, stats["nuts3"]), provinces)
        step(f"  {len(districts)} ilçe, memleket matrisi {registry['year']}, doğum yeri matrisi {birthplace['year']}")
    step("İklim normalleri 1991–2020 (NASA POWER)")
    clim = climate_src.load(fetcher, catalog, [(p["plate"], p["capital"]["lat"], p["capital"]["lon"]) for p in provinces],
                            1991, 2020)
    add_climate(provinces, clim)
    step("Kültür ve tarih (UNESCO, Wikidata)")
    marker_layers: list[dict] = culture_layers(frame, settings, fetcher, layers, provinces)
    step("  " + ", ".join(f"{m['name']} {len(m['items'])}" for m in marker_layers))
    step("Ulaşım (Natural Earth, OurAirports, DHMİ, OSRM)")
    tr_layers, drive = transport_layers(frame, settings, fetcher, layers, provinces)
    marker_layers += tr_layers
    step("  " + ", ".join(f"{m['name']} {len(m.get('items', m.get('lines', [])))}" for m in tr_layers))
    step("Enerji, maden, teknopark (OpenStreetMap, USGS)")
    ind_layers = industry_layers(frame, settings, fetcher, layers, provinces)
    marker_layers += ind_layers
    step("  " + ", ".join(f"{m['name']} {len(m['items'])}" for m in ind_layers))
    step("İl ihracatı (TİM)")
    exp = add_exports(settings, fetcher, provinces, index, fx)
    step(f"  {exp['year']}: il toplamı {exp['total_usd_mn'] / 1000:,.1f} milyar $ (değişim {exp['change']:+.1%})")
    step("Coğrafi işaretler (TÜRKPATENT)")
    gis = add_geo_indications(settings, fetcher, provinces, index)
    step(f"  {gis['total']} tescil; illere bağlanan {gis['in_provinces']}, il dışı: " + ", ".join(f"{k} {v}" for k, v in gis["other"].items()))
    step("Turizm (Kültür ve Turizm Bakanlığı)")
    tour = add_tourism(settings, fetcher, provinces, index)
    step(f"  {tour['year']}: {tour['nights'] / 1e6:,.1f} milyon geceleme, yabancı payı {tour['foreign']:.0%}")
    step("Sağlık altyapısı (Sağlık Bakanlığı yıllığı)")
    hl = add_health(settings, fetcher, provinces, index, stats)
    step(f"  {hl['year']}: 10.000 kişiye {hl['beds_per_10k']} yatak, 100.000 kişiye {hl['physicians_per_100k']} hekim")
    step("Hava kalitesi (EEA istasyon yıllık ortalamaları)")
    air, aq = air_layer(frame, settings, fetcher, layers, provinces, districts)
    marker_layers.append(air)
    step(f"  {aq['year']}: {aq['stations']} istasyon, {aq['provinces']} il; PM10 yıllık sınırı (40) aşan {aq['over_limit']}")
    step("Deprem tehlikesi (ESHM20, EFEHR)")
    hz = hazard_layer(frame, settings, fetcher, layers, provinces)
    step(f"  {hz['points']} ızgara noktası; Türkiye'de PGA medyan {hz['median']:.2f} g, en yüksek {hz['max']:.2f} g")
    step("Orman yangınları (Copernicus EFFIS)")
    fire_markers, fire_ts = fire_layers(frame, settings, fetcher, layers, provinces, index)
    marker_layers += fire_markers
    step(f"  {len(fire_markers[0]['items'])} büyük yangın, toplam {sum(fire_ts['burned_ha']['national'][:-1]):,} ha")
    world = world_json(frame, cfg, layers)
    extra_ts = {**fire_ts, **exp['timeseries']}

    out = settings.output_dir
    sizes = {
        "world.json": write_json(out / "world.json", world),
        "provinces.json": write_json(out / "provinces.json", provinces),
        "nation.json": write_json(out / "nation.json", nation_json(cfg, provinces, world, stats)),
        "quakes.json": write_json(out / "quakes.json", quake_data),
        "markers.json": write_json(out / "markers.json", {"version": 1, "layers": marker_layers}),
        "drive.json": write_json(out / "drive.json", drive),
        **({"districts.json": write_json(out / "districts.json", {"version": 1, "year": provinces[0]["population_year"], "districts": districts}),
            "registry.json": write_json(out / "registry.json", registry),
            "birthplace.json": write_json(out / "birthplace.json", birthplace)} if registry else {}),
        "timeseries.json": write_json(out / "timeseries.json", {**timeseries_json(provinces, stats, fx), **extra_ts}),
        "lenses.json": write_json(out / "lenses.json", lenses_json(provinces, world)),
        "sources.json": write_json(out / "sources.json", sources_json(catalog, fetcher.provenance)),
    }
    step("Bitti: " + ", ".join(f"{k} {v / 1024:.0f} KB" for k, v in sizes.items()))
    return sizes
