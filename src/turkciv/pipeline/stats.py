"""TÜİK istatistiklerini veri hattının ortak biçimine tamamlar: euro serileri, kişi başı GSYH, il ek göstergeleri."""

from __future__ import annotations


def _avg_pop_pc(gdp: dict[int, float], pop: dict[int, float]) -> dict[int, float]:
    """Kişi başı (TL) = GSYH ÷ yıllık ortalama nüfus (önceki ve bu yılın yıl sonu nüfusu ortalaması)."""
    return {y: g * 1e6 / ((pop[y - 1] + pop[y]) / 2) for y, g in gdp.items() if y - 1 in pop and y in pop}


def enrich_tuik(stats: dict, fx: dict) -> dict:
    eur = {y: r for y, r in zip(fx["years"], fx["eur_try"]) if r}
    to_eur = lambda s: {y: v / eur[y] for y, v in s.items() if y in eur}  # noqa: E731
    pop_all = stats.get("population_all", stats["population"])
    nat = stats["national"]
    stats["gdp_eur_mn"] = {p: to_eur(s) for p, s in stats["gdp_try_mn"].items()}
    stats["gdp_pc_try"] = {p: _avg_pop_pc(s, pop_all[p]) for p, s in stats["gdp_try_mn"].items()}
    stats["gdp_pc_eur"] = {p: to_eur(s) for p, s in stats["gdp_pc_try"].items()}
    nat["gdp_eur_mn"] = to_eur(nat["gdp_try_mn"])
    nat["gdp_pc_try"] = _avg_pop_pc(nat["gdp_try_mn"], nat.get("population_all", nat["population"]))
    nat["gdp_pc_eur"] = to_eur(nat["gdp_pc_try"])
    for key, s in stats["gva"].items():
        stats[f"gva_{key}_try_mn"] = s
        nat[f"gva_{key}_try_mn"] = nat["gva"][key]
    stats["museum_visitors_series"] = stats["museum_visitors"]
    nat["museum_visitors_series"] = {y: sum(s.get(y, 0) for s in stats["museum_visitors"].values())
                                     for y in set.intersection(*(set(s) for s in stats["museum_visitors"].values()))}
    return stats


def _last(series: dict[int, float] | None) -> tuple[int | None, float | None]:
    if not series:
        return None, None
    y = max(series)
    return y, series[y]


def province_extras(stats: dict, plate: str, pop: float) -> dict:
    """TÜİK'e özgü il alanları (Eurostat yolunda boş)."""
    if stats.get("source") != "tuik":
        return {}
    yg = stats["latest_gdp"]
    out: dict = {}
    gva = {k: stats["gva"][k][plate].get(yg) for k in ("agri", "ind", "serv")}
    total = sum(v for v in gva.values() if v)
    for k, v in gva.items():
        out[f"gva_{k}_try_mn"] = round(v, 1) if v is not None else None
        out[f"{k}_share"] = round(v / total, 4) if v and total else None
    y, v = _last(stats["hdi"]["E_BKE"].get(plate))
    if v is not None:
        out.update(hdi=round(v, 3), hdi_year=y,
                   hdi_edu=round(stats["hdi"]["E_EE"][plate][y], 3),
                   hdi_income=round(stats["hdi"]["E_GE"][plate][y], 3),
                   hdi_life=round(stats["hdi"]["E_YKE"][plate][y], 3))
    y, v = _last(stats["museums"].get(plate))
    out["museums"], out["museum_year"] = (int(v) if v is not None else 0), y
    y, v = _last(stats["museum_visitors"].get(plate))
    out["museum_visitors"] = int(v) if v is not None else 0
    y, v = _last(stats["infant_mortality"].get(plate))
    if v is not None:
        out.update(infant_mortality=round(v, 1), infant_year=y)
    soc = stats["society"]
    for key, digits, scale in (("fertility", 2, 1), ("median_age", 1, 1), ("school_life", 1, 1), ("brain_drain", 4, 0.01)):
        y, v = _last(soc[key].get(plate))
        if v is not None:
            out[key], out[f"{key}_year"] = round(v * scale, digits), y
    if out.get("brain_drain_year"):
        out["brain_drain_cohort"] = stats["brain_drain_cohorts"].get(out["brain_drain_year"])
    veh = stats["vehicles"]
    if plate in veh["total"]:
        out.update(vehicles_per_1000=round(veh["total"][plate] / pop * 1000, 1),
                   cars_per_1000=round(veh["cars"].get(plate, 0) / pop * 1000, 1),
                   vehicles_month=veh["month"])
    return out
