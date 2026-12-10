"""Ortak hazine için tablo başına Parquet deposu (ARSIV_DEPOLAMA §4 A, editör kararı §6).

Tek hazine, tek yazar, aynı tablolar korunur; değişen yalnızca saklama biçimidir. Motorlar DuckDB'yi aynen
kullanmaya devam eder: iş başında `kur` Parquet'ten geçici DuckDB kurar, iş sonunda `yaz` yalnızca içeriği
değişen tabloları yeniden yazar. Böylece git her çalışmada 80 MB'lık ikili dosya yerine yalnızca değişen
tabloyu (KB–birkaç MB) saklar ve tek dosya sınırı fiilen ortadan kalkar.

Düzen:
    <klasör>/MANIFEST.json                 veritabanı → tablo → dosya, satır, içerik özeti, DDL, bayt
    <klasör>/<veritabanı>/<tablo>.parquet  zstd, satırlar ORDER BY ALL ile sıralı (aynı içerik aynı dosya)

İçerik özeti sıradan bağımsızdır: her satırın metin hâlinin md5'i sıralanır ve sha256'ya bağlanır. Saat dilimi
UTC'ye sabitlenir, böylece özet makineden makineye değişmez. `kur` her tabloyu DDL'iyle (birincil anahtar ve
tekillik kısıtlarıyla) yeniden oluşturur, satır sayısını ve özeti doğrular; tutmazsa hata verir, yarım hazine
kurmaz.

Bu modül iş akışlarına 14 Aralık 2026 13.50 TSİ'den sonra, ayrı PR'larla bağlanır (ARSIV_DEPOLAMA §6).

    python -m app.hazine_store yaz ARŞİV.duckdb KLASÖR [--ad research]
    python -m app.hazine_store kur KLASÖR HEDEF.duckdb [--ad research]
    python -m app.hazine_store dogrula ARŞİV.duckdb KLASÖR [--ad research]
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

MANIFEST = "MANIFEST.json"
SURUM = 1
_AD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _baglan(path, read_only=False):
    import duckdb
    db = duckdb.connect(str(path), read_only=read_only)
    db.execute("SET TimeZone = 'UTC'")
    return db


def _ad(x):
    if not _AD.fullmatch(x or ""):
        raise ValueError(f"beklenmeyen ad: {x!r}")
    return x


def tablolar(db):
    return [(r[0], r[1]) for r in db.execute(
        "SELECT table_name, sql FROM duckdb_tables() WHERE schema_name = 'main' AND NOT temporary ORDER BY table_name"
    ).fetchall()]


def ozet(db, tablo, kaynak=None):
    """(satır, içerik özeti). `kaynak` verilirse tablo yerine o ifade (ör. read_parquet) okunur."""
    ifade = kaynak or f'"{_ad(tablo)}"'
    n, h = db.execute(
        f"SELECT count(*), sha256(coalesce(string_agg(h, '' ORDER BY h), '')) "
        f"FROM (SELECT md5(CAST(t AS VARCHAR)) AS h FROM {ifade} AS t)").fetchone()
    return int(n), h


def manifest_oku(klasor):
    p = Path(klasor) / MANIFEST
    if not p.exists():
        return {"surum": SURUM, "veritabanlari": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def _manifest_yaz(klasor, m):
    p = Path(klasor) / MANIFEST
    tmp = p.with_suffix(".json.yaziliyor")
    tmp.write_text(json.dumps(m, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def yaz(arsiv, klasor, ad=None, simdi=None):
    """Yalnız içeriği değişen tabloları Parquet'e yazar. Dönüş: yazılan, aynı kalan, kaldırılan tablolar."""
    arsiv, klasor = Path(arsiv), Path(klasor)
    ad = _ad(ad or arsiv.stem)
    (klasor / ad).mkdir(parents=True, exist_ok=True)
    m = manifest_oku(klasor)
    eski = m["veritabanlari"].get(ad, {}).get("tablolar", {})
    yeni, sonuc = {}, {"yazilan": [], "ayni": [], "kaldirilan": []}
    with _baglan(arsiv, read_only=True) as db:
        db.execute("SET preserve_insertion_order = false")
        for tablo, ddl in tablolar(db):
            _ad(tablo)
            satir, h = ozet(db, tablo)
            dosya = f"{ad}/{tablo}.parquet"
            onceki = eski.get(tablo)
            if onceki and onceki["ozet"] == h and onceki["ddl"] == ddl and (klasor / dosya).exists():
                yeni[tablo] = onceki
                sonuc["ayni"].append(tablo)
                continue
            hedef = klasor / dosya
            tmp = hedef.with_suffix(".parquet.yaziliyor")
            db.execute(f"COPY (SELECT * FROM \"{tablo}\" ORDER BY ALL) TO '{tmp.as_posix()}' "
                       "(FORMAT parquet, COMPRESSION zstd)")
            os.replace(tmp, hedef)
            yeni[tablo] = {"dosya": dosya, "satir": satir, "ozet": h, "ddl": ddl, "bayt": hedef.stat().st_size}
            sonuc["yazilan"].append(tablo)
    for tablo in sorted(set(eski) - set(yeni)):  # veritabanından düşen tablo (ör. ayrı dosyaya taşınan)
        (klasor / eski[tablo]["dosya"]).unlink(missing_ok=True)
        sonuc["kaldirilan"].append(tablo)
    if sonuc["yazilan"] or sonuc["kaldirilan"] or ad not in m["veritabanlari"]:
        m["surum"] = SURUM
        m["veritabanlari"][ad] = {"tablolar": yeni,
                                  "guncelleme": (simdi or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")}
        _manifest_yaz(klasor, m)
    return sonuc


def kur(klasor, hedef, ad):
    """Parquet'ten DuckDB kurar; her tabloyu DDL'iyle oluşturur, satır ve özeti doğrular. Hata varsa dosya kalmaz."""
    klasor, hedef = Path(klasor), Path(hedef)
    ad = _ad(ad)
    kayit = manifest_oku(klasor)["veritabanlari"].get(ad)
    if not kayit:
        raise FileNotFoundError(f"manifestte {ad} yok")
    tmp = hedef.with_name(hedef.name + ".kuruluyor")
    for p in (tmp, Path(str(tmp) + ".wal")):
        p.unlink(missing_ok=True)
    try:
        with _baglan(tmp) as db:
            for tablo, t in sorted(kayit["tablolar"].items()):
                _ad(tablo)
                db.execute(t["ddl"])
                db.execute(f"INSERT INTO \"{tablo}\" SELECT * FROM read_parquet('{(klasor / t['dosya']).as_posix()}')")
                if ozet(db, tablo) != (t["satir"], t["ozet"]):
                    raise ValueError(f"{ad}.{tablo}: satır ya da içerik özeti manifestle tutmuyor")
            db.execute("CHECKPOINT")
        Path(str(tmp) + ".wal").unlink(missing_ok=True)
        os.replace(tmp, hedef)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise
    return {"tablo": len(kayit["tablolar"]), "satir": sum(t["satir"] for t in kayit["tablolar"].values())}


def dogrula(arsiv, klasor, ad=None):
    """DuckDB arşivi ile Parquet hazine aynı mı: tablo listesi, satır, özet, DDL. Dönüş: farklar listesi."""
    arsiv = Path(arsiv)
    ad = _ad(ad or arsiv.stem)
    kayit = manifest_oku(klasor)["veritabanlari"].get(ad, {}).get("tablolar", {})
    fark = []
    with _baglan(arsiv, read_only=True) as db:
        tabs = dict(tablolar(db))
        for tablo in sorted(set(tabs) | set(kayit)):
            if tablo not in kayit or tablo not in tabs:
                fark.append(f"{tablo}: yalnız {'arşivde' if tablo in tabs else 'Parquet hazinede'}")
                continue
            t = kayit[tablo]
            if ozet(db, tablo) != (t["satir"], t["ozet"]) or tabs[tablo] != t["ddl"]:
                fark.append(f"{tablo}: içerik ya da şema farklı")
            elif ozet(db, tablo, f"read_parquet('{(Path(klasor) / t['dosya']).as_posix()}')") != (t["satir"], t["ozet"]):
                fark.append(f"{tablo}: Parquet dosyası manifestle tutmuyor")
    return fark


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="komut", required=True)
    y = sub.add_parser("yaz")
    y.add_argument("arsiv")
    y.add_argument("klasor")
    y.add_argument("--ad")
    k = sub.add_parser("kur")
    k.add_argument("klasor")
    k.add_argument("hedef")
    k.add_argument("--ad")
    d = sub.add_parser("dogrula")
    d.add_argument("arsiv")
    d.add_argument("klasor")
    d.add_argument("--ad")
    a = ap.parse_args(argv)
    if a.komut == "yaz":
        print("HAZINE_YAZ", json.dumps(yaz(a.arsiv, a.klasor, a.ad), ensure_ascii=False))
        return 0
    if a.komut == "kur":
        print("HAZINE_KUR", json.dumps(kur(a.klasor, a.hedef, a.ad or Path(a.hedef).stem), ensure_ascii=False))
        return 0
    fark = dogrula(a.arsiv, a.klasor, a.ad)
    print("HAZINE_DOGRULA", json.dumps({"fark": fark}, ensure_ascii=False))
    return 1 if fark else 0


if __name__ == "__main__":
    sys.exit(main())
