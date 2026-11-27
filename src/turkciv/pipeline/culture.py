"""Kültür ve tarih simge katmanları; il başına üniversite, ibadet yeri ve miras sayıları (Bilim, İnanç)."""

from __future__ import annotations

from turkciv.http import Fetcher
from turkciv.pipeline.markers import Placer, add_counts, point_layer
from turkciv.settings import Settings
from turkciv.sources import culture

GROUP = "Kültür ve tarih"


def culture_layers(frame, settings: Settings, fetcher: Fetcher, layers: dict, provinces: list[dict]) -> list[dict]:
    catalog = settings.sources
    placer = Placer(frame, layers["owner"], provinces)
    unesco = culture.load_unesco(fetcher, catalog)
    tr_names = culture.turkish_unesco_names(fetcher, catalog, settings.root)
    for r in unesco:
        r["name"] = tr_names.get(r["id"], r["name"])
    wd = culture.load_wikidata(fetcher, catalog, settings.root)
    wiki = lambda r: f"https://www.wikidata.org/wiki/{r['qid']}"  # noqa: E731

    out = [
        point_layer(placer, id="unesco", name="UNESCO Dünya Mirası", emoji="🏛️", color="#f0d58c", group_name=GROUP,
                    description="UNESCO Dünya Mirası Listesi'ndeki Türkiye alanları.", source=culture.UNESCO_ID,
                    records=unesco, value=lambda r: 1000, url=lambda r: r["url"],
                    detail=lambda r: f"Dünya Mirası {r['year']}" + (" · doğal" if r["category"] == "Natural" else "")),
        point_layer(placer, id="ancient", name="Antik kentler", emoji="🏺", color="#c9a86a", group_name=GROUP,
                    description="Wikidata'daki antik kentler (en az 3 Wikipedia dilinde maddesi olanlar).",
                    source=culture.WIKIDATA_ID, records=wd["ancient"], value=lambda r: r["links"], url=wiki,
                    detail=lambda r: f"{r['links']} dilde Wikipedia maddesi"),
        point_layer(placer, id="museums", name="Müzeler", emoji="🖼️", color="#d58fd0", group_name=GROUP,
                    description="Wikidata'daki müzeler (saray ve kale müzeleri dahil).", source=culture.WIKIDATA_ID,
                    records=wd["museums"], value=lambda r: r["links"], url=wiki, detail=lambda r: "Müze"),
        point_layer(placer, id="worship", name="Tarihî ibadet yerleri", emoji="🕌", color="#8fc3e8", group_name=GROUP,
                    description="1900 öncesi yapılmış cami, kilise, sinagog ve manastırlar (Wikidata).",
                    source=culture.WIKIDATA_ID, records=wd["worship"], value=lambda r: r["links"], url=wiki,
                    item_emoji=lambda r: r["emoji"], detail=lambda r: f"{r['kind']} · {r['year']}"),
        point_layer(placer, id="universities", name="Üniversiteler", emoji="🎓", color="#7fd1c0", group_name="Bilim ve eğitim",
                    description="Wikidata'daki üniversiteler (koordinatı olmayan kayıtlar eksik).",
                    source=culture.WIKIDATA_ID, records=wd["universities"], value=lambda r: r["links"], url=wiki,
                    detail=lambda r: "Üniversite"),
    ]
    by_id = {m["id"]: m for m in out}
    add_counts(provinces, by_id["universities"], "universities")
    add_counts(provinces, by_id["worship"], "historic_worship")
    add_counts(provinces, by_id["unesco"], "unesco")
    add_counts(provinces, by_id["ancient"], "ancient_cities")
    for p in provinces:
        p["heritage_sites"] = p["unesco"] + p["ancient_cities"] + p["historic_worship"]
    order = sorted(range(len(provinces)), key=lambda k: -provinces[k]["heritage_sites"])
    for rank, k in enumerate(order, 1):
        provinces[k]["ranks"]["heritage_sites"] = rank
    return out
