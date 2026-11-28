"""Turizm (Kültür ve Turizm Bakanlığı): il geceleme, geliş, yabancı payı ve doluluk."""

from __future__ import annotations

from turkciv.names import NameIndex
from turkciv.sources import tourism


def add_tourism(settings, fetcher, provinces: list[dict], index: NameIndex) -> dict:
    year, data = tourism.load(fetcher, settings.sources, index)
    for p in provinces:
        t = data[p["plate"]]
        p["tourism_year"] = year
        p["tourism_nights"] = int(t["nights"])
        p["tourism_arrivals"] = int(t["arrivals"])
        p["tourism_foreign_share"] = round(t["nights_foreign"] / t["nights"], 4) if t["nights"] else None
        p["tourism_occupancy"] = round(t["occupancy"] / 100, 4) if t["occupancy"] is not None else None
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["tourism_nights"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["tourism_nights"] = rank
    nights = sum(t["nights"] for t in data.values())
    return {"year": year, "nights": nights, "foreign": sum(t["nights_foreign"] for t in data.values()) / nights}
