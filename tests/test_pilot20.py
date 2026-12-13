import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _yukle(ad):
    spec = importlib.util.spec_from_file_location(ad, ROOT / "scripts" / f"{ad}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_kunye_esle_kisa_kelime_sinirli_rpa_haric():
    p = _yukle("pilot20")
    k = [{"baslik": "Cornelian cherry genotypes", "konular": []}, {"baslik": "Corn yield under drip", "konular": []},
         {"baslik": "Continuous Auditing", "konular": ["Robotic Process Automation Applications"]},
         {"baslik": "Mısırda verim", "konular": []}]
    assert [x["baslik"] for x in p.kunye_esle(k, ["corn", "mısır"])] == ["Corn yield under drip", "Mısırda verim"]
    assert p.kunye_esle(k, ["robot", "automation"]) == []


def test_pilotlar_yirmi_ve_tekil():
    p = _yukle("pilot20")
    assert [x[0] for x in p.PILOTLAR] == list(range(1, 21))
    assert len({x[1] for x in p.PILOTLAR}) == 20


def test_maliyet_degerleri_birimli_ve_kayip_yuzdesi_alintisi_kisa():
    m = _yukle("pilot20_maliyet")
    d = m.degerler("Wheat production cost was 1018.92 TL da-1 in 2022. Postharvest loss was 25% in tomato. The weather was nice.")
    assert len(d) == 2 and all(len(x["alinti"]) <= 300 for x in d)
    assert m.degerler("The cost was high.") == []


def test_karttaki_durum_maliyet_sorusunda_ekonomik_deger_ister():
    p = _yukle("pilot20")
    k = {"gorev_id": "g", "adimlar": [{"adim": "cerceve", "durum": "tamam"}], "motor_gunlugu": {},
         "sonuc": {"ekonomi": {"sonuclar": {"Konya/wheat": {"hesaplandi": False, "neden": ["Maliyet hesaplanamadı"]}}}}}
    soru = {"soru": "s", "motorlar": ["ekonomi"]}
    olcum = {"sure_sn": 1, "bellek_mb": 1}
    _, durum, _ = p.kart(5, "Buğday", soru, k, olcum, 0, okunan=1)
    assert durum == "kısmi"
    _, durum, _ = p.kart(5, "Buğday", soru, k, olcum, 0, okunan=1, maliyet=[{"yil": 2023}])
    assert durum == "tamamlandı"
    _, durum, _ = p.kart(5, "Buğday", soru, k, olcum, 0, okunan=0, maliyet=[{"yil": 2023}])
    assert durum == "kısmi"
    # maliyet sorusu olmayan pilotta (12 toprak) ekonomi motoru çalışsa da ekonomik değer şart değil
    _, durum, _ = p.kart(12, "Toprak", soru, k, olcum, 0, okunan=1)
    assert durum == "tamamlandı"


def test_acik_kesif_sadelestirir_ozet_metnini_atar_turkiye_ve_olculmus_once():
    k = _yukle("pilot20_kesif")
    uzun = "x" * 500
    sonuc = {"ozet": {"deneme": 4, "erisilemedi": 1, "ilgili_yayin": 2, "turkiye_adresli": 1},
             "adaylar": [
                 {"baslik": "Yabancı", "ozet": "ÖZET METNİ", "doi": "10.1/a", "ulkeler": ["US"],
                  "cozumler": [{"cumle": uzun, "tur": "ölçülmüş etki"}],
                  "puan": {"turkiye": False, "olculmus": 3, "cozum_cumlesi": 3, "sorun_terimi": 2}},
                 {"baslik": "Türkiye", "ozet": "ÖZET", "doi": "10.1/b", "ulkeler": ["TR"],
                  "cozumler": [{"cumle": "Verim %12 arttı.", "tur": "ölçülmüş etki"}],
                  "puan": {"turkiye": True, "olculmus": 1, "cozum_cumlesi": 1, "sorun_terimi": 1}},
                 {"baslik": "Cümlesiz", "cozumler": [], "puan": {}}],
             "editor_bakabilir": {"DergiPark": {"tr": "https://dergipark.org.tr/tr/search?q=x", "en": "e"}}}
    g = {"gorev_id": "arg-1", "konu": "ekonomi", "urun": "wheat", "kapsam": "Konya", "eksik": "Gübre miktarı",
         "oncelik": "P1", "puan": 80, "talep_edenler": "[]"}
    s = k.sadelestir(g, sonuc, 12.5)
    assert [a["baslik"] for a in s["adaylar"]] == ["Türkiye", "Yabancı"]
    assert "ozet" not in s["adaylar"][0] and len(s["adaylar"][1]["alintilar"][0]["cumle"]) == 300
    assert s["publish_enabled"] is False and "talep_edenler" not in s["gorev"]
    b = k.bolum(s)
    assert b.startswith(k.ISARET) and "https://doi.org/10.1/b" in b and "dergipark.org.tr/tr/search?q=x" in b
    assert "ÖZET" not in b and "doğrulanacak bilgi adayı" in b.lower()


def test_acik_kesif_ayni_gorevi_iki_pilota_vermez(tmp_path):
    import sqlite3
    k = _yukle("pilot20_kesif")
    db = tmp_path / "k.sqlite"
    c = sqlite3.connect(db)
    c.execute("CREATE TABLE gorevler (gorev_id, talep_edenler, urun, puan, konu, kapsam, eksik)")
    c.executemany("INSERT INTO gorevler VALUES (?,?,?,?,?,?,?)",
                  [("a", '["s1","s2"]', "milk", 90, "ekonomi", "TR", "x"), ("b", '["s1"]', "milk", 50, "su", "TR", "x"),
                   ("c", '["s3"]', "milk", 70, "ekonomi", "TR", "x"), ("d", '["s3"]', None, 10, "yem", "TR", "x")])
    c.commit()
    c.close()
    assert k.gorev_sec(str(db), "s1")["gorev_id"] == "a"
    assert k.gorev_sec(str(db), "s1", {"a"})["gorev_id"] == "b"
    assert k.gorev_sec(str(db), "s2", {"a"}) is None
    assert k.gorev_sec(str(db), "s1", (), ("su",))["gorev_id"] == "b"  # pilot konusu puandan önce
    # aynı arama imzası (konu, ürün, kapsam) başka pilotta kullanıldıysa farklı görevle de tekrarlanmaz
    a = k.gorev_sec(str(db), "s1")
    assert k.gorev_sec(str(db), "s3", {a["gorev_id"], k.imza(a)})["gorev_id"] == "d"
    # pilot konusunda görev yoksa konu dışı göreve düşülmez; pilot başlığı aranır
    assert k.gorev_sec(str(db), "s1", (), ("bilim",)) is None
    assert k.konu_gorevi(17, "TAGEM araştırmaları")["eksik"] == "TAGEM araştırmaları"


def test_acik_kesif_genel_eksik_metninde_konu_aranir():
    k = _yukle("pilot20_kesif")
    g = {"konu": "robotların Türkiye fiyatı ve servis ağı", "urun": None, "kapsam": "Türkiye",
         "eksik": "bu konu için uzman motor ya da veri yok"}
    assert k.arama_sorunu(g) == "robotların Türkiye fiyatı ve servis ağı"
    h = dict(g, konu="Türkiye saha görüntü veri seti")
    assert k.imza(g) != k.imza(h)
    assert k.arama_sorunu({"konu": "ekonomi", "eksik": "Gübre: kullanım miktarı kaynağı bulunamadı"}).startswith("Gübre")
