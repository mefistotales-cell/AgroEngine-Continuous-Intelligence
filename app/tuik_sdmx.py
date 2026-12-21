"""TÜİK resmî SDMX servisi toplayıcısı (sunucuda; kullanıcının kendi API anahtarıyla, salt okur).

Akışlar config/tuik_sdmx.json'da: tarımsal girdi fiyat endeksi, tarım işçisi ücretleri, tarım ürünleri üretici
fiyatları, süt ürünleri. Bitkisel üretim (alan/üretim/verim) SDMX servisinde henüz yok (8 Aralık 2026, 539 akış
tarandı); o tablolar editörün portaldan indirdiği Excel dosyalarından okunur (app/tuik_tables.py).

Kimlik doğrulama: API anahtarı → erişim belirteci (giris.tuik.gov.tr, client_id nsi-ws-consumer) → Bearer.
Anahtar /etc/agroengine/tuik-api-key dosyasından okunur; anahtar ve belirteç hiçbir yere yazılmaz.

Değişiklik kontrolü: her akışın SDMX-CSV yanıtının SHA-256 özeti son özetle karşılaştırılır; aynıysa yeniden
ayrıştırılmaz. Değişen yanıt yerel arşive yazılır ($STATE/tuik/files/<akış>-<özet>.csv), gözlemler
$STATE/tuik/observations.json'a. Sunucu paketi bunu taşır; GitHub (server_sync merge) hazineye
`tuik_observations` ve `tuik_flows` tablolarına yazar (tek yazar kuralı).

Kullanım (sunucu döngüsü): python -m app.tuik_sdmx --state /var/lib/agroengine
"""
from app.consistency import open_archive_db
import argparse
import csv
import hashlib
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config/tuik_sdmx.json"
TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
BASE = "https://nsiws.tuik.gov.tr/rest/"
KEY_FILE = "/etc/agroengine/tuik-api-key"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
CSV_ACCEPT = "application/vnd.sdmx.data+csv;version=2.0"
MIN_INTERVAL_S = 12.5  # TÜİK servisine iki istek arasında en az bekleme (belirteç dahil)
META_COLS = {"STRUCTURE", "STRUCTURE_ID", "STRUCTURE_NAME", "ACTION", "DATAFLOW"}


def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}


def _urlopen_retry(req, timeout, read_limit=None, retries=2, sleep=time.sleep, opener_fn=None):
    """Geçici ağ/TLS el sıkışma zaman aşımı ve 429/5xx yanıtlarında sınırlı geri çekilmeyle yeniden dener.
    TLS doğrulaması her zaman açıktır (app.tls.urlopen); 401/403/404 yeniden denenmez."""
    from app import tls
    call = opener_fn or tls.urlopen
    last = None
    for attempt in range(retries + 1):
        try:
            with call(req, timeout=timeout) as r:
                return r.read() if read_limit is None else r.read(read_limit)
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in TRANSIENT_HTTP_CODES or attempt >= retries:
                raise
        except (TimeoutError, urllib.error.URLError, OSError) as e:
            last = e
            if attempt >= retries:
                raise
        sleep(1.5 * (attempt + 1))
    raise last  # pragma: no cover


def token(api_key, opener=None):
    body = urllib.parse.urlencode({"grant_type": "password", "client_id": "nsi-ws-consumer", "api_key": api_key}).encode()
    if opener:
        return opener("token", body)
    req = urllib.request.Request(TOKEN_URL, data=body, headers={"User-Agent": AGENT})
    tok = json.loads(_urlopen_retry(req, timeout=30)).get("access_token")
    if not tok:
        raise PermissionError("erişim belirteci alınamadı")
    return tok


def list_flows(tok, opener=None):
    """Servisteki veri akışları: [(id, ad)] (Türkçe ad varsa o)."""
    url = BASE + "dataflow/TR/all/latest"
    if opener:
        raw = opener(url, None)
    else:
        req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Authorization": "Bearer " + tok,
                                                   "Accept": "application/vnd.sdmx.structure+json;version=1.0"})
        raw = _urlopen_retry(req, timeout=120, read_limit=30_000_000)
    flows = json.loads(raw)["data"]["dataflows"]
    return [(f["id"], (f.get("names") or {}).get("tr") or f.get("name") or f["id"]) for f in flows]


