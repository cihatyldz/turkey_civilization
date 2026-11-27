"""Kaynaklar arasında il adı eşleştirme."""

from __future__ import annotations

import re
import unicodedata

_TR_MAP = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g",
                         "Ü": "u", "ü": "u", "Ö": "o", "ö": "o", "Ç": "c", "ç": "c"})
_SUFFIXES = re.compile(r"\b(province|ili|il)\b")


def normalize(name: str) -> str:
    """'İzmir', 'Izmir', 'Izmir Province', 'Hakkâri' → 'izmir', 'hakkari'."""
    s = name.translate(_TR_MAP)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    s = _SUFFIXES.sub(" ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.strip()


class NameIndex:
    """Normalize edilmiş ad (ve takma adlar) → plaka kodu."""

    def __init__(self, names_by_plate: dict[str, str], aliases: dict[str, str] | None = None):
        self._index = {normalize(n): plate for plate, n in names_by_plate.items()}
        for alias, plate in (aliases or {}).items():
            self._index.setdefault(normalize(alias), plate)

    def lookup(self, name: str) -> str | None:
        return self._index.get(normalize(name))

    @property
    def plates(self) -> set[str]:
        return set(self._index.values())
