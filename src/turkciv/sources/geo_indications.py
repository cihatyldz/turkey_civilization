"""Coğrafi işaretler: TÜRKPATENT Coğrafi İşaret ve Geleneksel Ürün Adı portalındaki tescilli ürünler.

Liste sayfaları (?page=0, 1, …) sırayla indirilir; her kartta tür (menşe adı / mahreç işareti / geleneksel ürün adı),
ürün adı, il, kategori, tescil numarası ve tarihi bulunur. Koordinat yoktur, ürünler ile bağlanır.
"""

from __future__ import annotations

import html
import re
import time

from turkciv.http import Fetcher

SOURCE_ID = "turkpatent_ci"

CARD = re.compile(
    r'href="/cografi-isaretler/(?P<id>\d+)".*?<span class="rounded-full[^"]*">(?P<kind>[^<]+)</span>.*?'
    r"<h3[^>]*>(?P<name>[^<]+)</h3>\s*<p[^>]*>(?P<place>[^<]+)</p>.*?"
    r"Tescil No</dt><dd[^>]*>(?P<no>[^<]*)</dd>.*?Tescil Tarihi</dt><dd[^>]*>(?P<date>[^<]*)</dd>", re.S)
LAST_PAGE = re.compile(r'href="/cografi-isaretler\?page=(\d+)"')


def parse_page(text: str) -> list[dict]:
    out = []
    for m in CARD.finditer(text):
        place, sep, category = html.unescape(m["place"]).partition(" · ")
        if not sep:  # il yazılmamış kart: satırda yalnız kategori var
            place, category = "", place
        out.append({"id": int(m["id"]), "kind": html.unescape(m["kind"]).strip(), "name": html.unescape(m["name"]).strip(),
                    "place": place.strip(), "category": category.strip(), "reg_no": m["no"].strip(), "date": m["date"].strip()})
    return out


def load(fetcher: Fetcher, catalog: dict, delay: float = 0.5) -> list[dict]:
    url = catalog[SOURCE_ID]["url"]
    items, page, last = [], 0, None
    while last is None or page <= last:
        name = f"page_{page:03d}.html"
        cached = (fetcher.cache_dir / SOURCE_ID / name).is_file()
        text = fetcher.get(SOURCE_ID, url, name, params={"page": page}).read_text(encoding="utf-8")
        if last is None:
            pages = [int(p) for p in LAST_PAGE.findall(text)]
            if not pages:
                raise ValueError("TÜRKPATENT: sayfalama bulunamadı (sayfa yapısı değişmiş olabilir)")
            last = max(pages)
        cards = parse_page(text)
        if not cards:
            raise ValueError(f"TÜRKPATENT: {page}. sayfada ürün kartı yok (sayfa yapısı değişmiş olabilir)")
        items += cards
        page += 1
        if not cached:
            time.sleep(delay)  # sunucuyu yormamak için
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)):
        raise ValueError("TÜRKPATENT: aynı ürün birden çok sayfada (liste indirme sırasında değişmiş olabilir; --refresh ile yeniden indirin)")
    return items
