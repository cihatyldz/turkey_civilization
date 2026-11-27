import numpy as np
import pytest

from turkciv.geo.polygon import geometry_rings, points_in_rings
from turkciv.geo.projection import EARTH_RADIUS_KM, LambertConformalConic, ring_area_km2


@pytest.fixture
def lcc():
    return LambertConformalConic(lat0=39.0, lon0=35.0, lat1=37.0, lat2=41.0)


def test_lcc_origin_and_axes(lcc):
    x, y = lcc.forward(35.0, 39.0)
    assert float(x) == pytest.approx(0, abs=1e-9) and float(y) == pytest.approx(0, abs=1e-9)
    xe, _ = lcc.forward(36.0, 39.0)
    _, yn = lcc.forward(35.0, 40.0)
    assert float(xe) > 0      # doğu sağda
    assert float(yn) < 0      # kuzey yukarıda (ekran y'si aşağı)


def test_lcc_roundtrip(lcc):
    lon = np.array([26.0, 35.0, 44.5, 30.2])
    lat = np.array([36.0, 39.0, 42.0, 40.9])
    back_lon, back_lat = lcc.inverse(*lcc.forward(lon, lat))
    assert np.allclose(back_lon, lon) and np.allclose(back_lat, lat)


def test_lcc_scale_on_standard_parallel(lcc):
    # standart paralelde 1° boylam = R·cos(φ)·π/180 km
    x0, _ = lcc.forward(35.0, 37.0)
    x1, _ = lcc.forward(35.1, 37.0)
    expected = EARTH_RADIUS_KM * np.cos(np.radians(37.0)) * np.radians(0.1)
    assert float(x1 - x0) == pytest.approx(expected, rel=1e-4)


def test_spherical_area_of_one_degree_cell():
    ring = np.array([[35, 39], [36, 39], [36, 40], [35, 40], [35, 39]], dtype=float)
    expected = EARTH_RADIUS_KM ** 2 * np.radians(1) * (np.sin(np.radians(40)) - np.sin(np.radians(39)))
    assert ring_area_km2(ring) == pytest.approx(expected, rel=1e-9)


def test_points_in_polygon_with_hole():
    geom = {"type": "Polygon", "coordinates": [
        [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]],
        [[4, 4], [6, 4], [6, 6], [4, 6], [4, 4]],
    ]}
    rings = geometry_rings(geom)
    px = np.array([1.0, 5.0, 11.0, 9.9])
    py = np.array([1.0, 5.0, 5.0, 9.9])
    assert points_in_rings(px, py, rings).tolist() == [True, False, False, True]


def test_multipolygon_rings():
    geom = {"type": "MultiPolygon", "coordinates": [
        [[[0, 0], [1, 0], [1, 1], [0, 0]]],
        [[[5, 5], [6, 5], [6, 6], [5, 5]]],
    ]}
    rings = geometry_rings(geom)
    assert len(rings) == 2
    assert points_in_rings(np.array([0.7, 5.7, 3.0]), np.array([0.3, 5.3, 3.0]), rings).tolist() == [True, True, False]
