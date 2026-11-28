"""ESHM20 yanıt doğrulaması (sahte indiriciyle, ağsız)."""

import json

import pytest

from turkciv.sources import hazard


class FakeFetcher:
    def __init__(self, tmp_path, points):
        self.path = tmp_path / "area.json"
        self.path.write_text(json.dumps({"points": points}), encoding="utf-8")
        self.params = None

    def get(self, source_id, url, filename, params=None, **_):
        self.params = params
        return self.path


CATALOG = {"eshm20": {"endpoint": "https://example.org/api/v1"}}


def test_load_requests_pga_475_and_returns_points(tmp_path):
    pts = [{"lon": 26 + i * 0.1, "lat": 38.0, "value": 0.2} for i in range(1200)]
    f = FakeFetcher(tmp_path, pts)
    assert len(hazard.load(f, CATALOG, [25.0, 35.0, 45.0, 42.5])) == 1200
    assert f.params["imt"] == "PGA" and f.params["poe"] == hazard.POE_475 and f.params["lat_min"] == 35.0


def test_load_rejects_too_few_points(tmp_path):
    with pytest.raises(ValueError, match="az nokta"):
        hazard.load(FakeFetcher(tmp_path, [{"lon": 30, "lat": 39, "value": 0.1}]), CATALOG, [25, 35, 45, 42.5])
