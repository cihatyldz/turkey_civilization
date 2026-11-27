"""Arazi örtüsü katmanı: her altıgende WorldCover sınıflarının oranı ve baskın sınıf."""

from __future__ import annotations

import numpy as np

from turkciv.pipeline.world import WATER_LAND, Frame
from turkciv.sources.worldcover import CLASSES, CoverMosaic


def crop_to(mosaic: CoverMosaic, envelope: list[float]) -> CoverMosaic:
    """Mozaiği zarfa kırpar (gereksiz pikselleri projekte etmemek için)."""
    lon_min, lat_min, lon_max, lat_max = envelope
    d = mosaic.deg_per_px
    h, w = mosaic.classes.shape
    r0 = max(0, int((mosaic.lat_top - lat_max) / d))
    r1 = min(h, int(np.ceil((mosaic.lat_top - lat_min) / d)))
    c0 = max(0, int((lon_min - mosaic.lon_left) / d))
    c1 = min(w, int(np.ceil((lon_max - mosaic.lon_left) / d)))
    return CoverMosaic(mosaic.classes[r0:r1, c0:c1], mosaic.lat_top - r0 * d, mosaic.lon_left + c0 * d, d)


def class_fractions(frame: Frame, mosaic: CoverMosaic, keys: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """(N, K) sınıf oranları (keys sırasıyla, su hariç) ve (N,) su oranı. Oranlar geçerli örnek sayısına göre."""
    n, k = frame.grid.size, len(keys)
    lut = np.full(256, -1, dtype=np.int64)
    for code, key in CLASSES.items():
        if key in keys:
            lut[code] = keys.index(key)
        elif key == "water":
            lut[code] = k  # su son sütun
    lon, lat = mosaic.pixel_lonlat()
    px, py = frame.to_world(lon.ravel(), lat.ravel())
    cell = frame.grid.cell_at(px, py)
    cls = lut[mosaic.classes.ravel()]
    ok = (cell >= 0) & (cls >= 0)
    counts = np.bincount(cell[ok] * (k + 1) + cls[ok], minlength=n * (k + 1)).reshape(n, k + 1).astype(np.float64)
    total = counts.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        frac = np.where(total[:, None] > 0, counts / total[:, None], 0.0)
    return frac[:, :k], frac[:, k]


def build_cover(frame: Frame, cfg: dict, layers: dict, mosaic: CoverMosaic) -> dict:
    keys = [c["key"] for c in cfg["landcover"]["classes"]]
    frac, _water = class_fractions(frame, crop_to(mosaic, frame.lonlat_envelope()), keys)
    land = layers["water"] == WATER_LAND
    # Kara altıgenlerinde oranları su dışı sınıflara göre yeniden ölçekle (kıyı ve baraj altıgenleri)
    s = frac.sum(axis=1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        land_frac = np.where(s > 0, frac / s, 0.0)
    has = land & (s[:, 0] > 0)
    cover = np.where(has, land_frac.argmax(axis=1), -1).astype(np.int32)
    pct = {key: np.where(has, np.round(land_frac[:, i] * 100), 0).astype(np.int32) for i, key in enumerate(keys)}
    return {"cover": cover, "cover_pct": pct}
