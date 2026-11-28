"""İl ihracatı (TİM): il alanları, sıralar ve yıllık değişim."""

from __future__ import annotations

from turkciv.names import NameIndex
from turkciv.sources import trade


def add_exports(settings, fetcher, provinces: list[dict], index: NameIndex, fx: dict) -> dict:
    cfg = settings.config["trade"]
    years = list(range(cfg["first_year"], cfg["last_year"] + 1))
    data = trade.load(fetcher, settings.sources, index, years)
    usd_try = dict(zip(fx["years"], fx["usd_try"]))
    last, prev = years[-1], years[-2] if len(years) > 1 else None
    missing = [y for y in years if not usd_try.get(y)]
    if missing:
        raise ValueError(f"İhracat: {missing} için dolar kuru yok (kur yılları {fx['years'][0]}–{fx['years'][-1]})")
    for p in provinces:
        usd = data[last]["provinces"][p["plate"]]
        p["exports_usd_mn"] = round(usd, 1)
        p["exports_try_mn"] = round(usd * usd_try[last], 1)  # para birimi seçicisi TL'den çevirir
        p["exports_year"] = last
        p["exports_share"] = round(usd / data[last]["total"], 4)
        if prev and data[prev]["provinces"].get(p["plate"]):
            p["exports_change"] = round(usd / data[prev]["provinces"][p["plate"]] - 1, 4)
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["exports_usd_mn"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["exports_try_mn"] = rank
    # zaman makinesi: TL serisi (arayüz her yılı o yılın kuruyla seçilen para birimine çevirir)
    series = {"years": years,
              "values": [[round(data[y]["provinces"][p["plate"]] * usd_try[y], 1) for y in years] for p in provinces],
              "national": [round(data[y]["total"] * usd_try[y], 1) for y in years]}
    return {"year": last, "total_usd_mn": round(data[last]["total"], 1),
            "change": round(data[last]["total"] / data[prev]["total"] - 1, 4) if prev else None,
            "timeseries": {"exports_try_mn": series}}
