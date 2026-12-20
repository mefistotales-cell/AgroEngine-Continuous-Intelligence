"""AE-001 / AE-006 Seçenek 1 — Tek Kanonik Payload kapsamlı doğrulama testleri."""
import concurrent.futures
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

from app.consistency import open_archive_db, shrink_if_large
from app.hayvancilik_hazine import (
    ALANLAR,
    _canonical_payload_and_sha,
    deduplicate_livestock_versions,
    delete_canonical_record_safe,
    ozet,
    persist,
    read_version_payloads,
    update_canonical_record_safe,
    verify_livestock_integrity,
)
from app.kayit import summarize
from app.toplama_paketi import tablo_birlestir, tablo_farki, tablo_paketleri

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import backup_verify as bv  # noqa: E402


def _make_record(kid="lv-1", deger="1250", kalem="sığır", il="Konya", **extra):
    rec = {
        "kayit_id": kid,
        "kaynak_url": f"https://example.org/livestock/{kid}",
        "yayin_tarihi": "2026-12-01",
        "erisim_tarihi": "2026-12-10",
        "ulke": "TR",
        "il": il,
        "tur": "buyukbas",
        "kalem": kalem,
        "gosterge": "bas_sayisi",
        "donem": "2026",
        "deger": deger,
        "birim": "bas",
        "kanit_duzeyi": "K2",
        "olcum_turu": "olcum",
        "lisans": "acik",
        "koken_id": f"src-{kid}",
        "bayrak": None,
        "yontem": "test",
    }
    rec.update(extra)
    return rec


def _write_jsonl(path: Path, records):
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n",
        encoding="utf-8",
    )


def _create_empty_archive(path: Path):
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS meta_init (k VARCHAR)")


def _create_legacy_full_payload_db(path: Path, records):
    """Eski biçim (livestock_versions.payload dolu) veritabanı oluşturur."""
    cols = ", ".join(a + " VARCHAR" + (" PRIMARY KEY" if a == "kayit_id" else "") for a in ALANLAR)
    with duckdb.connect(str(path)) as db:
        db.execute(f"CREATE TABLE livestock_records ({cols}, payload JSON, sha256 VARCHAR, first_seen VARCHAR)")
        db.execute("CREATE TABLE intake_versions (identity VARCHAR PRIMARY KEY)")
        db.execute("INSERT INTO intake_versions VALUES ('seed-1')")
        db.execute(
            "CREATE TABLE livestock_versions "
            "(kayit_id VARCHAR, sha256 VARCHAR, payload JSON, seen_at VARCHAR, PRIMARY KEY (kayit_id, sha256))"
        )
        for rec in records:
            pay = json.dumps(rec, ensure_ascii=False, sort_keys=True, allow_nan=False)
            sha = hashlib.sha256(pay.encode("utf-8")).hexdigest()
            vals = [str(rec[a]) if rec.get(a) is not None else None for a in ALANLAR]
            db.execute(
                f"INSERT INTO livestock_records VALUES ({', '.join(['?'] * (len(ALANLAR) + 3))})",
                vals + [pay, sha, "2026-12-10T00:00:00+00:00"],
            )
            db.execute(
                "INSERT INTO livestock_versions VALUES (?, ?, ?, ?)",
                [rec["kayit_id"], sha, pay, "2026-12-10T00:00:00+00:00"],
            )


# --- 1. Eski DB / Geriye Dönük Uyumluluk ve Temel Okuyucular ---


def test_h01_old_db_with_new_code_compat(tmp_path):
    """Eski şema ve dolu payload'lı DB, yeni kodla kayıpsız okunur ve persist uyumludur."""
    archive = tmp_path / "research.duckdb"
    r1 = _make_record("old-1", deger="100", il=None, bayrak=None)
    _create_legacy_full_payload_db(archive, [r1])
    with duckdb.connect(str(archive), read_only=True) as db:
        rows = read_version_payloads(db)
        assert len(rows) == 1
        assert rows[0][2] == r1
        assert verify_livestock_integrity(db)["ok"] is True
    # Yeni kayıt ekleme (tekilleştirilmiş NULL payload ile)
    src = tmp_path / "new.jsonl"
    r2 = _make_record("new-2", deger="200")
    _write_jsonl(src, [r1, r2])
    res = persist(archive, src)
    assert res["yeni"] == 1 and res["toplam"] == 2
    with duckdb.connect(str(archive), read_only=True) as db:
        all_v = read_version_payloads(db)
        assert {k: p for k, _, p, _ in all_v} == {"old-1": r1, "new-2": r2}
        # Eski kayıt hâlâ dolu, yeni kayıt NULL olarak saklanır
        nulls = dict(db.execute("SELECT kayit_id, payload IS NULL FROM livestock_versions").fetchall())
        assert nulls == {"old-1": False, "new-2": True}


def test_h02_all_readers_after_dedup(tmp_path):
    """Tekilleştirme sonrası ozet, summarize, sistem_paneli ve backup_verify çalışır."""
    archive = tmp_path / "research.duckdb"
    r1 = _make_record("r-1", deger="10")
    r2 = _make_record("r-2", deger="20", kalem="koyun", olcum_turu="dis_kurum")
    _create_legacy_full_payload_db(archive, [r1, r2])
    dedup = deduplicate_livestock_versions(archive)
    assert dedup["deduplicated"] == 2 and dedup["unresolved_nulls"] == 0

    o = ozet(archive)
    assert o["toplam"] == 2 and o["sayilan"] == 2
    with duckdb.connect(str(archive), read_only=True) as db:
        s = summarize(db)
        assert s["tablo_bazında"]["livestock_records"]["tekil"] == 2
        vp = read_version_payloads(db)
        assert len(vp) == 2
        assert verify_livestock_integrity(db)["ok"] is True

    (tmp_path / "gaps-registry.json").write_text(json.dumps({"gaps": []}), encoding="utf-8")
    m = bv.manifest(tmp_path)
    assert m["tables"]["livestock_records"] == 2
    assert m["tables"]["livestock_versions"] == 2
    assert bv.verify(tmp_path)["livestock_versions"] == 2


# --- 2. Tarihsel Sürümlerin Birebir Korunması ---


