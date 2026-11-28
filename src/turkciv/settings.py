"""Ayarlar: ortam değişkenleri (.env) + config/*.yaml."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from turkciv import __version__

DEFAULT_USER_AGENT = f"turkciv/{__version__} (+https://github.com/cihatyldz/turkey_civilization)"


def find_root(start: Path | None = None) -> Path:
    """config/settings.yaml'ı içeren ilk üst klasör (kurulu paket de çalışma klasöründen bulur)."""
    here = (start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / "config" / "settings.yaml").is_file():
            return d
    raise FileNotFoundError("config/settings.yaml bulunamadı; komutu proje klasöründe çalıştırın.")


def load_dotenv(path: Path) -> dict[str, str]:
    """Basit .env okuyucu: KEY=VALUE satırları, # yorumlar. Var olan ortam değişkenlerini ezmez."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


@dataclass
class Settings:
    root: Path
    cache_dir: Path
    output_dir: Path
    user_agent: str
    port: int
    evds_key: str | None = None
    tuik_key: str | None = None
    config: dict = field(default_factory=dict)
    sources: dict = field(default_factory=dict)

    @classmethod
    def load(cls, root: Path | None = None) -> "Settings":
        root = find_root(root)
        env = {**load_dotenv(root / ".env"), **os.environ}

        def path(key: str, default: str) -> Path:
            p = Path(env.get(key, default))
            return p if p.is_absolute() else root / p

        with open(root / "config" / "settings.yaml", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        with open(root / "config" / "sources.yaml", encoding="utf-8") as f:
            sources = yaml.safe_load(f)
        return cls(
            root=root,
            cache_dir=path("TURKCIV_CACHE_DIR", "data/raw"),
            output_dir=path("TURKCIV_OUTPUT_DIR", "app/data"),
            user_agent=env.get("TURKCIV_USER_AGENT") or DEFAULT_USER_AGENT,
            port=int(env.get("TURKCIV_PORT", "8000")),
            evds_key=env.get("TURKCIV_EVDS_KEY") or env.get("EVDS") or None,
            tuik_key=env.get("TURKCIV_TUIK_KEY") or env.get("TUIK") or None,
            config=config,
            sources=sources,
        )
