"""provinces.json: 81 il "şehir" olarak: merkez, nüfus, GSYH, arazi bileşimi ve sıralamalar."""

from __future__ import annotations

import numpy as np

from turkciv.geo.projection import ring_area_km2
from turkciv.pipeline.world import WATER_LAND, Frame

RANKED = ("population", "density", "gdp_try_mn", "gdp_pc_usd", "area_km2", "forest_pct", "crop_pct")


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


def build_provinces(frame: Frame, cfg: dict, geo: list[dict], capitals: dict, population: dict, gdp: dict,
                    layers: dict) -> list[dict]:
    owner = layers["owner"]
    regions = cfg["regions"]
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

        pop = population[plate]
        region = regions.get(pop["region_en"])
        if region is None:
            raise ValueError(f"Bilinmeyen bölge: {pop['region_en']} (config/settings.yaml regions)")
        area = polygon_area_km2(p["geometry"])
        g = gdp[plate]
        cover_share = {key: round(float(arr[land].mean()) / 100, 3) if land.any() else 0.0
                       for key, arr in layers["cover_pct"].items()}
        terrain_counts = np.bincount(layers["terrain"][land], minlength=len(classes)) if land.any() else np.zeros(len(classes))

        out.append({
            "plate": plate,
            "iso": p["iso"],
            "name": p["name"],
            "region": region["id"],
            "capital": {"name": cap["name"], "qid": cap["qid"], "lon": round(cap["lon"], 5), "lat": round(cap["lat"], 5),
                        "x": round(x, 2), "y": round(y, 2), "cell": cell},
            "cells": int(mine.sum()),
            "population": pop["population"],
            "population_year": pop["year"],
            "area_km2": round(area, 1),
            "density": round(pop["population"] / area, 2),
            "gdp_try_mn": g["gdp_try_mn"],
            "gdp_usd_mn": g["gdp_usd_mn"],
            "gdp_year": 2021,
            "gdp_pc_try": g["gdp_pc_try"],
            "gdp_pc_usd": g["gdp_pc_usd"],
            "gdp_pc_year": 2024,
            "elev_mean": int(round(float(layers["elev"][land].mean()))) if land.any() else None,
            "elev_max": int(layers["elev_max"][mine].max()) if mine.any() else None,
            "terrain_share": {c["key"]: round(float(n) / max(int(land.sum()), 1), 3) for c, n in zip(classes, terrain_counts)},
            "cover_share": cover_share,
            "forest_pct": round(cover_share.get("forest", 0) * 100, 1),
            "crop_pct": round(cover_share.get("crop", 0) * 100, 1),
        })

    for key in RANKED:
        order = sorted(range(len(out)), key=lambda k: -out[k][key])
        for rank, k in enumerate(order, 1):
            out[k].setdefault("ranks", {})[key] = rank
    return out
