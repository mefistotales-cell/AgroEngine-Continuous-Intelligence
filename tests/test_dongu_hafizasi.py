"""Döngü hafızası: sunucunun ürettiği kayıt bir sonraki döngüde kaybolmaz (22 Aralık 2026 kök neden testi)."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import pytest

from app import dongu_hafizasi as dh, erisim_onarim, model_router, source_files, toplama_paketi as tp
from app.analysis_queue import Queue

KOK = Path(__file__).resolve().parents[1]
DONGU = (KOK / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")


def _db(yol, *komut):
    with duckdb.connect(str(yol)) as db:
        for k in komut:
            db.execute(*k) if isinstance(k, tuple) else db.execute(k)


def _oku(yol, sorgu):
    with duckdb.connect(str(yol), read_only=True) as db:
        return db.execute(sorgu).fetchall()


def test_kuyruktaki_is_ertesi_dongude_yeniden_yapilmaz(tmp_path):
    """İki döngü: ikincisi arşivin taze kopyasıyla başlar ama ilk döngüde biten işi bilir."""
    arsiv, d1, d2 = (tmp_path / x for x in ("arsiv.duckdb", "d1.duckdb", "d2.duckdb"))
    q = Queue.load(arsiv)
    q.done("science", "eski", "g0", {"a": 1})
    q.save()
    d1.write_bytes(arsiv.read_bytes())
    q = Queue.load(d1)
    q.done("yenilik", "doi:1", "g1", {"yenilik": False})
    q.fail("cozum", "sut", "g2", "HTTP 429", error_kind="ai")
    q.save()
    d2.write_bytes(arsiv.read_bytes())
    assert Queue.load(d2).get("yenilik", "doi:1") is None                       # düzeltmeden önceki hâl: unutuyordu
    r = dh.devral(d2, [d1])
    q = Queue.load(d2)
    assert q.stored("yenilik", "doi:1", "g1") == {"yenilik": False}
    assert q.get("cozum", "sut")["status"] == "pending" and q.get("science", "eski")["status"] == "done"
    assert r["tablolar"]["analysis_queue"] == {"yeni": 2, "tazelenen": 0} and not r["hatalar"]
    assert dh.devral(d2, [d1])["tablolar"]["analysis_queue"] == {"yeni": 0, "tazelenen": 0}  # tekrar güvenli


def test_en_yeni_surum_kazanir_eski_ustune_yazmaz(tmp_path):
    a, b = tmp_path / "a.duckdb", tmp_path / "b.duckdb"
    for yol, saat, durum in ((a, 10, "pending"), (b, 12, "done")):
        q = Queue(str(yol), clock=lambda saat=saat: datetime(2026, 12, 22, saat))
        (q.done("cozum", "sut", "g", {"n": saat}) if durum == "done" else q.fail("cozum", "sut", "g", "hata", error_kind="ai"))
        q.save()
    kopya = tmp_path / "kopya.duckdb"
    kopya.write_bytes(a.read_bytes())
    assert dh.devral(kopya, [b])["tablolar"]["analysis_queue"]["tazelenen"] == 1
    assert Queue.load(kopya).get("cozum", "sut")["result"] == {"n": 12}
    assert dh.devral(kopya, [a])["tablolar"]["analysis_queue"] == {"yeni": 0, "tazelenen": 0}
    assert Queue.load(kopya).get("cozum", "sut")["status"] == "done"


def test_gunluk_yapay_zeka_siniri_donguler_arasinda_sayilir(tmp_path, monkeypatch):
    d1, d2 = tmp_path / "d1.duckdb", tmp_path / "d2.duckdb"
    monkeypatch.setenv("MODEL_USAGE_DB", str(d1))
    for _ in range(3):
        model_router.record("deepseek", True)
    gun = datetime.now(timezone.utc).date().isoformat()
    _db(d2, "CREATE TABLE baska (x INTEGER PRIMARY KEY)")
    monkeypatch.setenv("MODEL_USAGE_DB", str(d2))
    assert model_router.used_today("deepseek", gun) == 0
    dh.devral(d2, [d1])
    assert model_router.used_today("deepseek", gun) == 3


def test_bilinen_iyi_adres_ve_dosya_kaydi_tasinir(tmp_path):
    d1, d2 = tmp_path / "d1.duckdb", tmp_path / "d2.duckdb"
    with duckdb.connect(str(d1)) as db:
        erisim_onarim.hafiza_yaz(db, [{"name": "K", "status": "ok", "feed_url": "https://k.org/rss"}], datetime(2026, 12, 22, 9))
    kayit = {"url": "https://k.org/v.csv", "etag": "e2", "sha256": "b", "first_seen": "2026-12-13", "last_seen": "2026-12-22", "status": "değişti"}
    source_files.persist([kayit], d1)
    source_files.persist([{**kayit, "etag": "e1", "sha256": "a", "last_seen": "2026-12-13", "status": "yeni"}], d2)
    dh.devral(d2, [d1])
    assert erisim_onarim.bilinen_iyi(d2) == {"K": "https://k.org/rss"}
    assert source_files.load_meta(d2)["https://k.org/v.csv"]["etag"] == "e2"


def test_arsivin_tablolari_tasinmaz_tanimsiz_tablo_tasinir_ve_raporlanir(tmp_path):
    d1, d2 = tmp_path / "d1.duckdb", tmp_path / "d2.duckdb"
    _db(d1, "CREATE TABLE server_runs (ts VARCHAR PRIMARY KEY)", "INSERT INTO server_runs VALUES ('x')",
        "CREATE TABLE yeni_motor (id VARCHAR PRIMARY KEY, v INTEGER)", "INSERT INTO yeni_motor VALUES ('a', 1)",
        "CREATE TABLE anahtarsiz (v INTEGER)")
    _db(d2, "CREATE TABLE server_runs (ts VARCHAR PRIMARY KEY)")
    r = dh.devral(d2, [d1])
    assert _oku(d2, "SELECT * FROM server_runs") == [] and _oku(d2, "SELECT * FROM yeni_motor") == [("a", 1)]
    assert r["tanimsiz"] == ["anahtarsiz", "yeni_motor"] and r["anahtarsiz"] == ["anahtarsiz"]


def test_bozuk_onceki_dosya_oteki_kaynagi_engellemez(tmp_path):
    bozuk, iyi, hedef = tmp_path / "bozuk.duckdb", tmp_path / "iyi.duckdb", tmp_path / "h.duckdb"
    bozuk.write_bytes(b"duckdb degil" * 500)
    q = Queue(str(iyi))
    q.done("yenilik", "x", "g", {})
    q.save()
    _db(hedef, "CREATE TABLE t (x INTEGER PRIMARY KEY)")
    r = dh.devral(hedef, [bozuk, None, tmp_path / "yok.duckdb", iyi])
    assert len(r["hatalar"]) == 1 and len(r["kaynaklar"]) == 1 and Queue.load(hedef).get("yenilik", "x")
    with pytest.raises(SystemExit):                                              # hiçbiri okunamıyorsa adım başarısız sayılır
        dh.main([str(hedef), "--onceki", str(bozuk)])


def test_kusur_gecmisi_ve_surekli_dusen_kaynak_donguler_arasinda_birikir(tmp_path):
    from app import kusur_kaydi, run_ledger
    onceki, hedef = None, None
    for i, saat in enumerate(("01", "02", "03", "04")):
        hedef, out = tmp_path / f"d{i}.duckdb", tmp_path / f"o{i}"
        out.mkdir()
        (out / "source-intake.json").write_text(json.dumps({"sources": [{"name": "Bozuk", "status": "failed", "error": "HTTP 500"}]}))
        _db(hedef, run_ledger.DDL, ("INSERT INTO run_ledger VALUES (?, ?, '{}', '[]')", [f"5{i}", datetime(2026, 12, 22, 23)]))  # araya giren GitHub çalışması
        dh.devral(hedef, [onceki] if onceki else [])
        s = run_ledger.record(out, hedef, f"local-20261222{saat}0000")
        assert s["kusurlar"]["yeni_surum"] == (len(kusur_kaydi.load()["kusurlar"]) + len(s["kusurlar"]["adaylar"]) if i == 0 else 0)
        onceki = hedef
    assert s["degraded_sources"] == ["Bozuk"]


def test_yarida_kalan_kosunun_isi_de_alinir(tmp_path):
    for ts in ("20261222T010000Z", "20261222T020000Z", "20261222T030000Z"):
        (tmp_path / "runs" / ts / "pilot-output").mkdir(parents=True)
        _db(tmp_path / "runs" / ts / "pilot-output" / "research.duckdb", "CREATE TABLE t (x INTEGER)")
    assert dh.son_kosu(tmp_path / "runs", tmp_path / "runs" / "20261222T030000Z").parents[1].name == "20261222T020000Z"


def test_paket_dosya_kaydini_tazeler_eskisiyle_geri_almaz(tmp_path):
    """Kök neden: INSERT OR IGNORE dosya kaydını hiç güncellemiyordu; arşiv 13 Aralık'ta kalmıştı."""
    arsiv = tmp_path / "arsiv.duckdb"
    kayit = {"url": "u", "etag": "e1", "last_modified": None, "sha256": "a", "size": 1, "first_seen": "2026-12-13T08:00",
             "last_seen": "2026-12-13T08:00", "last_changed": "2026-12-13T08:00", "status": "yeni"}
    source_files.persist([kayit], arsiv)
    ddl = _oku(arsiv, "SELECT sql FROM duckdb_tables() WHERE table_name='source_files'")[0][0]
    for etag, son, beklenen in (("e2", "2026-12-22T08:00", "e2"), ("e0", "2026-12-20T08:00", "e2")):
        z = tp.zarf("belge", f"tablo:source_files@{son}", [{**kayit, "etag": etag, "last_seen": son}], "2026-12-22", "-", "v",
                    ek={"tablo": "source_files", "ddl": ddl, "sutunlar": list(kayit)})
        tp.tablo_birlestir(z, arsiv)
        assert _oku(arsiv, "SELECT etag FROM source_files") == [(beklenen,)]


