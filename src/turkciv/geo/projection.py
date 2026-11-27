"""Harita projeksiyonu (km cinsinden, y aşağı doğru) ve küresel alan hesabı."""

from __future__ import annotations

import math

import numpy as np

EARTH_RADIUS_KM = 6371.0088  # ortalama yarıçap


class LambertConformalConic:
    """Küresel Lambert konik konform projeksiyon. Çıktı: x doğuya, y GÜNEYE doğru artar (ekran düzeni)."""

    def __init__(self, lat0: float, lon0: float, lat1: float, lat2: float, radius: float = EARTH_RADIUS_KM):
        p0, p1, p2 = (math.radians(v) for v in (lat0, lat1, lat2))
        self.lon0 = math.radians(lon0)
        self.R = radius
        t = lambda p: math.tan(math.pi / 4 + p / 2)  # noqa: E731
        if abs(p1 - p2) < 1e-12:
            self.n = math.sin(p1)
        else:
            self.n = math.log(math.cos(p1) / math.cos(p2)) / math.log(t(p2) / t(p1))
        self.F = math.cos(p1) * t(p1) ** self.n / self.n
        self.rho0 = self.R * self.F / t(p0) ** self.n

    def forward(self, lon, lat):
        lon = np.radians(np.asarray(lon, dtype=np.float64))
        lat = np.radians(np.asarray(lat, dtype=np.float64))
        rho = self.R * self.F / np.tan(np.pi / 4 + lat / 2) ** self.n
        theta = self.n * (lon - self.lon0)
        x = rho * np.sin(theta)
        y = rho * np.cos(theta) - self.rho0  # = -(rho0 - rho cos θ): kuzey yukarıda, y aşağı
        return x, y

    def inverse(self, x, y):
        x = np.asarray(x, dtype=np.float64)
        y = -np.asarray(y, dtype=np.float64)
        dy = self.rho0 - y
        rho = np.sign(self.n) * np.hypot(x, dy)
        theta = np.arctan2(x * np.sign(self.n), dy * np.sign(self.n))
        lat = 2 * np.arctan((self.R * self.F / rho) ** (1 / self.n)) - np.pi / 2
        lon = self.lon0 + theta / self.n
        return np.degrees(lon), np.degrees(lat)


def make_projection(cfg: dict) -> LambertConformalConic:
    if cfg.get("kind", "lcc") != "lcc":
        raise ValueError(f"Desteklenmeyen projeksiyon: {cfg.get('kind')}")
    return LambertConformalConic(cfg["lat0"], cfg["lon0"], cfg["lat1"], cfg["lat2"])


def ring_area_km2(ring: np.ndarray) -> float:
    """lon/lat halkasının küre üzerindeki alanı (Lambert silindirik eşit alan + shoelace)."""
    lon = np.radians(ring[:, 0])
    lat = np.radians(ring[:, 1])
    x = EARTH_RADIUS_KM * lon
    y = EARTH_RADIUS_KM * np.sin(lat)
    return abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))) / 2
