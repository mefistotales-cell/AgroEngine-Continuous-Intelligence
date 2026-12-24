"""Sunucu ↔ ortak bilgi hazinesi (tek yazar kuralı). Yapay zekâ kullanmaz, yayın yok.

Ortak hazine `data` dalındaki research.duckdb'dir. Sunucu GitHub'a yazmaz; her döngü sonunda bir paket yazar
(`export`). GitHub iş akışı (`server-sync.yml`) paketi SSH ile yalnızca okuyarak çeker ve hazineye birleştirir
(`ingest`). Kaynak okuma çalışması sunucunun bulduğu olası Türkiye karşılıklarını eksiklere ekler (`attach`).

Paket (schema 1): hazineye ulaşmamış bütün çalışmaların (app/calisma_kaydi.py) ve son RUNS_IN_BUNDLE çalışmanın zamanı, durumu, başarısız adımları, adım listesi, Türkiye
karşılığı adayları; sunucu kodu sürümü ve kaynak ölçüsü (bellek, disk, yük). Birleştirme yinelenebilirdir: aynı
çalışma iki kez gelirse kayıt çoğalmaz; aktarma ne kadar durursa dursun ulaşmayan çalışma sonraki pakette yine gelir.

Saatlik bekçi `watch/github-watch.json` dosyasına yazar. Döngü bunu pakete 4 saatte bir kopyalar.
`server-sync` çekiminde `apply-watch` aynı dosyayı yeniden okur; daha yeni `checked_at` kaydı
(`kicked`, `kick_errors` ile) `github_schedule` olur.

Kod sürümü önce `/opt/agroengine/CODE_VERSION` dosyasından okunur (deploy, kip 0644, tam commit). Dosya yoksa
ya da commit değilse git denenir. İkisi de olmazsa `code_version` boştur; git hatası `code_version_error`
alanına yazılır (gizli bilgi yok).

Tablolar:
  server_runs        çalışma başına tek satır (ts birincil anahtar)
  turkey_candidates  (eksik, adres) başına tek satır; ilk/son görülme. Kanıt değildir; editör inceler.
  search_engine_runs (çalışma, arama motoru) başına tek satır: sorgu, sonuç getirdiği sorgu, sonuç, cevapsız
                     sayısı ve en sık 3 neden (SearXNG `unresponsive_engines`). Motor başına bağımsız başarı ölçümü.
  world_candidates   çok dilli dünya araması: (eksik, adres) başına tek satır; dil, sorgu, alan adı ülke uzantısı,
                     ilk/son görülme. Türkiye karşılığı ve bağımsız kanıt değildir; editör inceler.
  server_source_status (çalışma, kaynak) başına tek satır: sunucudaki okuma durumu, hata, öğe sayısı. GitHub'ın
                     okuyamadığı kaynakların (Türkiye kamu siteleri yabancı IP'ye kapalı) sunucuda okunup okunmadığı.

Dağıtık toplama (13 Aralık 2026, `app/toplama_paketi`): sunucu topladığı bilgiyi türüne göre paket zarfına koyar
(kaynak, tarih, lisans, sürüm, doğrulama=aday, SHA-256); paketler `paketler` alanında gelir, `server_packages`'a
kimliğiyle bir kez yazılır, türün birleştiricisine verilir. `haber`: hazinede henüz OLMAYAN makaleler (kanonik adres)
`research_memory.store` ile eklenir, var olana dokunulmaz. `kaynak_durumu`: `server_source_status` ve ortam başarı
hafızası (`kaynak_ortam_basari`). Birleştiricisi olmayan tür onaylanmaz, sunucuda bekler.
"""
from app.consistency import open_archive_db
import argparse
import json
import os
import re
import subprocess
import sys
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path
import urllib.request

SCHEMA = 1
RUNS_IN_BUNDLE = 6
TS = re.compile(r"^\d{8}T\d{6}Z$")
CODE_VERSION_FILE = Path("/opt/agroengine/CODE_VERSION")
APP_GIT = "/opt/agroengine/app"
_SHA = re.compile(r"^[0-9a-f]{7,40}$")
# Git çıktısında anahtar/belirteç kalmasın (ghp_, Bearer, token=…).
_SECRET = re.compile(r"(?:ghp_|github_pat_|ghs_|glpat-|xox[baprs]-|AKIA)[A-Za-z0-9_\-]{8,}"
                     r"|Bearer\s+\S+|(?i:\b(?:token|password|secret|api[_-]?key)=\S+)")
RUNS_DDL = ("CREATE TABLE IF NOT EXISTS server_runs (ts VARCHAR PRIMARY KEY, status VARCHAR, failed JSON, news_items INTEGER, "
            "code_version VARCHAR, steps JSON, resources JSON, received_at TIMESTAMP)")
CAND_DDL = ("CREATE TABLE IF NOT EXISTS turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
            "query VARCHAR, turkish_domain BOOLEAN, first_seen VARCHAR, last_seen VARCHAR, PRIMARY KEY (gap_id, url))")
ENG_DDL = ("CREATE TABLE IF NOT EXISTS search_engine_runs (ts VARCHAR, engine VARCHAR, queries INTEGER, answered INTEGER, "
           "results INTEGER, unresponsive INTEGER, reasons JSON, PRIMARY KEY (ts, engine))")
ENGINE = re.compile(r"^[a-z0-9][a-z0-9 ._-]{0,39}$")
WORLD_DDL = ("CREATE TABLE IF NOT EXISTS world_candidates (gap_id VARCHAR, url VARCHAR, lang VARCHAR, domain VARCHAR, "
             "title VARCHAR, query VARCHAR, country_tld VARCHAR, first_seen VARCHAR, last_seen VARCHAR, PRIMARY KEY (gap_id, url))")
