"""Wikidata SPARQL: query/ klasöründeki sorguları çalıştırır."""

from __future__ import annotations

import json
import re
from pathlib import Path

from turkciv.http import Fetcher

SOURCE_ID = "wikidata_provinces"
_POINT = re.compile(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)")


def run_query(fetcher: Fetcher, source_id: str, endpoint: str, query_path: Path) -> list[dict]:
    query = query_path.read_text(encoding="utf-8")
    path = fetcher.get(source_id, endpoint, query_path.stem + ".json",
                       params={"query": query, "format": "json"},
                       headers={"Accept": "application/sparql-results+json"},
                       note={"query": query_path.name})
    bindings = json.loads(path.read_text(encoding="utf-8"))["results"]["bindings"]
    return [{k: v["value"] for k, v in b.items()} for b in bindings]


def parse_point(wkt: str) -> tuple[float, float] | None:
    m = _POINT.fullmatch(wkt.strip())
    return (float(m.group(1)), float(m.group(2))) if m else None


def load_capitals(fetcher: Fetcher, catalog: dict, root: Path) -> dict[str, dict]:
    """Plaka kodu → {name, lon, lat, qid} (il merkezi)."""
    src = catalog[SOURCE_ID]
    rows = run_query(fetcher, SOURCE_ID, src["endpoint"], root / src["query"])
    out: dict[str, dict] = {}
    # Önce P36 (?capital) kayıtları, sonra yalnız P1376 (?capital2) olanlar.
    for suffix in ("", "2"):
        for r in rows:
            iso = r.get("iso", "")
            if not re.fullmatch(r"TR-\d\d", iso) or iso[3:] in out or f"coord{suffix}" not in r:
                continue
            pt = parse_point(r[f"coord{suffix}"])
            if pt is None:
                continue
            out[iso[3:]] = {"name": r.get(f"capital{suffix}Label", ""), "lon": pt[0], "lat": pt[1],
                            "qid": r[f"capital{suffix}"].rsplit("/", 1)[-1]}
    return out
