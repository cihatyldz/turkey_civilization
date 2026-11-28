"""Enerji, maden ve teknoloji: OpenStreetMap (Overpass) santralleri ve teknoparkları, USGS MRDS maden yatakları."""

from __future__ import annotations

import csv
import io
import json
import math
import re
import zipfile

from turkciv.http import Fetcher
from turkciv.sources.wikidata import parse_point, run_query

OSM_ID = "osm_overpass"
MRDS_ID = "usgs_mrds"

PLANTS_QUERY = """[out:json][timeout:240];
area["ISO3166-1"="TR"][admin_level=2]->.a;
nwr["power"="plant"](area.a);
out center tags;"""

TECH_QUERY = """[out:json][timeout:180];
area["ISO3166-1"="TR"][admin_level=2]->.a;
nwr["name"~"Teknopark|Teknokent|Teknoloji Geliştirme Bölgesi|Technopark|Teknoloji Geliştirme Merkezi",i](area.a);
out center tags;"""

SOURCE_TR = {"hydro": ("💧", "Hidroelektrik"), "wind": ("🌬️", "Rüzgâr"), "solar": ("☀️", "Güneş"), "gas": ("🔥", "Doğalgaz"),
             "coal": ("🏭", "Kömür"), "lignite": ("🏭", "Linyit"), "geothermal": ("♨️", "Jeotermal"), "nuclear": ("⚛️", "Nükleer"),
             "biomass": ("🌿", "Biyokütle"), "biogas": ("🌿", "Biyogaz"), "waste": ("♻️", "Atık"), "oil": ("🛢️", "Petrol"),
             "asphaltite": ("🏭", "Asfaltit")}
COMMODITY_TR = {"Chromium": "Krom", "Boron-Borates": "Bor", "Copper": "Bakır", "Aluminum": "Boksit (alüminyum)",
                "Antimony": "Antimon", "Iron": "Demir", "Phosphorus-Phosphates": "Fosfat", "Mercury": "Cıva", "Zinc": "Çinko",
                "Manganese": "Manganez", "Magnesite": "Manyezit", "Gold": "Altın", "Lead": "Kurşun", "Tungsten": "Tungsten",
                "Silver": "Gümüş", "Coal": "Kömür", "Uranium": "Uranyum", "Nickel": "Nikel", "Barium-Barite": "Barit",
                "Fluorine-Fluorite": "Florit", "Sulfur": "Kükürt", "Molybdenum": "Molibden", "Salt": "Tuz", "Perlite": "Perlit",
                "Emery": "Zımpara taşı", "Talc-Soapstone": "Talk", "Asbestos": "Asbest", "Feldspar": "Feldspat",
                "Cadmium": "Kadmiyum", "Cobalt": "Kobalt", "Ferrochrome": "Ferrokrom", "REE": "Nadir toprak elementleri",
                "Silica": "Silis", "Sodium": "Sodyum tuzları", "Sulfur-Pyrite": "Pirit"}
COMMODITY_SKIP = {"Contained or Metal"}  # MRDS'te maden adı değil, alan etiketi
EXCLUDE_TECH = re.compile(r"Koleji|Otopark|Eczane|Konteyner|inşaat|Ofis|Lisesi|Okulu|Cafe|Kafe|Durak|Kapı", re.I)


def overpass(fetcher: Fetcher, catalog: dict, query: str, filename: str) -> list[dict]:
    path = fetcher.get(OSM_ID, catalog[OSM_ID]["endpoint"], filename, params={"data": query})
    return json.loads(path.read_text(encoding="utf-8"))["elements"]


def _center(e: dict) -> tuple[float, float] | None:
    if "lat" in e:
        return e["lon"], e["lat"]
    c = e.get("center")
    return (c["lon"], c["lat"]) if c else None


def parse_mw(text: str | None) -> float | None:
    """'1.440 MW', '4800 MW', '2.4 GW', '500 kW', 'yes' → MW."""
    v = (text or "").strip().lower().replace(" ", "")
    m = re.match(r"([\d.,]+)(gw|mw|kw|w)?", v)
    if not m:
        return None
    num = m.group(1)
    if num.count(".") > 1 or ("," in num and "." in num):
        num = num.replace(".", "").replace(",", ".")
    else:
        num = num.replace(",", ".")
    try:
        x = float(num)
    except ValueError:
        return None
    return x * {"gw": 1000, "mw": 1, "kw": 0.001, "w": 1e-6}[m.group(2) or "mw"]


