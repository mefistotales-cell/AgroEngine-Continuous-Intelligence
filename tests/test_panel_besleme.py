"""Son halka: denetimden geçen yazı onay kuyruğuna bir kez girer; onay ve yayın editörde kalır."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import makale, panel_besleme as pb, panel_rbac
from app.analysis_queue import Queue

YONETICI = panel_rbac.Actor("u1", "mustafa", "Yönetici", "yonetici", "session")


def _yazi(baslik, **ek):
    return {"status": "editor_review", "bicim": makale.BICIM, "baslik": baslik, "govde": "Tarla kurudu.\n\nMetin", "turkiye": "Türkiye'de suyu azaltabilir.",
            "kaynaklar": ["https://doi.org/10.1/x"], "ulke": "Türkiye", "yil": "2026", "denetim": {"verdict": "uygun", "issues": []},
            "bolum_kaynaklari": [["Ara başlık", [1]]], **ek}


def _arsiv(tmp_path, n=1):
    db = tmp_path / "research.duckdb"
    k = Queue.load(db)
    for i in range(n):
        k.done("yazi", f"yenilik|{i}", "g1", _yazi(f"Damla sulama {i}", iliski={"durum": "celisiyor", "aciklama": "eski kayıt ters"} if i == 1 else {}))
    # Soru-cevap biçimindeki eski sonuçlar panele girmez.
    k.done("draft", "eksik-1", "g1", {"status": "editor_review", "draft": "Hangi sorunu çözüyor?", "seo_title": "Taslak başlığı",
                                      "sources": ["https://ec.europa.eu/a"], "category": "dunyadan"})
    k.done("yazi", "yenilik|eski", "g0", {"status": "editor_review", "baslik": "Eski biçim", "govde": "Sorun ne, neden oluyor\nMetin",
                                          "kaynaklar": ["https://doi.org/10.1/y"]})
    k.done("yazi", "yenilik|makale-1", "g0", _yazi("Önceki makale biçimi", bicim="makale-1"))
    k.fail("yazi", "yenilik|gecmedi", "g1", "denetimden geçmedi", error_kind="quality")
    k.save()
    return db


@pytest.fixture(autouse=True)
def _panel(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "panel.sqlite3"))


def test_yazilar_onay_bekler_ve_bir_kez_girer(tmp_path):
    db = _arsiv(tmp_path, 2)
    assert pb.besle(db)["eklenen"] == 2
    kuyruk = {c["title"]: c for c in panel_rbac.get_approval_queue(YONETICI)}
    assert set(kuyruk) == {"Damla sulama 0", "Damla sulama 1"}, "yalnız makale biçimindeki yazı girer"
    assert all(c["status"] == "onay_bekliyor" and not c["approver"] for c in kuyruk.values())
    ilk = kuyruk["Damla sulama 0"]
    assert ilk["source_verification"] == "bekliyor" and ilk["tr_cukurova_eval"] == "Türkiye'de suyu azaltabilir."
    assert "Yalnız yayın özetleri okundu" in ilk["source_verification_note"] and "Bölümlerin kaynak numaraları: Ara başlık 1" in ilk["source_verification_note"]
    assert "özetleri okundu" not in ilk["summary"], "çalışma notu yazıya girmez"
    assert kuyruk["Damla sulama 1"]["source_verification"] == "uyari"
    assert pb.besle(db) == {"eklenen": 0, "zaten_var": 2, "sirada": 0, "silinen": 0, "tekrar": 0, "basliksiz": 0, "publish_enabled": False}


def _eski_panel():
    """22 Aralık 2026 öncesinin paneli: besleme tablosunda biçim sütunu yok."""
    with panel_rbac.rbac_db() as con:
        con.execute("ALTER TABLE otomatik_besleme DROP COLUMN bicim")


def test_eski_bicim_silinir_yeni_yazi_gelir_editorun_kaydina_dokunulmaz(tmp_path):
    """Editör isteği (22 Aralık 2026): "paneli boşalt, eski yazıları sil"."""
    db = _arsiv(tmp_path, 4)
    pb.besle(db)
    eski = {c["title"]: c["id"] for c in panel_rbac.get_approval_queue(YONETICI)}
    panel_rbac.approve_content(YONETICI, eski["Damla sulama 1"], source_verification="dogrulandi")
    panel_rbac.reject_content(YONETICI, eski["Damla sulama 2"], "uygun değil")
    panel_rbac.request_revision(YONETICI, eski["Damla sulama 3"], "kısalt")
    panel_rbac.update_content(YONETICI, eski["Damla sulama 3"], {"summary": "Editörün düzelttiği metin"})
    elle = panel_rbac.create_content(YONETICI, {"title": "Elle eklenen", "source_url": "https://example.org/a", "summary": "m"})
    _eski_panel()
    k = Queue.load(db)
    k.done("yazi", "yenilik|0", "g2", _yazi("Suyu kökün yanına veren tarla"))
    k.save()
    r = pb.besle(db)
    assert (r["silinen"], r["eklenen"]) == (2, 1)
    durum = {c["title"]: c["status"] for c in panel_rbac.list_contents(YONETICI, include_history=True)}
    assert durum == {"Damla sulama 1": "onaylandi", "Damla sulama 3": "duzenleniyor", "Elle eklenen": elle["status"],
                     "Suyu kökün yanına veren tarla": "onay_bekliyor"}
    with panel_rbac.rbac_db() as con:
        kopya = {r["icerik_id"]: json.loads(r["icerik"]) for r in con.execute("SELECT * FROM silinen_yazilar")}
    assert set(kopya) == {eski["Damla sulama 0"], eski["Damla sulama 2"]} and kopya[eski["Damla sulama 0"]]["summary"].startswith("Tarla")
    assert pb.SILME_NEDENI in str(panel_rbac.list_audit_log(YONETICI, content_id=eski["Damla sulama 0"]))
    r = pb.besle(db)
    assert (r["silinen"], r["eklenen"]) == (0, 0), "silinen yazı geri gelmez"


def test_oz_ve_anahtar_kelimeli_makale_silinir_ayni_konunun_yeni_yazisi_girer(tmp_path, monkeypatch):
    """Editör (23 Aralık 2026): "Anahtar kelimeler yazının arasında çıkıyor". 22 Aralık öğlenki biçim panelde kalmış, yenisini de bekletiyordu."""
    db = _arsiv(tmp_path)
    with monkeypatch.context() as mp:
        mp.setattr(makale, "BICIM", "makale-2")
        k = Queue.load(db)
        k.done("yazi", "yenilik|0", "g1", _yazi("Malç", govde="Öz\nBu derleme inceledi.\n\nAnahtar kelimeler: malç, verim\n\nMateryal ve yöntem\nMetin"))
        k.save()
        assert pb.besle(db)["eklenen"] == 1
    k = Queue.load(db)
    k.done("yazi", "yenilik|0", "g2", _yazi("Suyu tutan örtü"))
    k.save()
    r = pb.besle(db)
    assert (r["silinen"], r["eklenen"]) == (1, 1)
    assert [c["title"] for c in panel_rbac.get_approval_queue(YONETICI)] == ["Suyu tutan örtü"]


def test_bekleyen_yazinin_ara_basliklari_silinir_duzenlenene_dokunulmaz(tmp_path, monkeypatch):
    db, govde = _arsiv(tmp_path), "Giriş cümlesi.\n\nÖneriler\nBir köşe ayrılır.\n\nKaynaklar\n1. Yayın. https://doi.org/10.1/x"
    k = Queue.load(db)
    for i in (0, 1):
        k.done("yazi", f"yenilik|{i}", "g1", _yazi(f"Yazı {i}", govde=govde))
    k.save()
    with monkeypatch.context() as mp:
        mp.setattr(pb, "_akici", lambda metin: metin)
        assert pb.besle(db)["eklenen"] == 2
    kimlik = {c["title"]: c["id"] for c in panel_rbac.get_approval_queue(YONETICI)}
    panel_rbac.request_revision(YONETICI, kimlik["Yazı 1"], "kısalt")
    assert pb.besle(db)["basliksiz"] == 1 and pb.besle(db)["basliksiz"] == 0
    metin = {c["title"]: c["summary"] for c in panel_rbac.list_contents(YONETICI, include_history=True)}
    assert metin["Yazı 0"] == "Giriş cümlesi.\n\nBir köşe ayrılır.\n\nKaynaklar\n1. Yayın. https://doi.org/10.1/x" and metin["Yazı 1"] == govde


def test_yonetici_onaylar_reddedilen_ve_silinen_geri_gelmez(tmp_path):
    db = _arsiv(tmp_path, 2)
    pb.besle(db)
    a, b = [x["id"] for x in panel_rbac.get_approval_queue(YONETICI)]
    assert panel_rbac.approve_content(YONETICI, a, source_verification="dogrulandi")["status"] == "onaylandi"
    panel_rbac.delete_content(YONETICI, b)
    assert pb.besle(db)["eklenen"] == 0


def test_cozum_hedefi_gelen_ve_onayli_sorunu_sayar(tmp_path):
    db = _arsiv(tmp_path)
    k = Queue.load(db)
    for s in ("biber", "mazot"):
        k.done("cozum", s, "g1", _yazi(s))
    k.save()
    assert pb.cozum_hedefi() == {"sorun": 42, "yazi": 0, "onayli": 0}
    pb.besle(db)
    kimlik = next(c["id"] for c in panel_rbac.get_approval_queue(YONETICI) if c["title"] == "biber")
    panel_rbac.approve_content(YONETICI, kimlik, source_verification="dogrulandi")
    assert pb.cozum_hedefi() == {"sorun": 42, "yazi": 2, "onayli": 1}
    _eski_panel()
    with panel_rbac.rbac_db() as con:
        pb._hazirla(con)
        assert pb._eskileri_sil(con) == 2
    assert pb.cozum_hedefi() == {"sorun": 42, "yazi": 1, "onayli": 1}, "silinen eski biçim hedefe sayılmaz"


def test_onayli_yaziyla_iki_ortak_yayini_olan_yazi_girmez_reddedilince_girer(tmp_path, monkeypatch):
    """PR #210'daki mısır damla sulama yazısının tekrarı gibi: aynı konu, en az iki ortak yayın."""
    def aday(n, baslik, *doi, **ek):
        ozet = "Metin.\n\nKaynaklar\n" + "\n".join(f"{i}. Yayın, 2024. https://doi.org/10.1234/{d}" for i, d in enumerate(doi, 1))
        return {**{a: "" for a in pb.ALANLAR}, "id": f"oto_{n}", "title": baslik, "summary": ozet, "ingested_at": "2026-12-23", "source_verification": "bekliyor",
                "screen": "research", "konu": f"yazi|{n}", "tur": "yazi", "bicim": makale.BICIM, "duzeltme": False, **ek}
    arsiv = tmp_path / "a.duckdb"
    arsiv.write_text("")
    liste = [aday(1, "Mısırda damla sulama", "a", "b", "c")]
    monkeypatch.setattr(pb, "adaylar", lambda _: liste)
    assert pb.besle(arsiv)["eklenen"] == 1
    liste += [aday(2, "Mısırda suyu köke vermek", "b", "c", "d"), aday(3, "Mısırda azot", "c", "e"), aday(4, "Pamukta azot", "a", "b")]
    r = pb.besle(arsiv)
    assert (r["eklenen"], r["tekrar"]) == (2, 1), "tek ortak yayın ve ayrı ürün engel değildir"
    with panel_rbac.rbac_db() as con:
        con.execute("UPDATE contents SET status = 'onaylandi' WHERE id = 'oto_1'")
    assert pb.besle(arsiv)["tekrar"] == 1
    with panel_rbac.rbac_db() as con:
        con.execute("UPDATE contents SET status = 'reddedildi' WHERE id = 'oto_1'")
    assert pb.besle(arsiv)["eklenen"] == 1, "engelleyen yazı reddedilince sıradaki girer"


