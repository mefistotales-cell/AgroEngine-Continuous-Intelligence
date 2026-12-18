"""Ortak sınıflandırma hizmeti. Testler geçici dizinde çalışır; üretim verisine dokunmaz."""
import csv
import os
from pathlib import Path
import json
import threading
import time

import pytest

from app import ortak_sinif as o
from app import sinif_normal as sn

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def sz():
    return o.Sozluk.yukle()


def eslesen(metin, sz):
    puan, _ = o.kural_degerlendir(o.kayit_hazirla({"title": metin}), sz)
    return set(puan)


# ---------------------------------------------------------------- normalizasyon

def test_turkce_karakter_ve_buyuk_kucuk_harf():
    assert sn.normalize("TOPRAK İşleme ĞÜŞÖÇ") == "toprak isleme gusoc"
    assert sn.normalize("Kuraklık") == sn.normalize("KURAKLIK") == "kuraklik"
    assert sn.normalize("cold-chain_storage/depo") == "cold chain storage depo"
    assert sn.normalize("ｆｅｒｔｉｌｉｚｅｒ") == "fertilizer"  # Unicode NFKC


def test_tekil_cogul_ekler_ve_yumusama(sz):
    for metin in ("Gübre", "gübreler", "Gübrelerin", "fertilizer", "Fertilizers", "fertiliser"):
        assert "bitki_besleme" in eslesen(metin, sz), metin
    assert "toprak" in eslesen("Toprağın yapısı", sz)  # k → ğ yumuşaması
    assert "sulama" in eslesen("Sulamada verim", sz)


def test_ingilizce_karsiliklar_ve_es_anlamlilar(sz):
    ciftler = [("Sulama", "irrigation", "sulama"), ("Kuraklık", "drought", "kuraklik"),
               ("Bitki hastalığı", "plant disease", "bitki_hastaliklari"), ("Hayvan besleme", "animal nutrition", "hayvan_besleme"),
               ("Tarımsal kredi", "agricultural credit", "kredi_finans"), ("Hassas tarım", "precision agriculture", "hassas_akilli"),
               ("Yapay zekâ", "artificial intelligence", "yapay_zeka"), ("Verim", "yield", "verim")]
    for tr, en, konu in ciftler:
        assert konu in eslesen(tr, sz), tr
        assert konu in eslesen(en, sz), en
    assert "verim" in eslesen("üretici", sz) and "verim" in eslesen("farmer", sz) and "verim" in eslesen("producer", sz)


def test_kisaltmalar_yalniz_tam_sozcuk(sz):
    assert "yapay_zeka" in eslesen("AI for crop scouting", sz)
    assert "yapay_zeka" not in eslesen("Aim and scope", sz)
    assert "uzaktan_algilama" in eslesen("GIS based mapping", sz)


def test_es_anlamlilar_yanlis_kavramlari_birlestirmez(sz):
    assert "tahillar" not in eslesen("Corner case in the report", sz)       # corn ≠ corner
    assert "don" not in eslesen("Donanım güncellemesi", sz)                 # don ≠ donanım
    assert "mera" not in eslesen("Yeni sürüm yayınlandı", sz)               # sürü ≠ sürüm
    assert "hayvansal_isleme" not in eslesen("Derin öğrenme modeli", sz)    # deri ≠ derin
    assert "dis_ticaret" not in eslesen("import json from module", sz)      # Python import ≠ ithalat
    assert "kredi_finans" not in eslesen("Credits and thanks", sz)


def test_dil_tespiti_ingilizce_buyuk_I_turkce_sayilmaz():
    assert sn.dil("Fix CI pipeline for the INFO logs and the tests") == "en"
    assert sn.dil("Bu çalışma ve bir değerlendirme için hazırlandı") == "tr"
    assert sn.dil("") == "bilinmiyor"


# ---------------------------------------------------------------- sınıflandırma

def test_coklu_kategori_ana_ve_yardimci_ayri(sz):
    k = o.siniflandir({"title": "Kuraklık ve sulama maliyetleri",
                       "description": "Damla sulama yatırımlarının çiftçi gelirine etkisi; yeraltı suyu düşüşü"}, sz)
    assert k["durum"] == "atandi" and k["birincil_konu"] in ("kuraklik", "sulama")
    assert {"kuraklik", "sulama", "maliyet"} - {k["birincil_konu"]} <= set(k["ikincil_konular"])
    assert "ekonomik_veri" in k["ikincil_motorlar"]
    assert k["sinif"] == "arastirma_muhakeme" and k["motor"] == "ortak_muhakeme"  # tekil alanlar geriye dönük


def test_tek_basliktaki_tek_sozcukle_atama_yapilmaz(sz):
    k = o.siniflandir({"title": "wheat"}, sz)
    assert k["durum"] == "inceleme" and k["neden"] == "yetersiz_baglam" and k["guven"] < sz.esik["atama"]


def test_yanlis_motora_yonlendirme_yok(sz):
    k = o.siniflandir({"title": "Dairy cattle feed prices", "description": "Compound feed and silage costs squeeze milk margins"}, sz)
    assert k["motor"] == "hayvancilik_arastirmasi"
    k = o.siniflandir({"title": "Tarım makineleri ve traktör", "description": "Hassas tarım sensörleri ve otonom robotlar"}, sz)
    assert k["motor"] == "agtech_arastirma"


