"""İlçeler (geoBoundaries ADM2 + TÜİK ADNKS ilçe nüfusları) ve memleket matrisi (nüfusa kayıtlı il × ikamet ili).

İlçe → il: ilçeye düşen altıgenlerin çoğunluğunun ili (altıgeni olmayan küçük ilçede ağırlık merkezinin altıgeni).
TÜİK adları: merkez ilçeler "İL MERKEZ", aynı adlı ilçeler "İL AD" (ör. "DENİZLİ KALE"); diğerleri düz ad.
"""

from __future__ import annotations

import re
from collections import Counter

import numpy as np

from turkciv.geo.polygon import geometry_rings, points_in_rings
from turkciv.geo.projection import ring_area_km2
from turkciv.names import normalize
from turkciv.pipeline.world import Frame

MERKEZ = re.compile(r"\(?\s*\bmerkez(i)?\b(\s+ilçe)?\s*\)?", re.I)


def _area(geometry: dict) -> float:
    polys = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    return sum(ring_area_km2(np.asarray(p[0], float)) - sum(ring_area_km2(np.asarray(h, float)) for h in p[1:]) for p in polys)


def tr_title(text: str) -> str:
    """Türkçe büyük/küçük harf kurallarıyla başlık biçimi: 'ÇANAKKALE' → 'Çanakkale', 'İĞDIR' → 'İğdır'."""
    def word(w: str) -> str:
        low = w.replace("I", "ı").replace("İ", "i").lower()
        if not low:
            return low
        first = {"i": "İ", "ı": "I"}.get(low[0], low[0].upper())
        return first + low[1:]
    return " ".join(word(w) for w in text.split())


def display_name(tuik_label: str, province_name: str) -> str:
    """TÜİK ilçe etiketinden görünen ad: 'ADIYAMAN MERKEZ' → 'Adıyaman Merkez', 'DENİZLİ KALE' → 'Kale'."""
    name = tr_title(tuik_label)
    prefix = province_name + " "
    if name.startswith(prefix) and not name.endswith(" Merkez"):
        name = name[len(prefix):]
    return name


def match_code(geo_name: str, province_name: str, by_label: dict[str, str], aliases: dict[str, str]) -> str | None:
    """geoBoundaries ilçe adı + il adı → TÜİK ilçe kodu."""
    key = f"{normalize(province_name)}|{normalize(geo_name)}"
    if key in aliases:
        return by_label.get(normalize(aliases[key]))
    base = MERKEZ.sub("", geo_name).strip()
    if MERKEZ.search(geo_name) or not base or normalize(base) == normalize(province_name):
        return by_label.get(normalize(f"{province_name} MERKEZ"))
    return by_label.get(normalize(f"{province_name} {base}")) or by_label.get(normalize(base))


