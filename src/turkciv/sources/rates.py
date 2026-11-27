"""Döviz kurları ve altın fiyatı: yıllık ortalamalar (TL karşılığı).

- TCMB EVDS (EVDS3): ABD doları ve euro döviz alış kuru, külçe altın satış fiyatı (TL/gram). API anahtarı gerekir
  (ücretsiz üyelik, evds3.tcmb.gov.tr → profil → API anahtarı); .env'de TURKCIV_EVDS_KEY (ya da EVDS).
  Anahtar HTTP başlığında gider; URL'de ve kaynak künyesinde yer almaz.
- ECB euro referans kurları (anahtarsız yedek): EUR/TRY ve EUR/USD'den dolar ve euro; altın yok.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from statistics import mean

from turkciv.http import Fetcher

EVDS_ID = "tcmb_evds"
ECB_ID = "ecb_rates"
EVDS_SERIES = {"usd_try": "TP.DK.USD.A.YTL", "eur_try": "TP.DK.EUR.A.YTL", "gold_try_gram": "TP.MK.KUL.YTL"}


def load_evds(fetcher: Fetcher, catalog: dict, key: str, start: int, end: int) -> dict[str, dict[int, float]]:
    codes = list(EVDS_SERIES.values())
    url = (catalog[EVDS_ID]["endpoint"] + "series=" + "-".join(codes)
           + f"&startDate=01-01-{start}&endDate=31-12-{end}&type=json"
           + "&aggregationTypes=" + "-".join(["avg"] * len(codes)) + "&frequency=8")  # 8 = yıllık
    path = fetcher.get(EVDS_ID, url, f"annual_{start}_{end}.json", headers={"key": key},
                       note={"series": codes, "aggregation": "yıllık ortalama"})
    items = json.loads(path.read_text(encoding="utf-8")).get("items", [])
    out: dict[str, dict[int, float]] = {k: {} for k in EVDS_SERIES}
    for item in items:
        year = int(str(item["Tarih"])[:4])
        for name, code in EVDS_SERIES.items():
            v = item.get(code.replace(".", "_"))
            if v not in (None, "", "null"):
                out[name][year] = float(v)
    if not out["usd_try"]:
        raise RuntimeError("EVDS: kur serisi boş geldi (anahtar ya da seri kodu geçersiz olabilir)")
    return out


def load_ecb(fetcher: Fetcher, catalog: dict, start: int, end: int) -> dict[str, dict[int, float]]:
    path = fetcher.get(ECB_ID, catalog[ECB_ID]["url"], "eurofxref-hist.zip")
    with zipfile.ZipFile(path) as z:
        text = z.read(z.namelist()[0]).decode("utf-8")
    by_year: dict[int, dict[str, list[float]]] = {}
    for row in csv.DictReader(io.StringIO(text)):
        year = int(row["Date"][:4])
        if not start <= year <= end:
            continue
        try:
            eur_try, eur_usd = float(row["TRY"]), float(row["USD"])
        except (KeyError, ValueError):
            continue
        acc = by_year.setdefault(year, {"eur_try": [], "usd_try": []})
        acc["eur_try"].append(eur_try)
        acc["usd_try"].append(eur_try / eur_usd)
    return {
        "usd_try": {y: mean(v["usd_try"]) for y, v in by_year.items()},
        "eur_try": {y: mean(v["eur_try"]) for y, v in by_year.items()},
        "gold_try_gram": {},
    }


def load_rates(fetcher: Fetcher, catalog: dict, evds_key: str | None, start: int, end: int, log=print) -> dict:
    if evds_key:
        series, source = load_evds(fetcher, catalog, evds_key, start, end), EVDS_ID
    else:
        log("  EVDS anahtarı yok (.env: TURKCIV_EVDS_KEY): kurlar ECB'den, altın serisi atlanıyor")
        series, source = load_ecb(fetcher, catalog, start, end), ECB_ID
    years = list(range(start, end + 1))
    return {
        "source": source,
        "years": years,
        **{k: [round(series[k][y], 4) if y in series[k] else None for y in years] for k in EVDS_SERIES},
    }