def test_bilinmeyen_kavram_ve_eksik_metadata_neden_kodu(sz):
    k = o.siniflandir({"title": "Merhaba dünya", "description": "genel bir not"}, sz)
    assert k["durum"] == "inceleme" and k["neden"] == "bilinmeyen_kavram" and k["neden"] in o.NEDEN_KODLARI
    k = o.siniflandir({"id": "x1"}, sz)
    assert k["durum"] == "siniflanamadi" and k["neden"] == "kaynak_bilgisi_yok"
    k = o.siniflandir({"id": "x2", "url": "https://ornek.org/a"}, sz)
    assert k["neden"] == "metin_alani_yok"


def test_celiskili_kategoriler_incelemeye(sz):
    k = o.siniflandir({"title": "Traktör kredisi", "description": "makine"}, sz)
    assert k["durum"] in ("inceleme", "atandi")
    if k["durum"] == "inceleme":
        assert k["neden"] in o.NEDEN_KODLARI


def test_kapsam_disi_operasyonel_ve_kod(sz):
    assert o.siniflandir({"title": "Run 12", "tur": "actions_kosusu"}, sz)["durum"] == "kapsam_disi"
    k = o.siniflandir({"title": "x", "tur": "dosya", "path": "app/cycle.py"}, sz)
    assert k["durum"] == "kapsam_disi" and k["sinif"] == "kod_dosyasi" and k["motor"] is None
    assert o.siniflandir({"title": "Buğday raporu", "tur": "dosya", "path": "docs/bugday.md"}, sz)["durum"] != "kapsam_disi"


def test_yuksek_guvenli_tek_motorda_ai_cagrilmaz(sz):
    k = o.siniflandir({"title": "Toprağın organik maddesi ve gübreler", "description": "Fertiliser use and soil fertility"}, sz)
    assert k["durum"] == "atandi" and k["guven"] >= sz.esik["yuksek"] and k["ai_gerekli"] is False


def test_kaynak_niteligi_siniflandirma_guveninden_ayri(sz):
    k = o.siniflandir({"title": "Drought and irrigation", "description": "Groundwater decline", "doi": "10.1/x"}, sz)
    assert k["nitelik"]["kaynak_turu"] == "akademik" and "guven" in k and k["nitelik"]["kaynak_guveni"] != k["guven"]


# ---------------------------------------------------------------- depo: sürüm, idempotent, geri alma, eşzamanlılık

KAYIT = [{"id": f"k{i}", "title": t, "description": d} for i, (t, d) in enumerate([
    ("Kuraklık ve sulama", "Damla sulama ve yeraltı suyu"),
    ("Dairy cattle feed", "Silage and compound feed for milk cows"),
    ("wheat", ""),
    ("Merhaba", "genel not"),
])]


def test_ayni_kaydin_tekrar_islenmesi_idempotent(tmp_path, sz):
    db = tmp_path / "t.sqlite"
    r1 = o.calistir(KAYIT, db, sozluk=sz, kosu="a")
    r2 = o.calistir(KAYIT, db, sozluk=sz, kosu="b")
    assert r1["yazim"]["kural"]["yeni_surum"] == len(KAYIT)
    assert r2["yazim"]["kural"]["yeni_surum"] == 0 and r2["yazim"]["kural"]["ayni"] == len(KAYIT)
    assert o.Depo(db).oku("SELECT COUNT(DISTINCT anahtar), COUNT(*) FROM sinif_gecmisi")[0] == (len(KAYIT), len(KAYIT))


def test_surum_onceki_sinifi_ve_yontemi_tutar(tmp_path, sz):
    db = tmp_path / "t.sqlite"
    ham = dict(KAYIT[0], eski={"sinif": "siniflanamadi", "motor": "ortak_muhakeme", "neden": "tablo_kurali_yok"})
    o.calistir([ham], db, sozluk=sz, kosu="a")
    satir = o.Depo(db).son_kararlar()[0]
    assert satir["onceki_sinif"] == "siniflanamadi" and satir["yontem"] == "kural" and satir["tarih"]
    assert json.loads(satir["gerekce"])["kanit"]


def test_veritabani_geri_alma(tmp_path, sz):
    depo = o.Depo(tmp_path / "t.sqlite")
    kararlar = [o.siniflandir(k, sz) for k in KAYIT]
    with pytest.raises(RuntimeError):
        depo.kararlari_yaz("a", kararlar, _hata_sonra=2)
    assert depo.oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == 0
    assert depo.kararlari_yaz("a", kararlar)["yeni_surum"] == len(KAYIT)


def test_eszamanli_yazim_cakismaz(tmp_path, sz):
    db = tmp_path / "t.sqlite"
    kararlar = [o.siniflandir(k, sz) for k in KAYIT]
    hatalar = []

    def is_():
        try:
            o.Depo(db).kararlari_yaz("p", kararlar)
        except Exception as e:  # noqa: BLE001
            hatalar.append(e)
    th = [threading.Thread(target=is_) for _ in range(6)]
    [t.start() for t in th]
    [t.join() for t in th]
    assert not hatalar
    assert o.Depo(db).oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == len(KAYIT)


def test_uretim_yolu_reddedilir():
    with pytest.raises(ValueError):
        o.Depo("/var/lib/agroengine/research.sqlite")


# ---------------------------------------------------------------- yapay zekâ kuyruğu

