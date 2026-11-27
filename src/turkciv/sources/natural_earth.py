"""Göller: Natural Earth 1:10m."""

from __future__ import annotations

import json

from turkciv.geo.polygon import geometry_rings, rings_bbox
from turkciv.http import Fetcher

SOURCE_ID = "natural_earth_lakes"


def load_lakes(fetcher: Fetcher, catalog: dict, bbox: list[float], names: dict[str, str] | None = None) -> list[dict]:
    """bbox ile kesişen göller: {name, rings (lon/lat)}. names: NE 'name' → görünen ad düzeltmeleri."""
    names = names or {}
    path = fetcher.get(SOURCE_ID, catalog[SOURCE_ID]["url"], "ne_10m_lakes.geojson")
    lon0, lat0, lon1, lat1 = bbox
    lakes = []
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        rings = geometry_rings(f["geometry"])
        if not rings:
            continue
        x0, y0, x1, y1 = rings_bbox(rings)
        if x1 < lon0 or x0 > lon1 or y1 < lat0 or y0 > lat1:
            continue
        props = f["properties"]
        ne_name = props.get("name") or ""
        lakes.append({"name": names.get(ne_name) or props.get("name_tr") or ne_name, "rings": rings})
    return lakes
