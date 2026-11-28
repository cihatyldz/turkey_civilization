"""KTB konaklama bülteni "İl İlçe" sayfasının ayrıştırılması (sahte Excel dosyasıyla, ağsız)."""

import openpyxl
import pytest

from turkciv.names import NameIndex
from turkciv.sources.tourism import parse

NAMES = {f"{k:02d}": f"İl{k}" for k in range(1, 82)}


def _book(tmp_path, body):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "İl İlçe"
    ws.append(["BAŞLIK"])
    ws.append(["İLLER", "İLÇELER", "TESİSE GELİŞ SAYISI", None, None, "GECELEME"])
    ws.append([None, None, "YABANCI", "YERLI", "TOPLAM"])
    for r in body:
        ws.append(r)
    path = tmp_path / "k.xlsx"
    wb.save(path)
    return path


def row(prov, dist, af, at, nf, nt, occ):
    return [prov, dist, af, at - af, at, nf, nt - nf, nt, 1, 1, 1, 1, 1, occ]


def test_parse_sums_districts_and_uses_total_row_occupancy(tmp_path):
    body = [row("İl1", "A", 10, 100, 20, 200, 40.0), row(None, "B", 0, 50, 0, 100, 30.0), row(None, "Toplam", 10, 150, 20, 300, 35.0)]
    body += [row(f"İl{k}", "Merkez", 0, 10, 0, 10, 20.0) for k in range(2, 82)]  # tek ilçeli iller: Toplam satırı yok
    body += [["GENEL TOPLAM", None, 10, 950, 950, 20, 1100, 1100]]
    out = parse(_book(tmp_path, body), NameIndex(NAMES))
    assert out["01"]["nights"] == 300 and out["01"]["nights_foreign"] == 20 and out["01"]["occupancy"] == 35.0
    assert out["02"]["occupancy"] == 20.0 and len(out) == 81


def test_parse_rejects_mismatched_totals(tmp_path):
    body = [row("İl1", "A", 10, 100, 20, 200, 40.0), row(None, "Toplam", 10, 999, 20, 200, 35.0)]
    body += [row(f"İl{k}", "Merkez", 0, 10, 0, 10, 20.0) for k in range(2, 82)]
    body += [["GENEL TOPLAM", None, 10, 900, 900, 20, 1000, 1000]]
    with pytest.raises(ValueError, match="Toplam satırıyla"):
        parse(_book(tmp_path, body), NameIndex(NAMES))
