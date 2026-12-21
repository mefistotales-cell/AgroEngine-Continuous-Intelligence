"""Publish a validated closed archive copy for the separate MZA read service."""
import argparse
import os
import shutil
import tempfile
from pathlib import Path

from app.consistency import open_archive_db

REQUIRED = {"knowledge_entries", "run_ledger"}


def refresh(source, destination):
    """Caller must supply a completed, immutable archive, never an active writer file."""
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if source == destination or not source.is_file():
        raise ValueError("A separate completed source archive is required")
    if Path(str(source) + ".wal").exists():
        raise ValueError("Source archive has a pending WAL")
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".mza-", suffix=".duckdb", dir=destination.parent)
    os.close(fd)
    tmp = Path(name)
    try:
        before = source.stat()
        shutil.copyfile(source, tmp)
        after = source.stat()
        if (before.st_size, before.st_mtime_ns, before.st_ino) != (
            after.st_size,
            after.st_mtime_ns,
            after.st_ino,
        ):
            raise ValueError("Source changed during copy")
        if Path(str(source) + ".wal").exists():
            raise ValueError("Source WAL appeared during copy")
        with open_archive_db(tmp, read_only=True) as db:
            names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
            if not REQUIRED <= names:
                raise ValueError("Required archive tables missing")
            db.execute(
                "SELECT kind, key, digest, payload, sources, origin, recorded "
                "FROM knowledge_entries LIMIT 1"
            ).fetchall()
            db.execute("SELECT run_id, ts, summary FROM run_ledger LIMIT 1").fetchall()
        with tmp.open("rb") as f:
            os.fsync(f.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, destination)
        return destination
    finally:
        tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination")
    args = parser.parse_args()
    refresh(args.source, args.destination)


if __name__ == "__main__":
    main()

V2_KATMAN = "Ortak bilgi hazinesi"