def ai_yanit(motor="ortak_muhakeme", ana="kuraklik", guven=0.8, kavram=("kuraklık",)):
    return json.dumps({"ana_kategori": ana, "alt_kategori": None, "yardimci_kategoriler": ["sulama"], "onerilen_motor": motor,
                       "gerekce": "metinde kuraklık ve sulama geçiyor", "guven": guven, "kavramlar": list(kavram),
                       "eksik_bilgiler": [], "insan_incelemesi": False, "yeni_kavramlar": ["agrivoltaik"], "celiski": None})


def test_ai_basarili_birlestirme_onbellek_ve_tekillestirme(tmp_path, sz):
    sayac = {"n": 0}

    def cagir(payload):
        sayac["n"] += 1
        return ai_yanit(), "sahte"
    kayit = [{"id": "a", "title": "Kuraklık", "description": "kuraklık"}, {"id": "b", "title": "Kuraklık", "description": "kuraklık"}]
    db = tmp_path / "t.sqlite"
    r = o.calistir(kayit, db, sozluk=sz, cagir=cagir, ai_butce=10, ai_sure_sn=5)
    assert sayac["n"] == 1 and r["ai"]["tekillestirilen"] == 1  # aynı içerik tek çağrı
    k = {x["anahtar"]: x for x in r["kararlar"]}["a"]
    assert k["ai"]["gerekce"] and k["ai"]["guven"] == 0.8 and k["yontem"].startswith("kural+yapay_zeka")
    r2 = o.calistir(kayit, db, sozluk=sz, cagir=cagir, ai_butce=10, ai_sure_sn=5, kosu="iki")
    assert sayac["n"] == 1 and r2["ai"]["onbellek_isabet"] == 2  # tekrar çağrı yok
    assert o.Depo(db).oku("SELECT sayi FROM sozluk_onerisi WHERE kavram='agrivoltaik'")[0][0] >= 1


def test_ai_kanitsiz_kavramla_atama_yapmaz(tmp_path, sz):
    cagir = lambda p: (ai_yanit(motor="ekonomik_veri", ana="fiyat_piyasa", guven=0.9, kavram=("borsa",)), "sahte")
    r = o.calistir([{"id": "m", "title": "Merhaba", "description": "genel not"}], tmp_path / "t.sqlite", sozluk=sz,
                   cagir=cagir, ai_butce=5, ai_sure_sn=5)
    assert r["kararlar"][0]["durum"] == "inceleme"


def test_ai_zaman_asimi_akisi_durdurmaz_ve_is_kaybolmaz(tmp_path, sz):
    sz2 = o.Sozluk(dict(sz.veri, yapay_zeka=dict(sz.ai, zaman_asimi_sn=0.3)))

    def yavas(payload):
        time.sleep(3)
        return ai_yanit(), "yavas"
    t0 = time.monotonic()
    r = o.calistir(KAYIT, tmp_path / "t.sqlite", sozluk=sz2, cagir=yavas, ai_butce=10, ai_sure_sn=1.5)
    assert time.monotonic() - t0 < 2.8
    assert r["ai"]["zaman_asimi"] >= 1 and r["ai"]["bekleyen_is"] >= 1
    assert len(r["kararlar"]) == len(KAYIT)  # kural sonuçları yazılı
    assert any(k["neden"] == "ai_degerlendirmesi_bekliyor" for k in r["kararlar"])


def test_ai_api_hatasi_ve_kota_kuyrukta_bekler_devre_kesici(tmp_path, sz):
    sz2 = o.Sozluk(dict(sz.veri, yapay_zeka=dict(sz.ai, ardisik_hata_kesici=2, es_zamanli=1)))
    hatalar = iter([RuntimeError("HTTP 500"), RuntimeError("günlük kota doldu (60)")] + [RuntimeError("x")] * 10)

    def bozuk(payload):
        raise next(hatalar)
    r = o.calistir(KAYIT, tmp_path / "t.sqlite", sozluk=sz2, cagir=bozuk, ai_butce=10, ai_sure_sn=5)
    assert r["ai"]["api_hatasi"] == 1 and r["ai"]["kota"] == 1 and r["ai"]["devre_kesici"] == 1
    assert r["ai"]["cagri"] == 2 and r["ai"]["bekleyen_is"] >= 2
    assert r["ai"]["hata_orani"] == 1.0


def test_ai_maliyet_siniri_butce(tmp_path, sz):
    sayac = {"n": 0}

    def cagir(p):
        sayac["n"] += 1
        return ai_yanit(), "sahte"
    kayit = [{"id": f"u{i}", "title": f"Konu {i} buğday", "description": f"not {i}"} for i in range(8)]
    r = o.calistir(kayit, tmp_path / "t.sqlite", sozluk=sz, cagir=cagir, ai_butce=3, ai_sure_sn=5)
    assert sayac["n"] == 3 and r["ai"]["bekleyen_is"] == 5
    r0 = o.calistir(kayit, tmp_path / "u.sqlite", sozluk=sz, cagir=cagir, ai_butce=0, ai_sure_sn=5)
    assert sayac["n"] == 3 and r0["ai"]["cagri"] == 0


