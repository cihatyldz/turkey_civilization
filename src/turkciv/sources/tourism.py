"""Turizm: Kültür ve Turizm Bakanlığı konaklama yıllık bülteni ("İl İlçe" sayfası).

Bakanlıktan işletme ve basit belgeli tesislerde tesise geliş, geceleme, ortalama kalış ve doluluk; yabancı/yerli.
Belediye belgeli tesisler ayrı bir bültendedir, buraya dahil değildir.
"""

from __future__ import annotations

import openpyxl

from turkciv.http import Fetcher
from turkciv.names import NameIndex

SOURCE_ID = "ktb_konaklama"
# sütunlar: 0 il, 1 ilçe, 2-4 geliş (yabancı, yerli, toplam), 5-7 geceleme, 8-10 ortalama kalış, 11-13 doluluk (%)
ARR_F, ARR_T, NIGHT_F, NIGHT_T, OCC_T = 2, 4, 5, 7, 13


def parse(path, index: NameIndex) -> dict[str, dict]:
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["İl İlçe"]
    rows = list(ws.iter_rows(values_only=True))
    head = next(i for i, r in enumerate(rows) if r and str(r[0] or "").strip().upper() == "İLLER")
    out: dict[str, dict] = {}
    totals: dict[str, tuple] = {}
    grand, prov, unknown = None, None, []
    for r in rows[head + 2:]:
        if not r or (r[0] is None and r[1] is None):
            continue
        if r[0] and str(r[0]).strip().upper() == "GENEL TOPLAM":
            grand = r
            continue
        if r[0]:
            prov = index.lookup(str(r[0]))
            if prov is None:
                unknown.append(str(r[0]))
                continue
        if prov is None:
            continue
        if str(r[1] or "").strip().lower() == "toplam":
            totals[prov] = r
            continue
        acc = out.setdefault(prov, {"arrivals": 0, "arrivals_foreign": 0, "nights": 0, "nights_foreign": 0, "occupancy": None})
        acc["arrivals"] += r[ARR_T] or 0
        acc["arrivals_foreign"] += r[ARR_F] or 0
        acc["nights"] += r[NIGHT_T] or 0
        acc["nights_foreign"] += r[NIGHT_F] or 0
        acc["occupancy"] = r[OCC_T]  # tek ilçeli illerde ilin doluluğu; diğerlerinde Toplam satırından
    if unknown:
        raise ValueError(f"KTB: illerle eşleşmeyen satırlar: {unknown}")
    if len(out) != 81 or grand is None:
        raise ValueError(f"KTB: 81 il ve GENEL TOPLAM bekleniyordu ({len(out)} il)")
    for plate, t in totals.items():
        if abs(out[plate]["nights"] - t[NIGHT_T]) > 1 or abs(out[plate]["arrivals"] - t[ARR_T]) > 1:
            raise ValueError(f"KTB: {plate} ilçe toplamı Toplam satırıyla uyuşmuyor")
        out[plate]["occupancy"] = t[OCC_T]
    for key, col in (("nights", NIGHT_T), ("arrivals", ARR_T)):
        if abs(sum(v[key] for v in out.values()) - grand[col]) > 1:
            raise ValueError(f"KTB: il toplamı ({key}) GENEL TOPLAM ile uyuşmuyor")
    return out


def load(fetcher: Fetcher, catalog: dict, index: NameIndex) -> tuple[int, dict[str, dict]]:
    src = catalog[SOURCE_ID]
    path = fetcher.get(SOURCE_ID, src["url"], f"konaklama_{src['year']}.xlsx")
    return src["year"], parse(path, index)
