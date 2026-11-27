import numpy as np
import pytest

from turkciv.names import NameIndex, normalize
from turkciv.pipeline.world import classify_terrain
from turkciv.sources.terrain_tiles import decode_terrarium, lonlat_to_tile
from turkciv.sources.eurostat import series_by_geo
from turkciv.sources.wikidata import parse_point


@pytest.mark.parametrize("raw, expected", [
    ("İzmir", "izmir"), ("Izmir", "izmir"), ("Izmir Province", "izmir"), ("Hakkâri", "hakkari"),
    ("Şanlıurfa", "sanliurfa"), ("Kırşehir ili", "kirsehir"), ("Kilis", "kilis"), ("Muğla", "mugla"),
])
def test_normalize(raw, expected):
    assert normalize(raw) == expected


def test_name_index_with_aliases():
    idx = NameIndex({"03": "Afyonkarahisar", "34": "İstanbul"}, {"afyon": "03"})
    assert idx.lookup("Istanbul") == "34"
    assert idx.lookup("Afyon") == "03"
    assert idx.lookup("Ankara") is None
    assert idx.plates == {"03", "34"}



def test_parse_point():
    assert parse_point("Point(40.501666666 38.886111111)") == pytest.approx((40.501666666, 38.886111111))
    assert parse_point("garbage") is None


def test_decode_terrarium():
    rgb = np.array([[[128, 0, 0], [127, 255, 128], [131, 232, 0]]], dtype=np.uint8)
    assert decode_terrarium(rgb).tolist() == [[0.0, -0.5, 1000.0]]


def test_lonlat_to_tile():
    x, y = lonlat_to_tile(0.0, 0.0, 1)
    assert (x, y) == pytest.approx((1.0, 1.0))


def test_classify_terrain_first_matching_rule_wins():
    classes = [
        {"key": "mountain", "relief_min": 260, "alt": {"elev_max_min": 2400, "relief_min": 180}},
        {"key": "hills", "relief_min": 110},
        {"key": "plateau", "elev_min": 900},
        {"key": "plain"},
    ]
    mean = np.array([1500, 2000, 300, 1100, 200])
    relief = np.array([300, 200, 150, 50, 20])
    emax = np.array([2000, 2600, 600, 1300, 250])
    assert classify_terrain(classes, mean, relief, emax).tolist() == [0, 0, 1, 2, 3]


def test_eurostat_series_by_geo():
    js = {
        "id": ["freq", "unit", "geo", "time"], "size": [1, 1, 2, 3],
        "dimension": {
            "geo": {"category": {"index": {"TR100": 0, "TR510": 1}}},
            "time": {"category": {"index": {"2022": 0, "2023": 1, "2024": 2}}},
        },
        "value": {"0": 1.0, "1": 2.0, "2": 3.0, "3": 10.0, "5": 30.0},
    }
    assert series_by_geo(js) == {"TR100": {2022: 1.0, 2023: 2.0, 2024: 3.0}, "TR510": {2022: 10.0, 2024: 30.0}}


def test_eurostat_series_rejects_multi_valued_dims():
    js = {"id": ["unit", "geo", "time"], "size": [2, 1, 1],
          "dimension": {"geo": {"category": {"index": {"TR": 0}}}, "time": {"category": {"index": {"2024": 0}}}},
          "value": {}}
    with pytest.raises(ValueError):
        series_by_geo(js)


def test_timeseries_json_aligns_years_and_provinces():
    from turkciv.pipeline.catalog import timeseries_json

    provinces = [{"plate": "01"}, {"plate": "02"}]
    stats = {
        "population": {"01": {2007: 10.0, 2008: 11.0, 2009: 12.0}, "02": {2008: 5.0, 2009: 6.0}},
        "gdp_try_mn": {"01": {2020: 1.04, 2021: 2.0}, "02": {2020: 3.0, 2021: 4.0}},
        "gdp_eur_mn": {"01": {2021: 1.0}, "02": {2021: 2.0}},
        "gdp_pc_eur": {"01": {2021: 100.0}, "02": {2021: 200.0}},
        "national": {"population": {2008: 16.0, 2009: 18.0}, "gdp_try_mn": {2020: 4.0, 2021: 6.0},
                     "gdp_eur_mn": {2021: 3.0}, "gdp_pc_eur": {2021: 150.0}},
    }
    ts = timeseries_json(provinces, stats)
    assert ts["population"]["years"] == [2008, 2009]  # yalnız tüm illerde olan yıllar
    assert ts["population"]["values"] == [[11, 12], [5, 6]]
    assert ts["gdp_try_mn"]["values"][0] == [1.0, 2.0]
    assert ts["population"]["national"] == [16, 18]