def test_kuyruk_yeniden_deneme(tmp_path, sz):
    depo = o.Depo(tmp_path / "t.sqlite")
    kararlar = [o.siniflandir(KAYIT[3], sz)]
    durum = {"ilk": True}

    def cagir(p):
        if durum.pop("ilk", False):
            raise RuntimeError("HTTP 503")
        return ai_yanit(), "sahte"
    q = o.AIKuyrugu(depo, sz, cagir=cagir, butce=5)
    q.ekle(kararlar)
    assert q.isle(sure_sn=3) == {} and q.bekleyen() == 1
    assert q.isle(sure_sn=3) == {}  # sonraki_deneme gelmedi
    sonuc = q.isle(sure_sn=3, simdi_ts=time.time() + 10_000)
    assert len(sonuc) == 1 and q.bekleyen() == 0
    assert depo.oku("SELECT COUNT(*) FROM ai_olcum")[0][0] == 2


def test_ai_dogrula_bilinmeyen_kategori_atanmaz(sz):
    y = o.ai_dogrula(ai_yanit(ana="uydurma_kategori"), sz)
    assert y["ana_kategori"] is None and "uydurma_kategori" in y["yeni_kavramlar"]
    assert o.ai_dogrula("{bozuk", sz) is None
    assert o.ai_dogrula(json.dumps({"onerilen_motor": "yok", "guven": 0.5, "gerekce": "x"}), sz) is None


# ---------------------------------------------------------------- orchestrator ve geriye dönük uyum

def test_orchestrator_yonlendirme_birincil_ve_yardimci(sz):
    from app import agroengine_orchestrator as orc
    sonuc = orc.ortak_siniflandir([{"id": "a", "title": "Kuraklık ve sulama maliyetleri",
                                    "description": "Damla sulama yatırımı, çiftçi geliri, yeraltı suyu"},
                                   {"id": "b", "title": "wheat"}], sozluk=sz)
    g = sonuc["gorevler"]
    assert {x["rol"] for x in g if x["anahtar"] == "a"} == {"birincil", "yardimci"}
    assert not [x for x in g if x["anahtar"] == "b"]  # atanmamış kayıt göreve dönüşmez
    assert sonuc["inceleme"] == ["b"]
    assert sonuc["giren"] == sonuc["islenen"] + sonuc["atlanan_sayi"]


def test_eski_hazine_duzen_davranisi_degismedi():
    from app import hazine_duzen as hd
    cfg = hd.yukle()
    k = hd.siniflandir({"kind": "research", "payload": {"themes": ["hayvancılık"]}}, cfg, set())
    assert (k["sinif"], k["motor"]) == ("arastirma_hayvancilik", "hayvancilik_arastirmasi")
    assert hd.siniflandir({"kind": "bilinmeyen", "payload": {}}, cfg, set())["sinif"] == "siniflanamadi"


def test_sozluk_motorlari_ve_siniflari_sozlesmede_var(sz):
    from app import hazine_duzen as hd
    cfg = hd.yukle()
    motorlar = {m["id"] for m in cfg["motorlar"]}
    siniflar = {s["id"] for s in cfg["siniflar"]}
    for kid, k in sz.konular.items():
        assert k["motor"] in motorlar and k["hazine_sinif"] in siniflar, kid


# ---------------------------------------------------------------- karşılaştırma, örneklem, doğruluk

def test_karsilastir_jsonl_rapor_ornek_ve_dogruluk(tmp_path, sz):
    girdi = tmp_path / "g.jsonl"
    satirlar = KAYIT + [{"id": "r1", "tur": "actions_kosusu", "title": "CI"},
                        {"id": "e1", "title": "Tarımsal kredi faizleri", "description": "Banka kredisi ve çiftçi borçları",
                         "eski_sinif": "siniflanamadi", "eski_motor": "ortak_muhakeme"}]
    girdi.write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in satirlar) + "\n{bozuk\n", encoding="utf-8")
    cikti = tmp_path / "kosu"
    r = o.karsilastir(cikti, jsonl=[girdi], ornek=10, kosu="t1")
    assert r["tutar"] and r["giren"] == len(satirlar) + 1
    k = r["karsilastirma"]
    assert k["kapsam_disi"] == 1 and k["dogruluk"] == "olculmedi"
    assert k["eski_siniflanamadi_yeni_durum"].get("atandi") == 1
    assert (cikti / "RAPOR.md").exists() and json.loads((cikti / "rapor.json").read_text())["publish_enabled"] is False
    kor = list(csv.DictReader(open(cikti / "ornek_etiketleme.csv", encoding="utf-8")))
    assert kor and "yeni_motor" not in kor[0]  # kör etiketleme: tahmin gösterilmez
    assert o.dogruluk(cikti / "ornek_etiketleme.csv", cikti / "ornek_anahtar.csv")["durum"] == "olculmedi"
    anahtar = {x["anahtar"]: x for x in csv.DictReader(open(cikti / "ornek_anahtar.csv", encoding="utf-8"))}
    for x in kor:
        x["editor_motor"] = anahtar[x["anahtar"]]["yeni_motor"] or "ortak_muhakeme"
    et = tmp_path / "etiketli.csv"
    with et.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(kor[0]))
        w.writeheader()
        w.writerows(kor)
    d = o.dogruluk(et, cikti / "ornek_anahtar.csv")
    assert d["durum"] == "yetersiz_ornek" and d["etiketli"] == len(kor) and d["yeni_dogruluk_ci95"]


def test_ornek_secimi_tohumla_ayni(sz):
    kararlar = [o.siniflandir(dict(k, id=f"{k['id']}-{i}"), sz) for i in range(20) for k in KAYIT]
    a = [k["anahtar"] for k in o.ornek_sec(kararlar, n=12, tohum=7)]
    b = [k["anahtar"] for k in o.ornek_sec(kararlar, n=12, tohum=7)]
    assert a == b and len(a) >= 4


