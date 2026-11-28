"""İl ihracatı: TİM aylık "iller bazında rakamlar" tabloları (ihracatçı firmanın kanuni merkezine göre, bin $).

Aralık dosyası yılın tamamını içerir (KÜMÜLATİF sütunu). Firma merkezine göre yazıldığı için genel merkezlerin
toplandığı iller (özellikle İstanbul) üretimin yapıldığı yerden büyük görünür.
"""

from __future__ import annotations

import openpyxl

from turkciv.http import Fetcher
from turkciv.names import NameIndex

SOURCE_ID = "tim_exports"


def parse(path, index: NameIndex) -> tuple[dict[str, float], float]:
    """{plaka: ihracat (milyon $)} ve tablonun TOPLAM satırı (milyon $)."""
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if r and str(r[0] or "").strip().upper() == "ILLER")
    col = [str(c or "").strip().upper() for c in rows[head]].index("KÜMÜLATİF")
    out, total, unknown = {}, None, []
    for r in rows[head + 1:]:
        name = str(r[0] or "").strip()
        if not name or r[col] is None:
            continue
        if name.upper() == "TOPLAM":
            total = r[col] / 1000
            continue
        plate = index.lookup(name)
        if plate is None:
            unknown.append(name)
            continue
        out[plate] = out.get(plate, 0.0) + r[col] / 1000
    if unknown:
        raise ValueError(f"TİM: illerle eşleşmeyen satırlar: {unknown}")
    if len(out) != 81 or total is None:
        raise ValueError(f"TİM: 81 il ve TOPLAM satırı bekleniyordu ({len(out)} il, toplam {total})")
    if abs(sum(out.values()) - total) > 0.001 * total:
        raise ValueError(f"TİM: il toplamı {sum(out.values()):,.0f}, TOPLAM satırı {total:,.0f} milyon $")
    return out, total


def load(fetcher: Fetcher, catalog: dict, index: NameIndex, years: list[int]) -> dict[int, dict]:
    """{yıl: {"provinces": {plaka: milyon $}, "total": milyon $}}"""
    pattern = catalog[SOURCE_ID]["url"]
    out = {}
    for y in years:
        path = fetcher.get(SOURCE_ID, pattern.format(year=y), f"{y}-12-iller-bazinda-rakamlar.xlsx")
        provinces, total = parse(path, index)
        out[y] = {"provinces": provinces, "total": total}
    return out
