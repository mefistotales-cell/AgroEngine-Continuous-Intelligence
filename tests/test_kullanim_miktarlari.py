import json
from collections import Counter
from pathlib import Path

from app import agroengine_hesap as a

DATA = json.loads((Path(__file__).resolve().parents[1] / "config" / "agroengine_hesap.json").read_text(encoding="utf-8"))


def test_ayni_urun_ve_ilde_tek_kaynak():
    # Motor aynı ürün ve ildeki bütün miktarları toplar; iki çalışma çift sayım olur
    c = Counter((s["crop_key"], s["province"]) for s in DATA["sources"])
    assert not [k for k, n in c.items() if n > 1]


def test_miktarlar_kaynakli_ve_donemli():
    src = {s["id"] for s in DATA["sources"]}
    for q in DATA["quantities"]:
        assert q["source"] in src and q["value_text"] in q["quote"] and q["period"], q["id"]
        assert a.per_da(q) is not None, q["id"]


def test_belirsiz_birim_fiyatla_eslesmez():
    keys = {p["key"] for p in a.load_prices()["prices"]}
    belirsiz = [q for q in DATA["quantities"] if "belirsiz" in q["key"] or q["key"].startswith("mazot:yakit")]
    assert belirsiz and not {q["key"] for q in belirsiz} & keys


def test_gercek_veri_tam_hesap_uretmez_ama_kismi_gerekceli():
    # 10 Aralık 2026 durumu: fiyat dönemi, bölge ve birim eksikleri yüzünden hiçbir çift tamamlanmıyor;
    # her eksik bileşenin gerekçesi yazılı, kısmi toplam yalnız eşleşen bileşenlerden
    r = a.calculate(DATA, "Adana", "citrus")
    assert not r["complete"] and {"işçilik", "mazot", "sulama"} <= set(r["components"])
    assert all(g["reasons"] for g in r["gaps"])
    r = a.calculate(DATA, "Mersin", "citrus")
    assert any("dönem uyuşmuyor" in x for g in r["gaps"] for x in g["reasons"])


def test_dekar_bedelleri_urune_ozel_ve_tek_yil():
    pf = a.load_prices()
    direct = set(a._direct_dekar_keys(a.load_conversions()))
    bedel = [p for p in pf["prices"] if p["key"] in direct]
    # dekar bedeli ürüne özgüdür: ürün yazılmamışsa her ürüne uygulanır, bu yüzden yeni kayıtlarda zorunlu
    assert all(p.get("crop") for p in bedel if p["key"] != "ilaç:bedel_da")
    r = a.calculate(DATA, "Çanakkale", "rice")
    assert {"gübre", "ilaç", "mazot", "sulama", "tohum"} <= set(r["components"]) and r["price_years"] == [2018]
    assert not r["complete"]  # işçilik ve kira kaynağı yok: toplam yazılmaz
    r = a.calculate(DATA, "Edirne", "wheat")
    assert r["partial_total_range"][0] < r["partial_total_range"][1]  # iki işletme grubu aralık olarak


def test_epdk_motorin_vergisiz_ve_istanbul_ayri():
    ps = [p for p in a.load_prices()["prices"] if p["document"].startswith("epdk-petrol-")]
    assert len(ps) == 14 and {p["year"] for p in ps} == set(range(2015, 2022))
    for p in ps:
        assert abs(p["value"] - float(p["value_text"].replace(",", "."))) < 1e-9  # virgül ondalık
        if p["key"] == "mazot:lt":
            assert p["region"].startswith("İstanbul")  # vergili fiyat Türkiye geneli sayılmaz
        else:
            assert p["key"] == "mazot:lt_vergisiz" and p["region"].startswith("Türkiye")
    # vergisiz Türkiye fiyatı vergili mazot miktarıyla çarpılmaz: Diyarbakır pamuk (2018) mazotu hâlâ eksik
    r = a.calculate(DATA, "Diyarbakır", "cotton")
    assert "mazot" not in r["components"]
