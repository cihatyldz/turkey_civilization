"""Hava kalitesi istasyonları (EEA): PM10 yıllık ortalamasına göre renklenen simgeler ve il istasyon ortalaması."""

from __future__ import annotations

from collections import defaultdict

import numpy as np

from turkciv.pipeline.markers import Placer, point_layer
from turkciv.sources import air_quality

WHO_PM10 = 15   # µg/m³, DSÖ 2021 yıllık önerisi
EU_PM10 = 40    # µg/m³, AB/Türkiye yıllık sınır değeri
TYPE_TR = {"background": "arka plan", "traffic": "trafik", "industrial": "sanayi"}
AREA_TR = {"urban": "kentsel", "suburban": "banliyö", "rural": "kırsal", "rural-nearcity": "kırsal",
           "rural-regional": "kırsal", "rural-remote": "kırsal"}


def level(pm10: float) -> str:
    return "🟢" if pm10 <= 20 else "🟡" if pm10 <= EU_PM10 else "🟠" if pm10 <= 50 else "🔴"


def air_layer(frame, settings, fetcher, layers: dict, provinces: list[dict], districts: list[dict]) -> tuple[dict, dict]:
    year, stations = air_quality.load(fetcher, settings.sources)
    placer = Placer(frame, layers["owner"], provinces)
    district_of = layers.get("district")
    for s in stations:
        place = None
        pos = placer.place(s["lon"], s["lat"])
        if pos and district_of is not None and districts:
            cell = int(frame.grid.cell_at(np.array([pos[0]]), np.array([pos[1]]))[0])
            if cell >= 0 and district_of[cell] >= 0:
                place = districts[district_of[cell]]["name"]
        if place is None and pos:
            place = provinces[pos[2]]["name"]
        s["name"] = f"{place} hava istasyonu" if place else f"Hava istasyonu {s['code']}"
    fmt = lambda v: f"{v:.0f}".replace(".", ",")  # noqa: E731
    layer = point_layer(
        placer, id="air", name="Hava kalitesi istasyonları", emoji="💨", color="#9fb4c7", group_name="Doğa",
        description=f"Ulusal Hava Kalitesi İzleme Ağı istasyonlarının {year} yıllık PM10 ortalaması (EEA'ya raporlanan veri, "
                    f"yıllık kapsamı %75 üstü). 🟢 ≤20 · 🟡 ≤{EU_PM10} (yıllık sınır değer) · 🟠 ≤50 · 🔴 >50 µg/m³; "
                    f"DSÖ önerisi {WHO_PM10} µg/m³.",
        source=air_quality.SOURCE_ID, records=stations, value=lambda r: round(r["pm10"], 1),
        item_emoji=lambda r: level(r["pm10"]),
        detail=lambda r: " · ".join(x for x in (
            f"PM10 {fmt(r['pm10'])} µg/m³", f"PM2,5 {fmt(r['pm25'])}" if r["pm25"] is not None else None,
            f"NO₂ {fmt(r['no2'])}" if r["no2"] is not None else None,
            f"{TYPE_TR.get(r['type'], r['type'])} / {AREA_TR.get(r['area'], r['area'])}") if x))
    by_prov = defaultdict(list)
    for it in layer["items"]:
        if it["p"] >= 0:
            by_prov[it["p"]].append(it["v"])
    for i, p in enumerate(provinces):
        vals = by_prov.get(i)
        p["air_stations"] = len(vals or [])
        p["air_pm10"] = round(sum(vals) / len(vals), 1) if vals else None
        p["air_year"] = year
    return layer, {"year": year, "stations": len(layer["items"]), "provinces": len(by_prov),
                   "over_limit": sum(1 for it in layer["items"] if it["v"] > EU_PM10)}
