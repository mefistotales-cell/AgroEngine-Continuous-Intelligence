"""Hayvancılık hesap, akıl yürütme ve ayrıştırıcı. Ağ yok."""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from app.hayvancilik import (
    fao_kayit, gecerli, gkgm_ozet_cumlesi, il_yem_satiri, maliyet_metni, tek_sayi, usk_fiyat_tablosu,
    usk_parite_tablosu, usk_yem_fiyatlari, yukle,
)
from app.hayvancilik_akil import belirsizlik, celiskiler, donem_aylari, parite_karsilastir, sor
from app.hayvancilik_hesap import (
    besin_maliyeti, birim_donustur, doviz_cevir, endeksle, kiyas, litre_basi_maliyet, sagp, sut_yem_paritesi,
)

ROOT = Path(__file__).resolve().parents[1]
ERISIM = "2026-12-09"
FIYAT_HTML = """
<html><head><script type="application/ld+json">{"dateModified":"2026-01-14T10:04:33+00:00"}</script></head>
<body><table>
<tr><td>DÖNEM</td><td>ÇİĞ SÜT TAVSİYE FİYATI</td></tr>
<tr><td>2026 YILI</td><td>TL/litre</td></tr>
<tr><td>1 Ocak – 21 Ocak</td><td>19,60*</td></tr>
<tr><td>22 Ocak - 30 Nisan</td><td>22,22*</td></tr>
<tr><td>1 Mayıs – 30 Haziran</td><td>2,80 – 2,90</td></tr>
</table></body></html>
"""
PARITE_HTML = """
<html><time datetime="2020-04-21T09:39:04+00:00"></time>
<table><tr><th>YIL</th><th>PARİTE (Destek Hariç)</th></tr>
<tr><td>Ocak 2026</td><td>1,36</td></tr>
<tr><td>Şubat 2026</td><td>1,33</td></tr>
<tr><td>Ocak-Şubat 2020</td><td>1,46</td></tr>
<tr><td>Ekim 2026</td><td></td></tr>
</table></html>
"""
YEM_HTML = """
<html><table><caption>Süt Yemi Fiyatı 2026 (TL/Kg) (19 HP’li)</caption>
<tr><td></td><td>Süt Yemi Fiyatı 2026 (TL/Kg) (19 HP’li)</td></tr>
<tr><td>Ocak</td><td>16.34</td></tr>
<tr><td>Ekim</td><td></td></tr>
</table>
<table><caption>Mısır Silajı Fiyatı 2026 (TL/Kg)</caption>
<tr><td>Ocak</td><td>4.48</td></tr>
</table></html>
"""
EYLUL = """
EYLÜL - 2026 DÖNEMİ
TÜM BÖLGELERE GÖRE 1 LİTRE ÇİĞ SÜT ÜRETİM MALİYETİ
SÜT VERİMİ ( LT/ GÜN ) 20
Yem Gideri (Sağılan İnek)
60,44
3
28,53
Diğer Giderler (İşçilik, Yakıt, Su, Elektrik, Sağlık, Tohum, Sigorta, Faiz, Amortisman vb.)
39,56
215,03
GELİR TOPLAM 80,00
ÇİĞ SÜT ÜRETİM MALİYETİ 23,18 TL/Litre
Maliyetlere devlet destekleri dahil edilmemiştir.
10 baş ve üzeri
"""
SUT = {
    "id": "sut_maliyeti",
    "soru": "Türkiye'de süt üretim maliyeti neden yüksek?",
    "alt": [
        {"id": "litre", "zorunlu": True, "slot": "turkiye_durumu", "filtre": {"gosterge": "litre_maliyeti"}, "bos": "maliyet yok"},
        {"id": "neden", "zorunlu": True, "slot": "uygulanabilir_secenekler", "filtre": {"gosterge": "neden_mekanizma"}, "bos": "neden kaydı yok"},
        {"id": "bilim", "zorunlu": True, "slot": "bilimsel_kanit", "filtre": {"gosterge": "bilimsel_kanit"}, "bos": "makale yok"},
        {"id": "dunya", "zorunlu": False, "slot": "dunya_ornekleri", "filtre": {"gosterge": "fiyat"}, "bos": "dünya yok"},
        {"id": "etki", "zorunlu": False, "slot": "ekonomik_etki", "filtre": {"gosterge": "yok"}, "bos": "etki yok"},
    ],
}