def test_yapay_zeka_cagrisi_ve_kaynak_verimi_arsive_gider(tmp_path, monkeypatch):
    taban, guncel, arsiv = (tmp_path / x for x in ("taban.duckdb", "guncel.duckdb", "arsiv.duckdb"))
    _db(taban, "CREATE TABLE t (x INTEGER)")
    _db(arsiv, "CREATE TABLE t (x INTEGER)")
    monkeypatch.setenv("MODEL_USAGE_DB", str(guncel))
    model_router.record("deepseek", True)
    ids = tp.tablo_paketleri(tmp_path, taban, guncel, "20261222T090000Z", "2026-12-22", "v")
    paketler, _ = tp.kutudakiler(tmp_path)
    assert len(ids) == len(paketler) == 1
    assert tp.tablo_birlestir(paketler[0], arsiv)["yeni"] == 1 and _oku(arsiv, "SELECT provider FROM model_usage") == [("deepseek",)]


def test_yarida_kesilen_kosunun_kayitlari_sonraki_pakette_gider(tmp_path):
    """Koşu yarıda kesilirse uptime.log'a yazılmaz; ürettiği satırlar eskiden hiç paketlenmiyordu."""
    from app import server_sync
    def kosu(ts, saglam=True):
        r = tmp_path / "runs" / ts
        (r / "pilot-output").mkdir(parents=True)
        _db(r / "baseline.duckdb", "CREATE TABLE t (x INTEGER)")
        if saglam:
            q = duckdb.connect(str(r / "pilot-output" / "research.duckdb"))
            q.execute("CREATE TABLE source_yield (source VARCHAR, run_at VARCHAR, status VARCHAR, file_status VARCHAR, records INTEGER, "
                      "new_records INTEGER, note VARCHAR, PRIMARY KEY(source, run_at))")
            q.execute("INSERT INTO source_yield VALUES ('psd', ?, 'ok', 'yeni', 5, 5, NULL)", [ts])
            q.close()
        else:
            (r / "pilot-output" / "research.duckdb").write_bytes(b"bozuk" * 900)
        return r
    bozuk, yarim, biten, suren = (kosu(t, t != "20261222T000000Z") for t in
                                  ("20261222T000000Z", "20261222T010000Z", "20261222T020000Z", "20261222T030000Z"))
    server_sync.paketle_tablolar(tmp_path, [{"ts": biten.name, "run": str(biten)}], "v")
    paketler, _ = tp.kutudakiler(tmp_path)
    assert sorted(r["run_at"] for z in paketler for r in z["kayitlar"]) == [yarim.name, biten.name]
    assert (bozuk / "baseline.duckdb").exists() and (suren / "baseline.duckdb").exists()       # bozuk ve süren koşuya dokunulmaz
    assert not (yarim / "baseline.duckdb").exists() and not (biten / "baseline.duckdb").exists()


