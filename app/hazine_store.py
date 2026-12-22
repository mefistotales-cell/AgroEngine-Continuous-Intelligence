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
import hashlib
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

MANIFEST = "MANIFEST.json"
SURUM = 1
_AD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _baglan(path, read_only=False):
    from app.consistency import connect_archive_db
    db = connect_archive_db(path, read_only=read_only)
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


def _tablo_kaynak(db, tablo):
    """Parquet aktarımı ve özet hesabı için deterministik tablo kaynağı.

    livestock_versions tablosu livestock_records ile birlikte bulunuyorsa NULL payload'lar
    kanonik eşleşme (r.kayit_id = v.kayit_id AND r.sha256 = v.sha256) üzerinden
    COALESCE(v.payload, r.payload) ile açık ve deterministik biçimde çözümlenir.
    """
    ad = _ad(tablo)
    if ad != "livestock_versions":
        return f'"{ad}"'
    tabs = {t for t, _ in tablolar(db)}
    if "livestock_records" not in tabs:
        return f'"{ad}"'
    v_cols = [c for c, _ in _sutunlar(db, '"livestock_versions"')]
    r_cols = {c for c, _ in _sutunlar(db, '"livestock_records"')}
    if not {"kayit_id", "sha256", "payload"} <= set(v_cols) or not {"kayit_id", "sha256", "payload"} <= r_cols:
        return f'"{ad}"'
    secim = ", ".join(
        'COALESCE(v."payload", r."payload") AS "payload"' if c == "payload" else f'v."{c}"'
        for c in v_cols
    )
    return (
        f'(SELECT {secim} FROM "livestock_versions" v '
        f'LEFT JOIN "livestock_records" r ON r."kayit_id" = v."kayit_id" AND r."sha256" = v."sha256")'
    )


def _hayvancilik_dogrula(db):
    """Hayvancılık tablolarında kanonik ve sürüm payload/SHA bütünlüğünü doğrular."""
    tabs = {t for t, _ in tablolar(db)}
    if "livestock_records" not in tabs and "livestock_versions" not in tabs:
        return
    from app.hayvancilik_hazine import _payload_matches_sha, read_version_payloads, verify_livestock_integrity

    if "livestock_records" in tabs:
        for kid, sha, raw in db.execute(
            'SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM "livestock_records"'
        ).fetchall():
            if raw is None or not str(raw).strip():
                raise ValueError(f"livestock_records kanonik payload eksik/NULL: kayit_id={kid}")
            try:
                obj = json.loads(raw)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"livestock_records kanonik payload bozuk JSON: kayit_id={kid}") from exc
            if not isinstance(obj, dict) or not _payload_matches_sha(raw, obj, sha):
                raise ValueError(f"livestock_records kanonik SHA uyuşmazlığı: kayit_id={kid}, sha256={sha}")
    if "livestock_versions" in tabs:
        if "livestock_records" in tabs:
            read_version_payloads(db, strict=True, verify_hash=True)
            integ = verify_livestock_integrity(db)
            if not integ["ok"]:
                raise ValueError(f"livestock bütünlük doğrulaması başarısız: {integ}")
        else:
            for kid, sha, raw in db.execute(
                'SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM "livestock_versions"'
            ).fetchall():
                if raw is None or not str(raw).strip():
                    raise ValueError(f"livestock_versions payload eksik/NULL: kayit_id={kid}, sha256={sha}")
                try:
                    obj = json.loads(raw)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"livestock_versions payload bozuk JSON: kayit_id={kid}, sha256={sha}") from exc
                if not isinstance(obj, dict) or not _payload_matches_sha(raw, obj, sha):
                    raise ValueError(f"livestock_versions SHA uyuşmazlığı: kayit_id={kid}, sha256={sha}")


def ozet(db, tablo, kaynak=None):
    """(satır, içerik özeti). `kaynak` verilirse tablo yerine o ifade (ör. read_parquet) okunur."""
    ifade = kaynak or _tablo_kaynak(db, tablo)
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


def anahtarlar(db, tablo):
    """Tablonun birincil anahtar ve tekillik kısıtlarının sütun listeleri."""
    return [list(r[0]) for r in db.execute(
        "SELECT constraint_column_names FROM duckdb_constraints() WHERE schema_name = 'main' AND table_name = ? "
        "AND constraint_type IN ('PRIMARY KEY', 'UNIQUE') ORDER BY constraint_index", [tablo]).fetchall()]


def mukerrer(db, ifade, sutunlar):
    """Anahtar sütunlarının hepsi dolu olan satırlarda aynı anahtarı taşıyan fazla satır sayısı."""
    s = ", ".join(f'"{_ad(c)}"' for c in sutunlar)
    dolu = " AND ".join(f'"{c}" IS NOT NULL' for c in sutunlar)
    return int(db.execute(f"SELECT count(*) - count(DISTINCT ({s})) FROM {ifade} WHERE {dolu}").fetchone()[0])


