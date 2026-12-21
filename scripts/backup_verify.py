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
import os
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]

# Ana arşivde bulunması beklenen çekirdek tablolar (yalnız belge; sayım bütün tabloları kapsar).
TABLES = ("intake_versions", "intake_sightings", "knowledge_entries", "run_ledger", "model_usage",
          "indicator_observations", "analysis_queue", "review_queue_listings")
MAIN_DB = "research.duckdb"
# data dalının archive/ klasöründeki ek arşivler: TÜİK SDMX gözlemleri ve tutarlılık kontrolleri.
EXTRA_DBS = ("tuik.duckdb", "consistency.duckdb")
FILES = (MAIN_DB, *EXTRA_DBS, "gaps-registry.json")
# Parquet 2. adım PR-3: PR-1 (#542) sonrası data dalındaki yetkili arşiv archive/hazine/ (MANIFEST.json + tablo başına
# Parquet). Eski research.duckdb donmuş geri dönüş kopyasıdır; manifest varsa yedek doğrulaması Parquet'ten kurulan
# research üzerinden yapılır, böylece donmuş dosya yedeği sessizce eski gösteremez.
HAZINE = "hazine"
HAZINE_MANIFEST = "MANIFEST.json"
PARQUET_ANAHTAR = "research@parquet"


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


def hazine_var(folder):
    """Yedek klasöründe Parquet hazine manifesti var mı."""
    return (Path(folder) / HAZINE / HAZINE_MANIFEST).is_file()


def hazine_dosyalari(folder):
    """hazine/ altındaki bütün dosyaların klasöre göreli yolları (sıralı)."""
    kok = Path(folder) / HAZINE
    return sorted(p.relative_to(folder).as_posix() for p in kok.rglob("*") if p.is_file())


def _reddedilen_hazine_dosyalari(folder):
    kok = Path(folder) / HAZINE
    kotu = []
    for p in kok.rglob("*"):
        if p.is_symlink():
            kotu.append(p.relative_to(folder).as_posix())
        elif p.is_file() and p.name != HAZINE_MANIFEST and p.suffix != ".parquet":
            kotu.append(p.relative_to(folder).as_posix())
    return sorted(kotu)


# research dışında Parquet'e taşınan veritabanları (#546: tuik). Manifestte varsa yetkili kaynak Parquet'tir; data
# dalındaki aynı adlı .duckdb donmuş geri dönüş kopyasıdır ve yalnız dosya özetiyle denetlenir.
EK_PARQUET = ("tuik", "consistency")


