"""Uygulanabilirlik dosyası: benzer denemeler, hazinedeki bilgi, Türkiye üretimi ve iklimi (ağ yok, gerçek TÜİK verisi)."""
from __future__ import annotations

import re

import pytest

from app import knowledge, multilingual_pilot as mp, uygulanabilirlik as u
from app.engine_registry import LAYERS
from app.hafiza import Hafiza

SONUC = "Drip irrigation of cotton was tested in field plots over two seasons in a dry region with sandy soil and saline water. " * 2 + \
        "Drip irrigation increased cotton yield by 12% compared with furrow irrigation."


def _yayin(doi, baslik, ozet=SONUC, **ek):
    return {"baslik": baslik, "ozet": ozet, "doi": doi, "kimlik": doi, "ulkeler": ["ES"], "acik_kopyalar": [], "acik_erisim": True,
            "dil": "en", "yil": 2022, "dergi": "Irrigation Science", "lisans": None, "url": None, **ek}


def _saglayici(monkeypatch, *yayinlar):
    monkeypatch.setattr(mp, "SAGLAYICILAR", {"openalex": lambda ist, q, n, dil=None: list(yayinlar), "europepmc": lambda ist, q, n, dil=None: []})


def test_arama_metni_genel_sozcukleri_atar():
    assert u.V2_KATMAN in LAYERS
    assert u.arama_metni("Effects of Subsurface Drip Irrigation on Cotton Yield: A Field Study") == "subsurface drip irrigation cotton yield"


@pytest.mark.parametrize("metin, beklenen", [
    ("applied 35 kg N ha-1", "hektara 35 kg = dekara 3,5 kg"),
    ("from 240 to 340 kg ha⁻¹", "hektara 240 kg = dekara 24 kg; hektara 340 kg = dekara 34 kg"),
    ("38.7 ± 20.8 kg N ha-1", "hektara 38,7 kg = dekara 3,87 kg"),
    ("yield rose by 4.6 Mg ha−1", "hektara 4,6 ton = dekara 460 kg"),
    ("1,250 kg/ha of grain", "hektara 1250 kg = dekara 125 kg"),
    ("12 kg per plant", ""),
])
def test_hektar_dekara_cevrilir(metin, beklenen):
    assert u.dekar_karsiligi(metin) == beklenen


def test_urunler_turkce_ve_ingilizce_adla_bulunur():
    assert u.urunler("maize and cotton") == ["mısır", "pamuk"] and u.urunler("Silajlık mısır tarlası") == ["silajlık mısır"]
    assert u.urunler("Citrus orchards") == ["narenciye"] and u.urunler("süt sığırı") == []


def test_turkiye_haritasi_resmi_veriden():
    uretim, yagis = u.turkiye_haritasi("cotton fields")
    assert uretim["kaynak"] == u.TUIK and "Şanlıurfa yüzde" in uretim["metin"] and "ortalama verim dekara" in uretim["metin"]
    assert "Çukurova" not in uretim["metin"], "bütün Türkiye anlatılır, bir yöreye ayrıca yer verilmez"
    assert re.search(r"\d,\d milyon ton pamuk", uretim["metin"])
    assert yagis["kaynak"] == u.CHIRPS and re.search(r"Şanlıurfa \d{3} mm", yagis["metin"])
    assert u.turkiye_haritasi("salmon farming") == []
    assert [u.buyukluk(v) for v in (8_500_000, 2_000_000, 84_300, 950)] == ["8,5 milyon ton", "2 milyon ton", "84 bin ton", "950 ton"]


def test_benzer_deneme_konuya_yakin_ve_sonuc_bildiren_yayindir(monkeypatch):
    _saglayici(monkeypatch, _yayin("10.1/a", "Drip irrigation for cotton in Spain"), _yayin("10.1/ana", "Drip irrigation in cotton"),
               _yayin("10.1/b", "Hyperspectral imaging of wheat"), _yayin("10.1/c", "Drip irrigation of cotton: a protocol", ozet="Too short."),
               _yayin("10.1/d", "Drip irrigation of cotton: a survey", ozet="This paper describes the drip irrigation of cotton in general terms. " * 6))
    b = u.benzer_denemeler("drip irrigation cotton", object(), {"https://doi.org/10.1/ana"})
    assert [x["kaynak"] for x in b] == ["https://doi.org/10.1/a"] and b[0]["ulkeler"] == "ES" and b[0]["tur"] == "bağlantılı araştırma"
    assert u.benzer_denemeler("cotton", object()) == []


def test_uzun_aramada_uc_ortak_sozcuk_aranir(monkeypatch):
    _saglayici(monkeypatch, _yayin("10.1/a", "Drip irrigation of cotton with saline water"), _yayin("10.1/b", "Cotton response to drip lines"))
    b = u.benzer_denemeler("subsurface drip irrigation cotton saline water yield", object())
    assert [x["kaynak"] for x in b] == ["https://doi.org/10.1/a"]


