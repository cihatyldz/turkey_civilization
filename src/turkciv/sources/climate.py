"""İklim normalleri (1991–2020): NASA POWER aylık klimatolojisi, il merkezlerinde.

POWER, MERRA-2 yeniden analizine dayanır (~0,5° × 0,625°, ~50 km): değer il merkezinin düştüğü ızgara hücresinin
ortalamasıdır, istasyon ölçümü değildir (dağlık illerde hücre yüksekliği nedeniyle merkezden serin çıkabilir).
MGM'nin resmî normalleri açık bir API ile sunulmadığı, WorldClim yeniden dağıtıma izin vermediği ve ERA5'in
ücretsiz API kotası 81 il × 30 yıl için yetmediği için bu açık kaynak kullanılır.
"""

from __future__ import annotations

import json
import time

from turkciv.http import Fetcher

SOURCE_ID = "nasa_power"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
DAYS = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def load(fetcher: Fetcher, catalog: dict, points: list[tuple[str, float, float]], start: int, end: int) -> dict[str, dict]:
    """points: [(plaka, lat, lon)] → plaka → iklim özeti."""
    src = catalog[SOURCE_ID]
    out = {}
    for plate, lat, lon in points:
        params = {"parameters": "T2M,PRECTOTCORR,FROST_DAYS", "community": "AG", "latitude": f"{lat:.4f}",
                  "longitude": f"{lon:.4f}", "start": start, "end": end, "format": "JSON"}
        cached = (fetcher.cache_dir / SOURCE_ID / f"power_{start}_{end}_{plate}.json").is_file()
        path = fetcher.get(SOURCE_ID, src["endpoint"], f"power_{start}_{end}_{plate}.json", params=params)
        if not cached:
            time.sleep(0.4)  # servise nazik ol
        out[plate] = summarize(json.loads(path.read_text(encoding="utf-8")))
    return out


def summarize(data: dict) -> dict:
    p = data["properties"]["parameter"]
    monthly_t = [round(p["T2M"][m], 1) for m in MONTHS]
    monthly_p = [round(p["PRECTOTCORR"][m] * d) for m, d in zip(MONTHS, DAYS)]  # mm/gün → mm/ay
    return {
        "temp": round(p["T2M"]["ANN"], 1),
        "jan": monthly_t[0], "jul": monthly_t[6],
        "prec": round(p["PRECTOTCORR"]["ANN"] * 365.25),
        "frost_days": round(p["FROST_DAYS"]["ANN"]),
        "monthly_t": monthly_t, "monthly_p": monthly_p,
    }