def _bulgu(n):
    from app import knowledge
    return knowledge.entry("research", f"havuz:deneme:{n}", {"title": f"Yayın {n}", "subjects": ["Sağım robotu"], "finding": f"Yield rose {n}.", "location": "Çin", "design": "tarla denemesi"}, [f"https://x.example.org/{n}"], "havuz")


def test_esitlemeyi_bekleyen_bulgu_sonraki_dongude_gorunur(tmp_path):
    """22 Aralık 2026: havuz 430 bulgu topladı; eşitleme gelmeden başlayan döngü onları görmedi, aynı konulara yeniden arama açtı."""
    from app import knowledge, server_sync
    arsiv = tmp_path / "arsiv.duckdb"
    knowledge.store(str(arsiv), [_bulgu(0)], "2026-12-21")
    k1 = tmp_path / "runs" / "20261222T140000Z"
    (k1 / "pilot-output").mkdir(parents=True)
    for y in (k1 / "baseline.duckdb", k1 / "pilot-output" / "research.duckdb"):
        y.write_bytes(arsiv.read_bytes())
    knowledge.store(str(k1 / "pilot-output" / "research.duckdb"), [_bulgu(n) for n in range(1, 41)], "2026-12-22")
    server_sync.paketle_tablolar(tmp_path, [{"ts": k1.name, "run": str(k1)}], "v")

    d2, d3, gec = (tmp_path / x for x in ("d2.duckdb", "d3.duckdb", "gec.duckdb"))
    for y in (d2, gec):
        y.write_bytes(arsiv.read_bytes())
    say = lambda y: len(knowledge.latest(str(y), kinds=["research"]))
    dh.devral(d2, [k1 / "pilot-output" / "research.duckdb"])
    assert say(d2) == 1                                                          # düzeltmeden önceki hâl: 40 bulgu görünmüyordu
    (tmp_path / "outbox" / ("0" * 32 + ".json.gz")).write_bytes(b"bozuk")
    dh.main([str(d2), "--state", str(tmp_path), "--rapor", str(tmp_path / "r.json")])
    r = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))["bekleyen_paket"]
    assert say(d2) == 41 and r["tablolar"] == {"knowledge_entries": 40} and len(r["hatalar"]) == 1
    assert tp.bekleyenleri_isle(tmp_path, d2)["satir"] == 0                      # tekrar güvenli
    assert len(tp.kutudakiler(tmp_path)[0]) == 1                                 # paket kutuda kalır, bozuk dosya kenara ayrılır
    d3.write_bytes(d2.read_bytes())
    assert tp.tablo_farki(d2, d3) == {}                                          # tabana girdi: ikinci kez paketlenmez
    assert tp.bekleyenleri_isle(tmp_path, gec, sure=0)["kalan"] == 1 and say(gec) == 1


