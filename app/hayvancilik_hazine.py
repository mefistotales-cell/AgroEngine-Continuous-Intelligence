"""Offline livestock archive import. Existing archive only; no publishing."""
from app.consistency import open_archive_db
import argparse
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from app.hayvancilik import gecerli
from app.kayit import anahtar

ROOT = Path(__file__).resolve().parents[1]
KAYITLAR = ROOT / "datasets/hayvancilik/kayitlar.jsonl"
SAYILAN_TURLER = ("olcum", "dis_kurum")
ALANLAR = ("kayit_id", "kaynak_url", "yayin_tarihi", "erisim_tarihi", "ulke", "il", "tur", "kalem",
           "gosterge", "donem", "deger", "birim", "kanit_duzeyi", "olcum_turu", "lisans", "koken_id", "bayrak")


def oku(path=KAYITLAR):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def logical_key(record):
    """Shared counting identity; preserve original source IDs and conflicting values."""
    key = anahtar(record["kaynak_url"], record.get("il") or record["ulke"],
                  record["kalem"], record["donem"], record["gosterge"])
    return json.dumps(key, ensure_ascii=False)


def _canonical_json(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _payload_matches_sha(raw_text, parsed_obj, expected_sha):
    """Ham veya kanonik JSON özetinin beklenen sha256 ile eşleştiğini doğrular."""
    if not expected_sha or not isinstance(raw_text, str):
        return False
    if _sha256_text(raw_text) == expected_sha:
        return True
    try:
        return _sha256_text(_canonical_json(parsed_obj)) == expected_sha
    except (TypeError, ValueError):
        return False


def _canonical_payload_and_sha(record):
    if not isinstance(record.get("kayit_id"), str) or not record["kayit_id"].strip():
        raise ValueError("Missing kayit_id")
    gecerli(record)
    if not Decimal(str(record["deger"])).is_finite():
        raise ValueError("Non-finite value")
    payload = _canonical_json(record)
    return payload, _sha256_text(payload)


def _insert_rows(db, table, columns, rows, *, ignore_conflicts=False):
    if not rows:
        return
    names = ", ".join(columns)
    schema = ", ".join(f"'{column}': 'VARCHAR'" for column in columns)
    conflict = " ON CONFLICT DO NOTHING" if ignore_conflicts else ""
    with TemporaryDirectory() as folder:
        batch = Path(folder) / "records.jsonl"
        with batch.open("w", encoding="utf-8") as output:
            for row in rows:
                record = dict(zip(columns, row, strict=True))
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
        db.execute(f"INSERT INTO {table} ({names}) SELECT {names} "
                   f"FROM read_json(?, format='newline_delimited', columns={{{schema}}}){conflict}",
                   [str(batch)])


def persist(archive, path=KAYITLAR, now=None):
    """Insert new identities; preserve changed existing identities.

    Tek kanonik payload sözleşmesi (Seçenek 1):
    - Yeni kayıtta (v.sha256 == r.sha256 ve içerik birebir aynı) kanonik JSON yalnızca
      livestock_records.payload sütununda tutulur; livestock_versions.payload = NULL yazılır.
    - Değişen tarihsel sürümde (v.sha256 != r.sha256) tam JSON doğrudan
      livestock_versions.payload sütununa yazılır; eski sürümler asla ezilmez.
    """
    if not Path(archive).is_file():
        raise FileNotFoundError(archive)
    now = now or datetime.now(timezone.utc).isoformat()
    rows = []
    for record in oku(path):
        payload, digest = _canonical_payload_and_sha(record)
        rows.append([str(record[a]) if record.get(a) is not None else None for a in ALANLAR]
                    + [payload, digest, now])
    identities = [(row[0], logical_key(json.loads(row[-3]))) for row in rows]
    ids = [row[0] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate kayit_id")
    columns = ", ".join(a + " VARCHAR" + (" PRIMARY KEY" if a == "kayit_id" else "") for a in ALANLAR)
    with open_archive_db(str(archive)) as db:
        db.execute("BEGIN TRANSACTION")
        try:
            db.execute("CREATE TABLE IF NOT EXISTS livestock_records (" + columns
                       + ", payload JSON, sha256 VARCHAR, first_seen VARCHAR)")
            db.execute("CREATE TABLE IF NOT EXISTS livestock_versions (kayit_id VARCHAR, sha256 VARCHAR, payload JSON, seen_at VARCHAR, PRIMARY KEY (kayit_id, sha256))")
            old = dict(db.execute("SELECT kayit_id, sha256 FROM livestock_records").fetchall())
            new = [row for row in rows if row[0] not in old]
            known_versions = set(db.execute("SELECT kayit_id, sha256 FROM livestock_versions").fetchall())
            versions = [
                (row[0], row[-2], None if row[0] not in old else row[-3], now)
                for row in rows
                if old.get(row[0]) != row[-2] and (row[0], row[-2]) not in known_versions
            ]
            changed = sorted(kayit_id for kayit_id, _, _, _ in versions if kayit_id in old)
            _insert_rows(db, "livestock_records", ALANLAR + ("payload", "sha256", "first_seen"), new)
            _insert_rows(db, "livestock_versions", ("kayit_id", "sha256", "payload", "seen_at"),
                         versions, ignore_conflicts=True)
            total = db.execute("SELECT count(*) FROM livestock_records").fetchone()[0]
            db.execute("CREATE TABLE IF NOT EXISTS livestock_identity (kayit_id VARCHAR PRIMARY KEY, logical_key VARCHAR NOT NULL)")
            known_identities = {key for (key,) in db.execute("SELECT kayit_id FROM livestock_identity").fetchall()}
            new_identities = [identity for identity in identities if identity[0] not in known_identities]
            _insert_rows(db, "livestock_identity", ("kayit_id", "logical_key"), new_identities)
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
    return {"gelen": len(rows), "yeni": len(new), "degisen": len(changed),
            "degisen_ornek": changed[:20], "toplam": total}


def read_version_payloads(db, kayit_id=None, *, strict=True, verify_hash=True):
    """Tekilleştirilmiş veya eski livestock_versions satırlarını kayıpsız ve doğrulamalı okur.

    COALESCE(v.payload, r.payload) yalnızca exact kayıt ilişkisi (r.kayit_id = v.kayit_id)
    ve hash eşleşmesi (r.sha256 = v.sha256) doğrulandıktan sonra uygulanır.
    strict=True iken ebeveynsiz NULL payload, eksik/bozuk JSON veya hash-içerik uyuşmazlığı
    durumunda sessiz NULL/boş nesne döndürmez; ValueError fırlatır.
    """
    sql = (
        "SELECT v.kayit_id, v.sha256, CAST(v.payload AS VARCHAR) AS v_payload, "
        "CAST(r.payload AS VARCHAR) AS r_payload, r.kayit_id AS r_kid, r.sha256 AS r_sha, v.seen_at "
        "FROM livestock_versions v "
        "LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256 "
    )
    params = []
    if kayit_id is not None:
        sql += "WHERE v.kayit_id = ? "
        params.append(kayit_id)
    sql += "ORDER BY v.kayit_id, v.seen_at, v.sha256"
    rows = db.execute(sql, params).fetchall()
    out = []
    for kid, v_sha, v_raw, r_raw, r_kid, r_sha, seen in rows:
        if v_raw is not None:
            raw = v_raw
        else:
            if r_kid is None or r_sha != v_sha or r_raw is None:
                if strict:
                    raise ValueError(f"Çözümlenemeyen NULL payload (ebeveyn eksik veya hash uyuşmaz): kayit_id={kid}, sha256={v_sha}")
                out.append((kid, v_sha, None, seen))
                continue
            raw = r_raw
        if not isinstance(raw, str) or not raw.strip():
            if strict:
                raise ValueError(f"Boş payload: kayit_id={kid}, sha256={v_sha}")
            out.append((kid, v_sha, None, seen))
            continue
        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError) as exc:
            if strict:
                raise ValueError(f"Bozuk JSON payload: kayit_id={kid}, sha256={v_sha}") from exc
            out.append((kid, v_sha, None, seen))
            continue
        if not isinstance(parsed, dict) or not parsed:
            if strict:
                raise ValueError(f"Geçersiz veya boş JSON nesnesi: kayit_id={kid}, sha256={v_sha}")
            out.append((kid, v_sha, None, seen))
            continue
        if verify_hash and not _payload_matches_sha(raw, parsed, v_sha):
            if strict:
                raise ValueError(f"Hash-içerik uyuşmazlığı: kayit_id={kid}, sha256={v_sha}")
            out.append((kid, v_sha, None, seen))
            continue
        out.append((kid, v_sha, parsed, seen))
    return out


def verify_livestock_integrity(db):
    """livestock_records ve livestock_versions tablolarında tam veri sözleşmesi denetimi yapar."""
    tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if not {"livestock_records", "livestock_versions"} <= tables:
        return {"ok": True, "tables_present": False}

    records_count = db.execute("SELECT count(*) FROM livestock_records").fetchone()[0]
    versions_count = db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0]
    null_version_payloads = db.execute("SELECT count(*) FROM livestock_versions WHERE payload IS NULL").fetchone()[0]
    nonnull_version_payloads = versions_count - null_version_payloads

    unresolved_nulls = db.execute("""
        SELECT count(*) FROM livestock_versions v
        LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256
        WHERE COALESCE(v.payload, r.payload) IS NULL
    """).fetchone()[0]

    orphan_versions_null = db.execute("""
        SELECT count(*) FROM livestock_versions v
        LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id
        WHERE r.kayit_id IS NULL AND v.payload IS NULL
    """).fetchone()[0]

    orphan_versions_materialized = db.execute("""
        SELECT count(*) FROM livestock_versions v
        LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id
        WHERE r.kayit_id IS NULL AND v.payload IS NOT NULL
    """).fetchone()[0]

    corrupt_json_records = 0
    hash_mismatches_records = 0
    rec_map = {}
    for kid, r_sha, r_raw in db.execute(
        "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM livestock_records"
    ).fetchall():
        if r_raw is None or not str(r_raw).strip():
            corrupt_json_records += 1
            continue
        try:
            r_obj = json.loads(r_raw)
        except (TypeError, ValueError):
            corrupt_json_records += 1
            continue
        if not isinstance(r_obj, dict):
            corrupt_json_records += 1
            continue
        rec_map[kid] = (r_sha, r_raw, r_obj)
        if not _payload_matches_sha(r_raw, r_obj, r_sha):
            hash_mismatches_records += 1

    corrupt_json_versions = 0
    hash_mismatches_versions = 0
    hash_equal_content_diff = 0
    for kid, v_sha, v_raw in db.execute(
        "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM livestock_versions"
    ).fetchall():
        if v_raw is None:
            parent = rec_map.get(kid)
            if parent is None or parent[0] != v_sha:
                continue
            if not _payload_matches_sha(parent[1], parent[2], v_sha):
                hash_mismatches_versions += 1
            continue
        try:
            v_obj = json.loads(v_raw)
        except (TypeError, ValueError):
            corrupt_json_versions += 1
            continue
        if not isinstance(v_obj, dict):
            corrupt_json_versions += 1
            continue
        if not _payload_matches_sha(v_raw, v_obj, v_sha):
            hash_mismatches_versions += 1
        parent = rec_map.get(kid)
        if parent is not None and parent[0] == v_sha and parent[2] != v_obj:
            hash_equal_content_diff += 1

    ok = (
        unresolved_nulls == 0
        and orphan_versions_null == 0
        and corrupt_json_records == 0
        and corrupt_json_versions == 0
        and hash_mismatches_records == 0
        and hash_mismatches_versions == 0
        and hash_equal_content_diff == 0
    )
    return {
        "ok": ok,
        "tables_present": True,
        "records_count": records_count,
        "versions_count": versions_count,
        "null_version_payloads": null_version_payloads,
        "nonnull_version_payloads": nonnull_version_payloads,
        "unresolved_null_payloads": unresolved_nulls,
        "orphan_versions_null": orphan_versions_null,
        "orphan_versions_materialized": orphan_versions_materialized,
        "corrupt_json_records": corrupt_json_records,
        "corrupt_json_versions": corrupt_json_versions,
        "hash_mismatches_records": hash_mismatches_records,
        "hash_mismatches_versions": hash_mismatches_versions,
        "hash_equal_content_diff": hash_equal_content_diff,
    }