def test_h03_multi_version_and_same_id_diff_payload(tmp_path):
    """Bir kaydın birden fazla tarihsel sürümü (v1, v2, v3) güncel payload ile ezilmeden korunur."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("mv-1", deger="100")
    v2 = _make_record("mv-1", deger="200")
    v3 = _make_record("mv-1", deger="300")
    src = tmp_path / "in.jsonl"

    _write_jsonl(src, [v1])
    persist(archive, src, now="2026-12-10T01:00:00+00:00")
    _write_jsonl(src, [v2])
    r_v2 = persist(archive, src, now="2026-12-10T02:00:00+00:00")
    _write_jsonl(src, [v3])
    r_v3 = persist(archive, src, now="2026-12-10T03:00:00+00:00")

    assert r_v2["degisen"] == 1 and r_v3["degisen"] == 1
    with duckdb.connect(str(archive), read_only=True) as db:
        versions = read_version_payloads(db, "mv-1")
        assert len(versions) == 3
        assert [p["deger"] for _, _, p, _ in versions] == ["100", "200", "300"]
        raw_nulls = db.execute(
            "SELECT seen_at, payload IS NULL FROM livestock_versions WHERE kayit_id = 'mv-1' ORDER BY seen_at"
        ).fetchall()
        assert raw_nulls == [
            ("2026-12-10T01:00:00+00:00", True),
            ("2026-12-10T02:00:00+00:00", False),
            ("2026-12-10T03:00:00+00:00", False),
        ]
        assert verify_livestock_integrity(db)["ok"] is True


def test_h04_parent_record_update_materializes_old_version(tmp_path):
    """Kanonik kayıt güncellenince eski NULL sürüm atomik olarak materyalize edilir, kayıp olmaz."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("upd-1", deger="50")
    v2 = _make_record("upd-1", deger="75")
    v3 = _make_record("upd-1", deger="99")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src, now="2026-12-10T01:00:00+00:00")

    with open_archive_db(str(archive)) as db:
        res1 = update_canonical_record_safe(db, "upd-1", v2, now="2026-12-10T02:00:00+00:00")
        assert res1["updated"] is True
        # Aynı kayıtla tekrar çağrı no-op olmalı
        res_noop = update_canonical_record_safe(db, "upd-1", v2, now="2026-12-10T02:30:00+00:00")
        assert res_noop["updated"] is False
        res2 = update_canonical_record_safe(db, "upd-1", v3, now="2026-12-10T03:00:00+00:00")
        assert res2["updated"] is True

        versions = read_version_payloads(db, "upd-1")
        assert [p["deger"] for _, _, p, _ in versions] == ["50", "75", "99"]
        # Eski sürümler dolu (materyalize), yalnız güncel v3 NULL
        flags = db.execute(
            "SELECT seen_at, payload IS NULL FROM livestock_versions WHERE kayit_id='upd-1' ORDER BY seen_at"
        ).fetchall()
        assert flags == [
            ("2026-12-10T01:00:00+00:00", False),
            ("2026-12-10T02:00:00+00:00", False),
            ("2026-12-10T03:00:00+00:00", True),
        ]
        assert verify_livestock_integrity(db)["ok"] is True


# --- 3. Kritik Kanonik Silme Koruması ve Yetim Kayıt Davranışı (Bölüm 4) ---


def test_c01_canonical_record_deletion_preserves_all_historical_versions(tmp_path):
    """Kanonik kayıt delete_canonical_record_safe ile silindiğinde tüm tarihsel sürümler korunur."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("del-1", deger="100")
    v2 = _make_record("del-1", deger="250")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src, now="2026-12-10T01:00:00+00:00")
    _write_jsonl(src, [v2])
    persist(archive, src, now="2026-12-10T02:00:00+00:00")

    with open_archive_db(str(archive)) as db:
        res = delete_canonical_record_safe(db, "del-1")
        assert res["deleted"] is True
        assert res["materialized_versions"] == 1
        assert res["preserved_versions"] == 2
        assert db.execute("SELECT count(*) FROM livestock_records WHERE kayit_id='del-1'").fetchone()[0] == 0
        # Tarihsel sürümler birebir okunabilmeli!
        versions = read_version_payloads(db, "del-1")
        assert [p["deger"] for _, _, p, _ in versions] == ["100", "250"]
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is True
        assert integ["orphan_versions_null"] == 0
        assert integ["orphan_versions_materialized"] == 2


def test_c02_canonical_delete_blocks_when_unmaterializable_null_exists(tmp_path):
    """Farklı hash'li kırık NULL sürüm varsa delete_canonical_record_safe silmeyi iptal eder (ROLLBACK)."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("del-bad", deger="100")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src)

    with open_archive_db(str(archive)) as db:
        db.execute(
            "INSERT INTO livestock_versions VALUES ('del-bad', 'deadbeef', NULL, '2026-12-10T05:00:00+00:00')"
        )
        with pytest.raises(ValueError, match="Silme engellendi"):
            delete_canonical_record_safe(db, "del-bad")
        # Kanonik kayıt rollback ile korunmuş olmalı
        assert db.execute("SELECT count(*) FROM livestock_records WHERE kayit_id='del-bad'").fetchone()[0] == 1


def test_c03_canonical_missing_or_corrupted_rejected(tmp_path):
    """Kanonik kayıt eksik, NULL veya bozuksa sessiz NULL dönmez; ValueError fırlatır."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("corrupt-1", deger="100")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src)

    # 1. Harici ham SQL ile kanonik kaydın payload'ı bozulursa (hash uyuşmaz)
    with open_archive_db(str(archive)) as db:
        tampered = _make_record("corrupt-1", deger="999999")
        db.execute(
            "UPDATE livestock_records SET payload = CAST(? AS JSON) WHERE kayit_id='corrupt-1'",
            [json.dumps(tampered, ensure_ascii=False, sort_keys=True)],
        )
        with pytest.raises(ValueError, match="Hash-içerik uyuşmazlığı"):
            read_version_payloads(db, "corrupt-1", strict=True)
        with pytest.raises(ValueError, match="silme engellendi"):
            delete_canonical_record_safe(db, "corrupt-1")
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is False
        assert integ["hash_mismatches_records"] == 1

    # 2. Harici ham SQL ile kanonik kayıt silinirse (yetim NULL sürüm)
    with open_archive_db(str(archive)) as db:
        db.execute("DELETE FROM livestock_records WHERE kayit_id='corrupt-1'")
        with pytest.raises(ValueError, match="Çözümlenemeyen NULL payload"):
            read_version_payloads(db, "corrupt-1", strict=True)
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is False
        assert integ["orphan_versions_null"] == 1
        assert integ["unresolved_null_payloads"] == 1


def test_h07_orphan_version_and_null_payload(tmp_path):
    """Yetim livestock_versions satırı (NULL payload) strict=True'da reddedilir, dolu yetim okunur."""
    archive = tmp_path / "research.duckdb"
    _create_legacy_full_payload_db(archive, [_make_record("ok-1", deger="10")])
    orphan_rec = _make_record("orp-full", deger="42")
    orphan_pay = json.dumps(orphan_rec, ensure_ascii=False, sort_keys=True)
    orphan_sha = hashlib.sha256(orphan_pay.encode("utf-8")).hexdigest()

    with duckdb.connect(str(archive)) as db:
        db.execute("INSERT INTO livestock_versions VALUES (?, ?, ?, ?)",
                   ["orp-full", orphan_sha, orphan_pay, "2026-12-10T01:00:00+00:00"])
        # Dolu yetim sürüm okunabilir
        assert read_version_payloads(db, "orp-full")[0][2] == orphan_rec
        # NULL yetim sürüm reddedilir
        db.execute("INSERT INTO livestock_versions VALUES ('orp-null', 'abc123', NULL, '2026-12-10T01:00:00+00:00')")
        with pytest.raises(ValueError, match="Çözümlenemeyen NULL payload"):
            read_version_payloads(db, "orp-null", strict=True)
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is False
        assert integ["orphan_versions_null"] == 1
        assert integ["orphan_versions_materialized"] == 1