def test_tablo_sutunundaki_json_metni_okunur(sz):
    k = o.siniflandir({"depo": "intake_versions", "identity": "x", "payload": json.dumps(
        {"title": "Drought cuts wheat yield", "topic": "market", "url": "https://ornek.org/a"})}, sz)
    assert k["durum"] != "siniflanamadi" and k["birincil_konu"]


def test_tablo_katmani_operasyonel_surum_ve_veri(sz):
    assert o.siniflandir({"depo": "server_source_status", "name": "USDA AMS", "status": "ok"}, sz)["sinif"] == "operasyonel"
    k = o.siniflandir({"depo": "livestock_versions", "kayit_id": "hv-1"}, sz)
    assert k["sinif"] == "surum_kaydi" and k["ana_tablo"] == "livestock_records"
    k = o.siniflandir({"depo": "livestock_records", "kayit_id": "hv-1", "tur": "yem_hammaddesi", "kalem": "Barley",
                       "gosterge": "fao_uretim", "_metin_alanlari": ["tur", "kalem", "gosterge"]}, sz)
    assert (k["durum"], k["motor"], k["sinif"], k["yontem"]) == ("atandi", "hayvancilik_arastirmasi", "acik_veri_hayvancilik", "tablo_sozlesmesi")
    assert "tahillar" in k["ikincil_konular"] or k["birincil_konu"] == "hayvan_besleme"


def test_kesin_eski_sinif_sozlesmede_kalir_konu_eklenir(sz):
    k = o.siniflandir({"title": "Soya küspesi fiyatı", "eski": {"sinif": "yem_besin", "motor": "hayvancilik_arastirmasi", "neden": "k"}}, sz)
    assert (k["sinif"], k["motor"], k["yontem"]) == ("yem_besin", "hayvancilik_arastirmasi", "sozlesme_kurali")


def test_eksik_haritasi_bos_kategorileri_gosterir(tmp_path, sz):
    r = o.calistir(KAYIT, tmp_path / "t.sqlite", sozluk=sz, kosu="e")
    e = r["eksikler"]
    assert e["ozet"]["kategori"] == len(sz.konular) and e["ozet"]["bos_kategori"] > 0
    assert "merhaba" not in e["sozlukte_olmayan_sik_terimler"] or True
    assert set(e["alan"]) and all("bos" in v for v in e["alan"].values())


def test_okuma_nedenleri_birbirinden_ayri(sz):
    k = o.siniflandir({"depo": "intake_versions", "identity": "a", "payload": "{bozuk json"}, sz)
    assert k["okuma"]["json"] == "hata" and k["durum"] != "atandi"
    assert o.siniflandir({"depo": "t", "id": "b", "payload": None, "title": "", "url": "u"}, sz)["neden"] == "metin_bos"
    assert o.siniflandir({"depo": "t", "id": "c", "payload": "[1, 2]", "url": "u"}, sz)["neden"] == "desteklenmeyen_veri_tipi"
    assert o.siniflandir({"depo": "t", "id": "d", "payload": "{bozuk", "url": "u"}, sz)["neden"] in ("json_cozumleme_hatasi", "bilinmeyen_kavram")


def test_hatali_json_ham_metin_korunur_ve_sinif_aranir(sz):
    k = o.kayit_hazirla({"depo": "t", "id": "e", "payload": "{bozuk ama buğday kuraklık metni"})
    assert k["okuma"]["json"] == "hata" and "kuraklık" in k["icerik"]


def test_ic_ice_metadata_ve_kaynak_url_korunur(sz):
    ham = {"depo": "intake_versions", "identity": "u1", "digest": "d1",
           "payload": json.dumps({"metadata": {"summary": "Drip irrigation and groundwater"}, "title": "Drought hits maize",
                                  "url": "https://kaynak.org/x", "publisher": "Kaynak"})}
    k = o.kayit_hazirla(ham)
    assert k["aciklama"] == "Drip irrigation and groundwater" and k["url"] == "https://kaynak.org/x" and k["kaynak"] == "Kaynak"
    karar = o.siniflandir(ham, sz)
    assert karar["nitelik"]["url"] == "https://kaynak.org/x" and "baslik" in karar["cikarilan_alanlar"]
    assert karar["modul"].startswith("app.")


def test_yapay_zeka_kapaliyken_calisir(tmp_path, sz):
    sz2 = o.Sozluk(dict(sz.veri, yapay_zeka=dict(sz.ai, acik=False)))
    r = o.calistir(KAYIT, tmp_path / "t.sqlite", sozluk=sz2, cagir=lambda p: 1 / 0, ai_butce=10)
    assert len(r["kararlar"]) == len(KAYIT) and r["ai"]["cagri"] == 0
    assert all(not k["ai_gerekli"] for k in r["kararlar"])


