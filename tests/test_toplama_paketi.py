"""Dağıtık toplama: paket zarfı, giden kutusu, onay, mükerrer önleme, yönlendirme ve hata senaryoları."""
import gzip
import json
from datetime import date, datetime, timezone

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
        # Kayıt günü test verisinden gelir (2026-12-13); oranlar() son N günü okur. Sabit 7 günlük pencere
        # 21 Aralık 2026'dan itibaren kaydı dışarıda bırakıp testi tarihe bağlı olarak kırıyordu.
        gun = db.execute("SELECT min(gun) FROM kaynak_ortam_basari").fetchone()[0]
        o = tp.oranlar(db, gun_sayisi=max(7, (date.today() - gun).days))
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
        assert tp.yonlendirme(db, ilke="karma") == {"TMO": "sunucu", "FAO": "github"}
        gec = datetime.now(timezone.utc).replace(year=datetime.now(timezone.utc).year + 1)
        assert tp.yonlendirme(db, simdi=gec, ilke="karma")["TMO"] == "github"  # sunucu başarısı bayat: GitHub okur
        # Sunucu ilkesi (varsayılan): sunucunun denediği her kaynak sunucuda, başarısız ve bayat olanlar da
        assert tp.TOPLAMA_ILKESI == "sunucu"
        assert tp.yonlendirme(db) == {"TMO": "sunucu", "FAO": "sunucu"}
        assert tp.yonlendirme(db, simdi=gec) == {"TMO": "sunucu", "FAO": "sunucu"}


def test_server_policy_github_reads_no_source(monkeypatch):
    from app import source_intake as si
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    simdi = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
    durum = json.dumps({"kaynak_yonlendirme": {"uretildi": "20261213T020000Z", "ilke": "sunucu",
                                               "kaynaklar": {"TMO": "sunucu", "FAO": "github"}},
                        "sunucu_adaylari": {"adaylar": [{"publisher": "Yeni Kaynak", "url": "https://x.org/1"}]}})
    yon, ad = si.sunucu_durumu(getir=lambda u: durum.encode(), simdi=simdi)
    assert yon["FAO"] == "sunucu" and yon.get("Kayıtsız", yon["*"]) == "sunucu"
    assert list(ad) == ["Yeni Kaynak"] and si.sunucu_durumu.bayat is None
    # Editör kararı (21 Aralık 2026): acil yedek kaldırıldı. Sunucu durumu bayatsa GitHub yine hiçbir kaynağı okumaz.
    assert si.sunucu_durumu(getir=lambda u: durum.encode(), simdi=simdi.replace(day=15)) == ({"*": "sunucu"}, {})
    assert "saat eski" in si.sunucu_durumu.bayat


def test_github_never_reads_sources_fresh_stale_or_unreachable(monkeypatch):
    """GitHub yalnız geliştirme ve yayın yeridir (editör kararı, 21 Aralık 2026): taze, bayat ya da okunamayan
    sunucu durumunda ve eski "karma" yönlendirmede ("github" değeri) bile her kaynak sunucuya yönlenir."""
    from app import source_intake as si
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    simdi = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
    durum = json.dumps({"kaynak_yonlendirme": {"uretildi": "20261213T020000Z", "kaynaklar": {"TMO": "sunucu", "FAO": "github"}}})
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi) == {"TMO": "sunucu", "FAO": "sunucu", "*": "sunucu"}
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi.replace(day=15)) == {"*": "sunucu"}  # bayat
    assert si.yonlendirme(getir=lambda u: (_ for _ in ()).throw(OSError("kesik")), simdi=simdi) == {"*": "sunucu"}
    assert "OSError" in si.sunucu_durumu.bayat
    assert si.yonlendirme(getir=lambda u: b"bozuk", simdi=simdi) == {"*": "sunucu"}
    monkeypatch.setenv("AGROENGINE_YONLENDIRME", "0")  # eski elle açma anahtarı artık GitHub'a okuma yaptırmaz
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi.replace(day=15)) == {"*": "sunucu"}
    monkeypatch.setenv("GITHUB_ACTIONS", "false")
    assert si.yonlendirme(getir=lambda u: durum.encode(), simdi=simdi) == {}  # sunucuda yönlendirme yok: sunucu okur


def test_github_run_with_stale_status_queries_no_source(monkeypatch, tmp_path, capsys):
    """Uçtan uca: bayat sunucu durumunda run() hiçbir kaynağa istek atmaz, uyarı verir, kaynaklar 'sunucuda' kalır."""
    from app import source_intake as si
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setattr(si, "registry", lambda: [{"name": f"K{i}", "homepage": f"https://k{i}.org", "feed_url": f"https://k{i}.org/rss"}
                                                 for i in range(5)])
    cagri = []
    monkeypatch.setattr(si, "read_source", lambda s, day: cagri.append(s["name"]) or {"name": s["name"], "status": "ok", "items": []})
    bayat = json.dumps({"kaynak_yonlendirme": {"uretildi": "20200101T000000Z", "ilke": "sunucu", "kaynaklar": {}}})
    monkeypatch.setattr(si, "sunucu_durumu", si.sunucu_durumu)
    orijinal = si.sunucu_durumu
    monkeypatch.setattr(si, "sunucu_durumu", lambda *a, **k: orijinal(getir=lambda u: bayat.encode()))
    si.sunucu_durumu.saglik = None
    import app.erisim_onarim as eo
    monkeypatch.setattr(eo, "rapor", lambda results, day: {})
    rapor = si.run(tmp_path)
    assert cagri == []  # GitHub hiçbir kaynağı okumadı
    assert {r["status"] for r in rapor["sources"]} == {"sunucuda"}
    assert "::warning::Sunucu durumu güncel değil" in capsys.readouterr().out


