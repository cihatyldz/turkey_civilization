"""Orman yangını katmanları: büyük yangın simgeleri, altıgen başına yanan alan, il yıllık serileri."""

from __future__ import annotations

import numpy as np

from turkciv.names import NameIndex
from turkciv.pipeline.markers import Placer, point_layer
from turkciv.sources import fires as fires_src


def fire_layers(frame, settings, fetcher, layers: dict, provinces: list[dict], index: NameIndex) -> tuple[list[dict], dict]:
    cfg, catalog = settings.config, settings.sources
    fc = cfg["fires"]
    by_year = fires_src.load_all(fetcher, catalog, cfg["map"]["bbox"], fc["first_year"], fc["last_year"], fc.get("season_year"))
    placer = Placer(frame, layers["owner"], provinces)
    plate_index = {p["plate"]: i for i, p in enumerate(provinces)}
    years = sorted(by_year)
    burned = np.zeros(frame.grid.size)
    series = [[0.0] * len(years) for _ in provinces]
    big = []
    for k, y in enumerate(years):
        for f in by_year[y]:
            plate = index.lookup(f["province"])
            pos = placer.place(f["lon"], f["lat"], inside_only=False)
            prov = plate_index.get(plate, pos[2] if pos else -1)
            if prov is None or prov < 0:
                continue
            series[prov][k] += f["area_ha"]
            if pos:
                cell = int(frame.grid.cell_at(np.array([pos[0]]), np.array([pos[1]]))[0])
                if cell >= 0:
                    burned[cell] += f["area_ha"]
            if f["area_ha"] >= fc["marker_min_ha"]:
                big.append({**f, "name": f"{provinces[prov]['name']} yangını", "year": y})
    # il alanları
    hist = [y for y in years if y != fc.get("season_year")]
    for i, p in enumerate(provinces):
        s = dict(zip(years, series[i]))
        p["burned_ha"] = round(sum(s[y] for y in hist))
        p["burned_years"] = f"{hist[0]}–{hist[-1]}"
        worst = max(hist, key=lambda y: s[y])
        p["burned_worst_year"] = worst if s[worst] > 0 else None
        mine = [b for b in big if b["name"].startswith(p["name"] + " ") and b["year"] in hist]  # toplamla aynı dönem
        if mine:
            top = max(mine, key=lambda b: b["area_ha"])
            p["largest_fire"] = {"date": top["date"], "ha": round(top["area_ha"])}
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["burned_ha"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["burned_ha"] = rank
    layers["burned_ha"] = np.round(burned).astype(np.int32)

    fmt_ha = lambda v: f"{v:,.0f} ha".replace(",", ".")  # noqa: E731
    marker = point_layer(
        placer, id="fires", name="Büyük yangınlar", emoji="🔥", color="#ff7a45", group_name="Afet",
        description=f"Copernicus EFFIS yanan alan haritalaması, {years[0]}–{years[-1]}, {fc['marker_min_ha']} ha üstü yangınlar (orman, maki, tarım/mera).",
        source=fires_src.SOURCE_ID, records=big, value=lambda r: round(r["area_ha"]), inside_only=False,
        detail=lambda r: f"{r['date']} · {fmt_ha(r['area_ha'])}" + (f" · orman %{r['forest_pct']:.0f}" if r["forest_pct"] >= 1 else "")
                         + (f", maki/çalı %{r['maquis_pct']:.0f}" if r["maquis_pct"] >= 1 else "")
                         + (f", tarım %{r['agri_pct']:.0f}" if r["agri_pct"] >= 1 else ""))
    nat = [round(sum(series[i][k] for i in range(len(provinces)))) for k in range(len(years))]
    ts = {"burned_ha": {"years": years, "values": [[round(v) for v in row] for row in series], "national": nat,
                        "note": f"{fc.get('season_year')} yılı içinde bulunulan sezonun (henüz tamamlanmamış) verisidir." if fc.get("season_year") else ""}}
    return [marker], ts