# --- 4. Yapay Hash Eşleşmesi + Farklı İçerik (Bölüm 3 & 4) ---


def test_c04_artificial_hash_match_with_different_payload_blocked(tmp_path):
    """v.sha256 == r.sha256 olmasına rağmen payload içeriği farklıysa ASLA tekilleştirilmez."""
    archive = tmp_path / "research.duckdb"
    r1 = _make_record("col-1", deger="100")
    r_ok = _make_record("ok-2", deger="500")
    _create_legacy_full_payload_db(archive, [r1, r_ok])

    fake_v = _make_record("col-1", deger="999")
    fake_pay = json.dumps(fake_v, ensure_ascii=False, sort_keys=True)
    with duckdb.connect(str(archive)) as db:
        # Aynı sha256 bırakılarak livestock_versions.payload farklılaştırılıyor (yapay çakışma)
        db.execute("UPDATE livestock_versions SET payload = CAST(? AS JSON) WHERE kayit_id='col-1'", [fake_pay])
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is False
        assert integ["hash_equal_content_diff"] == 1

    # strict=True -> tüm geçişi iptal eder (ROLLBACK), hiçbir satır NULL olmaz
    with pytest.raises(ValueError, match="payload/hash uyuşmazlığı"):
        deduplicate_livestock_versions(archive, strict=True)
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 0

    # strict=False -> yalnız çakışan satırı koruyup geçerli satırı tekilleştirir
    res = deduplicate_livestock_versions(archive, strict=False)
    assert res["deduplicated"] == 1
    assert res["skipped_content_mismatch"] == 1
    with duckdb.connect(str(archive), read_only=True) as db:
        col_pay = db.execute("SELECT CAST(payload AS VARCHAR) FROM livestock_versions WHERE kayit_id='col-1'").fetchone()[0]
        assert json.loads(col_pay)["deger"] == "999"  # Farklı tarihsel içerik kaybolmadı!
        ok_is_null = db.execute("SELECT payload IS NULL FROM livestock_versions WHERE kayit_id='ok-2'").fetchone()[0]
        assert ok_is_null is True


def test_h09_corrupt_json_rejected(tmp_path):
    """Bozuk/boş payload sessizce yutulmaz; ValueError fırlatır."""
    archive = tmp_path / "research.duckdb"
    cols = ", ".join(a + " VARCHAR" + (" PRIMARY KEY" if a == "kayit_id" else "") for a in ALANLAR)
    with duckdb.connect(str(archive)) as db:
        db.execute(f"CREATE TABLE livestock_records ({cols}, payload VARCHAR, sha256 VARCHAR, first_seen VARCHAR)")
        db.execute("CREATE TABLE livestock_versions (kayit_id VARCHAR, sha256 VARCHAR, payload VARCHAR, seen_at VARCHAR, PRIMARY KEY (kayit_id, sha256))")
        db.execute("INSERT INTO livestock_versions VALUES ('bad-1', 'sha', '{not-json', '2026-12-10')")
        with pytest.raises(ValueError, match="Bozuk JSON"):
            read_version_payloads(db, "bad-1", strict=True)
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is False and integ["corrupt_json_versions"] == 1


# --- 5. Eşzamanlı Yazma, Atomik Rollback, İdempotency ---


def test_c05_concurrent_writes_same_archive_and_record(tmp_path):
    """Aynı arşiv ve aynı kayıt üzerinde eşzamanlı yazmalar veri kaybı olmadan tamamlanır."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    base_src = tmp_path / "base.jsonl"
    _write_jsonl(base_src, [_make_record("shared-1", deger="10")])
    persist(archive, base_src, now="2026-12-10T00:00:00+00:00")

    def worker(i: int):
        f = tmp_path / f"w_{i}.jsonl"
        recs = [
            _make_record(f"w-{i}", deger=str(100 + i)),
            _make_record("shared-1", deger=str(1000 + i)),
        ]
        _write_jsonl(f, recs)
        return persist(archive, f, now=f"2026-12-10T01:00:0{i}+00:00")

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(worker, range(6)))

    assert len(results) == 6
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_records").fetchone()[0] == 7
        shared_versions = read_version_payloads(db, "shared-1")
        assert len(shared_versions) == 7  # 1 başlangıç + 6 eşzamanlı sürüm
        assert {p["deger"] for _, _, p, _ in shared_versions} == {"10", "1000", "1001", "1002", "1003", "1004", "1005"}
        assert verify_livestock_integrity(db)["ok"] is True


def test_h10_mid_transaction_error_rolls_back(tmp_path, monkeypatch):
    """Yazma ortasında hata oluşursa transaction tamamen geri alınır (ROLLBACK)."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [_make_record("ok-1", deger="10")])
    persist(archive, src)

    import app.hayvancilik_hazine as hh

    orig_insert = hh._insert_rows
    calls = {"n": 0}

    def boom(db, table, columns, rows, *, ignore_conflicts=False):
        calls["n"] += 1
        if table == "livestock_versions":
            raise RuntimeError("Simulated crash mid-transaction")
        return orig_insert(db, table, columns, rows, ignore_conflicts=ignore_conflicts)

    monkeypatch.setattr(hh, "_insert_rows", boom)
    src2 = tmp_path / "in2.jsonl"
    _write_jsonl(src2, [_make_record("ok-2", deger="20")])
    with pytest.raises(RuntimeError, match="Simulated crash"):
        persist(archive, src2)

    with duckdb.connect(str(archive), read_only=True) as db:
        # ok-2 geri alınmış olmalı (yarım yazım yok)
        assert db.execute("SELECT count(*) FROM livestock_records").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0] == 1
        assert verify_livestock_integrity(db)["ok"] is True


def test_h06_dedup_migration_idempotent(tmp_path):
    """deduplicate_livestock_versions tekrar çalıştırıldığında idempotenttir."""
    archive = tmp_path / "research.duckdb"
    _create_legacy_full_payload_db(archive, [_make_record("id-1", deger="1"), _make_record("id-2", deger="2")])
    r1 = deduplicate_livestock_versions(archive)
    r2 = deduplicate_livestock_versions(archive)
    assert r1["deduplicated"] == 2 and r1["unresolved_nulls"] == 0
    assert r2["deduplicated"] == 0 and r2["unresolved_nulls"] == 0
    with duckdb.connect(str(archive), read_only=True) as db:
        assert verify_livestock_integrity(db)["ok"] is True


