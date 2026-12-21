"""Resmî veri dosyaları için değişiklik kontrollü indirme ve yerel arşiv (salt okur kaynaklardan).

Her çalışmada aynı dosyayı yeniden indirip işlemek yerine:
1. Hazinedeki `source_files` kaydından son ETag / Last-Modified okunur ve koşullu istek gönderilir
   (If-None-Match / If-Modified-Since). Sunucu 304 derse dosya değişmemiştir; indirilmez.
2. Sunucu koşullu isteği desteklemiyorsa dosya indirilir ve SHA-256 özeti son özetle karşılaştırılır; aynıysa
   "değişmedi" sayılır, yeniden işlenmez.
3. Değişen ya da yeni dosya yerel arşive (önbellek klasörü, özet adıyla) yazılır; değişmeyen dosya gerekirse
   oradan okunur. Arşivdeki kayıt: adres, ETag, Last-Modified, özet, boyut, ilk/son görülme, son değişme.

Yalnız HTTPS; izinli alan adı ve robots.txt denetimi çağıran modülündür (pdf_tables, cost_discovery, tuik).
"""
from app.consistency import open_archive_db
import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DDL = ("CREATE TABLE IF NOT EXISTS source_files (url VARCHAR PRIMARY KEY, etag VARCHAR, last_modified VARCHAR, "
       "sha256 VARCHAR, size BIGINT, first_seen VARCHAR, last_seen VARCHAR, last_changed VARCHAR, status VARCHAR)")


def load_meta(archive):
    """{url: kayıt} — hazine yoksa ya da tablo yoksa boş (ilk çalışma)."""
    if not archive or not Path(archive).exists():
        return {}
    import duckdb
    with open_archive_db(str(archive), read_only=True) as db:
        if "source_files" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return {}
        cols = [d[0] for d in db.execute("SELECT * FROM source_files LIMIT 0").description]
        return {r[0]: dict(zip(cols, r)) for r in db.execute("SELECT * FROM source_files").fetchall()}


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="minutes")


TRANSIENT_HTTP_CODES = {429, 502, 503, 504}


def fetch(url, meta=None, opener=None, cache_dir=None, agent="AgroEngineResearch", max_bytes=40_000_000, timeout=60,
          retries=2, sleep=time.sleep):
    """→ {"status": "yeni" | "değişti" | "değişmedi", "data": bytes | None, "meta": kayıt}.

    "değişmedi" durumunda data, yerel arşivde dosya varsa oradan okunur; yoksa None (çağıran işlemeyi atlar).
    opener(url, headers) → (http_status, headers, bytes) testler içindir.
    Geçici ağ/TLS el sıkışma zaman aşımı ve 429/502/503/504 yanıtlarında sınırlı geri çekilmeyle yeniden dener;
    TLS doğrulaması her zaman açıktır (app.tls.urlopen)."""
    if not str(url).startswith("https://"):
        raise ValueError("HTTPS adres gerekli")
    meta = dict(meta or {})
    headers = {"User-Agent": agent}
    if meta.get("etag"):
        headers["If-None-Match"] = meta["etag"]
    if meta.get("last_modified"):
        headers["If-Modified-Since"] = meta["last_modified"]
    if opener:
        code, resp_headers, data = opener(url, headers)
    else:
        from app import tls
        req = urllib.request.Request(url, headers=headers)
        for attempt in range(retries + 1):
            try:
                with tls.urlopen(req, timeout=timeout) as r:
                    code, resp_headers, data = r.status, dict(r.headers), r.read(max_bytes + 1)
                break
            except urllib.error.HTTPError as e:
                if e.code == 304:
                    code, resp_headers, data = 304, dict(e.headers or {}), b""
                    break
                if e.code not in TRANSIENT_HTTP_CODES or attempt >= retries:
                    raise
            except (TimeoutError, urllib.error.URLError, OSError):
                if attempt >= retries:
                    raise
            sleep(1.5 * (attempt + 1))
    now = _now()
    cached = _cached(cache_dir, meta.get("sha256"), url)
    if code == 304:
        meta.update(last_seen=now, status="değişmedi")
        return {"status": "değişmedi", "data": cached, "meta": meta}
    if len(data) > max_bytes:
        raise ValueError("dosya çok büyük")
    digest = hashlib.sha256(data).hexdigest()
    rh = {k.lower(): v for k, v in (resp_headers or {}).items()}
    status = "yeni" if not meta.get("sha256") else ("değişmedi" if digest == meta["sha256"] else "değişti")
    meta.update(url=url, etag=rh.get("etag") or meta.get("etag"), last_modified=rh.get("last-modified") or meta.get("last_modified"),
                sha256=digest, size=len(data), first_seen=meta.get("first_seen") or now, last_seen=now, status=status)
    if status != "değişmedi":
        meta["last_changed"] = now
    if cache_dir:
        _store(cache_dir, digest, url, data)
    return {"status": status, "data": data, "meta": meta}


