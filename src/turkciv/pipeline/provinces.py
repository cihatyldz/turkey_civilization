"""provinces.json: 81 il "şehir" olarak: merkez, nüfus, GSYH, arazi bileşimi ve sıralamalar."""

from __future__ import annotations

import numpy as np

from turkciv.geo.projection import ring_area_km2
from turkciv.pipeline.stats import province_extras
from turkciv.pipeline.world import WATER_LAND, WATER_SEA, Frame

RANKED = ("population", "density", "gdp_try_mn", "gdp_pc_eur", "area_km2", "forest_pct", "crop_pct",
          "gva_agri_try_mn", "gva_ind_try_mn", "agri_share", "ind_share", "serv_share", "hdi", "museum_visitors", "museums",
          "infant_mortality", "vehicles_per_1000", "fertility", "median_age", "school_life", "brain_drain")


def polygon_area_km2(geometry: dict) -> float:
    polys = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    total = 0.0
    for poly in polys:
        rings = [np.asarray(r, dtype=np.float64) for r in poly]
        total += ring_area_km2(rings[0]) - sum(ring_area_km2(h) for h in rings[1:])
    return total


def capital_cell(frame: Frame, owner: np.ndarray, index: int, x: float, y: float) -> int:
    """İl merkezinin altıgeni; kıyıdaki merkez denize düşerse ilin en yakın altıgeni."""
    cell = int(frame.grid.cell_at(np.array([x]), np.array([y]))[0])
    if cell >= 0 and owner[cell] == index:
        return cell
    mine = np.flatnonzero(owner == index)
    if mine.size == 0:
        return cell
    cx, cy = frame.grid.centers(mine)
    return int(mine[np.argmin((cx - x) ** 2 + (cy - y) ** 2)])


def build_provinces(frame: Frame, cfg: dict, geo: list[dict], capitals: dict, stats: dict, layers: dict) -> list[dict]:
    owner = layers["owner"]
    region_ids = {r["id"] for r in cfg["regions"]}
    yp, yg = stats["latest_pop"], stats["latest_gdp"]
    classes = cfg["terrain"]["classes"]
    out = []
    for i, p in enumerate(geo):
        plate = p["plate"]
        cap = capitals.get(plate)
        if cap is None:
            raise ValueError(f"{p['name']} ({plate}) için Wikidata'da il merkezi koordinatı yok")
        x, y = (float(v) for v in frame.to_world(cap["lon"], cap["lat"]))
        cell = capital_cell(frame, owner, i, x, y)
        if not (owner == i).any():  # çok küçük il: merkez altıgenini ona ver
            owner[cell] = i
        mine = owner == i
        land = mine & (layers["water"] == WATER_LAND)

        region = cfg["province_regions"].get(plate)
        if region not in region_ids:
            raise ValueError(f"{p['name']} ({plate}) için bölge yok: config/settings.yaml province_regions")
        area = polygon_area_km2(p["geometry"])
        pop = stats["population"][plate][yp]
        gdp_try, gdp_eur = stats["gdp_try_mn"][plate][yg], stats["gdp_eur_mn"][plate][yg]
        # Kişi başı: GSYH ÷ yıllık ortalama nüfus (yıl başı ve yıl sonu ortalaması; Eurostat'ın paydası).
        # Eurostat'ın hazır kişi başı serisi 100 €'ya yuvarlı olduğu için sıralamada eşitlik yaratıyor.
        pops = stats["population"][plate]
        avg_pop = (pops[yg - 1] + pops[yg]) / 2 if yg - 1 in pops and yg in pops else None
        if "gdp_pc_try" in stats and yg in stats["gdp_pc_try"][plate]:
            pc_try, pc_eur = stats["gdp_pc_try"][plate][yg], stats["gdp_pc_eur"][plate][yg]
        else:
            pc_eur = gdp_eur * 1e6 / avg_pop if avg_pop else stats["gdp_pc_eur"][plate][yg]
            pc_try = gdp_try * 1e6 / avg_pop if avg_pop else pc_eur * gdp_try / gdp_eur
        coastal = any(n >= 0 and layers["water"][n] == WATER_SEA
                      for c in np.flatnonzero(land) for n in frame.grid.neighbors(int(c)))
        cover_share = {key: round(float(arr[land].mean()) / 100, 3) if land.any() else 0.0
                       for key, arr in layers["cover_pct"].items()}
        terrain_counts = np.bincount(layers["terrain"][land], minlength=len(classes)) if land.any() else np.zeros(len(classes))

        out.append({
            "plate": plate,
            "iso": p["iso"],
            "name": p["name"],
            "region": region,
            "nuts3": stats["nuts3"][plate],
            "capital": {"name": cap["name"], "qid": cap["qid"], "lon": round(cap["lon"], 5), "lat": round(cap["lat"], 5),
                        "x": round(x, 2), "y": round(y, 2), "cell": cell},
            "cells": int(mine.sum()),
            "population": int(pop),
            "population_year": yp,
            "area_km2": round(area, 1),
            "density": round(pop / area, 2),
            "gdp_try_mn": round(gdp_try, 1),
            "gdp_eur_mn": round(gdp_eur, 1),
            "gdp_year": yg,
            "gdp_pc_eur": round(pc_eur),
            "gdp_pc_try": round(pc_try),
            "gdp_pc_year": yg,
            "elev_mean": int(round(float(layers["elev"][land].mean()))) if land.any() else None,
            "elev_max": int(layers["elev_max"][mine].max()) if mine.any() else None,
            "terrain_share": {c["key"]: round(float(n) / max(int(land.sum()), 1), 3) for c, n in zip(classes, terrain_counts)},
            "cover_share": cover_share,
            "coastal": bool(coastal),
            "forest_pct": round(cover_share.get("forest", 0) * 100, 1),
            "crop_pct": round(cover_share.get("crop", 0) * 100, 1),
            **province_extras(stats, plate, pop),
        })

    for key in RANKED:
        if any(out[k].get(key) is None for k in range(len(out))):
            continue  # bu gösterge bu kaynakta yok
        order = sorted(range(len(out)), key=lambda k: -out[k][key])
        for rank, k in enumerate(order, 1):
            out[k].setdefault("ranks", {})[key] = rank
    return out


CLIMATE_FIELDS = {"temp": "climate_temp", "jan": "climate_jan", "jul": "climate_jul", "prec": "climate_prec",
                  "frost_days": "climate_frost_days"}


def add_climate(provinces: list[dict], clim: dict[str, dict]) -> None:
    """İklim normallerini il alanlarına yazar ve sıralar (1 = en yüksek)."""
    for p in provinces:
        c = clim[p["plate"]]
        for k, field in CLIMATE_FIELDS.items():
            p[field] = c[k]
        p["climate_monthly"] = {"t": c["monthly_t"], "p": c["monthly_p"]}
    for field in CLIMATE_FIELDS.values():
        order = sorted(range(len(provinces)), key=lambda k: -provinces[k][field])
        for rank, k in enumerate(order, 1):
            provinces[k]["ranks"][field] = rank
