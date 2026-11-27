import numpy as np
import pytest

from turkciv.names import NameIndex, normalize
from turkciv.pipeline.world import classify_terrain
from turkciv.sources.terrain_tiles import decode_terrarium, lonlat_to_tile
from turkciv.sources.wikidata import parse_point
from turkciv.sources.wikipedia import clean_cell, parse_int, parse_wikitables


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


def test_clean_cell():
    assert clean_cell("[[Ankara Province|Ankara]]") == "Ankara"
    assert clean_cell("[[Istanbul]]") == "Istanbul"
    assert clean_cell("{{decrease}} -252,027") == "-252,027"
    assert clean_cell('style="text-align:right" | 1,234') == "1,234"
    assert clean_cell("'''7.248,789'''<ref name=x/>") == "7.248,789"


WIKITEXT = """
{| class="wikitable sortable"
|+ Başlık
!No.
!Province
!Population
|-
|1
|[[Istanbul]]
|15,655,924
|-
|2 || [[Ankara Province|Ankara]] || 5,803,482
|}
"""


def test_parse_wikitables_skips_header_rows():
    tables = parse_wikitables(WIKITEXT)
    assert tables == [[["1", "Istanbul", "15,655,924"], ["2", "Ankara", "5,803,482"]]]


@pytest.mark.parametrize("raw, expected", [("15,655,924", 15655924), ("802.669", 802669), ("-1,137", -1137),
                                           ("", None), ("n/a", None)])
def test_parse_int(raw, expected):
    assert parse_int(raw) == expected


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
