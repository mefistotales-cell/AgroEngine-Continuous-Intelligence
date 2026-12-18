import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _yukle(ad):
    spec = importlib.util.spec_from_file_location(ad, ROOT / "scripts" / f"{ad}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


gc = _yukle("global_cozumler20")
gr = _yukle("global_cozumler20_rapor")
CFG = gc.ayar()
SICAK = next(g for g in CFG["gorevler"] if g["ad"] == "sut-sigiri-sicak-stres")


def test_20_gorev_8_dil_ve_ilgi_terimleri():
    assert [g["no"] for g in CFG["gorevler"]] == list(range(1, 21))
    for g in CFG["gorevler"]:
        assert set(gc.DILLER) <= set(g["terim"]) and g["konu"] and g["cozum"]


def test_konu_disi_yayin_dislanir():
    d = gc.denetle({"baslik": "Thermal imaging for breast cancer", "ozet": "heat stress dairy cow"}, SICAK, CFG)
    assert d["karar"] == "dışlandı" and "cancer" in d["neden"]
    d = gc.denetle({"baslik": "Smart tourism destinations", "ozet": "sensors"}, SICAK, CFG)
    assert d["karar"] == "dışlandı"


def test_cumle_siniflari_arka_plan_bulgu_degildir():
    a = {"baslik": "Sprinkler cooling and heat stress in dairy cows", "doi": "10.1/x",
         "ozet": "A field trial on 3 commercial farms. Milk yield did not differ between groups.",
         "cozumler": [{"cumle": "Cooling reduced respiration rate of cows by 20% compared with control.", "tur": "olculmus_etki"},
                      {"cumle": "Dairy accounts for 10% of global emissions worldwide.", "tur": "olculmus_etki"},
                      {"cumle": "Soil nitrate decreased by 15% compared with control.", "tur": "olculmus_etki"}]}
    d = gc.denetle(a, SICAK, CFG)
    siniflar = [c["sinif"] for c in d["cumleler"]]
    assert siniflar == ["bulgu", "arka plan", "soruyla ilişkisiz"]
    assert d["cumleler"][0]["birimler"] == ["20%"]
    assert d["calisma_turu"] == "saha denemesi" and d["kanit_duzeyi"] == 2
    assert d["basarisiz"] == ["Milk yield did not differ between groups."]


def test_basligi_derleme_olan_yayin_saha_denemesi_sayilmaz():
    ozet = "We reviewed field trials on 3 commercial farms and greenhouse experiments."
    assert gc.calisma_turu("Thermography for disease detection in livestock: A scoping review " + ozet,
                           "Thermography for disease detection in livestock: A scoping review") == ("derleme", 4)
    assert gc.calisma_turu("Heat stress in dairy cows: a meta-analysis " + ozet, "Heat stress in dairy cows: a meta-analysis")[0] == "meta-analiz"
    assert gc.calisma_turu("Sprinkler cooling of cows " + ozet, "Sprinkler cooling of cows") == ("saha denemesi", 2)
    assert gc.calisma_turu(ozet) == ("saha denemesi", 2)  # başlık verilmezse eski davranış


def test_doi_tek_basina_kanit_degil_ve_uretici_iddiasi():
    d = gc.denetle({"baslik": "Cooling fans for dairy cow heat stress", "ozet": "Our patented product® by Acme Ltd lowers heat load.",
                    "cozumler": []}, SICAK, CFG)
    assert d["kaynak_turu"] == "üretici iddiası olabilir" and d["cumleler"] == []
    r = {"adaylar": [{"karar": "ilgili", **d, "doi": "10.1/y"}], "tam_metin": []}
    assert gr.bulgular(r) == []


def test_cc_lisans_ve_hiz_siniri():
    assert gc.cc_mi("cc-by") and gc.cc_mi("https://creativecommons.org/licenses/by/4.0/") and not gc.cc_mi("other-oa")
    eski = dict(gc.mp.ARALIK)
    try:
        gc.hiz_siniri(3)
        assert all(v >= 3.0 for v in gc.mp.ARALIK.values())
    finally:
        gc.mp.ARALIK.clear()
        gc.mp.ARALIK.update(eski)


def test_durum_kanit_yoksa_kismi():
    r = {"adaylar": [{"karar": "ilgili", "cumleler": [], "kanit_duzeyi": 4}] * 12, "tam_metin": []}
    dur, neden = gr.durum(r)
    assert dur == "kısmi" and "tam metin" in neden


def test_ders_defteri_yalniz_etkin_dersleri_uygular(tmp_path):
    p = tmp_path / "d.json"
    p.write_text('{"dersler": [{"id": "X1", "durum": "etkin", "kural": {"tur": "dislama", "terimler": ["golf"]}},'
                 '{"id": "X2", "durum": "aday", "kural": {"tur": "dislama", "terimler": ["tenis"]}},'
                 '{"id": "X3", "durum": "emekli", "kural": {"tur": "dislama", "terimler": ["kriket"]}}]}', encoding="utf-8")
    ds = gc.dersler(p)
    assert [d["id"] for d in ds] == ["X1"]
    cfg = gc.dersleri_uygula({"ortak_dislama": ["cancer"]}, ds)
    assert "golf" in cfg["ortak_dislama"] and "tenis" not in cfg["ortak_dislama"] and cfg["uygulanan_dersler"] == ["X1"]


def test_birimsiz_sayi_bulgu_degil_D08():
    d = gc.desen(SICAK["konu"] + SICAK["cozum"])
    assert gc.cumle_sinifi("Cooling at 0.6 level increased cow comfort compared with control.", d) == "zayıf bulgu"
    assert gc.cumle_sinifi("Cooling increased milk yield of cows by 2.1 kg/d compared with control.", d) == "bulgu"


def test_ders_adaylari_hatadan_uretilir():
    ham = {1: {"no": 1, "hata": "TimeoutError"},
           2: {"no": 2, "adaylar": [], "tam_metin": [{"durum": "erişilemedi: HTTP 403: x"}],
               "denemeler": [{"saglayici": "europepmc", "durum": "erisilemedi", "neden": "zaman aşımı"}]}}
    turler = {x["tur"] for x in gr.ders_adaylari(ham, CFG)}
    assert {"çökme", "kaynak erişim hatası", "zayıf kapsam", "tam metin okunamadı"} <= turler


def test_gorev_ozel_dislama_dersi_D09():
    cfg = gc.dersleri_uygula({"ortak_dislama": [], "gorevler": [{"no": 20, "dislama": []}, {"no": 5, "dislama": []}]},
                             [{"id": "D09", "kural": {"tur": "dislama", "gorev": 20, "terimler": ["aeolipile"]}}])
    assert cfg["gorevler"][0]["dislama"] == ["aeolipile"] and cfg["gorevler"][1]["dislama"] == []
    assert cfg["ortak_dislama"] == [] and cfg["uygulanan_dersler"] == ["D09"]
    g20 = next(g for g in CFG["gorevler"] if g["no"] == 20)
    a = {"baslik": "Heron's aeolipile: an early invention", "ozet": "A prototype steam device for agriculture."}
    assert gc.denetle(a, g20, CFG)["karar"] == "dışlandı"


def test_eposta_kisisel_veri_maskelenir():
    s = gc.kisisel_temizle("E-mail: ad.soyad@ornek.edu.tr increased the grain yield 143% over the control")
    assert "@" not in s and "[e-posta silindi]" in s and "143%" in s


def test_metrik_eposta_sanilmaz():
    s = "YOLO achieved an mAP@0.5 of 97.6% and mAP@0.5:0.95 of 70.3%."
    assert gc.kisisel_temizle(s) == s


def test_D06_gorev_ust_suresi_kayittan_uygulanir():
    assert "D06" in CFG["uygulanan_dersler"] and CFG["gorev_ust_sn"] == 300


def test_D06_sure_asilinca_pahali_adimlar_atlanir(monkeypatch):
    cagri = []
    monkeypatch.setattr(gc.ck, "kesfet", lambda *a, **k: {"adaylar": [], "sorgular": [], "denemeler": [], "ozet": {"ham_sonuc": 0},
                                                          "robots_reddi": []})
    for ad in ("epmc_ekle", "kurumlar"):
        monkeypatch.setattr(gc, ad, lambda *a, _ad=ad, **k: cagri.append(_ad) or {})
    r = gc.tara(SICAK, {**CFG, "gorev_ust_sn": 1e-9}, ist=None)
    assert cagri == [] and r["sure_siniri"]["atlanan"] == ["europepmc", "kurum_ulke"]
    assert r["kurum_ulke"] == {"atlandi": "D06 süre sınırı"}


def test_D06_tam_metin_bitis_gecince_belge_istemez():
    a = {"denetim": {"karar": "ilgili"}, "lisans": "cc-by", "doi": "10.1/x", "acik_kopyalar": []}
    out = gc.tam_metin(None, [a], {}, SICAK, bitis=0)
    assert out == [{"doi": None, "durum": "atlandı: D06 süre sınırı"}]


def test_hafiza_onceki_calismadan_okur_ve_tam_metni_yeniden_indirmez(tmp_path):
    import json
    ham = tmp_path / "eski-calisma" / "ham"
    ham.mkdir(parents=True)
    bulgu = "Cooling with fans and soakers reduced heat stress and increased milk yield by 2.1 kg/d compared with control cows."
    (ham / "01-x.json").write_text(json.dumps({
        "adaylar": [{"anahtar": "k1", "doi": "10.1/eski", "baslik": "Heat stress cooling of dairy cows", "karar": "ilgili",
                     "cumleler": [{"cumle": bulgu, "sinif": "zayıf bulgu"}]},
                    {"anahtar": "k2", "doi": "10.1/golf", "baslik": "Golf course turf", "karar": "ilgili", "cumleler": []}],
        "tam_metin": [{"doi": "10.1/ESKI", "durum": "okundu", "yol": "Europe PMC tam metin PMC1", "sozcuk": 5000,
                       "cumleler": [{"cumle": bulgu, "sinif": "zayıf bulgu"}]}]}), encoding="utf-8")
    h = gc.hafiza(SICAK, kok=tmp_path)
    assert [y["doi"] for y in h["yayin"]] == ["10.1/eski"] and h["yayin"][0]["bulgu"] == [bulgu]  # bugünkü kuralla yeniden sınıflandı
    a = {"denetim": {"karar": "ilgili"}, "lisans": "cc-by", "doi": "10.1/eski", "acik_kopyalar": []}
    out = gc.tam_metin(None, [a], {}, SICAK, onceki=h["tam_metin"])  # ist=None: ağ isteği yapılsaydı hata verirdi
    assert out[0]["durum"] == "okundu" and out[0]["yol"].startswith("hafıza: eski-calisma/01-x")
    assert out[0]["cumleler"][0]["sinif"] == "bulgu"


def _ham_basarisiz(tmp_path, ts, kayitlar):
    import json
    ham = tmp_path / "onceki" / "ham"
    ham.mkdir(parents=True, exist_ok=True)
    (ham / f"0{len(list(ham.iterdir())) + 1}-x.json").write_text(json.dumps({"ts": ts, "adaylar": [], "tam_metin": kayitlar}), encoding="utf-8")


def test_basarisiz_erisim_hafizasi_kalici_hatalari_ayirir(tmp_path):
    import time
    simdi = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    _ham_basarisiz(tmp_path, simdi, [
        {"doi": "10.1/a", "yol": "açık PDF https://pub.example/a.pdf", "durum": "erişilemedi: HTTP 403: kaynak isteği reddetti"},
        {"doi": "10.1/b", "yol": "açık PDF https://pub.example/b.pdf", "durum": "erişilemedi: HTTP 403: kaynak isteği reddetti"},
        {"doi": "10.1/c", "yol": "açık PDF https://x.example/c.pdf", "durum": "erişilemedi: HTTP 429: 2 yeniden denemeden sonra sürdü"},
        {"doi": "10.1/d", "yol": "açık PDF https://x.example/d.pdf", "durum": "erişilemedi: HTTP 503: 2 yeniden denemeden sonra sürdü"},
        {"doi": "10.1/e", "yol": "açık PDF https://y.example/e.pdf", "durum": "erişilemedi: HTTP 404: kaynak isteği reddetti"}])
    _ham_basarisiz(tmp_path, "2025-01-01T00:00:00Z", [  # 30 günden eski: yeniden denenir
        {"doi": "10.1/f", "yol": "açık PDF https://z.example/f.pdf", "durum": "erişilemedi: HTTP 403: kaynak isteği reddetti"}])
    h = gc.hafiza(SICAK, kok=tmp_path)
    assert sorted(h["basarisiz"]) == ["10.1/a", "10.1/b", "10.1/e"]  # 429/503 geçici, eski kayıt bayat
    assert h["engelli_host"] == {"pub.example": 2}  # 404 izin reddi değildir; tek 403 host engeli sayılmaz


def test_tam_metin_kalici_hatayi_ve_engelli_hostu_yeniden_istemez(tmp_path):
    class Ist:
        istenen = []

        def json(self, url):
            self.istenen.append(url)
            return {"best_oa_location": {"pdf_url": "https://pub.example/yeni.pdf"}}

        def ham(self, url):
            raise AssertionError("engelli hosttan PDF istendi: " + url)
    ist = Ist()
    aday = [{"denetim": {"karar": "ilgili"}, "lisans": "cc-by", "doi": f"10.1/{x}", "acik_kopyalar": []} for x in "abcdefg"]
    basarisiz = {f"10.1/{x}": {"durum": "erişilemedi: HTTP 403: kaynak isteği reddetti", "kaynak": "onceki/01-x"} for x in "abcde"}
    out = gc.tam_metin(ist, aday, {}, SICAK, deneme_ust=2, basarisiz=basarisiz, engelli_host={"pub.example": 2})
    assert [x["durum"].split(" (")[0] for x in out] == ["atlandı: hafızada kalıcı erişim hatası"] * 5 + \
        ["atlandı: hafızada izin reddeden host"] * 2  # hafıza atlaması deneme hakkı tüketmez; f ve g yine denenir
    assert len(ist.istenen) == 2


def test_verim_hafizasi_ozgun_ilgili_getirmeyen_birlesimi_atlar(tmp_path):
    import json
    import time
    simdi = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    ham = tmp_path / "onceki" / "ham"
    ham.mkdir(parents=True)
    for i in range(25):
        (ham / f"{i:02d}-x.json").write_text(json.dumps({"ts": simdi, "denemeler": [
            {"saglayici": "doaj", "dil": "ja", "durum": "sonuc_yok", "ilgili": 0},
            {"saglayici": "openalex", "dil": "zh", "durum": "sonuc_var", "ilgili": 1},  # az ama özgün: korunur
            {"saglayici": "semanticscholar", "dil": "en", "durum": "erisilemedi", "ilgili": 0},  # 429 verimsizlik değildir
            {"saglayici": "doaj", "dil": "atlanan", "durum": "atlandi"}],
            "adaylar": [{"karar": "ilgili", "bulan": ["openalex:zh"]}, {"karar": "ilgili", "bulan": ["openalex:zh", "doaj:ja"]}]}),
            encoding="utf-8")
    (ham / "99-eski.json").write_text(json.dumps({"ts": "2025-01-01T00:00:00Z", "denemeler": [
        {"saglayici": "openalex", "dil": "fr", "durum": "sonuc_yok", "ilgili": 0}] * 30}), encoding="utf-8")
    v = gc.verim(tmp_path)
    assert v[("doaj", "ja")] == {"deneme": 25, "ilgili": 0, "ozgun": 0, "erisilemedi": 0}
    assert ("openalex", "fr") not in v and ("doaj", "atlanan") not in v  # bayat kayıt ve atlanan deneme sayılmaz
    assert list(gc.verimsiz(v)) == [("doaj", "ja")]


def test_basliginda_konu_olan_tarim_yayini_cozum_terimi_olmadan_dislanmaz():
    # Aşırı filtreleme (sınav 100): görevin dar çözüm listesi derleme ve genel yayınları eliyordu.
    d = gc.denetle({"baslik": "Dairy cow welfare on pasture-based farms", "ozet": "We surveyed 40 farms."}, SICAK, CFG)
    assert d["karar"] == "ilgili" and d["eslesme"]["baslikta_konu"] is True
    d = gc.denetle({"baslik": "Farm survey in Europe", "ozet": "Dairy herds were surveyed on 40 farms."}, SICAK, CFG)
    assert d["karar"] == "dışlandı"  # konu yalnız özette: çözüm terimi yine gerekir


def test_nicel_degisim_bulgudur_ikincil_etkisizlik_bulguyu_silmez():
    a = {"baslik": "Sprinkler cooling and heat stress in dairy cows", "doi": "10.1/x", "ozet": "A field trial.",
         "cozumler": [{"cumle": "Cooling increased milk yield of cows by around 12% in both years.", "tur": "olculmus_etki"},
                      {"cumle": "Cooling reduced cow water use by up to 18% with no significant effect on milk yield.", "tur": "olculmus_etki"},
                      {"cumle": "Cooling of cows did not affect milk fat (3.9%).", "tur": "olculmus_etki"}]}
    assert [c["sinif"] for c in gc.denetle(a, SICAK, CFG)["cumleler"]] == ["bulgu", "bulgu", "etkisiz/başarısız"]


def test_D10_cumle_ilgisi_yalniz_ders_etkinse_yayindan_devralinir(monkeypatch):
    a = {"baslik": "Sprinkler cooling and heat stress in dairy cows", "ozet": "A field trial on 3 farms.",
         "cozumler": [{"cumle": "Respiration rate decreased by 20% compared with the control group.", "tur": "olculmus_etki"}]}
    assert gc.denetle(a, SICAK, CFG)["cumleler"][0]["sinif"] == "soruyla ilişkisiz"  # D10 aday: uygulanmaz
    monkeypatch.setattr(gc.ad, "cumle_ilgisi_devralinir", lambda path=None: True)
    assert gc.denetle(a, SICAK, CFG)["cumleler"][0]["sinif"] == "bulgu"
    b = {**a, "baslik": "Dairy cow welfare on pasture farms"}  # karar ilgili ama yalnız başlıkta konu: devralır
    assert gc.denetle(b, SICAK, CFG)["cumleler"][0]["sinif"] == "bulgu"


# --- Görev 8: kaynak/dil seçiminde hafıza, 7 davranış koşulu (ağ yok, geçici dizin) ---
import json as _json

from app import sinav_kanit as sk


def _k8():
    return sk._sabit_secim()


def test_g8_1_hafiza_bosken_tam_kombinasyon(tmp_path):
    o = sk._kesfet_olc(gc, tmp_path)
    assert o["deneme"] == 25 and o["cagri"] == 25 and o["atlandi"] == []
    assert _k8()["olcum"]["kosullar"]["1_hafiza_bos_tam_kombinasyon"] is True


def _yaz(kok, n, gun_once=1, durum="sonuc_yok"):
    for i in range(n):
        sk._kayit_yaz(kok, f"{i:02d}", sk._iso(gun_once), sk._deneme("doaj", "en", durum))


def test_g8_2_yeterli_gecmis_verimsiz_atlanir_ve_cagri_azalir(tmp_path):
    _yaz(tmp_path, 25)
    o = sk._kesfet_olc(gc, tmp_path)
    assert o["atlandi"] == [["doaj", "en"]] and o["cagri"] == 24 and o["deneme"] == 25
    assert _k8()["olcum"]["kosullar"]["2_yeterli_gecmis_verimsiz_atlanir"] is True


def test_g8_3_yetersiz_gecmis_atlanmaz(tmp_path):
    _yaz(tmp_path, gc.VERIM_EN_AZ - 1)
    o = sk._kesfet_olc(gc, tmp_path)
    assert o["atlandi"] == [] and o["cagri"] == 25
    assert _k8()["olcum"]["kosullar"]["3_yetersiz_gecmis_atlanmaz"] is True


def test_g8_4_erisim_hatasi_429_verimsizlik_degil(tmp_path):
    _yaz(tmp_path, 25, durum="erisilemedi")
    o = sk._kesfet_olc(gc, tmp_path)
    assert o["atlandi"] == [] and o["cagri"] == 25
    assert _k8()["olcum"]["kosullar"]["4_erisim_hatasi_verimsizlik_degil"] is True


def test_g8_5_60_gun_dolunca_yeniden_deneniyor(tmp_path):
    _yaz(tmp_path, 25, gun_once=gc.VERIM_GUN + 5)
    o = sk._kesfet_olc(gc, tmp_path)
    assert o["atlandi"] == [] and o["cagri"] == 25
    assert _k8()["olcum"]["kosullar"]["5_60_gun_sonra_yeniden_denen"] is True


def test_g8_6_ek_tur_atla_aktarilir():
    import inspect
    assert inspect.signature(gc.ek_tur).parameters["atla"].default is None
    bos = sk._ek_tur_olc(gc, {})
    atla = sk._ek_tur_olc(gc, {("doaj", "en"): "verim hafızası: test"})
    assert bos["atlandi"] == [] and atla["atlandi"] and set(map(tuple, atla["atlandi"])) == {("doaj", "en")}
    assert atla["cagri"] == bos["cagri"] - len(atla["atlandi"])
    assert _k8()["olcum"]["kosullar"]["6_ek_tur_atla_aktarilir"] is True


def test_g8_6b_ek_tur_atla_verilmezse_verim_hafizasindan(monkeypatch, tmp_path):
    gorulen = {}
    asil = gc.ck.kesfet

    def izle(*a, **k):
        gorulen["atla"] = k.get("atla")
        return asil(*a, **k)

    monkeypatch.setattr(gc.ck, "kesfet", izle)
    monkeypatch.setattr(gc, "verim", lambda kok=None, simdi=None: {("doaj", "en"): {"deneme": 25, "ilgili": 0, "ozgun": 0, "erisilemedi": 0}})
    sk._ek_tur_olc_varsayilan = None
    g = gc.ayar()["gorevler"][0]
    hedef = tmp_path / "01.json"
    hedef.write_text(_json.dumps({"adaylar": [], "dislanan": {"sayi": 0, "ornek": []},
                                  "tam_metin": [{"doi": "10.0/a", "durum": "okundu"}, {"doi": "10.0/b", "durum": "okundu"}],
                                  "denemeler": [], "sorgular": [], "ham_sonuc": 0, "tekil_aday": 0, "sure_sn": 0.0,
                                  "ram_mb_tepe": 0.0}), encoding="utf-8")
    r = gc.ek_tur(g, gc.ayar(), sk._SahteIstemci(), hedef)
    assert list(gorulen["atla"]) == [("doaj", "en")]
    assert any(d.get("durum") == "atlandi" and d["saglayici"] == "doaj" for d in r["denemeler"])


def test_g8_7_deterministik_tekrar():
    a, b = sk._sabit_secim_bir_kez(), sk._sabit_secim_bir_kez()
    assert a == b
    assert _k8()["olcum"]["kosullar"]["7_deterministik_tekrar"] is True


def test_g8_yedi_kosul_gecerse_gecti():
    from app import vps_pr_test as v
    s = _k8()
    assert s["durum"] == "olculdu" and s["olcum"]["gecen"] == 7 and s["olcum"]["toplam"] == 7
    assert v.sinav_hukmu(8, s["olcum"])[0] == "gecti"


def test_g8_hafiza_secime_katilmazsa_kaldi(monkeypatch):
    from app import vps_pr_test as v
    monkeypatch.setattr(gc, "verimsiz", lambda *a, **k: {})
    monkeypatch.setattr(sk, "_gc", lambda: gc)
    s = _k8()
    assert s["olcum"]["kosullar"]["2_yeterli_gecmis_verimsiz_atlanir"] is False
    durum, neden = v.sinav_hukmu(8, s["olcum"])
    assert durum == "kaldi" and "2_yeterli_gecmis_verimsiz_atlanir" in neden


def test_g8_kosul_eksikse_olculemedi():
    from app import vps_pr_test as v
    assert v.sinav_hukmu(8, {})[0] == "olculemedi"
    assert v.sinav_hukmu(8, {"kosullar": {"1": True}})[0] == "olculemedi"
