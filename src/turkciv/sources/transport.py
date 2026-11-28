"""Ulaşım: Natural Earth yolları, demiryolları ve limanları; OurAirports havalimanları; DHMİ yolcu sayıları;
OSRM ile il merkezleri arası sürüş süreleri."""

from __future__ import annotations

import csv
import html
import io
import json
import re

import openpyxl

from turkciv.http import Fetcher

NE_ID = "natural_earth_transport"
AIRPORTS_ID = "ourairports"
DHMI_ID = "dhmi"
OSRM_ID = "osrm"


def _lines(geom: dict) -> list[list[tuple[float, float]]]:
    if geom["type"] == "LineString":
        return [geom["coordinates"]]
    if geom["type"] == "MultiLineString":
        return geom["coordinates"]
    return []


def _in_bbox(line, bbox) -> bool:
    lon0, lat0, lon1, lat1 = bbox
    return any(lon0 <= c[0] <= lon1 and lat0 <= c[1] <= lat1 for c in line)


def load_roads(fetcher: Fetcher, catalog: dict, bbox: list[float]) -> dict[str, list]:
    """{"motorway": [...], "road": [...], "ferry": [...]} lon/lat çizgileri."""
    path = fetcher.get(NE_ID, catalog[NE_ID]["roads"], "ne_10m_roads.geojson")
    out = {"motorway": [], "road": [], "ferry": []}
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        p = f["properties"]
        kind = "ferry" if "Ferry" in (p.get("type") or "") else "motorway" if p.get("expressway") == 1 else "road"
        if p.get("type") == "Track":
            continue
        for ln in _lines(f["geometry"]):
            if _in_bbox(ln, bbox):
                out[kind].append([(c[0], c[1]) for c in ln])
    return out


def load_rail(fetcher: Fetcher, catalog: dict, bbox: list[float]) -> list:
    path = fetcher.get(NE_ID, catalog[NE_ID]["rail"], "ne_10m_railroads.geojson")
    return [[(c[0], c[1]) for c in ln] for f in json.loads(path.read_text(encoding="utf-8"))["features"]
            for ln in _lines(f["geometry"]) if _in_bbox(ln, bbox)]


def load_ports(fetcher: Fetcher, catalog: dict, bbox: list[float]) -> list[dict]:
    path = fetcher.get(NE_ID, catalog[NE_ID]["ports"], "ne_10m_ports.geojson")
    out = []
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        lon, lat = f["geometry"]["coordinates"][:2]
        if _in_bbox([(lon, lat)], bbox):
            out.append({"name": f["properties"].get("name") or "Liman", "lon": lon, "lat": lat,
                        "rank": f["properties"].get("scalerank", 10)})
    return out


def load_airports(fetcher: Fetcher, catalog: dict) -> dict[str, dict]:
    """IATA → {name, lon, lat, type, scheduled} (Türkiye)."""
    path = fetcher.get(AIRPORTS_ID, catalog[AIRPORTS_ID]["url"], "airports.csv")
    out = {}
    for r in csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))):
        if r["iso_country"] == "TR" and r["iata_code"]:
            out[r["iata_code"]] = {"name": r["name"], "lon": float(r["longitude_deg"]), "lat": float(r["latitude_deg"]),
                                   "type": r["type"], "scheduled": r["scheduled_service"] == "yes"}
    return out


def load_dhmi(fetcher: Fetcher, catalog: dict) -> dict:
    """DHMİ istatistik sayfasındaki en güncel kümülatif yolcu tablosu: {period, rows: {ad: (iç, dış, toplam)}}."""
    page = fetcher.get(DHMI_ID, catalog[DHMI_ID]["page"], "istatistikler.html")
    text = html.unescape(page.read_text(encoding="utf-8", errors="ignore"))
    ids = [int(i) for i in re.findall(r"Lists/Istatislikler/Attachments/(\d+)/TÜMÜ\.xlsx", text)]
    if not ids:
        raise RuntimeError("DHMİ: istatistik dosyası bağlantısı bulunamadı")
    latest = max(ids)
    url = catalog[DHMI_ID]["attachment"].format(id=latest)
    path = fetcher.get(DHMI_ID, url, f"dhmi_{latest}.xlsx")
    ws = openpyxl.load_workbook(path, data_only=True, read_only=True)["YOLCU"]
    rows = list(ws.iter_rows(values_only=True))
    period = re.sub(r"\s+", " ", str(rows[1][4] or rows[1][3] or "")).replace("(Kesin Olmayan)", "").strip()
    data = {}
    for r in rows[3:]:
        name = (r[0] or "").strip() if isinstance(r[0], str) else ""
        if name and all(isinstance(v, (int, float)) for v in r[4:7]):
            data[re.sub(r"\s*\(\*\)", "", name).strip()] = (int(r[4]), int(r[5]), int(r[6]))
    return {"period": period_label(period), "rows": data, "attachment": latest}


MONTHS = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"]
MONTHS_TR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def period_label(raw: str) -> str:
    """'2026 YILI EKİM SONU' → '2026 Ocak–Ekim' (Python'un title() işlevi Türkçe İ'yi bozar, elle çevrilir)."""
    year = re.search(r"(20\d\d)", raw)
    month = next((k for k, m in enumerate(MONTHS) if m in raw.upper()), None)
    if not year or month is None:
        return raw
    return f"{year.group(1)} {MONTHS_TR[0]}–{MONTHS_TR[month]}" if month else f"{year.group(1)} Ocak"


def load_osrm(fetcher: Fetcher, catalog: dict, points: list[tuple[float, float]]) -> dict:
    """İl merkezleri arası sürüş süresi (dk) ve mesafesi (km) matrisi: tek OSRM tablo isteği."""
    coords = ";".join(f"{lon:.5f},{lat:.5f}" for lon, lat in points)
    path = fetcher.get(OSRM_ID, catalog[OSRM_ID]["endpoint"] + coords, "table_81.json",
                       params={"annotations": "duration,distance"})
    j = json.loads(path.read_text(encoding="utf-8"))
    if j.get("code") != "Ok":
        raise RuntimeError(f"OSRM: {j.get('code')}")
    return {"minutes": [[round(v / 60) if v is not None else None for v in row] for row in j["durations"]],
            "km": [[round(v / 1000) if v is not None else None for v in row] for row in j["distances"]]}
