"""TÜİK il (NUTS 3) istatistikleri, Eurostat API üzerinden (TÜİK'in Eurostat'a ilettiği resmî seriler).

- Nüfus: demo_r_pjanaggr3, 1 Ocak nüfusu. 1 Ocak Y = ADNKS'nin 31 Aralık Y-1 sonucu; burada ADNKS yılıyla saklanır.
- GSYH: nama_10r_3gdp, cari fiyatlarla milyon TL (MIO_NAC), milyon euro (MIO_EUR) ve kişi başı euro (EUR_HAB).

Eurostat yanıtı JSON-stat 2.0 biçimindedir: değerler, boyutların düzleştirilmiş indeksine göre bir sözlükte gelir.
"""

from __future__ import annotations

import json

from turkciv.http import Fetcher
from turkciv.names import NameIndex

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
POP_ID = "eurostat_population"
GDP_ID = "eurostat_gdp"


def fetch(fetcher: Fetcher, source_id: str, dataset: str, params: dict, filename: str) -> dict:
    path = fetcher.get(source_id, API + dataset, filename, params={"format": "JSON", "lang": "EN", **params},
                       note={"dataset": dataset})
    data = json.loads(path.read_text(encoding="utf-8"))
    if "error" in data:
        raise RuntimeError(f"Eurostat {dataset}: {data['error']}")
    return data


def series_by_geo(js: dict) -> dict[str, dict[int, float]]:
    """JSON-stat → {geo: {yıl: değer}}. geo ve time dışındaki boyutların tek değerli olması gerekir."""
    ids, sizes = js["id"], js["size"]
    for dim, size in zip(ids, sizes):
        if dim not in ("geo", "time") and size != 1:
            raise ValueError(f"'{dim}' boyutu tek değerli değil ({size}); sorguyu daraltın")
    geo_index = js["dimension"]["geo"]["category"]["index"]
    time_index = js["dimension"]["time"]["category"]["index"]
    strides = {}
    acc = 1
    for dim, size in reversed(list(zip(ids, sizes))):
        strides[dim] = acc
        acc *= size
    out: dict[str, dict[int, float]] = {}
    for geo, gi in geo_index.items():
        row = {}
        for year, ti in time_index.items():
            v = js["value"].get(str(gi * strides["geo"] + ti * strides["time"]))
            if v is not None:
                row[int(year)] = float(v)
        out[geo] = row
    return out


def geo_labels(js: dict) -> dict[str, str]:
    return js["dimension"]["geo"]["category"]["label"]


def _check(label: str, parts: float, total: float, tolerance: float) -> None:
    if abs(parts - total) > tolerance * total:
        raise ValueError(f"{label}: il toplamı {parts:,.0f}, Türkiye {total:,.0f}")


def load(fetcher: Fetcher, catalog: dict, index: NameIndex, pop_since: int = 2008, gdp_since: int = 2004) -> dict:
    """{nuts3: {plate: kod}, population: {plate: {adnks_yılı: n}}, gdp_*: {plate: {yıl: v}}, national: {...}}."""
    common = {"sex": "T", "age": "TOTAL", "unit": "NR", "sinceTimePeriod": str(pop_since)}
    pop_js = fetch(fetcher, POP_ID, "demo_r_pjanaggr3", {**common, "geoLevel": "nuts3"}, "population_nuts3.json")
    tr_codes = {code: name for code, name in geo_labels(pop_js).items() if code.startswith("TR") and len(code) == 5}
    nuts3: dict[str, str] = {}
    for code, name in tr_codes.items():
        plate = index.lookup(name)
        if plate is None:
            raise ValueError(f"Eurostat: '{name}' ({code}) hiçbir ille eşleşmedi; name_aliases'a ekleyin")
        nuts3[plate] = code
    if len(nuts3) != 81:
        raise ValueError(f"Eurostat: 81 il bekleniyordu, {len(nuts3)} bulundu")
    pop_all = series_by_geo(pop_js)
    pop_tr = series_by_geo(fetch(fetcher, POP_ID, "demo_r_pjanaggr3", {**common, "geo": "TR"}, "population_tr.json"))["TR"]

    geos = [*nuts3.values(), "TR"]
    gdp = {}
    for unit in ("MIO_NAC", "MIO_EUR", "EUR_HAB"):
        js = fetch(fetcher, GDP_ID, "nama_10r_3gdp", {"unit": unit, "geo": geos, "sinceTimePeriod": str(gdp_since)},
                   f"gdp_{unit.lower()}.json")
        gdp[unit] = series_by_geo(js)

    # 1 Ocak Y → ADNKS Y-1
    population = {plate: {y - 1: v for y, v in pop_all[code].items()} for plate, code in nuts3.items()}
    national_pop = {y - 1: v for y, v in pop_tr.items()}
    latest_pop = max(y for y in national_pop if all(y in s for s in population.values()))
    _check(f"Nüfus {latest_pop}", sum(s[latest_pop] for s in population.values()), national_pop[latest_pop], 0.001)

    by_unit = {unit: {plate: gdp[unit].get(code, {}) for plate, code in nuts3.items()} for unit in gdp}
    latest_gdp = max(y for y in gdp["MIO_NAC"]["TR"] if all(y in s for s in by_unit["MIO_NAC"].values()))
    _check(f"GSYH {latest_gdp}", sum(s[latest_gdp] for s in by_unit["MIO_NAC"].values()),
           gdp["MIO_NAC"]["TR"][latest_gdp], 0.01)

    return {
        "nuts3": nuts3,
        "population": population,
        "gdp_try_mn": by_unit["MIO_NAC"],
        "gdp_eur_mn": by_unit["MIO_EUR"],
        "gdp_pc_eur": by_unit["EUR_HAB"],
        "latest_pop": latest_pop,
        "latest_gdp": latest_gdp,
        "national": {
            "population": national_pop,
            "gdp_try_mn": gdp["MIO_NAC"]["TR"],
            "gdp_eur_mn": gdp["MIO_EUR"]["TR"],
            "gdp_pc_eur": gdp["EUR_HAB"]["TR"],
        },
    }