WORLD_LANGS = {"en", "es", "pt", "fr", "de", "it"}
MAX_ATTACH = 3
SRC_DDL = ("CREATE TABLE IF NOT EXISTS server_source_status (ts VARCHAR, name VARCHAR, status VARCHAR, error VARCHAR, "
           "items INTEGER, PRIMARY KEY (ts, name))")


# ---------------------------------------------------------------- sunucu tarafı: paket
def resources():
    out = {}
    try:
        mem = dict(line.split(":", 1) for line in Path("/proc/meminfo").read_text().splitlines() if ":" in line)
        out["mem_total_mb"] = int(mem["MemTotal"].split()[0]) // 1024
        out["mem_available_mb"] = int(mem["MemAvailable"].split()[0]) // 1024
    except (OSError, KeyError, ValueError):
        pass
    try:
        st = os.statvfs("/var/lib/agroengine" if Path("/var/lib/agroengine").exists() else "/")
        out["disk_free_gb"] = round(st.f_bavail * st.f_frsize / 1e9, 1)
    except OSError:
        pass
    try:
        out["load1"] = float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        pass
    return out


def run_record(run_dir, heartbeat):
    run_dir = Path(run_dir)
    steps = run_dir.joinpath("steps.txt").read_text().splitlines() if run_dir.joinpath("steps.txt").exists() else []
    ts_file = run_dir / "pilot-output" / "turkey-search.json"
    turkey = json.loads(ts_file.read_text()) if ts_file.exists() else None
    if turkey:  # yalnızca birleştirilecek alanlar (paket küçük kalsın)
        turkey = {"status": turkey.get("status"), "error": turkey.get("error"),
                  "items": [{"gap_id": i["gap_id"], "query": i["query"],
                             "results": [{k: r.get(k) for k in ("url", "domain", "title", "turkish_domain")} for r in i.get("results", [])]}
                            for i in turkey.get("items", [])],
                  "engines": {e: {k: s.get(k) for k in ("sorgu", "sorgu_yaniti", "sonuc", "cevapsiz", "nedenler")}
                              for e, s in (turkey.get("engines") or {}).items()},
                  "fallback_used": turkey.get("fallback_used"),
                  "world": [{"gap_id": w["gap_id"], "lang": w["lang"], "query": w["query"],
                             "results": [{k: r.get(k) for k in ("url", "domain", "title", "country_tld")} for r in w.get("results", [])]}
                            for w in turkey.get("world", [])]}
    gw_file = run_dir / "pilot-output" / "github-watch.json"
    try:
        github = json.loads(gw_file.read_text()) if gw_file.exists() else None
    except ValueError:
        github = None
    return {"ts": heartbeat["ts"], "status": heartbeat.get("status"),
            "failed": [f for f in str(heartbeat.get("failed") or "").split() if f],
            "news_items": heartbeat.get("news_items"), "steps": steps, "turkey_search": turkey, "github_watch": github}


def paketle_tablolar(state, beats, surum):
    """Her koşunun tablo farkını paketler: kaynak okuması düşen koşunun da, yarıda kesilip `uptime.log`'a yazılamayan
    koşunun da (sunucu yeniden başladı, süre doldu). Yarıda kesilen koşu, kendisinden sonra biten bir koşu varsa alınır;
    dosyası okunamıyorsa olduğu yerde kalır ve öteki paketleri engellemez."""
    from app import toplama_paketi as tp

    kosular = {str(b["ts"]): Path(b.get("run") or Path(state) / "runs" / str(b["ts"]))
               for b in beats if TS.fullmatch(str(b.get("ts", "")))}
    yarim = {p.parent.name: p.parent for p in (Path(state) / "runs").glob("*/baseline.duckdb")
             if TS.fullmatch(p.parent.name) and p.parent.name not in kosular and kosular and p.parent.name < max(kosular)}
    for ts, run in sorted({**yarim, **kosular}.items()):
        taban, guncel = run / "baseline.duckdb", run / "pilot-output" / "research.duckdb"
        if taban.exists() and guncel.exists():
            gun = datetime.strptime(ts, "%Y%m%dT%H%M%SZ").date().isoformat()
            try:
                tp.tablo_paketleri(state, taban, guncel, ts, gun, surum)
            except Exception as h:  # noqa: BLE001 — yalnız yarıda kesilen koşunun bozuk dosyası hoş görülür
                if ts not in yarim:
                    raise
                print(f"YARIM_KOSU {ts} okunamadı: {type(h).__name__}: {str(h)[:160]}")
                continue
            taban.unlink()


KESIF_SINIRI = 400_000
PANEL_ONAY = "http://127.0.0.1:8790/onay-sayisi"


