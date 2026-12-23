"""5.000 soruluk talimat: liste, eleme, derleme ve hazine kaydı (ağ yok)."""
from __future__ import annotations

from datetime import date
import json

import pytest

from app import arastirma_kuyrugu as aq, cozum_uretici, knowledge, multilingual_pilot as mp, soru_talimati as st
from app.hafiza import Hafiza

SORUNLAR = json.loads(aq.SORUN_DOSYASI.read_text(encoding="utf-8"))["sorunlar"]


def _aday(baslik, ozet="", cumle="Drip irrigation raised pepper yield by 20%.", doi="10.1/x", **ek):
    return {"anahtar": doi, "doi": doi, "url": None, "baslik": baslik, "ozet": ozet, "yil": 2024, "ulkeler": [],
            "cozumler": [{"cumle": cumle, "tur": "olculmus_etki"}] if cumle else [], **ek}


def test_bes_bin_tekil_soru_ve_her_sorun_kapsanir():
    q = st.sorular()
    assert [x["no"] for x in q] == list(range(1, st.SORU_SAYISI + 1))
    assert len({x["soru"] for x in q}) == len({x["arama"].lower() for x in q}) == st.SORU_SAYISI
    assert all(x["soru"].endswith("?") and "{" not in x["soru"] + x["arama"] for x in q)
    ek = st.ek_sorular()
    assert {x["sorun"] for x in q + ek if x["sorun"]} == {s["id"] for s in SORUNLAR}
    assert not {x["arama"].lower() for x in q} & {x["arama"].lower() for x in ek}


def test_eleme_konu_disini_ve_turkiye_disini_almaz():
    q = {"tur": "cozum", "arama": "pepper drip irrigation yield water saving", "urun": "pepper", "capa": "pepper"}
    iyi = _aday("Drip irrigation of pepper", "yield and water saving")
    assert st.durum(st.ele(q, [iyi, _aday("Drip irrigation of maize", "yield water saving")])) == "var"
    assert st.ele(q, [_aday("Pepper market history")]) == []
    assert st.durum(st.ele(q, [{**iyi, "cozumler": [{"cumle": "Pepper is a popular vegetable.", "tur": "nitel_etki"}]}])) == "zayıf"
    assert st.ele({**q, "tur": "turkiye"}, [iyi]) == [] and st.ele({**q, "tur": "turkiye"}, [{**iyi, "ulkeler": ["TR"]}])


def test_yontem_cumlesi_bulgu_sayilmaz_soruya_degen_cumle_one_gelir():
    q = {"tur": "cozum", "arama": "pepper drip irrigation yield", "urun": "pepper", "capa": "pepper"}
    c = [{"cumle": x, "tur": "nitel_etki"} for x in (
        "The present study deals with drip irrigation of pepper.", "Irrigation was cheaper.",
        "This study found that drip irrigation raised pepper yield.")]
    (a,) = st.ele(q, [{**_aday("Drip irrigation of pepper", "yield"), "cozumler": c}])
    assert [x["cumle"][:10] for x in a["bulgu"]] == ["This study", "Irrigation"]


def test_depodaki_sonuclar_tutarli():
    ozet = json.loads((st.VERI / "ozet.json").read_text(encoding="utf-8"))
    k = st.kayitlar()
    assert sum(ozet["durum"].values()) == st.SORU_SAYISI + st.SEBEP_SONUC_SAYISI and "aranmadı" not in ozet["durum"] and ozet["publish_enabled"] is False
    assert 0 <= ozet["bulgu"] - len(k) <= 0.01 * ozet["bulgu"]  # fark: konu kapısının elediği tarım dışı yayınlar
    assert len({x["key"] for x in k}) == len(k) and all(x["payload"]["verification"] == "künye" for x in k)


def test_derle_hazineye_girer_ve_cozum_yazisini_besler(tmp_path):
    q = next(x for x in st.sorular() if x["sorun"] == "biber-para-etmiyor")
    ham = tmp_path / "ham"
    ham.mkdir()
    (ham / "kol-0.jsonl").write_text(json.dumps({"no": q["no"], "aday": [
        _aday("Pepper: " + q["arama"], cumle=f"Result: {q['arama']} changed by 20%.")]}) + "\n")
    ozet = st.derle(ham, tmp_path / "veri")
    assert ozet["durum"] == {"var": 1, "aranmadı": len(st.tum_sorular()) - 1} and ozet["bulgu"] == 1
    (k,) = st.kayitlar(tmp_path / "veri")
    assert k["payload"]["verification"] == "künye" and k["sources"] == ["https://doi.org/10.1/x"]
    db = tmp_path / "h.duckdb"
    assert knowledge.yeni_olanlar(db, [k]) == [k]
    knowledge.store(db, [k], "2026-12-22")
    assert knowledge.yeni_olanlar(db, [k]) == []
    sorun = next(s for s in SORUNLAR if s["id"] == "biber-para-etmiyor")
    bulgu, ek = cozum_uretici.bulgular(sorun, knowledge.latest(db, kinds=["research"]), Hafiza.ac(db))
    assert bulgu[0]["kaynak"] == "https://doi.org/10.1/x" and ek == set()