def test_ledger_does_not_count_routed_sources_as_failed(tmp_path):
    from app import run_ledger
    (tmp_path / "source-intake.json").write_text(json.dumps({"date": "2026-12-13", "candidates": [], "sources": [
        {"name": "TMO", "status": "sunucuda"}, {"name": "FAO", "status": "ok"}, {"name": "X", "status": "failed", "error": "e"}]}))
    summary, failed = run_ledger.summarize(tmp_path)
    assert failed == ["X"] and summary["sources_routed_server"] == 1 and summary["sources_ok"] == 1


def _db(path, rows, extra=()):
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS indicator_observations (identity VARCHAR PRIMARY KEY, value DOUBLE, tags VARCHAR[])")
        db.execute("CREATE TABLE IF NOT EXISTS comparisons (id VARCHAR PRIMARY KEY)")
        for r in rows:
            db.execute("INSERT INTO indicator_observations VALUES (?, ?, ?)", r)
        for x in extra:
            db.execute(x)


def test_table_diff_packages_only_new_collector_rows_and_merges_once(tmp_path):
    taban, guncel, hedef = tmp_path / "taban.duckdb", tmp_path / "guncel.duckdb", tmp_path / "hazine.duckdb"
    _db(taban, [("a", 1.0, ["x"])])
    _db(guncel, [("a", 1.0, ["x"]), ("b", 2.0, ["y", "z"])], ["INSERT INTO comparisons VALUES ('islenmis')"])
    state = tmp_path / "state"
    ids = tp.tablo_paketleri(state, taban, guncel, "20261213T010000Z", "2026-12-13", "abc")
    secilen, _ = tp.kutudakiler(state)
    assert len(ids) == 1 and secilen[0]["tur"] == "istatistik" and secilen[0]["kayit_sayisi"] == 1  # comparisons GitHub'ın işi
    r1 = ss.ingest_packages(secilen, hedef)  # hedefte tablo yok: paketteki şemayla (birincil anahtar) oluşturulur
    assert r1["processed"] == 1 and r1["tables"] == {"indicator_observations": {"gelen": 1, "yeni": 1}}
    _db(hedef, [])
    z2 = tp.zarf("istatistik", "tablo:indicator_observations@20261213T050000Z#0", secilen[0]["kayitlar"], "2026-12-13", "", "",
                 ek=secilen[0]["ek"])  # başka çalışmada aynı satır
    r2 = ss.ingest_packages([z2], hedef)
    assert r2["tables"]["indicator_observations"] == {"gelen": 1, "yeni": 0}
    with duckdb.connect(str(hedef), read_only=True) as db:
        assert db.execute("SELECT identity, value, tags FROM indicator_observations").fetchall() == [("b", 2.0, ["y", "z"])]


def test_table_merge_rejects_unlisted_table_and_schema_drift(tmp_path):
    hedef = tmp_path / "hazine.duckdb"
    kotu = tp.zarf("istatistik", "tablo:comparisons@x#0", [{"id": "1"}], "2026-12-13", "", "",
                   ek={"tablo": "comparisons", "ddl": "CREATE TABLE comparisons(id VARCHAR)", "sutunlar": ["id"]})
    farkli = tp.zarf("istatistik", "tablo:indicator_observations@x#0", [{"identity": "q", "yeni_sutun": 1}], "2026-12-13", "", "",
                     ek={"tablo": "indicator_observations", "ddl": "", "sutunlar": ["identity", "yeni_sutun"]})
    _db(hedef, [])
    r = ss.ingest_packages([kotu, farkli], hedef)
    assert r["processed"] == 0 and len(r["errors"]) == 2  # onay yok: paketler sunucuda kalır


def test_server_candidates_reach_github_processing_with_window(tmp_path, monkeypatch):
    from app import source_intake as si
    now = datetime(2026, 12, 13, 12)
    yon = {"Tarım ve Orman Bakanlığı": "sunucu", "FAO": "github"}
    paket = tp.zarf("haber", "x", [HABER, {**HABER, "publisher": "FAO", "url": "https://fao.org/1"}], "2026-12-13", "", "")
    durum = tmp_path / "server-status.json"
    monkeypatch.setattr(tp, "TOPLAMA_ILKESI", "karma")
    a = ss.sunucu_adaylari([paket], yon, durum, now)
    assert [c["publisher"] for c in a["adaylar"]] == ["Tarım ve Orman Bakanlığı"]
    durum.write_text(json.dumps({"sunucu_adaylari": a}))
    assert ss.sunucu_adaylari([], yon, durum, now.replace(hour=20))["adaylar"] == a["adaylar"]  # yeni paket yok: korunur
    assert ss.sunucu_adaylari([], yon, durum, now.replace(day=16))["adaylar"] == []  # 48 saat doldu
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    st = json.dumps({"kaynak_yonlendirme": {"uretildi": "20261213T100000Z", "kaynaklar": yon}, "sunucu_adaylari": a})
    y, ad = si.sunucu_durumu(getir=lambda u: st.encode(), simdi=now.replace(tzinfo=timezone.utc))
    items = si.sunucudan(ad["Tarım ve Orman Bakanlığı"], "2026-12-13")
    assert items[0]["okuyan_ortam"] == "sunucu" and si.sunucudan(ad["Tarım ve Orman Bakanlığı"], "2027-03-01") == []


def test_reader_field_does_not_create_second_version(tmp_path):
    from app import research_memory
    db = tmp_path / "r.duckdb"
    research_memory.store(db, [HABER], "2026-12-13")
    r = research_memory.store(db, [{**HABER, "okuyan_ortam": "sunucu"}], "2026-12-13")
    assert r["versions"] == 1