# Döngü raporları: durum dosyasındaki ad → çıktı klasöründeki dosya. Buraya yazılmayan rapor sunucudan dışarı çıkmaz.
RAPORLAR = {
    "kaynak_kesfi": "kaynak-kesfi.json", "neden_motoru": "neden-motoru.json", "resmi_kanit": "resmi-kanit.json", "ek_kanallar": "ek-kanallar.json", "hedef_tazeleme": "hedef-tazeleme.json", "kuresel_kesif": "kuresel-kesif.json",
    "onarim_kesfi": "onarim-kesfi.json", "onarim_adaylari": "onarim-adaylari.json", "derin_arastirma": "derin-arastirma.json",
    "v7_dogrulama": "v7-dogrulama.json", "patent_kanallari": "patent-kanallari.json", "tob_erisim": "tob-erisim.json",
    "tob_belge": "tob-belge.json", "devir_matrisi": "devir-matrisi.json", "bilgi_bekcisi": "bilgi-bekcisi.json", "ai_drafts": "drafts-report.json",
    "analysis_queue": "analysis-queue.json", "oz_onarim": "oz-onarim.json", "ogren_uret": "ogren-uret.json",
    "soru_taramasi": "soru-taramasi.json", "kunye_okuyucu": "kunye-okuma.json", "sorun_avcisi": "sorun-avcisi.json", "talep_masasi": "talep-masasi.json", "hipotez_motoru": "hipotez-motoru.json", "cozum_uretici": "cozum-uretici.json",
    "kesif_motoru": "kesif-motoru.json", "hafiza_raporu": "hafiza-raporu.json", "dongu_hafizasi": "dongu-hafizasi.json", "durum_bekcisi": "durum-bekcisi.json",
    "motor_bekcisi": "motor-bekcisi.json", "varsayim": "varsayim.json", "bulgu_dogrulama": "bulgu-dogrulama.json", "ongoru_defteri": "ongoru-defteri.json", "hipotez_kesfi": "hipotez-kesfi.json", "deneme_masasi": "deneme-masasi.json", "gelecek_motoru": "gelecek-motoru.json",
    "kaynak_arama": "kaynak-arama/ozet.json", "yazi_masasi": "yazi-masasi.json", "ogrenme_defteri": "ogrenme-defteri.json", "arastirma_havuzu": "arastirma-havuzu.json", "yenilik_takibi": "yenilik-takibi.json",
    "motor_sayim": "motor-sayim.json", "kaynak_nobeti": "kaynak-nobeti.json", "olgunluk": "olgunluk.json",
}
# Raporu durum dosyasına girmeyen döngü adımı → nedeni. Her adım ya RAPORLAR'da ya buradadır (tests/test_raporsuz_adimlar.py);
# sonucu hiçbir yere ulaşmayan adım döngüye girmez.
RAPORSUZ = {
    "archive_refresh": "dosya taşıma; sonucu adım kaydındadır",
    "baseline": "dosya taşıma; sonucu adım kaydındadır",
    "outbox_ack": "dosya taşıma; kutunun durumu `server_outbox` alanındadır",
    "source_intake": "adaylar ve kaynak durumu sunucu paketiyle gider (paketle_son_calisma)",
    "content_intake": "ara dosya; research_scoring ve run_ledger okur",
    "corroboration": "ara dosya; research_scoring okur",
    "research_scoring": "puanlar inceleme kuyruğuna girer (app/review_queue.py)",
    "research_memory": "hazineye yazar (intake_versions, intake_sightings)",
    "match": "ara dosya; events, gaps ve knowledge okur",
    "events": "ara dosya; gaps okur",
    "faostat": "ara dosya; gaps ve indicators okur",
    "gaps": "ara dosya; knowledge ve recommend okur",
    "indicators": "hazineye yazar (indicator_observations)",
    "turkey_search": "adaylar pakette her çalışmanın kaydıyla gider (turkey_candidates)",
    "science": "ara dosya; science_fulltext ve knowledge okur",
    "science_fulltext": "bulguları knowledge adımı hazineye yazar",
    "agris": "künyeleri knowledge adımı hazineye yazar",
    "recommend": "ara dosya; knowledge ve ai_draft okur",
    "knowledge": "hazineye yazar (knowledge_entries)",
    "uyari": "hazineye yazar (open_data_records, source_yield)",
    "piyasa": "hazineye yazar (open_data_records, source_yield)",
    "acik_veri": "hazineye yazar (open_data_records, source_yield)",
    "kuyruk_uret": "sunucudaki görev kuyruğuna yazar; kuyruk_kesfi okur",
    "kuyruk_kesfi": "bulduğu çözümleri ogren_uret hazineye yazar",
    "ai_draft": "raporu `ai_drafts` adıyla gider",
    "agtech": "inceleme dosyaları editör içindir; sonucunu knowledge ve motor bekçisi izler",
    "hazine_duzen": "hazineye yazar (hazine_indeks, hazine_karantina)",
    "agroengine_orchestrator": "raporu `devir_matrisi` adıyla gider",
    "run_ledger": "hazineye yazar (run_ledger); panel okur",
    "github_watch": "raporu `github_schedule` adıyla gider",
    "tuik_sdmx": "kendi paketi vardır (`tuik_sdmx`)",
    "veri_tazele": "taze kopyayı $STATE/veri-taze altına yazar; kesif_motoru, bulgu_dogrulama ve ongoru_defteri okur, geciken veriyi motor bekçisi söyler",
    "tuik_tazele": "dosyayı sunucuya indirir; kesif_motoru, varsayim, bulgu_dogrulama, ongoru_defteri ve hipotez_kesfi okur",
    "auto_inventory": "özeti panel sunucudaki dosyadan okur",
}


def son_kesif(state, beats, dosya="kaynak-kesfi.json"):
    """Son çalışmanın kaynak keşfi (app.kaynak_kesfi) ya da aynı biçimdeki başka çıktı (app.hedef_tazeleme);
    yoksa ya da çok büyükse None."""
    for b in reversed(beats):
        ts = str(b.get("ts", ""))
        if not TS.fullmatch(ts):
            continue
        p = Path(b.get("run") or Path(state) / "runs" / ts) / "pilot-output" / dosya
        if p.exists() and p.stat().st_size <= KESIF_SINIRI:
            try:
                return {"ts": ts, **json.loads(p.read_text())}
            except ValueError:
                return None
    return None


