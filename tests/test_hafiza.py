"""Hafıza: hazinedeki her kaydı çok dilli serbest metinle çağırma."""
from __future__ import annotations

import json

from app import hafiza as hz, knowledge
from app.engine_registry import LAYERS


def _kayit(kind, key, payload, kaynak="https://ornek.org/a"):
    return {"kind": kind, "key": key, "payload": payload, "sources": [kaynak], "origin": "test", "recorded": "2026-12-21"}


KAYITLAR = [
    _kayit("development", "h1", {"title": "Algodão amplia área, mas enfrenta riscos na Bahia", "region": "Güney Amerika"}),
    _kayit("development", "h2", {"title": "Jeder zweite Milchviehbetrieb hat zu wenig Phosphatrechte", "region": "Avrupa"}),
    _kayit("development", "h3", {"title": "Semis d'automne : nouvelle baisse du blé dur", "region": "Avrupa"}),
    _kayit("development", "h3b", {"title": "Semis d'automne : nouvelle baisse du blé dur", "region": "Avrupa"}),
    _kayit("research", "r1", {"title": "Drip irrigation improves cotton water productivity", "subjects": ["cotton"]}),
    _kayit("technology", "t1", {"name": "Pamukta damla sulama", "description": "Karıkta su kaybı"}),
    _kayit("editor_correction", "d1", {"text": "Sayıları kaynağıyla yaz"}),
    _kayit("market_price", "p1", {"title": "Цены на хлопковое волокно растут"}),
]


def test_katman_kayitli():
    assert hz.V2_KATMAN in LAYERS


def test_agrovoc_sozlugu_otuz_dil_ve_cift_yonlu_esler():
    doc = json.loads(hz.AGROVOC_DOSYA.read_text(encoding="utf-8"))
    assert len(doc["languages"]) >= 30 and doc["license"].startswith("CC BY 4.0")
    esler = hz.agrovoc_esleri()
    assert "baumwolle" in esler["pamuk"] and "pamuk" in esler["algodón"], "eşler iki yönlü"
    assert any(not t.isascii() for t in esler["pamuk"]), "Latin dışı alfabeler de dahil"


def test_turkce_sorgu_baska_dillerdeki_kayitlari_bulur():
    h = hz.Hafiza(KAYITLAR)
    anahtarlar = {x["anahtar"] for x in h.cagir("pamuk", limit=20)}
    assert {"h1", "r1", "t1"} <= anahtarlar, "Portekizce, İngilizce ve Türkçe kayıtlar birlikte gelir"
    assert "p1" in anahtarlar, "Kiril yazılı kayıt da (AGROVOC: хлопковое волокно) gelir"
    assert "h3" in {x["anahtar"] for x in h.cagir("buğday", limit=20)}, "Fransızca blé"


def test_almanca_bilesik_kelime_onekle_bulunur():
    h = hz.Hafiza(KAYITLAR)
    assert "h2" in {x["anahtar"] for x in h.cagir("Milchvieh", limit=10)}


def test_tur_suzgeci_haric_tutma_ve_ayni_icerik_bir_kez():
    h = hz.Hafiza(KAYITLAR)
    r = h.cagir("pamuk", turler=["technology"], limit=10)
    assert [x["anahtar"] for x in r] == ["t1"] and r[0]["kaynaklar"] == ["https://ornek.org/a"]
    assert "r1" not in {x["anahtar"] for x in h.cagir("pamuk", haric=["r1"], limit=20)}
    blé = [x["anahtar"] for x in h.cagir("buğday", limit=20)]
    assert len({"h3", "h3b"} & set(blé)) == 1, "aynı başlıklı iki kayıt bir kez döner"


def test_bos_sorgu_ve_editor_duzeltmeleri():
    h = hz.Hafiza(KAYITLAR)
    assert h.cagir("") == [] and h.cagir("ab") == []
    assert h.duzeltmeler() == [{"anahtar": "d1", "ozet": "Sayıları kaynağıyla yaz"}]


def test_hazineden_acilir_geri_cekilen_varsayilan_cagrilmaz(tmp_path):
    db = tmp_path / "research.duckdb"
    e1 = knowledge.entry("development", "a", {"title": "Cotton prices rise", "region": "ABD", "themes": ["piyasa"]},
                         ["https://ornek.org/1"], "test")
    e2 = knowledge.entry("development", "b", {"title": "Cotton harvest delayed", "region": "ABD", "themes": ["üretim"],
                                              "geri_cekildi": True}, ["https://ornek.org/2"], "test")
    knowledge.store(db, [e1, e2], "2026-12-21")
    assert {x["anahtar"] for x in hz.Hafiza.ac(db).cagir("pamuk")} == {"a"}
    assert {x["anahtar"] for x in hz.Hafiza.ac(db, geri_cekilenler=True).cagir("pamuk")} == {"a", "b"}