def province_of(rings: list[np.ndarray], province_rings: list[list[np.ndarray]]) -> int:
    """İlçenin ili: poligon içinden örnek noktalar (ağırlık merkezi ile köşelerin orta noktaları) hangi il
    poligonuna düşüyorsa oy verir. Köşeler il sınırına denk gelebildiği için merkeze doğru yarı yol kullanılır."""
    ring = max(rings, key=len)
    c = ring.mean(axis=0)
    step = max(1, len(ring) // 60)
    pts = np.vstack([c, c + 0.5 * (ring[::step] - c)])
    votes = Counter()
    for k, pr in enumerate(province_rings):
        hit = points_in_rings(pts[:, 0], pts[:, 1], pr)
        if hit.any():
            votes[k] = int(hit.sum())
    return votes.most_common(1)[0][0] if votes else -1


def build_districts(frame: Frame, cfg: dict, features: list[dict], tuik: dict, provinces: list[dict], layers: dict,
                    geo: list[dict]) -> tuple[list[dict], dict]:
    cx, cy = frame.grid.centers()
    district = np.full(frame.grid.size, -1, dtype=np.int32)
    by_label = {normalize(d["name"]): code for code, d in tuik["districts"].items()}
    aliases = {k: v for k, v in (cfg.get("district_aliases") or {}).items()}
    province_rings = [g["rings"] for g in geo]  # provinces ile aynı sıra (plaka)
    out, unmatched, used = [], [], set()
    for f in features:
        rings = geometry_rings(f["geometry"])
        if not rings:
            continue
        world_rings = frame.rings_to_world(rings)
        inside = points_in_rings(cx, cy, world_rings) & (district < 0)
        allp = np.concatenate(rings)
        clon, clat = float(allp[:, 0].mean()), float(allp[:, 1].mean())
        x, y = (float(v) for v in frame.to_world(clon, clat))
        prov = province_of(rings, province_rings)
        if prov < 0:
            unmatched.append(f"(il bulunamadı) / {f['properties']['shapeName']}")
            continue
        code = match_code(f["properties"]["shapeName"], provinces[prov]["name"], by_label, aliases)
        if code is None or code in used:
            unmatched.append(f"{provinces[prov]['name']} / {f['properties']['shapeName']}")
            continue
        used.add(code)
        idx = len(out)
        district[inside] = idx
        t = tuik["districts"][code]
        area = _area(f["geometry"])
        name = display_name(t["name"], provinces[prov]["name"])
        out.append({"code": code, "name": name, "prov": prov, "population": t.get("total"), "center_pop": t.get("center"),
                    "rural_pop": t.get("rural"), "area_km2": round(area, 1),
                    "density": round(t["total"] / area, 1) if t.get("total") and area else None,
                    "x": round(x, 1), "y": round(y, 1), "cells": int(inside.sum())})
    if unmatched:
        raise ValueError(f"TÜİK ile eşleşmeyen {len(unmatched)} ilçe: {unmatched[:20]} (config/settings.yaml district_aliases)")
    # Kontrol: ilçe toplamları il nüfusuna eşit olmalı
    mismatched = []
    for i, p in enumerate(provinces):
        s = sum(d["population"] or 0 for d in out if d["prov"] == i)
        if abs(s - p["population"]) > 0.001 * p["population"] and tuik["year"] == p["population_year"]:
            mismatched.append(f"{p['name']}: ilçe toplamı {s:,} ≠ il nüfusu {p['population']:,} "
                              f"[{', '.join(d['name'] for d in out if d['prov'] == i)}]")
        mine = sorted((d for d in out if d["prov"] == i), key=lambda d: -(d["population"] or 0))
        p["districts"] = len(mine)
        p["top_districts"] = [{"name": d["name"], "population": d["population"]} for d in mine[:5]]
    if mismatched:
        raise ValueError("İlçe-il tutarsızlığı: " + " | ".join(mismatched))
    ddens = np.zeros(frame.grid.size, dtype=np.float64)
    for k, d in enumerate(out):
        if d["density"]:
            ddens[district == k] = d["density"]
    return out, {"district": district, "district_density": np.round(ddens).astype(np.int32)}


def origin_json(reg: dict, provinces: list[dict], local_key: str, away_key: str, total_key: str) -> dict:
    """İl × il matrisi: m[a][b] = a kökenli (kayıtlı ya da doğmuş) olup b ilinde yaşayan kişi (il sırası provinces.json).
    local_key: ilde yaşayanların o ilden olan payı; away_key: o ilden olanların başka ilde yaşayan payı."""
    idx = {p["plate"]: i for i, p in enumerate(provinces)}
    n = len(provinces)
    m = [[0] * n for _ in range(n)]
    for (a, b), v in reg["flows"].items():
        m[idx[a]][idx[b]] = v
    for i, p in enumerate(provinces):
        origin = sum(m[i])
        resident = sum(m[j][i] for j in range(n))
        p[local_key] = round(m[i][i] / resident, 3) if resident else None
        p[away_key] = round(1 - m[i][i] / origin, 3) if origin else None
        p[total_key] = origin
    for key in (local_key, away_key):
        order = sorted(range(n), key=lambda k: -(provinces[k][key] or 0))
        for rank, k in enumerate(order, 1):
            provinces[k]["ranks"][key] = rank
    return {"version": 1, "year": reg["year"], "matrix": m}


def registry_json(reg: dict, provinces: list[dict]) -> dict:
    """Memleket matrisi (nüfusa kayıtlı il × ikamet ili)."""
    return origin_json(reg, provinces, "native_share", "diaspora_share", "registered_pop")


def birthplace_json(reg: dict, provinces: list[dict]) -> dict:
    """Doğum yeri matrisi (doğum ili × ikamet ili): ömür boyu iller arası göç."""
    return origin_json(reg, provinces, "born_here_share", "born_away_share", "born_pop")
