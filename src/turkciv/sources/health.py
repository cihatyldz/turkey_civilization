"""Sağlık altyapısı: Sağlık Bakanlığı Sağlık İstatistikleri Yıllığı (PDF) il tabloları.

Tablo 7.20 (hastane, yatak, 10.000 kişiye yatak, yoğun bakım) ve Tablo 10.12 (hekim ve diğer personel).
Tablolar başlıklarından bulunur; satırlar "İl adı + 9 sayı" biçimindedir (Türkçe sayı: 1.234,5).
"""

from __future__ import annotations

import hashlib
import json
import re

from pypdf import PdfReader

from turkciv.http import Fetcher
from turkciv.names import NameIndex

SOURCE_ID = "saglik_yilligi"
ROW = re.compile(r"^\s*([A-Za-zÇĞİÖŞÜçğıöşüâÂ.\s]+?)\s+((?:[\d.,]+\s+){8}[\d.,]+)\s*$")
TABLES = {
    "infra": ("Tablo 7.20.", ["hospitals", "beds", "beds_per_10k", "beds_qualified", "icu_beds", "qualified_share",
                              "icu_per_10k", "family_units", "pop_per_family_unit"]),
    "staff": ("Tablo 10.12.", ["specialists", "gps", "residents", "physicians", "dentists", "pharmacists", "nurses",
                               "midwives", "other_staff"]),
}
SUMMED = {"infra": ("hospitals", "beds", "icu_beds"), "staff": ("physicians", "nurses")}


def number(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def parse_rows(pages: list[str], title: str, cols: list[str], index: NameIndex) -> tuple[dict[str, dict], dict]:
    out, national, unknown = {}, None, []
    for text in pages:
        lines = text.splitlines()
        if not any(l.strip().startswith(title) for l in lines):
            continue
        for line in lines:
            m = ROW.match(line)
            if not m:
                continue
            name, values = m[1].strip(), [number(v) for v in m[2].split()]
            rec = dict(zip(cols, values))
            if name == "Türkiye":
                national = rec
                continue
            plate = index.lookup(name)
            if plate is None:
                unknown.append(name)
                continue
            out[plate] = rec
    if unknown:
        raise ValueError(f"Sağlık yıllığı {title}: illerle eşleşmeyen satırlar: {unknown}")
    if len(out) != 81 or national is None:
        raise ValueError(f"Sağlık yıllığı {title}: 81 il ve Türkiye satırı bekleniyordu ({len(out)} il)")
    return out, national


def table_pages(path) -> list[str]:
    """Tablo sayfalarının metni; 345 sayfalık PDF'i her derlemede okumamak için PDF'in yanında önbelleğe alınır."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    cache = path.with_suffix(".tables.json")
    if cache.is_file():
        data = json.loads(cache.read_text(encoding="utf-8"))
        if data.get("sha256") == digest:
            return data["pages"]
    titles = [t for t, _ in TABLES.values()]
    pages = [t for t in (p.extract_text() or "" for p in PdfReader(path).pages)
             if any(line.strip().startswith(title) for line in t.splitlines() for title in titles)]
    cache.write_text(json.dumps({"sha256": digest, "pages": pages}, ensure_ascii=False), encoding="utf-8")
    return pages


def load(fetcher: Fetcher, catalog: dict, index: NameIndex) -> tuple[int, dict[str, dict], dict]:
    src = catalog[SOURCE_ID]
    path = fetcher.get(SOURCE_ID, src["url"], f"siy{src['year']}.pdf")
    pages = table_pages(path)
    merged: dict[str, dict] = {}
    national: dict = {}
    for key, (title, cols) in TABLES.items():
        rows, nat = parse_rows(pages, title, cols, index)
        for col in SUMMED[key]:
            total = sum(r[col] for r in rows.values())
            if abs(total - nat[col]) > 0.002 * nat[col]:
                raise ValueError(f"Sağlık yıllığı {title}: il toplamı {col} {total:,.0f}, Türkiye satırı {nat[col]:,.0f}")
        for plate, r in rows.items():
            merged.setdefault(plate, {}).update(r)
        national.update(nat)
    return src["year"], merged, national
