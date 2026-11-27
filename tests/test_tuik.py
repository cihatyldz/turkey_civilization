from turkciv.pipeline.stats import _avg_pop_pc, enrich_tuik
from turkciv.sources.tuik_sdmx import by_province, parse_csv
from turkciv.sources.tuik_stats import museum_totals

CSV = (
    "DATAFLOW,REF_AREA: Reference area,MUZE_TUR: Type of Museums,TIME_PERIOD: Time period,OBS_VALUE\n"
    "TR:DF_X(1.0),TR100: İstanbul,1: Bakanlık,2024,100\n"
    "TR:DF_X(1.0),TR100: İstanbul,2: Özel,2024,50\n"
    "TR:DF_X(1.0),TR510: Ankara,_T: Total,2024,70\n"
    "TR:DF_X(1.0),TR510: Ankara,1: Bakanlık,2024,60\n"
    "TR:DF_X(1.0),TR: Türkiye,_T: Total,2024,\n"
)
NUTS = {"TR100": "34", "TR510": "06"}


def test_parse_csv_splits_codes_and_labels():
    rows = parse_csv(CSV)
    assert rows[0]["REF_AREA"] == "TR100" and rows[0]["REF_AREA__label"] == "İstanbul"
    assert rows[0]["OBS_VALUE"] == 100.0
    assert rows[-1]["OBS_VALUE"] is None


def test_museum_totals_prefers_total_row_else_sums_types():
    out = museum_totals(parse_csv(CSV), NUTS)
    assert out == {"34": {2024: 150.0}, "06": {2024: 70.0}}


def test_by_province_maps_nuts_to_plate():
    rows = parse_csv(CSV)
    out = by_province(rows, "REF_AREA", NUTS, lambda r: r["MUZE_TUR"] == "1")
    assert out == {"34": {2024: 100.0}, "06": {2024: 60.0}}


def test_per_capita_uses_average_population():
    assert _avg_pop_pc({2024: 10.0}, {2023: 90.0, 2024: 110.0}) == {2024: 10.0 * 1e6 / 100.0}
    assert _avg_pop_pc({2024: 10.0}, {2024: 110.0}) == {}


def test_enrich_tuik_converts_to_euro_with_annual_rates():
    stats = {
        "population": {"34": {2023: 90.0, 2024: 110.0}},
        "gdp_try_mn": {"34": {2024: 35.0}},
        "gva": {"agri": {"34": {2024: 1.0}}},
        "museum_visitors": {"34": {2024: 5.0}},
        "national": {"population": {2023: 90.0, 2024: 110.0}, "gdp_try_mn": {2024: 35.0}, "gva": {"agri": {2024: 1.0}}},
    }
    fx = {"years": [2024], "eur_try": [35.0]}
    s = enrich_tuik(stats, fx)
    assert s["gdp_eur_mn"]["34"] == {2024: 1.0}
    assert s["gdp_pc_eur"]["34"][2024] == 35.0 * 1e6 / 100.0 / 35.0
    assert s["gva_agri_try_mn"] is stats["gva"]["agri"]
