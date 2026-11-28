"""Hava kalitesi: Avrupa Çevre Ajansı (EEA) istasyon yıllık ortalamaları (Zenodo, parquet).

Türkiye istasyonları (Ulusal Hava Kalitesi İzleme Ağı) EEA'ya raporlanır. Yıllık ortalama ve yıllık veri kapsamı
(cov.year) vardır; kapsamı düşük (< %75) istasyon-yıllar dışarıda bırakılır.
"""

from __future__ import annotations

import pyarrow.parquet as pq

from turkciv.http import Fetcher

SOURCE_ID = "eea_airquality"
MIN_COVERAGE = 0.75


def records(rows: list[dict], country: str = "TR") -> tuple[int, list[dict]]:
    """En son yılın PM10 kapsamı yeterli istasyonları: (yıl, [{code, lon, lat, pm10, pm25, no2, type, area}])."""
    ok = lambda r, k: r.get(k) is not None and (r.get(f"cov.year.{k}") or 0) >= MIN_COVERAGE  # noqa: E731
    mine = [r for r in rows if r["Countrycode"] == country and ok(r, "PM10")]
    if not mine:
        raise ValueError(f"EEA: {country} için yeterli kapsamlı PM10 istasyonu yok")
    year = int(max(r["year"] for r in mine))
    out = [{"code": r["Air.Quality.Station.EoI.Code"], "lon": r["Longitude"], "lat": r["Latitude"],
            "pm10": r["PM10"], "pm25": r["PM2.5"] if ok(r, "PM2.5") else None, "no2": r["NO2"] if ok(r, "NO2") else None,
            "type": r["Station.Type"], "area": r["Station.Area"]}
           for r in mine if int(r["year"]) == year]
    return year, out


def load(fetcher: Fetcher, catalog: dict) -> tuple[int, list[dict]]:
    path = fetcher.get(SOURCE_ID, catalog[SOURCE_ID]["url"], "annual_stations.parquet")
    return records(pq.read_table(path).to_pylist())
