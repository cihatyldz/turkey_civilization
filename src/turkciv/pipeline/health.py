"""Sağlık altyapısı (Sağlık Bakanlığı yıllığı): yatak ve hekim yoğunluğu."""

from __future__ import annotations

from turkciv.names import NameIndex
from turkciv.sources import health


def add_health(settings, fetcher, provinces: list[dict], index: NameIndex, stats: dict) -> dict:
    year, data, national = health.load(fetcher, settings.sources, index)
    for p in provinces:
        h = data[p["plate"]]
        pop = stats["population"][p["plate"]].get(year)  # yıllıkla aynı yılın nüfusu
        if not pop:
            raise ValueError(f"Sağlık: {p['name']} için {year} nüfusu yok")
        p.update(health_year=year, hospitals=int(h["hospitals"]), hospital_beds=int(h["beds"]),
                 beds_per_10k=h["beds_per_10k"], icu_beds=int(h["icu_beds"]), physicians=int(h["physicians"]),
                 specialists=int(h["specialists"]), nurses=int(h["nurses"]),
                 physicians_per_100k=round(h["physicians"] / pop * 1e5, 1))
    for key in ("beds_per_10k", "physicians_per_100k"):
        order = sorted(range(len(provinces)), key=lambda k: -provinces[k][key])
        for rank, k in enumerate(order, 1):
            provinces[k]["ranks"][key] = rank
    nat_pop = stats["national"]["population"][year]
    return {"year": year, "beds_per_10k": national["beds_per_10k"],
            "physicians_per_100k": round(national["physicians"] / nat_pop * 1e5, 1)}
