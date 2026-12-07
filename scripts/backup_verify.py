"""Bağımsız yedek doğrulaması: yedek dosyasının bütünlüğü ve geri yüklenebilirliği.

Kullanım:
  python scripts/backup_verify.py manifest <yedek-klasörü>     # sha256 ve tablo sayıları manifest.json'a
  python scripts/backup_verify.py verify <geri-yüklenen-klasör> # manifest ile karşılaştır, veritabanını aç, say
Geri yüklenen arşiv açılamaz, özet tutmaz ya da tablo sayıları manifestten azsa hata verir.
"""
import hashlib
import json
import sys
from pathlib import Path

TABLES = ("intake_versions", "intake_sightings", "knowledge_entries", "run_ledger", "model_usage",
          "indicator_observations", "analysis_queue", "review_queue_listings")
FILES = ("research.duckdb", "gaps-registry.json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def counts(db_path):
    import duckdb
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        names = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
        return {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in TABLES if t in names}
    finally:
        con.close()


def manifest(folder):
    folder = Path(folder)
    files = {name: sha256(folder / name) for name in FILES if (folder / name).exists()}
    if "research.duckdb" not in files:
        raise SystemExit("research.duckdb yok")
    data = {"files": files, "tables": counts(folder / "research.duckdb")}
    if (folder / "gaps-registry.json").exists():
        data["gaps"] = len(json.loads((folder / "gaps-registry.json").read_text()).get("gaps", []))
    (folder / "manifest.json").write_text(json.dumps(data, indent=2))
    print(json.dumps(data))
    return data


def verify(folder):
    folder = Path(folder)
    expected = json.loads((folder / "manifest.json").read_text())
    problems = [f"{n}: özet tutmuyor" for n, h in expected["files"].items() if sha256(folder / n) != h]
    got = counts(folder / "research.duckdb")
    problems += [f"{t}: {got.get(t, 0)} < {n}" for t, n in expected["tables"].items() if got.get(t, 0) < n]
    if expected["tables"].get("intake_versions", 0) == 0:
        problems.append("arşiv boş")
    print(json.dumps({"restored_tables": got, "problems": problems}, ensure_ascii=False))
    if problems:
        raise SystemExit("Geri yükleme doğrulanamadı: " + "; ".join(problems))
    return got


if __name__ == "__main__":
    {"manifest": manifest, "verify": verify}[sys.argv[1]](sys.argv[2])
