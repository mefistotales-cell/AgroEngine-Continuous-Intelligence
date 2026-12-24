"""Durum dosyası bekçisi: motorların kalıcı hafıza dosyası bozulduysa döngü başında fark eder ve son sağlam kopyayı geri koyar.

Neden (23 Aralık 2026, yerel prova): elektrik kesintisi ya da dolu disk bir dosyayı yarım bırakırsa onu okuyan motor her döngüde aynı yerde
düşüyordu. Yarım kalan dosyalarla koşan döngüde 16, yanlış biçimli dosyalarla koşan döngüde 22 adım düştü; bunlar kendiliğinden düzelmezdi.

Her döngünün başında, motorlardan önce:
  1. $STATE içindeki .json, .sqlite, .sqlite3 dosyaları ve tuik.duckdb açılıp denetlenir (JSON okunuyor mu, veritabanı bütün mü).
  2. Sağlam ve değişmiş dosyanın kopyası $STATE/son-saglam/ altına alınır.
  3. Bozuk dosya SİLİNMEZ: $STATE/bozuk-dosyalar/ altına zaman damgasıyla taşınır, yerine son sağlam kopya konur. Kopya yoksa dosya boş
     kalır ve motor ilk çalışmasındaki gibi yeniden kurar. tuik.duckdb kopyalanmaz: kaynağı hazinededir, aynı döngüde yeniden indirilir.
  4. Diskte yer yokken (EN_AZ_BOS_MB) hiçbir dosyaya dokunulmaz: dolu diskte sağlam veritabanı da "disk I/O error" verir. Yeni kopya yerine
     konmaya hazır olmadan bozuk dosya yerinden alınmaz; yoksa motor boş hafızayla başlar, boş dosya son sağlam kopyanın yerine geçerdi.
Kayıp en çok bir döngünün durumudur. Sonuç raporda ve motor bekçisinin uyarısında görünür. Yapay zekâ, ağ ve yayın yok.

Kullanım: python -m app.durum_bekcisi "$OUT" --state "$STATE"
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sqlite3
from contextlib import closing

from app.consistency import open_archive_db

V2_KATMAN = "Ortak bilgi hazinesi"
KLASORLER = ("", "neden", "veri-taze")
KOPYA, KENAR = "son-saglam", "bozuk-dosyalar"
VERITABANI = (".sqlite", ".sqlite3")
YENIDEN_INEN = {"tuik.duckdb": "tuik_tazele"}  # dosya → onu yeniden indiren adım
RAPOR = "durum-bekcisi.json"
EN_AZ_BOS_MB = 32


def _tur(yol: Path):
    """Sağlam dosyanın biçimi: JSON'da en dış tür, veritabanında tablo adları. Bozuksa hata verir."""
    if yol.suffix == ".json":
        return type(json.loads(yol.read_text(encoding="utf-8"))).__name__
    if yol.suffix == ".duckdb":
        with open_archive_db(yol, read_only=True) as c:
            return sorted(r[0] for r in c.execute("SHOW TABLES").fetchall())
    with closing(sqlite3.connect(f"file:{yol}?mode=rw", uri=True, timeout=20)) as c:  # rw: yarım kalan WAL burada işlenir
        sonuc = c.execute("PRAGMA quick_check(1)").fetchone()[0]
        if sonuc != "ok":
            raise ValueError(str(sonuc)[:200])
        return sorted(r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall())


def sorun(yol: Path, kopya: Path | None = None) -> str | None:
    """Dosya neden kullanılamaz? Sağlamsa None. Kopya varsa biçimin değişmediği de aranır."""
    try:
        tur = _tur(yol)
    except (sqlite3.OperationalError,) as h:
        if "locked" in str(h) or "busy" in str(h):  # başka süreç yazıyor: bozuk sayılmaz
            return None
        return f"{type(h).__name__}: {h}"[:200]
    except Exception as h:  # noqa: BLE001 — her okuma hatası aynı sonuca götürür: dosya kullanılamaz
        return f"{type(h).__name__}: {h}"[:200]
    if tur == []:
        return "veritabanında tablo yok"
    if kopya and kopya.exists():
        try:
            eski = _tur(kopya)
        except Exception:  # noqa: BLE001 — kopyanın kendisi okunamıyorsa kıyas yapılmaz
            return None
        if isinstance(eski, str) and eski != tur:
            return f"biçim değişmiş: {eski} beklenirken {tur}"
    return None


