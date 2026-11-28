import numpy as np

from turkciv.geo.hexgrid import HexGrid
from turkciv.geo.projection import LambertConformalConic
from turkciv.pipeline.markers import Placer, add_counts, point_layer
from turkciv.pipeline.world import Frame
from turkciv.sources import culture

XML = """<query><row><site>Göreme National Park</site><id_number>357</id_number><date_inscribed>1985</date_inscribed>
<category>Mixed</category><http_url>https://whc.unesco.org/en/list/357</http_url><iso_code>tr</iso_code>
<geolocations><poi><latitude>38.64</latitude><longitude>34.83</longitude><iso2>tr</iso2></poi></geolocations></row>
<row><site>Acropolis</site><id_number>404</id_number><iso_code>gr</iso_code></row></query>"""


class StubFetcher:
    def __init__(self, path):
        self.path = path

    def get(self, *a, **k):
        return self.path


def test_load_unesco_keeps_only_turkey(tmp_path):
    p = tmp_path / "whc.xml"
    p.write_text(XML, encoding="utf-8")
    rows = culture.load_unesco(StubFetcher(p), {"unesco_whc": {"url": "x"}})
    assert rows == [{"name": "Göreme National Park", "id": "357", "lon": 34.83, "lat": 38.64, "year": "1985",
                     "category": "Mixed", "url": "https://whc.unesco.org/en/list/357"}]


def frame_and_owner():
    proj = LambertConformalConic(lat0=39.0, lon0=35.0, lat1=37.0, lat2=41.0)
    x0, y0 = proj.forward(34.0, 40.0)
    frame = Frame(proj, float(x0), float(y0), HexGrid(radius=7.0, cols=20, rows=20))
    owner = np.full(frame.grid.size, -1, dtype=np.int32)
    owner[: frame.grid.size // 2] = 0  # üst yarı il 0
    return frame, owner


def test_placer_and_counts():
    frame, owner = frame_and_owner()
    provinces = [{"name": "A", "ranks": {}}, {"name": "B", "ranks": {}}]
    placer = Placer(frame, owner, provinces)
    x, y = frame.grid.centers([25])
    lon, lat = frame.to_lonlat(x, y)
    xs, ys = frame.grid.centers([frame.grid.size - 5])
    lon2, lat2 = frame.to_lonlat(xs, ys)
    recs = [{"name": "içeride", "lon": float(lon[0]), "lat": float(lat[0]), "v": 5},
            {"name": "dışarıda", "lon": float(lon2[0]), "lat": float(lat2[0]), "v": 9}]
    layer = point_layer(placer, id="t", name="T", emoji="•", color="#fff", group_name="G", description="", source="s",
                        records=recs, value=lambda r: r["v"])
    assert [it["n"] for it in layer["items"]] == ["içeride"]  # il dışındaki nokta düşer
    assert layer["items"][0]["p"] == 0 and layer["items"][0]["pn"] == "A"
    add_counts(provinces, layer, "t_count", "t_sum")
    assert provinces[0]["t_count"] == 1 and provinces[1]["t_count"] == 0
    assert provinces[0]["t_sum"] == 5 and provinces[0]["ranks"]["t_count"] == 1


def test_dhmi_period_label():
    from turkciv.sources.transport import period_label
    assert period_label("2026 YILI EKİM SONU") == "2026 Ocak–Ekim"
    assert period_label("2025 ARALIK SONU") == "2025 Ocak–Aralık"
    assert period_label("2026 YILI OCAK SONU") == "2026 Ocak"


def test_parse_mw_formats():
    from turkciv.sources.industry import parse_mw
    assert parse_mw("4800 MW") == 4800
    assert parse_mw("2.4 GW") == 2400
    assert parse_mw("1.440,5 MW") == 1440.5
    assert parse_mw("500 kW") == 0.5
    assert parse_mw("yes") is None and parse_mw(None) is None


def test_district_names_and_matching():
    from turkciv.pipeline.districts import display_name, match_code, tr_title
    assert tr_title("IĞDIR MERKEZ") == "Iğdır Merkez" and tr_title("İSKİLİP") == "İskilip"
    assert display_name("DENİZLİ KALE", "Denizli") == "Kale"
    assert display_name("ADIYAMAN MERKEZ", "Adıyaman") == "Adıyaman Merkez"
    labels = {"denizli kale": "1", "malatya kale": "2", "adiyaman merkez": "3", "merkezefendi": "4", "abana": "5"}
    assert match_code("Kale", "Denizli", labels, {}) == "1"
    assert match_code("Adıyaman merkez", "Adıyaman", labels, {}) == "3"
    assert match_code("Merkezefendi", "Denizli", labels, {}) == "4"   # 'merkez' sözcüğü ad içinde
    assert match_code("Abana", "Kastamonu", labels, {}) == "5"


def test_origin_json_shares_and_ranks():
    from turkciv.pipeline.districts import origin_json
    provinces = [{"plate": "01", "ranks": {}}, {"plate": "02", "ranks": {}}]
    reg = {"year": 2025, "flows": {("01", "01"): 60, ("01", "02"): 40, ("02", "02"): 90, ("02", "01"): 10}}
    out = origin_json(reg, provinces, "here", "away", "total")
    assert out["matrix"] == [[60, 40], [10, 90]] and out["year"] == 2025
    a, b = provinces
    assert a["away"] == 0.4 and a["here"] == round(60 / 70, 3) and a["total"] == 100
    assert a["ranks"]["away"] == 1 and a["ranks"]["here"] == 1 and b["ranks"]["here"] == 2  # 60/70 > 90/130