def load_plants(fetcher: Fetcher, catalog: dict) -> list[dict]:
    out = []
    for e in overpass(fetcher, catalog, PLANTS_QUERY, "power_plants.json"):
        pos = _center(e)
        t = e.get("tags", {})
        if not pos:
            continue
        src = (t.get("plant:source") or t.get("plant:method") or "").split(";")[0].strip().lower()
        emoji, kind = SOURCE_TR.get(src, ("⚡", "Santral"))
        out.append({"name": t.get("name") or f"{kind} santrali", "lon": pos[0], "lat": pos[1],
                    "mw": parse_mw(t.get("plant:output:electricity")), "source": src or "unknown", "emoji": emoji, "kind": kind,
                    "osm": f"https://www.openstreetmap.org/{e['type']}/{e['id']}"})
    return out


def load_tech_parks(fetcher: Fetcher, catalog: dict, merge_km: float = 3.0) -> list[dict]:
    """Teknopark/teknokent kayıtları; ilgisizler (kolej, otopark…) atılır, yakın binalar tek parka birleştirilir."""
    cands = []
    for e in overpass(fetcher, catalog, TECH_QUERY, "tech_parks.json"):
        pos, name = _center(e), e.get("tags", {}).get("name", "")
        if pos and name and not EXCLUDE_TECH.search(name):
            cands.append({"name": name, "lon": pos[0], "lat": pos[1], "parts": 1})
    # adı daha bilgilendirici olanı (uzun) temsilci seç
    cands.sort(key=lambda c: -len(c["name"]))
    merged: list[dict] = []
    for c in cands:
        for m in merged:
            dx = (c["lon"] - m["lon"]) * 111.3 * math.cos(math.radians(m["lat"]))
            dy = (c["lat"] - m["lat"]) * 111.3
            if math.hypot(dx, dy) <= merge_km:
                m["parts"] += 1
                break
        else:
            merged.append(dict(c))
    return merged


def load_mines(fetcher: Fetcher, catalog: dict) -> list[dict]:
    path = fetcher.get(MRDS_ID, catalog[MRDS_ID]["url"], "mrds-csv.zip")
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        text = z.read(name).decode("latin-1")
    out, unknown = [], set()
    for r in csv.DictReader(io.StringIO(text)):
        if r.get("country") != "Turkey" or not r.get("latitude"):
            continue
        commods = [c.strip() for c in (r.get("commod1") or "").split(",") if c.strip() and c.strip() not in COMMODITY_SKIP]
        if not commods:
            continue
        unknown |= {c for c in commods if c not in COMMODITY_TR}
        tr = [COMMODITY_TR.get(c, c) for c in commods]
        out.append({"name": r["site_name"].strip() or tr[0], "lon": float(r["longitude"]), "lat": float(r["latitude"]),
                    "commodities": tr, "status": r.get("dev_stat") or "", "url": r.get("url") or None})
    if unknown:
        raise ValueError(f"MRDS: Türkçesi olmayan maden adları, COMMODITY_TR'ye ekleyin: {sorted(unknown)}")
    return out


DAMS_ID = "wikidata_dams"
RIVER = re.compile(r"Nehri|Irmağı|ırmak|Çayı|Deresi|Fırat|Dicle|Suyu", re.I)  # P706 bazen bölge adı verir


def load_dams(fetcher: Fetcher, catalog: dict, root) -> list[dict]:
    src = catalog[DAMS_ID]
    out = []
    for r in run_query(fetcher, DAMS_ID, src["endpoint"], root / src["query"]):
        pt = parse_point(r.get("coord", ""))
        name = r.get("itemLabel", "")
        if pt is None or not name or re.fullmatch(r"Q\d+", name):
            continue
        river = r.get("riverName", "")
        out.append({"name": name, "lon": pt[0], "lat": pt[1], "mw": float(r["power"]) if r.get("power") else None,
                    "year": (r.get("inception") or "")[:4].lstrip("+") or None, "river": river if RIVER.search(river) else None,
                    "url": r["item"]})
    return out