def _k(**fazla):
    temel = dict(kayit_id="hv-abc", kaynak_url="https://ornek.test/a", yayin_tarihi="2026-01-01", erisim_tarihi=ERISIM,
                 ulke="Türkiye", il="", tur="sigir", kalem="süt", gosterge="litre_maliyeti", donem="2026-01",
                 deger="20.04", birim="TL/L", kanit_duzeyi="K2", olcum_turu="hesap", lisans="doğrulanamadı",
                 lisans_url="", koken_id="usk", yontem="kapsam", alinti="20,04", aciklama="", bayrak="")
    temel.update(fazla)
    return temel


def test_tek_sayi_araligi_bolmez_ve_turkce_ayiraci_okur():
    assert tek_sayi("19,60*") == "19.60"
    assert tek_sayi("2,80 – 2,90") is None
    assert tek_sayi("16.34") == "16.34"
    assert tek_sayi("") is None


def test_fiyat_parite_ve_yem_tablosu():
    fiyat, atlanan = usk_fiyat_tablosu(FIYAT_HTML, url="https://ulusalsutkonseyi.org.tr/fiyat", erisim=ERISIM)
    assert atlanan == 1
    assert [k["deger"] for k in fiyat] == ["19.60", "22.22"]
    assert fiyat[0]["yayin_tarihi"] == "2026-01-14"
    assert fiyat[0]["olcum_turu"] == "hesap" and fiyat[0]["koken_id"] == "usk"
    parite = usk_parite_tablosu(PARITE_HTML, url="https://ulusalsutkonseyi.org.tr/parite", erisim=ERISIM)
    assert [k["donem"] for k in parite] == ["2026-01", "2026-02", "Ocak-Şubat 2020"]
    assert parite[0]["yayin_tarihi"] == "2020-04-21"
    yem = usk_yem_fiyatlari(YEM_HTML, url="https://ulusalsutkonseyi.org.tr/yem", erisim=ERISIM)
    assert {(k["gosterge"], k["donem"], k["deger"]) for k in yem} == {
        ("sut_yemi_fiyati", "2026-01", "16.34"), ("yem_fiyati", "2026-01", "4.48")}


def test_maliyet_metni_ara_toplami_ayirir_ve_karisik_bolgeyi_yazmaz():
    kayit = maliyet_metni(EYLUL, url="https://ulusalsutkonseyi.org.tr/eylul.pdf", erisim=ERISIM, donem="2026-09")
    by = {k["gosterge"]: k["deger"] for k in kayit}
    assert by["litre_maliyeti"] == "23.18"
    assert by["yem_gideri_tl_gun"] == "328.53"
    assert by["sut_verimi_lt_gun"] == "20"
    assert "Devlet destekleri dahil değil" in kayit[0]["yontem"]
    assert maliyet_metni("MALİYET 1,71 MALİYET 2,10", url="https://ulusalsutkonseyi.org.tr/x.pdf", erisim=ERISIM, donem="2019-09") == []


