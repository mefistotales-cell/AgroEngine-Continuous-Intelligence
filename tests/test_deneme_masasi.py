"""Deneme masası: kendi hipotezinden saha denemesi, deneme yazısı, panel ve sahadan dönen sonuç (ağ ve model yok)."""
from datetime import date
import json
import sqlite3

import pytest

from app import deneme_masasi as dm, hipotez_motoru as hm, knowledge, makale, panel_besleme as pb, saha_denemesi as sd, uygulanabilirlik, yazi_masasi as ym
from app.analysis_queue import Queue
from tests import ornek_yazi
from tests.ornek_yazi import UYGUN, yazi
from tests.test_makale import KAYNAK
from tests.test_yenilik_takibi import _opener

FIKIR = ("Biz bu iki bilgiyi yan yana getirmeyi öneriyoruz: suyu dibe damlatan boru ile toprağı örten sapın birlikte kullanılması hâlinde nemin daha uzun kalması beklenir. "
         "Boru buharlaşmayı azaltırken örtü kalan kaybı da tutabilir. Ağır ve geç kuruyan toprakta fark küçük kalabilir; bunu yan yana iki parsel gösterecek.")
PLAN = {"uygun": True, "yer": "tarla", "il": "Adana", "urun": "mısır", "sorun": "Mısırda sulama suyu yaz ortasında yetmiyor.", "yeni": "Damla sulama ve sap örtüsü birlikte",
        "alisilmis": "Yalnız damla sulama", "sinanan_halka": 3, "olcu": "tane verimi", "birim": "kg/da", "ne_zaman": "Mısır çıkışından hasada kadar",
        "adimlar": ["Çiftçi parselleri işaretler.", "Örtü yalnız yeni parsele serilir; miktarı ziraat mühendisi belirler.", "Hasatta iki parsel ayrı tartılır."],
        "basari": "Örtülü parselde verim belirsizlikten büyük farkla yüksek çıkarsa fikir tutar.", "basarisizlik": "Fark çıkmazsa örtü kalınlığı değiştirilip yeniden denenir.",
        "riskler": ["Örtü altında kemirgen görülürse deneme bırakılır."], "kurumlar": ["Tarım il müdürlüğü"], "kazanc": "Aynı suyla daha çok ürün alınması beklenir."}


def _hipotez(sonuclar=(hm.DESTEK, hm.DESTEK, hm.YAYIN_YOK), deger=hm.HALKASI_ACIK, **ek):
    halkalar = [{"iddia": f"Halka {ad} iddiası", "aramalar": [f"arama {ad}"], "sonuc": s, "kanit": [] if s == hm.YAYIN_YOK else [
        {"doi": f"10.5/{ad}{j}", "yon": hm.ah.OLUMLU, "alinti": "Drip irrigation reduced water use by 38%."} for j in range(2)]} for ad, s in zip("ABCD", sonuclar)]
    return {"hipotez": "Mısırda damla sulama ve sap örtüsü birlikte uygulandığında sulama suyu daha iyi kullanılır.", "halkalar": halkalar, "durum": hm.BOSLUK, "deger": deger,
            "uygulama": "Damla sulama ve sap örtüsü", "uygulama_arama": "drip mulch maize", "curuten": "Fark çıkmaması", "dayanak": ["10.5/A0"], "kusak": 1, "kuruldu": "2026-12-23", "bitti": "2026-12-24", **ek}


def _hazir(tmp_path, **hipotezler):
    db, depo = tmp_path / "h.duckdb", hm.Depo(tmp_path / "hip.sqlite3")
    depo.yaz({"tur": 1, "hipotezler": hipotezler})
    depo.c.close()
    knowledge.store(db, [knowledge.entry("research", f"r{a}{j}", {"title": f"{ad} deneme sonucu {j}", "subjects": ["maize"], "finding": "Drip irrigation reduced water use by 38%.", "year": 2020 + j,
                    "sentences": ["Drip irrigation reduced water use by 38% while grain yield was maintained in field plots."], "location": "ES", "design": "d", "doi": f"10.5/{a}{j}",
                    "finding_type": "olculmus_etki"}, [f"https://doi.org/10.5/{a}{j}"], "science") for a, ad in (("A", "Damla sulama ve mısır"), ("B", "Sap örtüsü ve toprak nemi")) for j in range(2)], date(2026, 12, 24))
    return str(db), str(tmp_path / "hip.sqlite3")


def _model(*cevaplar):
    sira, cagri = list(cevaplar), []

    def rota(yuk, system=None, validate=None):
        cagri.append(json.loads(yuk))
        metin = json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
        assert validate(metin)
        return metin
    rota.cagri = cagri
    return rota


