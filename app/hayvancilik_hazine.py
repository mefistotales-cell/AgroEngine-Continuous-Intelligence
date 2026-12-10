"""Offline livestock archive import. Existing archive only; no publishing."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from decimal import Decimal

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


def _insert_rows(db, target, rows, *, ignore_conflicts=False):
    if rows:
        values = ", ".join("unnest(?::VARCHAR[])" for _ in rows[0])
        conflict = " ON CONFLICT DO NOTHING" if ignore_conflicts else ""
        db.execute(f"INSERT INTO {target} SELECT {values}{conflict}",
                   [list(column) for column in zip(*rows, strict=True)])


def persist(archive, path=KAYITLAR, now=None):
    """Insert new identities; preserve changed existing identities."""
    import duckdb

    if not Path(archive).is_file():
        raise FileNotFoundError(archive)
    now = now or datetime.now(timezone.utc).isoformat()
    rows = []
    for record in oku(path):
        if not isinstance(record.get("kayit_id"), str) or not record["kayit_id"].strip():
            raise ValueError("Missing kayit_id")
        gecerli(record)
        if not Decimal(str(record['deger'])).is_finite():
            raise ValueError('Non-finite value')
        payload = json.dumps(record, ensure_ascii=False, sort_keys=True, allow_nan=False)
        rows.append([str(record[a]) if record.get(a) is not None else None for a in ALANLAR]
                    + [payload, hashlib.sha256(payload.encode()).hexdigest(), now])
    identities = [(row[0], logical_key(json.loads(row[-3]))) for row in rows]
    ids = [row[0] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate kayit_id")
    columns = ", ".join(a + " VARCHAR" + (" PRIMARY KEY" if a == "kayit_id" else "") for a in ALANLAR)
    with duckdb.connect(str(archive)) as db:
        db.execute("BEGIN TRANSACTION")
        db.execute("CREATE TABLE IF NOT EXISTS livestock_records (" + columns
                   + ", payload JSON, sha256 VARCHAR, first_seen VARCHAR)")
        db.execute("CREATE TABLE IF NOT EXISTS livestock_versions (kayit_id VARCHAR, sha256 VARCHAR, payload JSON, seen_at VARCHAR, PRIMARY KEY (kayit_id, sha256))")
        old = dict(db.execute("SELECT kayit_id, sha256 FROM livestock_records").fetchall())
        new = [row for row in rows if row[0] not in old]
        known_versions = set(db.execute("SELECT kayit_id, sha256 FROM livestock_versions").fetchall())
        versions = [(row[0], row[-2], row[-3], now) for row in rows
                    if old.get(row[0]) != row[-2] and (row[0], row[-2]) not in known_versions]
        changed = sorted(kayit_id for kayit_id, _, _, _ in versions if kayit_id in old)
        names = ", ".join(ALANLAR + ("payload", "sha256", "first_seen"))
        _insert_rows(db, f"livestock_records ({names})", new)
        _insert_rows(db, "livestock_versions", versions, ignore_conflicts=True)
        total = db.execute("SELECT count(*) FROM livestock_records").fetchone()[0]
        db.execute("CREATE TABLE IF NOT EXISTS livestock_identity (kayit_id VARCHAR PRIMARY KEY, logical_key VARCHAR NOT NULL)")
        _insert_rows(db, "livestock_identity", identities, ignore_conflicts=True)
        db.execute("COMMIT")
    return {"gelen": len(rows), "yeni": len(new), "degisen": len(changed),
            "degisen_ornek": changed[:20], "toplam": total}


def ozet(archive):
    import duckdb

    with duckdb.connect(str(archive), read_only=True) as db:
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
