#!/usr/bin/env python3
"""Sunucu hazine tazeleme: `data` dalındaki Parquet hazineyi (ya da manifest yoksa eski DuckDB'yi) indirir ve doğrulanmış bir
DuckDB'yi hedefe atomik olarak koyar (Parquet 2. adım PR-2: cycle.sh ve bootstrap.sh).

Kullanım:
    python scripts/server/hazine_indir.py --taban-url <data/archive taban URL'si> --hedef <research.duckdb> [--ad research]

Sözleşme:
  1. `<taban>/hazine/MANIFEST.json` indirilir (dosya başına --max-filesize 90000000, zaman aşımı, yeniden deneme yok:
     yeniden denemeyi çağıran betik yapar).
  2. HTTP 200 ve geçerli manifest: `research` tablolarının Parquet yolları Python ile okunur ve denetlenir (yalnız
     `research/<tablo>.parquet` biçimi; mutlak yol, `..`, ters bölü, sorgu/parça ya da başka klasör reddedilir).
     Her Parquet geçici klasöre indirilir; `python -m app.hazine_store kur` DuckDB'yi DDL/kısıtlarla kurar, satır
     sayısını ve içerik özetini doğrular. Ancak bundan sonra geçici DuckDB hedefe `os.replace` ile (aynı dosya
     sistemi) taşınır.
  3. HTTP 404 (ilk Parquet yazımından önce): eski `<taban>/research.duckdb` indirilir ve doğrulanır.
  4. Herhangi bir indirme, ağ, boyut, ayrıştırma, yol, sağlama ya da `kur` hatasında hedef dosyaya DOKUNULMAZ,
     geçici dosyalar silinir ve sıfırdan farklı çıkış kodu döner (boyut sınırı: 63, curl ile aynı).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

SINIR = 90_000_000
BOYUT_ASIMI = 63
MANIFEST = "MANIFEST.json"
# Her veritabanının kendi zorunlu tablosu vardır. 22 Aralık 2026: haber tabloları tutarlılık ve TÜİK dosyasında da arandığı için
# bu ikisi hiç kurulamıyordu. Listede olmayan veritabanı en az bir tabloyla geçer.
ZORUNLU_TABLOLAR = {"research": {"intake_versions", "intake_sightings"}, "consistency": {"consistency_checks"},
                    "tuik": {"regional_statistics", "tuik_observations"}}
_DOSYA = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\.parquet")
_TABLO = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


class IndirmeHatasi(RuntimeError):
    def __init__(self, mesaj, kod=1):
        super().__init__(mesaj)
        self.kod = kod


def indir(url, hedef, *, zaman_asimi=180, baglanti_zaman_asimi=30):
    """Tek dosya indirir. Dönüş: HTTP durum kodu (int). Ağ/boyut hatasında IndirmeHatasi."""
    hedef = Path(hedef)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-sSL", "--max-time", str(zaman_asimi), "--connect-timeout", str(baglanti_zaman_asimi),
           "--max-filesize", str(SINIR), "-o", str(hedef), "-w", "%{http_code}", url]
    p = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if p.returncode != 0:
        hedef.unlink(missing_ok=True)
        kod = BOYUT_ASIMI if p.returncode == BOYUT_ASIMI else 1
        raise IndirmeHatasi(f"indirme başarısız (curl çıkış {p.returncode}): {url}: {p.stderr.strip()[:300]}", kod)
    try:
        return int((p.stdout or "0").strip() or 0)
    except ValueError:
        raise IndirmeHatasi(f"curl durum kodu okunamadı: {p.stdout!r}") from None


def parquet_yollari(manifest, ad):
    """Manifestten `ad` veritabanının Parquet yollarını okur ve denetler. Bozuk/tehlikeli yolda ValueError."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest nesne değil")
    vt = manifest.get("veritabanlari")
    if not isinstance(vt, dict):
        raise ValueError("manifestte 'veritabanlari' yok ya da nesne değil")
    kayit = vt.get(ad)
    if not isinstance(kayit, dict) or not isinstance(kayit.get("tablolar"), dict) or not kayit["tablolar"]:
        raise ValueError(f"manifestte '{ad}' veritabanı ya da tabloları yok")
    yollar = []
    for tablo, t in sorted(kayit["tablolar"].items()):
        if not isinstance(tablo, str) or not _TABLO.fullmatch(tablo):
            raise ValueError(f"geçersiz tablo adı: {tablo!r}")
        if not isinstance(t, dict):
            raise ValueError(f"{tablo}: tablo kaydı nesne değil")
        dosya = t.get("dosya")
        if not isinstance(dosya, str):
            raise ValueError(f"{tablo}: 'dosya' yok")
        parcalar = dosya.split("/")
        if (dosya.startswith("/") or "\\" in dosya or ".." in parcalar or "%" in dosya or "?" in dosya
                or "#" in dosya or len(parcalar) != 2 or parcalar[0] != ad or not _DOSYA.fullmatch(parcalar[1])):
            raise ValueError(f"{tablo}: güvenli olmayan Parquet yolu reddedildi: {dosya!r}")
        if not isinstance(t.get("satir"), int) or not isinstance(t.get("ozet"), str) or not isinstance(t.get("ddl"), str):
            raise ValueError(f"{tablo}: satır/özet/ddl alanları eksik ya da geçersiz")
        yollar.append(dosya)
    if len(set(yollar)) != len(yollar):
        raise ValueError("manifestte aynı Parquet dosyası birden çok tabloya bağlı")
    return yollar


