"""TÜİK SDMX veri akışlarından il istatistikleri.

eurostat.load() ile aynı biçimde `stats` sözlüğü döndürür (nüfus, GSYH serileri), artı TÜİK'e özgü göstergeler:
sektörel katma değer, insani gelişme endeksi, müze, bebek ölüm hızı, araç sayısı, ilçe nüfusları, memleket matrisi.
"""

from __future__ import annotations

from collections import defaultdict

from turkciv.names import NameIndex
from turkciv.sources.tuik_sdmx import Tuik, by_province

POP = ("DF_ADNKS_T30", "1.1")          # İllerin yıllara göre nüfusu (ADNKS)
GDP = ("UH_BH_GSYH_CARI", "1.0")       # Bölgesel GSYH, cari fiyatlarla (bin TL / bin $), A3 ve A10 kırılımı
HDI = ("DF_BESERI_KALKINMA_ENDEKS", "1.0")
MUSEUMS = ("DF_MUZE_SAYISI_V3", "1.0")
VISITORS = ("DF_MUZE_ORENYER_ZYARETCI", "1.0")
INFANT = ("DF_OLUM_IL_BOH_C", "1.0")
VEHICLES = ("DF_MOTORLU_KARA_TASIT_ILLER_V3", "1.0")
DISTRICTS = ("DF_ADNKS_T22", "1.1")    # İl/ilçe merkezi ve belde/köy nüfusu, ilçelere göre
REGISTRY = ("DF_ADNKS_T09", "1.1")     # Nüfusa kayıtlı il × ikamet ili
BIRTHPLACE = ("DF_ADNKS_T05", "1.1")   # Doğum ili × ikamet ili
# Toplum göstergeleri: (akış, il boyutu, satır seçimi); her biri il × yıl tek değer olmalı
SOCIETY = {
    "fertility": (("DF_DOGUM_IL_TDH_C", "1.0"), "REF_AREA", None),                                     # toplam doğurganlık hızı
    "median_age": (("DF_ADNKS_T23", "1.1"), "IKAMET_YERI", lambda r: r.get("SEX") == "_T"),            # ortanca yaş
    "school_life": (("DF_MUHTEMEL_EGITIM_SURE_ISCED_1_8", "1.0"), "REF_AREA", lambda r: r.get("CINSIYET") == "_T"),
    "brain_drain": (("DF_YO_MEZUN_BEYIN_GOCU_ORAN", "1.0"), "REF_AREA", lambda r: r.get("CINSIYET") == "_T"),  # %
}

SECTORS = {"A": "agri", "BTF": "ind", "GTU": "serv"}  # A3 kırılımı


def _check(label: str, parts: float, total: float, tol: float) -> None:
    if abs(parts - total) > tol * total:
        raise ValueError(f"{label}: il toplamı {parts:,.0f}, Türkiye {total:,.0f}")


def nuts_index(rows: list[dict], dim: str, index: NameIndex) -> dict[str, str]:
    """NUTS 3 kodu (TR100) → plaka, etiketlerdeki il adlarından."""
    out = {}
    for r in rows:
        code = r.get(dim, "")
        if len(code) == 5 and code.startswith("TR") and code not in out:
            plate = index.lookup(r.get(dim + "__label", ""))
            if plate is None:
                raise ValueError(f"TÜİK: '{r.get(dim + '__label')}' ({code}) hiçbir ille eşleşmedi")
            out[code] = plate
    if len(set(out.values())) != 81:
        raise ValueError(f"TÜİK: 81 il bekleniyordu, {len(set(out.values()))} bulundu")
    return out


def latest(series: dict[str, dict[int, float]]) -> tuple[int, dict[str, float]]:
    year = max(y for y in set.intersection(*(set(s) for s in series.values())))
    return year, {p: s[year] for p, s in series.items()}


