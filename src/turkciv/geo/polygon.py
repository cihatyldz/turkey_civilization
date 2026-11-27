"""GeoJSON geometrileri ve vektörel nokta-poligon içinde testi (çift-tek kuralı)."""

from __future__ import annotations

import numpy as np


def geometry_rings(geometry: dict) -> list[np.ndarray]:
    """Polygon/MultiPolygon → halkalar (dış ve delikler; çift-tek kuralı ikisini birlikte doğru işler)."""
    kind = geometry["type"]
    if kind == "Polygon":
        polys = [geometry["coordinates"]]
    elif kind == "MultiPolygon":
        polys = geometry["coordinates"]
    else:
        return []
    return [np.asarray(ring, dtype=np.float64)[:, :2] for poly in polys for ring in poly if len(ring) >= 4]


def rings_bbox(rings: list[np.ndarray]) -> tuple[float, float, float, float]:
    allp = np.concatenate(rings)
    return float(allp[:, 0].min()), float(allp[:, 1].min()), float(allp[:, 0].max()), float(allp[:, 1].max())


def points_in_rings(px: np.ndarray, py: np.ndarray, rings: list[np.ndarray]) -> np.ndarray:
    """Her nokta için: halkaların kaç tanesinin içinde (tek sayı = poligonun içinde)."""
    px = np.asarray(px, dtype=np.float64)
    py = np.asarray(py, dtype=np.float64)
    inside = np.zeros(px.shape, dtype=bool)
    for ring in rings:
        x0, y0 = ring[:, 0].min(), ring[:, 1].min()
        x1, y1 = ring[:, 0].max(), ring[:, 1].max()
        cand = np.flatnonzero((px >= x0) & (px <= x1) & (py >= y0) & (py <= y1))
        if cand.size == 0:
            continue
        cx, cy = px[cand][:, None], py[cand][:, None]
        ax, ay = ring[:-1, 0][None, :], ring[:-1, 1][None, :]
        bx, by = ring[1:, 0][None, :], ring[1:, 1][None, :]
        straddle = (ay > cy) != (by > cy)
        with np.errstate(divide="ignore", invalid="ignore"):
            xcross = ax + (cy - ay) * (bx - ax) / (by - ay)
        hits = np.count_nonzero(straddle & (cx < xcross), axis=1)
        inside[cand] ^= (hits & 1).astype(bool)
    return inside