def parquet_kur(folder, hedef, ad="research"):
    """Yedekteki hazine/ içinden `ad` DuckDB'sini hazine_store kur ile kurar (satır ve içerik özeti doğrulanır)."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = str(KOK)
    r = subprocess.run([sys.executable, "-m", "app.hazine_store", "kur", str(Path(folder) / HAZINE), str(hedef),
                        "--ad", ad], cwd=str(KOK), env=env, capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not Path(hedef).is_file():
        raise SystemExit(f"Parquet hazineden {ad} kurulamadı: " + (r.stderr.strip() or r.stdout.strip())[-800:])
    return r.stdout.strip()


def parquet_research_kur(folder, hedef):
    return parquet_kur(folder, hedef, "research")


def ek_parquet_adlari(folder):
    """Hazine manifestinde bulunan, research dışındaki Parquet veritabanları (ör. tuik)."""
    try:
        m = json.loads((Path(folder) / HAZINE / HAZINE_MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [ad for ad in EK_PARQUET if ad in (m.get("veritabanlari") or {})]


def _ek_parquet_profili(folder, ad):
    with tempfile.TemporaryDirectory(prefix="yedek-parquet-kur-") as d:
        hedef = Path(d) / f"{ad}.duckdb"
        parquet_kur(folder, hedef, ad)
        prof = profile(hedef)
    if not prof:
        raise SystemExit(f"Parquet hazineden kurulan {ad} boş")
    return prof


def _parquet_profili(folder):
    with tempfile.TemporaryDirectory(prefix="yedek-parquet-kur-") as d:
        hedef = Path(d) / "research.duckdb"
        parquet_research_kur(folder, hedef)
        prof = profile(hedef)
        tabs = counts(hedef)
    if not prof:
        raise SystemExit("Parquet hazineden kurulan research boş")
    return prof, tabs


def manifest(folder):
    folder = Path(folder)
    parquet = hazine_var(folder)
    files = {name: sha256(folder / name) for name in FILES if (folder / name).exists()}
    if parquet:
        kotu = _reddedilen_hazine_dosyalari(folder)
        if kotu:
            raise SystemExit("hazine/ altında beklenmeyen dosya ya da sembolik bağ: " + ", ".join(kotu))
        for rel in hazine_dosyalari(folder):
            files[rel] = sha256(folder / rel)
    elif (folder / HAZINE).exists():
        raise SystemExit(f"{HAZINE}/ var ama {HAZINE}/{HAZINE_MANIFEST} yok; yarım Parquet hazine yedeklenmez")
    if MAIN_DB not in files and not parquet:
        raise SystemExit(f"{MAIN_DB} yok")
    data = {"files": files,
            "databases": {name: counts(folder / name) for name in EXTRA_DBS if name in files},
            "profiles": {name: profile(folder / name) for name in (MAIN_DB, *EXTRA_DBS) if name in files}}
    if parquet:
        # Yetkili kaynak: Parquet'ten kurulan research. Eski research.duckdb varsa yalnız dosya özetiyle yedekte kalır.
        prof, tabs = _parquet_profili(folder)
        data["parquet"] = {"research": True, "eski_research_duckdb": MAIN_DB in files}
        data["profiles"][PARQUET_ANAHTAR] = prof
        data["tables"] = tabs
        for ad in ek_parquet_adlari(folder):  # #546: tuik de Parquet'ten yedeklenir ve doğrulanır
            data["parquet"][ad] = True
            data["profiles"][f"{ad}@parquet"] = _ek_parquet_profili(folder, ad)
    else:
        data["tables"] = counts(folder / MAIN_DB)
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
    parquet = bool(expected.get("parquet", {}).get("research"))
    if parquet and not hazine_var(folder):
        problems.append(f"{HAZINE}/{HAZINE_MANIFEST}: yedek manifestinde Parquet hazine var ama geri yüklemede yok")
    if hazine_var(folder) and not parquet:
        problems.append(f"{HAZINE}/{HAZINE_MANIFEST}: geri yüklemede var ama yedek manifesti Parquet doğrulaması içermiyor")
    if hazine_var(folder):
        problems += [f"{rel}: yedek manifestinde yok" for rel in hazine_dosyalari(folder) if rel not in expected["files"]]
    ana = None
    gecici = None
    if parquet:
        if hazine_var(folder):
            gecici = tempfile.TemporaryDirectory(prefix="yedek-parquet-kur-")
            ana = Path(gecici.name) / "research.duckdb"
            try:
                parquet_research_kur(folder, ana)
            except SystemExit as e:
                problems.append(str(e))
                ana = None
    elif MAIN_DB not in missing and (folder / MAIN_DB).exists():
        ana = folder / MAIN_DB
    else:
        problems.append(f"{MAIN_DB}: geri yüklemede yok")
    try:
        got = counts(ana) if ana is not None else {}
        problems += [f"{t}: {got.get(t, 0)} < {n}" for t, n in expected["tables"].items() if got.get(t, 0) < n]
        if ana is not None and expected["tables"].get("intake_versions", 0) == 0:
            problems.append("arşiv boş")
        if parquet and ana is not None:
            beklenen = expected.get("profiles", {}).get(PARQUET_ANAHTAR)
            if beklenen is None:
                problems.append(f"{PARQUET_ANAHTAR}: yedek manifestinde profil yok")
            else:
                problems += compare_profiles(PARQUET_ANAHTAR, beklenen, profile(ana))
                problems += [f"{PARQUET_ANAHTAR}/{t}: manifestte olmayan tablo" for t in sorted(set(profile(ana)) - set(beklenen))]
        for ad, var in (expected.get("parquet") or {}).items():  # research dışındaki Parquet veritabanları (#546)
            if ad in ("research", "eski_research_duckdb") or not var:
                continue
            anahtar = f"{ad}@parquet"
            if not hazine_var(folder):
                continue  # yukarıda zaten sorun olarak yazıldı
            with tempfile.TemporaryDirectory(prefix="yedek-parquet-kur-") as d:
                hedef = Path(d) / f"{ad}.duckdb"
                try:
                    parquet_kur(folder, hedef, ad)
                except SystemExit as e:
                    problems.append(str(e))
                    continue
                beklenen = expected.get("profiles", {}).get(anahtar)
                if beklenen is None:
                    problems.append(f"{anahtar}: yedek manifestinde profil yok")
                    continue
                gelen = profile(hedef)
                problems += compare_profiles(anahtar, beklenen, gelen)
                problems += [f"{anahtar}/{t}: manifestte olmayan tablo" for t in sorted(set(gelen) - set(beklenen))]
        databases = {}
        for name, tables in expected.get("databases", {}).items():  # eski manifestlerde bu alan yok
            if name in missing:
                continue
            databases[name] = counts(folder / name)
            problems += [f"{name}/{t}: {databases[name].get(t, 0)} < {n}" for t, n in tables.items()
                         if databases[name].get(t, 0) < n]
        for name, prof in expected.get("profiles", {}).items():  # eski manifestlerde bu alan yok
            if name == PARQUET_ANAHTAR or name.endswith("@parquet") or name in missing:
                continue
            if (expected.get("parquet") or {}).get(name.removesuffix(".duckdb")) and name != MAIN_DB:
                continue  # Parquet'e taşınmış veritabanının donmuş .duckdb kopyası: yalnız dosya özeti denetlenir
            if parquet and name == MAIN_DB:
                continue  # donmuş eski research.duckdb: yalnız dosya özeti denetlenir, yetkili kaynak değildir
            problems += compare_profiles(name, prof, profile(folder / name))
        print(json.dumps({"kaynak": "parquet" if parquet else "eski_duckdb", "restored_tables": got,
                          "restored_databases": databases, "problems": problems}, ensure_ascii=False))
        if problems:
            raise SystemExit("Geri yükleme doğrulanamadı: " + "; ".join(problems))
        return got
    finally:
        if gecici is not None:
            gecici.cleanup()


if __name__ == "__main__":
    {"manifest": manifest, "verify": verify}[sys.argv[1]](sys.argv[2])