def test_d06_multiple_records_same_payload_independent(tmp_path):
    """Farklı kayit_id'ler bağımsızdır; birinin silinmesi veya güncellenmesi diğerini etkilemez."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    a = _make_record("ind-a", deger="500")
    b = _make_record("ind-b", deger="500")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [a, b])
    persist(archive, src)

    with open_archive_db(str(archive)) as db:
        delete_canonical_record_safe(db, "ind-a")
        assert read_version_payloads(db, "ind-a")[0][2] == a
        assert read_version_payloads(db, "ind-b")[0][2] == b
        assert verify_livestock_integrity(db)["ok"] is True


# --- 6. Sunucu Eşitleme, Yedekleme/Geri Yükleme ve Rollback ---


def test_h05_server_sync_table_diff_and_merge(tmp_path):
    """tablo_farki / tablo_paketleri / tablo_birlestir tekilleştirilmiş NULL payload'ı kayıpsız taşır."""
    base_db = tmp_path / "base.duckdb"
    srv_db = tmp_path / "srv.duckdb"
    _create_empty_archive(base_db)
    src1 = tmp_path / "s1.jsonl"
    _write_jsonl(src1, [_make_record("sync-1", deger="10")])
    persist(base_db, src1, now="2026-12-10T01:00:00+00:00")
    shutil.copy2(base_db, srv_db)

    src2 = tmp_path / "s2.jsonl"
    _write_jsonl(src2, [_make_record("sync-2", deger="20"), _make_record("sync-1", deger="15")])
    persist(srv_db, src2, now="2026-12-10T02:00:00+00:00")

    fark = tablo_farki(base_db, srv_db)
    assert "livestock_records" in fark and "livestock_versions" in fark
    state = tmp_path / "state"
    tablo_paketleri(state, base_db, srv_db, "run-sync-1", "2026-12-21", "v1")
    for p in sorted((state / "outbox").glob("*.json.gz")):
        import gzip
        z = json.loads(gzip.open(p, "rt", encoding="utf-8").read())
        tablo_birlestir(z, base_db)

    with duckdb.connect(str(base_db), read_only=True) as db:
        vp = read_version_payloads(db)
        assert len(vp) == 3
        assert verify_livestock_integrity(db)["ok"] is True


