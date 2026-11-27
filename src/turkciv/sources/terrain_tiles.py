"""Rakım: AWS Terrain Tiles (Terrarium PNG). Piksel değeri: (R·256 + G + B/256) − 32768 metre."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PIL import Image

from turkciv.http import Fetcher

SOURCE_ID = "terrain_tiles"
TILE = 256


def lonlat_to_tile(lon: float, lat: float, z: int) -> tuple[float, float]:
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    return x, y


def decode_terrarium(rgb: np.ndarray) -> np.ndarray:
    rgb = rgb.astype(np.float32)
    return rgb[..., 0] * 256.0 + rgb[..., 1] + rgb[..., 2] / 256.0 - 32768.0


@dataclass
class ElevationMosaic:
    elev: np.ndarray  # (H, W) metre
    zoom: int
    x0: int           # sol üst karonun x indeksi
    y0: int

    def pixel_lonlat(self) -> tuple[np.ndarray, np.ndarray]:
        """Her pikselin merkezinin lon/lat'ı (H, W)."""
        h, w = self.elev.shape
        n = TILE * 2 ** self.zoom
        gx = (self.x0 * TILE + np.arange(w) + 0.5) / n
        gy = (self.y0 * TILE + np.arange(h) + 0.5) / n
        lon = gx * 360.0 - 180.0
        lat = np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * gy))))
        return np.broadcast_to(lon[None, :], (h, w)), np.broadcast_to(lat[:, None], (h, w))


def load_mosaic(fetcher: Fetcher, catalog: dict, bbox: list[float], zoom: int) -> ElevationMosaic:
    lon0, lat0, lon1, lat1 = bbox
    tx0, ty0 = lonlat_to_tile(lon0, lat1, zoom)
    tx1, ty1 = lonlat_to_tile(lon1, lat0, zoom)
    xs = range(int(tx0), int(tx1) + 1)
    ys = range(int(ty0), int(ty1) + 1)
    template = catalog[SOURCE_ID]["url_template"]
    elev = np.zeros((len(ys) * TILE, len(xs) * TILE), dtype=np.float32)
    for j, ty in enumerate(ys):
        for i, tx in enumerate(xs):
            url = template.format(z=zoom, x=tx, y=ty)
            path = fetcher.get(SOURCE_ID, url, f"{zoom}/{tx}/{ty}.png")
            with Image.open(path) as im:
                rgb = np.asarray(im.convert("RGB"))
            elev[j * TILE:(j + 1) * TILE, i * TILE:(i + 1) * TILE] = decode_terrarium(rgb)
    return ElevationMosaic(elev=elev, zoom=zoom, x0=xs.start, y0=ys.start)
