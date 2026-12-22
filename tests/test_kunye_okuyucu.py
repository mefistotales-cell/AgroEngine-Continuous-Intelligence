"""Künye okuyucu: özetten bulgu, geri çekilen yayın, ikinci koşu ve kaynak kesintisi (ağ yok)."""
from datetime import date, timedelta
import json
from pathlib import Path
import re
from urllib.parse import unquote_plus

from app import knowledge, kunye_okuyucu as ko, multilingual_pilot as mp

GUN = date(2026, 12, 22)
KUNYE = "künye: bulgu metni okunmadı; editör ya da tam metin incelemesi gerekir"
OZET = "This study aimed to test drip irrigation. Drip irrigation increased tomato yield by 20% compared with furrow irrigation."


class Kaynak:
    """Sahte OpenAlex: {doi: (özet, geri çekildi mi)}; `hata` verilirse her istekte onu fırlatır."""

    def __init__(self, yayinlar, hata=None):
        self.yayinlar, self.hata, self.istek = yayinlar, hata, []

    def json(self, url):
        sorulan = re.search(r"doi:([^&]*)", unquote_plus(url)).group(1).split("|")
        self.istek.append(sorulan)
        if self.hata:
            raise self.hata
        sonuc = []
        for d in sorulan:
            if d in self.yayinlar:
                ozet, cekildi = self.yayinlar[d]
                dizin = {}
                for i, s in enumerate(ozet.split()):
                    dizin.setdefault(s, []).append(i)
                sonuc.append({"doi": "https://doi.org/" + d, "title": "x", "abstract_inverted_index": dizin, "is_retracted": cekildi})
        return {"results": sonuc}


def _kayit(d, bulgu=KUNYE, ek="g1", baslik="Drip irrigation of tomato", **alan):
    return knowledge.entry("research", f"doi:{d}|{ek}", {
        "title": baslik, "subjects": ["tomato"], "finding": bulgu, "location": "Türkiye", "design": "hakemli makale", "doi": d,
        "verification": "künye", "authors": ["A"], **alan}, [f"https://doi.org/{d}"], origin="science")


def _hazine(tmp_path, *kayitlar):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, kayitlar, "2026-12-20")
    return db


def _calis(tmp_path, db, kaynak, gun=GUN, **ek):
    return ko.calistir(tmp_path / "out", db, tmp_path / "durum.json", gun=gun, istemci=kaynak, **ek)


def _son(db, **ek):
    return {e["key"]: e for e in knowledge.latest(db, ["research"], **ek)}


def test_ozetten_bulgu_yazilir_oteki_alanlar_korunur_ikinci_kosu_surum_uretmez(tmp_path):
    db = _hazine(tmp_path, _kayit("10.1000/a", revision=2), _kayit("10.1000/a", ek="g2"))
    k = Kaynak({"10.1000/a": (OZET, False)})
    r = _calis(tmp_path, db, k)
    assert (r["bakilan"], r["bulgu"], r["yeni_surum"], r["kalan"]) == (1, 1, 2, 0) and r["publish_enabled"] is False
    p = _son(db)["doi:10.1000/a|g1"]["payload"]
    assert p["finding"].startswith("Drip irrigation increased tomato yield by 20%")
    assert (p["finding_type"], p["measured_effects"], p["revision"], p["abstract_read"]) == ("olculmus_etki", 1, 3, "2026-12-22")
    assert (p["authors"], p["location"], p["verification"]) == (["A"], "Türkiye", "künye")
    assert _calis(tmp_path, db, k)["yeni_surum"] == 0 and len(k.istek) == 1