def paketle_son_calisma(state, beats, surum):
    """Son çalışmanın kaynak okumasını giden kutusuna paketler: `haber` (adaylar) ve `kaynak_durumu` (kaynak başına
    okuma sonucu). Aynı çalışma yeniden paketlenirse aynı kimlik çıkar, kutuda ikinci dosya oluşmaz."""
    from app import toplama_paketi as tp
    for b in reversed(beats):
        if not TS.match(str(b.get("ts", ""))):
            continue
        f = Path(b.get("run") or Path(state) / "runs" / b["ts"]) / "pilot-output" / "source-intake.json"
        try:
            data = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        gun = str(data.get("date") or "")
        durum = [{"name": str(r.get("name", ""))[:120], "status": str(r.get("status", ""))[:60],
                  "error": str(r.get("error") or "")[:160],
                  "items": len(r["items"]) if isinstance(r.get("items"), list) else r.get("item_count"), "ts": b["ts"]}
                 for r in data.get("sources", []) if isinstance(r, dict) and r.get("name")]
        adaylar = [{k: v for k, v in c.items() if k != "site_review"} for c in data.get("candidates", [])
                   if isinstance(c, dict) and str(c.get("url", "")).startswith(("https://", "http://"))]
        tp.kutuya_koy(state, tp.zarf("kaynak_durumu", f"source_intake@{b['ts']}", durum, gun, "iç ölçüm", surum))
        if adaylar:
            tp.kutuya_koy(state, tp.zarf("haber", f"source_intake@{b['ts']}", adaylar, gun,
                                         "yayıncının koşulları (başlık, bağlantı, tarih; içerik kopyalanmaz)", surum))
        return b["ts"]
    return None


def _public_error(text, limit=200):
    """Git hatasının ilk satırı; gizli bilgi maskelenir, kesilir."""
    lines = (text or "").strip().splitlines()
    msg = lines[0].strip() if lines else ""
    return _SECRET.sub("***", msg)[:limit]


