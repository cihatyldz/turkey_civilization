"""İl sınırları: geoBoundaries gbOpen TUR ADM1."""

from __future__ import annotations

import json

from turkciv.geo.polygon import geometry_rings
from turkciv.http import Fetcher

SOURCE_ID = "geoboundaries_adm1"


def load_provinces(fetcher: Fetcher, catalog: dict) -> list[dict]:
    """81 il: {plate, iso, name, rings (lon/lat)}; plaka koduna göre sıralı."""
    path = fetcher.get(SOURCE_ID, catalog[SOURCE_ID]["url"], "TUR_ADM1_simplified.geojson")
    features = json.loads(path.read_text(encoding="utf-8"))["features"]
    provinces = []
    for f in features:
        props = f["properties"]
        iso = props["shapeISO"]  # "TR-34"
        provinces.append({
            "plate": iso.split("-")[1],
            "iso": iso,
            "name": props["shapeName"],
            "rings": geometry_rings(f["geometry"]),
            "geometry": f["geometry"],
        })
    provinces.sort(key=lambda p: p["plate"])
    if len(provinces) != 81 or len({p["plate"] for p in provinces}) != 81:
        raise ValueError(f"81 il bekleniyordu, {len(provinces)} geldi")
    return provinces


ADM2_ID = "geoboundaries_adm2"


def load_districts(fetcher: Fetcher, catalog: dict) -> list[dict]:
    """973 ilçe sınırı (GeoJSON özellikleri; il bilgisi yok, geometriden bulunur)."""
    path = fetcher.get(ADM2_ID, catalog[ADM2_ID]["url"], "TUR_ADM2_simplified.geojson")
    return json.loads(path.read_text(encoding="utf-8"))["features"]
