"""Orman yangınları: Copernicus EFFIS yanan alan poligonları (MODIS/Sentinel), yıllık WFS katmanları.

Poligonlar EFFIS'in yaklaşık 30 ha üstü yangın haritalamasıdır; küçük yangınlar yer almayabilir.
"""

from __future__ import annotations

import json

import numpy as np

from turkciv.http import Fetcher

SOURCE_ID = "effis"


def load_year(fetcher: Fetcher, catalog: dict, bbox: list[float], layer: str, filename: str) -> list[dict]:
    lon0, lat0, lon1, lat1 = bbox
    params = {"service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": layer,
              "outputFormat": "application/json; subtype=geojson",
              "bbox": f"{lat0},{lon0},{lat1},{lon1},urn:ogc:def:crs:EPSG::4326"}
    path = fetcher.get(SOURCE_ID, catalog[SOURCE_ID]["endpoint"], filename, params=params)
    out = []
    for f in json.loads(path.read_text(encoding="utf-8")).get("features", []):
        p = f["properties"]
        if p.get("COUNTRY") != "TR" or not f.get("geometry"):
            continue
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        pts = np.asarray([c for poly in polys for c in poly[0]], dtype=float)
        lc = {k: float(p.get(k) or 0) for k in ("BROADLEA", "CONIFER", "MIXED", "SCLEROPH", "TRANSIT", "AGRIAREAS")}
        out.append({"date": (p.get("FIREDATE") or "")[:10], "province": p.get("PROVINCE") or "",
                    "area_ha": float(p.get("AREA_HA") or 0), "lon": float(pts[:, 0].mean()), "lat": float(pts[:, 1].mean()),
                    "forest_pct": lc["BROADLEA"] + lc["CONIFER"] + lc["MIXED"], "conifer_pct": lc["CONIFER"],
                    "maquis_pct": lc["SCLEROPH"] + lc["TRANSIT"], "agri_pct": lc["AGRIAREAS"], "id": p.get("id")})
    return out


def load_all(fetcher: Fetcher, catalog: dict, bbox: list[float], first: int, last: int, season_year: int | None) -> dict[int, list[dict]]:
    """{yıl: yangınlar}: arşiv yılları (modis.ba.poly.YYYY) ve içinde bulunulan sezon (modis.ba.poly.season)."""
    out = {y: load_year(fetcher, catalog, bbox, f"ms:modis.ba.poly.{y}", f"effis_{y}.json") for y in range(first, last + 1)}
    if season_year:
        out[season_year] = load_year(fetcher, catalog, bbox, "ms:modis.ba.poly.season", f"effis_season_{season_year}.json")
    return out
