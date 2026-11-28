"""Deprem tehlikesi (ESHM20 PGA 475 yıl): altıgen başına değer ve il ortalaması/en yükseği."""

from __future__ import annotations

import numpy as np

from turkciv.sources import hazard

STEP = 0.1  # ESHM20 harita ızgarası (derece)


def hazard_layer(frame, settings, fetcher, layers: dict, provinces: list[dict]) -> dict:
    points = hazard.load(fetcher, settings.sources, settings.config["map"]["bbox"])
    lon0 = min(p["lon"] for p in points)
    lat0 = min(p["lat"] for p in points)
    grid = {(round((p["lon"] - lon0) / STEP), round((p["lat"] - lat0) / STEP)): p["value"] for p in points}
    x, y = frame.grid.centers()
    lon, lat = frame.to_lonlat(x, y)
    ix = np.round((np.asarray(lon) - lon0) / STEP).astype(int)
    iy = np.round((np.asarray(lat) - lat0) / STEP).astype(int)
    owner, water = layers["owner"], layers["water"]
    pga = np.zeros(frame.grid.size)
    missing = 0
    for i in range(frame.grid.size):
        if water[i] != 0:
            continue
        v = grid.get((ix[i], iy[i]))
        if v is None:  # ızgara kenarı: komşu düğümlerden ilki
            v = next((grid[k] for k in ((ix[i] + dx, iy[i] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)) if k in grid), None)
        if v is None:
            missing += owner[i] >= 0
            continue
        pga[i] = v
    if missing:
        raise ValueError(f"ESHM20: Türkiye'de {missing} kara altıgenine değer bulunamadı")
    layers["hazard_pga"] = np.round(pga, 3)
    for k, p in enumerate(provinces):
        cells = (owner == k) & (water == 0)
        p["hazard_pga_mean"] = round(float(pga[cells].mean()), 3)
        p["hazard_pga_max"] = round(float(pga[cells].max()), 3)
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["hazard_pga_mean"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["hazard_pga_mean"] = rank
    land = (owner >= 0) & (water == 0)
    return {"points": len(points), "max": float(pga[land].max()), "median": float(np.median(pga[land]))}