def test_gkgm_cumlesi_ve_il_satiri_reklam_degil():
    metin = ("Gıda ve Kontrol Genel Müdürlüğü verilerine göre Türkiye’nin karma yem üretimi 2025 yılında 30,7 milyon "
             "tona ulaşarak bir önceki yıla göre %4,8 oranında artış göstermiştir. Avrupa liderliği bu cümlede yok.")
    kayit = gkgm_ozet_cumlesi(metin, url="https://yem.org.tr/105.pdf", erisim=ERISIM, yayin_notu="Sayı 105, Nisan 2026.")
    assert kayit[0]["deger"] == "30700000"
    assert kayit[0]["koken_id"] == "gkgm" and kayit[0]["kanit_duzeyi"] == "K3"
    assert gkgm_ozet_cumlesi("takimya.com POLISPEC NIR reklam metni 30,7 milyon", url="https://yem.org.tr/105.pdf", erisim=ERISIM, yayin_notu="") == []
    satir = "ADANA 842.520 72.811 65.662 980.993 89.845 381.055 319.215 790.115 12.883 1.783.991 5,80"
    il = il_yem_satiri(satir, url="https://yem.org.tr/105.pdf", erisim=ERISIM, yil="2025",
                       kaynak_satiri="Kaynak : Gıda ve Kontrol Genel Müdürlüğü kayıtları")
    assert il[0]["il"] == "ADANA" and il[0]["deger"] == "842520"
    assert il_yem_satiri("AKDENİZ " + " ".join(satir.split()[1:]), url="https://yem.org.tr/105.pdf", erisim=ERISIM, yil="2025",
                         kaynak_satiri="Kaynak : Gıda ve Kontrol Genel Müdürlüğü kayıtları") == []
    assert il[-1]["birim"] == "yuzde" and il[-1]["deger"] == "5.80"
    assert il_yem_satiri(satir, url="https://yem.org.tr/105.pdf", erisim=ERISIM, yil="2025", kaynak_satiri="kaynak yok") == []


def test_faostat_kokeni_bayraga_gore_ayrilir():
    ortak = dict(erisim=ERISIM, yayin="2025-12-31")
    resmi = fao_kayit({"Area Code": "223", "Area": "Türkiye", "Item Code": "882", "Item": "Raw milk of cattle",
                       "Element Code": "5510", "Element": "Production", "Year": "2023", "Unit": "t",
                       "Value": "1000.5", "Flag": "A", "Note": ""}, domain="qcl", **ortak)
    assert resmi["koken_id"] == "tuik" and resmi["kanit_duzeyi"] == "K3" and resmi["olcum_turu"] == "olcum"
    assert resmi["deger"] == "1000.5"
    tahmin = fao_kayit({"Area Code": "223", "Area": "Türkiye", "Item Code": "882", "Item": "Raw milk of cattle",
                        "Element Code": "5510", "Year": "2023", "Unit": "t", "Value": "1", "Flag": "E"}, domain="qcl", **ortak)
    assert tahmin["koken_id"] == "fao-tahmin" and tahmin["olcum_turu"] == "tahmin"
    hollanda = fao_kayit({"Area Code": "150", "Area": "Netherlands (Kingdom of the)", "Item Code": "882",
                          "Item": "Raw milk of cattle", "Element Code": "5510", "Year": "2023", "Unit": "t",
                          "Value": "2", "Flag": "A"}, domain="qcl", **ortak)
    assert hollanda["koken_id"] == "ulusal-resmi-hollanda" and hollanda["ulke"] == "Hollanda"
    irlanda = fao_kayit({"Area Code": "104", "Area": "Ireland", "Item Code": "882", "Item": "Raw milk of cattle",
                         "Element Code": "5510", "Year": "2023", "Unit": "t", "Value": "3", "Flag": "A"}, domain="qcl", **ortak)
    assert irlanda["koken_id"] == "ulusal-resmi-irlanda"
    model = fao_kayit({"Area Code": "223", "Area": "Türkiye", "Item Code": "5058", "Item": "Enteric Fermentation",
                       "Element Code": "723113", "Year": "2022", "Unit": "kt", "Value": "3", "Flag": "A",
                       "Source": "FAO TIER 1", "Source Code": "3050"}, domain="emisyon", **ortak)
    assert model["olcum_turu"] == "model" and model["koken_id"] == "fao-tier1" and model["kanit_duzeyi"] == "K4"
    ticaret = fao_kayit({"Area Code": "223", "Area": "Türkiye", "Item Code": "236", "Item": "Soya beans",
                         "Element Code": "5610", "Year": "2024", "Unit": "t", "Value": "4", "Flag": "X",
                         "Note": "Estimated data using trading partners database"}, domain="trade", **ortak)
    assert ticaret["olcum_turu"] == "tahmin" and ticaret["koken_id"] == "faostat-dis"
    assert fao_kayit({"Area Code": "223", "Item Code": "882", "Element Code": "5510", "Year": "1999", "Unit": "t",
                      "Value": "1", "Flag": "A"}, domain="qcl", **ortak) is None
    assert fao_kayit({"Area Code": "223", "Item Code": "882", "Element Code": "5510", "Year": "2020", "Unit": "t",
                      "Value": "", "Flag": "M"}, domain="qcl", **ortak) is None