def test_ozeti_ya_da_bulgusu_olmayan_30_gun_sonra_yeniden_denenir(tmp_path):
    db = _hazine(tmp_path, _kayit("10.1000/bos"), _kayit("10.1000/yok"), _kayit("10.1000/amac"))
    k = Kaynak({"10.1000/bos": ("", False), "10.1000/amac": ("This study aimed to test drip irrigation of tomato.", False)})
    r = _calis(tmp_path, db, k)
    assert (r["bulgu"], r["ozet_yok"], r["bulgu_cikmadi"], r["kalan"]) == (0, 2, 1, 3)
    notlar = {a.split("/")[1].split("|")[0]: e["payload"]["abstract_note"] for a, e in _son(db).items()}
    assert notlar == {"bos": "özet yok", "yok": "OpenAlex kaydı yok", "amac": "özetten bulgu çıkmadı"}
    assert _calis(tmp_path, db, k, GUN + timedelta(days=29))["bakilan"] == 0
    k.yayinlar["10.1000/bos"] = (OZET, False)
    assert _calis(tmp_path, db, k, GUN + timedelta(days=30))["bulgu"] == 1
    assert "abstract_note" not in _son(db)["doi:10.1000/bos|g1"]["payload"]


def test_her_okunmus_yayin_haftada_bir_denetlenir_geri_cekilen_silinmez(tmp_path):
    dois = [f"10.1000/{i}" for i in range(40)]
    db = _hazine(tmp_path, *(_kayit(d, "Yield increased by 5% in tomato.") for d in dois))
    k = Kaynak({d: (OZET, d == "10.1000/7") for d in dois})
    for i in (0, 1, 3, 4, 6):  # 2 ve 5. günlerde sunucu çalışmadı; payları sonraki güne kalır
        _calis(tmp_path, db, k, GUN + timedelta(days=i))
    assert sorted(d for g in k.istek for d in g) == sorted(dois)
    assert "doi:10.1000/7|g1" not in _son(db) and len(_son(db)) == 39
    p = _son(db, include_withdrawn=True)["doi:10.1000/7|g1"]["payload"]
    assert p["geri_cekildi"] and p["finding"] == "Yield increased by 5% in tomato." and "is_retracted" in p["geri_cekme"]["kanit"]


def test_openalex_kesilirse_adim_dusmez_is_sonraki_donguye_kalir(tmp_path, monkeypatch):
    db = _hazine(tmp_path, *(_kayit(f"10.1000/{i}") for i in range(260)), _kayit("10.1000/okunmus", "Yield increased by 5% in tomato."))
    k = Kaynak({}, hata=mp.Erisilemedi("HTTP 503"))
    monkeypatch.setattr(mp, "Istemci", lambda: k)
    assert ko.main([str(tmp_path / "out"), "--hazine", str(db), "--durum", str(tmp_path / "durum.json")]) == 0
    r = json.loads((tmp_path / "out" / "kunye-okuma.json").read_text(encoding="utf-8"))
    assert r["yanitlanan"] == r["yeni_surum"] == 0 and r["istenen"] >= 260 and "503" in r["hata"][0]
    assert len(k.istek) == ko.EN_COK_HATA and not (tmp_path / "durum.json").exists()
    k.hata = None  # boş yanıt "yayın yok" sayılmaz: 50 yayının hiçbiri dönmediyse kayda not düşülmez
    assert _calis(tmp_path, db, k)["ozet_yok"] <= 11
    k.yayinlar = {f"10.1000/{i}": (OZET, False) for i in range(260)}
    assert _calis(tmp_path, db, k)["bulgu"] >= 249


def test_sure_dolunca_yarim_denetim_tamamlandi_sayilmaz(tmp_path):
    db = _hazine(tmp_path, _kayit("10.1000/a"))
    assert _calis(tmp_path, db, Kaynak({}), butce_sn=-1)["yanitlanan"] == 0 and not (tmp_path / "durum.json").exists()


def test_konu_disi_ve_bozuk_doi_sorulmaz(tmp_path):
    db = _hazine(tmp_path, _kayit("10.1000/dis", baslik="Root canal irrigation in endodontic patients"), _kayit("10.1000/a,b"))
    k = Kaynak({})
    r = _calis(tmp_path, db, k)
    assert r["konu_disi"] == 1 and k.istek == []


def test_dongude_soru_taramasindan_sonra_ogrenmeden_once():
    d = (Path(__file__).resolve().parents[1] / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    assert d.index("soru_taramasi 24") < d.index("step kunye_okuyucu") < d.index("step ogren_uret")