def head(url, meta=None, opener=None, agent="AgroEngineResearch", timeout=60):
    """Yalnız başlık (HEAD, koşullu): büyük dosyayı indirmeden değişti mi? ETag / Last-Modified / boyutla karar verir.
    → {"status": "yeni" | "değişti" | "değişmedi", "data": None, "meta": kayıt}"""
    if not str(url).startswith("https://"):
        raise ValueError("HTTPS adres gerekli")
    meta = dict(meta or {})
    headers = {"User-Agent": agent}
    if meta.get("etag"):
        headers["If-None-Match"] = meta["etag"]
    if meta.get("last_modified"):
        headers["If-Modified-Since"] = meta["last_modified"]
    if opener:
        code, resp_headers, _ = opener(url, headers)
    else:
        from app import tls
        req = urllib.request.Request(url, headers=headers, method="HEAD")
        try:
            with tls.urlopen(req, timeout=timeout) as r:
                code, resp_headers = r.status, dict(r.headers)
        except urllib.error.HTTPError as e:
            if e.code != 304:
                raise
            code, resp_headers = 304, {}
    now = _now()
    rh = {k.lower(): v for k, v in (resp_headers or {}).items()}
    if code == 304:
        meta.update(last_seen=now, status="değişmedi")
        return {"status": "değişmedi", "data": None, "meta": meta}
    sig = "|".join(str(rh.get(k, "")) for k in ("etag", "last-modified", "content-length"))
    digest = "head:" + hashlib.sha256(sig.encode()).hexdigest()
    status = "yeni" if not meta.get("sha256") else ("değişmedi" if digest == meta["sha256"] else "değişti")
    meta.update(url=url, etag=rh.get("etag"), last_modified=rh.get("last-modified"), sha256=digest,
                size=int(rh["content-length"]) if str(rh.get("content-length", "")).isdigit() else None,
                first_seen=meta.get("first_seen") or now, last_seen=now, status=status)
    if status != "değişmedi":
        meta["last_changed"] = now
    return {"status": status, "data": None, "meta": meta}


def _name(digest, url):
    ext = Path(url.split("?")[0]).suffix.lower()[:6] or ".bin"
    return f"{digest}{ext}"


def _store(cache_dir, digest, url, data):
    p = Path(cache_dir)
    p.mkdir(parents=True, exist_ok=True)
    target = p / _name(digest, url)
    if not target.exists():
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(target)


def _cached(cache_dir, digest, url):
    if not cache_dir or not digest:
        return None
    f = Path(cache_dir) / _name(digest, url)
    return f.read_bytes() if f.exists() else None


def persist(metas, archive):
    """Dosya kayıtlarını hazineye yazar (tek yazar: GitHub persist işi)."""
    import duckdb
    from contextlib import closing
    rows = [m for m in metas if m and m.get("url") and m.get("sha256")]
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        for m in rows:
            db.execute("INSERT OR REPLACE INTO source_files VALUES (?,?,?,?,?,?,?,?,?)",
                       [m["url"], m.get("etag"), m.get("last_modified"), m["sha256"], m.get("size"), m.get("first_seen"),
                        m.get("last_seen"), m.get("last_changed"), m.get("status")])
        total = db.execute("SELECT count(*) FROM source_files").fetchone()[0]
    print("SOURCE_FILES " + json.dumps({"rows": len(rows), "total": total,
                                         "changed": sum(m.get("status") in ("yeni", "değişti") for m in rows)}, ensure_ascii=False))
    return total