def resolve_code_version(version_file=None, app_dir=None):
    """(sürüm, hata). Dosya önce; yoksa git. İkisi de olmazsa hata git'in metnidir."""
    path = Path(version_file) if version_file is not None else CODE_VERSION_FILE
    try:
        with path.open(encoding="utf-8") as fh:
            sha = _SHA.fullmatch(fh.readline(128).strip().lower())
        if sha:
            return sha.group(0), None
    except (OSError, UnicodeError):
        pass
    app = str(app_dir or APP_GIT)
    try:
        proc = subprocess.run(["git", "-C", app, "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError) as e:
        return None, _public_error(f"{type(e).__name__}: {e}") or type(e).__name__
    out = (proc.stdout or "").strip().lower()
    if proc.returncode == 0 and _SHA.fullmatch(out):
        return out, None
    err = _public_error(proc.stderr) or (f"git exit {proc.returncode}" if proc.returncode else "git sürüm döndürmedi")
    return None, err


def panel_onay(adres=PANEL_ONAY):
    """Paneldeki editör onaylarının gün gün sayısı; panel kapalıysa None. Döngü kullanıcısı panel veritabanını okuyamaz, sayıyı panelden ister."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(adres, timeout=5) as r:
            d = json.loads(r.read(100_000))
        return {"gunler": {str(date.fromisoformat(g)): int(n) for g, n in d["gunler"].items()}, "bekleyen": int(d["bekleyen"]),
                **({"kararlar": {k: int(d["kararlar"].get(k, 0)) for k in ("onay", "duzeltme", "ret")}} if "kararlar" in d else {})}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def export(state, out, code_version=None, version_file=None, app_dir=None):
    """Son çalışmaların paketini atomik olarak yazar (sunucuda, döngü sonunda)."""
    state = Path(state)
    version_error = None
    beats = []
    log = state / "uptime.log"
    if log.exists():
        for line in log.read_text().splitlines()[-RUNS_IN_BUNDLE:]:
            try:
                beats.append(json.loads(line))
            except ValueError:
                continue
    if code_version is None:
        code_version, version_error = resolve_code_version(version_file, app_dir)
    from app import calisma_kaydi
    olcu = resources()
    runs, kayit_ozeti = calisma_kaydi.bekleyenler(
        state, state / "research.duckdb", run_record, lambda r: validate({"schema": SCHEMA, "runs": [r]}),
        RUNS_IN_BUNDLE, code_version, olcu)
    watch = read_watch(state / "watch" / "github-watch.json")  # saatlik bekçi; döngü 4 saatte bir kopyalar
    from app import tuik_sdmx
    bundle = {"schema": SCHEMA, "exported_at": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
              "code_version": code_version, "resources": olcu, "runs": runs, "calisma_kaydi": kayit_ozeti, "github_watch": watch, "panel_onay": panel_onay(),
              "tuik": tuik_sdmx.bundle(state), "publish_enabled": False}
    from app import toplama_paketi as tp
    paketle_tablolar(state, beats, code_version or "")
    paketle_son_calisma(state, beats, code_version or "")
    paketler, kutu = tp.kutudakiler(state)
    bundle["paketler"], bundle["kutu"] = paketler, kutu
    bundle |= {ad: son_kesif(state, beats, dosya) for ad, dosya in RAPORLAR.items()}
    if version_error:
        bundle["code_version_error"] = version_error
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(bundle, ensure_ascii=False))
    tmp.replace(out)
    return bundle


def read_watch(path):
    """Saatlik bekçi dosyası. Yoksa ya da JSON değilse None."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None
    if isinstance(data, dict) and data.get("missing") and "checked_at" not in data:
        return None
    return data


def _watch_ok(watch):
    return (isinstance(watch, dict) and isinstance(watch.get("checked_at"), str) and bool(watch["checked_at"])
            and not watch.get("missing"))


def freshest_watch(embedded, live):
    """Daha yeni checked_at. Eşitlikte dosya kaydı kalır. Dosya yoksa paketteki kopya."""
    if _watch_ok(live) and (not _watch_ok(embedded) or str(live["checked_at"]) >= str(embedded.get("checked_at") or "")):
        return live
    return embedded


def apply_watch(bundle, watch):
    """Pakete gömülü bekçi kopyasını, çekim anındaki dosya daha yeniyse onunla değiştirir."""
    if not isinstance(bundle, dict) or bundle.get("missing"):
        return bundle
    if not isinstance(watch, dict) or (watch.get("missing") and "checked_at" not in watch):
        watch = None
    chosen = freshest_watch(bundle.get("github_watch"), watch)
    if isinstance(chosen, dict):
        bundle["github_watch"] = chosen
    return bundle


# ---------------------------------------------------------------- GitHub tarafı: birleştirme
def validate(bundle):
    if not isinstance(bundle, dict) or bundle.get("schema") != SCHEMA or not isinstance(bundle.get("runs"), list):
        raise ValueError("Geçersiz sunucu paketi (schema)")
    for r in bundle["runs"]:
        if not TS.match(str(r.get("ts", ""))) or r.get("status") not in ("ok", "degraded"):
            raise ValueError("Geçersiz çalışma kaydı: " + str(r.get("ts")))
        for item in ((r.get("turkey_search") or {}).get("items") or []):
            if not re.fullmatch(r"[0-9a-f]{16}", str(item.get("gap_id", ""))):
                raise ValueError("Geçersiz eksik kimliği")
            for res in item.get("results", []):
                if not str(res.get("url", "")).startswith(("https://", "http://")):
                    raise ValueError("Geçersiz aday adresi")
        for w in ((r.get("turkey_search") or {}).get("world") or []):
            if not re.fullmatch(r"[0-9a-f]{16}", str(w.get("gap_id", ""))) or w.get("lang") not in WORLD_LANGS:
                raise ValueError("Geçersiz dünya araması kaydı")
            for res in w.get("results", []):
                if not str(res.get("url", "")).startswith(("https://", "http://")):
                    raise ValueError("Geçersiz dünya adayı adresi")
        for e, s in ((r.get("turkey_search") or {}).get("engines") or {}).items():
            if not ENGINE.match(str(e)) or not isinstance(s, dict):
                raise ValueError("Geçersiz arama motoru adı")
            if any(not isinstance(s.get(k), int) or s.get(k) < 0 for k in ("sorgu", "sorgu_yaniti", "sonuc", "cevapsiz")):
                raise ValueError("Geçersiz arama motoru sayısı")
    if not isinstance(bundle.get("paketler", []), list):
        raise ValueError("Geçersiz paket listesi")
    for o in ((bundle.get("tuik") or {}).get("observations") or []):
        if not str(o.get("source", "")).startswith("https://nsiws.tuik.gov.tr/") or not o.get("flow") or not o.get("period"):
            raise ValueError("Geçersiz TÜİK gözlemi")
    return bundle


def ingest(bundle, archive, status_path=None):
    """Paketi hazineye birleştirir; aynı çalışma/aday tekrar gelirse çoğalmaz. Özet döner."""
    from app import consistency
    with consistency.archive_write_lock(archive):
        return _ingest_locked(bundle, archive, status_path=status_path)


def _ingest_locked(bundle, archive, status_path=None):
    import duckdb
    validate(bundle)
    now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    new_runs = new_cands = new_world = 0
    with open_archive_db(str(archive)) as db:
        db.execute(RUNS_DDL)
        db.execute(CAND_DDL)
        db.execute(ENG_DDL)
        db.execute(WORLD_DDL)
        db.execute("BEGIN")
        try:
            for r in bundle["runs"]:
                if db.execute("SELECT count(*) FROM server_runs WHERE ts=?", [r["ts"]]).fetchone()[0] == 0:
                    db.execute("INSERT INTO server_runs VALUES (?,?,?,?,?,?,?,?)",
                               [r["ts"], r["status"], json.dumps(r.get("failed") or []), r.get("news_items"),
                                # Geç gelen çalışmaya paketin sürümü ve ölçüsü yazılmaz; kendi değeri bilinmiyorsa boş kalır.
                                r.get("code_version") if "code_version" in r else bundle.get("code_version"),
                                json.dumps(r.get("steps") or [], ensure_ascii=False),
                                json.dumps((r.get("resources") if "resources" in r else bundle.get("resources")) or {}), now])
                    new_runs += 1
                for item in ((r.get("turkey_search") or {}).get("items") or []):
                    for res in item.get("results", []):
                        key = [item["gap_id"], res["url"]]
                        if db.execute("SELECT count(*) FROM turkey_candidates WHERE gap_id=? AND url=?", key).fetchone()[0]:
                            db.execute("UPDATE turkey_candidates SET last_seen=greatest(last_seen, ?) WHERE gap_id=? AND url=?",
                                       [r["ts"], *key])
                        else:
                            db.execute("INSERT INTO turkey_candidates VALUES (?,?,?,?,?,?,?,?)",
                                       [*key, res.get("domain"), (res.get("title") or "")[:200], item.get("query"),
                                        bool(res.get("turkish_domain")), r["ts"], r["ts"]])
                            new_cands += 1
                for w in ((r.get("turkey_search") or {}).get("world") or []):
                    for res in w.get("results", []):
                        key = [w["gap_id"], res["url"]]
                        if db.execute("SELECT count(*) FROM world_candidates WHERE gap_id=? AND url=?", key).fetchone()[0]:
                            db.execute("UPDATE world_candidates SET last_seen=greatest(last_seen, ?) WHERE gap_id=? AND url=?",
                                       [r["ts"], *key])
                        else:
                            db.execute("INSERT INTO world_candidates VALUES (?,?,?,?,?,?,?,?,?)",
                                       [*key, w["lang"], res.get("domain"), (res.get("title") or "")[:200], (w.get("query") or "")[:200],
                                        res.get("country_tld"), r["ts"], r["ts"]])
                            new_world += 1
                for e, s in ((r.get("turkey_search") or {}).get("engines") or {}).items():
                    db.execute("INSERT OR IGNORE INTO search_engine_runs VALUES (?,?,?,?,?,?,?)",
                               [r["ts"], e, s["sorgu"], s["sorgu_yaniti"], s["sonuc"], s["cevapsiz"],
                                json.dumps({str(k)[:60]: int(v) for k, v in (s.get("nedenler") or {}).items()}, ensure_ascii=False)])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        totals = {"server_runs": db.execute("SELECT count(*) FROM server_runs").fetchone()[0],
                  "turkey_candidates": db.execute("SELECT count(*) FROM turkey_candidates").fetchone()[0],
                  "world_candidates": db.execute("SELECT count(*) FROM world_candidates").fetchone()[0]}
    news = ingest_packages(bundle.get("paketler") or [], archive)
    # TÜİK SDMX ayrı dosyada (archive/tuik.duckdb); eski tablolar hazineden taşınır ve hazine küçülür.
    from app import tuik_sdmx
    tuik = tuik_sdmx.merge_file(archive, bundle.get("tuik"), now.strftime("%Y%m%dT%H%M%SZ"))
    # Birincil anahtarlı tabloya yazım, yeni satır az olsa da dosyayı büyütür (16 Aralık 2026 ölçümü: 130 yeni
    # knowledge_entries satırı 74,2 → 86,8 MB; boşalan bloklar dosyada kalır). İş akışı boyutu ingest'ten hemen sonra
    # denetler; sıkıştırma ancak sonraki tutarlılık adımında çalıştığı için eşitleme orada kırılıyordu. Eşiği aşan hazine
    # burada, içerik ve kısıtlar aynı kalarak yeniden yazılır (consistency.shrink_if_large; satır silinmez).
    from app import consistency
    try:
        sikistirma = consistency.shrink_if_large(archive)
    except Exception as e:  # noqa: BLE001 — sıkıştırma hatası eşitlemeyi durdurmaz; boyut denetimi ayrıca yakalar
        sikistirma = {"hata": f"{type(e).__name__}: {str(e)[:160]}"}
    latest = max(bundle["runs"], key=lambda r: r["ts"]) if bundle["runs"] else None
    status = {"exported_at": bundle.get("exported_at"), "code_version": bundle.get("code_version"),
              "resources": bundle.get("resources"), "latest_run": ({k: latest.get(k) for k in ("ts", "status", "failed", "news_items")}
                                                                   if latest else None),
              **({"code_version_error": bundle["code_version_error"]} if bundle.get("code_version_error") else {}),
              "recent_statuses": [r["status"] for r in sorted(bundle["runs"], key=lambda r: r["ts"])[-3:]],
              # saatlik bekçi daha tazedir; yoksa son döngünün gözlemi
              "github_schedule": dict(bundle.get("github_watch") or (latest or {}).get("github_watch") or {}) or None,
              "search_engines": ((latest or {}).get("turkey_search") or {}).get("engines") or None,
              "synced_at": now.strftime("%Y%m%dT%H%M%SZ")}
    status["server_sources"] = news.get("sources")
    from app import toplama_paketi as tp
    with open_archive_db(str(archive)) as db:
        yon = tp.yonlendirme(db)
    # GitHub'daki kaynak okuması bu dosyayı (data dalı) okur; `sunucu` olan kaynağı yeniden sorgulamaz.
    status["kaynak_yonlendirme"] = {"uretildi": status["synced_at"], "kaynaklar": yon, "ilke": tp.TOPLAMA_ILKESI,
                                    "sunucuda": sum(1 for v in yon.values() if v == "sunucu")}
    status["sunucu_adaylari"] = sunucu_adaylari(bundle.get("paketler") or [], yon, status_path, now)
    status["server_outbox"] = bundle.get("kutu")
    status["calisma_kaydi"] = bundle.get("calisma_kaydi")  # hazineye ulaşmayı bekleyen çalışma sayısı
    status["panel_onay"] = bundle.get("panel_onay") or onceki_durum(status_path).get("panel_onay")  # panel o an kapalıysa son bilinen sayı
    status["server_package_summary"] = {k: v for k, v in news.items() if k != "sources"}
    onceki = onceki_durum(status_path)
    # Üst denetçi döngüden bağımsızdır; özeti saatlik bekçi dosyasıyla gelir (app/github_watch.py), RAPORLAR'da değildir.
    denetci = status["github_schedule"].pop("sistem_denetci", None) if isinstance(status["github_schedule"], dict) else None
    status["sistem_denetci"] = denetci or onceki.get("sistem_denetci")
    status |= {ad: bundle.get(ad) or onceki.get(ad) for ad in RAPORLAR}  # bu pakette yoksa son bilinen rapor kalır
    tuik_rep = (bundle.get("tuik") or {}).get("report") if isinstance(bundle.get("tuik"), dict) else None
    if isinstance(tuik_rep, dict):
        status["tuik_sdmx"] = {
            "status": tuik_rep.get("status"),
            "checked_at": tuik_rep.get("checked_at"),
            "expected_flows": tuik_rep.get("expected_flows"),
            "ok_flows": tuik_rep.get("ok_flows", len(tuik_rep.get("flows") or {})),
            "zero_row_flows": tuik_rep.get("zero_row_flows") or [],
            "error_count": tuik_rep.get("error_count", len(tuik_rep.get("errors") or [])),
            "errors": (tuik_rep.get("errors") or [])[:5],
            "warnings": (tuik_rep.get("warnings") or [])[:5],
            "merged": tuik,
        }
    else:
        status["tuik_sdmx"] = onceki_durum(status_path).get("tuik_sdmx")
    if status_path:
        path = Path(status_path)
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(status, ensure_ascii=False, indent=2))
        temp.replace(path)
    summary = {"new_runs": new_runs, "new_candidates": new_cands, "new_world_candidates": new_world, **totals, "tuik": tuik,
               "server_news": news, "latest": status["latest_run"], "archive_shrink": sikistirma,
               "archive_bytes": Path(archive).stat().st_size if Path(archive).exists() else None}
    print("SERVER_SYNC " + json.dumps(summary, ensure_ascii=False))
    return summary


def _birlestir_haber(z, archive):
    """Hazinede olmayan makaleler `research_memory.store` ile; var olan makaleye dokunulmaz (ikinci sürüm yok)."""
    import duckdb
    from app import research_memory
    from app.site_memory import canonical
    with open_archive_db(str(archive)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, "
                   "first_seen DATE, PRIMARY KEY(identity,digest))")
        known = {r[0] for r in db.execute("SELECT DISTINCT identity FROM intake_versions").fetchall()}
    new, seen = [], set()
    for c in z["kayitlar"]:
        try:
            ident = canonical(c["url"])
        except (KeyError, ValueError, TypeError):
            continue
        if ident not in known and ident not in seen and isinstance(c.get("publisher"), str) and isinstance(c.get("title"), str):
            seen.add(ident)
            new.append(c)
    if new:
        research_memory.store(archive, new, z["tarih"])
    return {"new_articles": len(new), "new_by_publisher": dict(sorted(
        {p: sum(1 for c in new if c["publisher"] == p) for p in {c["publisher"] for c in new}}.items()))}


def _birlestir_kaynak_durumu(z, archive):
    """Sunucudaki okuma sonucu: çalışma başına satır ve ortam başarı hafızası (`kaynak_ortam_basari`, ortam=sunucu)."""
    import duckdb
    from app import toplama_paketi as tp
    rows = [r for r in z["kayitlar"] if isinstance(r, dict) and str(r.get("name", "")).strip()]
    with open_archive_db(str(archive)) as db:
        db.execute(SRC_DDL)
        db.executemany("INSERT OR IGNORE INTO server_source_status VALUES (?,?,?,?,?)",
                       [[r.get("ts"), r["name"], r.get("status"), r.get("error") or None,
                         r["items"] if isinstance(r.get("items"), int) else None] for r in rows])
        tp.ortam_kaydet(db, "sunucu", rows, z["tarih"], rows[0].get("ts") if rows else None)
    return {"total": len(rows), "ok": sum(1 for r in rows if r.get("status") == "ok"),
            "failed": sorted(r["name"] for r in rows if r.get("status") != "ok")}


BIRLESTIRICILER = {"haber": _birlestir_haber, "kaynak_durumu": _birlestir_kaynak_durumu}


ADAY_SINIRI = 4000
ADAY_OMRU_SAAT = 48


def onceki_durum(status_path):
    try:
        return json.loads(Path(status_path).read_text()) if status_path and Path(status_path).exists() else {}
    except ValueError:
        return {}


def sunucu_adaylari(paketler, yon, status_path, now):
    """GitHub'ın işleme zinciri (eşleştirme, eksik, bilim, inceleme kuyruğu) için sunucuya yönlendirilen kaynakların
    son haber adayları. Bu pakette yeni haber yoksa önceki durum dosyasındakiler ömrü (48 saat) dolana dek korunur."""
    sunucuda = {k for k, v in yon.items() if v == "sunucu"}
    from app import toplama_paketi as tp
    if tp.TOPLAMA_ILKESI == "sunucu":
        # Sunucu ilkesi: sunucunun okuduğu her haber adayı GitHub'ın işleme ve yayın zincirine gelir.
        sunucuda = None
    yeni = []
    for z in paketler:
        if isinstance(z, dict) and z.get("tur") == "haber" and isinstance(z.get("kayitlar"), list):
            yeni += [c for c in z["kayitlar"] if isinstance(c, dict) and (sunucuda is None or c.get("publisher") in sunucuda)]
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    if not yeni and status_path and Path(status_path).exists():
        try:
            onceki = json.loads(Path(status_path).read_text()).get("sunucu_adaylari") or {}
            t = datetime.strptime(onceki["uretildi"], "%Y%m%dT%H%M%SZ")
            if (now - t).total_seconds() <= ADAY_OMRU_SAAT * 3600:
                return {"uretildi": onceki["uretildi"],
                        "adaylar": [c for c in onceki.get("adaylar", []) if sunucuda is None or c.get("publisher") in sunucuda]}
        except (ValueError, KeyError, TypeError):
            pass
    tekil = list({c["url"]: c for c in yeni if isinstance(c.get("url"), str)}.values())[:ADAY_SINIRI]
    return {"uretildi": stamp, "adaylar": tekil}


def ingest_packages(paketler, archive):
    """Her paket: özet doğrulanır, kimliğiyle bir kez işlenir (tekrar gelen paket atlanır), türün birleştiricisine
    verilir; başarılıysa `server_packages`'a yazılır (sunucunun silme onayı). Hata olursa onay yazılmaz: paket
    sunucuda kalır ve yeniden gelir."""
    import duckdb
    from app import toplama_paketi as tp
    out = {"received": len(paketler), "processed": 0, "duplicate": 0, "corrupt": 0, "no_merger": [], "errors": [],
           "new_articles": 0, "new_by_publisher": {}, "sources": None}
    with open_archive_db(str(archive)) as db:
        db.execute(tp.PKG_DDL)
        done = {r[0] for r in db.execute("SELECT paket_id FROM server_packages").fetchall()}
    for z in paketler:
        try:
            tp.dogrula(z)
        except ValueError as e:
            out["corrupt"] += 1
            out["errors"].append(str(e)[:160])
            continue
        if z["paket_id"] in done:
            out["duplicate"] += 1
            continue
        merge = tp.tablo_birlestir if str(z.get("kaynak", "")).startswith("tablo:") else BIRLESTIRICILER.get(z["tur"])
        if merge is None:
            out["no_merger"].append(z["tur"])
            continue
        try:
            sonuc = merge(z, archive)
        except Exception as e:  # birleştirici hatası paketi düşürmez: onay yok, sunucu yeniden gönderir
            out["errors"].append(f"{z['tur']}: {type(e).__name__}: {str(e)[:120]}")
            continue
        with open_archive_db(str(archive)) as db:
            db.execute(tp.PKG_DDL)
            db.execute("INSERT OR IGNORE INTO server_packages VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                       [z["paket_id"], z["tur"], z["kaynak"], z["tarih"], z["lisans"], z["surum"], z["sha256"],
                        z["kayit_sayisi"], z["dogrulama"], datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0),
                        json.dumps(sonuc, ensure_ascii=False, default=str)])
        done.add(z["paket_id"])
        out["processed"] += 1
        if z["tur"] == "haber":
            out["new_articles"] += sonuc["new_articles"]
            for k, v in sonuc["new_by_publisher"].items():
                out["new_by_publisher"][k] = out["new_by_publisher"].get(k, 0) + v
        elif z["tur"] == "kaynak_durumu":
            out["sources"] = sonuc
        if "tablo" in sonuc:
            t = out.setdefault("tables", {}).setdefault(sonuc["tablo"], {"gelen": 0, "yeni": 0})
            t["gelen"] += sonuc["gelen"]
            t["yeni"] += sonuc["yeni"]
    return out


