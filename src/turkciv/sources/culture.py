"""Kültür ve tarih noktaları: UNESCO Dünya Mirası listesi ve Wikidata (antik kentler, müzeler, üniversiteler,
tarihî ibadet yerleri). Wikidata kapsamı eksik olabilir (ör. koordinatı olmayan üniversiteler düşer)."""

from __future__ import annotations

import html
import re
from pathlib import Path

from turkciv.http import Fetcher
from turkciv.sources.wikidata import parse_point, run_query

UNESCO_ID = "unesco_whc"
WIKIDATA_ID = "wikidata_culture"

QUERIES = {
    "ancient": "wikidata_ancient_cities.sparql",
    "museums": "wikidata_museums.sparql",
    "universities": "wikidata_universities.sparql",
    "worship": "wikidata_historic_worship.sparql",
}
WORSHIP_TYPES = {"Q32815": ("🕌", "Cami"), "Q16970": ("⛪", "Kilise"), "Q34627": ("🕍", "Sinagog"),
                 "Q2977": ("⛪", "Katedral"), "Q44539": ("⛪", "Manastır")}


def load_unesco(fetcher: Fetcher, catalog: dict) -> list[dict]:
    path = fetcher.get(UNESCO_ID, catalog[UNESCO_ID]["url"], "whc_list.xml")
    text = path.read_text(encoding="utf-8")
    out = []
    for row in re.findall(r"<row>(.*?)</row>", text, re.S):
        if not re.search(r"<iso_code>[^<]*\btr\b", row):
            continue
        tag = lambda t: html.unescape(re.sub(r"<[^>]+>", "", (re.search(fr"<{t}>(.*?)</{t}>", row, re.S) or [None, ""])[1])).strip()  # noqa: E731
        pois = re.findall(r"<poi><latitude>([-\d.]+)</latitude><longitude>([-\d.]+)</longitude><iso2>tr</iso2></poi>", row)
        lat, lon = (float(pois[0][0]), float(pois[0][1])) if pois else (float(tag("latitude") or 0), float(tag("longitude") or 0))
        out.append({"name": tag("site"), "id": tag("id_number"), "lon": lon, "lat": lat, "year": tag("date_inscribed"),
                    "category": tag("category"), "url": tag("http_url")})
    return out


def turkish_unesco_names(fetcher: Fetcher, catalog: dict, root: Path) -> dict[str, str]:
    """UNESCO kimlik numarası → Wikidata Türkçe adı (yalnız ana kayıt; bileşen kimlikleri "1018-001" atlanır)."""
    rows = run_query(fetcher, WIKIDATA_ID, catalog[WIKIDATA_ID]["endpoint"], root / "query" / "wikidata_unesco_names.sparql")
    out = {}
    for r in rows:
        whs, label = r.get("whs", ""), r.get("itemLabel", "")
        if re.fullmatch(r"\d+", whs) and not re.fullmatch(r"Q\d+", label):
            out.setdefault(whs, label)
    return out


def load_wikidata(fetcher: Fetcher, catalog: dict, root: Path) -> dict[str, list[dict]]:
    src = catalog[WIKIDATA_ID]
    out: dict[str, list[dict]] = {}
    for key, fname in QUERIES.items():
        seen = set()
        items = []
        for r in run_query(fetcher, WIKIDATA_ID, src["endpoint"], root / "query" / fname):
            qid = r["item"].rsplit("/", 1)[-1]
            pt = parse_point(r.get("coord", ""))
            label = r.get("itemLabel", qid)
            if pt is None or qid in seen or re.fullmatch(r"Q\d+", label):
                continue  # etiketsiz kayıtlar atlanır
            seen.add(qid)
            item = {"qid": qid, "name": label, "lon": pt[0], "lat": pt[1], "links": int(r.get("links", 0))}
            if key == "worship":
                emoji, kind = WORSHIP_TYPES.get(r.get("type", "").rsplit("/", 1)[-1], ("🕌", "İbadet yeri"))
                item.update(emoji=emoji, kind=kind, year=r.get("inception", "")[:4].lstrip("+"))
            if key == "universities" and not re.search(r"Üniversite|Enstitü|University|Institute", label):
                continue  # kışla, meslek yüksekokulu gibi yanlış sınıflanmış kayıtlar
            items.append(item)
        out[key] = items
    return out
