"""Yazı masası: değerine göre seçim, uygulanabilirlik dosyası, yazı ve kuyruk (ağ ve model yok)."""
from __future__ import annotations

import json

import pytest

from app import kesif_motoru as km, knowledge, makale, uygulanabilirlik, yazi_masasi as ym, yenilik_takibi as yt
from app.analysis_queue import Queue
from tests.ornek_yazi import COK_UYDURMA, UYGUN, yazi
from tests.test_yenilik_takibi import CIKTI, _hazine, _opener, _rota as _sirali

DUZELT = {"verdict": "düzeltilmeli", "issues": ["Kesinlik abartılı"]}


@pytest.fixture(autouse=True)
def _agsiz(monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])


def _hazir(tmp_path, **degis):
    db = _hazine(tmp_path)
    yt.calistir(None, db, db, rota=_sirali({**CIKTI, **degis}), opener=_opener())
    return db


def _denetci(*kararlar):
    sira = list(kararlar)
    return lambda payload, system, validate: json.dumps(sira.pop(0))


def _calis(db, *yazilar, denetci=(UYGUN,), **ek):
    cagri, sira = [], list(yazilar) or [yazi()]

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
    r = ym.calistir(None, db, db, rota=rota, denetci=denetci if callable(denetci) else _denetci(*denetci), opener=_opener(), **ek)
    return r, cagri