def test_h11_rollback_to_pre_dedup_and_post_dedup_backup_restore(tmp_path):
    """Ö3: Tekilleştirme öncesi ve tekilleştirilmiş (NULL sürümlü) DB yedek/geri yükleme turu."""
    work_dir = tmp_path / "live"
    pre_bak_dir = tmp_path / "backup_pre"
    post_bak_dir = tmp_path / "backup_post"
    restore_dir = tmp_path / "restored_dedup"
    for d in (work_dir, pre_bak_dir, post_bak_dir, restore_dir):
        d.mkdir()

    archive = work_dir / "research.duckdb"
    r1_v1 = _make_record("rb-1", deger="11")
    r1_v2 = _make_record("rb-1", deger="19")
    r2_v1 = _make_record("rb-2", deger="22", kalem="koyun")
    _create_legacy_full_payload_db(archive, [r1_v1, r2_v1])
    # r1 için ek tarihsel sürüm (tam payload ile)
    p1_v2, s1_v2 = _canonical_payload_and_sha(r1_v2)
    with open_archive_db(str(archive)) as db:
        db.execute(
            "INSERT INTO livestock_versions (kayit_id, sha256, payload, seen_at) VALUES (?, ?, CAST(? AS JSON), ?)",
            ["rb-1", s1_v2, p1_v2, "2026-12-12T00:00:00+00:00"],
        )

    with duckdb.connect(str(archive), read_only=True) as db:
        expected_versions = {(kid, sha): obj for kid, sha, obj, _ in read_version_payloads(db)}
        assert len(expected_versions) == 3

    # 1. Tekilleştirme öncesi yedek + doğrulama
    shutil.copy2(archive, pre_bak_dir / "research.duckdb")
    (pre_bak_dir / "gaps-registry.json").write_text(json.dumps({"gaps": []}), encoding="utf-8")
    bv.manifest(pre_bak_dir)
    assert bv.verify(pre_bak_dir)["livestock_versions"] == 3

    # 2. Tekilleştir (2 kanonik eşleşme NULL, 1 eski tarihsel sürüm non-NULL kalır)
    res = deduplicate_livestock_versions(archive)
    assert res["deduplicated"] == 2
    assert res["remaining_nonnull"] == 1
    assert res["unresolved_nulls"] == 0

    # 3. NULL payload içeren tekilleştirilmiş DB'nin yedeği + manifest + verify
    shutil.copy2(archive, post_bak_dir / "research.duckdb")
    (post_bak_dir / "gaps-registry.json").write_text(json.dumps({"gaps": []}), encoding="utf-8")
    bv.manifest(post_bak_dir)
    assert bv.verify(post_bak_dir)["livestock_versions"] == 3

    # 4. Tekilleştirilmiş yedeği ayrı geçici DB'ye geri yükle ve COALESCE + SHA + JSON doğrula
    restored_dedup = restore_dir / "research_restored.duckdb"
    shutil.copy2(post_bak_dir / "research.duckdb", restored_dedup)
    with duckdb.connect(str(restored_dedup), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 2
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NOT NULL").fetchone()[0] == 1
        restored_versions = {
            (kid, sha): obj for kid, sha, obj, _ in read_version_payloads(db, strict=True, verify_hash=True)
        }
        assert restored_versions == expected_versions
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is True
        assert integ["orphan_versions_null"] == 0
        assert integ["unresolved_null_payloads"] == 0
        assert integ["hash_mismatches_records"] == 0
        assert integ["hash_mismatches_versions"] == 0

    # 5. Tekilleştirme öncesi yedekten canlı kopyaya geri dönüş (rollback)
    shutil.copy2(pre_bak_dir / "research.duckdb", archive)
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 0
        rolled_back = {(kid, sha): obj for kid, sha, obj, _ in read_version_payloads(db, strict=True, verify_hash=True)}
        assert rolled_back == expected_versions
        assert verify_livestock_integrity(db)["ok"] is True


def test_h12_isolated_dedup_compact_and_backup_restore_equivalence(tmp_path):
    """Ö3/D6: Sabit dış yol bağımlılığı olmadan izole geçici dizinde tekilleştirme + COPY FROM DATABASE + yedek geri yükleme."""
    archive = tmp_path / "research.duckdb"
    records = [_make_record(f"iso-{i:03d}", deger=str(100 + i), il="Konya" if i % 2 == 0 else "Ankara") for i in range(40)]
    _create_legacy_full_payload_db(archive, records)

    # Ek tablolar + tarihsel sürümler ekle (PK ve çoklu sürüm koruma kanıtı)
    with open_archive_db(str(archive)) as db:
        db.execute("CREATE TABLE aux_metrics (metric_id VARCHAR PRIMARY KEY, val INTEGER)")
        db.executemany("INSERT INTO aux_metrics VALUES (?, ?)", [(f"m-{i}", i * 10) for i in range(15)])
        for idx in range(5):
            hist = _make_record(f"iso-{idx:03d}", deger=str(900 + idx), il="Konya" if idx % 2 == 0 else "Ankara")
            hp, hs = _canonical_payload_and_sha(hist)
            db.execute(
                "INSERT INTO livestock_versions (kayit_id, sha256, payload, seen_at) VALUES (?, ?, CAST(? AS JSON), ?)",
                [hist["kayit_id"], hs, hp, "2026-12-15T00:00:00+00:00"],
            )

    with duckdb.connect(str(archive), read_only=True) as db:
        before_tables = sorted(r[0] for r in db.execute("SELECT table_name FROM duckdb_tables() WHERE schema_name='main'").fetchall())
        before_counts = {t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in before_tables}
        before_pks = db.execute(
            "SELECT table_name, constraint_column_names FROM duckdb_constraints() "
            "WHERE schema_name='main' AND constraint_type='PRIMARY KEY' ORDER BY table_name"
        ).fetchall()
        before_eff = db.execute(
            "SELECT md5(string_agg(kayit_id || '|' || sha256 || '|' || CAST(payload AS VARCHAR), '\n' ORDER BY kayit_id, sha256)) "
            "FROM livestock_versions"
        ).fetchone()[0]
        before_map = {(k, s): o for k, s, o, _ in read_version_payloads(db, strict=True, verify_hash=True)}

    res = deduplicate_livestock_versions(archive)
    assert res["deduplicated"] == 40
    assert res["remaining_nonnull"] == 5
    assert res["unresolved_nulls"] == 0
    assert res["skipped_content_mismatch"] == 0

    # COPY FROM DATABASE kompaksiyonu
    shrink_if_large(archive, limit=1)

    # Tekilleştirilmiş + sıkıştırılmış DB'nin ayrı geçici DB'ye yedek/geri yükleme turu
    restored = tmp_path / "restored_compacted.duckdb"
    shutil.copy2(archive, restored)

    with duckdb.connect(str(restored), read_only=True) as db:
        after_tables = sorted(r[0] for r in db.execute("SELECT table_name FROM duckdb_tables() WHERE schema_name='main'").fetchall())
        assert after_tables == before_tables
        after_counts = {t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in after_tables}
        assert after_counts == before_counts
        after_pks = db.execute(
            "SELECT table_name, constraint_column_names FROM duckdb_constraints() "
            "WHERE schema_name='main' AND constraint_type='PRIMARY KEY' ORDER BY table_name"
        ).fetchall()
        assert after_pks == before_pks
        after_eff = db.execute(
            "SELECT md5(string_agg(v.kayit_id || '|' || v.sha256 || '|' || CAST(COALESCE(v.payload, r.payload) AS VARCHAR), '\n' ORDER BY v.kayit_id, v.sha256)) "
            "FROM livestock_versions v LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256"
        ).fetchone()[0]
        assert after_eff == before_eff
        after_map = {(k, s): o for k, s, o, _ in read_version_payloads(db, strict=True, verify_hash=True)}
        assert after_map == before_map
        integ = verify_livestock_integrity(db)
        assert integ["ok"] is True
        assert integ["null_version_payloads"] == 40
        assert integ["orphan_versions_null"] == 0
        assert integ["unresolved_null_payloads"] == 0


def test_c06_panel_and_report_readers_after_dedup(tmp_path):
    """API/panel/rapor okuyucuları (sistem_paneli, hazine_duzen, ozet) tekilleştirme sonrası hatasız çalışır."""
    archive = tmp_path / "research.duckdb"
    r1 = _make_record("pr-1", deger="120")
    r2 = _make_record("pr-2", deger="240", kalem="koyun")
    _create_legacy_full_payload_db(archive, [r1, r2])
    deduplicate_livestock_versions(archive)

    # 1. ozet() API/CLI okuyucu
    o = ozet(archive)
    assert o["toplam"] == 2 and o["sayilan"] == 2

    # 2. app/hazine_duzen._tablo_satirlari (rapor/sınıflama tarayıcısı)
    from app.hazine_duzen import _tablo_satirlari
    with duckdb.connect(str(archive), read_only=True) as db:
        rows = list(_tablo_satirlari(db))
        lv_rows = [x for x in rows if x.get("_depo") == "livestock_versions"]
        lr_rows = [x for x in rows if x.get("_depo") == "livestock_records"]
        assert len(lv_rows) == 2 and len(lr_rows) == 2
        assert all("_hata" not in x for x in lv_rows + lr_rows)
        # 3. sistem_paneli tablo_satir sorgusu
        counts = {
            t: db.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
            for (t,) in db.execute(
                "SELECT table_name FROM duckdb_tables() WHERE schema_name='main' ORDER BY 1"
            ).fetchall()
        }
        assert counts["livestock_records"] == 2
        assert counts["livestock_versions"] == 2


# --- 7. Ö1: Veritabanları Arası Aktarım (tablo_farki / tablo_birlestir) ---


def test_o1_same_kayit_id_different_canonical_sha_materializes_and_no_overwrite(tmp_path):
    """Ö1: Hedefte aynı kayit_id farklı kanonik SHA ile varsa tablo_farki gerçek payload'ı materyalize eder ve hedefi ezmez."""
    taban_db = tmp_path / "taban.duckdb"
    guncel_db = tmp_path / "guncel.duckdb"
    _create_empty_archive(taban_db)
    _create_empty_archive(guncel_db)

    rec_target = _make_record("o1-diff", deger="100")
    rec_source = _make_record("o1-diff", deger="250")
    s_t = tmp_path / "t.jsonl"
    s_g = tmp_path / "g.jsonl"
    _write_jsonl(s_t, [rec_target])
    _write_jsonl(s_g, [rec_source])
    persist(taban_db, s_t, now="2026-12-10T01:00:00+00:00")
    persist(guncel_db, s_g, now="2026-12-11T01:00:00+00:00")

    # tablo_farki kaynakta NULL olan livestock_versions satırını hedef SHA farklı olduğu için materyalize etmeli
    fark = tablo_farki(taban_db, guncel_db)
    assert "livestock_versions" in fark
    _, _, lv_rows = fark["livestock_versions"]
    assert len(lv_rows) == 1
    assert lv_rows[0]["payload"] is not None
    assert json.loads(lv_rows[0]["payload"]) == rec_source

    state = tmp_path / "state"
    tablo_paketleri(state, taban_db, guncel_db, "o1-diff-run", "2026-12-21", "v1")
    from app.toplama_paketi import kutudakiler

    for z in kutudakiler(state)[0]:
        tablo_birlestir(z, taban_db)

    with duckdb.connect(str(taban_db), read_only=True) as db:
        # Hedefteki mevcut kanonik kayıt ezilmemeli
        canon_deger = db.execute("SELECT deger FROM livestock_records WHERE kayit_id = 'o1-diff'").fetchone()[0]
        assert canon_deger == "100"
        vp = read_version_payloads(db, "o1-diff", strict=True, verify_hash=True)
        assert {p["deger"] for _, _, p, _ in vp} == {"100", "250"}
        assert verify_livestock_integrity(db)["ok"] is True


def test_o1_target_missing_canonical_record_rejects_null_and_recovers_with_source(tmp_path):
    """Ö1: Hedefte kanonik kayıt yoksa NULL payload reddedilir; kaynak_arsiv verilirse payload geri kazanılır."""
    src_db = tmp_path / "src.duckdb"
    tgt_db = tmp_path / "tgt.duckdb"
    _create_empty_archive(src_db)
    _create_empty_archive(tgt_db)

    rec = _make_record("o1-miss", deger="77")
    s_in = tmp_path / "in.jsonl"
    _write_jsonl(s_in, [rec])
    persist(src_db, s_in, now="2026-12-10T01:00:00+00:00")
    _, sha = _canonical_payload_and_sha(rec)

    from app.toplama_paketi import zarf

    pkt = zarf(
        "hayvancilik",
        "tablo:livestock_versions@t1#0",
        [{"kayit_id": "o1-miss", "sha256": sha, "payload": None, "seen_at": "2026-12-10T01:00:00+00:00"}],
        "2026-12-21",
        "CC-BY-4.0",
        "v1",
        ek={
            "tablo": "livestock_versions",
            "ddl": "CREATE TABLE livestock_versions(kayit_id VARCHAR, sha256 VARCHAR, payload JSON, seen_at VARCHAR, PRIMARY KEY(kayit_id, sha256))",
            "sutunlar": ["kayit_id", "sha256", "payload", "seen_at"],
        },
    )

    # 1. Kaynak arşiv olmadan hedefte kanonik kayıt yok -> ValueError + rollback (tablo/satır kalmaz)
    with pytest.raises(ValueError, match="hedefte kanonik kayıt yok"):
        tablo_birlestir(pkt, tgt_db)
    with duckdb.connect(str(tgt_db), read_only=True) as db:
        assert "livestock_versions" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}

    # 2. kaynak_arsiv verildiğinde gerçek payload kaynak DB'den materyalize edilerek aktarılır
    res = tablo_birlestir(pkt, tgt_db, kaynak_arsiv=src_db)
    assert res["yeni"] == 1
    with duckdb.connect(str(tgt_db), read_only=True) as db:
        raw_p = db.execute("SELECT CAST(payload AS VARCHAR) FROM livestock_versions WHERE kayit_id = 'o1-miss'").fetchone()[0]
        assert json.loads(raw_p) == rec