def _dogrula_duckdb(yol, ad="research"):
    import duckdb
    yol = Path(yol)
    if not yol.is_file() or yol.stat().st_size == 0:
        raise ValueError(f"DuckDB dosyası yok ya da boş: {yol.name}")
    if Path(str(yol) + ".wal").exists():
        raise ValueError(f"{yol.name}: yanında WAL var")
    c = duckdb.connect(str(yol), read_only=True)
    try:
        tablolar = {r[0] for r in c.execute("SHOW TABLES").fetchall()}
    finally:
        c.close()
    if not tablolar:
        raise ValueError(f"{yol.name}: hiç tablo yok")
    eksik = ZORUNLU_TABLOLAR.get(ad, set()) - tablolar
    if eksik:
        raise ValueError(f"arşivde zorunlu tablolar yok: {sorted(eksik)}")
    return len(tablolar)


def tazele(taban_url, hedef, ad="research", *, zaman_asimi=180):
    """Hedefi doğrulanmış yeni kopyayla atomik değiştirir. Dönüş: rapor sözlüğü. Hatada hedef değişmez."""
    if not _TABLO.fullmatch(ad):
        raise ValueError(f"beklenmeyen ad: {ad!r}")
    taban = taban_url.rstrip("/")
    hedef = Path(hedef)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = Path(tempfile.mkdtemp(prefix=f".{hedef.name}.hazine-indir-", dir=hedef.parent))
    try:
        m_yol = gecici / "hazine" / MANIFEST
        durum = indir(f"{taban}/hazine/{MANIFEST}", m_yol, zaman_asimi=zaman_asimi)
        if durum == 404:
            eski = gecici / f"{ad}.duckdb"
            d2 = indir(f"{taban}/{ad}.duckdb", eski, zaman_asimi=zaman_asimi)
            if d2 != 200:
                raise IndirmeHatasi(f"eski {ad}.duckdb indirilemedi (HTTP {d2})")
            tablo = _dogrula_duckdb(eski, ad)
            os.replace(eski, hedef)
            return {"kaynak": "eski_duckdb", "manifest_http": 404, "tablo": tablo}
        if durum != 200:
            raise IndirmeHatasi(f"MANIFEST.json indirilemedi (HTTP {durum}); eski DuckDB'ye düşülmedi")
        try:
            manifest = json.loads(m_yol.read_text(encoding="utf-8"))
            yollar = parquet_yollari(manifest, ad)
        except (ValueError, UnicodeDecodeError) as e:
            raise IndirmeHatasi(f"MANIFEST.json geçersiz: {e}") from None
        for dosya in yollar:
            d3 = indir(f"{taban}/hazine/{dosya}", gecici / "hazine" / dosya, zaman_asimi=zaman_asimi)
            if d3 != 200:
                raise IndirmeHatasi(f"Parquet indirilemedi (HTTP {d3}): {dosya}")
        from app import hazine_store
        kurulan_yol = gecici / f"{ad}.kurulmus.duckdb"
        try:
            kurulan = hazine_store.kur(gecici / "hazine", kurulan_yol, ad)
        except Exception as e:  # kur tutmazsa yarım dosya bırakmaz; hedef zaten değişmedi
            raise IndirmeHatasi(f"kur başarısız: {type(e).__name__}: {e}") from None
        tablo = _dogrula_duckdb(kurulan_yol, ad)
        os.replace(kurulan_yol, hedef)
        return {"kaynak": "parquet", "manifest_http": 200, "parquet_dosya": len(yollar),
                "tablo": kurulan["tablo"], "satir": kurulan["satir"], "dogrulanan_tablo": tablo}
    finally:
        shutil.rmtree(gecici, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--taban-url", required=True, help="data dalındaki archive/ klasörünün taban URL'si")
    ap.add_argument("--hedef", required=True)
    ap.add_argument("--ad", default="research")
    ap.add_argument("--zaman-asimi", type=int, default=180)
    a = ap.parse_args(argv)
    try:
        rapor = tazele(a.taban_url, a.hedef, a.ad, zaman_asimi=a.zaman_asimi)
    except IndirmeHatasi as e:
        print(f"hazine_indir HATA: {e}", file=sys.stderr)
        return e.kod
    except Exception as e:
        print(f"hazine_indir HATA: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    print("HAZINE_INDIR", json.dumps(rapor, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