def _sutunlar(db, ifade):
    return [(r[0], r[1]) for r in db.execute(f"DESCRIBE SELECT * FROM {ifade}").fetchall()]


_SAYISAL = ("TINYINT", "SMALLINT", "INTEGER", "BIGINT", "HUGEINT", "UTINYINT", "USMALLINT", "UINTEGER", "UBIGINT",
            "FLOAT", "DOUBLE")


def sorgu_ozeti(db, tablo):
    """Taşımada karşılaştırılan sorgu sonuçları: satır, sütun tipleri, anahtar başına farklı değer ve mükerrer,
    sütun başına boş sayısı, sayısal sütunlarda toplam/en küçük/en büyük, içerik özeti."""
    t = f'"{_ad(tablo)}"'
    kaynak = _tablo_kaynak(db, tablo)
    tipler = _sutunlar(db, t)
    sonuc = {"satir": int(db.execute(f"SELECT count(*) FROM {kaynak} AS _s").fetchone()[0]), "tipler": tipler,
             "anahtar": {}, "bos": {}, "sayisal": {}, "ozet": ozet(db, tablo)[1]}
    for k in anahtarlar(db, tablo):
        s = ", ".join(f'"{c}"' for c in k)
        sonuc["anahtar"][",".join(k)] = (int(db.execute(f"SELECT count(DISTINCT ({s})) FROM {kaynak} AS _s").fetchone()[0]),
                                          mukerrer(db, f"{kaynak} AS _s", k))
    if tipler:
        bos = db.execute("SELECT " + ", ".join(f'count(*) - count("{c}")' for c, _ in tipler) + f" FROM {kaynak} AS _s").fetchone()
        sonuc["bos"] = {c: int(n) for (c, _), n in zip(tipler, bos)}
    for c, tip in tipler:
        if tip in _SAYISAL:
            sonuc["sayisal"][c] = tuple(db.execute(
                f'SELECT sum("{c}")::DOUBLE, min("{c}")::DOUBLE, max("{c}")::DOUBLE FROM {kaynak} AS _s').fetchone())
    return sonuc


def _yakin(a, b):
    if a is None or b is None:
        return a is b
    return a == b or abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))


def sorgu_karsilastir(a, b):
    """İki DuckDB (ör. arşiv ve Parquet'ten kurulan) için tablo tablo sorgu sonuçlarını karşılaştırır. Dönüş: farklar."""
    fark = []
    with _baglan(a, read_only=True) as x, _baglan(b, read_only=True) as y:
        ta, tb = dict(tablolar(x)), dict(tablolar(y))
        for tablo in sorted(set(ta) | set(tb)):
            if tablo not in ta or tablo not in tb:
                fark.append(f"{tablo}: yalnız {'ilkinde' if tablo in ta else 'ikincisinde'}")
                continue
            p, q = sorgu_ozeti(x, tablo), sorgu_ozeti(y, tablo)
            for alan in ("satir", "tipler", "anahtar", "bos", "ozet"):
                if p[alan] != q[alan]:
                    fark.append(f"{tablo}: {alan} farklı")
            for c in sorted(set(p["sayisal"]) | set(q["sayisal"])):
                u, v = p["sayisal"].get(c), q["sayisal"].get(c)
                if u is None or v is None or not all(_yakin(m, n) for m, n in zip(u, v)):
                    fark.append(f"{tablo}.{c}: toplam/en küçük/en büyük farklı")
            for k, (_, n) in q["anahtar"].items():
                if n:
                    fark.append(f"{tablo}: {k} anahtarında {n} mükerrer satır")
    return fark


def _tmp_temizle(yollar):
    for p in yollar:
        Path(p).unlink(missing_ok=True)
        Path(str(p) + ".wal").unlink(missing_ok=True)