def deduplicate_livestock_versions(archive, *, strict=True):
    """Mevcut arşivde livestock_records ile hem hash hem gerçek JSON içeriği birebir eşleşen
    livestock_versions.payload değerlerini atomik işlem içinde NULL yapar.

    Hash eşleşmesi tek başına yeterli kabul edilmez: her aday satırda ayrıştırılmış JSON
    eşitliği ve sha256-içerik tutarlılığı doğrulanır. Bozuk JSON her modda ValueError fırlatır;
    geçerli JSON içeren hash/içerik uyuşmazlığında strict=True iken işlem geri alınır
    (ROLLBACK), strict=False iken uyuşmaz satır atlanır ve tam payload'ı korunur.
    """
    if not Path(archive).is_file():
        raise FileNotFoundError(archive)
    with open_archive_db(str(archive)) as db:
        tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if not {"livestock_records", "livestock_versions"} <= tables:
            return {
                "deduplicated": 0,
                "remaining_nonnull": 0,
                "total_versions": 0,
                "unresolved_nulls": 0,
                "skipped_content_mismatch": 0,
            }
        db.execute("BEGIN TRANSACTION")
        try:
            before_nonnull = db.execute(
                "SELECT count(*) FROM livestock_versions WHERE payload IS NOT NULL"
            ).fetchone()[0]
            candidates = db.execute("""
                SELECT v.kayit_id, v.sha256, CAST(v.payload AS VARCHAR), CAST(r.payload AS VARCHAR)
                FROM livestock_versions v
                INNER JOIN livestock_records r
                  ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256
                WHERE v.payload IS NOT NULL AND r.payload IS NOT NULL
            """).fetchall()
            eligible = []
            skipped_mismatch = []
            for kid, sha, v_raw, r_raw in candidates:
                try:
                    v_obj = json.loads(v_raw)
                    r_obj = json.loads(r_raw)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"Tekilleştirme öncesi bozuk JSON: kayit_id={kid}, sha256={sha}") from exc
                if not isinstance(v_obj, dict) or not isinstance(r_obj, dict):
                    raise ValueError(f"Tekilleştirme öncesi geçersiz JSON nesnesi: kayit_id={kid}, sha256={sha}")
                content_equal = (v_obj == r_obj)
                hash_valid = _payload_matches_sha(v_raw, v_obj, sha) and _payload_matches_sha(r_raw, r_obj, sha)
                if not content_equal or not hash_valid:
                    if strict:
                        raise ValueError(
                            f"Hash eşleşmesine rağmen payload/hash uyuşmazlığı: kayit_id={kid}, sha256={sha}"
                        )
                    skipped_mismatch.append((kid, sha))
                    continue
                eligible.append((kid, sha))

            if eligible:
                if len(eligible) == len(candidates) and not skipped_mismatch:
                    db.execute("""
                        UPDATE livestock_versions
                        SET payload = NULL
                        WHERE payload IS NOT NULL
                          AND EXISTS (
                              SELECT 1 FROM livestock_records r
                              WHERE r.kayit_id = livestock_versions.kayit_id
                                AND r.sha256 = livestock_versions.sha256
                                AND r.payload IS NOT NULL
                          )
                    """)
                else:
                    db.executemany(
                        "UPDATE livestock_versions SET payload = NULL WHERE kayit_id = ? AND sha256 = ?",
                        eligible,
                    )

            unresolved = db.execute("""
                SELECT count(*) FROM livestock_versions v
                LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256
                WHERE COALESCE(v.payload, r.payload) IS NULL
            """).fetchone()[0]
            if unresolved:
                raise ValueError(f"Tekilleştirme sonrası çözümlenemeyen NULL payload: {unresolved}")
            after_nonnull = db.execute(
                "SELECT count(*) FROM livestock_versions WHERE payload IS NOT NULL"
            ).fetchone()[0]
            total = db.execute("SELECT count(*) FROM livestock_versions").fetchone()[0]
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
    return {
        "deduplicated": before_nonnull - after_nonnull,
        "remaining_nonnull": after_nonnull,
        "total_versions": total,
        "unresolved_nulls": unresolved,
        "skipped_content_mismatch": len(skipped_mismatch),
    }


