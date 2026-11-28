"""Sağlık yıllığı tablo satırlarının ayrıştırılması (örnek sayfa metniyle, ağsız)."""

import pytest

from turkciv.names import NameIndex
from turkciv.sources.health import TABLES, number, parse_rows

def fake(k):  # gerçek il adları gibi yalnız harf: "İl ab"
    return "İl " + chr(97 + k // 26) + chr(97 + k % 26)


NAMES = {"01": "Adana", "06": "Ankara", **{f"{k:02d}": fake(k) for k in range(2, 82) if k != 6}}
TITLE, COLS = TABLES["infra"]


def page(rows):
    return "\n".join([f"{TITLE} İllere Göre Bazı Sağlık Göstergeleri, 2024", "İl Adı Hastane Sayısı Yatak Sayısı"] + rows)


def test_number_reads_turkish_format():
    assert number("1.234,5") == 1234.5 and number("24.909") == 24909


def test_parse_rows_across_pages_with_national_row():
    rows = [f"{fake(k)} 1 10 1,0 5 1 50,0 0,1 1 2.000" for k in range(2, 82) if k != 6]
    p1 = page(["Adana 32 7.203 31,6 4.642 1.551 82,1 6,8 782 2.916"] + rows[:40])
    p2 = page(["Ankara 85 24.909 42,5 15.422 4.137 74,2 7,1 1.877 3.124"] + rows[40:] + ["Türkiye 1.562 268.359 31,3 183.033 49.010 83,4 5,7 28.845 2.970"])
    out, nat = parse_rows([p1, "ilgisiz sayfa", p2], TITLE, COLS, NameIndex(NAMES))
    assert len(out) == 81 and out["06"]["beds"] == 24909 and out["01"]["beds_per_10k"] == 31.6 and nat["hospitals"] == 1562


def test_parse_rows_rejects_unknown_province():
    with pytest.raises(ValueError, match="eşleşmeyen"):
        parse_rows([page(["Atlantis 1 10 1,0 5 1 50,0 0,1 1 2.000"])], TITLE, COLS, NameIndex(NAMES))
