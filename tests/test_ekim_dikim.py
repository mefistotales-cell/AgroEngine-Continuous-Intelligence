"""Ekim/dikim takvimi: kaynaklı pencere, uydurma gün yok, öncelik akademik > JRC > TKK."""
from app.ekim_dikim import DISLAMA, ekim_girdisi, etc_takvimden, il_kapsami, sinifla_tkk, yukle


def test_tkk_aylari_aynen_ve_sinif_tutarli():
    data = yukle()
    assert data["publish_enabled"] is False
    assert data["oncelik"] == ["akademik", "resmi_rehber", "jrc", "tkk", "uzman_beyani"]
    assert all(s["ekim_sirasi"] == "belirsiz" for s in data["tkk"])
    assert all(s["ekim_sirasi"] == "belirsiz" for s in data["fao"])
    assert len(data["tkk"]) == 32
    for s in data["tkk"]:
        for anahtar, deger in sinifla_tkk(s).items():
            assert s[anahtar] == deger, (s["ilce"], s["urun"], anahtar)
    assert data["tkk"][1]["dikim_ay"] == "5-9" and data["tkk"][1]["hasat_ay"] == "9-10"


def _bul(ilce, urun):
    return next(s for s in yukle()["tkk"] if s["ilce"] == ilce and s["urun"] == urun)


def test_cok_yillik_dikim_ekim_sayilmaz():
    dis = [s for s in yukle()["tkk"] if s["durum"] == "disarida"]
    assert len(dis) == 10
    assert all(s["dislama_nedeni"] == DISLAMA and s["ekim_olarak_kullan"] is False for s in dis)
    assert _bul("Ödemiş", "Kiraz")["durum"] == "disarida"
    assert "hasat ayı 12" in _bul("Ödemiş", "Kiraz")["bayraklar"]
    assert "ürün adı Turuncu" in _bul("Mezitli", "Turuncu")["bayraklar"]
    assert ekim_girdisi("İzmir", "Kiraz")["katman"] is None


def test_supheli_satirlar_bayrakli_ama_duzeltilmedi():
    sal = _bul("Çukurova", "Salatalık")
    assert sal["dikim_ay"] == sal["hasat_ay"] == "3-4"
    assert "ekim ayı ile hasat ayı aynı" in sal["bayraklar"]
    assert "karışık ürün" in _bul("Karacabey", "Zeytin - Soğan")["bayraklar"]
    assert "karışık ürün" in _bul("Orhangazi", "Zeytin - Soğan")["bayraklar"]
    torbali = _bul("Torbalı", "Domates, Biber, Fasulye, Lahana")
    assert torbali["hasat_ay"] == "9-1"
    assert "hasat yıl aşıyor" in torbali["bayraklar"]
    pamuk = _bul("Seyhan", "Pamuk")
    assert pamuk["durum"] == "inceleme_gerekli" and pamuk["kanit"] == "ikincil/zayıf kanıt"


def test_karisik_satir_tek_urune_yazilmaz():
    g = ekim_girdisi("Bursa", "Domates")
    adlar = [s["urun"] for s in g["adaylar"]["tkk"]]
    assert adlar == ["Domates", "Domates"]
    sogan = ekim_girdisi("Bursa", "Soğan")
    assert sogan["katman"] != "tkk" and not sogan["adaylar"]["tkk"]


def test_jrc_bos_ve_fao_turkiye_yok():
    data = yukle()
    assert data["jrc_il"] == [] and data["jrc_ulke"] == []
    assert data["erisilemeyen"][0]["http"] == 403
    ulkeler = {r["ulke_tr"] for r in data["fao"]}
    assert ulkeler == {"Mısır", "Cezayir", "Fas", "Tunus", "Ürdün"}
    assert all(r["ulke_tr"] != "Türkiye" for r in data["fao"])
    for r in data["fao"]:
        assert r["kaynak_url"].startswith("https://api-cropcalendar.apps.fao.org/")
        assert r["erisim"] == "2026-12-09" and r["lisans"] == "CC BY 4.0"
    bos_ay = [r for r in data["fao"] if r["erken_ekim_gun"] and not r["erken_ekim_ay"]]
    assert len(bos_ay) == 1 and bos_ay[0]["ulke_tr"] == "Ürdün" and bos_ay[0]["urun"] == "Onion"
    assert bos_ay[0]["erken_ekim_ay"] is None


def test_oncelik_akademik_tkk_durur_ve_aralik_gun_olmaz():
    pamuk = ekim_girdisi("Adana", "Pamuk")
    assert pamuk["katman"] == "akademik" and pamuk["kanit_duzeyi"] == "akademik"
    assert pamuk["ekim_gun"] is None
    assert pamuk["adaylar"]["tkk"] and pamuk["celiski"]
    assert 6 in pamuk["celiski"][0]["akademik_ay"] and 4 in pamuk["celiski"][0]["tkk_ay"]
    bugday = ekim_girdisi("Adana", "Buğday")
    assert bugday["celiski"][0]["akademik_ay"] == [11]
    assert bugday["celiski"][0]["tkk_ay"] == [10]
    misir = ekim_girdisi("Adana", "Mısır")
    assert misir["katman"] == "akademik" and misir["ekim_gun"] is None and misir["adaylar"]["tkk"] == []


