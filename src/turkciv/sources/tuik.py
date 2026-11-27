"""TÜİK il istatistikleri (şimdilik Wikipedia tabloları üzerinden; ileride doğrudan TÜİK veri portalı).

Her tablo il adlarıyla gelir; NameIndex ile plaka koduna çevrilir. Eşleşmeyen ad ya da tutmayan toplam derlemeyi durdurur.
"""

from __future__ import annotations

from turkciv.http import Fetcher
from turkciv.names import NameIndex
from turkciv.sources.wikipedia import fetch_wikitext, parse_int, parse_wikitables

POP_ID = "wikipedia_population"
GDP_ID = "wikipedia_gdp"


def _check_total(label: str, values: dict[str, float], expected: float, tolerance: float = 0.01) -> None:
    total = sum(values.values())
    if abs(total - expected) > tolerance * expected:
        raise ValueError(f"{label}: il toplamı {total:,.0f}, beklenen {expected:,.0f}")


def _plate(index: NameIndex, name: str, label: str) -> str:
    plate = index.lookup(name)
    if plate is None:
        raise ValueError(f"{label}: '{name}' hiçbir ille eşleşmedi; config/settings.yaml name_aliases'a ekleyin")
    return plate


def load_population(fetcher: Fetcher, catalog: dict, index: NameIndex) -> dict[str, dict]:
    """Plaka → {population, year, region_en}."""
    src = catalog[POP_ID]
    text, _ = fetch_wikitext(fetcher, POP_ID, src["wiki"]["lang"], src["wiki"]["page"])
    rows = [r for r in parse_wikitables(text)[0] if len(r) >= 5 and parse_int(r[0])]
    out: dict[str, dict] = {}
    for r in rows:
        plate = _plate(index, r[1], "Nüfus")
        out[plate] = {"population": parse_int(r[3]), "year": parse_int(r[4]), "region_en": r[2]}
    if len(out) != 81:
        raise ValueError(f"Nüfus: 81 il bekleniyordu, {len(out)} bulundu")
    _check_total("Nüfus", {k: v["population"] for k, v in out.items()}, src["expected_total"])
    return out


def load_gdp(fetcher: Fetcher, catalog: dict, index: NameIndex) -> dict[str, dict]:
    """Plaka → {gdp_try_mn, gdp_usd_mn (2021), gdp_pc_try, gdp_pc_usd (2024)}."""
    src = catalog[GDP_ID]
    text, _ = fetch_wikitext(fetcher, GDP_ID, src["wiki"]["lang"], src["wiki"]["page"])
    tables = parse_wikitables(text)
    if len(tables) < 2:
        raise ValueError("GSYH: iki tablo bekleniyordu (toplam ve kişi başı)")
    out: dict[str, dict] = {}
    for r in tables[0]:
        if len(r) >= 4 and parse_int(r[0]):
            plate = _plate(index, r[1], "GSYH")
            out.setdefault(plate, {}).update(gdp_try_mn=parse_int(r[2]), gdp_usd_mn=parse_int(r[3]))
    for r in tables[1]:
        if len(r) >= 4 and parse_int(r[0]):
            plate = _plate(index, r[1], "Kişi başı GSYH")
            out.setdefault(plate, {}).update(gdp_pc_try=parse_int(r[2]), gdp_pc_usd=parse_int(r[3]))
    complete = [p for p, v in out.items() if {"gdp_try_mn", "gdp_pc_usd"} <= v.keys()]
    if len(complete) != 81:
        missing = sorted(index.plates - set(complete))
        raise ValueError(f"GSYH: 81 il bekleniyordu, eksik: {missing}")
    _check_total("GSYH", {k: v["gdp_try_mn"] for k, v in out.items()}, src["expected_total_try_mn"])
    return out
