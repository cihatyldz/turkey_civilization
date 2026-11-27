"""Deprem katmanları: tarihsel deprem enerjisi, diri faya uzaklık, deprem işaretleri ve fay çizgileri."""

from __future__ import annotations

from collections import deque

import numpy as np

from turkciv.pipeline.world import WATER_SEA, Frame


def moment(mag: np.ndarray) -> np.ndarray:
    """Sismik moment (N·m), Hanks–Kanamori: M0 = 10^(1.5·Mw + 9.1)."""
    return 10 ** (1.5 * mag + 9.1)


def energy_mw(frame: Frame, quakes: list[dict], kernel_km: float, chunk: int = 400) -> np.ndarray:
    """Her altıgende, çevresindeki depremlerin Gauss ağırlıklı toplam momentinin Mw eşdeğeri:
    aynı enerjiyi tek başına açığa çıkaracak depremin büyüklüğü."""
    cx, cy = frame.grid.centers()
    total = np.zeros(frame.grid.size)
    qx, qy = frame.to_world(np.array([q["lon"] for q in quakes]), np.array([q["lat"] for q in quakes]))
    m0 = moment(np.array([q["mag"] for q in quakes]))
    for s in range(0, len(quakes), chunk):
        dx = cx[:, None] - qx[None, s:s + chunk]
        dy = cy[:, None] - qy[None, s:s + chunk]
        total += (np.exp(-(dx * dx + dy * dy) / kernel_km ** 2) * m0[None, s:s + chunk]).sum(axis=1)
    with np.errstate(divide="ignore"):
        mw = (np.log10(total) - 9.1) / 1.5
    return np.where(np.isfinite(mw), np.maximum(mw, 0.0), 0.0)


def densify(xy: np.ndarray, step: float) -> np.ndarray:
    """Çizgiyi en fazla `step` aralıklı noktalara böler."""
    pts = [xy[0]]
    for a, b in zip(xy[:-1], xy[1:]):
        n = max(1, int(np.ceil(np.hypot(*(b - a)) / step)))
        pts.extend(a + (b - a) * (k / n) for k in range(1, n + 1))
    return np.array(pts)


def fault_distance(frame: Frame, faults: list[dict], step_km: float = 2.0) -> np.ndarray:
    """En yakın fay altıgenine altıgen adımı × altıgen genişliği (km). Çok kaynaklı genişlik öncelikli arama."""
    grid = frame.grid
    dist = np.full(grid.size, -1, dtype=np.int32)
    queue: deque[int] = deque()
    for f in faults:
        xy = np.column_stack(frame.to_world(*np.array(f["coords"]).T))
        for c in set(grid.cell_at(*densify(xy, step_km).T).tolist()):
            if c >= 0 and dist[c] < 0:
                dist[c] = 0
                queue.append(c)
    while queue:
        i = queue.popleft()
        for n in grid.neighbors(i):
            if n >= 0 and dist[n] < 0:
                dist[n] = dist[i] + 1
                queue.append(n)
    hex_width = np.sqrt(3) * grid.radius
    return np.where(dist >= 0, np.round(dist * hex_width), -1).astype(np.int32)


def simplify(xy: np.ndarray, min_km: float) -> np.ndarray:
    keep = [xy[0]]
    for p in xy[1:-1]:
        if np.hypot(*(p - keep[-1])) >= min_km:
            keep.append(p)
    keep.append(xy[-1])
    return np.array(keep)


def name_events(events: list[dict], names: dict[str, str]) -> None:
    """Yaygın adları ilgili günün en büyük olayına (ya da "tarih@büyüklük" anahtarındaki olaya) yazar."""
    by_date: dict[str, list[dict]] = {}
    for e in events:
        by_date.setdefault(e["date"], []).append(e)
    for key, name in names.items():
        date, _, mag = key.partition("@")
        candidates = by_date.get(date, [])
        if mag:
            candidates = [e for e in candidates if abs(e["mag"] - float(mag)) < 0.05]
        if candidates:
            max(candidates, key=lambda e: e["mag"])["name"] = name


def build_seismic(frame: Frame, cfg: dict, layers: dict, provinces: list[dict], quakes: list[dict],
                  faults: list[dict]) -> dict:
    qcfg = cfg["quakes"]
    owner, water = layers["owner"], layers["water"]
    mw = energy_mw(frame, quakes, qcfg["kernel_km"])
    fdist = fault_distance(frame, faults)
    land = water != WATER_SEA
    layers["quake_mw"] = np.where(land, np.round(mw, 1), 0.0)
    layers["fault_km"] = np.where(land, fdist, -1)

    # Depremleri altıgene ve ile bağla; il istatistikleri
    qx, qy = frame.to_world(np.array([q["lon"] for q in quakes]), np.array([q["lat"] for q in quakes]))
    cells = frame.grid.cell_at(qx, qy)
    for p in provinces:
        p["quakes_m5"] = 0
        p["quake_max"] = None
    events = []
    for q, x, y, c in zip(quakes, qx, qy, cells.tolist()):
        prov = int(owner[c]) if c >= 0 else -1
        if prov >= 0 and q["mag"] >= 5.0:
            p = provinces[prov]
            p["quakes_m5"] += 1
            if p["quake_max"] is None or q["mag"] > p["quake_max"]["mag"]:
                p["quake_max"] = {"mag": q["mag"], "date": q["date"]}
        if q["mag"] >= qcfg["marker_min_mag"]:
            events.append({"date": q["date"], "year": q["year"], "mag": q["mag"], "depth": round(q["depth"] or 0),
                           "x": round(float(x), 1), "y": round(float(y), 1), "cell": int(c), "prov": prov,
                           "place": provinces[prov]["name"] if prov >= 0 else q["place"], "usgs": q["id"]})
    for idx, p in enumerate(provinces):
        land_cells = (owner == idx) & (water == 0)
        p["quake_mw_max"] = round(float(mw[land_cells].max()), 1) if land_cells.any() else None
        p["fault_km_min"] = int(fdist[land_cells].min()) if land_cells.any() else None

    name_events(events, qcfg.get("names") or {})

    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["quakes_m5"])
    for rank, k in enumerate(order, 1):
        provinces[k].setdefault("ranks", {})["quakes_m5"] = rank

    lines = []
    for f in faults:
        xy = simplify(np.column_stack(frame.to_world(*np.array(f["coords"]).T)), qcfg["fault_simplify_km"])
        lines.append({"slip": f["slip"], "rate": f["rate"], "pts": np.round(xy, 1).ravel().tolist()})
    return {
        "version": 1,
        "range": {"start": qcfg["start"], "end": qcfg["end"], "min_mag": qcfg["min_mag"], "marker_min_mag": qcfg["marker_min_mag"]},
        "kernel_km": qcfg["kernel_km"],
        "count": len(quakes),
        "events": events,
        "faults": lines,
    }