def test_o1_unresolvable_record_rolls_back_atomically(tmp_path):
    """Ö1: Paket içinde tek bir çözümlenemeyen/çelişkili NULL kayıt varsa tüm birleştirme geri alınır."""
    tgt_db = tmp_path / "tgt.duckdb"
    _create_empty_archive(tgt_db)
    rec_ok = _make_record("o1-ok", deger="10")
    rec_other = _make_record("o1-conflict", deger="20")
    s1 = tmp_path / "s1.jsonl"
    _write_jsonl(s1, [rec_ok, rec_other])
    persist(tgt_db, s1, now="2026-12-10T01:00:00+00:00")

    rec_new_valid = _make_record("o1-ok", deger="15")
    p_valid, s_valid = _canonical_payload_and_sha(rec_new_valid)

    from app.toplama_paketi import zarf

    pkt = zarf(
        "hayvancilik",
        "tablo:livestock_versions@t2#0",
        [
            {"kayit_id": "o1-ok", "sha256": s_valid, "payload": p_valid, "seen_at": "2026-12-11T00:00:00+00:00"},
            {"kayit_id": "o1-conflict", "sha256": "deadbeef" * 8, "payload": None, "seen_at": "2026-12-11T00:00:00+00:00"},
        ],
        "2026-12-21",
        "CC-BY-4.0",
        "v1",
        ek={
            "tablo": "livestock_versions",
            "ddl": "CREATE TABLE livestock_versions(kayit_id VARCHAR, sha256 VARCHAR, payload JSON, seen_at VARCHAR, PRIMARY KEY(kayit_id, sha256))",
            "sutunlar": ["kayit_id", "sha256", "payload", "seen_at"],
        },
    )

    with pytest.raises(ValueError, match="hedef kanonik SHA farklı"):
        tablo_birlestir(pkt, tgt_db)

    # İlk geçerli satır (o1-ok, deger=15) dahil hiçbir kısmi yazım kalmamış olmalı
    with duckdb.connect(str(tgt_db), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0] == 2
        assert verify_livestock_integrity(db)["ok"] is True

    # Kaynak DB'nin kendisinde yetim NULL varsa tablo_farki da açık ValueError fırlatmalı
    bad_src = tmp_path / "bad_src.duckdb"
    shutil.copy2(tgt_db, bad_src)
    with open_archive_db(str(bad_src)) as db:
        db.execute(
            "INSERT INTO livestock_versions VALUES ('o1-orphan', 'badsha', NULL, '2026-12-12T00:00:00+00:00')"
        )
    with pytest.raises(ValueError, match="Çözümlenemeyen NULL"):
        tablo_farki(tgt_db, bad_src)


# --- 8. Ö2: Parquet Dışa Aktarma ve Geri Yükleme (app/hazine_store.py) ---


def test_o2_parquet_roundtrip_pre_and_post_dedup_and_multiple_versions(tmp_path):
    """Ö2: Tekilleştirme öncesi, sonrası ve çoklu tarihsel sürümlerde Parquet aktarımı/geri yükleme eksiksizdir."""
    from app import hazine_store as hs

    archive = tmp_path / "research.duckdb"
    r1_v1 = _make_record("pq-1", deger="100")
    r1_v2 = _make_record("pq-1", deger="150")
    r1_v3 = _make_record("pq-1", deger="200")
    r2_v1 = _make_record("pq-2", deger="300", kalem="koyun")
    _create_legacy_full_payload_db(archive, [r1_v1, r2_v1])
    with open_archive_db(str(archive)) as db:
        for rec, ts in ((r1_v2, "2026-12-12T00:00:00+00:00"), (r1_v3, "2026-12-13T00:00:00+00:00")):
            p, s = _canonical_payload_and_sha(rec)
            db.execute(
                "INSERT INTO livestock_versions VALUES (?, ?, CAST(? AS JSON), ?)",
                [rec["kayit_id"], s, p, ts],
            )

    with duckdb.connect(str(archive), read_only=True) as db:
        expected_map = {(k, s): o for k, s, o, _ in read_version_payloads(db, strict=True, verify_hash=True)}
        assert len(expected_map) == 4

    # 1. Tekilleştirme öncesi Parquet export/restore
    pre_store = tmp_path / "store_pre"
    pre_restored = tmp_path / "restored_pre.duckdb"
    hs.yaz(archive, pre_store, ad="research")
    hs.kur(pre_store, pre_restored, "research")
    assert hs.dogrula(archive, pre_store, ad="research") == []
    assert hs.dogrula(pre_restored, pre_store, ad="research") == []
    with duckdb.connect(str(pre_restored), read_only=True) as db:
        pre_map = {(k, s): o for k, s, o, _ in read_version_payloads(db, strict=True, verify_hash=True)}
        assert pre_map == expected_map
        assert verify_livestock_integrity(db)["ok"] is True

    # 2. Tekilleştirme sonrası (NULL payload'lı) Parquet export/restore
    res = deduplicate_livestock_versions(archive)
    assert res["deduplicated"] == 2
    assert res["remaining_nonnull"] == 2

    post_store = tmp_path / "store_post"
    post_restored = tmp_path / "restored_post.duckdb"
    hs.yaz(archive, post_store, ad="research")

    # Parquet dosyasında hiç NULL payload olmamalı (COALESCE ile deterministik çözümlenmiş)
    pq_file = post_store / "research" / "livestock_versions.parquet"
    with duckdb.connect() as db:
        pq_nulls = db.execute(f"SELECT count(*) FROM read_parquet('{pq_file.as_posix()}') WHERE payload IS NULL").fetchone()[0]
        pq_total = db.execute(f"SELECT count(*) FROM read_parquet('{pq_file.as_posix()}')").fetchone()[0]
        assert pq_nulls == 0
        assert pq_total == 4

    hs.kur(post_store, post_restored, "research")
    assert hs.dogrula(archive, post_store, ad="research") == []
    assert hs.dogrula(post_restored, post_store, ad="research") == []
    with duckdb.connect(str(post_restored), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_records").fetchone()[0] == 2
        assert db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0] == 4
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 0
        post_map = {(k, s): o for k, s, o, _ in read_version_payloads(db, strict=True, verify_hash=True)}
        assert post_map == expected_map
        assert verify_livestock_integrity(db)["ok"] is True