def attach(output, archive):
    """Kaynak okuma çalışması: açık eksiklere sunucunun bulduğu olası Türkiye karşılıkları (kanıt değil) eklenir."""
    p = Path(output) / "gaps-report.json"
    if not p.exists() or not Path(archive).exists():
        return 0
    import duckdb
    with open_archive_db(str(archive), read_only=True) as db:
        if "turkey_candidates" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return 0
        rows = db.execute("SELECT gap_id, url, domain, title, turkish_domain, last_seen FROM turkey_candidates "
                          "ORDER BY gap_id, turkish_domain DESC, last_seen DESC, url").fetchall()
    by_gap = {}
    for gap_id, url, domain, title, tr, seen in rows:
        if len(by_gap.setdefault(gap_id, [])) < MAX_ATTACH:
            by_gap[gap_id].append({"url": url, "domain": domain, "title": title, "turkish_domain": tr, "last_seen": seen})
    report = json.loads(p.read_text())
    n = 0
    for g in report.get("gaps", []):
        if g.get("status") == "open" and g["id"] in by_gap:
            g["possible_turkey_counterparts"] = by_gap[g["id"]]
            g["possible_turkey_counterparts_note"] = "Sunucu SearXNG araması; eşleşme kanıtı değildir, editör inceler."
            n += 1
    p.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"gaps_with_possible_turkey_counterparts": n}, ensure_ascii=False))
    return n