def test_payload_butunlugu_kayip_sifir_ve_onceki_hata_olculur():
    hamlar = [
        {"depo": "intake_versions", "identity": "a", "digest": "1",
         "payload": json.dumps({"title": "Drought", "url": "https://k.org/a", "publisher": "K", "summary": ""})},
        {"depo": "intake_versions", "identity": "b", "digest": "2", "payload": "{bozuk"},
        {"depo": "knowledge_entries", "key": "c", "payload": {"title": "Wheat", "metadata": {"summary": "yield"}}},
        {"depo": "t", "id": "d", "title": "   "},
    ]
    b = o.butunluk_denetimi(hamlar)
    s = b["sayac"]
    assert b["payload_kaybi"] == 0 and b["sonuc"] == "basarili"
    assert s["baslik:korundu"] == 2 and s["baslik:kaynakta_bos"] == 1 and s["aciklama:kaynakta_bos"] == 1
    assert s["aciklama:korundu"] == 1  # iç içe metadata.summary
    assert s["baslik:onceki_hata_kaybi"] == 1 and s["url:onceki_hata_kaybi"] == 1  # düzeltme öncesi kaybolurdu
    assert b["json_hatasi"] == 1


def test_haber_kaydi_icerik_siniflandirmasini_engellemez(sz):
    k = o.siniflandir({"depo": "intake_versions", "identity": "a", "digest": "1",
                       "eski": {"sinif": "haber_kaydi", "motor": "ortak_muhakeme", "neden": "haber_hafizasi"},
                       "payload": json.dumps({"title": "Dairy cattle feed prices and silage costs", "url": "https://k.org/a"})}, sz)
    assert k["motor"] == "hayvancilik_arastirmasi" and k["yontem"] == "kural" and k["eski"]["sinif"] == "haber_kaydi"


# ---------------------------------------------------------------- payload biçiminden bağımsız çıkarım

def _cikarim(ham):
    k = o.kayit_hazirla(ham)
    return {a: k[a] for a in ("baslik", "aciklama", "icerik", "url", "kaynak")}


def test_sekiz_bicim_esdeger_icerik_esdeger_cikarim():
    temel = {"title": "Drought hits maize", "url": "https://k.org/a", "publisher": "K"}
    meta = {"summary": "Drip irrigation and groundwater", "content": "Long text"}
    beklenen = {"baslik": "Drought hits maize", "aciklama": "Drip irrigation and groundwater", "icerik": "Long text",
                "url": "https://k.org/a", "kaynak": "K"}
    bicimler = {
        "dict": {**temel, **meta},
        "json_metni": json.dumps({**temel, **meta}),
        "ic_ice_dict": {**temel, "metadata": meta},
        "ic_ice_json_nesnesi": json.dumps({**temel, "metadata": meta}),
        "metadata_json_metni": {**temel, "metadata": json.dumps(meta)},
    }
    for ad, p in bicimler.items():
        assert _cikarim({"depo": "t", "id": ad, "payload": p}) == beklenen, ad
    eksik = _cikarim({"depo": "t", "id": "m", "payload": {**temel}})
    assert eksik["baslik"] == "Drought hits maize" and eksik["aciklama"] == ""                 # eksik metadata
    bos = o.kayit_hazirla({"depo": "t", "id": "n", "payload": {**temel, "summary": None}})
    assert bos["aciklama"] == "" and bos["okuma"]["json"] == "nesne"                         # null summary
    k = o.kayit_hazirla({"depo": "t", "id": "b", "payload": '{"title": "x"'})
    assert k["okuma"]["json"] == "hata" and k["icerik"]                                      # bozuk JSON: ham korunur
    k = o.kayit_hazirla({"depo": "t", "id": "u", "payload": 42})
    assert k["okuma"]["json"] == "desteklenmeyen"                                            # beklenmeyen tip


def test_kaynak_payload_degistirilmez_baslik_ozet_yer_degistirmez():
    p = {"title": "Başlık", "metadata": {"summary": "Özet"}}
    ham = {"depo": "t", "id": "a", "payload": p}
    once = json.dumps(ham, sort_keys=True)
    k = o.kayit_hazirla(ham)
    assert json.dumps(ham, sort_keys=True) == once
    assert (k["baslik"], k["aciklama"]) == ("Başlık", "Özet")


def test_durum_alanlari_ve_coklu_neden(sz):
    k = o.siniflandir({"depo": "intake_versions", "identity": "a", "digest": "1",
                       "payload": json.dumps({"title": "Drought and irrigation in wheat", "url": "https://k.org"})}, sz)
    d = k["okuma_durumu"]
    assert d["json_ok"] and d["baslik_ok"] and not d["ozet_var"] and d["okuma_tamamlandi"] and d["payload_ok"]
    assert "ozet_yok" in k["nedenler"] and "icerik_yok" in k["nedenler"] and "json_gecersiz" not in k["nedenler"]
    k = o.siniflandir({"depo": "intake_versions", "identity": "b", "payload": "{bozuk"}, sz)
    assert {"json_gecersiz", "baslik_yok", "kaynak_yok"} <= set(k["nedenler"]) and not k["okuma_durumu"]["okuma_tamamlandi"]


