"""Simge katmanları (markers.json): noktaları altıgene ve ile bağlar, katman sözlüklerini kurar.

Nokta: {n: ad, x, y (dünya km), p: il indeksi, pn: il adı, v: önem/değer, d: ayrıntı, u: bağlantı, e?: emoji}
Çizgi katmanı: {kind: "line", lines: [[x0, y0, x1, y1, …], …]}
"""

from __future__ import annotations

import numpy as np

from turkciv.pipeline.world import Frame


class Placer:
    def __init__(self, frame: Frame, owner: np.ndarray, provinces: list[dict]):
        self.frame, self.owner, self.provinces = frame, owner, provinces

    def place(self, lon: float, lat: float, inside_only: bool = True) -> tuple[float, float, int] | None:
        x, y = (float(v) for v in self.frame.to_world(lon, lat))
        cell = int(self.frame.grid.cell_at(np.array([x]), np.array([y]))[0])
        if cell < 0:
            return None
        prov = int(self.owner[cell])
        if prov < 0:  # kıyı/sınır: komşu altıgenlerden birinin ili
            prov = next((int(self.owner[n]) for n in self.frame.grid.neighbors(cell) if n >= 0 and self.owner[n] >= 0), -1)
        if prov < 0 and inside_only:
            return None
        return round(x, 1), round(y, 1), prov


def point_layer(placer: Placer, *, id: str, name: str, emoji: str, color: str, group_name: str, description: str,
                source: str, records: list[dict], value=lambda r: 0, detail=lambda r: "", url=lambda r: None,
                item_emoji=None, sum_label: str | None = None, inside_only: bool = True) -> dict:
    items = []
    for r in records:
        pos = placer.place(r["lon"], r["lat"], inside_only)
        if pos is None:
            continue
        x, y, p = pos
        it = {"n": r["name"], "x": x, "y": y, "p": p, "pn": placer.provinces[p]["name"] if p >= 0 else None,
              "v": value(r), "d": detail(r)}
        if url(r):
            it["u"] = url(r)
        if item_emoji:
            it["e"] = item_emoji(r)
        items.append(it)
    items.sort(key=lambda it: -(it["v"] or 0))
    layer = {"id": id, "kind": "point", "name": name, "emoji": emoji, "color": color, "group_name": group_name,
             "description": description, "source": source, "items": items}
    if sum_label:
        layer["sum_label"] = sum_label
    return layer


def add_counts(provinces: list[dict], layer: dict, field: str, total_field: str | None = None) -> None:
    """İl başına katmandaki nokta sayısını (ve isteğe bağlı v toplamını) il alanı olarak yazar."""
    counts = [0] * len(provinces)
    sums = [0.0] * len(provinces)
    for it in layer["items"]:
        if it["p"] >= 0:
            counts[it["p"]] += 1
            sums[it["p"]] += it["v"] or 0
    for p, c, s in zip(provinces, counts, sums):
        p[field] = c
        if total_field:
            p[total_field] = round(s, 1)
    for key in [field] + ([total_field] if total_field else []):
        order = sorted(range(len(provinces)), key=lambda k: -provinces[k][key])
        for rank, k in enumerate(order, 1):
            provinces[k].setdefault("ranks", {})[key] = rank
