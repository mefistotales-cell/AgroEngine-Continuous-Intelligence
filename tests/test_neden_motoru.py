"""Neden motoru: yalnız açıklanan (G3/G4 ve neden-sonuç alıntılı) grup hafızaya girer (ağ yok)."""
import copy
from datetime import date
from pathlib import Path

import pytest

from app import cause_evidence as ce, cozum_uretici, knowledge, neden_motoru as nm
from app.hafiza import Hafiza

GUN = date(2026, 12, 22)
KOK = Path(nm.__file__).parents[1]


@pytest.fixture
def h(tmp_path):
    db = tmp_path / "research.duckdb"
    knowledge.store(db, [], "2026-12-01")
    return db


def _calis(h, veri=None, gun=GUN):
    return nm.calistir(h.parent / "out", h, h.parent / "neden", gun=gun, veri=veri)


def _g3(monkeypatch, nedensel=True):
    """İki bağımsız kökenli sayısal kanıt ve bir neden-sonuç alıntısı bulunan veri; öteki dokuz grup değişmez."""
    veri = copy.deepcopy(ce.load())
    grup = veri["batch"][0]
    bag = next(b for b in veri["links"] if b["group_key"] == grup["group_key"] and b["evidence_ids"])
    ornek = next(e for e in veri["evidence"] if e["id"] == bag["evidence_ids"][0])
    alinti = f"{grup['year']} yılında {grup['tokens'][0]} {grup['metric_tokens'][0]}i don nedeniyle yüzde 70 azaldı."
    yeni = [{**ornek, "id": f"e-deneme-{o}", "origin_id": o, "kanit_sinifi": "K1", "primary": True, "news": False, "stance": "destekler",
             "nedensellik": nedensel, "quote": alinti} for o in ("kurum-a", "kurum-b")]
    veri["evidence"] += yeni
    bag["evidence_ids"] = [e["id"] for e in yeni]
    return veri, grup["group_key"]


def test_bugunku_kanitla_hafizaya_hicbir_aciklama_girmez(h):
    r = _calis(h)
    assert (r["grup"], r["kanitli_grup"], r["aciklanan"], r["yazilan"]) == (55, 10, 0, 0) and set(r["guven"]) <= {"G0", "G1", "G2"}
    assert len(r["eksik"]) == 10 and knowledge.latest(h) == []
    assert (h.parent / "neden" / "cause.duckdb").exists() and r["publish_enabled"] is False


def test_aciklanan_grup_girer_cozum_uretici_kaynagiyla_gorur(h, monkeypatch):
    veri, anahtar = _g3(monkeypatch)
    r = _calis(h, veri)
    assert (r["aciklanan"], r["yazilan"], r["guven"]["G3"]) == (1, 1, 1)
    (e,) = knowledge.latest(h, ["research"])
    assert e["key"] == "neden:" + anahtar and e["payload"]["confidence"] == "G3" and "Açıklandı." in e["payload"]["finding"]
    assert e["sources"] and all(s.startswith("https://") for s in e["sources"])
    sorun = {"id": "kiraz-don", "sorun": "kirazda don zararı", "cozum_yonleri": ["kiraz üretimi"]}
    dogrudan = knowledge.entry("research", "x", {"title": "t", "subjects": ["kiraz"], "finding": "f", "location": "-", "design": "-",
                                                 "gorev_id": "sor-kiraz-don-202612"}, ["https://doi.org/10.1/x"], origin="science")
    bulgu, _ = cozum_uretici.bulgular(sorun, [{**dogrudan, "recorded": "2026-12-22"}], Hafiza.ac(h))
    assert e["sources"][0] in {b["kaynak"] for b in bulgu}
    assert _calis(h, veri, date(2027, 1, 22))["yazilan"] == 0  # değişmeyen açıklama yeniden yazılmaz


def test_neden_sonuc_alintisi_yoksa_g3_de_girmez(h, monkeypatch):
    veri, _ = _g3(monkeypatch, nedensel=False)
    r = _calis(h, veri)
    assert r["guven"]["G3"] == 1 and r["aciklanan"] == 0 and knowledge.latest(h) == []


def test_kaniti_yetersiz_kalan_aciklama_silinmez_geri_cekilir(h, monkeypatch):
    veri, anahtar = _g3(monkeypatch)
    _calis(h, veri)
    r = _calis(h, gun=date(2027, 1, 22))
    assert r["geri_cekilen"] == 1 and knowledge.latest(h) == []
    (e,) = knowledge.latest(h, include_withdrawn=True)
    assert e["payload"]["geri_cekildi"] is True and _calis(h, gun=date(2027, 2, 22))["geri_cekilen"] == 0
    assert _calis(h, veri, date(2027, 3, 22))["yazilan"] == 1 and len(knowledge.latest(h)) == 1  # yeniden kanıtlanırsa döner


def test_kanit_dosyasi_bozuksa_hafizaya_dokunulmaz(h):
    veri = copy.deepcopy(ce.load())
    veri["publish_enabled"] = True
    with pytest.raises(SystemExit):
        _calis(h, veri)


def test_dongude_reverify_yok():
    dongu = (KOK / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    assert "periyot neden_motoru 720" in dongu and "reverify" not in dongu
    assert "reverify(" not in Path(nm.__file__).read_text(encoding="utf-8")
