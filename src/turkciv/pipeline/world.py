"""world.json: altıgen ızgara, her hücrenin ili, su durumu, arazi sınıfı ve rakımı."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

import numpy as np

from turkciv.geo.hexgrid import HexGrid
from turkciv.geo.polygon import points_in_rings
from turkciv.geo.projection import LambertConformalConic
from turkciv.sources.terrain_tiles import ElevationMosaic

WATER_LAND, WATER_SEA, WATER_LAKE = 0, 1, 2


@dataclass
class Frame:
    """Projeksiyon + dünya koordinat başlangıcı + ızgara. Dünya koordinatı = projeksiyon − origin (km)."""
    proj: LambertConformalConic
    ox: float
    oy: float
    grid: HexGrid

    def to_world(self, lon, lat):
        x, y = self.proj.forward(lon, lat)
        return x - self.ox, y - self.oy

    def to_lonlat(self, x, y):
        return self.proj.inverse(np.asarray(x) + self.ox, np.asarray(y) + self.oy)

    def rings_to_world(self, rings: list[np.ndarray]) -> list[np.ndarray]:
        return [np.column_stack(self.to_world(r[:, 0], r[:, 1])) for r in rings]

    def lonlat_envelope(self) -> list[float]:
        """Izgara dikdörtgeninin lon/lat zarfı (rakım karolarını bu alan için indiririz)."""
        t = np.linspace(0, 1, 200)
        w, h = self.grid.width, self.grid.height
        xs = np.concatenate([t * w, np.full_like(t, w), t * w, np.zeros_like(t)])
        ys = np.concatenate([np.zeros_like(t), t * h, np.full_like(t, h), t * h])
        lon, lat = self.to_lonlat(xs, ys)
        return [float(lon.min()), float(lat.min()), float(lon.max()), float(lat.max())]


def make_frame(proj: LambertConformalConic, bbox: list[float], hex_radius: float) -> Frame:
    lon0, lat0, lon1, lat1 = bbox
    t = np.linspace(0, 1, 200)
    lons = np.concatenate([lon0 + t * (lon1 - lon0), np.full_like(t, lon1), lon0 + t * (lon1 - lon0), np.full_like(t, lon0)])
    lats = np.concatenate([np.full_like(t, lat0), lat0 + t * (lat1 - lat0), np.full_like(t, lat1), lat0 + t * (lat1 - lat0)])
    x, y = proj.forward(lons, lats)
    ox, oy = float(x.min()), float(y.min())
    grid = HexGrid.covering(float(x.max()) - ox, float(y.max()) - oy, hex_radius)
    return Frame(proj, ox, oy, grid)


def assign_owner(frame: Frame, provinces: list[dict]) -> np.ndarray:
    cx, cy = frame.grid.centers()
    owner = np.full(frame.grid.size, -1, dtype=np.int32)
    for i, p in enumerate(provinces):
        inside = points_in_rings(cx, cy, frame.rings_to_world(p["rings"]))
        owner[inside & (owner < 0)] = i
    return owner


def assign_lakes(frame: Frame, lakes: list[dict]) -> np.ndarray:
    cx, cy = frame.grid.centers()
    lake = np.full(frame.grid.size, -1, dtype=np.int32)
    for i, lk in enumerate(lakes):
        inside = points_in_rings(cx, cy, frame.rings_to_world(lk["rings"]))
        lake[inside & (lake < 0)] = i
    return lake


def elevation_stats(frame: Frame, mosaic: ElevationMosaic) -> dict[str, np.ndarray]:
    """Her hücreye düşen rakım örneklerinden: kara oranı, ortalama/en yüksek kara rakımı, engebe, ortalama derinlik."""
    n = frame.grid.size
    lon, lat = mosaic.pixel_lonlat()
    px, py = frame.to_world(lon.ravel(), lat.ravel())
    cell = frame.grid.cell_at(px, py)
    elev = mosaic.elev.ravel().astype(np.float64)
    ok = cell >= 0
    cell, elev = cell[ok], elev[ok]

    cnt_all = np.bincount(cell, minlength=n)
    sum_all = np.bincount(cell, weights=elev, minlength=n)
    land = elev > 0
    lc, le = cell[land], elev[land]
    cnt_land = np.bincount(lc, minlength=n)
    sum_land = np.bincount(lc, weights=le, minlength=n)
    sumsq_land = np.bincount(lc, weights=le * le, minlength=n)
    max_land = np.zeros(n)
    np.maximum.at(max_land, lc, le)

    with np.errstate(divide="ignore", invalid="ignore"):
        land_frac = np.where(cnt_all > 0, cnt_land / cnt_all, 0.0)
        mean_land = np.where(cnt_land > 0, sum_land / cnt_land, 0.0)
        var = np.where(cnt_land > 0, sumsq_land / cnt_land - mean_land ** 2, 0.0)
        mean_all = np.where(cnt_all > 0, sum_all / cnt_all, 0.0)
    return {"samples": cnt_all, "land_frac": land_frac, "mean_land": mean_land,
            "relief": np.sqrt(np.clip(var, 0, None)), "max_land": max_land, "mean_all": mean_all}


def classify_terrain(classes: list[dict], mean: np.ndarray, relief: np.ndarray, emax: np.ndarray) -> np.ndarray:
    terrain = np.full(mean.shape, -1, dtype=np.int32)
    for code, c in enumerate(classes):
        hit = np.zeros(mean.shape, dtype=bool)
        if "relief_min" in c:
            hit |= relief >= c["relief_min"]
        if "alt" in c:
            hit |= (emax >= c["alt"]["elev_max_min"]) & (relief >= c["alt"]["relief_min"])
        if "elev_min" in c:
            hit |= mean >= c["elev_min"]
        if not ({"relief_min", "alt", "elev_min"} & c.keys()):
            hit[:] = True  # son sınıf: geri kalan her şey
        terrain[(terrain < 0) & hit] = code
    return terrain


def fill_enclaves(grid: HexGrid, owner: np.ndarray, water: np.ndarray, rounds: int = 3) -> int:
    """İl poligonlarının dışında kalan ama Türkiye altıgenleriyle çevrili kara/göl altıgenlerini (Boğaz, körfez
    kıyıları; OSM il sınırları suyu dışarıda bırakır) en çok komşusu olan ile atar. Atanan altıgen sayısını döndürür."""
    filled = 0
    for _ in range(rounds):
        changed = []
        for i in np.flatnonzero((owner < 0) & (water != WATER_SEA)):
            nb = [n for n in grid.neighbors(int(i)) if n >= 0 and water[n] != WATER_SEA]
            tr = [int(owner[n]) for n in nb if owner[n] >= 0]
            if len(tr) >= 3 and len(tr) >= 0.75 * len(nb):
                changed.append((i, Counter(tr).most_common(1)[0][0]))
        for i, o in changed:
            owner[i] = o
        filled += len(changed)
        if not changed:
            break
    return filled


def build_world(frame: Frame, cfg: dict, provinces: list[dict], lakes: list[dict], mosaic: ElevationMosaic) -> dict:
    tcfg = cfg["terrain"]
    owner = assign_owner(frame, provinces)
    lake = assign_lakes(frame, lakes)
    st = elevation_stats(frame, mosaic)

    is_land = (st["land_frac"] >= tcfg["land_fraction"]) | ((owner >= 0) & (st["land_frac"] >= tcfg["land_fraction_in_province"]))
    water = np.where(lake >= 0, WATER_LAKE, np.where(is_land, WATER_LAND, WATER_SEA)).astype(np.int32)
    owner = np.where(water == WATER_SEA, -1, owner)
    fill_enclaves(frame.grid, owner, water)
    lake = np.where(water == WATER_LAKE, lake, -1)

    terrain = classify_terrain(tcfg["classes"], st["mean_land"], st["relief"], st["max_land"])
    terrain = np.where(water == WATER_LAND, terrain, -1)
    elev = np.where(water == WATER_SEA, np.minimum(st["mean_all"], 0), st["mean_land"])

    used_lakes = sorted(set(lake[lake >= 0].tolist()))
    remap = {old: new for new, old in enumerate(used_lakes)}
    lake = np.array([remap.get(v, -1) for v in lake.tolist()], dtype=np.int32)

    return {
        "owner": owner,
        "water": water,
        "terrain": terrain,
        "elev": np.round(elev).astype(np.int32),
        "elev_max": np.round(np.where(water == WATER_SEA, 0, st["max_land"])).astype(np.int32),
        "relief": np.round(np.where(water == WATER_SEA, 0, st["relief"])).astype(np.int32),
        "lake": lake,
        "lake_names": [lakes[i]["name"] for i in used_lakes],
    }


def world_json(frame: Frame, cfg: dict, layers: dict) -> dict:
    classes = cfg["terrain"]["classes"]
    return {
        "version": 1,
        "name": cfg["map"]["name"],
        "grid": frame.grid.to_json(),
        "projection": {**cfg["projection"], "origin_km": [round(frame.ox, 3), round(frame.oy, 3)]},
        "bbox": cfg["map"]["bbox"],
        **{k: _plain(v) for k, v in layers.items()},
        "tables": {
            "water": [
                {"id": WATER_LAND, "key": "land", "name": "Kara"},
                {"id": WATER_SEA, "key": "sea", "name": "Deniz"},
                {"id": WATER_LAKE, "key": "lake", "name": "Göl"},
            ],
            "terrain": [{"id": i, "key": c["key"], "name": c["name"], "rule": c["rule"]} for i, c in enumerate(classes)],
            "cover": [{"id": i, **c} for i, c in enumerate(cfg["landcover"]["classes"])],
            "notes": {
                "elev": "Altıgene düşen Terrarium örneklerinin (~1 km) ortalaması; karada yalnız kara örnekleri, denizde derinlik.",
                "relief": "Altıgen içindeki kara rakımlarının standart sapması (m).",
                "water": "Kara örneği oranı eşiğin altındaysa deniz; merkezi Natural Earth gölü içindeyse göl.",
                "owner": "Altıgen merkezinin düştüğü il (geoBoundaries); denizde -1.",
                "cover": "Altıgene düşen ESA WorldCover örneklerinin (~590 m) baskın sınıfı; cover_pct sınıf yüzdeleri (su hariç).",
            },
        },
    }


def _plain(v):
    """numpy dizilerini (iç içe sözlüklerde de) JSON'a uygun listelere çevirir."""
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    return v
