"""TÜİK SDMX web servisi (nsiws.tuik.gov.tr): resmî istatistikler doğrudan TÜİK'ten.

Erişim için ücretsiz API anahtarı gerekir: veriportali.tuik.gov.tr → Kullanıcı Bilgileri → SMS doğrulaması → API
anahtarı; .env'de TURKCIV_TUIK_KEY (ya da TUIK). Anahtar yalnız token isteğinin gövdesinde gider; 5 dakikalık
token HTTP başlığında taşınır. İkisi de URL'de ve kaynak künyesinde yer almaz.

Veri SDMX-CSV (labels=both) olarak alınır: her sütun "KOD: Ad", her hücre "kod: etiket".
"""

from __future__ import annotations

import csv
import io
import time

import requests

from turkciv.http import Fetcher

SOURCE_ID = "tuik_sdmx"
TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
DATA_URL = "https://nsiws.tuik.gov.tr/rest/data/TR,{flow},{version}/all"
CSV_ACCEPT = "application/vnd.sdmx.data+csv;version=1.0.0;labels=both"


class Tuik:
    def __init__(self, fetcher: Fetcher, key: str):
        self.fetcher = fetcher
        self.key = key
        self._token = None
        self._expires = 0.0

    def token(self) -> str:
        if self._token and time.time() < self._expires - 20:
            return self._token
        r = requests.post(TOKEN_URL, data={"grant_type": "password", "client_id": "nsi-ws-consumer", "api_key": self.key},
                          timeout=60)
        if r.status_code != 200:
            raise RuntimeError(f"TÜİK token alınamadı (HTTP {r.status_code}); API anahtarını kontrol edin")
        j = r.json()
        self._token, self._expires = j["access_token"], time.time() + float(j.get("expires_in", 300))
        return self._token

    def rows(self, flow: str, version: str = "1.0") -> list[dict]:
        """Veri akışının tüm gözlemleri: {boyut: kod, boyut__label: etiket, ..., TIME_PERIOD, OBS_VALUE}."""
        url = DATA_URL.format(flow=flow, version=version)
        path = self.fetcher.cache_dir / SOURCE_ID / f"{flow}_{version}.csv"
        if self.fetcher.refresh or not path.is_file():
            path.parent.mkdir(parents=True, exist_ok=True)
            last = None
            for attempt in range(3):
                try:
                    r = requests.get(url, headers={"Authorization": f"Bearer {self.token()}", "Accept": CSV_ACCEPT,
                                                   "User-Agent": self.fetcher.session.headers["User-Agent"]}, timeout=300)
                    r.raise_for_status()
                    if "csv" not in r.headers.get("content-type", ""):  # sunucu hata sayfasını 200 ile döndürebiliyor
                        raise requests.HTTPError(f"CSV yerine {r.headers.get('content-type')} geldi")
                    path.write_bytes(r.content)
                    break
                except requests.RequestException as err:
                    last = err
                    time.sleep(3 * (attempt + 1))
            else:
                raise RuntimeError(f"TÜİK {flow}: indirilemedi ({last})")
        self.fetcher.record(SOURCE_ID, path, url, note={"dataflow": flow})
        return parse_csv(path.read_text(encoding="utf-8-sig"))


def parse_csv(text: str) -> list[dict]:
    out = []
    for raw in csv.DictReader(io.StringIO(text)):
        row = {}
        for col, val in raw.items():
            if col is None or isinstance(val, list):
                continue  # başlıktan fazla alan (etiket içi virgül vb.)
            key = col.split(":", 1)[0].strip()
            code, _, label = (val or "").partition(":")
            row[key] = code.strip()
            if label:
                row[key + "__label"] = label.strip()
        v = row.get("OBS_VALUE", "")
        try:
            row["OBS_VALUE"] = float(v)
        except ValueError:
            row["OBS_VALUE"] = None
        out.append(row)
    return out


def by_province(rows: list[dict], area_dim: str, nuts_to_plate: dict[str, str], value_filter=None) -> dict[str, dict[int, float]]:
    """NUTS 3 kodlu (TR100) satırları plaka → {yıl: değer} sözlüğüne çevirir."""
    out: dict[str, dict[int, float]] = {}
    for r in rows:
        if value_filter and not value_filter(r):
            continue
        plate = nuts_to_plate.get(r.get(area_dim, ""))
        if plate is None or r["OBS_VALUE"] is None:
            continue
        out.setdefault(plate, {})[int(str(r["TIME_PERIOD"])[:4])] = r["OBS_VALUE"]
    return out
