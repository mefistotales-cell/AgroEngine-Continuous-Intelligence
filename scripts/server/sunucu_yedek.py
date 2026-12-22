#!/usr/bin/env python3
"""Sunucudaki kalıcı dosyaların yedeği: topla, doğrula, boş klasöre geri yükle (22 Aralık 2026).

`data` dalı `backup.yml` ile yedekleniyor; yalnız sunucuda duran dosyalar (araştırma kuyruğu, ortak bellek, yapay zekâ kuyruğu, öğrenme
ve durum dosyaları, panelin onayları ve denetim geçmişi) yedeksizdi. İş akışı: `.github/workflows/sunucu-yedegi.yml`,
belge: `docs/SUNUCU_YEDEGI.md`.

  python - topla durum < sunucu_yedek.py > durum.tar.gz     # sunucuda, `agroengine` kullanıcısıyla
  python - topla panel < sunucu_yedek.py > panel.tar.gz     # sunucuda, `agroengine-panel` kullanıcısıyla
  python sunucu_yedek.py dogrula <açılmış-klasör> durum     # GitHub'da ya da geri yüklerken
  python sunucu_yedek.py geri-yukle <açılmış-klasör> <boş-hedef>

Kurallar:
- Sunucudaki dosyalar yalnız okunur. Geçici kopya kapalı bir klasördedir (0700) ve her durumda silinir. Servis durdurulmaz.
- SQLite dosyası `backup` arayüzüyle, DuckDB dosyası kopyalanıp açılarak alınır: yazım sürerken de tutarlı kopya çıkar.
- Parola özeti, oturum ve giriş denemesi panel yedeğine girmez (`cikarilan` alanında sayılır); `/etc/agroengine` anahtarları hiç okunmaz.
- Listede olmayan yeni dosya kendiliğinden yedeğe girer. Alınmayan her dosya manifestte nedeniyle yazar.

Betik tek dosyadır, depodan başka modül kullanmaz: sunucuya kurulum beklemeden çalışır.
"""
import gzip
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tarfile
import tempfile
import time
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

BICIM = "sunucu-yedegi-1"
MANIFEST = "yedek-manifest.json"
KAYNAK = {"durum": "/var/lib/agroengine", "panel": "/var/lib/agroengine-panel"}
# Bunlar yoksa yedek yedek değildir: iş düşer, eski yedek durur.
ZORUNLU = {"durum": ("research.duckdb", "arastirma-kuyrugu.sqlite3", "uptime.log"), "panel": ("panel_rbac.sqlite3",)}
ATLA = {"runs": "geçici çalışma klasörleri; kalıcı sonucu hazinede ve giden kutusunda",
        "snapshot": "research.duckdb'nin salt okunur kopyası", "export": "her döngüde yeniden yazılan paket",
        "docling-modeller": "indirilebilir model dosyaları", "locks": "kilit dosyaları",
        "tuik": "indirilen TÜİK dosyaları; gözlemler `data` dalında", "tuik.duckdb": "`data` dalında (backup.yml yedekler)"}
ATLA_ONEK = {"stres": "yük testi verisi"}
ATLA_SONEK = (".tmp", ".lock", "-wal", "-shm", "-journal", ".wal")
EN_COK_DOSYA = 600_000_000
EN_COK_TOPLAM = 1_500_000_000
PANEL_SIR = {"sessions": None, "login_attempts": None, "users": "password_hash"}
PAROLA_YOK = "yedekte-yok"


def _q(ad):
    return '"' + str(ad).replace('"', '""') + '"'


def sha256(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 20), b""):
            h.update(p)
    return h.hexdigest()


def tur(yol):
    with open(yol, "rb") as f:
        bas = f.read(16)
    if bas == b"SQLite format 3\x00":
        return "sqlite"
    return "duckdb" if bas[8:12] == b"DUCK" else "dosya"