def test_o2_parquet_rejects_sha_mismatch_and_corrupt_or_missing_payload(tmp_path):
    """Ö2: Kanonik/sürüm SHA uyuşmazlığı veya bozuk/eksik payload Parquet yazma ve kurmada reddedilir."""
    from app import hazine_store as hs

    # A. Kanonik SHA uyuşmazlığı -> yaz reddeder
    db_sha = tmp_path / "bad_sha.duckdb"
    _create_legacy_full_payload_db(db_sha, [_make_record("pq-bad-1", deger="50")])
    with open_archive_db(str(db_sha)) as db:
        db.execute("UPDATE livestock_records SET sha256 = '0000' WHERE kayit_id = 'pq-bad-1'")
    with pytest.raises(ValueError, match="SHA uyuşmazlığı"):
        hs.yaz(db_sha, tmp_path / "store_bad_sha", ad="research")

    # B. Sürüm SHA uyuşmazlığı -> yaz reddeder
    db_vsha = tmp_path / "bad_vsha.duckdb"
    _create_legacy_full_payload_db(db_vsha, [_make_record("pq-bad-2", deger="60")])
    with open_archive_db(str(db_vsha)) as db:
        db.execute("UPDATE livestock_versions SET sha256 = '1111' WHERE kayit_id = 'pq-bad-2'")
    with pytest.raises(ValueError):
        hs.yaz(db_vsha, tmp_path / "store_bad_vsha", ad="research")

    # C. Eksik/çözümlenemeyen NULL payload -> yaz reddeder
    db_null = tmp_path / "bad_null.duckdb"
    _create_legacy_full_payload_db(db_null, [_make_record("pq-bad-3", deger="70")])
    with open_archive_db(str(db_null)) as db:
        db.execute("INSERT INTO livestock_versions VALUES ('pq-bad-3', 'orphan-sha', NULL, '2026-12-12T00:00:00+00:00')")
    with pytest.raises(ValueError):
        hs.yaz(db_null, tmp_path / "store_bad_null", ad="research")

    # D. Bozuk JSON (dict olmayan) payload -> yaz reddeder
    db_corrupt = tmp_path / "bad_json.duckdb"
    _create_legacy_full_payload_db(db_corrupt, [_make_record("pq-bad-4", deger="80")])
    with open_archive_db(str(db_corrupt)) as db:
        db.execute("UPDATE livestock_records SET payload = CAST('[]' AS JSON) WHERE kayit_id = 'pq-bad-4'")
    with pytest.raises(ValueError):
        hs.yaz(db_corrupt, tmp_path / "store_bad_json", ad="research")


# --- 9. Ö4: Kanonik Kayıt Güncelleme Güvenliği (update_canonical_record_safe) ---


