"""Coğrafi işaretler (TÜRKPATENT): il başına tescilli ürün sayısı ve öne çıkan ürünler."""

from __future__ import annotations

from collections import Counter

from turkciv.names import NameIndex
from turkciv.sources import geo_indications as gi

KIND_ORDER = {"Menşe Adı": 0, "Mahreç İşareti": 1, "Geleneksel Ürün Adı": 2}


def add_geo_indications(settings, fetcher, provinces: list[dict], index: NameIndex) -> dict:
    items = gi.load(fetcher, settings.sources)
    plate_index = {p["plate"]: i for i, p in enumerate(provinces)}
    by_prov: list[list[dict]] = [[] for _ in provinces]
    other = Counter()
    for it in items:
        plate = index.lookup(it["place"]) if it["place"] else None
        if plate is None:
            other[it["place"] or "il belirtilmemiş"] += 1
            continue
        by_prov[plate_index[plate]].append(it)
    for p, its in zip(provinces, by_prov):
        p["geo_indications"] = len(its)
        p["geo_origin"] = sum(1 for i in its if i["kind"] == "Menşe Adı")
        # öne çıkanlar: önce menşe adları, sonra en eski tescil
        top = sorted(its, key=lambda i: (KIND_ORDER.get(i["kind"], 9), int(i["reg_no"]) if i["reg_no"].isdigit() else 1e9))[:6]
        p["geo_top"] = [{"name": i["name"], "kind": i["kind"], "category": i["category"]} for i in top]
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["geo_indications"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["geo_indications"] = rank
    return {"total": len(items), "in_provinces": sum(len(x) for x in by_prov), "other": dict(other)}
