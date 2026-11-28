"""TÜRKPATENT liste sayfası ayrıştırması (örnek HTML ile, ağsız)."""

from turkciv.sources.geo_indications import parse_page

CARD = ('<a class="group" href="/cografi-isaretler/{id}"><div><span class="rounded-full px-2.5 bg-x">{kind}</span></div>'
        '<div><h3 class="font-display">{name}</h3><p class="text-sm text-zeytin-600">{place}</p>'
        '<dl><div><dt class="t">Tescil No</dt><dd class="f">{no}</dd></div><div><dt class="t">Tescil Tarihi</dt>'
        '<dd class="f">10 Kasım 2026</dd></div></dl></div></a>')


def test_parse_page_reads_cards_and_missing_province():
    html = CARD.format(id=1, kind="Menşe Adı", name="Antep Fıstığı", place="Gaziantep · İşlenmiş ve işlenmemiş meyve", no="23") \
        + CARD.format(id=2, kind="Mahreç İşareti", name="Bir Yemek", place="Yemekler ve çorbalar", no="1917")
    a, b = parse_page(html)
    assert (a["id"], a["kind"], a["name"], a["place"], a["reg_no"]) == (1, "Menşe Adı", "Antep Fıstığı", "Gaziantep", "23")
    assert a["category"].startswith("İşlenmiş")
    assert b["place"] == "" and b["category"] == "Yemekler ve çorbalar"  # il yazılmamış kart