def main(argv=None):
    a = argparse.ArgumentParser(description="Sunucu ↔ ortak bilgi hazinesi (yayın yok)")
    sub = a.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="Sunucuda: son çalışmaların paketi")
    e.add_argument("--state", default="/var/lib/agroengine")
    e.add_argument("--out", default="/var/lib/agroengine/export/latest.json")
    i = sub.add_parser("ingest", help="GitHub'da: paketi hazineye birleştir")
    i.add_argument("bundle")
    i.add_argument("--archive", required=True)
    i.add_argument("--status", help="Son sunucu durumu (data: archive/server-status.json)")
    t = sub.add_parser("attach", help="Kaynak okumada: olası Türkiye karşılıklarını eksiklere ekle")
    t.add_argument("output")
    t.add_argument("--archive", required=True)
    w = sub.add_parser("apply-watch", help="Çekim anındaki saatlik bekçi dosyasını pakete işle")
    w.add_argument("bundle")
    w.add_argument("watch")
    args = a.parse_args(argv)
    if args.cmd == "export":
        b = export(args.state, args.out)
        print(json.dumps({"runs": len(b["runs"]), "out": args.out}))
    elif args.cmd == "ingest":
        ingest(json.loads(Path(args.bundle).read_text()), args.archive, args.status)
    elif args.cmd == "apply-watch":
        path = Path(args.bundle)
        bundle = json.loads(path.read_text())
        apply_watch(bundle, read_watch(args.watch))
        path.write_text(json.dumps(bundle, ensure_ascii=False))
        gw = bundle.get("github_watch") if isinstance(bundle.get("github_watch"), dict) else {}
        print(json.dumps({"checked_at": gw.get("checked_at")}, ensure_ascii=False))
    else:
        attach(args.output, args.archive)
    return 0


if __name__ == "__main__":
    sys.exit(main())
