"""Önbellekli indirici. Her dosyanın kaynağını (URL, tarih, SHA-256) kaydeder."""

from __future__ import annotations

import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

import requests


class Fetcher:
    def __init__(self, cache_dir: Path, user_agent: str, refresh: bool = False, timeout: float = 60.0):
        self.cache_dir = cache_dir
        self.refresh = refresh
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers["User-Agent"] = user_agent
        # kaynak kimliği → [{file, url, retrieved, sha256, bytes, ...}]
        self.provenance: dict[str, list[dict]] = {}

    def get(self, source_id: str, url: str, filename: str, params: dict | None = None,
            headers: dict | None = None, note: dict | None = None) -> Path:
        """URL'yi data/raw/<source_id>/<filename> altına indirir (varsa önbellekten okur)."""
        path = self.cache_dir / source_id / filename
        if self.refresh or not path.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            resp = self._request(url, params, headers)
            tmp = path.with_suffix(path.suffix + ".part")
            tmp.write_bytes(resp.content)
            tmp.replace(path)
        self.record(source_id, path, url, params, note)
        return path

    def _request(self, url: str, params: dict | None, headers: dict | None) -> requests.Response:
        last: Exception | None = None
        for attempt in range(4):
            try:
                resp = self.session.get(url, params=params, headers=headers, timeout=self.timeout)
                if resp.status_code in (429, 500, 502, 503, 504):
                    raise requests.HTTPError(f"HTTP {resp.status_code}", response=resp)
                resp.raise_for_status()
                return resp
            except requests.RequestException as err:
                last = err
                time.sleep(2 ** attempt)
        raise RuntimeError(f"İndirilemedi: {url} ({last})")

    def record(self, source_id: str, path: Path, url: str, params: dict | None = None, note: dict | None = None) -> None:
        """Önbellekteki bir dosyayı kaynak künyesine ekler (kendi indirme yolunu kullanan kaynaklar için de)."""
        data = path.read_bytes()
        retrieved = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%d")
        entry = {
            "file": path.relative_to(self.cache_dir).as_posix(),
            "url": requests.Request("GET", url, params=params).prepare().url if params else url,
            "retrieved": retrieved,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
        if note:
            entry.update(note)
        self.provenance.setdefault(source_id, []).append(entry)
