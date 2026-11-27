import numpy as np
import pytest

from turkciv.geo.hexgrid import HexGrid
from turkciv.geo.projection import LambertConformalConic
from turkciv.pipeline.seismic import densify, energy_mw, fault_distance, moment, name_events
from turkciv.pipeline.world import Frame
from turkciv.sources.seismic import clean_place, first_number, slip_name


@pytest.fixture
def frame():
    proj = LambertConformalConic(lat0=39.0, lon0=35.0, lat1=37.0, lat2=41.0)
    x0, y0 = proj.forward(34.0, 40.0)
    return Frame(proj, float(x0), float(y0), HexGrid(radius=7.0, cols=20, rows=20))


def test_moment_magnitude_relation():
    # bir büyüklük artışı ≈ 31,6 kat moment
    assert moment(np.array([7.0]))[0] / moment(np.array([6.0]))[0] == pytest.approx(10 ** 1.5)


def test_energy_mw_single_quake_recovers_magnitude_at_epicenter(frame):
    x, y = frame.grid.centers([210])
    lon, lat = frame.to_lonlat(x, y)
    mw = energy_mw(frame, [{"lon": float(lon[0]), "lat": float(lat[0]), "mag": 6.5}], kernel_km=30)
    assert mw[210] == pytest.approx(6.5, abs=0.01)
    assert mw[0] < mw[210]  # uzaklaştıkça azalır


def test_fault_distance_bfs(frame):
    g = frame.grid
    x0, y0 = g.centers([5 * g.cols])  # 5. satırın başı
    x1, y1 = g.centers([5 * g.cols + g.cols - 1])
    coords = np.column_stack(frame.to_lonlat(np.array([x0[0], x1[0]]), np.array([y0[0], y1[0]]))).tolist()
    d = fault_distance(frame, [{"coords": coords}])
    assert d[5 * g.cols + 7] == 0
    one_step = round(np.sqrt(3) * g.radius)
    assert d[7 * g.cols + 7] == 2 * one_step  # iki satır aşağı = iki adım


def test_densify_spacing():
    pts = densify(np.array([[0.0, 0.0], [10.0, 0.0]]), 2.0)
    assert len(pts) == 6 and np.allclose(np.diff(pts[:, 0]), 2.0)


def test_name_events_assigns_to_largest_of_day():
    ev = [{"date": "1999-08-17", "mag": 7.6}, {"date": "1999-08-17", "mag": 5.8},
          {"date": "2023-02-06", "mag": 7.8}, {"date": "2023-02-06", "mag": 7.5}, {"date": "2023-02-06", "mag": 6.7}]
    name_events(ev, {"1999-08-17": "Gölcük", "2023-02-06@7.5": "Elbistan", "2023-02-06@7.8": "Pazarcık"})
    assert [e.get("name") for e in ev] == ["Gölcük", None, "Pazarcık", "Elbistan", None]


def test_source_helpers():
    assert clean_place("13 km N of Do?anyol, Turkey") == "13 km N of Turkey"
    assert slip_name("Dextral-Normal") == "sağ yanal-normal"
    assert slip_name(None) == "bilinmiyor"
    assert first_number("(0.2,0.1,0.4)") == 0.2
    assert first_number("(,,)") is None