def test_uzun_metnin_basi_ve_sonu_kalir():
    m = u._metin("Konu pamuk sulamasıdır. " + "Ara bilgi verildi. " * 200 + "Verim arttı.", 600)
    assert m.startswith("Konu pamuk") and m.endswith("Verim arttı.") and "[…]" in m and len(m) < 700


def test_dosya_numarali_ve_ag_hatasina_dayanikli(monkeypatch, tmp_path):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [knowledge.entry("research", f"doi:{i}", {"title": f"Cotton drip irrigation {i}", "subjects": ["cotton"], "year": 2020, "finding": f, "location": "-",
                                                                  "design": "d"}, [f"https://doi.org/10.5/{i}"], "science")
                         for i, f in enumerate(("Drip irrigation increased cotton yield by 9%.", "künye: bulgu metni okunmadı"))], "2026-12-22")
    ana = [u.ana_arastirma({"baslik": "Drip irrigation in cotton", "yil": 2026, "ozet": "We applied 120 kg N ha-1.", "ulkeler": "TR"}, "https://doi.org/10.1/ana")]
    assert "dekara 12 kg" in ana[0]["metin"] and ana[0]["ulkeler"] == "TR" and "dergi" not in ana[0]

    def kopuk(*a, **k):
        raise OSError("ağ yok")
    monkeypatch.setattr(u.cozum_kesfi, "kesfet", kopuk)
    d = u.dosya(ana, "pamuk", "drip irrigation cotton", Hafiza.ac(db))
    assert [k["no"] for k in d] == [1, 2, 3, 4, 5]
    assert [k["tur"] for k in d] == ["ana araştırma", "bağlantılı araştırma", "Türkiye üretimi", "Türkiye iklimi", "Türkiye senaryosu"]
    assert d[1]["kaynak"] == "https://doi.org/10.5/0", "bulgusu okunmamış künye yazıya girmez"
    assert d[4]["metin"].startswith("2 numaralı araştırmada pamuk veriminde ölçülen yüzde 9 artış")


@pytest.mark.parametrize("metin, baslik, beklenen", [
    ("Drip irrigation increased cotton yield by 12% compared with furrow irrigation.", "", ("pamuk", 12, 12)),
    ("Biochar enhanced the cotton lint yield by 8.0–15.8%, 9.3–13.9% in 2013 and 2014.", "", ("pamuk", 8, 15.8)),
    ("Straw incorporation increased the mean yield by 12% and 25%, respectively.", "Impact of wheat straw", ("buğday", 12, 25)),
    ("Marketable fruit yields were 20% higher under the cover.", "White plastic in tomato", ("domates", 20, 20)),
    ("Every 1% increase in rust severity reduced seed yield by 8.4%.", "Yield loss of lentil", None),
    ("Fertilizer increased maize yield by 30% compared with the unfertilized control.", "", None),
    ("The treatment increased cotton seed oil yield by 12%.", "", None),
    ("Compost increased the radish yield by 10%.", "Composting olive mill waste", ("turp", 10, 10)),
    ("Compost increased the cassava yield by 10%.", "Composting olive mill waste", None),
    ("The variety raised wheat and barley yield by 10%.", "", None),
    ("Mulching increased tomato yield by 64%.", "", None),
    ("Verim yüzde 12 arttı.", "Pamukta damla sulama", None),
])
def test_verim_artisi_yalniz_acik_ve_olagan_karsilastirmadan_okunur(metin, baslik, beklenen):
    e = u.verim_artisi(metin, baslik)
    assert (tuple(e.values()) if e else None) == beklenen


def test_turkiye_senaryosunu_kod_hesaplar():
    """"Uygulansa ne olur" sorusunun sayısı: araştırmadaki oran Türkiye'nin verimine ve hasat alanına uygulanır."""
    k = [{"no": 1, "tur": "ana araştırma", "baslik": "Drip irrigation", "metin": "Drip irrigation increased cotton yield by 10%.", "kaynak": "x"}]
    h = u._harita(str(u.MEDAS))["pamuk"]
    s = u.turkiye_senaryosu(k, "pamuk")
    ort = 1000 * h["toplam"] / h["hasat"]
    assert s["tur"] == "Türkiye senaryosu" and s["kaynak"] == u.TUIK
    assert f"(dekara {ort:.0f} kilogram) oranlanırsa dekara {ort / 10:.0f} kilogram ek ürün eder" in s["metin"]
    assert f"toplam üretim artışı {u.buyukluk(h['toplam'] * .01)}, dörtte birine yayılması hâlinde {u.buyukluk(h['toplam'] * .025)} olur" in s["metin"]
    assert u.turkiye_senaryosu(k, "buğday") is None, "konunun dışındaki ürün için senaryo kurulmaz"
    assert u.turkiye_senaryosu([{**k[0], "tur": "Türkiye üretimi"}], "pamuk") is None


