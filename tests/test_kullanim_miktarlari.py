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
    # vergisiz Türkiye fiyatı doğrudan çarpılmaz; yalnız ÖTV + KDV eklenmiş türetilmiş fiyat eşleşir
    r = a.calculate(DATA, "Diyarbakır", "cotton")
    cands = [m for ln in r["components"]["mazot"]["lines"] for m in ln["candidates"]]
    assert cands and all(m["price_id"].startswith("türetilmiş:mazot:lt:") and a.DERIVED_LABEL in m["labels"] for m in cands)
    assert {m["year"] for m in cands} == {2018, 2019}  # miktar dönemi 2018-2019


def _norm():
    pf, issues = a.load_prices(), []
    src = {d["id"]: d for d in pf["documents"]}
    return [x for x in (a._norm_price(p, src, issues) for p in pf["prices"]) if x]


def test_vergili_motorin_turetme_denetimli():
    issues = []
    out = {t["year"]: t for t in a._derive_taxed(_norm(), a.load_conversions(), issues)}
    assert set(out) == {2015, 2017, 2018, 2019, 2020, 2021}
    assert out[2019]["low"] == __import__("pytest").approx((3.59 + 1.7418) * 1.18)
    assert out[2019]["region"].startswith("Türkiye") and out[2019]["key"] == "mazot:lt"
    # 2016: raporun ÖTV tutarı yıl ortalamasıyla uyuşmuyor (İstanbul nihai fiyattan %4,2 sapma): türetilmez, gerekçe yazılır
    assert any("epdk-2016" in i["price_id"] and "sapma" in i["reason"] for i in issues)


def test_vergi_turetme_denetim_fiyati_olmadan_yapilmaz():
    conv = a.load_conversions()
    t = dict(conv["fuel_taxes"][0], check_price_id="yok")
    issues = []
    assert a._derive_taxed(_norm(), {"fuel_taxes": [t]}, issues) == [] and "denetim fiyatı yok" in issues[0]["reason"]
    t = dict(conv["fuel_taxes"][0], tolerance_pct=0.0001)
    issues = []
    assert a._derive_taxed(_norm(), {"fuel_taxes": [t]}, issues) == []
