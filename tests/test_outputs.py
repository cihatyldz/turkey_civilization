"""Derlenmiş app/data çıktılarının tutarlılığı (depoda hazır geldiği için ağ gerektirmez)."""

import json
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "app" / "data"


def load(name):
    path = DATA / f"{name}.json"
    if not path.exists():
        pytest.skip(f"{name}.json yok")
    return json.loads(path.read_text(encoding="utf-8"))


def test_mine_commodities_are_turkish():
    from turkciv.sources.industry import COMMODITY_TR
    turkish = set(COMMODITY_TR.values())
    for p in load("provinces"):
        assert set(p.get("mine_commodities") or []) <= turkish, p["name"]


def test_largest_fire_within_total_period():
    for p in load("provinces"):
        if p.get("largest_fire"):
            first, last = map(int, p["burned_years"].split("–"))
            assert first <= int(p["largest_fire"]["date"][:4]) <= last, p["name"]


def test_district_totals_match_provinces():
    provinces, districts = load("provinces"), load("districts")["districts"]
    sums = [0] * len(provinces)
    for d in districts:
        if d["prov"] >= 0:
            sums[d["prov"]] += d["population"] or 0
    for p, s in zip(provinces, sums):
        assert s == p["population"], (p["name"], s, p["population"])


def test_registry_shares_are_fractions():
    for p in load("provinces"):
        for key in ("diaspora_share", "native_share", "renewable_share"):
            if p.get(key) is not None:
                assert 0 <= p[key] <= 1, (p["name"], key, p[key])


def test_money_lenses_have_time_series():
    # Para birimi çevirisi yalnız zaman serisi olan katmanlarda yapılır (timeline.value); serisiz parasal
    # katman TL değerini $ ya da € etiketiyle gösterirdi.
    lenses, ts = load("lenses")["lenses"], load("timeseries")
    for lens in lenses:
        if lens.get("money"):
            assert lens.get("time") in ts, (lens["id"], lens.get("time"))