def test_hesap_eksik_girdide_susar_ve_turleri_karistirmaz():
    parite = sut_yem_paritesi("22.22", "16.34", sut_birim="TL/L", yem_birim="TL/kg")
    assert parite["deger"] == "1.36"
    assert sut_yem_paritesi("1", "1", sut_birim="USD/L", yem_birim="TL/kg")["durum"] == "karsilastirilamaz"
    eksik = litre_basi_maliyet(yem_tl_gun="298.25", diger_tl_gun=None, gelir_tl_gun="70", sut_lt_gun="20", kapsam="deneme")
    assert eksik["durum"] == "kanit_gerekli" and "diger_tl_gun" in eksik["eksik"]
    tam = litre_basi_maliyet(yem_tl_gun="298.25", diger_tl_gun="172.55", gelir_tl_gun="70", sut_lt_gun="20",
                             kapsam="USK Ocak 2026, 10 baş ve üzeri, destek ayrı")
    assert tam["deger"] == "20.04"
    besin = besin_maliyeti("16.34")
    assert besin["kalemler"]["km"]["durum"] == "kanit_gerekli"
    assert besin_maliyeti("10", km_orani="0.5")["kalemler"]["km"]["deger"] == "20.00"
    assert birim_donustur("2", "t", "kg")["deger"] == "2000"
    assert birim_donustur("1", "L", "kg")["durum"] == "karsilastirilamaz"
    assert endeksle("100", None, "100", ayni_endeks=True)["durum"] == "kanit_gerekli"
    assert endeksle("110", "110", "100", ayni_endeks=False)["durum"] == "karsilastirilamaz"
    assert doviz_cevir("10", None, yon="bolen")["durum"] == "kanit_gerekli"
    assert sagp("10", None)["durum"] == "karsilastirilamaz"
    assert "SAGP" in sagp("10", None)["neden"]
    a, b = _k(olcum_turu="olcum", deger="10"), _k(olcum_turu="tahmin", deger="12")
    assert kiyas(a, b)["durum"] == "karsilastirilamaz"


def test_ucgenleme_celiski_ve_pilot_durumu():
    assert donem_aylari("2026: 22 Ocak - 30 Nisan") == {"2026-01", "2026-02", "2026-03", "2026-04"}
    assert donem_aylari("2026: 1 Ocak – 21 Ocak") == {"2026-01"}
    tuik = _k(kayit_id="hv-1", koken_id="tuik", olcum_turu="olcum", kanit_duzeyi="K1", deger="10", gosterge="fao_uretim")
    fao = _k(kayit_id="hv-2", koken_id="tuik", olcum_turu="olcum", kanit_duzeyi="K3", deger="10", gosterge="fao_uretim",
             kaynak_url="https://www.fao.org/faostat/en/#data/QCL")
    assert belirsizlik([tuik, fao], []) == "orta"
    baska = _k(kayit_id="hv-3", koken_id="ulusal-resmi-almanya", ulke="Almanya", olcum_turu="olcum", deger="11",
               gosterge="fao_uretim")
    assert belirsizlik([tuik, baska], []) == "orta"
    ikinci = _k(kayit_id="hv-3b", koken_id="usk", ulke="Türkiye", olcum_turu="olcum", deger="10", gosterge="fao_uretim")
    assert belirsizlik([tuik, ikinci], []) == "yuksek"
    ters = _k(kayit_id="hv-4", koken_id="usk", olcum_turu="olcum", deger="9", gosterge="fao_uretim")
    celiski = celiskiler([tuik, ters])
    assert celiski[0]["turu"] == "bagimsiz_celiski"
    assert belirsizlik([tuik, ters], celiski) == "celiskili"
    ayni = celiskiler([tuik, _k(kayit_id="hv-5", koken_id="tuik", olcum_turu="olcum", deger="8", gosterge="fao_uretim")])
    assert ayni[0]["turu"] == "ayni_koken"
    reklam = _k(kanit_duzeyi="reklam", deger="1")
    assert celiskiler([reklam, tuik]) == []
    bos = sor(SUT, [])
    assert bos["durum"] == "veri_yok"
    assert all(s["durum"] == "kanıt gerekli" for s in bos["alti_soru"])
    assert all(s["durum"] == "kanıt gerekli" for s in bos["kok_neden"])
    dolu = sor(SUT, [_k()])
    assert dolu["durum"] == "kismi"
    assert "neden" in dolu["zorunlu_eksik"] and "bilim" in dolu["zorunlu_eksik"]
    assert dolu["uyari"].startswith("Bu metin yem formülü")
    assert dolu["alt_sorular"][0]["atif"] == ["https://ornek.test/a"]