def _gorev(db):
    return next(t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi")


def test_yazi_uygulanabilirlik_dosyasiyla_yazilir_ve_tekrar_yazilmaz(tmp_path):
    db = _hazir(tmp_path)
    r, cagri = _calis(db, yazi(ek="Su kullanımı yüzde 38 azaldı."))
    assert r["yazi"] == 1 and r["publish_enabled"] is False
    assert [k["tur"] for k in cagri[0]["kaynaklar"]] == ["ana deneme", "Türkiye üretimi", "Türkiye iklimi", "Türkiye senaryosu"], "yazara tarla dilinde tür adı gider"
    notlar = cagri[0]["notlar"]
    assert notlar["fayda"] == CIKTI["fayda"] and notlar["nasil_uygulanir"] == CIKTI["nasil_uygulanir"]
    assert "bilinmiyor" not in json.dumps(notlar, ensure_ascii=False) and "turkey_fit" not in notlar["yenilik"]
    s = _gorev(db)["result"]
    assert s["bicim"] == makale.BICIM and s["kategori"] == "Araştırma yazısı" and "?" not in s["govde"] and "https://doi.org/10.1234/drip.0" in s["govde"]
    r, cagri = _calis(db, denetci=())
    assert (r["konu"], r["aday"]) == (1, 0) and cagri == [], "aynı girdiyle yapay zekâ ikinci kez çağrılmaz"


def test_eski_bicimdeki_yazi_yeniden_yazilir(tmp_path):
    db = _hazir(tmp_path)
    q = Queue.load(db)
    konu = next(e["key"] for e in knowledge.latest(db, ["technology"]) if e["origin"] == yt.KAYNAK)
    q.done("yazi", konu, "eski-girdi", {"status": "editor_review", "govde": "Kısaca\nSorun ne", "baslik": "Eski"})
    q.save()
    assert _calis(db)[0]["yazi"] == 1 and _gorev(db)["result"]["bicim"] == makale.BICIM


def test_uydurma_sayi_duzeltmeye_gider(tmp_path):
    r, cagri = _calis(_hazir(tmp_path), yazi(ek=COK_UYDURMA), yazi())
    assert r["yazi"] == 1 and "77" in cagri[1]["duzeltmeler"][0] and cagri[1]["onceki_yazi"]


def test_denetimden_gecmeyen_yazi_editore_gitmez(tmp_path):
    db = _hazir(tmp_path)
    r, _ = _calis(db, denetci=(DUZELT, DUZELT, DUZELT))
    assert r["yazi"] == 0 and r["denetimden_gecmedi"] == 1
    assert _gorev(db)["status"] == "pending" and "Kesinlik abartılı" in _gorev(db)["last_error"]


def test_beklenmedik_hata_yalniz_o_yaziyi_durdurur(tmp_path):
    """23 Aralık 2026: tek yazıdaki dosya hatası bütün adımı düşürmüş, o döngüde hiç yazı çıkmamıştı."""
    db, sira = _hazine(tmp_path, 2), [KeyError("beklenmedik")]
    for _ in range(2):
        yt.calistir(None, db, db, rota=_sirali(CIKTI, CIKTI), opener=_opener())
    asil = makale.yaz

    def yaz(*a, **k):
        if sira:
            raise sira.pop()
        return asil(*a, **k)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(makale, "yaz", yaz)
        m.setattr(ym, "_ayni_yazi", lambda *a: False)
        r, _ = _calis(db, denetci=lambda *a, **k: json.dumps(UYGUN))
        assert (r["aday"], r["yazi"], r["hata"]) == (2, 1, 1), r
        assert sorted(t["status"] for t in Queue.load(db).tasks.values() if t["kind"] == "yazi") == ["done", "pending"]
    (tmp_path / "b").mkdir()
    db = _hazir(tmp_path / "b")
    with pytest.MonkeyPatch.context() as m:
        m.setattr(makale, "yaz", lambda *a, **k: {}["yok"])
        with pytest.raises(KeyError):  # hiç yazı çıkmadıysa adım başarısız görünür
            _calis(db)
    assert "KeyError" in _gorev(db)["last_error"], "hata görevde kayıtlıdır"


def test_denetim_kesintisinde_yazi_bekler_saglayici_yoksa_gorev_acilmaz(tmp_path):
    def hata(*a, **k):
        raise RuntimeError("HTTP 429")
    db = _hazir(tmp_path)
    r, _ = _calis(db, denetci=hata)
    assert r["yazi"] == 0 and r["hata"] == 1

    def yok(*a, **k):
        raise RuntimeError("Model credentials or model ID not configured")
    (tmp_path / "b").mkdir()
    db = _hazir(tmp_path / "b")
    r = ym.calistir(None, db, db, rota=yok, opener=_opener())
    assert r["bekleyen"] == 1 and r["hata"] == 0 and not [t for t in Queue.load(db).tasks.values() if t["kind"] == "yazi"]


def test_denetimi_kalan_yazi_sonraki_dongude_yeniden_yazilmaz(tmp_path):
    def hata(*a, **k):
        raise RuntimeError("HTTP 429")
    db = _hazir(tmp_path)
    _calis(db, denetci=hata)
    q = Queue.load(db)
    gorev = next(t for t in q.tasks.values() if t["kind"] == "yazi")
    assert gorev["result"]["kalan"]["duzeltmeler"] == [] and gorev["result"]["kalan"]["kaynaklar"][0]["kaynak"] == "https://doi.org/10.1234/drip.0"
    gorev["updated_at"] = "2026-12-01T00:00:00"  # bekleme süresi doldu
    q.save()
    r, cagri = _calis(db)
    assert r["yazi"] == 1 and cagri == [], "yalnız denetim yapılır"


def _kesif(urun, olcu, mevsim, aylar, r, gun, **ek):
    olcum = {"urun": urun, "olcu": olcu, "mevsim": mevsim, "aylar": aylar, "r": r, "p_ortak": .001, "etki_yuzde": 12.5 if r > 0 else -4.0, "etki_birimi": "+1", "il_sayisi": 30,
             "ayni_yon_yuzde": 90, "oteki": "sıcaklık" if olcu == "yağış" else "yağış", "r_oteki_sabit": r, "tahmin_kazanci_yuzde": 3.0,
             "guclu_iller": ["Konya", "Yozgat"], "uymayan_iller": []}
    return gun, km.kayit(olcum, [2004, 2025], "o", kaynak="varsayim" if ek else "kesif_motoru", ek=ek)


def test_derleme_konusu_yazi_olmaz_yapay_zeka_cagrilmaz(tmp_path):
    """Derleme yazarı rapor diline çeker; tarla denemesi yazılır, derleme çağrı yapılmadan elenir."""
    assert ym.derleme_mi("A systematic review of drip irrigation") and ym.derleme_mi("Kısıntılı sulama literatür taraması")
    assert not ym.derleme_mi("Drip irrigation in cotton") and not ym.derleme_mi("peer-reviewed field trial")
    db = _hazir(tmp_path, ad="Pamukta damla sulama derlemesi")
    r, cagri = _calis(db)
    assert r["yazi"] == 0 and r["konu"] == 0 and cagri == [], "adı derleme olan yenilik konu listesine girmez"
    ana = {"tur": "ana araştırma", "baslik": "A meta-analysis of deficit irrigation", "yil": 2025, "metin": "Water use fell by 12 percent.", "kaynak": "https://doi.org/10.1/a"}
    with pytest.raises(ValueError, match="derleme"):
        ym._ana_kaynaklar({"doi": [], "ana": [ana]}, None)
    with pytest.raises(ValueError, match="derleme"):
        ym._ana_kaynaklar({"doi": [], "ana": [{**ana, "baslik": "Review of cotton irrigation"}]}, None)
    assert ym._ana_kaynaklar({"doi": [], "ana": [ana]}, None, editor=True)[0]["baslik"].startswith("A meta-analysis")


def _istek(anahtar):
    return {f"yazi|{anahtar}": {"kimlik": "d1", "gerekce": "Girişi sadeleştir", "metin": "Eski yazı metni burada duruyor."}}


def _yenilik_anahtari(db):
    return next(e["key"] for e in knowledge.latest(db, ["technology"]) if e["origin"] == yt.KAYNAK)


def test_editor_duzeltmesi_derleme_ve_uymayan_elemeyi_asar(tmp_path):
    """Düzeltme istenen yazı derleme ya da Türkiye'ye uymayan konu olsa da yeniden yazılır; istek yokken eleme durur."""
    derleme = _kart(species="pamuk", name="Damla sulama derlemesi", field_trial="iki sezon tarla denemesi", sonuclar=[{"sayi": "38"}])
    assert ym.haber_degeri(derleme) is None and ym.haber_degeri(derleme, derleme_izin=True) is not None
    gdo = _kart(species="mısır", name="TELA GDO'lu mısır derlemesi", field_trial="tarla denemesi", sonuclar=[{"sayi": "40"}])
    assert ym.haber_degeri(gdo, derleme_izin=True) is None, "GDO elemesi düzeltmede de durur"

    db = _hazir(tmp_path, ad="Pamukta damla sulama derlemesi")
    anahtar = _yenilik_anahtari(db)
    assert _calis(db)[0]["konu"] == 0
    r, cagri = _calis(db, istekler=_istek(anahtar))
    assert (r["konu"], r["yazi"], r["duzeltme_istegi"], r["derleme"]) == (1, 1, 1, 0) and cagri[0]["editor_istegi"] == "Girişi sadeleştir"

    (tmp_path / "u").mkdir()
    db = _hazir(tmp_path / "u", ad="Moringa yaprağıyla pamukta tasarruf")
    anahtar = _yenilik_anahtari(db)
    assert _calis(db)[0]["uymayan"] == 1
    r, cagri = _calis(db, istekler=_istek(anahtar))
    assert (r["uymayan"], r["yazi"], r["duzeltme_istegi"]) == (0, 1, 1) and cagri
    moringa = {"tur": "ana araştırma", "baslik": "Moringa oleifera leaf meal", "yil": 2025, "metin": "Yield rose by 12 percent.", "kaynak": "https://doi.org/10.1/m"}
    with pytest.raises(ValueError, match="moringa"):
        ym._ana_kaynaklar({"doi": [], "ana": [moringa]}, None)
    assert ym._ana_kaynaklar({"doi": [], "ana": [moringa]}, None, editor=True)[0]["baslik"].startswith("Moringa")

    (tmp_path / "t").mkdir()
    db, inceleme = _hazine(tmp_path / "t"), tmp_path / "t" / "reviewed"
    inceleme.mkdir()
    q = Queue.load(db)
    (inceleme / "r1.json").write_text(json.dumps({"review_status": "reviewed", "gap": "A systematic review of drip irrigation in cotton",
                                                   "sources": [{"url": "https://doi.org/10.1234/r1", "excerpt": "cotton drip"}]}), encoding="utf-8")
    q.done("draft", "r1", "g", {"status": "editor_review", "draft": "Hangi sorunu çözüyor?"})
    q.save()
    assert ym._taslak_konulari(Queue.load(db), inceleme) == []
    assert ym._taslak_konulari(Queue.load(db), inceleme, _istek("taslak|r1"))[0]["anahtar"] == "taslak|r1"
    r, cagri = _calis(db, incelenen=inceleme, istekler=_istek("taslak|r1"))
    assert (r["konu"], r["yazi"], r["duzeltme_istegi"]) == (1, 1, 1) and cagri[0]["editor_istegi"] == "Girişi sadeleştir"

    (tmp_path / "h").mkdir()
    db = tmp_path / "h" / "research.duckdb"
    for i in range(2):
        knowledge.store(db, [knowledge.entry("research", f"doi:10.1234/h{i}",
                                            {"title": f"Deficit irrigation maize {i}", "subjects": ["maize"], "finding": "Water use fell by 38 percent.",
                                             "location": "Spain", "design": "field", "doi": f"10.1234/h{i}", "year": 2020,
                                             "sentences": ["Water use fell by 38 percent."]},
                                            [f"https://doi.org/10.1234/h{i}"], "test")], "2026-12-22")
    knowledge.store(db, [knowledge.entry("synthesis", "s1", {
        "title": "Mısır sulama", "subjects": ["maize"], "finding": "Verim korundu.", "evidence": "iki yayın",
        "measures": {"yayin": 2}, "advice": [{"ne": "suyu ayır", "kim": "üretici", "nasil": "çizelge", "kazanc": "su"}],
        "studies": [{"doi": "10.1234/h0"}, {"doi": "10.1234/h1"}], "result": "Kısıntılı sulama işe yaradı.",
        "reasons": [{"metin": "Su kritik dönemde."}], "turkey": "Uygulanırsa su azalır.",
        "material": [{"tur": "makale", "baslik": "Mısırda kısıntılı sulama derlemesi",
                      "sources": ["https://doi.org/10.1234/h0", "https://doi.org/10.1234/h1"]}],
        "query": "deficit irrigation maize"}, ["https://doi.org/10.1234/h0"], "test")], "2026-12-22")
    kayitlar = knowledge.latest(db, kinds=["research", "synthesis"])
    assert ym._havuz_konulari(kayitlar) == []
    assert ym._havuz_konulari(kayitlar, _istek("havuz|s1|0"))[0]["anahtar"] == "havuz|s1|0"
    r, cagri = _calis(db, yazi(kaynak=(1, 2)), istekler=_istek("havuz|s1|0"))
    assert (r["konu"], r["yazi"], r["duzeltme_istegi"]) == (1, 1, 1) and cagri[0]["editor_istegi"] == "Girişi sadeleştir"


def test_turkiyeye_uymayan_ve_sayisiz_arastirma_icin_yapay_zeka_cagrilmaz(tmp_path):
    db = _hazir(tmp_path, ad="Moringa yaprağıyla pamukta tasarruf")
    r, cagri = _calis(db)
    assert (r["uymayan"], r["yazi"]) == (1, 0) and cagri == []
    ana = {"tur": "ana araştırma", "baslik": "Cotton", "yil": 2025, "metin": "Water use fell.", "kaynak": "https://doi.org/10.1/a"}
    konu = {"doi": [], "ana": [ana]}
    with pytest.raises(ValueError, match="ölçülmüş sayı yok"):
        ym._ana_kaynaklar(konu, None)
    with pytest.raises(ValueError, match="yılı bilinmiyor"):
        ym._ana_kaynaklar({**konu, "ana": [{**ana, "yil": None}]}, None)
    with pytest.raises(ValueError, match="moringa"):
        ym._ana_kaynaklar({**konu, "ana": [{**ana, "baslik": "Moringa oleifera leaf meal"}]}, None)


def test_sistemin_kendi_bulgulari_tek_yazida_birbirine_baglanir(tmp_path):
    db = tmp_path / "research.duckdb"
    for gun, k in (_kesif("arpa", "yağış", "ilkbahar", [4, 5, 6], .34, "2026-12-20"), _kesif("buğday", "yağış", "ilkbahar", [4, 5, 6], .23, "2026-12-20"),
                   _kesif("çavdar", "yağış", "nisan–mayıs", [4, 5], .33, "2026-12-21", proposed_reason="Sapa kalkmada su ister."),
                   _kesif("buğday", "sıcaklık", "mayıs–haziran", [5, 6], -.22, "2026-12-21", proposed_reason="Sıcak taneyi küçültür."),
                   _kesif("buğday", "yağış", "nisan", [4], .2, "2026-12-21"), _kesif("pamuk", "yağış", "yaz", [7, 8, 9], .3, "2026-12-21")):
        knowledge.store(db, [k], gun)
    konular = {k["anahtar"]: k for k in ym._kesif_konulari(knowledge.latest(db, ["discovery"]))}
    assert set(konular) == {"kesif:arpa|yağış|ilkbahar", "kesif:buğday|sıcaklık|mayıs–haziran", "kesif:pamuk|yağış|yaz"}, "yön ve dönem ayrıysa yazı da ayrıdır"
    k = konular["kesif:arpa|yağış|ilkbahar"]
    assert [x["tur"] for x in k["ana"]] == ["ana araştırma", "bağlantılı araştırma", "bağlantılı araştırma", makale.ANA_VERI]
    assert k["ana"][1]["baslik"].startswith("buğday verimi ve ilkbahar") and k["urun_metni"] == "arpa buğday çavdar" and k["arama"] == "barley wheat yield precipitation variability"
    assert "yüzde 12,5 daha yüksek" in k["notlar"]["bulgu"] and "neden değildir" in k["notlar"]["bulgu"]
    assert konular["kesif:buğday|sıcaklık|mayıs–haziran"]["notlar"]["olasi_neden"] == "öneri: Sıcak taneyi küçültür."

    uyari = "Bu birlikte değişim, neden olduğunu tek başına göstermez."
    ornek = json.loads(json.dumps(yazi("kesif", kaynak=(1, 2), ek=uyari), ensure_ascii=False).replace("yüzde 38", "yüzde 90"))
    r, cagri = _calis(db, ornek, denetci=(UYGUN,) * 3)
    assert r["yazi"] == 3 and any(c["kaynaklar"][0]["baslik"].startswith("arpa verimi") for c in cagri)
    s = next(t for t in Queue.load(db).tasks.values() if t["subject"] == "kesif:arpa|yağış|ilkbahar")["result"]
    assert "AgroEngine çözümlemesi (2004-2025 TÜİK il verimi)" in s["govde"] and "chirps" in s["govde"], "veri kaynağı kaynakçada durur"
    knowledge.store(db, [_kesif("tritikale", "yağış", "mart–nisan", [3, 4], .2, "2026-12-22")[1]], "2026-12-22")
    assert _calis(db, denetci=())[0]["aday"] == 0, "yazılmış konuya yeni ürün eklenince yazı baştan yazılmaz"


def _kart(sorun="", sonuclar=(), **r):
    return {"record": {"name": "n", "species": "", "field_trial": "", "evidence_level": "", **r}, "sorun": sorun, "sonuclar": list(sonuclar)}


@pytest.mark.parametrize("kart, secilir", [
    (_kart(species="pamuk", field_trial="iki sezon tarla denemesi"), True),
    (_kart(species="muz", evidence_level="bahçe denemesi", sonuclar=[{"sayi": "12"}]), True),
    (_kart(species="süt sığırı", field_trial="ahır denemesi", sorun="yem pahalı"), True),
    (_kart(species="pamuk", evidence_level="laboratuvar çalışması", sonuclar=[{"sayi": "3"}]), False),
    (_kart(species="mısır", name="TELA GDO'lu mısır", field_trial="tarla denemesi", sonuclar=[{"sayi": "40"}]), False),
    (_kart(species="soya", principle="transgenic soybean line", field_trial="tarla denemesi"), False),
    (_kart(species="böcek unu"), False),
    (_kart(species="şarap", field_trial="Saha veya sera denemesi belirtilmemiş"), False),
    (_kart(species="pamuk", name="Damla sulama derlemesi", field_trial="iki sezon tarla denemesi", sonuclar=[{"sayi": "38"}]), False),
    (_kart(species="buğday", name="Yield under deficit irrigation", principle="systematic review of trials", field_trial="tarla denemesi", sonuclar=[{"sayi": "12"}]), False),
])
def test_haber_degeri(kart, secilir):
    assert (ym.haber_degeri(kart) is not None) is secilir


def test_haber_degeri_yuksek_konu_once_yazilir(tmp_path):
    db = _hazine(tmp_path, n=2)
    zayif = {**CIKTI, "ad": "Pamukta örtü", "saha_denemesi": "tarla denemesi", "sonuclar": []}
    yt.calistir(None, db, db, rota=_sirali(zayif, {**CIKTI, "ad": "Damla"}), opener=_opener())
    r, cagri = _calis(db, en_cok=1)
    assert (r["konu"], r["aday"], r["bekleyen"]) == (2, 1, 1) and cagri[0]["notlar"]["yenilik"]["name"] == "Damla"


def test_editorun_onayladigi_eksik_soru_cevap_degil_yazi_olur(tmp_path):
    db, inceleme = _hazine(tmp_path), tmp_path / "reviewed"
    inceleme.mkdir()
    q = Queue.load(db)
    for ad, konu in (("a1", "Drip irrigation spreads in cotton"), ("b2", "TELA maize, a genetically modified crop"), ("c3", "FAOSTAT karşılaştırması")):
        doi = [] if ad == "c3" else [{"url": f"https://doi.org/10.1234/{ad}", "excerpt": "cotton"}]
        (inceleme / f"{ad}.json").write_text(json.dumps({"review_status": "reviewed", "gap": konu, "sources": doi}), encoding="utf-8")
        q.done("draft", ad, "g", {"status": "editor_review", "draft": "Hangi sorunu çözüyor?"})
    q.save()
    r, cagri = _calis(db, incelenen=inceleme)
    assert (r["konu"], r["yazi"]) == (1, 1) and cagri[0]["notlar"]["dunyadaki_gelisme"].startswith("Drip")
    assert _gorev(db)["subject"] == "taslak|a1"


def test_ayni_yayinlardan_ikinci_yazi_cikmaz():
    """Son denemede aynı süt ve sıcak stresi yayınlarından iki ayrı yazı çıktı."""
    konu = {"anahtar": "havuz|b|0", "doi": [], "ana": [{"tur": "ana araştırma", "kaynak": f"https://doi.org/10.1/{i}"} for i in range(5)]}
    adres = lambda *n: {f"https://doi.org/10.1/{i}" for i in n}
    assert ym._ayni_yazi(konu, {"havuz|a|0": adres(0, 1, 2, 3)}) and not ym._ayni_yazi(konu, {"havuz|a|0": adres(0, 1, 2)})
    assert not ym._ayni_yazi(konu, {"havuz|b|0": adres(0, 1, 2, 3, 4)}), "konunun kendi yazısı yenilenebilir"
    assert not ym._ayni_yazi({**konu, "plan": "kesif"}, {"havuz|a|0": adres(0, 1, 2, 3, 4)})
    assert ym._ayni_yazi({"anahtar": "t", "doi": ["10.1/A"]}, {"x": {"https://doi.org/10.1/a"}})
