"""Ulaşım simge katmanları (yollar, demiryolu, feribot, havalimanları, limanlar) ve sürüş süresi matrisi."""

from __future__ import annotations

import numpy as np

from turkciv.pipeline.markers import Placer, add_counts, point_layer
from turkciv.pipeline.seismic import simplify
from turkciv.sources import transport

GROUP = "Ulaşım"


def line_layer(frame, owner, *, id, name, emoji, color, width, lines, description, source, dash=None,
               keep_outside=False, simplify_km=2.0) -> dict:
    """Lon/lat çizgilerini dünya km'sine çevirir; yurt dışındaki parçaları (Türkiye altıgenine değmeyen) atar."""
    out = []
    for ln in lines:
        xy = np.column_stack(frame.to_world(*np.array(ln).T))
        if not keep_outside:
            cells = frame.grid.cell_at(xy[:, 0], xy[:, 1])
            if not np.any((cells >= 0) & (owner[np.maximum(cells, 0)] >= 0)):
                continue
        xy = simplify(xy, simplify_km) if len(xy) > 2 else xy
        out.append(np.round(xy, 1).ravel().tolist())
    layer = {"id": id, "kind": "line", "name": name, "emoji": emoji, "color": color, "width": width, "group_name": GROUP,
             "description": description, "source": source, "lines": out}
    if dash:
        layer["dash"] = dash
    return layer


def transport_layers(frame, settings, fetcher, layers: dict, provinces: list[dict]) -> tuple[list[dict], dict]:
    cfg, catalog = settings.config, settings.sources
    bbox = cfg["map"]["bbox"]
    owner = layers["owner"]
    placer = Placer(frame, owner, provinces)

    roads = transport.load_roads(fetcher, catalog, bbox)
    rail = transport.load_rail(fetcher, catalog, bbox)
    ports = transport.load_ports(fetcher, catalog, bbox)
    airports = transport.load_airports(fetcher, catalog)
    dhmi = transport.load_dhmi(fetcher, catalog)

    # DHMİ adı → IATA (config) → OurAirports koordinatı
    iata_of = cfg["transport"]["dhmi_iata"]
    missing = [n for n in dhmi["rows"] if n not in iata_of and not n.isupper()]
    if missing:
        raise ValueError(f"DHMİ: IATA eşlemesi olmayan havalimanları: {missing} (config/settings.yaml transport.dhmi_iata)")
    recs = []
    for name, (dom, intl, total) in dhmi["rows"].items():
        code = iata_of.get(name)
        if not code or total <= 0 or code not in airports:
            continue
        a = airports[code]
        recs.append({"name": f"{name} ({code})", "lon": a["lon"], "lat": a["lat"], "total": total, "dom": dom, "intl": intl})

    fmt = lambda v: f"{v / 1e6:.1f}".replace(".", ",") + " mn" if v >= 1e6 else f"{v / 1e3:.0f} bin"  # noqa: E731
    out = [
        line_layer(frame, owner, id="motorway", name="Otoyollar", emoji="🛣️", color="#f0c060", width=2.2,
                   lines=roads["motorway"], source=transport.NE_ID,
                   description="Otoyol ve ekspres yollar (Natural Earth 1:10m; yeni açılan otoyollar eksik olabilir)."),
        line_layer(frame, owner, id="roads", name="Ana yollar", emoji="🛤️", color="#d9cfb8", width=1.1,
                   lines=roads["road"], source=transport.NE_ID, description="Ana ve tali karayolları (Natural Earth 1:10m)."),
        line_layer(frame, owner, id="rail", name="Demiryolları", emoji="🚆", color="#c9c3e6", width=1.5, dash=[5, 3],
                   lines=rail, source=transport.NE_ID,
                   description="Demiryolu hatları (Natural Earth 1:10m; YHT ayrımı yok, yeni hatlar eksik olabilir)."),
        line_layer(frame, owner, id="ferry", name="Feribot hatları", emoji="⛴️", color="#7fc4e8", width=1.4, dash=[3, 4],
                   lines=roads["ferry"], source=transport.NE_ID, keep_outside=True,
                   description="Feribot hatları (Natural Earth 1:10m)."),
        point_layer(placer, id="airports", name="Havalimanları", emoji="✈️", color="#9fd3ff", group_name=GROUP,
                    description=f"DHMİ yolcu istatistikleri ({dhmi['period']}, kesin olmayan); konumlar OurAirports.",
                    source=transport.DHMI_ID, records=recs, value=lambda r: r["total"], sum_label="yolcu",
                    detail=lambda r: f"{dhmi['period']}: {fmt(r['total'])} yolcu (iç {fmt(r['dom'])} · dış {fmt(r['intl'])})"),
        point_layer(placer, id="ports", name="Limanlar", emoji="⚓", color="#7fc4e8", group_name=GROUP,
                    description="Limanlar (Natural Earth 1:10m).", source=transport.NE_ID, records=ports,
                    value=lambda r: 10 - (r["rank"] or 10), detail=lambda r: "Liman"),
    ]
    by_id = {m["id"]: m for m in out}
    add_counts(provinces, by_id["airports"], "airports", "airport_passengers")
    for p in provinces:
        p["airport_period"] = dhmi["period"]

    # Sürüş süresi matrisi (il sırası provinces.json)
    drive = transport.load_osrm(fetcher, catalog, [(p["capital"]["lon"], p["capital"]["lat"]) for p in provinces])
    ankara = next(i for i, p in enumerate(provinces) if p["plate"] == "06")
    for i, p in enumerate(provinces):
        p["drive_ankara_min"] = drive["minutes"][ankara][i]
        reach = [m for j, m in enumerate(drive["minutes"][i]) if j != i and m is not None]
        p["drive_mean_min"] = round(sum(reach) / len(reach))
    for key in ("drive_ankara_min", "drive_mean_min", "airport_passengers"):
        order = sorted(range(len(provinces)), key=lambda k: -(provinces[k][key] or 0))
        for rank, k in enumerate(order, 1):
            provinces[k]["ranks"][key] = rank
    return out, {"version": 1, "source": transport.OSRM_ID, **drive}