onay = lambda *a, **k: json.dumps(UYGUN)


def test_olculmemis_birlesim_denemeye_doner_kanitsiz_hipotez_donmez(tmp_path):
    kanitsiz = _hipotez((hm.YAYIN_YOK, hm.DESTEK, hm.YAYIN_YOK), None)
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez(), "hip-2": kanitsiz, "hip-3": _hipotez((hm.CURUK, hm.DESTEK), None)})
    rota = _model(PLAN)
    r = dm.calistir(tmp_path, db, db, hip, rota=rota, denetci=onay)
    assert (r["hipotez"], r["plan"], r["hazir_plan"]) == (1, 1, 1) and r["publish_enabled"] is False
    assert rota.cagri[0]["yeni_halka"] == 3 and len(rota.cagri[0]["kaynaklar"]) == 4
    metin = Queue.load(db).get("deneme", "hip-1")["result"]["sayfa"]
    for parca in ("Halka A iddiası (2 yayın)", "yeterince ölçülmemiş parça: Halka C iddiası", "Tutmadı: Fark çıkmazsa", "Kanıt gerekli", "| 1 | 1A |", "ziraat mühendisi"):
        assert parca in metin
    assert "Halka C iddiası (0" not in metin
    assert dm.calistir(None, db, db, hip, rota=_model({"uygun": False}), denetci=onay)["aday"] == 0, "aynı hipotez yeniden sorulmaz"


@pytest.mark.parametrize("degis, beklenen", [
    ({"sinanan_halka": 1}, "sinanan_halka 3"), ({"alisilmis": PLAN["yeni"]}, "tek fark"), ({"il": "Konya"}, "il şunlardan"), ({"yer": "ahır"}, "yer şunlardan"),
    ({"adimlar": ["Fungisit atılır.", "b", "c"]}, "ilaç"), ({"kazanc": "Verimin yüzde 91 artması beklenir."}, "geçmeyen sayı: 91"), ({"riskler": []}, "riskler"), ({"basari": ""}, "basari")])
def test_kod_kapisi(degis, beklenen):
    kaynak = [{"metin": "38%"}]
    assert dm.kusurlar(dm.coz(json.dumps(PLAN)), _hipotez(), kaynak) == []
    assert beklenen in " ".join(dm.kusurlar(dm.coz(json.dumps({**PLAN, **degis})), _hipotez(), kaynak))


def test_kusurlu_plan_duzeltilir_uygun_olmayan_fikir_nedeniyle_elenir(tmp_path):
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez(), "hip-2": _hipotez(hipotez="Başka fikir", bitti="2026-12-01")})
    rota = _model({**PLAN, "il": "Konya"}, PLAN, {"uygun": False, "neden": "Yazılım işi"})
    r = dm.calistir(None, db, db, hip, rota=rota, denetci=onay)
    assert (r["plan"], r["uygun_degil"], r["elenme_nedenleri"]) == (1, 1, ["Yazılım işi"]) and "il şunlardan" in rota.cagri[1]["duzeltmeler"][0]


def test_denetcinin_geri_cevirdigi_plan_panele_gitmez(tmp_path):
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez()})
    r = dm.calistir(None, db, db, hip, rota=_model(PLAN), denetci=lambda *a, **k: json.dumps({"verdict": "düzeltilmeli", "issues": ["Zarar verebilir"]}))
    assert (r["plan"], r["gecmedi"]) == (0, 1) and dm.yazi_konulari(Queue.load(db)) == []


def _deneme_yazisi(monkeypatch):
    monkeypatch.setitem(ornek_yazi._METIN, "fikir", FIKIR)
    return yazi("deneme", kaynak=(1, 2))


def test_deneme_yazisi_once_yazilir_panele_planiyla_gider(tmp_path, monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez()})
    dm.calistir(None, db, db, hip, rota=_model(PLAN), denetci=onay)
    metin, sistemler = _deneme_yazisi(monkeypatch), []

    def rota(yuk, system=None, validate=None):
        sistemler.append(system)
        return json.dumps(metin)
    r = ym.calistir(None, db, db, en_cok=1, rota=rota, denetci=onay, opener=_opener())
    assert (r["deneme_konusu"], r["yazi"], r["deneme_yazisi"]) == (1, 1, 1), Queue.load(db).get("yazi", "deneme|hip-1")
    assert "BU YAZI BİZİM YENİ FİKRİMİZİ" in sistemler[0]
    c = pb.adaylar(db)[0]
    assert c["konu"] == "yazi|deneme|hip-1" and c["category"] == "Deneme önerisi" and "| 1 | 1A |" in c["tr_cukurova_eval"] and "fikir henüz sınanmadı" in c["source_verification_note"]
    assert "Kaynaklar" in c["summary"] and "Tutmadı:" not in c["summary"], "plan yazının içine değil editör alanına girer"