def update_canonical_record_safe(db, kayit_id, new_record, now=None):
    """Kanonik livestock_records kaydını tarihsel sürüm kaybı olmadan atomik olarak günceller.

    Önce eski kanonik payload ile eski sha256 eşleşmesi ve yeni payload-sha256 ilişkisi
    doğrulanır; eski sürümün NULL olan livestock_versions.payload değeri tek işlem içinde
    materyalize edilir, kanonik kayıt ve gerekiyorsa livestock_identity.logical_key güncellenir,
    yeni sürüm kaydedilir.

    Çağrı sözleşmesi: bağlantı open_archive_db / archive_write_lock altında açılmış olmalı ve
    önceden açık bir işlem içinde bulunmamalıdır (açık işlem varsa DuckDB TransactionException
    fırlatır; kısmi yazım oluşmaz).
    """
    if not isinstance(new_record, dict) or new_record.get("kayit_id") != kayit_id:
        raise ValueError("kayit_id uyuşmazlığı")
    payload, new_sha = _canonical_payload_and_sha(new_record)
    if not _payload_matches_sha(payload, new_record, new_sha):
        raise ValueError(f"Yeni kanonik payload-SHA ilişkisi doğrulanamadı: {kayit_id}")
    new_logical_key = logical_key(new_record)
    now = now or datetime.now(timezone.utc).isoformat()
    db.execute("BEGIN TRANSACTION")
    try:
        cur = db.execute(
            "SELECT sha256, CAST(payload AS VARCHAR) FROM livestock_records WHERE kayit_id = ?",
            [kayit_id],
        ).fetchone()
        if cur is None:
            raise KeyError(f"Kayıt bulunamadı: {kayit_id}")
        old_sha, old_payload = cur
        if old_payload is None or not str(old_payload).strip():
            raise ValueError(f"Kanonik kayıt payload'ı eksik/NULL: {kayit_id}")
        try:
            old_obj = json.loads(old_payload)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Kanonik kayıt payload'ı bozuk JSON: {kayit_id}") from exc
        if not isinstance(old_obj, dict) or not _payload_matches_sha(old_payload, old_obj, old_sha):
            raise ValueError(f"Kanonik kayıt hash-içerik tutarsız; güncelleme engellendi: {kayit_id}")
        if old_sha == new_sha:
            if old_obj != new_record:
                raise ValueError(f"Hash eşleşmesine rağmen içerik farklı: {kayit_id}")
            db.execute("COMMIT")
            return {"updated": False, "sha256": old_sha}
        # 1. Eski sürüm livestock_versions'ta NULL ise önce tam payload'ı materyalize et.
        db.execute(
            "UPDATE livestock_versions SET payload = CAST(? AS JSON) "
            "WHERE kayit_id = ? AND sha256 = ? AND payload IS NULL",
            [old_payload, kayit_id, old_sha],
        )
        # 2. Kanonik livestock_records satırını güncelle.
        set_cols = ", ".join(f"{a} = ?" for a in ALANLAR if a != "kayit_id")
        vals = [str(new_record[a]) if new_record.get(a) is not None else None for a in ALANLAR if a != "kayit_id"]
        db.execute(
            f"UPDATE livestock_records SET {set_cols}, payload = CAST(? AS JSON), sha256 = ? WHERE kayit_id = ?",
            [*vals, payload, new_sha, kayit_id],
        )
        # 3. Kimlik tablosu varsa logical_key alanını mevcut kimlik sözleşmesine göre güncelle.
        logical_key_updated = False
        tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if "livestock_identity" in tables:
            id_row = db.execute(
                "SELECT logical_key FROM livestock_identity WHERE kayit_id = ?",
                [kayit_id],
            ).fetchone()
            if id_row is None:
                db.execute(
                    "INSERT INTO livestock_identity (kayit_id, logical_key) VALUES (?, ?)",
                    [kayit_id, new_logical_key],
                )
                logical_key_updated = True
            elif id_row[0] != new_logical_key:
                db.execute(
                    "UPDATE livestock_identity SET logical_key = ? WHERE kayit_id = ?",
                    [new_logical_key, kayit_id],
                )
                logical_key_updated = True
        # 4. Yeni sürümü livestock_versions'a NULL payload (kanonik eşleşme) ile ekle.
        db.execute(
            "INSERT OR IGNORE INTO livestock_versions (kayit_id, sha256, payload, seen_at) VALUES (?, ?, NULL, ?)",
            [kayit_id, new_sha, now],
        )
        # 5. Çözümlenemeyen NULL kalmadığını doğrula.
        unresolved = db.execute("""
            SELECT count(*) FROM livestock_versions v
            LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256
            WHERE v.kayit_id = ? AND COALESCE(v.payload, r.payload) IS NULL
        """, [kayit_id]).fetchone()[0]
        if unresolved:
            raise ValueError(f"Güncelleme sonrası çözümlenemeyen NULL sürüm: {kayit_id}")
        db.execute("COMMIT")
        return {
            "updated": True,
            "old_sha256": old_sha,
            "new_sha256": new_sha,
            "logical_key_updated": logical_key_updated,
            "logical_key": new_logical_key,
        }
    except BaseException:
        db.execute("ROLLBACK")
        raise


