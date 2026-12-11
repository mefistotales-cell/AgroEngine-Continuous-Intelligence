"""Bağımsız yedek doğrulaması: yedek dosyasının bütünlüğü ve geri yüklenebilirliği.

Kullanım:
  python scripts/backup_verify.py manifest <yedek-klasörü>     # sha256 ve tablo sayıları manifest.json'a
  python scripts/backup_verify.py verify <geri-yüklenen-klasör> # manifest ile karşılaştır, veritabanını aç, say
Geri yüklenen arşiv açılamaz, özet tutmaz ya da tablo sayıları manifestten azsa hata verir.
Klasördeki her DuckDB arşivinin (research, tuik, consistency) bütün tabloları sayılır; yeni eklenen tablolar
(ör. hayvancılık) listeye elle yazılmadan denetime girer. Manifestte olup geri yüklemede bulunmayan arşiv hatadır.

Bütünlük profili (`profiles`): her tablo için sütun adı ve veri tipi, birincil/benzersiz anahtarlar ve tekillikleri,
satır sayısı ve içerik parmak izi (satır özetlerinin XOR'u; satır sırasından bağımsız). Geri yüklenen kopya birebir
aynı olmalıdır: tip, anahtar ya da parmak izi farkı hatadır. Eski manifestlerde bu alan yoktur; o zaman yalnız sayım
denetlenir.
"""
import hashlib
import json
import sys
from pathlib import Path

# Ana arşivde bulunması beklenen çekirdek tablolar (yalnız belge; sayım bütün tabloları kapsar).
TABLES = ("intake_versions", "intake_sightings", "knowledge_entries", "run_ledger", "model_usage",
          "indicator_observations", "analysis_queue", "review_queue_listings")
MAIN_DB = "research.duckdb"
# data dalının archive/ klasöründeki ek arşivler: TÜİK SDMX gözlemleri ve tutarlılık kontrolleri.
EXTRA_DBS = ("tuik.duckdb", "consistency.duckdb")
FILES = (MAIN_DB, *EXTRA_DBS, "gaps-registry.json")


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
        names = sorted(r[0] for r in con.execute("SHOW TABLES").fetchall())
        return {t: con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for t in names}
    finally:
        con.close()


def _q(name):
    return '"' + name.replace('"', '""') + '"'


def profile(db_path):
    """{tablo: {rows, columns, keys, fingerprint}}. keys: [{type, columns, duplicates}]."""
    import duckdb
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        names = sorted(r[0] for r in con.execute("SHOW TABLES").fetchall())
        cons = {}
        for t, kind, cols in con.execute(
                "SELECT table_name, constraint_type, constraint_column_names FROM duckdb_constraints() "
                "WHERE constraint_type IN ('PRIMARY KEY', 'UNIQUE') AND database_name = current_database()").fetchall():
            cons.setdefault(t, []).append((kind, list(cols)))
        out = {}
        for t in names:
            cols = [[c, ty] for c, ty in con.execute(
                "SELECT column_name, data_type FROM information_schema.columns "
                "WHERE table_name = ? AND table_catalog = current_database() ORDER BY ordinal_position", [t]).fetchall()]
            rows, fp = con.execute(f"SELECT count(*), bit_xor(hash(x)) FROM {_q(t)} AS x").fetchone()
            keys = []
            for kind, kc in sorted(cons.get(t, [])):
                sel = ", ".join(_q(c) for c in kc)
                distinct = con.execute(f"SELECT count(*) FROM (SELECT DISTINCT {sel} FROM {_q(t)})").fetchone()[0]
                keys.append({"type": kind, "columns": kc, "duplicates": rows - distinct})
            out[t] = {"rows": rows, "columns": cols, "keys": keys, "fingerprint": format(fp or 0, "016x")}
        return out
    finally:
        con.close()


def compare_profiles(name, expected, got):
    """Manifest profili ile geri yüklenen profil arasındaki farklar (boş liste: birebir aynı)."""
    problems = []
    for t, e in expected.items():
        g = got.get(t)
        if g is None:
            problems.append(f"{name}/{t}: tablo yok")
            continue
        if g["columns"] != e["columns"]:
            problems.append(f"{name}/{t}: sütun ya da veri tipi farklı")
        if g["keys"] != e["keys"]:
            problems.append(f"{name}/{t}: anahtar farklı")
        problems += [f"{name}/{t}: {k['type']} {k['columns']} {k['duplicates']} mükerrer"
                     for k in g["keys"] if k["duplicates"]]
        if g["rows"] != e["rows"]:
            problems.append(f"{name}/{t}: satır {g['rows']} != {e['rows']}")
        elif g["fingerprint"] != e["fingerprint"]:
            problems.append(f"{name}/{t}: içerik parmak izi farklı")
    return problems


def manifest(folder):
    folder = Path(folder)
    files = {name: sha256(folder / name) for name in FILES if (folder / name).exists()}
    if MAIN_DB not in files:
        raise SystemExit(f"{MAIN_DB} yok")
    data = {"files": files, "tables": counts(folder / MAIN_DB),
            "databases": {name: counts(folder / name) for name in EXTRA_DBS if name in files},
            "profiles": {name: profile(folder / name) for name in (MAIN_DB, *EXTRA_DBS) if name in files}}
    bad = [p for name, prof in data["profiles"].items() for t, v in prof.items()
           for p in (f"{name}/{t}: {k['type']} {k['columns']} {k['duplicates']} mükerrer"
                     for k in v["keys"] if k["duplicates"])]
    if bad:  # kaynakta mükerrer anahtar varsa yedek "doğrulanmış" sayılmaz
        raise SystemExit("Yedek kaynağında mükerrer anahtar: " + "; ".join(bad))
    if (folder / "gaps-registry.json").exists():
        data["gaps"] = len(json.loads((folder / "gaps-registry.json").read_text()).get("gaps", []))
    (folder / "manifest.json").write_text(json.dumps(data, indent=2))
    print(json.dumps(data))
    return data


def verify(folder):
    folder = Path(folder)
    expected = json.loads((folder / "manifest.json").read_text())
    missing = [n for n in expected["files"] if not (folder / n).exists()]
    problems = [f"{n}: geri yüklemede yok" for n in missing]
    problems += [f"{n}: özet tutmuyor" for n, h in expected["files"].items() if n not in missing and sha256(folder / n) != h]
    got = counts(folder / MAIN_DB)
    problems += [f"{t}: {got.get(t, 0)} < {n}" for t, n in expected["tables"].items() if got.get(t, 0) < n]
    if expected["tables"].get("intake_versions", 0) == 0:
        problems.append("arşiv boş")
    databases = {}
    for name, tables in expected.get("databases", {}).items():  # eski manifestlerde bu alan yok
        if name in missing:
            continue
        databases[name] = counts(folder / name)
        problems += [f"{name}/{t}: {databases[name].get(t, 0)} < {n}" for t, n in tables.items()
                     if databases[name].get(t, 0) < n]
    for name, prof in expected.get("profiles", {}).items():  # eski manifestlerde bu alan yok
        if name not in missing:
            problems += compare_profiles(name, prof, profile(folder / name))
    print(json.dumps({"restored_tables": got, "restored_databases": databases, "problems": problems},
                     ensure_ascii=False))
    if problems:
        raise SystemExit("Geri yükleme doğrulanamadı: " + "; ".join(problems))
    return got


if __name__ == "__main__":
    {"manifest": manifest, "verify": verify}[sys.argv[1]](sys.argv[2])