def test_parite_kontrolu_formul_kaniti_saymaz():
    kayitlar = [
        _k(gosterge="sut_yem_paritesi", donem="2026-01", deger="1.36", birim="kg/L"),
        _k(kayit_id="hv-y", gosterge="sut_yemi_fiyati", donem="2026-01", deger="16.34", birim="TL/kg"),
        _k(kayit_id="hv-a", gosterge="cig_sut_tavsiye_fiyati", donem="2026: 1 Ocak – 21 Ocak", deger="19.60", birim="TL/L"),
        _k(kayit_id="hv-b", gosterge="cig_sut_tavsiye_fiyati", donem="2026: 22 Ocak - 30 Nisan", deger="22.22", birim="TL/L"),
    ]
    sonuc = parite_karsilastir(kayitlar, ay="2026-01")
    assert sonuc["durum"] == "hesap"
    assert "formül kanıtı değildir" in sonuc["neden"]
    yakin = [o for o in sonuc["oranlar"] if o["yakin"]]
    assert len(yakin) == 1 and yakin[0]["sut_deger"] == "22.22"


def test_config_kapali_ve_kayit_dosyasi_semaya_uyar():
    jsonschema = pytest.importorskip("jsonschema")  # üretim intake işinde kurulu değil; şema testi PR testlerinde koşar
    config = json.loads((ROOT / "config/hayvancilik.json").read_text(encoding="utf-8"))
    assert config["publish_enabled"] is False
    jsonschema.validate(config, json.loads((ROOT / "config/schemas/hayvancilik.schema.json").read_text(encoding="utf-8")))
    taksonomi = json.loads((ROOT / "config/hayvancilik_taksonomi.json").read_text(encoding="utf-8"))
    assert taksonomi["publish_enabled"] is False
    assert len(taksonomi["alanlar"]) == 22
    assert len(taksonomi["sorunlar"]) == 19
    assert len(taksonomi["pilotlar"]) == 20
    konu = sum(len(a["alt"]) for a in taksonomi["alanlar"]) + 19 + 20
    assert konu == taksonomi["sayim"]["konu"]
    kayitlar = yukle(ROOT / "datasets/hayvancilik/kayitlar.jsonl")
    assert kayitlar
    for kayit in kayitlar:
        gecerli(kayit)
        assert kayit["koken_id"] != "reklam"
    manifest = json.loads((ROOT / "datasets/hayvancilik/manifest.json").read_text(encoding="utf-8"))
    assert manifest["publish_enabled"] is False
    govde = (ROOT / "datasets/hayvancilik/kayitlar.jsonl").read_bytes()
    import hashlib
    assert hashlib.sha256(govde).hexdigest() == manifest["sha256"]
    rapor = sor(config["pilotlar"][0], kayitlar)
    assert rapor["durum"] == "kismi"
    assert rapor["kayit_sayisi"] > 0
    assert any(a["durum"] == "kayitli" and a["atif"] for a in rapor["alt_sorular"])
