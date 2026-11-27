"""Wikipedia: sayfa wikitext'i (revizyon numarasıyla) ve basit wikitable ayrıştırıcı."""

from __future__ import annotations

import json
import re

from turkciv.http import Fetcher


def fetch_wikitext(fetcher: Fetcher, source_id: str, lang: str, page: str) -> tuple[str, int]:
    url = f"https://{lang}.wikipedia.org/w/api.php"
    params = {"action": "parse", "page": page, "prop": "wikitext|revid", "format": "json", "formatversion": "2"}
    slug = re.sub(r"[^A-Za-z0-9]+", "_", page).strip("_")
    path = fetcher.get(source_id, url, f"{lang}_{slug}.json", params=params)
    data = json.loads(path.read_text(encoding="utf-8"))
    if "error" in data:
        raise RuntimeError(f"Wikipedia: {data['error'].get('info')}")
    parse = data["parse"]
    fetcher.provenance[source_id][-1]["revision"] = parse["revid"]
    return parse["wikitext"], parse["revid"]


_LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]")
_TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")
_REF = re.compile(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", re.S)
_TAG = re.compile(r"<[^>]+>")


def clean_cell(text: str) -> str:
    """Hücre metnini sadeleştirir: biçim nitelikleri, bağlantılar, şablonlar, dipnotlar."""
    text = _REF.sub("", text)
    # 'style="..." | değer' biçimindeki nitelik önekini at
    if "|" in text and not text.strip().startswith("[["):
        head, _, tail = text.partition("|")
        if "=" in head and "[[" not in head:
            text = tail
    prev = None
    while prev != text:
        prev = text
        text = _TEMPLATE.sub("", text)
    text = _LINK.sub(r"\1", text)
    text = _TAG.sub("", text).replace("'''", "").replace("''", "")
    return text.strip()


def parse_wikitables(wikitext: str) -> list[list[list[str]]]:
    """Sayfadaki her wikitable için veri satırları (başlık satırları '!' hariç)."""
    tables = []
    for block in re.findall(r"^\{\|.*?^\|\}", wikitext, re.S | re.M):
        rows: list[list[str]] = []
        for chunk in re.split(r"^\|-.*$", block, flags=re.M)[1:]:
            cells: list[str] = []
            for line in chunk.strip().splitlines():
                if line.startswith("|}") or line.startswith("|+"):
                    continue
                if line.startswith("!"):
                    cells = []
                    break
                if line.startswith("|"):
                    cells.extend(clean_cell(c) for c in line[1:].split("||"))
                elif cells:  # önceki hücrenin devamı
                    cells[-1] = (cells[-1] + " " + clean_cell(line)).strip()
            if cells:
                rows.append(cells)
        tables.append(rows)
    return tables


def parse_int(text: str) -> int | None:
    """'15,655,924' / '802.669' / '2,202,156' → tamsayı. Ondalıksız sayılar içindir."""
    digits = re.sub(r"[^\d-]", "", text)
    return int(digits) if re.fullmatch(r"-?\d+", digits or "") else None
