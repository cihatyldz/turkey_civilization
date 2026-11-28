"""Deprem tehlikesi: 2020 Avrupa Deprem Tehlike Modeli (ESHM20), EFEHR hazard REST API.

PGA (yer ivmesi, g), 475 yıllık ortalama dönüş periyodu = 50 yılda %10 aşılma olasılığı (yıllık 0,002103),
referans kaya zemin. Model Türkiye'yi kapsar; Türkiye'nin resmî haritası AFAD TDTH'dir.
"""

from __future__ import annotations

import json

from turkciv.http import Fetcher

SOURCE_ID = "eshm20"
MODEL_ID = 81
POE_475 = 0.002103


def load(fetcher: Fetcher, catalog: dict, bbox: list[float]) -> list[dict]:
    lon0, lat0, lon1, lat1 = bbox
    params = {"lat_min": lat0, "lon_min": lon0, "lat_max": lat1, "lon_max": lon1, "modelid": MODEL_ID, "imt": "PGA",
              "poe": POE_475, "timespan": 1, "aggregationtype": "ordinal", "aggregationlevel": 0.5}
    path = fetcher.get(SOURCE_ID, catalog[SOURCE_ID]["endpoint"] + "/maps/area", "pga475_area.json", params=params)
    points = json.loads(path.read_text(encoding="utf-8")).get("points", [])
    if len(points) < 1000:
        raise ValueError(f"ESHM20: beklenenden az nokta ({len(points)}); API yanıtı değişmiş olabilir")
    return points