def _hazirla(kaynak: Path, hedef: Path) -> Path:
    """Hedefin yanına tam yazılmış geçici kopya; yer yetmezse yarım dosya bırakmadan hata verir."""
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_name(hedef.name + ".gecici")
    gecici.unlink(missing_ok=True)
    try:
        if kaynak.suffix in VERITABANI:
            with closing(sqlite3.connect(f"file:{kaynak}?mode=ro", uri=True, timeout=20)) as k, closing(sqlite3.connect(gecici)) as h:
                k.backup(h)
        else:
            shutil.copyfile(kaynak, gecici)
        ns = kaynak.stat().st_mtime_ns
        os.utime(gecici, ns=(ns, ns))
        with gecici.open("rb") as f:
            os.fsync(f.fileno())
    except (OSError, sqlite3.Error):
        gecici.unlink(missing_ok=True)
        raise
    return gecici


def _kopyala(kaynak: Path, hedef: Path) -> None:
    """Yarım kopya kalmaz: önce geçici dosya, sonra tek adımda yer değiştirme."""
    _hazirla(kaynak, hedef).replace(hedef)


def _yan(yol: Path) -> list[Path]:
    return [y for y in (yol.with_name(yol.name + ek) for ek in ("-wal", "-shm")) if y.exists()]


def calistir(state, simdi=None) -> dict:
    state, simdi = Path(state), simdi or datetime.now(timezone.utc)
    ts = f"{simdi:%Y%m%dT%H%M%SZ}"
    r = {"ts": ts, "bakilan": 0, "kopyalanan": 0, "onarilan": [], "yedeksiz": [], "kopya_hatasi": [], "disk_dolu": False, "publish_enabled": False}
    if shutil.disk_usage(state).free < EN_AZ_BOS_MB * 1024 * 1024:
        return {**r, "disk_dolu": True}
    adlar = [y.relative_to(state) for k in KLASORLER for y in sorted((state / k).glob("*")) if y.is_file()]
    kopyalar = [y.relative_to(state / KOPYA) for y in sorted((state / KOPYA).rglob("*")) if y.is_file() and not y.name.endswith(".gecici")]
    for ad in dict.fromkeys([*adlar, *kopyalar]):
        yol, kopya = state / ad, state / KOPYA / ad
        if ad.suffix not in (".json", *VERITABANI) and ad.name not in YENIDEN_INEN:
            continue
        if not yol.exists():  # elle silinen durum geri getirilmez: silmek bilinçli bir sıfırlamadır
            continue
        r["bakilan"] += 1
        neden = sorun(yol, None if ad.name in YENIDEN_INEN else kopya)
        if neden is None:
            if ad.name not in YENIDEN_INEN and (not kopya.exists() or kopya.stat().st_mtime_ns != yol.stat().st_mtime_ns):
                try:
                    _kopyala(yol, kopya)
                    r["kopyalanan"] += 1
                except (OSError, sqlite3.Error) as h:  # yer yoksa ya da dosya kilitliyse döngü sürer; eski kopya durur
                    r["kopya_hatasi"].append({"dosya": str(ad), "neden": f"{type(h).__name__}: {h}"[:200]})
            continue
        hazir = None
        if ad.name not in YENIDEN_INEN and kopya.exists() and sorun(kopya) is None:
            try:
                hazir = _hazirla(kopya, yol)
            except (OSError, sqlite3.Error) as h:  # sağlam kopya konamıyorsa bozuk dosya yerinde kalır; sonraki döngüde yeniden denenir
                r["kopya_hatasi"].append({"dosya": str(ad), "neden": f"{type(h).__name__}: {h}"[:200]})
                continue
        kenar = state / KENAR
        kenar.mkdir(parents=True, exist_ok=True)
        for y in [yol, *_yan(yol)]:
            y.replace(kenar / f"{ts}-{'-'.join(ad.parts[:-1] + (y.name,))}")
        if ad.name in YENIDEN_INEN:
            (state / "stamps" / YENIDEN_INEN[ad.name]).unlink(missing_ok=True)  # damga kalırsa dosya bir gün boyunca inmez
        if hazir:
            hazir.replace(yol)
            r["onarilan"].append({"dosya": str(ad), "neden": neden})
        else:
            r["yedeksiz"].append({"dosya": str(ad), "neden": neden})
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Bozulan durum dosyasını son sağlam kopyayla değiştirir (veri silmez, yayın yok)")
    p.add_argument("out")
    p.add_argument("--state", required=True)
    a = p.parse_args(argv)
    r = calistir(a.state)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / RAPOR).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("DURUM_BEKCISI " + json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
