"""EEA istasyon yıllık kayıtlarından son yıl ve kapsam seçimi (ağsız)."""

import pytest

from turkciv.pipeline.air_quality import level
from turkciv.sources.air_quality import records


def rec(code, year, pm10, cov, country="TR", pm25=None):
    return {"Air.Quality.Station.EoI.Code": code, "Countrycode": country, "year": float(year), "PM10": pm10,
            "cov.year.PM10": cov, "PM2.5": pm25, "cov.year.PM2.5": 0.9 if pm25 else None, "NO2": None, "cov.year.NO2": None,
            "Station.Type": "background", "Station.Area": "urban", "Longitude": 32.8, "Latitude": 39.9}


def test_records_keeps_latest_year_with_enough_coverage():
    rows = [rec("A", 2021, 50, 0.9), rec("A", 2022, 60, 0.9, pm25=30), rec("B", 2022, 40, 0.5), rec("C", 2022, 20, 0.8, "GR")]
    year, out = records(rows)
    assert year == 2022 and [s["code"] for s in out] == ["A"] and out[0]["pm25"] == 30


def test_records_fails_without_stations():
    with pytest.raises(ValueError):
        records([rec("A", 2022, 40, 0.3)])


def test_level_thresholds():
    assert [level(v) for v in (15, 35, 45, 90)] == ["🟢", "🟡", "🟠", "🔴"]
