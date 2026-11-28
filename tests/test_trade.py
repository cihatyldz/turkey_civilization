"""TİM il ihracatı tablosunun ayrıştırılması (sahte Excel dosyasıyla, ağsız)."""

import openpyxl
import pytest

from turkciv.names import NameIndex
from turkciv.sources.trade import parse

NAMES = {f"{k:02d}": f"İl{k}" for k in range(1, 82)}


def _sheet(tmp_path, rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["", "31.12.2025 İHRACAT PERFORMANSI (1000 $)"])
    ws.append(["ILLER", "OCAK", "ŞUBAT", "KÜMÜLATİF"])
    for r in rows:
        ws.append(r)
    path = tmp_path / "t.xlsx"
    wb.save(path)
    return path


def test_parse_reads_cumulative_in_million_dollars(tmp_path):
    rows = [[f"İL{k}", 1, 1, 2000.0] for k in range(1, 82)] + [["TOPLAM", 0, 0, 2000.0 * 81]]
    out, total = parse(_sheet(tmp_path, rows), NameIndex(NAMES))
    assert out["01"] == 2.0 and len(out) == 81 and total == pytest.approx(162.0)


def test_parse_rejects_unknown_rows_and_bad_totals(tmp_path):
    rows = [[f"İL{k}", 1, 1, 2000.0] for k in range(1, 82)]
    with pytest.raises(ValueError, match="eşleşmeyen"):
        parse(_sheet(tmp_path, rows + [["SERBEST BÖLGE", 0, 0, 5.0], ["TOPLAM", 0, 0, 2000.0 * 81]]), NameIndex(NAMES))
    with pytest.raises(ValueError, match="TOPLAM satırı"):
        parse(_sheet(tmp_path, rows + [["TOPLAM", 0, 0, 1.0]]), NameIndex(NAMES))