def _token_boundary_pattern(keywords):
    """Sözcük/belirteç başında eşleşen desen (ör. ET_ yalnız ayrı belirteçse; FAALIYET_/IKAMET_/INTERNET_ eşleşmez)."""
    import re
    parts = [re.escape(k) for k in keywords if k]
    return re.compile(r"(?:^|[^A-Za-z0-9ÇĞİÖŞÜçğıöşü])(?:" + "|".join(parts) + r")", re.I)


def discover(flows, cfg):
    """Tarımla ilgili bütün erişilebilir akışlar: ad ya da kimlikte sözcük başından anahtar sözcük geçen ve
    dışlama listesine takılmayanlar (yapılandırmadakiler hariç), en çok max_flows. Tür 'auto' (fiyat/ücret/
    endeks/üretim ayrımı yapılmaz; doğrulanmış sayıya katılmaz)."""
    import re
    d = cfg.get("discover") or {}
    if not d or not d.get("keywords"):
        return []
    pattern = _token_boundary_pattern(d["keywords"])
    excludes = d.get("exclude_keywords") or []
    ex_pattern = re.compile("|".join(re.escape(k) for k in excludes if k), re.I) if excludes else None
    known = {f["id"] for f in cfg["flows"]}
    out = []
    for fid, name in flows:
        if fid in known:
            continue
        hay = f"{fid} {name}"
        if ex_pattern and ex_pattern.search(hay):
            continue
        if pattern.search(hay):
            out.append({"id": fid, "label": name, "kind": "auto"})
    return sorted(out, key=lambda f: f["id"])[: d.get("max_flows", 40)]


def fetch_csv(flow, start, tok, opener=None):
    url = f"{BASE}data/{flow}/all?" + urllib.parse.urlencode({"startPeriod": start})
    if opener:
        return url, opener(url, None)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": CSV_ACCEPT, "Authorization": "Bearer " + tok})
    return url, _urlopen_retry(req, timeout=180, read_limit=60_000_000)


def parse(raw, spec, url, accessed, limit):
    """SDMX-CSV 2.0 → gözlemler. Boyutlar başlıkta ACTION ile TIME_PERIOD arasındaki sütunlardır (özellikler
    OBS_VALUE'dan sonra gelir; akıştan akışa adları değişir: UNIT_MEAS, GOZLEM_DURUMU, ONDALIK...). Seri anahtarı
    boyut değerlerinden kurulur. Değeri sayı olmayan ya da dönemi olmayan satır alınmaz."""
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    header = next(reader, [])
    if "TIME_PERIOD" not in header or "OBS_VALUE" not in header:
        raise ValueError("SDMX-CSV başlığı beklenen biçimde değil")
    start = header.index("ACTION") + 1 if "ACTION" in header else 0
    dim_cols = [c for c in header[start:header.index("TIME_PERIOD")] if c not in META_COLS]
    out = []
    for values in reader:
        r = dict(zip(header, values))
        period, value = (r.get("TIME_PERIOD") or "").strip(), (r.get("OBS_VALUE") or "").strip()
        try:
            float(value)
        except ValueError:
            continue
        if not period:
            continue
        dims = {c: r[c] for c in dim_cols if r.get(c) not in (None, "")}
        series = ".".join(f"{k}={dims[k]}" for k in sorted(dims))
        unit = r.get("UNIT_MEASURE") or r.get("UNIT_MEAS") or spec.get("unit") or ""
        mult = r.get("UNIT_MULT")
        if mult not in (None, "", "0"):
            unit = f"{unit} ×10^{mult}".strip()
        out.append({"flow": spec["id"], "kind": spec["kind"], "series": series, "dims": dims, "period": period, "value": value,
                    "unit": unit, "source": url,
                    "citation": config()["citation"].format(label=spec["label"], flow=spec["id"], date=accessed)})
        if len(out) >= limit:
            return out, True  # satır sınırına takıldı: raporda "kesildi"
    return out, False


class Pacer:
    """İstekler arası en az MIN_INTERVAL_S bekleme (sahte saatle test edilir)."""

    def __init__(self, interval=MIN_INTERVAL_S, sleep=None, clock=None):
        import time
        self.interval, self.sleep, self.clock, self.last = interval, sleep or time.sleep, clock or time.monotonic, None

    def wait(self):
        if self.last is not None:
            gap = self.interval - (self.clock() - self.last)
            if gap > 0:
                self.sleep(gap)
        self.last = self.clock()