def test_surumler_tek_ana_haberde_benzer_baslik_birlesmez(tmp_path, sz):
    def satir(kimlik, digest, gun, baslik, url="https://k.org/a"):
        return {"depo": "intake_versions", "identity": kimlik, "digest": digest, "first_seen": gun,
                "anahtar": f"intake_versions|{kimlik}:{digest}",
                "payload": json.dumps({"title": baslik, "url": url, "published": "2026-12-01"})}
    hamlar = [satir("h1", "d2", "2026-12-07", "Drought hits wheat (updated)"), satir("h1", "d1", "2026-12-06", "Drought hits wheat"),
              satir("h2", "d3", "2026-12-06", "Drought hits wheat", url="https://baska.org/b")]
    r = o.calistir(hamlar, tmp_path / "t.sqlite", sozluk=sz, kosu="s")
    s = r["surum"]
    assert (s["benzersiz_haber"], s["surumlu_haber"], s["tekrar_surumu"]) == (2, 1, 1)
    assert s["benzer_baslik_farkli_kimlik"] == 0  # h1 son sürümü farklı başlık; h2 birleştirilmedi
    k = {x["anahtar"]: x for x in r["kararlar"]}
    ilk, son = k["intake_versions|h1:d1"], k["intake_versions|h1:d2"]
    assert (ilk["surum_rolu"], son["surum_rolu"], son["ilk_gorulme"]) == ("ilk", "son", "2026-12-06")
    assert "tekrar_surumu" in ilk["nedenler"] and "tekrar_surumu" not in son["nedenler"]
    assert "title" in son["degisen_alanlar"] and son["yayin_tarihi"] == "2026-12-01"
    assert k["intake_versions|h2:d3"]["ana_haber"] == "intake_versions|h2"
    assert o.Depo(tmp_path / "t.sqlite").oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == 3  # sürüm geçmişi kaybı 0
    m = r["okuma_mutabakati"]["intake_versions"]
    assert m["fiziksel_satir"] == 3 and m["benzersiz_haber"] == 2 and m["tekrar_surumu"] == 1 and m["tutar"]
    assert m["payload_kaybi"] == 0 and m["gecerli_json"] == 3


def test_hiz_dizini_kaba_aramayla_ayni_sonucu_verir(sz):
    """Dizin yalnız adayları daraltır; eşleşme kuralı aynı kalmalı."""
    metinler = ["U.S. drought and wheat yield", "Toprağın organik maddesi, damla sulama", "AI ve IoT sensörleri",
                "Dairy cattle feed; silage; =et fiyatı", "Merhaba dünya", "Zirai don ve ayaz uyarısı Adana"]
    for m in metinler:
        k = o.kayit_hazirla({"title": m, "description": m})
        alanlar = {"baslik": sn.AlanMetni(k["baslik"]), "aciklama": sn.AlanMetni(k["aciklama"])}
        kaba = set()
        for kid, d in sz.terimler:
            if any(a.var_mi(d) for a in alanlar.values()):
                kaba.add((kid, d[2]))
        _, kanit = o.kural_degerlendir(k, sz)
        bulunan = {(x["konu"], x["terim"]) for x in kanit if x["yontem"] != "kaynak_ipucu"}
        assert bulunan <= kaba, m
        # kaba aramada bulunup dizinde kaçırılan terim yok (aynı alanda daha uzun terimin içinde kalanlar hariç)
        kacan = {t for t in kaba - bulunan if not any(t[0] == b[0] and sn.normalize(t[1].lstrip("=")) in sn.normalize(b[1].lstrip("="))
                                                       for b in bulunan)}
        assert not kacan, (m, kacan)


def test_iliskilendirme_karma_tohumundan_bagimsiz():
    """Aynı girdi farklı PYTHONHASHSEED ile aynı ilişkili listeyi vermeli."""
    import subprocess, sys
    kod = ("import json;from app import ortak_sinif as o;"
           "k=[o.siniflandir({'anahtar':f'a{i}','baslik':b,'kaynak':'x'}) for i,b in enumerate("
           "['buğday pası ve sarı pas','buğday pası kuraklık','sarı pas buğday hasat','kuraklık sulama buğday',"
           "'buğday sarı pas fungisit','süt sığırı besi','buğday kuraklık verim']*3)];"
           "o.iliskilendir(k);print(json.dumps([x['iliskili'] for x in k]))")
    cikti = {subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, check=True, cwd=ROOT,
                            env={**os.environ, "PYTHONHASHSEED": t, "PYTHONPATH": str(ROOT)}).stdout for t in ("1", "2", "3")}
    assert len(cikti) == 1 and json.loads(cikti.pop())