def test_urunun_genel_adi_butun_cesitlerini_toplar_ve_uzun_ad_onceliklidir():
    h = u._harita(str(u.MEDAS))
    assert h["buğday"]["toplam"] > h["makarnalık buğday"]["toplam"] > 0, "durum buğdayı buğday toplamının içindedir"
    assert u.urunler("lemon balm oil") == ["melisa"] and u.urunler("sour cherry") == ["vişne"] and u.urunler("yields rose to 5%") == []
    assert u.urunler("lemon balm and lemon") == ["melisa", "limon"]


def test_bagimsiz_ikinci_kaynak_ve_dis_ticaret(tmp_path):
    """TÜİK tek başına kalmaz: iki kaynak ayrışıyorsa aralık, uyuşuyorsa uyuştuğu yazılır; aktarma sayı ikinci kaynak sayılmaz."""
    yil, tuik = u._harita(str(u.MEDAS))["buğday"]["yil"], u._harita(str(u.MEDAS))["buğday"]["toplam"]
    db, t = tmp_path / "a.duckdb", u.ticaret_aynasi
    psd = [("USDA PSD", k, "Türkiye", f"{yil}/{yil - 1999}", "Production", str(v), "(1000 MT)", g) for k, v, g in
           (("wheat", 1, "1"), ("wheat", tuik / 1000 * .9, "2"), ("maize", u._harita(str(u.MEDAS))["mısır"]["toplam"] / 1000, "1"), ("orange", 1300, "1"))]
    tic = [(t.KAYNAK, "tomato", b, "2025", o, v, "ton", "1") for b, o, v in
           ((t.BOLGE_DUNYA, t.TR_BILDIRIM, "402000"), (t.BOLGE_ORTAK, t.TR_BILDIRIM, "232000"), (t.BOLGE_ORTAK, t.ALICI_BILDIRIM, "150000"))]
    with u.open_archive_db(str(db)) as c:
        c.execute("CREATE TABLE open_data_records (source VARCHAR, subject VARCHAR, region VARCHAR, period VARCHAR, measure VARCHAR, value VARCHAR, unit VARCHAR, first_seen VARCHAR, series VARCHAR)")
        c.executemany("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?)", [(*s, s[1] + s[2] + s[4]) for s in psd + tic])
    ikinci = u.bagimsiz(db)
    bugday = u.turkiye_haritasi("wheat", ikinci=ikinci)
    assert [k["tur"] for k in bugday] == ["Türkiye üretimi", "Türkiye üretimi, ikinci kaynak", "Türkiye iklimi"]
    assert "yüzde 10 fark var" in bugday[1]["metin"] and "arasında verilebilir" in bugday[1]["metin"] and bugday[1]["kaynak"] == u.USDA
    assert "uyuşuyor" in u.turkiye_haritasi("maize", ikinci=ikinci)[1]["metin"]
    domates = u.turkiye_haritasi("tomato", ikinci=ikinci)[1]
    assert domates["tur"] == "Türkiye dış ticareti" and "402 bin ton domates ihraç" in domates["metin"] and "arada yüzde 35 fark var" in domates["metin"]
    assert len(u.turkiye_haritasi("orange", ikinci=ikinci)) == 2, "USDA portakalda TÜİK sayısını aktarır"
    assert u.bagimsiz(tmp_path / "yok.duckdb") is None and u.bagimsiz(None) is None


def test_ikinci_kaynak_okunurken_yapay_zeka_kullanimi_yazilabilir(tmp_path, monkeypatch):
    """Aynı süreçte okuma ve yazma bağlantısı çakışmaz: v0.7.11'de yazı masası bu çakışmayla yarıda kaldı."""
    import threading
    from app import model_router
    db, hata, bitti = str(tmp_path / "a.duckdb"), [], threading.Event()
    with u.open_archive_db(db) as c:
        c.execute("CREATE TABLE open_data_records AS SELECT 'USDA PSD' AS source, 'wheat' AS subject, 'Türkiye' AS region, '2024' AS period, 'Production' AS measure, "
                  "'1' AS value, '(1000 MT)' AS unit, '1' AS first_seen, i::VARCHAR AS series FROM range(20000) t(i)")
    monkeypatch.setenv("MODEL_USAGE_DB", db)
    monkeypatch.setattr(model_router.time, "sleep", lambda s: hata.append("bekledi"))

    def yazar():
        while not bitti.is_set():
            try:
                model_router.record("deneme", True)
            except Exception as h:  # noqa: BLE001
                hata.append(h)
    isler = [threading.Thread(target=yazar) for _ in range(3)]
    [i.start() for i in isler]
    for _ in range(15):
        u._bagimsiz.cache_clear()
        assert u.bagimsiz(db)["uretim"]
    bitti.set()
    [i.join() for i in isler]
    model_router.USAGE.clear()
    assert not hata, hata[:2]
