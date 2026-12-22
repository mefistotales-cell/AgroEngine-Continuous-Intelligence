"""Son halka: denetimden geçen yazı onay kuyruğuna bir kez girer; onay ve yayın editörde kalır."""
from __future__ import annotations

from pathlib import Path

import pytest

from app import panel_besleme as pb, panel_rbac
from app.analysis_queue import Queue

YONETICI = panel_rbac.Actor("u1", "mustafa", "Yönetici", "yonetici", "session")


def _arsiv(tmp_path, n=1):
    db = tmp_path / "research.duckdb"
    k = Queue.load(db)
    for i in range(n):
        k.done("yazi", f"yenilik|{i}", "g1", {
            "status": "editor_review", "baslik": f"Damla sulama {i}", "govde": "Kısaca\nMetin", "kaynaklar": ["https://doi.org/10.1/x"],
            "ulke": "Türkiye", "yil": "2026", "denetim": {"verdict": "uygun", "issues": []},
            "degerlendirme": {"cevaplar": {"a": {"soru": "Maliyet?", "cevap": "kanıt gerekli", "gerekli": "fiyat"}}},
            "iliski": {"durum": "celisiyor", "aciklama": "eski kayıt ters"} if i == 1 else {}})
    k.done("draft", "eksik-1", "g1", {"status": "editor_review", "draft": "Uzun taslak", "seo_title": "Taslak başlığı",
                                      "sources": ["https://ec.europa.eu/a"], "category": "dunyadan"})
    k.fail("yazi", "yenilik|gecmedi", "g1", "denetimden geçmedi", error_kind="quality")
    k.save()
    return db


@pytest.fixture(autouse=True)
def _panel(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "panel.sqlite3"))


def test_yazilar_onay_bekler_ve_bir_kez_girer(tmp_path):
    db = _arsiv(tmp_path, 2)
    assert pb.besle(db)["eklenen"] == 3
    kuyruk = {c["title"]: c for c in panel_rbac.get_approval_queue(YONETICI)}
    assert set(kuyruk) == {"Damla sulama 0", "Damla sulama 1", "Taslak başlığı"}
    assert all(c["status"] == "onay_bekliyor" and not c["approver"] for c in kuyruk.values())
    assert kuyruk["Damla sulama 0"]["source_verification"] == "bekliyor" and "Maliyet?" in kuyruk["Damla sulama 0"]["tr_cukurova_eval"]
    assert kuyruk["Damla sulama 1"]["source_verification"] == "uyari"
    assert pb.besle(db) == {"eklenen": 0, "zaten_var": 3, "sirada": 0, "publish_enabled": False}


def test_yonetici_onaylar_reddedilen_ve_silinen_geri_gelmez(tmp_path):
    db = _arsiv(tmp_path, 2)
    pb.besle(db)
    a, b, c = [x["id"] for x in panel_rbac.get_approval_queue(YONETICI)]
    assert panel_rbac.approve_content(YONETICI, a, source_verification="dogrulandi")["status"] == "onaylandi"
    panel_rbac.reject_content(YONETICI, b, "uygun değil")
    panel_rbac.delete_content(YONETICI, c)
    assert pb.besle(db)["eklenen"] == 0


def test_cozum_hedefi_gelen_ve_onayli_sorunu_sayar(tmp_path):
    db = _arsiv(tmp_path)
    k = Queue.load(db)
    for s in ("biber", "mazot"):
        k.done("cozum", s, "g1", {"status": "editor_review", "baslik": s, "govde": "m", "kaynaklar": ["https://doi.org/10.1/x"]})
    k.save()
    assert pb.cozum_hedefi() == {"sorun": 31, "yazi": 0, "onayli": 0}
    pb.besle(db)
    kimlik = next(c["id"] for c in panel_rbac.get_approval_queue(YONETICI) if c["title"] == "biber")
    panel_rbac.approve_content(YONETICI, kimlik, source_verification="dogrulandi")
    assert pb.cozum_hedefi() == {"sorun": 31, "yazi": 2, "onayli": 1}


def test_acik_kayit_siniri_kalani_sirada_tutar(tmp_path):
    db = _arsiv(tmp_path, 4)
    r = pb.besle(db, acik_sinir=2)
    assert (r["eklenen"], r["sirada"]) == (2, 3)
    for c in panel_rbac.get_approval_queue(YONETICI):
        panel_rbac.reject_content(YONETICI, c["id"], "uygun değil")
    assert pb.besle(db, acik_sinir=2)["eklenen"] == 2


def test_varsayilan_kapali_birimde_acik(tmp_path, monkeypatch):
    monkeypatch.delenv("PANEL_OTOMATIK_BESLEME", raising=False)
    assert pb.baslat() is None
    birim = (Path(__file__).resolve().parents[1] / "deploy/systemd/agroengine-panel.service").read_text()
    assert "Environment=PANEL_OTOMATIK_BESLEME=1" in birim and "Environment=PUBLISH_BRIDGE=off" in birim
    assert pb.besle(tmp_path / "yok.duckdb")["durum"] == "arşiv yok"


def test_api_acilinca_besleme_baslar(tmp_path, monkeypatch):
    import asyncio
    from app.api import _yasam, app
    monkeypatch.setenv("AGROENGINE_RESEARCH_DB", str(_arsiv(tmp_path)))
    monkeypatch.setenv("PANEL_OTOMATIK_BESLEME", "1")

    async def ac():
        async with _yasam(app):
            for _ in range(50):
                if panel_rbac.get_approval_queue(YONETICI):
                    break
                await asyncio.sleep(0.1)
    asyncio.run(ac())
    assert len(panel_rbac.get_approval_queue(YONETICI)) == 2
