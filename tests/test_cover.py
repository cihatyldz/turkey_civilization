import numpy as np

from turkciv.geo.hexgrid import HexGrid
from turkciv.pipeline.cover import crop_to
from turkciv.pipeline.world import WATER_LAND, WATER_SEA, fill_enclaves
from turkciv.sources.worldcover import CoverMosaic, tile_name, tiles_for


def test_tile_name():
    assert tile_name(39, 33) == "N39E033"
    assert tile_name(-3, -60) == "S03W060"


def test_tiles_cover_turkey_envelope():
    tiles = tiles_for([25.3, 34.4, 45.3, 42.6])
    assert len(tiles) == 4 * 8  # enlem karoları 33, 36, 39, 42; boylam 24, 27, …, 45
    assert (33, 24) in tiles and (42, 45) in tiles and (39, 33) in tiles


def test_crop_to_keeps_georeference():
    classes = np.arange(12 * 12, dtype=np.uint8).reshape(12, 12)
    m = CoverMosaic(classes, lat_top=42.0, lon_left=30.0, deg_per_px=0.5)  # 6°×6°
    c = crop_to(m, [31.0, 38.0, 33.0, 41.0])
    assert c.lat_top == 41.0 and c.lon_left == 31.0
    assert c.classes.shape == (6, 4)
    assert c.classes[0, 0] == classes[2, 2]


def test_fill_enclaves_assigns_surrounded_cells_only():
    g = HexGrid(radius=1.0, cols=7, rows=7)
    owner = np.full(g.size, 0, dtype=np.int32)
    water = np.full(g.size, WATER_LAND, dtype=np.int32)
    hole = 3 * 7 + 3
    owner[hole] = -1  # il poligonunun dışında kalmış iç altıgen
    # sol kenar: yabancı ülke şeridi, ona komşu tek bir sahipsiz altıgen
    for r in range(7):
        owner[r * 7] = -1
    filled = fill_enclaves(g, owner, water)
    assert owner[hole] == 0
    assert all(owner[r * 7] == -1 for r in range(7))  # yabancı şerit dokunulmadan kalır
    assert filled == 1


def test_fill_enclaves_ignores_sea():
    g = HexGrid(radius=1.0, cols=5, rows=5)
    owner = np.full(g.size, 1, dtype=np.int32)
    water = np.full(g.size, WATER_LAND, dtype=np.int32)
    sea = 2 * 5 + 2
    owner[sea], water[sea] = -1, WATER_SEA
    fill_enclaves(g, owner, water)
    assert owner[sea] == -1