def test_hazineye_ulasan_paket_yeniden_islenmez(tmp_path):
    from app import knowledge
    taban, yeni = tmp_path / "t.duckdb", tmp_path / "y.duckdb"
    knowledge.store(str(taban), [_bulgu(0)], "2026-12-21")
    yeni.write_bytes(taban.read_bytes())
    knowledge.store(str(yeni), [_bulgu(1)], "2026-12-22")
    pid, = tp.tablo_paketleri(tmp_path, taban, yeni, "20261222T140000Z", "2026-12-22", "v")
    _db(taban, tp.PKG_DDL, ("INSERT INTO server_packages (paket_id, sha256) VALUES (?, 'x')", [pid]))
    assert tp.bekleyenleri_isle(tmp_path, taban)["islenen"] == 0


def test_arsive_yazan_her_tablo_siniflandi():
    """Yeni bir motor arşive tablo eklerse kalıcılığı kararlaştırılmadan birleşemez (22 Aralık 2026 hatasının tekrarını önler)."""
    BASKA_DOSYADA = {  # araştırma arşivi dışındaki veritabanları: kuyruk/erişim belleği (sqlite), panel, TÜİK, tutarlılık, eski pilotlar
        "ai_is", "ai_olcum", "ai_onbellek", "anahtar_eslesme", "approvals", "audit", "audit_log", "belge", "benchmarks",
        "cause_evidence", "cause_groups", "cause_hypotheses", "consistency_checks", "consistency_counts",
        "consistency_untested_cells", "consistency_untested_reasons", "content_versions", "contents", "defter", "defter_bag", "defter_isaret", "deneyim",
        "discovery_versions", "docs", "dogrulama", "dosya", "editorial_archive", "engine_test_evidence", "engines",
        "eslesme_inceleme", "evidence", "feedback", "gelis_budanan", "gelis_gecmisi", "gelis_kosulari", "gelis_ozeti",
        "gorev_eslesme", "gorev_gecmisi", "gorevler", "gorulme_gecmisi", "hipotez", "hipotez_sayac", "inceleme_eslesme",
        "inceleme_kuyrugu", "islenen", "jobs", "kesif", "kesif_adaylari", "kesif_bilgi", "kesif_hipotez", "kesif_konu", "kosu", "kosular", "kunye", "login_attempts", "m", "news",
        "observations", "orchestration_audit", "orchestration_runs", "orchestration_steps", "ortak_bellek", "otomatik_besleme",
        "ozet_bilgi", "profil", "proposals", "records", "regional_statistics", "research", "routes", "sayfa", "sayisal", "series",
        "sessions", "silinen_yazilar", "sinif_gecmisi", "site", "site_versions", "sozluk_onerisi", "system_settings", "t", "tuik_flows",
        "tuik_observations", "users", "yerel"}
    kurulan = {}
    for p in sorted((KOK / "app").rglob("*.py")):
        for ad in re.findall(r"CREATE TABLE (?:IF NOT EXISTS )?([a-z_]+)", p.read_text(encoding="utf-8")):
            kurulan.setdefault(ad, p.name)
    kararsiz = {t: d for t, d in kurulan.items() if t not in BASKA_DOSYADA | set(dh.SUNUCUNUN) | dh.ARSIVIN | dh.HESAPLANAN}
    assert not kararsiz, ("Bu tabloların döngüler arasında nasıl kalıcı olacağı yazılmamış: sunucu üretiyorsa app/dongu_hafizasi.SUNUCUNUN, "
                          "arşive paketlenecekse app/toplama_paketi.TABLO_TURLERI, GitHub yazıyorsa dongu_hafizasi.ARSIVIN, her döngüde "
                          "yeniden hesaplanıyorsa dongu_hafizasi.HESAPLANAN: " + str(kararsiz))


def test_dongu_hafizayi_tabandan_once_devralir():
    assert re.search(r'step dongu_hafizasi .*--state "\$STATE"', DONGU), "bekleyen paketler de işlenmeli"
    assert DONGU.index("step dongu_hafizasi ") < DONGU.index("step baseline cp")
    assert DONGU.index("refresh_archive; then") < DONGU.index("step dongu_hafizasi ")
    assert re.search(r'export AGROENGINE_ARSIV="\$OUT/research\.duckdb"', DONGU)


def test_sunucunun_ve_arsivin_tablolari_ayri():
    assert not set(dh.SUNUCUNUN) & dh.ARSIVIN and not dh.HESAPLANAN & (dh.ARSIVIN | set(dh.SUNUCUNUN))
    assert set(tp.TAZELENEN) <= set(tp.TABLO_TURLERI) and set(tp.TABLO_TURLERI.values()) <= set(tp.TURLER)
    json.dumps(sorted(dh.ARSIVIN))