def _unauthorized(e):
    return getattr(e, "code", None) == 401


def collect(state, key_file=KEY_FILE, opener=None, today=None, sleep=None, clock=None):
    cfg = config()
    state = Path(state) / "tuik"
    files = state / "files"
    files.mkdir(parents=True, exist_ok=True)
    meta_path, obs_path = state / "meta.json", state / "observations.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    observations = json.loads(obs_path.read_text()) if obs_path.exists() else {}
    accessed = (today or datetime.now(timezone.utc).date()).isoformat()
    report = {"status": "ok", "flows": {}, "errors": []}
    key_path = Path(key_file)
    if not key_path.exists():
        report.update(status="anahtar yok")
        _write(state, report, meta, observations)
        return report
    pacer = Pacer(sleep=sleep, clock=clock)
    api_key = key_path.read_text(encoding="utf-8").strip()
    try:
        pacer.wait()
        tok = token(api_key, opener)
    except Exception as e:  # anahtar ya da belirteç metni hata iletisine konmaz
        report.update(status="belirteç alınamadı", errors=[f"belirteç: {type(e).__name__}"])
        _write(state, report, meta, observations)
        return report
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    specs = list(cfg["flows"])
    if cfg.get("discover"):
        try:
            pacer.wait()
            extra = discover(list_flows(tok, opener), cfg)
            specs += extra
            report["discovered"] = [f["id"] for f in extra]
        except Exception as e:
            report["errors"].append(f"akış listesi: {type(e).__name__}: {getattr(e, 'code', '')}")
    for spec in specs:
        fid = spec["id"]
        try:
            start = spec.get("start_period", cfg["start_period"])
            pacer.wait()
            try:
                url, raw = fetch_csv(fid, start, tok, opener)
            except Exception as e:
                if not _unauthorized(e):
                    raise
                pacer.wait()  # belirtecin süresi dolmuş olabilir: bir kez yenilenir, istek bir kez tekrarlanır
                tok = token(api_key, opener)
                pacer.wait()
                url, raw = fetch_csv(fid, start, tok, opener)
            digest = hashlib.sha256(raw).hexdigest()
            prev = meta.get(fid, {})
            if prev.get("sha256") == digest and fid in observations:
                meta[fid] = {**prev, "last_seen": now, "status": "değişmedi"}
            else:
                (files / f"{fid}-{digest[:16]}.csv").write_bytes(raw)  # yerel arşiv (özet adıyla)
                observations[fid], cut = parse(raw, spec, url, accessed, cfg.get("max_rows_per_flow", 20000))
                meta[fid] = {"sha256": digest, "size": len(raw), "url": url, "first_seen": prev.get("first_seen") or now,
                             "last_seen": now, "last_changed": now, "status": "yeni" if not prev else "değişti",
                             "rows": len(observations[fid]), "truncated": cut, "label": spec["label"], "kind": spec["kind"]}
            report["flows"][fid] = {k: meta[fid].get(k) for k in ("status", "rows")}
            if meta[fid].get("truncated"):
                report["flows"][fid]["kesildi"] = True
                report.setdefault("kesildi", []).append(fid)
        except Exception as e:
            report["errors"].append(f"{fid}: {type(e).__name__}: {getattr(e, 'code', '')}")
    zero_row_flows = sorted(fid for fid, info in report["flows"].items() if not (info.get("rows") or 0))
    report["checked_at"] = now
    report["expected_flows"] = len(specs)
    report["ok_flows"] = len(report["flows"])
    report["zero_row_flows"] = zero_row_flows
    report["error_count"] = len(report["errors"])
    if zero_row_flows:
        report.setdefault("warnings", []).append(f"sıfır satırlı akışlar: {', '.join(zero_row_flows)}")
    if report["errors"]:
        report["status"] = "kısmi" if report["flows"] else "erişilemedi"
    elif zero_row_flows:
        report["status"] = "kısmi" if len(zero_row_flows) < len(report["flows"]) else "boş_yanıt"
    elif not report["flows"]:
        report["status"] = "boş_yanıt"
    _write(state, report, meta, observations)
    print("TUIK_SDMX " + json.dumps(report, ensure_ascii=False))
    return report


