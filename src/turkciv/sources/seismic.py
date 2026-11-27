"""Depremler ve diri faylar.

- USGS ComCat (FDSN olay servisi): 1900'den beri büyüklüğü eşiği aşan depremler (kamu malı).
- GEM Global Active Faults: diri fay izleri (Türkiye için EMME kataloğu), CC BY-SA 4.0.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone

from turkciv.http import Fetcher

USGS_ID = "usgs_comcat"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
GEM_ID = "gem_faults"

SLIP_TR = {"Dextral": "sağ yanal", "Sinistral": "sol yanal", "Normal": "normal", "Reverse": "ters",
           "Thrust": "bindirme", "Strike-Slip": "doğrultu atımlı"}


def load_quakes(fetcher: Fetcher, catalog: dict, bbox: list[float], cfg: dict) -> list[dict]:
    lon0, lat0, lon1, lat1 = bbox
    params = {"format": "geojson", "starttime": cfg["start"], "endtime": cfg["end"], "minmagnitude": cfg["min_mag"],
              "minlatitude": lat0, "maxlatitude": lat1, "minlongitude": lon0, "maxlongitude": lon1, "orderby": "time-asc"}
    path = fetcher.get(USGS_ID, catalog[USGS_ID]["endpoint"], f"comcat_M{cfg['min_mag']}_{cfg['start']}_{cfg['end']}.json",
                       params=params)
    out = []
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        p, (lon, lat, depth) = f["properties"], f["geometry"]["coordinates"][:3]
        if p.get("mag") is None or p.get("type", "earthquake") != "earthquake":
            continue
        t = EPOCH + timedelta(milliseconds=p["time"])  # fromtimestamp Windows'ta 1970 öncesini kabul etmez
        out.append({"id": f["id"], "mag": float(p["mag"]), "date": t.strftime("%Y-%m-%d"), "year": t.year,
                    "lon": lon, "lat": lat, "depth": depth, "place": clean_place(p.get("place") or "")})
    return out


def clean_place(place: str) -> str:
    """USGS Türkçe harfleri '?' olarak bozabiliyor ("Do?anyol"); bozuk kelimeleri at."""
    words = [w for w in place.split() if "?" not in w]
    return re.sub(r"\s+", " ", " ".join(words)).strip(" ,")


def slip_name(slip: str | None) -> str:
    if not slip:
        return "bilinmiyor"
    return "-".join(SLIP_TR.get(part, part.lower()) for part in slip.split("-"))


def first_number(tuple_text: str | None) -> float | None:
    """GEM alanları '(0.2,0.1,0.4)' biçiminde (en olası, alt, üst); ilk değeri al."""
    m = re.match(r"\(?\s*(-?[\d.]+)", tuple_text or "")
    return float(m.group(1)) if m else None


def load_faults(fetcher: Fetcher, catalog: dict, bbox: list[float]) -> list[dict]:
    path = fetcher.get(GEM_ID, catalog[GEM_ID]["url"], "gem_active_faults_harmonized.geojson")
    lon0, lat0, lon1, lat1 = bbox
    out = []
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        g = f.get("geometry")
        if not g:
            continue
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"] if g["type"] == "MultiLineString" else []
        lines = [ln for ln in lines if any(lon0 <= c[0] <= lon1 and lat0 <= c[1] <= lat1 for c in ln)]
        if not lines:
            continue
        p = f["properties"]
        for ln in lines:
            out.append({"slip": slip_name(p.get("slip_type")), "rate": first_number(p.get("net_slip_rate")),
                        "coords": [(c[0], c[1]) for c in ln]})
    return out
