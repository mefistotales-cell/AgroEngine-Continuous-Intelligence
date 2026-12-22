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
    assert {x["sorun"] for x in q if x["sorun"]} == {s["id"] for s in SORUNLAR}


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
    assert sum(ozet["durum"].values()) == st.SORU_SAYISI and len(k) == ozet["bulgu"] and ozet["publish_enabled"] is False
    assert len({x["key"] for x in k}) == len(k) and all(x["payload"]["verification"] == "künye" for x in k)


def test_derle_hazineye_girer_ve_cozum_yazisini_besler(tmp_path):
    q = next(x for x in st.sorular() if x["sorun"] == "biber-para-etmiyor")
    ham = tmp_path / "ham"
    ham.mkdir()
    (ham / "kol-0.jsonl").write_text(json.dumps({"no": q["no"], "aday": [
        _aday("Pepper: " + q["arama"], cumle=f"Result: {q['arama']} changed by 20%.")]}) + "\n")
    ozet = st.derle(ham, tmp_path / "veri")
    assert ozet["durum"] == {"var": 1, "aranmadı": st.SORU_SAYISI - 1} and ozet["bulgu"] == 1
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
    monkeypatch.setattr(st, "sorular", lambda: [{"no": i, "soru": "s?", "arama": "a"} for i in (1, 2, 3)])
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
        return [_aday(q["arama"], q["arama"], cumle=f"{q['arama']} rose by 20%", ulkeler=["TR"])]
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