def yaz(arsiv, klasor, ad=None, simdi=None, tam_dogrulama=True):
    """Yalnız içeriği değişen tabloları Parquet'e yazar. Dönüş: yazılan, aynı kalan, kaldırılan tablolar.

    İki aşamalıdır. Önce değişen tablolar geçici dosyalara yazılır ve her biri okunarak denetlenir: satır sayısı ve
    içerik özeti arşivle aynı, sütun adları aynı, anahtar kısıtlarında mükerrer yok. `tam_dogrulama` açıksa yeni
    durumdan geçici bir DuckDB kurulur ve arşivle sorgu sonuçları (`sorgu_karsilastir`) karşılaştırılır. Herhangi
    biri tutmazsa geçici dosyalar silinir, hazine ve manifest olduğu gibi kalır (ValueError). Hepsi tutarsa dosyalar
    yerine konur; bu sırada hata olursa eski dosyalar ve manifest geri yüklenir."""
    arsiv, klasor = Path(arsiv), Path(klasor)
    ad = _ad(ad or arsiv.stem)
    (klasor / ad).mkdir(parents=True, exist_ok=True)
    m = manifest_oku(klasor)
    eski = m["veritabanlari"].get(ad, {}).get("tablolar", {})
    yeni, sonuc = {}, {"yazilan": [], "ayni": [], "kaldirilan": []}
    gecici = {}  # tablo -> geçici parquet
    try:
        with _baglan(arsiv, read_only=True) as db:
            db.execute("SET preserve_insertion_order = false")
            _hayvancilik_dogrula(db)
            for tablo, ddl in tablolar(db):
                _ad(tablo)
                satir, h = ozet(db, tablo)
                dosya = f"{ad}/{tablo}.parquet"
                onceki = eski.get(tablo)
                if onceki and onceki["ozet"] == h and onceki["ddl"] == ddl and (klasor / dosya).exists():
                    yeni[tablo] = onceki
                    sonuc["ayni"].append(tablo)
                    continue
                tmp = (klasor / dosya).with_suffix(".parquet.yaziliyor")
                gecici[tablo] = tmp
                kaynak_sql = _tablo_kaynak(db, tablo)
                db.execute(f"COPY (SELECT * FROM {kaynak_sql} AS _q ORDER BY ALL) TO '{tmp.as_posix()}' "
                           "(FORMAT parquet, COMPRESSION zstd)")
                oku = f"read_parquet('{tmp.as_posix()}')"
                if ozet(db, tablo, oku) != (satir, h):
                    raise ValueError(f"{ad}.{tablo}: Parquet satır ya da içerik özeti arşivle tutmuyor")
                if [c for c, _ in _sutunlar(db, oku)] != [c for c, _ in _sutunlar(db, f'"{tablo}"')]:
                    raise ValueError(f"{ad}.{tablo}: Parquet sütunları arşivle tutmuyor")
                for k in anahtarlar(db, tablo):
                    if mukerrer(db, oku, k):
                        raise ValueError(f"{ad}.{tablo}: {','.join(k)} anahtarında mükerrer satır")
                yeni[tablo] = {"dosya": dosya, "satir": satir, "ozet": h, "ddl": ddl, "bayt": tmp.stat().st_size}
                sonuc["yazilan"].append(tablo)
        sonuc["kaldirilan"] = sorted(set(eski) - set(yeni))  # veritabanından düşen tablo (ör. ayrı dosyaya taşınan)
        if tam_dogrulama and (gecici or sonuc["kaldirilan"]):
            deneme = klasor / f".{ad}.deneme.duckdb"
            _tmp_temizle([deneme])
            try:
                with _baglan(deneme) as d:
                    for tablo, t in sorted(yeni.items()):
                        d.execute(t["ddl"])
                        kaynak = gecici.get(tablo, klasor / t["dosya"])
                        d.execute(f"INSERT INTO \"{tablo}\" SELECT * FROM read_parquet('{Path(kaynak).as_posix()}')")
                    d.execute("CHECKPOINT")
                fark = sorgu_karsilastir(arsiv, deneme)
            finally:
                _tmp_temizle([deneme])
            if fark:
                raise ValueError(f"{ad}: taşıma denemesi arşivle tutmuyor: " + "; ".join(fark[:10]))
    except Exception:
        _tmp_temizle(gecici.values())
        raise
    if not (sonuc["yazilan"] or sonuc["kaldirilan"] or ad not in m["veritabanlari"]):
        return sonuc
    # yerine koyma: eski dosyalar .onceki olarak saklanır, hata olursa geri yüklenir
    mp = klasor / MANIFEST
    yedek = {p: Path(str(p) + ".onceki") for p in [klasor / f"{ad}/{t}.parquet" for t in gecici] + [mp] if p.exists()}
    konan = []
    try:
        for p, y in yedek.items():
            if p == mp:
                y.write_bytes(p.read_bytes())  # manifest kopyalanır; yenisi atomik yazılır
            else:
                os.replace(p, y)
        for tablo, tmp in gecici.items():
            hedef = klasor / yeni[tablo]["dosya"]
            os.replace(tmp, hedef)
            konan.append(hedef)
        m["surum"] = SURUM
        m["veritabanlari"][ad] = {"tablolar": yeni,
                                  "guncelleme": (simdi or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")}
        _manifest_yaz(klasor, m)
    except Exception:
        for p in konan:
            p.unlink(missing_ok=True)
        for p, y in yedek.items():
            if y.exists():
                os.replace(y, p)
        _tmp_temizle(gecici.values())
        raise
    for y in yedek.values():
        y.unlink(missing_ok=True)
    for tablo in sonuc["kaldirilan"]:
        (klasor / eski[tablo]["dosya"]).unlink(missing_ok=True)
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
            _hayvancilik_dogrula(db)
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


# V2 §13: her kayıtta mümkün olduğunca bulunması istenen üst veri. Eşleme sütun ADINA göredir; JSON `payload`
# içindeki alanlar sayılmaz (ayrı sütunda olmayan bilgi sorguda süzülemez). "kimlik" ad değil kısıt ister.
META_ALANLARI = {
    "kimlik": None,
    "kaynak": ("source_url", "kaynak_url", "url", "citation", "sources", "evidence", "source_record", "input_sources",
               "comment_url", "koken_id"),
    "yayin_tarihi": ("yayin_tarihi", "published", "publication_date"),
    "donem": ("period", "donem", "year", "data_year", "week", "day"),
    "cografi_kapsam": ("region", "province", "province_code", "il", "ulke", "world_region"),
    "urun_konu": ("product", "product_code", "product_name", "tur", "kalem", "gosterge", "item", "metric", "subject",
                  "series"),
    "birim": ("unit", "birim"),
    "lisans": ("lisans", "license"),
    "kanit_seviyesi": ("kanit_duzeyi", "evidence_kind", "confidence", "evidence_level"),
    "dogrulama": ("verdict", "status", "olcum_turu"),
    "belirsizlik": ("spread_pct", "tolerance_pct", "belirsizlik", "uncertainty"),
    "surum": ("vintage", "version", "surum", "code_version"),
    "sha256": ("sha256", "file_sha"),
}
# Bu tablolarda `status` iş/işlem durumudur (kuyruk, çalışma, dosya değişimi, sayım), doğrulama sonucu değildir.
STATUS_DOGRULAMA_DEGIL = frozenset({"analysis_queue", "comparisons", "consistency_counts", "feasibility_studies",
                                    "server_runs", "source_files", "source_yield", "tuik_flows"})


def meta_kapsam(db):
    """Tablo başına 13 üst veri alanının hangi sütunla karşılandığı ve dolu satır oranı (ölçüm, tahmin değil)."""
    sonuc = {}
    for tablo, _ in tablolar(db):
        t = f'"{_ad(tablo)}"'
        n = int(db.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
        sut = {c: tip for c, tip in _sutunlar(db, t)}
        alanlar = {}
        for alan, adaylar in META_ALANLARI.items():
            if alan == "kimlik":
                k = anahtarlar(db, tablo)
                alanlar[alan] = {"sutun": ",".join(k[0]) if k else None, "dolu": 1.0 if k and n else (None if k else 0.0)}
                continue
            bulunan = [c for c in adaylar if c in sut
                       and not (alan == "dogrulama" and c == "status" and tablo in STATUS_DOGRULAMA_DEGIL)]
            if not bulunan:
                alanlar[alan] = {"sutun": None, "dolu": 0.0}
                continue
            dolu_ifade = " OR ".join(
                f"(\"{c}\" IS NOT NULL" + (f" AND trim(CAST(\"{c}\" AS VARCHAR)) NOT IN ('', '[]', '{{}}')" if
                                            sut[c] in ("VARCHAR", "JSON") or sut[c].endswith("[]") else "") + ")"
                for c in bulunan)
            d = int(db.execute(f"SELECT count(*) FILTER (WHERE {dolu_ifade}) FROM {t}").fetchone()[0])
            alanlar[alan] = {"sutun": ",".join(bulunan), "dolu": round(d / n, 4) if n else None}
        sonuc[tablo] = {"satir": n, "alanlar": alanlar}
    return sonuc


# --- Parquet geçiş yardımcıları (adım 2, PR-1) -------------------------------------------------------------
# #277/#297 sözleşmesinin (yaz/kur/dogrula/sorgu_karsilastir) üstüne iş akışlarının ihtiyaç duyduğu ince katman:
# çift biçimli okuma (Parquet varsa ondan, yoksa eski DuckDB), gidiş-dönüşlü Parquet yazımı, geçiş doğrulaması ve
# data dalına 90 MB üstü / WAL'lı / yarım dosya yazılmasını engelleyen kapı. Hiçbir iş akışına bağlı değildir.
#
#     python -m app.hazine_store hazirla ARCHIVE_DIZINI HEDEF.duckdb [--ad research] [--kaynak otomatik|parquet|duckdb]
#                                          [--eski-ile-karsilastir]
#     python -m app.hazine_store parquet-yaz ARCHIVE_DIZINI [--ad research]
#     python -m app.hazine_store gecis-dogrula ARCHIVE_DIZINI [--ad research ...]
#     python -m app.hazine_store data-kapisi ARCHIVE_DIZINI [--parquet-zorunlu research ...]
HAZINE_ALT = "hazine"
VERITABANLARI = ("research", "consistency", "tuik")
DATA_DOSYA_SINIRI = 90_000_000  # bayt; app.consistency.HARD_SIZE_LIMIT ile aynı (Git data dalı üst sınırı)
KAYNAKLAR = ("otomatik", "parquet", "duckdb")


class GecisHatasi(RuntimeError):
    """Geçiş sözleşmesi ihlali: işlem durur, mevcut dosyalar değişmez."""


def hazine_klasoru(arsiv_dizini):
    return Path(arsiv_dizini) / HAZINE_ALT


def eski_duckdb(arsiv_dizini, ad):
    return Path(arsiv_dizini) / f"{_ad(ad)}.duckdb"


def parquet_var(arsiv_dizini, ad):
    """Manifest bu veritabanını içeriyor mu (dosyaların bütünlüğü `kur` sırasında ayrıca doğrulanır)."""
    ad = _ad(ad)
    klasor = hazine_klasoru(arsiv_dizini)
    if not (klasor / MANIFEST).exists():
        return False
    return ad in manifest_oku(klasor).get("veritabanlari", {})


def _sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def _fsync_dosya(p):
    fd = os.open(p, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _fsync_dizin(p):
    fd = os.open(p, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _wal_denetle(db_yolu):
    wal = Path(str(db_yolu) + ".wal")
    if wal.exists():
        raise GecisHatasi(f"{Path(db_yolu).name}: yanında {wal.name} var (checkpoint edilmemiş yazım); işlem durdu")


def _tablolari_olc(db_yolu):
    with _baglan(db_yolu, read_only=True) as db:
        return {t: ozet(db, t)[0] for t, _ in tablolar(db)}


def _kopyala_dogrula(kaynak, gecici):
    shutil.copyfile(kaynak, gecici)
    if _sha256(kaynak) != _sha256(gecici):
        raise GecisHatasi(f"{Path(kaynak).name}: kopya SHA-256 kaynağıyla tutmuyor")


def hazirla(arsiv_dizini, hedef, ad="research", kaynak="otomatik", eski_ile_karsilastir=False):
    """Çalışma DuckDB'sini hazırlar. Dönüş: kullanılan kaynak, tablo/satır sayısı, karşılaştırma sonucu."""
    if kaynak not in KAYNAKLAR:
        raise ValueError(f"beklenmeyen kaynak: {kaynak!r}")
    ad = _ad(ad)
    hedef = Path(hedef)
    eski = eski_duckdb(arsiv_dizini, ad)
    var_parquet = parquet_var(arsiv_dizini, ad)
    secim = ("parquet" if var_parquet else "duckdb") if kaynak == "otomatik" else kaynak
    if secim == "parquet" and not var_parquet:
        raise GecisHatasi(f"{ad}: Parquet hazine yok ({hazine_klasoru(arsiv_dizini)})")
    if secim == "duckdb" and not eski.is_file():
        raise FileNotFoundError(f"{ad}: eski arşiv yok ({eski})")
    if hedef.exists() or Path(str(hedef) + ".wal").exists():
        raise FileExistsError(f"hedef zaten var, dokunulmadı: {hedef}")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_name(f".{hedef.name}.hazirlaniyor")
    _tmp_temizle([gecici])
    sonuc = {"ad": ad, "kaynak": secim, "eski_ile_karsilastirma": None}
    try:
        if secim == "parquet":
            kurulan = kur(hazine_klasoru(arsiv_dizini), gecici, ad)
            if eski_ile_karsilastir and eski.is_file():
                _wal_denetle(eski)
                fark = sorgu_karsilastir(eski, gecici)
                if fark:
                    raise GecisHatasi(f"{ad}: Parquet hazine eski DuckDB ile tutmuyor: " + "; ".join(fark[:10]))
                sonuc["eski_ile_karsilastirma"] = "ayni"
            sonuc.update({"tablo": kurulan["tablo"], "satir": kurulan["satir"]})
        else:
            _wal_denetle(eski)
            _kopyala_dogrula(eski, gecici)
            olcu = _tablolari_olc(gecici)
            sonuc.update({"tablo": len(olcu), "satir": sum(olcu.values())})
        if Path(str(gecici) + ".wal").exists():
            raise GecisHatasi(f"{ad}: geçici DuckDB yanında WAL kaldı")
        _fsync_dosya(gecici)
        if hedef.exists():  # kurulum sırasında hedef oluştuysa üzerine yazma
            raise FileExistsError(f"hedef zaten var, dokunulmadı: {hedef}")
        os.replace(gecici, hedef)
        _fsync_dizin(hedef.parent)
    except BaseException:
        _tmp_temizle([gecici])
        raise
    return sonuc


def calisma_ac(arsiv_dizini, ad="research"):
    """Yazıcı iş başı: archive/<ad>.duckdb yolunu çalışma kopyası yapar.

    Parquet manifest bu veritabanını içeriyorsa çalışma kopyası Parquet'ten kur ile kurulur ve yerel eski dosyanın
    yerine geçer (data dalındaki eski dosya değişmez). Manifest yoksa (ilk çalışma) eski DuckDB yerinde kalır.
    Commit öncesinde eski dosya eski_yerinde ile git HEAD'deki geri dönüş kopyasına döndürülür."""
    ad = _ad(ad)
    hedef = eski_duckdb(arsiv_dizini, ad)
    if parquet_var(arsiv_dizini, ad):
        gecici = hedef.with_name(f".{hedef.name}.calisma")
        _tmp_temizle([gecici])
        try:
            kurulan = kur(hazine_klasoru(arsiv_dizini), gecici, ad)
            if Path(str(gecici) + ".wal").exists():
                raise GecisHatasi(f"{ad}: kurulan çalışma kopyası yanında WAL kaldı")
            _fsync_dosya(gecici)
            Path(str(hedef) + ".wal").unlink(missing_ok=True)
            os.replace(gecici, hedef)
            _fsync_dizin(hedef.parent)
        except BaseException:
            _tmp_temizle([gecici])
            raise
        return {"ad": ad, "kaynak": "parquet", "tablo": kurulan["tablo"], "satir": kurulan["satir"]}
    if not hedef.is_file():
        raise FileNotFoundError(f"{ad}: Parquet manifest de eski arşiv de yok ({hedef})")
    _wal_denetle(hedef)
    olcu = _tablolari_olc(hedef)
    return {"ad": ad, "kaynak": "duckdb", "tablo": len(olcu), "satir": sum(olcu.values())}


def eski_yerinde(arsiv_dizini, ad="research"):
    """Commit öncesi: archive/<ad>.duckdb git HEAD'deki (data dalındaki) geri dönüş kopyasına döndürülür.

    Çalışma kopyası bu yolda değişmiş olabilir; kalıcı hâli Parquet'e yazıldıktan sonra eski dosya geri alınır,
    böylece eski DuckDB data dalına yeniden yazılmaz ve 90 MB üstü çalışma kopyası commit'e girmez."""
    import subprocess
    ad = _ad(ad)
    base = Path(arsiv_dizini)
    hedef = eski_duckdb(base, ad)
    kok = subprocess.run(["git", "-C", str(base), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if kok.returncode != 0:
        raise GecisHatasi(f"{base}: git deposu değil; eski DuckDB geri alınamaz")
    ust = Path(kok.stdout.strip()).resolve()
    rel = hedef.resolve().relative_to(ust).as_posix()
    var = subprocess.run(["git", "-C", str(ust), "cat-file", "-e", f"HEAD:{rel}"], capture_output=True)
    Path(str(hedef) + ".wal").unlink(missing_ok=True)
    if var.returncode != 0:
        hedef.unlink(missing_ok=True)
        return {"ad": ad, "durum": "HEAD_YOK_KALDIRILDI"}
    gecici = hedef.with_name(f".{hedef.name}.eski")
    with open(gecici, "wb") as f:
        r = subprocess.run(["git", "-C", str(ust), "show", f"HEAD:{rel}"], stdout=f)
    if r.returncode != 0:
        gecici.unlink(missing_ok=True)
        raise GecisHatasi(f"{rel}: HEAD'den okunamadı")
    os.replace(gecici, hedef)
    _fsync_dizin(hedef.parent)
    return {"ad": ad, "durum": "HEAD_GERI_ALINDI", "bayt": hedef.stat().st_size}


def parquet_yaz(arsiv_dizini, ad="research"):
    """Eski DuckDB'den Parquet hazineyi yazar (eski dosyaya yazmaz) ve gidiş-dönüşle doğrular."""
    ad = _ad(ad)
    eski = eski_duckdb(arsiv_dizini, ad)
    if not eski.is_file():
        raise FileNotFoundError(f"{ad}: eski arşiv yok ({eski})")
    _wal_denetle(eski)
    klasor = hazine_klasoru(arsiv_dizini)
    klasor.mkdir(parents=True, exist_ok=True)
    once_sha = _sha256(eski)
    yazilan = yaz(eski, klasor, ad)
    fark = dogrula(eski, klasor, ad)
    if fark:
        raise GecisHatasi(f"{ad}: Parquet hazine kaynakla tutmuyor: " + "; ".join(fark[:10]))
    deneme = klasor / f".{ad}.gidis-donus.duckdb"
    _tmp_temizle([deneme])
    try:
        kurulan = kur(klasor, deneme, ad)
        fark = sorgu_karsilastir(eski, deneme)
    finally:
        _tmp_temizle([deneme])
    if fark:
        raise GecisHatasi(f"{ad}: gidiş-dönüş kaynakla tutmuyor: " + "; ".join(fark[:10]))
    if _sha256(eski) != once_sha:
        raise GecisHatasi(f"{ad}: kaynak DuckDB yazım sırasında değişti")
    boyutlar = {p.relative_to(klasor).as_posix(): p.stat().st_size for p in sorted(klasor.rglob("*")) if p.is_file()}
    buyuk = {k: v for k, v in boyutlar.items() if v > DATA_DOSYA_SINIRI}
    if buyuk:
        raise GecisHatasi(f"{ad}: 90 MB üstü Parquet dosyası: {buyuk}")
    return {"ad": ad, "yazilan": yazilan["yazilan"], "ayni": len(yazilan["ayni"]),
            "kaldirilan": yazilan["kaldirilan"], "tablo": kurulan["tablo"], "satir": kurulan["satir"],
            "parquet_bayt": sum(v for k, v in boyutlar.items() if k.endswith(".parquet")),
            "en_buyuk_dosya_bayt": max(boyutlar.values()) if boyutlar else 0,
            "kaynak_bayt": eski.stat().st_size}


def temizle(arsiv_dizini, ad="research"):
    """Bilgi olmayan satırlar kalıcı arşive yazılmaz: `parquet-yaz` komutu yazımdan önce çağırır (app/hazine_temizligi.py)."""
    calisma = eski_duckdb(arsiv_dizini, _ad(ad))
    if ad != "research" or not calisma.is_file():
        return None
    _wal_denetle(calisma)
    from app import hazine_temizligi
    return hazine_temizligi.dene(calisma)


def gecis_dogrula(arsiv_dizini, adlar=VERITABANLARI):
    """Her veritabanı için Parquet hazine ile eski DuckDB'yi karşılaştırır (yalnız okur). Dönüş: ad -> rapor."""
    rapor = {}
    for ad in adlar:
        ad = _ad(ad)
        eski = eski_duckdb(arsiv_dizini, ad)
        if not parquet_var(arsiv_dizini, ad):
            rapor[ad] = {"durum": "PARQUET_YOK", "eski_duckdb": eski.is_file()}
            continue
        if not eski.is_file():
            rapor[ad] = {"durum": "ESKI_DUCKDB_YOK"}
            continue
        klasor = hazine_klasoru(arsiv_dizini)
        deneme = klasor / f".{ad}.gecis-dogrula.duckdb"
        _tmp_temizle([deneme])
        try:
            kurulan = kur(klasor, deneme, ad)
            fark = dogrula(eski, klasor, ad) + sorgu_karsilastir(eski, deneme)
        finally:
            _tmp_temizle([deneme])
        rapor[ad] = {"durum": "AYNI" if not fark else "FARKLI", "tablo": kurulan["tablo"], "satir": kurulan["satir"],
                     "fark": fark}
    return rapor


def data_kapisi(arsiv_dizini, *, sinir=DATA_DOSYA_SINIRI, parquet_zorunlu=()):
    """data dalına yazılacak arşiv dizinini denetler. Dönüş: dosya raporları; ihlalde GecisHatasi."""
    base = Path(arsiv_dizini)
    if not base.is_dir():
        raise GecisHatasi(f"arşiv dizini yok: {base}")
    raporlar, ihlaller = [], []
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(base).as_posix()
        boyut = p.stat().st_size
        durum = "OK"
        if boyut > sinir:
            durum = "SINIR_USTU"
        elif p.name.endswith(".duckdb.wal"):
            durum = "WAL_VAR"
        elif ".atomic-replace.journal.json" in p.name:
            durum = "YARIM_ATOMIK_ISLEM"
        elif p.name.endswith((".yaziliyor", ".onceki", ".kuruluyor", ".hazirlaniyor")):
            durum = "YARIM_PARQUET_YAZIMI"
        raporlar.append({"dosya": rel, "bayt": boyut, "durum": durum})
        if durum != "OK":
            ihlaller.append(f"file={rel} bytes={boyut} limit={sinir} status={durum}")
    for ad in parquet_zorunlu:
        if not parquet_var(base, ad):
            ihlaller.append(f"file={HAZINE_ALT}/{MANIFEST} status=PARQUET_YOK ad={ad}")
            continue
        kayit = manifest_oku(hazine_klasoru(base))["veritabanlari"][ad]["tablolar"]
        for t, k in sorted(kayit.items()):
            if not (hazine_klasoru(base) / k["dosya"]).is_file():
                ihlaller.append(f"file={HAZINE_ALT}/{k['dosya']} status=PARQUET_DOSYASI_YOK tablo={t}")
    for r in raporlar:
        print("DATA_KAPISI", json.dumps(r, ensure_ascii=False))
    if not ihlaller and (hazine_klasoru(base) / MANIFEST).exists():  # bozuk dizinde kayıt karşılaştırılmaz
        from app import azalma_kapisi
        azalma = azalma_kapisi.denetle(hazine_klasoru(base))
        print("AZALMA_KAPISI", json.dumps(azalma, ensure_ascii=False))
        ihlaller += azalma_kapisi.ihlaller(azalma)
    if ihlaller:
        raise GecisHatasi("data yazım kapısı reddetti: " + "; ".join(ihlaller))
    return raporlar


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
    k2 = sub.add_parser("karsilastir", help="iki DuckDB'nin sorgu sonuçlarını karşılaştırır")
    k2.add_argument("a")
    k2.add_argument("b")
    mk = sub.add_parser("meta", help="13 üst veri alanının tablo başına kapsamı (JSON)")
    mk.add_argument("arsiv", nargs="+")
    h = sub.add_parser("hazirla", help="geçiş: çalışma DuckDB'sini Parquet'ten (yoksa eski DuckDB'den) hazırlar")
    h.add_argument("arsiv_dizini")
    h.add_argument("hedef")
    h.add_argument("--ad", default="research")
    h.add_argument("--kaynak", choices=KAYNAKLAR, default="otomatik")
    h.add_argument("--eski-ile-karsilastir", action="store_true")
    ca = sub.add_parser("calisma-ac", help="geçiş: yazıcı iş başı; çalışma kopyasını Parquet'ten (yoksa eski DuckDB'den) açar")
    ca.add_argument("arsiv_dizini")
    ca.add_argument("--ad", default="research")
    ey = sub.add_parser("eski-yerinde", help="geçiş: commit öncesi eski DuckDB'yi git HEAD'deki geri dönüş kopyasına döndürür")
    ey.add_argument("arsiv_dizini")
    ey.add_argument("--ad", default="research")
    py = sub.add_parser("parquet-yaz", help="geçiş: <arşiv>/<ad>.duckdb'den <arşiv>/hazine Parquet'ini yazar ve doğrular")
    py.add_argument("arsiv_dizini")
    py.add_argument("--ad", default="research")
    gd = sub.add_parser("gecis-dogrula", help="geçiş: Parquet hazine ile eski DuckDB aynı mı (yalnız okur)")
    gd.add_argument("arsiv_dizini")
    gd.add_argument("--ad", action="append", default=[])
    dk = sub.add_parser("data-kapisi", help="geçiş: data dalına gidecek dizinde 90 MB üstü/WAL/yarım dosya ya da eksilen kayıt var mı")
    dk.add_argument("arsiv_dizini")
    dk.add_argument("--sinir", type=int, default=DATA_DOSYA_SINIRI)
    dk.add_argument("--parquet-zorunlu", action="append", default=[])
    a = ap.parse_args(argv)
    if a.komut in ("hazirla", "calisma-ac", "eski-yerinde", "parquet-yaz", "gecis-dogrula", "data-kapisi"):
        try:
            if a.komut == "hazirla":
                print("HAZINE_HAZIRLA", json.dumps(hazirla(a.arsiv_dizini, a.hedef, a.ad, a.kaynak,
                                                         a.eski_ile_karsilastir), ensure_ascii=False))
                return 0
            if a.komut == "calisma-ac":
                print("HAZINE_CALISMA_AC", json.dumps(calisma_ac(a.arsiv_dizini, a.ad), ensure_ascii=False))
                return 0
            if a.komut == "eski-yerinde":
                print("HAZINE_ESKI_YERINDE", json.dumps(eski_yerinde(a.arsiv_dizini, a.ad), ensure_ascii=False))
                return 0
            if a.komut == "parquet-yaz":
                if (temizlik := temizle(a.arsiv_dizini, a.ad)) is not None:
                    print("HAZINE_TEMIZLIK", json.dumps(temizlik, ensure_ascii=False))
                print("HAZINE_PARQUET_YAZ", json.dumps(parquet_yaz(a.arsiv_dizini, a.ad), ensure_ascii=False))
                return 0
            if a.komut == "gecis-dogrula":
                out = gecis_dogrula(a.arsiv_dizini, tuple(a.ad) or VERITABANLARI)
                print("HAZINE_GECIS_DOGRULA", json.dumps(out, ensure_ascii=False))
                return 1 if any(v["durum"] == "FARKLI" for v in out.values()) else 0
            data_kapisi(a.arsiv_dizini, sinir=a.sinir, parquet_zorunlu=tuple(a.parquet_zorunlu))
            print("HAZINE_DATA_KAPISI", json.dumps({"durum": "OK"}, ensure_ascii=False))
            return 0
        except (GecisHatasi, FileExistsError, FileNotFoundError, ValueError) as e:
            print(f"::error::{type(e).__name__}: {e}", file=sys.stderr)
            return 1
    if a.komut == "karsilastir":
        fark = sorgu_karsilastir(a.a, a.b)
        print("HAZINE_KARSILASTIR", json.dumps({"fark": fark}, ensure_ascii=False))
        return 1 if fark else 0
    if a.komut == "meta":
        out = {}
        for p in a.arsiv:
            with _baglan(p, read_only=True) as db:
                out[Path(p).stem] = meta_kapsam(db)
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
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
