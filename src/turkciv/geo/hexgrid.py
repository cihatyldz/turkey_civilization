"""Sivri tepeli altıgen ızgara, "odd-r" ofset düzeni (tek satırlar yarım altıgen sağa kayık).

Hücre indeksi = satır * cols + sütun. Hücre (0, 0)'ın merkezi (√3·R/2, R): ızgaranın sol üst köşesi (0, 0).
Komşu sırası [D, GD, GB, B, KB, KD] = [E, SE, SW, W, NW, NE]; app/js/hex.js ile aynı olmalı.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

SQRT3 = math.sqrt(3.0)

# (dcol, drow), çift ve tek satırlar için
NEIGHBORS_EVEN = ((1, 0), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1))
NEIGHBORS_ODD = ((1, 0), (1, 1), (0, 1), (-1, 0), (0, -1), (1, -1))


@dataclass(frozen=True)
class HexGrid:
    radius: float
    cols: int
    rows: int

    @classmethod
    def covering(cls, width: float, height: float, radius: float) -> "HexGrid":
        cols = math.ceil(width / (SQRT3 * radius)) + 1
        rows = math.ceil(height / (1.5 * radius)) + 1
        return cls(radius, cols, rows)

    @property
    def size(self) -> int:
        return self.cols * self.rows

    @property
    def width(self) -> float:
        return SQRT3 * self.radius * (self.cols + 0.5)

    @property
    def height(self) -> float:
        return 1.5 * self.radius * (self.rows - 1) + 2 * self.radius

    def centers(self, idx=None):
        idx = np.arange(self.size) if idx is None else np.asarray(idx)
        row, col = np.divmod(idx, self.cols)
        x = SQRT3 * self.radius * (col + 0.5 * (row & 1)) + SQRT3 * self.radius / 2
        y = 1.5 * self.radius * row + self.radius
        return x, y

    def cell_at(self, x, y) -> np.ndarray:
        """Noktaların düştüğü hücre indeksleri; ızgara dışı için -1."""
        px = np.asarray(x, dtype=np.float64) - SQRT3 * self.radius / 2
        py = np.asarray(y, dtype=np.float64) - self.radius
        q = (SQRT3 / 3 * px - py / 3) / self.radius
        r = (2 / 3 * py) / self.radius
        # küp koordinatlarında yuvarlama
        cx, cz = q, r
        cy = -cx - cz
        rx, ry, rz = np.round(cx), np.round(cy), np.round(cz)
        dx, dy, dz = np.abs(rx - cx), np.abs(ry - cy), np.abs(rz - cz)
        fix_x = (dx > dy) & (dx > dz)
        fix_z = ~fix_x & (dz >= dy)
        rx = np.where(fix_x, -ry - rz, rx)
        rz = np.where(fix_z, -rx - ry, rz)
        row = rz.astype(np.int64)
        col = rx.astype(np.int64) + (row - (row & 1)) // 2
        ok = (row >= 0) & (row < self.rows) & (col >= 0) & (col < self.cols)
        return np.where(ok, row * self.cols + col, -1)

    def neighbors(self, idx: int) -> list[int]:
        row, col = divmod(int(idx), self.cols)
        out = []
        for dc, dr in (NEIGHBORS_ODD if row & 1 else NEIGHBORS_EVEN):
            r, c = row + dr, col + dc
            out.append(r * self.cols + c if 0 <= r < self.rows and 0 <= c < self.cols else -1)
        return out

    def to_json(self) -> dict:
        return {"orientation": "pointy", "offset": "odd-r", "radius": self.radius,
                "cols": self.cols, "rows": self.rows,
                "width": round(self.width, 3), "height": round(self.height, 3)}
