"""Dağıtık toplama: paket zarfı, giden kutusu, onay, mükerrer önleme, yönlendirme ve hata senaryoları."""
import gzip
import json
from datetime import datetime, timezone

import pytest

from app import server_sync as ss
from app import toplama_paketi as tp

duckdb = pytest.importorskip("duckdb")
HABER = {"url": "https://www.tarimorman.gov.tr/Haber/9", "publisher": "Tarım ve Orman Bakanlığı", "title": "Duyuru",
         "published": "2026-12-13", "region": "Türkiye", "topic": "policy", "language": "tr"}


def _state(tmp_path, adaylar, kaynaklar, ts="20261213T010000Z"):
    state = tmp_path / "state"
    run = state / "runs" / ts / "pilot-output"
    run.mkdir(parents=True)
    (run / "source-intake.json").write_text(json.dumps({"date": "2026-12-13", "sources": kaynaklar, "candidates": adaylar},
                                                       ensure_ascii=False))
    (state / "runs" / ts / "steps.txt").write_text("ok source_intake\n")
    (state / "uptime.log").write_text(json.dumps({"ts": ts, "status": "ok", "failed": "", "news_items": 1,
                                                  "run": str(state / "runs" / ts)}) + "\n")
    return state


KAYNAK = [{"name": "Tarım ve Orman Bakanlığı", "status": "ok", "items": [HABER]},
          {"name": "TÜİK", "status": "failed", "error": "timed out", "items": []}]


def test_envelope_metadata_and_id_from_content():
    z = tp.zarf("istatistik", "tuik", [{"b": 1, "a": 2}], "2026-12-13", "CC BY 4.0", "abc")
    assert z["dogrulama"] == "aday" and z["kayit_sayisi"] == 1 and len(z["sha256"]) == 64
    assert {"kaynak", "tarih", "lisans", "surum", "sha256"} <= set(z)
    assert tp.zarf("istatistik", "tuik", [{"a": 2, "b": 1}], "2026-12-13", "x", "y")["paket_id"] == z["paket_id"]
    with pytest.raises(ValueError):
        tp.zarf("bilinmeyen", "x", [], "2026-12-13", "", "")
    with pytest.raises(ValueError):
        tp.dogrula({**z, "dogrulama": "kesin"})  # sunucu kesin bilgi gönderemez


def test_end_to_end_news_dedup_ack_and_rates(tmp_path):
    from app import research_memory
    eski = {**HABER, "url": "https://www.aa.com.tr/1", "publisher": "Anadolu", "title": "GitHub sürümü"}
    state = _state(tmp_path, [{**eski, "title": "sunucu sürümü"}, {**HABER, "site_review": {"x": 1}}], KAYNAK)
    archive = tmp_path / "research.duckdb"
    research_memory.store(archive, [eski], "2026-12-13")
    b = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    assert {z["tur"] for z in b["paketler"]} == {"haber", "kaynak_durumu"} and b["kutu"]["bekleyen"] == 2
    assert "site_review" not in json.dumps(b["paketler"])
    s1 = ss.ingest(b, archive)["server_news"]
    assert (s1["processed"], s1["new_articles"], s1["new_by_publisher"]) == (2, 1, {"Tarım ve Orman Bakanlığı": 1})
    assert s1["sources"] == {"total": 2, "ok": 1, "failed": ["TÜİK"]}
    s2 = ss.ingest(b, archive)["server_news"]  # aynı paket yeniden: ikinci kayıt yok
    assert (s2["processed"], s2["duplicate"], s2["new_articles"]) == (0, 2, 0)
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM intake_versions").fetchone()[0] == 2
        assert db.execute("SELECT count(*) FROM server_packages").fetchone()[0] == 2
        assert db.execute("SELECT payload->>'title' FROM intake_versions WHERE identity LIKE '%aa.com.tr%'").fetchone()[0] == "GitHub sürümü"
        o = tp.oranlar(db)
    assert o["TÜİK"]["sunucu"] == {"deneme": 1, "basari": 0, "oran": 0.0, "son_basari": None}
    assert tp.onaylari_uygula(state, archive) == 2 and not list((state / "outbox").glob("*.json.gz"))