def load(tuik: Tuik, index: NameIndex) -> dict:
    # --- nüfus ---
    pop_rows = tuik.rows(*POP)
    nuts = nuts_index(pop_rows, "IKAMET_YERI", index)
    is_pop = lambda r: r.get("ADNKS_GOSTERGE") == "NUFUS"  # noqa: E731 (2000-2006 tahminleri hariç)
    population = by_province(pop_rows, "IKAMET_YERI", nuts, is_pop)
    population_all = by_province(pop_rows, "IKAMET_YERI", nuts)  # 2000-2006 tahminleri dahil (kişi başı paydası)
    national_pop = {int(r["TIME_PERIOD"]): r["OBS_VALUE"] for r in pop_rows if r.get("IKAMET_YERI") == "TR" and is_pop(r)}
    national_all = {int(r["TIME_PERIOD"]): r["OBS_VALUE"] for r in pop_rows if r.get("IKAMET_YERI") == "TR"}
    yp = max(y for y in national_pop if all(y in s for s in population.values()))
    _check(f"Nüfus {yp}", sum(s[yp] for s in population.values()), national_pop[yp], 0.001)

    # --- GSYH ve sektörler (bin TL → milyon TL) ---
    gdp_rows = [r for r in tuik.rows(*GDP) if r.get("KIRILIM_SEVIYE") == "A3" and r.get("UNIT_MEASURE") in ("TTRY", "TUSD")]

    def series(code: str, unit: str = "TTRY", area: str | None = None):
        sel = [r for r in gdp_rows if r["FAALIYET_KOD"] == code and r["UNIT_MEASURE"] == unit]
        if area:
            return {int(r["TIME_PERIOD"]): r["OBS_VALUE"] / 1000 for r in sel if r["REF_AREA"] == area and r["OBS_VALUE"] is not None}
        by = by_province(sel, "REF_AREA", nuts)
        return {p: {y: v / 1000 for y, v in s.items()} for p, s in by.items()}

    gdp_try = series("B1GQ")
    gdp_usd = series("B1GQ", "TUSD")
    yg = max(y for y in series("B1GQ", area="TR") if all(y in s for s in gdp_try.values()))
    _check(f"GSYH {yg}", sum(s[yg] for s in gdp_try.values()), series("B1GQ", area="TR")[yg], 0.01)
    gva = {key: series(code) for code, key in SECTORS.items()}

    # --- göstergeler ---
    hdi_rows = [r for r in tuik.rows(*HDI) if r.get("ENDEKS_DEGISIM") == "1"]
    hdi = {ind: by_province(hdi_rows, "REF_AREA", nuts, lambda r, ind=ind: r.get("INDICATOR") == ind)
           for ind in ("E_BKE", "E_EE", "E_GE", "E_YKE")}
    museums = museum_totals(tuik.rows(*MUSEUMS), nuts)
    visitors = museum_totals(tuik.rows(*VISITORS), nuts)
    infant = by_province(tuik.rows(*INFANT), "REF_AREA", nuts)
    veh_rows = tuik.rows(*VEHICLES)
    last_month = max(r["TIME_PERIOD"] for r in veh_rows)
    vehicles, cars = {}, {}
    for r in veh_rows:
        plate = nuts.get(r["REF_AREA"])
        if plate and r["TIME_PERIOD"] == last_month and r.get("UNIT_MEASURE") == "PN" and r["OBS_VALUE"] is not None:
            if r.get("ARAC_TUR") == "_T":
                vehicles[plate] = r["OBS_VALUE"]
            elif r.get("ARAC_TUR") == "1":
                cars[plate] = r["OBS_VALUE"]

    society, society_tr = {}, {}
    for key, (flow, dim, keep) in SOCIETY.items():
        rows = [r for r in tuik.rows(*flow) if keep is None or keep(r)]
        society[key] = by_province_unique(rows, dim, nuts, key)
        society_tr[key] = {int(str(r["TIME_PERIOD"])[:4]): r["OBS_VALUE"] for r in rows if r.get(dim) == "TR" and r["OBS_VALUE"] is not None}
    # beyin göçü: her yıl bir mezuniyet dönemine karşılık gelir (ör. 2025 → 2010-2019 mezunları)
    cohorts = {int(str(r["TIME_PERIOD"])[:4]): r.get("MEZUNIYET_GRUP__label") for r in tuik.rows(*SOCIETY["brain_drain"][0])}

    return {
        "source": "tuik",
        "nuts3": {plate: code for code, plate in nuts.items()},
        "population": population,
        "population_all": population_all,
        "gdp_try_mn": gdp_try,
        "gdp_usd_mn": gdp_usd,
        "gva": gva,
        "latest_pop": yp,
        "latest_gdp": yg,
        "national": {"population": national_pop, "population_all": national_all, "gdp_try_mn": series("B1GQ", area="TR"),
                     "gdp_usd_mn": series("B1GQ", "TUSD", area="TR"),
                     "gva": {key: series(code, area="TR") for code, key in SECTORS.items()}},
        "hdi": hdi,
        "museums": museums,
        "museum_visitors": visitors,
        "infant_mortality": infant,
        "vehicles": {"month": last_month, "total": vehicles, "cars": cars},
        "society": society,
        "society_tr": society_tr,
        "brain_drain_cohorts": cohorts,
    }