def test_acik_kayit_siniri_kalani_sirada_tutar(tmp_path):
    db = _arsiv(tmp_path, 4)
    r = pb.besle(db, acik_sinir=2)
    assert (r["eklenen"], r["sirada"]) == (2, 2)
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
    assert len(panel_rbac.get_approval_queue(YONETICI)) == 1


def test_panel_onayi_sunucu_paketiyle_haftalik_hedefe_ulasir(tmp_path, monkeypatch):
    """23 Aralık 2026: panelde verilen onay hedef raporuna hiç yazılmıyordu. Panel → sunucu paketi → durum dosyası → hedef."""
    from datetime import date, timedelta
    from fastapi import HTTPException, Request
    from app import api, server_sync as ss, target_progress as tp
    db = _arsiv(tmp_path, 3)
    pb.besle(db)
    kimlikler = [x["id"] for x in panel_rbac.get_approval_queue(YONETICI)]
    for k in kimlikler:
        panel_rbac.approve_content(YONETICI, k, source_verification="dogrulandi")
    panel_rbac.request_revision(YONETICI, kimlikler[0], "düzeltilmeli")  # son karar onay değil: sayılmaz

    def istek(*basliklar):
        return api.onay_sayisi(Request({"type": "http", "headers": [(b.encode(), b"x") for b in basliklar]}))
    assert [r.endpoint for r in api.app.routes if r.path == "/onay-sayisi"] == [api.onay_sayisi]
    yanit = istek("host")
    bugun = date.fromisoformat(next(iter(yanit["gunler"])))
    assert yanit == {"gunler": {bugun.isoformat(): 2}, "bekleyen": 0, "kararlar": {"onay": 2, "duzeltme": 1, "ret": 0}}
    for baslik in ("cf-ray", "cf-connecting-ip", "x-forwarded-for"):
        with pytest.raises(HTTPException) as h:
            istek("host", baslik)
        assert h.value.status_code == 404, "tünelden okunamaz"

    monkeypatch.setattr(ss, "panel_onay", lambda: yanit)
    (tmp_path / "durum").mkdir()
    paket = ss.export(tmp_path / "durum", tmp_path / "paket.json", code_version="abc1234")
    ss.ingest(paket, tmp_path / "hazine.duckdb", tmp_path / "server-status.json")
    ss.ingest({**paket, "panel_onay": None}, tmp_path / "hazine.duckdb", tmp_path / "server-status.json")  # panel kapalı: son bilinen kalır
    hafta = (bugun - timedelta(days=7)).isoformat()
    assert tp.panel_onaylari(tmp_path / "hazine.duckdb", hafta) == 2
    assert tp.panel_onaylari(tmp_path / "hazine.duckdb", (bugun + timedelta(days=1)).isoformat()) == 0, "eski onay haftaya sayılmaz"
    assert tp.panel_onaylari(tmp_path / "yok" / "a.duckdb") == tp.panel_onaylari(None) == 0