def test_o4_update_rejects_old_payload_sha_mismatch(tmp_path):
    """Ö4: Güncelleme öncesi eski kanonik payload ile eski SHA uyuşmazsa güncelleme engellenir."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    r1 = _make_record("o4-bad", deger="10")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [r1])
    persist(archive, src)

    with open_archive_db(str(archive)) as db:
        db.execute("UPDATE livestock_records SET sha256 = 'corrupted_sha' WHERE kayit_id = 'o4-bad'")
        r2 = _make_record("o4-bad", deger="20")
        with pytest.raises(ValueError, match="hash-içerik tutarsız"):
            update_canonical_record_safe(db, "o4-bad", r2)
        # Eski kayıt değişmemiş olmalı
        assert db.execute("SELECT deger FROM livestock_records WHERE kayit_id = 'o4-bad'").fetchone()[0] == "10"


def test_o4_update_logical_key_change_and_historical_versions_preserved(tmp_path):
    """Ö4: Geçerli kanonik güncelleme logical_key değişikliğini uygular ve tarihsel sürümleri korur."""
    from app.hayvancilik_hazine import logical_key

    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("o4-lk", deger="100", il="Konya", kalem="sığır")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src, now="2026-12-10T00:00:00+00:00")

    v2 = _make_record("o4-lk", deger="125", il="Ankara", kalem="sığır")
    v3 = _make_record("o4-lk", deger="150", il="Ankara", kalem="koyun")
    with open_archive_db(str(archive)) as db:
        r1 = update_canonical_record_safe(db, "o4-lk", v2, now="2026-12-11T00:00:00+00:00")
        assert r1["updated"] is True
        assert r1["logical_key_updated"] is True
        assert r1["logical_key"] == logical_key(v2)
        assert db.execute("SELECT logical_key FROM livestock_identity WHERE kayit_id = 'o4-lk'").fetchone()[0] == logical_key(v2)

        r2 = update_canonical_record_safe(db, "o4-lk", v3, now="2026-12-12T00:00:00+00:00")
        assert r2["updated"] is True
        assert r2["logical_key_updated"] is True
        assert db.execute("SELECT logical_key FROM livestock_identity WHERE kayit_id = 'o4-lk'").fetchone()[0] == logical_key(v3)

        # Tüm 3 tarihsel sürüm birebir (eski il/kalem değerleriyle) korunmuş olmalı
        vp = read_version_payloads(db, "o4-lk", strict=True, verify_hash=True)
        assert len(vp) == 3
        assert {(p["il"], p["kalem"], p["deger"]) for _, _, p, _ in vp} == {
            ("Konya", "sığır", "100"),
            ("Ankara", "sığır", "125"),
            ("Ankara", "koyun", "150"),
        }
        assert verify_livestock_integrity(db)["ok"] is True


# --- 10. Ö5 & D1/D2: İşlem Güvenliği, Hata Enjeksiyonu ve Rollback ---


class _FaultInjectingDB:
    """Belirli bir SQL ifadesinde işlem ortası istisnası enjekte eden test vekili."""

    def __init__(self, real_db, fail_when):
        self._db = real_db
        self._fail_when = fail_when
        self.triggered = False

    def execute(self, sql, *args, **kwargs):
        if not self.triggered and self._fail_when(sql):
            self.triggered = True
            raise RuntimeError("Injected mid-transaction failure")
        return self._db.execute(sql, *args, **kwargs)

    def executemany(self, sql, *args, **kwargs):
        if not self.triggered and self._fail_when(sql):
            self.triggered = True
            raise RuntimeError("Injected mid-transaction failure")
        return self._db.executemany(sql, *args, **kwargs)

    def __getattr__(self, name):
        return getattr(self._db, name)


def test_o5_deduplicate_mid_transaction_error_rolls_back_and_releases_lock(tmp_path, monkeypatch):
    """Ö5: deduplicate_livestock_versions UPDATE sonrası hata verirse ROLLBACK yapar ve kilidi serbest bırakır."""
    from contextlib import contextmanager
    import app.hayvancilik_hazine as hh

    archive = tmp_path / "research.duckdb"
    _create_legacy_full_payload_db(archive, [_make_record("o5-d1", deger="10"), _make_record("o5-d2", deger="20")])

    orig_open = hh.open_archive_db
    proxy_holder = {}

    @contextmanager
    def faulty_open(path, *args, **kwargs):
        with orig_open(path, *args, **kwargs) as real_db:
            proxy = _FaultInjectingDB(real_db, lambda sql: "COALESCE(v.payload, r.payload) IS NULL" in sql)
            proxy_holder["p"] = proxy
            yield proxy

    monkeypatch.setattr(hh, "open_archive_db", faulty_open)
    with pytest.raises(RuntimeError, match="Injected mid-transaction failure"):
        deduplicate_livestock_versions(archive)
    assert proxy_holder["p"].triggered is True

    # ROLLBACK sonrası kısmi NULL kalmamış olmalı ve kilit serbest kalmış olmalı
    monkeypatch.setattr(hh, "open_archive_db", orig_open)
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 0
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NOT NULL").fetchone()[0] == 2
        assert verify_livestock_integrity(db)["ok"] is True

    # Kilit serbest olduğu için sonraki tekilleştirme hatasız tamamlanmalı
    res = deduplicate_livestock_versions(archive)
    assert res["deduplicated"] == 2


def test_o5_update_canonical_mid_transaction_error_rolls_back_and_releases_lock(tmp_path):
    """Ö5: update_canonical_record_safe işlem ortasında hata verirse tam ROLLBACK yapar ve kilidi bırakır."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("o5-u1", deger="10", il="Konya")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src)

    v2 = _make_record("o5-u1", deger="99", il="İzmir")
    with open_archive_db(str(archive)) as real_db:
        proxy = _FaultInjectingDB(real_db, lambda sql: "UPDATE livestock_identity" in sql)
        with pytest.raises(RuntimeError, match="Injected mid-transaction failure"):
            update_canonical_record_safe(proxy, "o5-u1", v2)
        assert proxy.triggered is True

    # Materyalize edilmiş sürüm, güncellenmiş kayıt veya güncellenmiş logical_key kalmamış olmalı
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT deger, il FROM livestock_records WHERE kayit_id = 'o5-u1'").fetchone() == ("10", "Konya")
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0] == 1
        assert verify_livestock_integrity(db)["ok"] is True

    # Kilit serbest: sonraki yazma çağrısı sorunsuz çalışmalı
    with open_archive_db(str(archive)) as db:
        res = update_canonical_record_safe(db, "o5-u1", v2)
        assert res["updated"] is True


def test_o5_delete_canonical_mid_transaction_error_rolls_back_and_releases_lock(tmp_path):
    """Ö5: delete_canonical_record_safe işlem ortasında hata verirse tam ROLLBACK yapar ve kilidi bırakır."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("o5-del", deger="55")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src)

    with open_archive_db(str(archive)) as real_db:
        proxy = _FaultInjectingDB(real_db, lambda sql: "DELETE FROM livestock_identity" in sql)
        with pytest.raises(RuntimeError, match="Injected mid-transaction failure"):
            delete_canonical_record_safe(proxy, "o5-del")
        assert proxy.triggered is True

    # Kanonik kayıt, kimlik ve NULL sürüm durumu tamamen eski hâlinde olmalı
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM livestock_records WHERE kayit_id = 'o5-del'").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM livestock_identity WHERE kayit_id = 'o5-del'").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0] == 1
        assert verify_livestock_integrity(db)["ok"] is True

    # Kilit serbest: sonraki silme sorunsuz çalışmalı
    with open_archive_db(str(archive)) as db:
        res = delete_canonical_record_safe(db, "o5-del")
        assert res["deleted"] is True and res["preserved_versions"] == 1


def test_d2_nested_open_transaction_raises_without_partial_write(tmp_path):
    """D2: Açık bir işlem içinden update/delete çağrısı TransactionException verir ve kısmi yazım bırakmaz."""
    archive = tmp_path / "research.duckdb"
    _create_empty_archive(archive)
    v1 = _make_record("d2-1", deger="10")
    src = tmp_path / "in.jsonl"
    _write_jsonl(src, [v1])
    persist(archive, src)

    with open_archive_db(str(archive)) as db:
        db.execute("BEGIN TRANSACTION")
        with pytest.raises(duckdb.TransactionException):
            update_canonical_record_safe(db, "d2-1", _make_record("d2-1", deger="20"))
        with pytest.raises(duckdb.TransactionException):
            delete_canonical_record_safe(db, "d2-1")
        db.execute("ROLLBACK")
        assert db.execute("SELECT deger FROM livestock_records WHERE kayit_id = 'd2-1'").fetchone()[0] == "10"
        assert db.execute("SELECT count(*) FROM livestock_versions WHERE kayit_id = 'd2-1'").fetchone()[0] == 1
        assert verify_livestock_integrity(db)["ok"] is True


def test_d1_deduplicate_strict_false_rejects_corrupt_json_but_skips_mismatch(tmp_path):
    """D1: strict=False bozuk JSON'da yine ValueError fırlatır, geçerli JSON uyuşmazlığını atlar."""
    archive = tmp_path / "research.duckdb"
    r1 = _make_record("d1-1", deger="10")
    _create_legacy_full_payload_db(archive, [r1])
    with open_archive_db(str(archive)) as db:
        db.execute("UPDATE livestock_versions SET payload = CAST('[]' AS JSON) WHERE kayit_id = 'd1-1'")
    with pytest.raises(ValueError, match="geçersiz JSON nesnesi"):
        deduplicate_livestock_versions(archive, strict=False)
