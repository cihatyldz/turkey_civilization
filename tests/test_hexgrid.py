import numpy as np
import pytest

from turkciv.geo.hexgrid import SQRT3, HexGrid


@pytest.fixture
def grid():
    return HexGrid(radius=7.0, cols=20, rows=15)


def test_center_maps_back_to_its_cell(grid):
    x, y = grid.centers()
    assert np.array_equal(grid.cell_at(x, y), np.arange(grid.size))


def test_points_near_center_stay_in_cell(grid):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, grid.size, 500)
    x, y = grid.centers(idx)
    # iç çemberin (√3/2·R) içinde kalan rastgele kaydırmalar
    ang = rng.uniform(0, 2 * np.pi, idx.size)
    rad = rng.uniform(0, 0.85 * SQRT3 / 2 * grid.radius, idx.size)
    got = grid.cell_at(x + rad * np.cos(ang), y + rad * np.sin(ang))
    assert np.array_equal(got, idx)


def test_outside_grid_is_minus_one(grid):
    assert grid.cell_at(np.array([-50.0, grid.width + 50]), np.array([5.0, 5.0])).tolist() == [-1, -1]


def test_odd_rows_are_shifted_half_a_hex(grid):
    x0, _ = grid.centers([0])
    x1, _ = grid.centers([grid.cols])  # satır 1, sütun 0
    assert x1[0] - x0[0] == pytest.approx(SQRT3 * grid.radius / 2)


@pytest.mark.parametrize("idx", [0, 21, 47, 150, 299])
def test_neighbors_are_one_hex_width_away_and_symmetric(grid, idx):
    cx, cy = grid.centers([idx])
    for n in grid.neighbors(idx):
        if n < 0:
            continue
        nx, ny = grid.centers([n])
        assert np.hypot(nx - cx, ny - cy)[0] == pytest.approx(SQRT3 * grid.radius)
        assert idx in grid.neighbors(n)


def test_neighbor_order_matches_js_contract(grid):
    # [D, GD, GB, B, KB, KD]: açı sırasıyla 0°, 60°, 120°, 180°, 240°, 300° (y aşağı)
    idx = 5 * grid.cols + 6  # tek satır
    cx, cy = grid.centers([idx])
    angles = []
    for n in grid.neighbors(idx):
        nx, ny = grid.centers([n])
        angles.append(round(float(np.degrees(np.arctan2(ny - cy, nx - cx)[0])) % 360))
    assert angles == [0, 60, 120, 180, 240, 300]


def test_covering_contains_requested_extent():
    g = HexGrid.covering(1000.0, 500.0, 7.0)
    assert g.width >= 1000.0 and g.height >= 500.0