def _sqlite(yol):
    # `immutable` kullanılmaz: canlı dosyada WAL içindeki son kayıtlar atlanırdı.
    return closing(sqlite3.connect(f"file:{Path(yol).resolve()}?mode=ro", uri=True, timeout=60))


def sayimlar(yol, t):
    """{tablo: satır}; veritabanı bozuksa hata verir. Düz dosyada boş sözlük."""
    if t == "sqlite":
        with _sqlite(yol) as c:
            s = c.execute("PRAGMA integrity_check").fetchone()[0]
            if s != "ok":
                raise ValueError(f"{Path(yol).name}: SQLite bütünlüğü bozuk: {str(s)[:120]}")
            adlar = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY 1")]
            return {a: c.execute(f"SELECT count(*) FROM {_q(a)}").fetchone()[0] for a in adlar}
    if t == "duckdb":
        import duckdb
        with duckdb.connect(str(yol), read_only=True) as c:
            adlar = [r[0] for r in c.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = current_database() ORDER BY 1").fetchall()]
            return {a: c.execute(f"SELECT count(*) FROM {_q(a)}").fetchone()[0] for a in adlar}
    return {}


def _sqlite_kopya(kaynak, hedef):
    with _sqlite(kaynak) as k, closing(sqlite3.connect(hedef)) as h:
        k.backup(h)
        h.execute("PRAGMA journal_mode=DELETE")


def _sirsiz(yol):
    """Panel kopyasından parola özeti, oturum ve giriş denemesi çıkarılır; VACUUM boşalan sayfaları da siler."""
    cikan = {}
    with closing(sqlite3.connect(yol, isolation_level=None)) as c:
        var = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for tablo, sutun in PANEL_SIR.items():
            if tablo not in var:
                continue
            if sutun:
                n = c.execute(f"UPDATE {_q(tablo)} SET {_q(sutun)} = ?", (PAROLA_YOK,)).rowcount
                cikan[f"{tablo}.{sutun}"] = n
            else:
                cikan[tablo] = c.execute(f"DELETE FROM {_q(tablo)}").rowcount
        c.execute("VACUUM")
    return cikan


def _duckdb_kopya(kaynak, hedef, deneme=3):
    """Döngü dosyayı taşıyarak değiştirir; panel ise açık tutabilir. Kopya açılamazsa kısa bekleyip yeniden alınır."""
    import duckdb
    for i in range(deneme):
        for y in (hedef, Path(str(hedef) + ".wal")):
            y.unlink(missing_ok=True)
        try:
            shutil.copyfile(kaynak, hedef)
            if Path(str(kaynak) + ".wal").exists():
                shutil.copyfile(str(kaynak) + ".wal", str(hedef) + ".wal")
            with duckdb.connect(str(hedef)) as c:
                c.execute("CHECKPOINT")
            return
        except (duckdb.Error, OSError):
            if i == deneme - 1:
                raise
            time.sleep(5)


def _atlama_nedeni(yol, parca, boy):
    if parca[0] in ATLA:
        return ATLA[parca[0]]
    for on, neden in ATLA_ONEK.items():
        if parca[0].startswith(on):
            return neden
    if yol.is_symlink() or not yol.is_file():
        return "bağlantı ya da özel dosya"
    if yol.name.endswith(ATLA_SONEK):
        return "geçici ya da kilit dosyası"
    return "boyut sınırını aşıyor" if boy > EN_COK_DOSYA else None


def hazirla(ad, kaynak, hedef):
    """Tutarlı kopyaları ve manifesti `hedef` klasörüne yazar; manifest döner."""
    kaynak, hedef = Path(kaynak), Path(hedef)
    dosyalar, atlanan, cikarilan, toplam = {}, {}, {}, 0

    def atla(anahtar, neden, boy):
        e = atlanan.setdefault(anahtar, {"neden": neden, "dosya": 0, "bayt": 0})
        e["dosya"] += 1
        e["bayt"] += boy

    def okunamadi(h):
        if isinstance(h, PermissionError):
            atla(str(Path(h.filename).relative_to(kaynak)), "okuma izni yok", 0)

    for kok, alt, adlar in os.walk(kaynak, onerror=okunamadi):
        alt.sort()
        if Path(kok) == kaynak:
            for a in [a for a in alt if a in ATLA or a.startswith(tuple(ATLA_ONEK))]:
                atla(a, _atlama_nedeni(kaynak / a, (a,), 0), 0)
                alt.remove(a)
        for a in sorted(adlar):
            y = Path(kok) / a
            goreli = y.relative_to(kaynak)
            try:
                boy = y.lstat().st_size
            except FileNotFoundError:
                continue  # listeden sonra silinen geçici dosya
            neden = _atlama_nedeni(y, goreli.parts, boy)
            if neden:
                atla(goreli.parts[0] if goreli.parts[0] in ATLA else str(goreli), neden, boy)
                continue
            h, t, satir = hedef / goreli, None, {}
            h.parent.mkdir(parents=True, exist_ok=True)
            try:
                t = tur(y)
                if t == "sqlite":
                    _sqlite_kopya(y, h)
                    if ad == "panel":
                        cikarilan |= {f"{goreli}:{k}": n for k, n in _sirsiz(h).items()}
                elif t == "duckdb":
                    _duckdb_kopya(y, h)
                else:
                    shutil.copyfile(y, h)
                satir = sayimlar(h, t)
            except Exception as hata:  # noqa: BLE001 — tek bozuk yan dosya bütün yedeği düşürmez; zorunlu dosyada düşürür
                h.unlink(missing_ok=True)
                if str(goreli) in ZORUNLU[ad]:
                    raise
                if t in ("sqlite", "duckdb") and ad != "panel" and not isinstance(hata, OSError):
                    shutil.copyfile(y, h)  # açılamayan veritabanı olduğu gibi saklanır; satırı sayılamaz
                    t = "acilamayan-veritabani"
                else:  # panelde açılamayan dosyanın içinden parola özeti ayıklanamaz: alınmaz
                    atla(str(goreli), {FileNotFoundError: "kopyalanırken silindi", PermissionError: "okuma izni yok"}.get(
                        type(hata), f"alınamadı: {type(hata).__name__}"), boy)
                    continue
            toplam += h.stat().st_size
            if toplam > EN_COK_TOPLAM:
                raise ValueError(f"yedek {EN_COK_TOPLAM} baytı aşıyor; son dosya {goreli}")
            dosyalar[str(goreli)] = {"tur": t, "bayt": h.stat().st_size, "sha256": sha256(h), "tablolar": satir}
    eksik = [z for z in ZORUNLU[ad] if z not in dosyalar]
    if eksik:
        raise ValueError(f"{ad}: zorunlu dosya yok: {', '.join(eksik)}")
    m = {"bicim": BICIM, "ad": ad, "alindi": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "dosyalar": dosyalar,
         "atlanan": atlanan, "cikarilan": cikarilan}
    (hedef / MANIFEST).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    return m


def ozet(m):
    """Günlüğe yazılacak satır: herkese açık çıktıda yalnız ad, sayı ve boyut; içerik yok."""
    return {"ad": m["ad"], "alindi": m["alindi"], "dosya": len(m["dosyalar"]), "bayt": sum(d["bayt"] for d in m["dosyalar"].values()),
            "veritabani": {k: sum(d["tablolar"].values()) for k, d in m["dosyalar"].items() if d["tablolar"]},
            "acilamayan": [k for k, d in m["dosyalar"].items() if d["tur"] == "acilamayan-veritabani"],
            "atlanan": {k: v["neden"] for k, v in m["atlanan"].items()}, "cikarilan": m["cikarilan"]}


def topla(ad, akis, kaynak=None):
    os.umask(0o077)
    gecici = Path(tempfile.mkdtemp(prefix="agroengine-yedek-", dir="/var/tmp" if os.path.isdir("/var/tmp") else None))
    try:
        m = hazirla(ad, kaynak or KAYNAK[ad], gecici)
        # tarfile'ın akış kipinde sıkıştırma düzeyi Python 3.12'den önce verilemez; gzip ayrı açılır.
        with gzip.GzipFile(fileobj=akis, mode="wb", compresslevel=6, mtime=0) as g, tarfile.open(fileobj=g, mode="w|") as t:
            t.add(gecici, arcname=".")
        return m
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


def dogrula(klasor, ad):
    """Açılmış yedek manifestle birebir mi: dosya kümesi, özet, veritabanı bütünlüğü ve satır sayıları."""
    klasor = Path(klasor)
    m = json.loads((klasor / MANIFEST).read_text(encoding="utf-8"))
    if m.get("bicim") != BICIM or m.get("ad") != ad:
        raise ValueError(f"beklenmeyen yedek: {m.get('bicim')} / {m.get('ad')}")
    sorun = [f"zorunlu dosya yok: {z}" for z in ZORUNLU[ad] if z not in m["dosyalar"]]
    var = {str(p.relative_to(klasor)) for p in klasor.rglob("*") if p.is_file()} - {MANIFEST}
    sorun += [f"eksik: {x}" for x in sorted(set(m["dosyalar"]) - var)] + [f"manifestte yok: {x}" for x in sorted(var - set(m["dosyalar"]))]
    for x in sorted(var & set(m["dosyalar"])):
        d = m["dosyalar"][x]
        if sha256(klasor / x) != d["sha256"]:
            sorun.append(f"özet tutmuyor: {x}")
        elif sayimlar(klasor / x, d["tur"]) != d["tablolar"]:
            sorun.append(f"satır sayısı tutmuyor: {x}")
    if sorun:
        raise ValueError("; ".join(sorun))
    return m


def geri_yukle(klasor, hedef):
    """Doğrulanmış yedeği yalnız boş (ya da olmayan) klasöre açar; var olan dosyanın üzerine yazmaz."""
    klasor, hedef = Path(klasor), Path(hedef)
    ad = json.loads((klasor / MANIFEST).read_text(encoding="utf-8"))["ad"]
    m = dogrula(klasor, ad)
    if hedef.exists() and any(hedef.iterdir()):
        raise ValueError(f"hedef boş değil: {hedef}")
    hedef.mkdir(parents=True, exist_ok=True, mode=0o700)
    for x in [*m["dosyalar"], MANIFEST]:
        (hedef / x).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(klasor / x, hedef / x)
    dogrula(hedef, ad)
    (hedef / MANIFEST).unlink()
    return m


def main(argv):
    try:
        if argv[:1] == ["topla"] and len(argv) in (2, 3) and argv[1] in KAYNAK:
            m = topla(argv[1], sys.stdout.buffer, argv[2] if len(argv) == 3 else None)
            print("SUNUCU_YEDEGI " + json.dumps(ozet(m), ensure_ascii=False), file=sys.stderr)
        elif argv[:1] == ["dogrula"] and len(argv) == 3 and argv[2] in KAYNAK:
            print("DOGRULANDI " + json.dumps(ozet(dogrula(argv[1], argv[2])), ensure_ascii=False))
        elif argv[:1] == ["geri-yukle"] and len(argv) == 3:
            print("GERI_YUKLENDI " + json.dumps(ozet(geri_yukle(argv[1], argv[2])), ensure_ascii=False))
        else:
            print(__doc__, file=sys.stderr)
            return 2
    except Exception as h:  # noqa: BLE001 — tek satır neden; iz dökümü sunucu yollarını ve içeriği açık günlüğe taşırdı
        print(f"HATA {type(h).__name__}: {str(h)[:300]}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