def _write(state, report, meta, observations):
    state.mkdir(parents=True, exist_ok=True)
    for name, data in (("meta.json", meta), ("observations.json", observations), ("report.json", report)):
        tmp = state / (name + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False))
        tmp.replace(state / name)


RESEND_HOURS = 72  # değişen akış 3 gün boyunca pakette kalır (eşitleme 2 saatte bir; kaçırılırsa yeniden denenir)


def bundle(state, now=None):
    """Sunucu paketine giren bölüm: bütün akış kayıtları + yalnız son 72 saatte değişen akışların gözlemleri.
    Değişmeyen akışlar hazinede zaten vardır (birleştirme tekrar yazmaz); paket küçük kalır."""
    d = Path(state) / "tuik"
    try:
        meta = json.loads((d / "meta.json").read_text())
        obs = json.loads((d / "observations.json").read_text())
        report = json.loads((d / "report.json").read_text())
    except (OSError, ValueError):
        return None
    now = now or datetime.now(timezone.utc)
    cutoff = (now.replace(tzinfo=timezone.utc) if now.tzinfo is None else now).timestamp() - RESEND_HOURS * 3600

    def recent(m):
        try:
            return datetime.fromisoformat(m.get("last_changed") or "").timestamp() >= cutoff
        except ValueError:
            return True
    fresh = [fid for fid, m in meta.items() if recent(m)]
    return {"report": report, "flows": meta, "observations": [o for fid in fresh for o in obs.get(fid, [])]}


DDL = ("CREATE TABLE IF NOT EXISTS tuik_observations (flow VARCHAR, kind VARCHAR, series VARCHAR, dims JSON, period VARCHAR, "
       "value VARCHAR, unit VARCHAR, source VARCHAR, citation VARCHAR, first_seen VARCHAR, last_seen VARCHAR, "
       "PRIMARY KEY (flow, series, period, value))")
FLOWS_DDL = ("CREATE TABLE IF NOT EXISTS tuik_flows (flow VARCHAR PRIMARY KEY, label VARCHAR, kind VARCHAR, sha256 VARCHAR, "
             "rows INTEGER, status VARCHAR, last_seen VARCHAR, last_changed VARCHAR)")


TUIK_DB_NAME = "tuik.duckdb"  # hazineyle aynı klasörde (archive/tuik.duckdb)
_TABLES = ("tuik_observations", "tuik_flows")


def tuik_file(archive):
    """TÜİK SDMX tabloları research.duckdb'de değil, kardeş tuik.duckdb dosyasındadır (8 Aralık 2026: hazine 17 MB'tan
    76 MB'a çıktı, iş akışlarının sınırı 90 MB; TÜİK SDMX tek başına ~32 MB)."""
    return Path(archive).with_name(TUIK_DB_NAME)


def migrate_from_archive(archive):
    """Eski TÜİK tabloları research.duckdb içindeyse tuik.duckdb'ye kopyalar, hazineden düşürür ve hazineyi küçültür.
    tuik.duckdb'de tablo zaten varsa üzerine yazılmaz (yalnız hazineden düşürülür). Taşıma olduysa True."""
    import duckdb
    from app import consistency
    archive = Path(archive)
    if not archive.exists():
        return False
    with open_archive_db(str(archive), read_only=True) as db:
        present = [t for t in _TABLES if t in {r[0] for r in db.execute("SHOW TABLES").fetchall()}]
    if not present:
        return False
    target = tuik_file(archive)
    with open_archive_db(str(target)) as tdb:
        tdb.execute(DDL)
        tdb.execute(FLOWS_DDL)
        tdb.execute(f"ATTACH '{archive.as_posix()}' AS src (READ_ONLY)")
        for t in present:
            if tdb.execute(f"SELECT count(*) FROM {t}").fetchone()[0] == 0:
                tdb.execute(f"INSERT INTO {t} SELECT * FROM src.{t}")
        tdb.execute("DETACH src")
        tdb.execute("CHECKPOINT")
    with open_archive_db(str(archive)) as db:
        for t in present:
            db.execute(f"DROP TABLE IF EXISTS {t}")
        db.execute("CHECKPOINT")
    consistency._rewrite_database(archive)  # DuckDB VACUUM dosyayı küçültmez; canlı tablolar yeni dosyaya yazılır
    return True