def by_province_unique(rows: list[dict], dim: str, nuts: dict[str, str], label: str) -> dict[str, dict[int, float]]:
    """by_province, ama aynı il ve yıl için farklı iki değer gelirse (seçilmemiş bir boyut) hata verir."""
    seen: dict[tuple[str, int], float] = {}
    for r in rows:
        plate = nuts.get(r.get(dim, ""))
        if plate is None or r["OBS_VALUE"] is None:
            continue
        k = (plate, int(str(r["TIME_PERIOD"])[:4]))
        if k in seen and seen[k] != r["OBS_VALUE"]:
            raise ValueError(f"TÜİK {label}: {k} için birden çok değer ({seen[k]}, {r['OBS_VALUE']}); bir boyut seçilmemiş")
        seen[k] = r["OBS_VALUE"]
    if len({p for p, _ in seen}) != 81:
        raise ValueError(f"TÜİK {label}: 81 il bekleniyordu, {len({p for p, _ in seen})} bulundu")
    out: dict[str, dict[int, float]] = {}
    for (p, y), v in seen.items():
        out.setdefault(p, {})[y] = v
    return out


def museum_totals(rows: list[dict], nuts: dict[str, str]) -> dict[str, dict[int, float]]:
    """İl × yıl toplamı: "_T" (toplam) satırı varsa o, yoksa müze türlerinin toplamı (il düzeyinde yalnız türler var)."""
    totals: dict[str, dict[int, float]] = {}
    parts: dict[str, dict[int, float]] = defaultdict(lambda: defaultdict(float))
    for r in rows:
        plate = nuts.get(r.get("REF_AREA", ""))
        if plate is None or r["OBS_VALUE"] is None:
            continue
        y = int(r["TIME_PERIOD"])
        if r.get("MUZE_TUR") == "_T":
            totals.setdefault(plate, {})[y] = r["OBS_VALUE"]
        else:
            parts[plate][y] += r["OBS_VALUE"]
    out = {p: dict(s) for p, s in parts.items()}
    for p, s in totals.items():
        out.setdefault(p, {}).update(s)
    return out


def load_districts(tuik: Tuik, year: int | None = None) -> dict:
    """İlçe nüfusları: {ilçe kodu: {name, total, center, rural}} (son yıl)."""
    rows = tuik.rows(*DISTRICTS)
    year = year or max(int(r["TIME_PERIOD"]) for r in rows)
    out: dict[str, dict] = defaultdict(dict)
    kind = {"_T": "total", "1": "center", "2": "rural"}
    for r in rows:
        code = r.get("IKAMET_YERI", "")
        if code in ("_T", "TR") or int(r["TIME_PERIOD"]) != year or r["OBS_VALUE"] is None:
            continue
        k = kind.get(r.get("YERLESIM_YERI_TUR"))
        if k:
            out[code]["name"] = r.get("IKAMET_YERI__label", code)
            out[code][k] = int(r["OBS_VALUE"])
    return {"year": year, "districts": dict(out)}


def load_origin(tuik: Tuik, nuts: dict[str, str], flow: tuple[str, str], origin_dim: str) -> dict:
    """İl × il matrisi: (köken ili, ikamet ili) → kişi, son yıl. nuts: plaka → NUTS kodu.
    Köken: nüfusa kayıtlı il (memleket) ya da doğum ili; yurt dışı ve bilinmeyen satırlar matrise girmez."""
    rows = tuik.rows(*flow)
    year = max(int(r["TIME_PERIOD"]) for r in rows)
    to_plate = {code: plate for plate, code in nuts.items()}
    flows = {}
    for r in rows:
        a, b = to_plate.get(r.get(origin_dim)), to_plate.get(r.get("IKAMET_YERI"))
        if a and b and int(r["TIME_PERIOD"]) == year and r["OBS_VALUE"]:
            flows[(a, b)] = int(r["OBS_VALUE"])
    if len({a for a, _ in flows}) != 81 or len({b for _, b in flows}) != 81:
        raise ValueError(f"TÜİK {flow[0]}: 81 × 81 il matrisi bekleniyordu")
    return {"year": year, "flows": flows}


def load_registry(tuik: Tuik, nuts: dict[str, str]) -> dict:
    return load_origin(tuik, nuts, REGISTRY, "NUFUS_KAYIT_IL")


def load_birthplace(tuik: Tuik, nuts: dict[str, str]) -> dict:
    return load_origin(tuik, nuts, BIRTHPLACE, "DOGUM_YERI_IL")
