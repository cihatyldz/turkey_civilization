import io
import json
import zipfile

from turkciv.sources import rates

CATALOG = {"tcmb_evds": {"endpoint": "https://evds.example/"}, "ecb_rates": {"url": "https://ecb.example/hist.zip"}}


class StubFetcher:
    """Fetcher yerine: istenen URL'yi ve başlıkları kaydeder, hazır dosyayı döndürür."""

    def __init__(self, path):
        self.path, self.calls = path, []

    def get(self, source_id, url, filename, params=None, headers=None, note=None):
        self.calls.append({"url": url, "headers": headers})
        return self.path


def test_evds_parses_annual_items_and_keeps_key_out_of_url(tmp_path):
    p = tmp_path / "evds.json"
    p.write_text(json.dumps({"items": [
        {"Tarih": 2023, "TP_DK_USD_A_YTL": "23.74", "TP_DK_EUR_A_YTL": "25.67", "TP_MK_KUL_YTL": "1547.69"},
        {"Tarih": 2024, "TP_DK_USD_A_YTL": "32.79", "TP_DK_EUR_A_YTL": "35.49", "TP_MK_KUL_YTL": None},
    ]}), encoding="utf-8")
    f = StubFetcher(p)
    out = rates.load_rates(f, CATALOG, "GIZLI", 2023, 2024, log=lambda *_: None)
    assert out["source"] == "tcmb_evds"
    assert out["usd_try"] == [23.74, 32.79]
    assert out["gold_try_gram"] == [1547.69, None]
    assert "GIZLI" not in f.calls[0]["url"] and f.calls[0]["headers"] == {"key": "GIZLI"}


def test_ecb_fallback_computes_annual_means(tmp_path):
    csv_text = "Date,USD,TRY,\n2024-01-03,1.10,33.0,\n2024-01-02,1.00,33.0,\n2023-12-29,1.0,N/A,\n"
    p = tmp_path / "hist.zip"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("eurofxref-hist.csv", csv_text)
    out = rates.load_rates(StubFetcher(p), CATALOG, None, 2024, 2024, log=lambda *_: None)
    assert out["source"] == "ecb_rates"
    assert out["eur_try"] == [33.0]
    assert out["usd_try"] == [round((33.0 / 1.10 + 33.0) / 2, 4)]
    assert out["gold_try_gram"] == [None]