def test_panel_onayi_panel_kapaliyken_none_yanlis_yanitta_none():
    import http.server
    import threading
    from app import server_sync as ss
    assert ss.panel_onay("http://127.0.0.1:9/onay-sayisi") is None
    govde = [b'{"gunler": {"2026-12-23": 2}, "bekleyen": 1}', b'{"gunler": {"<b>": 2}, "bekleyen": 1}', b"[]"]

    class Yanit(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(govde.pop(0))

        def log_message(self, *a):
            pass
    s = http.server.HTTPServer(("127.0.0.1", 0), Yanit)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        adres = f"http://127.0.0.1:{s.server_port}/"
        assert ss.panel_onay(adres) == {"gunler": {"2026-12-23": 2}, "bekleyen": 1}
        assert ss.panel_onay(adres) is None and ss.panel_onay(adres) is None
    finally:
        s.shutdown()


def test_bekci_panel_onayi_kopunca_haber_verir(tmp_path, monkeypatch):
    from app import motor_bekcisi as mb, server_sync as ss
    monkeypatch.setattr(ss, "panel_onay", lambda: None)
    monkeypatch.setattr(mb, "PANEL_KLASORU", tmp_path / "yok")
    assert mb.panel_onayi(None) == [], "panel kurulu değilse bulgu yok"
    monkeypatch.setattr(mb, "PANEL_KLASORU", tmp_path)
    assert [(x["kimlik"], x["oncelik"]) for x in mb.panel_onayi(None)] == [("M-panel_onayi", "P1")] and mb.panel_onayi in mb.KURALLAR
    monkeypatch.setattr(ss, "panel_onay", lambda: {"gunler": {}, "bekleyen": 0})
    assert mb.panel_onayi(None) == [], "onay sıfır olabilir; önemli olan sayının okunması"


def test_editorun_istedigi_duzeltme_sinir_doluyken_de_girer(tmp_path, monkeypatch):
    """24 Aralık 2026: panelde 58 kayıt bekliyordu; düzeltilen yazı sınır yüzünden geri dönemiyordu."""
    aday = lambda no, duzeltme: {**pb.adaylar(db)[0], "id": f"oto_{no}", "konu": f"yazi|{no}", "title": f"Konu {no}", "summary": f"Metin\n\nKaynaklar\n1. https://doi.org/10.1/{no}", "duzeltme": duzeltme}
    db = _arsiv(tmp_path, 1)
    liste = [aday(1, False), aday(2, False)]
    monkeypatch.setattr(pb, "adaylar", lambda arsiv: liste)
    assert pb.besle(db, acik_sinir=1)["eklenen"] == 1
    liste.append(aday(3, True))
    r = pb.besle(db, acik_sinir=1)
    assert (r["eklenen"], r["sirada"]) == (1, 1) and {c["id"] for c in panel_rbac.get_approval_queue(YONETICI)} == {"oto_1", "oto_3"}