def merge_file(archive, section, stamp):
    """server-sync: eski tabloları taşır, paket bölümünü tuik.duckdb'ye yazar."""
    import duckdb
    migrated = migrate_from_archive(archive)
    if not section and not tuik_file(archive).exists():
        return {"new": 0, "migrated": migrated}
    with open_archive_db(str(tuik_file(archive))) as tdb:
        tdb.execute("BEGIN")
        try:
            out = merge(tdb, section or {}, stamp)
            tdb.execute("COMMIT")
        except Exception:
            tdb.execute("ROLLBACK")
            raise
        if "total" not in out:
            out["total"] = tdb.execute("SELECT count(*) FROM tuik_observations").fetchone()[0] if \
                "tuik_observations" in {r[0] for r in tdb.execute("SHOW TABLES").fetchall()} else 0
    return {**out, "migrated": migrated}


def series_counts(archive):
    """Hedef raporu için: tür başına gözlem sayısı (tuik.duckdb; yoksa boş)."""
    import duckdb
    path = tuik_file(archive)
    if not path.exists():
        return {}
    with open_archive_db(str(path), read_only=True) as tdb:
        if "tuik_observations" not in {r[0] for r in tdb.execute("SHOW TABLES").fetchall()}:
            return {}
        return dict(tdb.execute("SELECT kind, count(*) FROM tuik_observations GROUP BY kind ORDER BY kind").fetchall())


def merge(db, section, stamp):
    """GitHub tarafı (server-sync): paket bölümünü hazineye yazar. Aynı (akış, seri, dönem, değer) yeniden yazılmaz;
    değer değişirse yeni satır olur (eskisi silinmez)."""
    if not section:
        return {"new": 0}
    db.execute(DDL)
    db.execute(FLOWS_DDL)
    # Toplu birleştirme (8 Aralık 2026): satır satır SELECT/UPDATE 178 bin gözlemde server-sync'in 10 dakika sınırını
    # aştı. Geçici tabloya toplu yazılır; var olanların last_seen'i güncellenir, olmayanlar eklenir (aynı kural).
    before = db.execute("SELECT count(*) FROM tuik_observations").fetchone()[0]
    db.execute("CREATE OR REPLACE TEMP TABLE tuik_incoming AS SELECT * FROM tuik_observations LIMIT 0")
    rows, seen = [], set()
    for o in section.get("observations", []):
        key = (o["flow"], o["series"], o["period"], o["value"])
        if key in seen:
            continue
        seen.add(key)
        rows.append([o["flow"], o["kind"], o["series"], json.dumps(o.get("dims"), ensure_ascii=False), o["period"], o["value"],
                     o.get("unit"), o["source"], o.get("citation"), stamp, stamp])
    if rows:
        db.executemany("INSERT INTO tuik_incoming VALUES (?,?,?,?,?,?,?,?,?,?,?)", rows)
        db.execute("UPDATE tuik_observations AS t SET last_seen = ? FROM tuik_incoming AS i "
                   "WHERE t.flow = i.flow AND t.series = i.series AND t.period = i.period AND t.value = i.value", [stamp])
        db.execute("INSERT INTO tuik_observations SELECT i.* FROM tuik_incoming AS i WHERE NOT EXISTS ("
                   "SELECT 1 FROM tuik_observations AS t WHERE t.flow = i.flow AND t.series = i.series "
                   "AND t.period = i.period AND t.value = i.value)")
    db.execute("DROP TABLE IF EXISTS tuik_incoming")
    new = db.execute("SELECT count(*) FROM tuik_observations").fetchone()[0] - before
    for fid, m in (section.get("flows") or {}).items():
        db.execute("INSERT OR REPLACE INTO tuik_flows VALUES (?,?,?,?,?,?,?,?)",
                   [fid, m.get("label"), m.get("kind"), m.get("sha256"), m.get("rows"), m.get("status"), m.get("last_seen"),
                    m.get("last_changed")])
    return {"new": new, "total": db.execute("SELECT count(*) FROM tuik_observations").fetchone()[0]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default="/var/lib/agroengine")
    ap.add_argument("--key-file", default=KEY_FILE)
    a = ap.parse_args(argv)
    collect(a.state, a.key_file)


if __name__ == "__main__":
    main()