def test_fikir_bolumu_kesin_dille_yazilamaz(monkeypatch):
    metin = _deneme_yazisi(monkeypatch)
    y = makale.coz(json.dumps(metin))
    assert makale.suzgec(y, "deneme", KAYNAK) == []
    next(b for b in y["bolumler"] if b["tur"] == "fikir")["metin"] = "Boru ile örtü birlikte kullanıldı ve nem uzun kaldı. " * 6
    assert any("kipiyle yaz" in s and "fikir" in s for s in makale.suzgec(y, "deneme", KAYNAK))


def test_tutan_ve_tutmayan_sonuc_yeni_hipotezin_malzemesi_olur(tmp_path, monkeypatch):
    ortak = {"sorun": "domates-verim-acigi", "yeni": "Boru ve örtü", "alisilmis": "Yalnız boru", "olcu": "verim", "birim": "kg/da", "il": "Adana", "ortak": "ortak-1", "ortak_turu": "çiftçi"}
    kayit = tmp_path / "d.json"
    kayit.write_text(json.dumps({"denemeler": [
        {**ortak, "kimlik": "bir-1", "durum": "bitti", "hipotez": "hip-0123456789ab", "sonuc": {"cumle": "Güvenilir bir fark görülmedi."}},
        {**ortak, "kimlik": "iki-2", "durum": "birakildi"}, {**ortak, "kimlik": "uc-3", "durum": "suruyor"}]}), encoding="utf-8")
    s = sd.sonuclar(kayit)
    assert [x["kimlik"] for x in s] == ["saha:bir-1", "saha:iki-2"] and "fark görülmedi" in s[0]["metin"] and "bırakıldı" in s[1]["metin"]
    m = hm.malzeme({}, [], {}, 1, date(2026, 12, 24), saha=s)
    assert {x["kimlik"] for x in m if x["no"].startswith("T")} == {"saha:bir-1", "saha:iki-2"} and "(T)" in hm.KUR


def test_hipotez_dosyasi_yalniz_okunur(tmp_path):
    assert dm.hm.oku(tmp_path / "yok.sqlite3") == {} and not (tmp_path / "yok.sqlite3").exists()
    _, hip = _hazir(tmp_path, **{"hip-1": _hipotez()})
    assert list(hm.oku(hip)) == ["hip-1"] and sqlite3.connect(hip).execute("SELECT count(*) FROM hipotez").fetchone() == (1,)


def test_plan_yapan_model_en_yakin_yayinlari_gorur_denenmis_fikir_elenir(tmp_path):
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez(sonuc_yayin=["10.5/b0", "10.5/yok"])})
    rota = _model({"uygun": False, "neden": "zaten denenmiş: Sap örtüsü"})
    assert dm.calistir(None, db, db, hip, rota=rota, denetci=onay)["elenme_nedenleri"] == ["zaten denenmiş: Sap örtüsü"]
    assert [y.split(":")[0] for y in rota.cagri[0]["yakin_yayinlar"]] == ["Sap örtüsü ve toprak nemi deneme sonucu 0"]


def test_yeni_birlesimin_kendisi_olculmemis_olan_once_gelir_denetci_goremedigi_sayimi_gormez(tmp_path):
    """24 Aralık 2026 gerçek model denemesi: sekiz adaydan ikisi, denetçi "10 yayın" sayısını doğrulayamadığı için elendi."""
    ilk_halka = _hipotez((hm.YAYIN_YOK, hm.DESTEK, hm.DESTEK), bitti="2026-12-25")
    assert [k for k, _ in dm.secilen({"hip-a": ilk_halka, "hip-b": _hipotez(bitti="2026-12-01")})] == ["hip-b", "hip-a"]
    db, hip = _hazir(tmp_path, **{"hip-1": _hipotez()})
    gorulen = []

    def denetci(yuk, *a, **k):
        gorulen.append(yuk if isinstance(yuk, str) else json.dumps(yuk, ensure_ascii=False))
        return json.dumps(UYGUN)
    dm.calistir(None, db, db, hip, rota=_model(PLAN), denetci=denetci)
    assert "Halka A iddiası" in gorulen[0] and "(2 yayın)" not in gorulen[0]
    assert "(2 yayın)" in Queue.load(db).get("deneme", "hip-1")["result"]["sayfa"] and "SON HALKA" in hm.KUR