def test_tara_kaldigi_yerden_surer(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "tum_sorular", lambda: [{"no": i, "soru": "s?", "arama": "a"} for i in (1, 2, 3)])
    aranan = []

    def ara(ist, q, t, yildan=2005):
        aranan.append(q["no"])
        if len(aranan) == 1:
            raise mp.Erisilemedi("HTTP 503")
        return []
    monkeypatch.setattr(st, "ara", ara)
    assert st.tara(tmp_path, 1, istemci=object()) == {"aranan": 3, "hata": 1}
    assert st.tara(tmp_path, 1, istemci=object()) == {"aranan": 1, "hata": 0}
    assert aranan == [1, 2, 3, 1]


def test_gunluk_sirayla_doner_ve_yalniz_yeni_bulguyu_yazar(tmp_path, monkeypatch):
    db, aranan = tmp_path / "h.duckdb", []

    def ara(ist, q, t, yildan=2005):
        aranan.append((q["no"], yildan))
        return [_aday(q["arama"], q["arama"], cumle=f"Response to {q['arama']} rose by 20%", ulkeler=["TR"])]
    monkeypatch.setattr(st, "ara", ara)
    r = st.gunluk(tmp_path / "o", db, date(2026, 12, 23), adet=2, istemci=object())
    assert r["aranan"] == 2 and r["yeni_bulgu"] == 1 and aranan == [(1, 2025), (2, 2025)]
    assert st.gunluk(tmp_path / "o", db, date(2026, 12, 24), adet=2, istemci=object())["ilk_soru"] == 3
    assert st.gunluk(tmp_path / "o", db, date(2026, 12, 23), adet=2, istemci=object())["yeni_bulgu"] == 0


def test_gunluk_hic_arayamazsa_adim_basarisiz(tmp_path, monkeypatch):
    def ara(*a, **k):
        raise mp.Erisilemedi("HTTP 429")
    monkeypatch.setattr(st, "ara", ara)
    with pytest.raises(SystemExit):
        st.gunluk(tmp_path / "o", tmp_path / "h.duckdb", date(2026, 12, 23), istemci=object())


def test_sebep_sonuc_iki_bin_tekil_ve_dort_alan():
    q = st.sebep_sonuc_sorulari()
    hepsi = st.tum_sorular()
    assert len(q) == st.SEBEP_SONUC_SAYISI and [x["no"] for x in hepsi] == list(range(1, len(hepsi) + 1))
    assert len({x["soru"] for x in hepsi}) == len(hepsi)
    assert {x["grup"] for x in q} == {"il-ürün", "hayvancılık", "teknoloji", "makine-tesisat"}
    assert all(x["soru"].endswith("?") and "{" not in x["soru"] + x["arama"] + x.get("yedek", "") for x in q)
    assert [st._da(x) for x in ("Konya", "Mersin", "Yozgat", "Tokat", "Iğdır", "Muş", "Bitlis")] == [
        "Konya'da", "Mersin'de", "Yozgat'ta", "Tokat'ta", "Iğdır'da", "Muş'ta", "Bitlis'te"]


def test_yerel_bulgu_yoksa_genel_neden_bir_kez_aranir(monkeypatch):
    q = next(x for x in st.sebep_sonuc_sorulari() if x.get("yedek"))
    aranan, bellek = [], {}

    def ara(ist, s, t, yildan=2005):
        aranan.append(s["arama"])
        return [_aday(s["arama"], s["arama"], cumle=f"{s['arama']} fell by 20%")] if s["arama"] == q["yedek"] else []
    monkeypatch.setattr(st, "ara", ara)
    for _ in 1, 2:
        assert st.ara_ele(None, q, None, bellek=bellek)[0]["bulgu"]
    assert aranan == [q["arama"], q["yedek"], q["arama"]]


def test_openalex_hakki_dolunca_crossref_ve_europepmc_aranir(monkeypatch):
    q = {"arama": "wheat yield gap", "tur": "neden", "urun": "wheat", "capa": "wheat"}

    def oa(*a, **k):
        raise mp.Erisilemedi("OpenAlex: kalan günlük hak araştırma havuzuna ayrıldı, istek gönderilmedi")
    monkeypatch.setattr(mp, "openalex_ara", oa)
    monkeypatch.setattr(mp, "europepmc_ara", lambda *a, **k: [])
    monkeypatch.setattr(mp, "crossref_ara", lambda *a, **k: [
        {"doi": "10.1/w", "kimlik": "doi:10.1/w", "url": None, "baslik": "Wheat yield gap", "ozet": "Yield gap closed by 20%.",
         "yil": 2020, "ulkeler": []}])
    rows = st.ara(object(), q, __import__("app.cozum_kesfi", fromlist=["terimler"]).terimler())
    assert [r["doi"] for r in rows] == ["10.1/w"]


def test_il_urun_sinyalleri():
    from scripts import il_urun_konulari as iu
    seri = lambda f: {y: (f(y), 1000, 1000) for y in range(2013, 2026)}
    ulke = seri(lambda y: 1000)
    adlar = lambda s: [x[0] for x in iu.sinyaller(s, ulke)]
    assert adlar(seri(lambda y: 1000)) == ["verim_duraklama"]
    assert adlar(seri(lambda y: 1000 - 30 * (y - 2013))) == ["verim_dususu", "verim_acigi"]
    assert adlar({y: (1000 if y < 2020 else 300, 1000 if y < 2020 else 300, 1000 if y < 2020 else 300) for y in range(2013, 2026)}) == [
        "verim_duraklama", "alan_kaybi"]
    assert adlar({2013: (1, 1, 1)}) == []