def test_etc_takvim_tek_gun_yoksa_hesaplanmaz_varsa_kanit_yazar():
    bos = etc_takvimden([2, 2, 2, 2], 0.5, 1.0, 0.5, (1, 1, 1, 1), "Adana", "Pamuk")
    assert bos["durum"] == "kanıt gerekli" and bos["etc"] is None
    assert bos["kanit_duzeyi"] == "akademik"
    veri = {
        "akademik": [{
            "urun": "Pamuk", "iller": ["Adana"], "sistem": "deneme",
            "ekim_ay": [4], "ekim_gun": "2024-04-01", "bayraklar": [],
        }],
        "jrc_il": [],
        "tkk": [],
    }
    dolu = etc_takvimden([2, 2, 2, 2], 0.5, 1.0, 0.5, (1, 1, 1, 1), "Adana", "Pamuk", veri=veri)
    assert dolu["durum"] == "hesaplandi" and dolu["etc"][0] == 1.0
    assert dolu["kanit_duzeyi"] == "akademik" and dolu["ekim_gun"] == "2024-04-01"


def test_uzman_beyani_sonda_ve_81_il(monkeypatch):
    pamuk = ekim_girdisi("Adana", "Pamuk")
    assert pamuk["katman"] == "akademik"
    assert len(pamuk["adaylar"]["uzman_beyani"]) == 2
    assert all(s["kanit_duzeyi"] == "D" for s in pamuk["adaylar"]["uzman_beyani"])
    assert all(s.get("kaynak_turu") != "uzman_beyani" for s in pamuk["secilen"])
    assert ekim_girdisi(1, "Pamuk")["katman"] == "akademik"
    mersin = ekim_girdisi("Mersin", "Pamuk")
    assert mersin["katman"] == "resmi_rehber" and mersin["ekim_gun"] is None
    assert ekim_girdisi(7, "Pamuk")["katman"] == "resmi_rehber"
    import app.ekim_dikim as ed

    monkeypatch.setattr(ed, "_rehber_uyar", lambda il, urun, sistem: [])
    yalniz = {
        "akademik": [], "jrc_il": [], "tkk": [],
        "uzman_beyani": yukle()["uzman_beyani"],
    }
    son = ekim_girdisi("Adana", "Pamuk", veri=yalniz)
    assert son["katman"] == "uzman_beyani" and son["kanit_duzeyi"] == "D" and son["ekim_gun"] is None
    kapsam = il_kapsami()
    assert kapsam["il_sayisi"] == 81
    assert kapsam["dolu_sayisi"] + len(kapsam["bos"]) == 81
    assert "Adana" in kapsam["dolu"] and "Artvin" in kapsam["bos"]


def test_jrc_tkk_den_once_gelir(monkeypatch):
    import app.ekim_dikim as ed

    monkeypatch.setattr(ed, "_rehber_uyar", lambda il, urun, sistem: [])
    veri = {
        "akademik": [],
        "jrc_il": [{"il": "Adana", "urun": "Pamuk", "ekim_ay": [4], "ekim_gun": None, "bayraklar": []}],
        "tkk": [{
            "il": "Adana", "urun": "Pamuk", "dikim_ay": "4-5", "karisik": False,
            "ekim_olarak_kullan": True, "bayraklar": [], "sistem": None,
        }],
    }
    g = ekim_girdisi("Adana", "Pamuk", veri=veri)
    assert g["katman"] == "jrc" and g["kanit_duzeyi"] == "jrc" and g["ekim_gun"] is None
    assert g["adaylar"]["tkk"]


def test_kanit_66_il_ayri_ve_etc_disi():
    veri = yukle()
    k = veri["kanit_66_il"]
    assert len(k["satirlar"]) == 102 and all(s["etc_uygun"] is False for s in k["satirlar"])
    mgm = [s for s in k["satirlar"] if s["kaynak_id"] == "MGM"]
    assert len(mgm) == 19 and all(s["dogrulama"] == "kaynakla_tutuyor" for s in mgm)
    kir = next(s for s in k["satirlar"] if s["kaynak_id"] == "KIR")
    assert kir["dogrulama"] == "celiskili"
    # Faaliyet satırı il kapsamına girmez; Bilecik yalnız faaliyet gözlemiyle boş kalır.
    assert "Bilecik" in il_kapsami()["bos"]
    g = ekim_girdisi("Kayseri", "Nohut")
    assert g["katman"] == "akademik" and g["ekim_gun"] is None
    van = ekim_girdisi("Van", "Nohut")
    assert van["katman"] == "akademik" and van["ekim_gun"] is None


def test_resmi_rehber_katmani():
    import csv

    import app.ekim_dikim as ed

    with open(ed.REHBER_EKIM, encoding="utf-8") as f:
        satir = list(csv.DictReader(f))
    assert len(satir) == 1922 and len({r["bolge_kodu"] for r in satir}) == 29
    assert [int(r["sira"]) for r in satir] == list(range(1, 1923))
    rb = ed.rehber()
    assert len(rb["il_bolgeleri"]) == 81 and set(rb["merkez_bolge"]) == set(rb["il_bolgeleri"])
    # Sayfa 56 görüntüsüyle karşılaştırılan satır: 1.293 pamuk, Nisan-II, 30/46/60/43, 179.
    p = next(r for r in satir if r["sira"] == "1293")
    assert (p["urun"], p["ekim_ay"], p["ekim_dilim"], p["vejetasyon_gun"]) == ("pamuk", "4", "II", "179")
    edirne = ekim_girdisi("Edirne", "ayçiçeği")
    assert edirne["katman"] == "resmi_rehber" and edirne["ekim_gun"] is None
    assert edirne["secilen"][0]["rehber_ekim_gunu"] == "11-04" and edirne["secilen"][0]["merkez_bolgesi"]
    # Çok yıllık ve biçim satırları ekim sayılmaz.
    assert ekim_girdisi("Malatya", "kayısı")["katman"] is None
    assert ed.rehber_tarih_turu("yonca_3") == "bicim_donemi"
    k = il_kapsami()
    assert k["dolu_sayisi"] == 20 and k["rehberle_dolu_sayisi"] == 81