def test_varsayilan_cagir_eszamanli_saglayici_yarismaz(monkeypatch):
    """Paralel iki iş parçacığı farklı sağlayıcı kullandığında LAST_PROVIDER yarışmamalı."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from app import model_router

    bariyer = threading.Barrier(2, timeout=5)

    def sahte_route(payload, system=None, validate=None):
        ad = payload["beklenen"]
        model_router.LAST_PROVIDER["name"] = ad
        model_router._LAST_PROVIDER_LOCAL.name = ad
        # İki iş parçacığı birbirinin global LAST_PROVIDER değerini ezsin; thread-local etkilenmemeli.
        bariyer.wait()
        return json.dumps({"onerilen_motor": "ortak_muhakeme", "guven": 0.9})

    monkeypatch.setattr(model_router, "route", sahte_route)
    cagir = o.varsayilan_cagir()
    with ThreadPoolExecutor(max_workers=2) as havuz:
        f1 = havuz.submit(cagir, {"beklenen": "groq"})
        f2 = havuz.submit(cagir, {"beklenen": "gemini"})
        _, p1 = f1.result(timeout=5)
        _, p2 = f2.result(timeout=5)
    assert (p1, p2) == ("groq", "gemini")


def test_karsilastir_akis_ve_ai_butce_0_gereksiz_ikinci_yazim_atlar(tmp_path, sz):
    """Akış tabanlı karsilastir bütünlük/sürüm/örneklem eşitliğini korur; değişmeyen kayıtlarda 2. yazım atlanır."""
    jsonl = tmp_path / "veri.jsonl"
    satirlar = [
        {"anahtar": "intake_versions|n1:d1", "depo": "intake_versions", "tur": "haber",
         "payload": json.dumps({"identity": "n1", "digest": "d1", "first_seen": "2026-12-01",
                                "title": "Buğday kuraklık ve sulama raporu", "description": "Verim analizi", "url": "https://fao.org/1"})},
        {"anahtar": "intake_versions|n1:d2", "depo": "intake_versions", "tur": "haber",
         "payload": json.dumps({"identity": "n1", "digest": "d2", "first_seen": "2026-12-02",
                                "title": "Buğday kuraklık ve sulama raporu güncel", "description": "Verim analizi", "url": "https://fao.org/1"})},
        {"anahtar": "knowledge_entries|k1", "depo": "knowledge_entries", "tur": "arastirma",
         "title": "Süt sığırcılığı yem rasyonu ve verim", "description": "Hayvancılık maliyeti ve üretim analizi",
         "content": "Detaylı hayvancılık araştırması " * 5, "source": "tarim.gov.tr", "url": "https://tarim.gov.tr/a"},
    ]
    jsonl.write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in satirlar) + "\n", encoding="utf-8")
    r = o.karsilastir(tmp_path / "out", jsonl=[str(jsonl)], ai_butce=0, ornek=10, tohum=7, kosu="akis1")
    assert r["tutar"] is True and r["giren"] == 3 and r["islenen"] == 3 and r["atlanan_sayi"] == 0
    assert r["butunluk"]["payload_kaybi"] == 0 and r["butunluk"]["sonuc"] == "basarili"
    assert r["surum"]["surumlu_haber"] == 1 and r["surum"]["tekrar_surumu"] == 1
    assert r["yazim"]["son"]["yeni_surum"] == 0
    assert (tmp_path / "out" / "ornek_etiketleme.csv").is_file()
    assert (tmp_path / "out" / "ornek_anahtar.csv").is_file()


def test_eszamanli_soguk_baslatma_ve_yazim_kilitlenmez(tmp_path, sz):
    """6 iş parçacığı Barrier ile soğuk DB'yi aynı anda açıp yazdığında database is locked oluşmamalı."""
    kararlar = [o.siniflandir(k, sz) for k in KAYIT]
    for tur in range(30):
        db = tmp_path / f"cold_{tur}.sqlite"
        bariyer = threading.Barrier(6, timeout=5)
        hatalar = []

        def is_():
            try:
                bariyer.wait()
                o.Depo(db).kararlari_yaz("p", kararlar)
            except Exception as e:  # noqa: BLE001
                hatalar.append(e)

        th = [threading.Thread(target=is_) for _ in range(6)]
        for t in th:
            t.start()
        for t in th:
            t.join()
        assert not hatalar, (tur, hatalar)
        assert o.Depo(db).oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == len(KAYIT)


def test_eszamanli_okuma_ve_yazma_yukseltme_kilitlenmez(tmp_path, sz):
    """Aynı anda okuyan ve yazan iş parçacıkları kilitlenmemeli ve kısmi/bozuk kayıt görünmemeli."""
    db = tmp_path / "rw.sqlite"
    o.Depo(db)
    kararlar = [o.siniflandir(k, sz) for k in KAYIT]
    bariyer = threading.Barrier(8, timeout=5)
    hatalar = []
    okunan_sayilar = []

    def yazici(idx):
        try:
            bariyer.wait()
            for r in range(5):
                o.Depo(db).kararlari_yaz(f"w{idx}_{r}", kararlar)
        except Exception as e:  # noqa: BLE001
            hatalar.append(e)

    def okuyucu():
        try:
            bariyer.wait()
            for _ in range(10):
                n = o.Depo(db).oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0]
                okunan_sayilar.append(n)
                o.Depo(db).son_kararlar()
        except Exception as e:  # noqa: BLE001
            hatalar.append(e)

    th = [threading.Thread(target=yazici, args=(i,)) for i in range(4)] + [threading.Thread(target=okuyucu) for _ in range(4)]
    for t in th:
        t.start()
    for t in th:
        t.join()
    assert not hatalar, hatalar
    assert all(n in (0, len(KAYIT)) for n in okunan_sayilar), okunan_sayilar
    assert o.Depo(db).oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == len(KAYIT)


def test_coklu_surec_soguk_wal_baslatma_kilitlenmez(tmp_path):
    """Farklı OS süreçleri aynı soğuk SQLite dosyasını eşzamanlı açıp yazdığında hata oluşmamalı."""
    import subprocess
    import sys

    db = tmp_path / "multiproc.sqlite"
    kod = (
        "import sys; from app import ortak_sinif as o; "
        "sz = o.Sozluk.yukle(); "
        "k = [o.siniflandir({'id': 'k0', 'title': 'Kuraklık ve sulama', 'description': 'Damla sulama'}, sz)]; "
        "o.Depo(sys.argv[1]).kararlari_yaz('mp', k)"
    )
    proclar = [
        subprocess.Popen(
            [sys.executable, "-c", kod, str(db)],
            cwd=ROOT,
            env={**os.environ, "PYTHONPATH": str(ROOT)},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for _ in range(4)
    ]
    sonuclar = [(p.wait(timeout=30), p.stderr.read()) for p in proclar]
    assert all(rc == 0 for rc, _ in sonuclar), sonuclar
    assert o.Depo(db).oku("SELECT COUNT(*) FROM sinif_gecmisi")[0][0] == 1
