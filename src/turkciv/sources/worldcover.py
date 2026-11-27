"""Arazi örtüsü: ESA WorldCover 10 m 2021 (v200), AWS'deki bulut uyumlu GeoTIFF'ler (COG).

Her 3°×3° karonun tamamı (~90 MB) yerine, dosyanın içindeki küçük önizleme katmanı (~590 m piksel) HTTP
aralık istekleriyle okunur: karo başına birkaç yüz KB. Önizleme 10 m pikselleri örnekleyerek üretildiği için
altıgen başına ~300 örnek, oranları tahmin etmeye yeter.
"""

from __future__ import annotations

import io
import math
from dataclasses import dataclass

import numpy as np
import requests
import tifffile

from turkciv.http import Fetcher

SOURCE_ID = "esa_worldcover"
TILE_DEG = 3

# WorldCover sınıf kodu → anahtar. 0 = veri yok (açık deniz).
CLASSES = {10: "forest", 20: "shrub", 30: "grass", 40: "crop", 50: "built", 60: "bare",
           70: "snow", 80: "water", 90: "wetland", 95: "wetland", 100: "moss"}


def tile_name(lat0: int, lon0: int) -> str:
    return f"{'N' if lat0 >= 0 else 'S'}{abs(lat0):02d}{'E' if lon0 >= 0 else 'W'}{abs(lon0):03d}"


def tiles_for(envelope: list[float]) -> list[tuple[int, int]]:
    """Zarfla kesişen karoların sol alt köşeleri (lat0, lon0)."""
    lon_min, lat_min, lon_max, lat_max = envelope
    lats = range(math.floor(lat_min / TILE_DEG) * TILE_DEG, math.ceil(lat_max / TILE_DEG) * TILE_DEG, TILE_DEG)
    lons = range(math.floor(lon_min / TILE_DEG) * TILE_DEG, math.ceil(lon_max / TILE_DEG) * TILE_DEG, TILE_DEG)
    return [(la, lo) for la in lats for lo in lons]


class RangeFile(io.RawIOBase):
    """HTTP aralık istekleriyle okunan, aranabilir (seekable) dosya."""

    def __init__(self, session: requests.Session, url: str, size: int):
        self.session, self.url, self.size = session, url, size
        self.pos = 0
        self.bytes_read = 0

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = io.SEEK_SET) -> int:
        self.pos = {io.SEEK_SET: offset, io.SEEK_CUR: self.pos + offset, io.SEEK_END: self.size + offset}[whence]
        return self.pos

    def readinto(self, buf) -> int:
        if not len(buf) or self.pos >= self.size:
            return 0
        end = min(self.pos + len(buf), self.size) - 1
        resp = self.session.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=60)
        resp.raise_for_status()
        data = resp.content
        buf[:len(data)] = data
        self.pos += len(data)
        self.bytes_read += len(data)
        return len(data)


def read_overview(session: requests.Session, url: str, max_px: int) -> tuple[np.ndarray | None, int]:
    """COG'un kenarı max_px'i geçmeyen en büyük önizleme katmanı; karo yoksa (açık deniz) None."""
    head = session.head(url, timeout=30)
    if head.status_code in (403, 404):
        return None, 0
    head.raise_for_status()
    rf = RangeFile(session, url, int(head.headers["Content-Length"]))
    with tifffile.TiffFile(io.BufferedReader(rf, buffer_size=1 << 16)) as tif:
        levels = [lv for lv in tif.series[0].levels if max(lv.shape) <= max_px]
        if not levels:
            raise ValueError(f"{url}: {max_px} pikselden küçük önizleme katmanı yok")
        return levels[0].asarray(), rf.bytes_read


@dataclass
class CoverMosaic:
    classes: np.ndarray  # (H, W) WorldCover sınıf kodu
    lat_top: float
    lon_left: float
    deg_per_px: float

    def pixel_lonlat(self) -> tuple[np.ndarray, np.ndarray]:
        h, w = self.classes.shape
        lon = self.lon_left + (np.arange(w) + 0.5) * self.deg_per_px
        lat = self.lat_top - (np.arange(h) + 0.5) * self.deg_per_px
        return np.broadcast_to(lon[None, :], (h, w)), np.broadcast_to(lat[:, None], (h, w))


def load_mosaic(fetcher: Fetcher, catalog: dict, envelope: list[float], max_px: int) -> CoverMosaic:
    template = catalog[SOURCE_ID]["url_template"]
    tiles = tiles_for(envelope)
    lat_lo = min(t[0] for t in tiles)
    lat_hi = max(t[0] for t in tiles) + TILE_DEG
    lon_lo = min(t[1] for t in tiles)
    lon_hi = max(t[1] for t in tiles) + TILE_DEG
    arrays: dict[tuple[int, int], np.ndarray] = {}
    for lat0, lon0 in tiles:
        name = tile_name(lat0, lon0)
        url = template.format(tile=name)
        path = fetcher.cache_dir / SOURCE_ID / f"{name}_{max_px}.npy"
        missing = path.with_suffix(".missing")
        if fetcher.refresh or not (path.is_file() or missing.is_file()):
            path.parent.mkdir(parents=True, exist_ok=True)
            arr, nbytes = read_overview(fetcher.session, url, max_px)
            if arr is None:
                missing.write_text(url, encoding="utf-8")
                continue
            np.save(path, arr)
            fetcher.record(SOURCE_ID, path, url, note={"overview_px": int(arr.shape[0]), "bytes_read": nbytes})
        elif path.is_file():
            fetcher.record(SOURCE_ID, path, url, note={"overview_px": max_px})
        if path.is_file():
            arrays[(lat0, lon0)] = np.load(path)
    if not arrays:
        raise RuntimeError("WorldCover: hiç karo okunamadı")
    n = max(a.shape[0] for a in arrays.values())
    deg = TILE_DEG / n
    rows = round((lat_hi - lat_lo) / TILE_DEG) * n
    cols = round((lon_hi - lon_lo) / TILE_DEG) * n
    mosaic = np.zeros((rows, cols), dtype=np.uint8)
    for (lat0, lon0), arr in arrays.items():
        r = round((lat_hi - lat0 - TILE_DEG) / TILE_DEG) * n
        c = round((lon0 - lon_lo) / TILE_DEG) * n
        mosaic[r:r + arr.shape[0], c:c + arr.shape[1]] = arr
    return CoverMosaic(mosaic, float(lat_hi), float(lon_lo), deg)
