"""Enerji santralleri, maden yatakları ve teknoparklar: simge katmanları ve il alanları."""

from __future__ import annotations

from collections import defaultdict

from turkciv.pipeline.markers import Placer, add_counts, point_layer
from turkciv.sources import industry

RENEWABLE = {"hydro", "wind", "solar", "geothermal", "biomass", "biogas"}
STATUS_TR = {"Producer": "üretimde", "Past Producer": "eski üretim", "Occurrence": "zuhur", "Prospect": "arama",
             "Plant": "tesis", "Unknown": "durum bilinmiyor"}


def industry_layers(frame, settings, fetcher, layers: dict, provinces: list[dict]) -> list[dict]:
    catalog = settings.sources
    placer = Placer(frame, layers["owner"], provinces)
    plants = industry.load_plants(fetcher, catalog)
    mines = industry.load_mines(fetcher, catalog)
    parks = industry.load_tech_parks(fetcher, catalog)
    dams = industry.load_dams(fetcher, catalog, settings.root)

    fmt_mw = lambda v: f"{v:,.0f} MW".replace(",", ".") if v and v >= 1 else (f"{v * 1000:.0f} kW" if v else "kapasite bilinmiyor")  # noqa: E731
    plant_layer = point_layer(
        placer, id="power", name="Enerji santralleri", emoji="⚡", color="#ffd166", group_name="Enerji ve sanayi",
        description="OpenStreetMap'teki santraller; değer elektrik gücü (OSM'deki kapasite; inşaat hâlindeki santraller, ör. Akkuyu, dahil olabilir).",
        source=industry.OSM_ID, records=plants, value=lambda r: round(r["mw"], 1) if r["mw"] else 0, sum_label="MW",
        item_emoji=lambda r: r["emoji"], url=lambda r: r["osm"], detail=lambda r: f"{r['kind']} · {fmt_mw(r['mw'])}")
    mine_layer = point_layer(
        placer, id="mines", name="Maden yatakları", emoji="⛏️", color="#c9a27a", group_name="Enerji ve sanayi",
        description="USGS Mineral Resources Data System kayıtları (eski olabilir; ruhsat ya da güncel üretim bilgisi değildir).",
        source=industry.MRDS_ID, records=mines, url=lambda r: r["url"],
        value=lambda r: {"Producer": 3, "Plant": 2, "Past Producer": 1}.get(r["status"], 0),
        detail=lambda r: f"{', '.join(r['commodities'][:3])} · {STATUS_TR.get(r['status'], r['status'])}")
    park_layer = point_layer(
        placer, id="techparks", name="Teknoparklar", emoji="🧪", color="#7fd1c0", group_name="Bilim ve eğitim",
        description="OpenStreetMap'te adı Teknopark/Teknokent/Teknoloji Geliştirme Bölgesi olan yerler (yakın binalar birleştirildi).",
        source=industry.OSM_ID, records=parks, value=lambda r: r["parts"],
        detail=lambda r: "Teknoloji geliştirme bölgesi" + (f" · {r['parts']} kayıt" if r["parts"] > 1 else ""))

    dam_layer = point_layer(
        placer, id="dams", name="Barajlar", emoji="💧", color="#5aa7c9", group_name="Enerji ve sanayi",
        description="Wikidata'daki barajlar (koordinatı ve Türkçe adı olanlar); değer kurulu güç (biliniyorsa). "
                    "Yıl, Wikidata'daki başlangıç tarihidir (çoğu zaman yapımın başladığı yıl). Doluluk bilgisi yoktur.",
        source=industry.DAMS_ID, records=dams, value=lambda r: round(r["mw"]) if r["mw"] else 0,
        url=lambda r: r["url"],
        detail=lambda r: " · ".join(x for x in (r["river"], fmt_mw(r["mw"]) if r["mw"] else None,
                                                 f"başlangıç {r['year']}" if r["year"] else None) if x) or "Baraj")

    add_counts(provinces, plant_layer, "power_plants", "power_mw")
    add_counts(provinces, dam_layer, "dams")
    add_counts(provinces, mine_layer, "mine_sites")
    add_counts(provinces, park_layer, "tech_parks")
    renew = defaultdict(float)
    for r in plants:
        pos = placer.place(r["lon"], r["lat"])
        if pos and r["mw"] and r["source"] in RENEWABLE:
            renew[pos[2]] += round(r["mw"], 1)  # toplam güçle aynı yuvarlama
    for i, p in enumerate(provinces):
        p["renewable_share"] = round(min(1.0, renew[i] / p["power_mw"]), 3) if p["power_mw"] else None
    commods = defaultdict(lambda: defaultdict(int))
    for r in mines:
        pos = placer.place(r["lon"], r["lat"])
        if pos:
            for c in r["commodities"][:1]:
                commods[pos[2]][c] += 1
    for i, p in enumerate(provinces):
        top = sorted(commods[i].items(), key=lambda kv: -kv[1])[:3]
        p["mine_commodities"] = [c for c, _ in top]
    return [plant_layer, mine_layer, park_layer, dam_layer]