def delete_canonical_record_safe(db, kayit_id, *, delete_identity=True):
    """Kanonik livestock_records kaydını tarihsel sürümleri kaybetmeden atomik olarak siler.

    Silme öncesi kanonik kayda bağlı tüm NULL payload'lı livestock_versions satırlarını
    tam JSON ile materyalize eder; herhangi bir NULL payload kalırsa silmeyi iptal eder
    (ROLLBACK). Böylece tarihsel sürümler kanonik kayıt silindikten sonra da birebir okunur.

    Çağrı sözleşmesi: bağlantı open_archive_db / archive_write_lock altında açılmış olmalı ve
    önceden açık bir işlem içinde bulunmamalıdır (açık işlem varsa DuckDB TransactionException
    fırlatır; kısmi yazım oluşmaz).
    """
    db.execute("BEGIN TRANSACTION")
    try:
        cur = db.execute(
            "SELECT sha256, CAST(payload AS VARCHAR) FROM livestock_records WHERE kayit_id = ?",
            [kayit_id],
        ).fetchone()
        if cur is None:
            raise KeyError(f"Silinecek kanonik kayıt bulunamadı: {kayit_id}")
        old_sha, old_payload = cur
        if old_payload is None or not str(old_payload).strip():
            raise ValueError(f"Kanonik kayıt payload'ı eksik/NULL; silme engellendi: {kayit_id}")
        try:
            old_obj = json.loads(old_payload)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Kanonik kayıt payload'ı bozuk JSON; silme engellendi: {kayit_id}") from exc
        if not isinstance(old_obj, dict) or not _payload_matches_sha(old_payload, old_obj, old_sha):
            raise ValueError(f"Kanonik kayıt hash-içerik tutarsız; silme engellendi: {kayit_id}")

        # 1. Bu kaydın kanonik hash'ine bağlı NULL payload'lı tüm sürümleri materyalize et.
        null_before = db.execute(
            "SELECT count(*) FROM livestock_versions WHERE kayit_id = ? AND sha256 = ? AND payload IS NULL",
            [kayit_id, old_sha],
        ).fetchone()[0]
        if null_before:
            db.execute(
                "UPDATE livestock_versions SET payload = CAST(? AS JSON) "
                "WHERE kayit_id = ? AND sha256 = ? AND payload IS NULL",
                [old_payload, kayit_id, old_sha],
            )

        # 2. Silme öncesi bu kayda ait başka herhangi bir NULL sürüm kalmadığını doğrula.
        remaining_null = db.execute(
            "SELECT count(*) FROM livestock_versions WHERE kayit_id = ? AND payload IS NULL",
            [kayit_id],
        ).fetchone()[0]
        if remaining_null:
            raise ValueError(
                f"Silme engellendi: {kayit_id} için materyalize edilemeyen {remaining_null} NULL sürüm var"
            )

        # 3. Kanonik kaydı (ve istenirse livestock_identity satırını) sil.
        db.execute("DELETE FROM livestock_records WHERE kayit_id = ?", [kayit_id])
        if delete_identity:
            tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
            if "livestock_identity" in tables:
                db.execute("DELETE FROM livestock_identity WHERE kayit_id = ?", [kayit_id])

        preserved = db.execute(
            "SELECT count(*) FROM livestock_versions WHERE kayit_id = ? AND payload IS NOT NULL",
            [kayit_id],
        ).fetchone()[0]
        db.execute("COMMIT")
        return {
            "deleted": True,
            "kayit_id": kayit_id,
            "materialized_versions": null_before,
            "preserved_versions": preserved,
        }
    except BaseException:
        db.execute("ROLLBACK")
        raise


def ozet(archive):
    with open_archive_db(str(archive), read_only=True) as db:
        if "livestock_records" not in {row[0] for row in db.execute("SHOW TABLES").fetchall()}:
            return {"toplam": 0, "olcum_turu": {}, "sayilan": 0}
        types = dict(db.execute("SELECT olcum_turu, count(*) FROM livestock_records GROUP BY 1").fetchall())
    return {"toplam": sum(types.values()), "olcum_turu": types,
            "sayilan": sum(value for key, value in types.items() if key in SAYILAN_TURLER)}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("komut", choices=["persist", "ozet"])
    parser.add_argument("--archive", required=True)
    parser.add_argument("--kayitlar", default=str(KAYITLAR))
    args = parser.parse_args(argv)
    result = persist(args.archive, args.kayitlar) if args.komut == "persist" else ozet(args.archive)
    print("HAYVANCILIK_HAZINE " + json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