def test_connection_loss_keeps_package_and_resends(tmp_path):
    state = _state(tmp_path, [HABER], KAYNAK)
    b1 = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    archive = tmp_path / "research.duckdb"  # aktarım kesildi: ingest hiç çalışmadı
    assert tp.onaylari_uygula(state, archive) == 0
    b2 = ss.export(state, tmp_path / "b.json", code_version="abc1234")  # yeniden başlatma: aynı paketler, ikinci dosya yok
    assert [z["paket_id"] for z in b2["paketler"]] == [z["paket_id"] for z in b1["paketler"]]
    assert len(list((state / "outbox").glob("*.json.gz"))) == 2


def test_half_written_and_corrupt_packages_are_not_deleted_or_ingested(tmp_path):
    state = tmp_path / "state"
    z = tp.zarf("haber", "x", [HABER], "2026-12-13", "", "")
    yol = tp.kutuya_koy(state, z)
    ham = gzip.decompress(yol.read_bytes())
    yol.write_bytes(gzip.compress(ham[: len(ham) // 2]))  # yarım paket
    (state / "outbox" / "artik.tmp").write_bytes(b"yarim")  # kesilen yazımın geçici dosyası
    secilen, kutu = tp.kutudakiler(state)
    assert secilen == [] and kutu["bozuk"] == 1 and (state / "outbox" / "bozuk" / yol.name).exists()
    bozuk = {**z, "kayitlar": [{**HABER, "title": "değiştirilmiş"}]}  # yolda bozulan veri
    r = ss.ingest_packages([bozuk], tmp_path / "research.duckdb")
    assert (r["processed"], r["corrupt"]) == (0, 1)


def test_ack_requires_matching_digest_and_merger(tmp_path):
    state = tmp_path / "state"
    z = tp.zarf("haber", "x", [HABER], "2026-12-13", "", "")
    tp.kutuya_koy(state, z)
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute(tp.PKG_DDL)
        db.execute("INSERT INTO server_packages (paket_id, sha256) VALUES (?, ?)", [z["paket_id"], "0" * 64])
    assert tp.onaylari_uygula(state, archive) == 0  # özet tutmuyor: silinmez
    r = ss.ingest_packages([tp.zarf("fenoloji", "x", [{"a": 1}], "2026-12-13", "", "")], archive)
    assert r["no_merger"] == ["fenoloji"] and r["processed"] == 0  # birleştiricisi yoksa onay yok, sunucuda bekler


def test_routing_prefers_fresh_successful_server(tmp_path):
    with duckdb.connect(str(tmp_path / "r.duckdb")) as db:
        gun = datetime.now(timezone.utc).date().isoformat()
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        tp.ortam_kaydet(db, "sunucu", [{"name": "TMO", "status": "ok"}, {"name": "FAO", "status": "failed", "error": "x"}], gun, ts)
        tp.ortam_kaydet(db, "github", [{"name": "TMO", "status": "failed"}, {"name": "FAO", "status": "ok"},
                                        {"name": "AA", "status": "sunucuda"}], gun, ts)
        assert tp.yonlendirme(db) == {"TMO": "sunucu", "FAO": "github"}
        gec = datetime.now(timezone.utc).replace(year=datetime.now(timezone.utc).year + 1)
        assert tp.yonlendirme(db, simdi=gec)["TMO"] == "github"  # sunucu başarısı bayat: GitHub okur


def test_github_skips_server_routed_sources_only_with_fresh_status(monkeypatch):
    from app import source_intake as si
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    simdi = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
    durum = json.dumps({"kaynak_yonlendirme": {"uretildi": "20261213T020000Z", "kaynaklar": {"TMO": "sunucu", "FAO": "github"}}})
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi) == {"TMO": "sunucu", "FAO": "github"}
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi.replace(day=15)) == {}  # bayat
    assert si.yonlendirme(getir=lambda u: (_ for _ in ()).throw(OSError("kesik")), simdi=simdi) == {}
    monkeypatch.setenv("GITHUB_ACTIONS", "false")
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi) == {}  # sunucuda yönlendirme yok


def test_ledger_does_not_count_routed_sources_as_failed(tmp_path):
    from app import run_ledger
    (tmp_path / "source-intake.json").write_text(json.dumps({"date": "2026-12-13", "candidates": [], "sources": [
        {"name": "TMO", "status": "sunucuda"}, {"name": "FAO", "status": "ok"}, {"name": "X", "status": "failed", "error": "e"}]}))
    summary, failed = run_ledger.summarize(tmp_path)
    assert failed == ["X"] and summary["sources_routed_server"] == 1 and summary["sources_ok"] == 1
