"""Her çalışma için tek özet kayıt (run ledger) ve kaynak devre kesici.

Her kaynak okuma çalışması sonunda tek satır: taranan/çalışan/başarısız kaynak, toplanan haber, yeni hafıza
sürümü, açık eksik ve somut gelişme sayısı, taslak sonucu, sağlayıcı başına model çağrısı. Satırlar
research.duckdb içindeki run_ledger tablosunda birikir ve data dalında kalıcıdır.

Devre kesici: son 3 çalışmada üst üste başarısız olan kaynak "degraded" sayılır ve rapora yazılır.
Kaynak kendiliğinden kapatılmaz; kapatma ya da düzeltme PR ile yapılır.

Hata nedeni (V3 §3, §19): başarısız her kaynağın nedeni sınıflandırılır (failure_kind) ve kısaltılmış hata metniyle
özete yazılır (failure_kinds sayımı, failed_detail). Neden bilinmiyorsa "bilinmiyor" yazılır; tahmin edilmez.
"""
from app.consistency import open_archive_db
import re
import argparse
import json
import os
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DEGRADED_AFTER = 3
DDL = ("CREATE TABLE IF NOT EXISTS run_ledger (run_id VARCHAR, ts TIMESTAMP, summary JSON, failed_sources JSON, "
       "PRIMARY KEY(run_id))")


# Sıra önemli: ilk eşleşen sınıf kullanılır. Metinler urllib/ssl/socket ve source_intake hata iletileridir.
KINDS = (
    ("robots", re.compile(r"robots", re.I)),
    ("http_403", re.compile(r"HTTP Error 403|\b403\b.*forbidden", re.I)),
    ("http_404", re.compile(r"HTTP Error 404|HTTP Error 410", re.I)),
    ("http_429", re.compile(r"HTTP Error 429", re.I)),
    ("http_5xx", re.compile(r"HTTP Error 5\d\d", re.I)),
    ("http_diger", re.compile(r"HTTP Error \d{3}", re.I)),
    ("ssl", re.compile(r"SSL|CERTIFICATE", re.I)),
    ("dns", re.compile(r"Name or service not known|nodename nor servname|getaddrinfo|Temporary failure in name resolution", re.I)),
    ("zaman_asimi", re.compile(r"timed? ?out|TimeoutError", re.I)),
    ("baglanti", re.compile(r"Connection (refused|reset|aborted)|Remote end closed|RemoteDisconnected|unreachable", re.I)),
    ("yonlendirme", re.compile(r"redirect", re.I)),
    ("akis_yok", re.compile(r"no[ _]feed|sitemap|no[ _](news[ _])?items|liste_tarihli", re.I)),
    ("akis_html", re.compile(r"akış yerine HTML", re.I)),
    ("ayristirma", re.compile(r"ParseError|not well-formed|XML|syntax error|mismatched tag|invalid token|unclosed token"
                              r"|junk after|akış yerine JSON|boş gövde|tanınmayan gövde", re.I)),
    ("yanit_cok_buyuk", re.compile(r"Response too large", re.I)),
)
DETAIL_CHARS = 120


def failure_kind(source):
    """Başarısız kaynak kaydının neden sınıfı; eşleşme yoksa 'diger', hata metni yoksa 'bilinmiyor'."""
    if str(source.get("status", "")).startswith("robots"):
        # robots.txt'ye ulaşılamadıysa (RFC 9309: tümü yasak) gerçek neden ayrıca sınıflanır: robots_zaman_asimi,
        # robots_ssl, robots_yonlendirme … Gerçek bir "Disallow" ya da HTML engel sayfası "robots" kalır.
        error = str(source.get("error") or "")
        if "erişilemez (" in error:
            inner = error.split("erişilemez (", 1)[1]
            return "robots_" + next((k for k, p in KINDS if k != "robots" and p.search(inner)), "erisilemez")
        return "robots"
    # Hata metni yoksa durum kodu nedendir (ör. sitemap_intake: no_feed_discovered, sitemap_no_dated_news).
    error = str(source.get("error") or ("" if source.get("status") in (None, "", "failed") else source["status"]))
    if not error:
        return "bilinmiyor"
    return next((kind for kind, pattern in KINDS if pattern.search(error)), "diger")


def failures(sources):
    """Başarısız kaynaklar için (sınıf sayımı, {ad: "sınıf: kısa hata"})."""
    detail, kinds = {}, {}
    for s in sources:
        if s.get("status") == "ok":
            continue
        kind = failure_kind(s)
        kinds[kind] = kinds.get(kind, 0) + 1
        detail[s["name"]] = f"{kind}: {str(s.get('error') or s.get('status') or '')[:DETAIL_CHARS]}"
    return dict(sorted(kinds.items(), key=lambda kv: (-kv[1], kv[0]))), dict(sorted(detail.items()))


def _enabled_split(sources, failed):
    try:
        from app.research_network import registry
        enabled = {r["name"] for r in registry() if r.get("enabled")}
    except (OSError, ValueError, KeyError):
        return {}
    names = {s["name"] for s in sources}
    return {"sources_enabled": len(names & enabled), "sources_failed_enabled": sorted(set(failed) & enabled)}


def summarize(output):
    p = Path(output)
    load = lambda name: json.loads((p / name).read_text()) if (p / name).exists() else {}
    intake, gaps, drafts = load("source-intake.json"), load("gaps-report.json"), load("drafts-report.json")
    knowledge, comparison = load("knowledge-report.json"), load("comparison-report.json")
    science, queue = load("science-report.json"), load("analysis-queue.json")
    content = load("content-report.json")
    sources = intake.get("sources", [])
    # "sunucuda": dağıtık toplamada kaynak sunucudan okunur (GitHub denemedi); başarısız sayılmaz.
    failed = sorted(s["name"] for s in sources if s.get("status") not in ("ok", "sunucuda"))
    open_gaps = [g for g in gaps.get("gaps", []) if g.get("status") == "open"]
    items = drafts.get("items", [])
    summary = {
        "sources_registered": intake.get("registered_sources", len(sources)),
        "sources_ok": sum(s.get("status") == "ok" for s in sources),
        "sources_routed_server": sum(s.get("status") == "sunucuda" for s in sources),
        "sources_failed": len(failed),
        # Kayıtta devre dışı (enabled: false, elle inceleme) kaynaklar da her çalışmada denenir; ayrı sayılır (K-001).
        **_enabled_split(sources, failed),
        # Neden sınıfları ve kaynak başına kısa hata (V3 §3: başarısız kaynakların kök nedeni).
        **dict(zip(("failure_kinds", "failed_detail"), failures(sources))),
        # Onarım zinciriyle bu çalışmada geri kazanılan kaynaklar (yol adıyla); kayıt değişmedi, öneri raporda.
        "sources_repaired": {s["name"]: s["onarim"]["yol"] for s in sources if s.get("onarim")},
        "news_items": len(intake.get("candidates", [])),
        "world_funnel": comparison.get("funnel"),
        "memory_versions_added": knowledge.get("added_versions"),
        "open_gaps": len(open_gaps),
        "developments": sum(g.get("type") == "practice_absent" for g in open_gaps),
        "developments_multi_publisher": sum(g.get("type") == "practice_absent" and g.get("evidence_domains", 0) >= 2 for g in open_gaps),
        "science": {k: science.get(k) for k in ("checked", "with_papers", "papers")} if science else None,
        "drafts": {s: sum(i["status"] == s for i in items) for s in sorted({i["status"] for i in items})},
        "content": {k: content.get(k) for k in ("attempted", "readable", "by_extractor")} if content else None,
        "model_usage": drafts.get("model_usage", {}),
        # Hibrit çalışma: model bekleyen analizler ve bu çalışmada kuyruktan tamamlananlar.
        "analysis_queue": {k: queue.get(k) for k in ("pending", "needs_editor", "stale_pending", "this_run")} if queue else None,
        "publish_enabled": False,
    }
    return summary, failed


def sources_for_memory(output):
    p = Path(output) / "source-intake.json"
    # "sunucuda": GitHub bu kaynağı denemedi (sunucudan okunuyor); erişim hafızasına başarısızlık olarak girmez.
    return [s for s in json.loads(p.read_text()).get("sources", []) if s.get("status") != "sunucuda"] if p.exists() else []


def degraded(history, current_failed, limit=DEGRADED_AFTER):
    """history: önceki çalışmaların başarısız kaynak listeleri (yeniden eskiye)."""
    runs = [set(current_failed)] + [set(h) for h in history[: limit - 1]]
    if len(runs) < limit:
        return []
    return sorted(set.intersection(*runs))


def record(output, db_path, run_id=None):
    import duckdb
    summary, failed = summarize(output)
    run_id = run_id or os.environ.get("GITHUB_RUN_ID") or datetime.now(timezone.utc).strftime("local-%Y%m%d%H%M%S")
    # Aynı ortamın geçmişi: GitHub kaynak okumaz (başarısız listesi hep boş); sunucunun geçmişine karışırsa sürekli düşen
    # kaynak hiç görünmez, motor katkısı da iki ayrı kopyanın farkını sayar.
    gecmis = f"FROM run_ledger WHERE run_id <> ? AND {'' if run_id.startswith('local-') else 'NOT '}starts_with(run_id, 'local-') ORDER BY ts DESC"
    with open_archive_db(str(db_path)) as db:
        db.execute(DDL)
        history = [json.loads(r[0]) for r in db.execute(f"SELECT failed_sources {gecmis} LIMIT ?", [run_id, DEGRADED_AFTER]).fetchall()]
        summary["degraded_sources"] = degraded(history, failed)
        # Motor kaydı: hazine sayımı, motor başına katkı (önceki çalışmaya göre) ve kanıt sözleşmesi uyumu.
        from app import engine_registry
        previous = db.execute(f"SELECT summary {gecmis} LIMIT 1", [run_id]).fetchone()
        prev_counts = json.loads(previous[0]).get("store_counts") if previous else None
        summary["store_counts"] = engine_registry.store_counts(db)
        summary["engine_contributions"] = engine_registry.contributions(summary["store_counts"], prev_counts)
        summary["evidence_contract"] = engine_registry.contract(db)
        # Kusur hazinesi (V4 §18): editör kaydı ve bu çalışmanın otomatik adayları; yalnız değişen kayıt yeni sürüm alır.
        try:
            from app import kusur_kaydi
            summary["kusurlar"] = kusur_kaydi.esitle(db, summary)
        except Exception as e:  # kusur kaydı çalışma özetini düşürmez; hata özete yazılır, gizlenmez
            summary["kusurlar"] = {"hata": f"{type(e).__name__}: {str(e)[:200]}"}
        # Erişim hafızası (Aşama 4.1): kaynak başına son çalışan akış ve ardışık sonuç; onarım zinciri bunu kullanır.
        try:
            from app import erisim_onarim
            erisim_onarim.hafiza_yaz(db, sources_for_memory(output), datetime.now(timezone.utc).replace(tzinfo=None))
        except Exception as e:  # hafıza yazılamazsa özet düşmez; hata özete yazılır
            summary["erisim_hafizasi_hata"] = f"{type(e).__name__}: {str(e)[:200]}"
        # Dağıtık toplama: GitHub'daki okumanın kaynak sonuçları ortam başarı hafızasına (sunucununki paketle gelir).
        if os.environ.get("GITHUB_ACTIONS") == "true":
            try:
                from app import toplama_paketi
                intake = json.loads((Path(output) / "source-intake.json").read_text())
                toplama_paketi.ortam_kaydet(db, "github", intake.get("sources", []), intake.get("date"),
                                            datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
            except Exception as e:  # hafıza yazımı çalışma özetini düşürmez; hata özete yazılır
                summary["ortam_hafizasi_hata"] = f"{type(e).__name__}: {str(e)[:160]}"
        db.execute("INSERT OR REPLACE INTO run_ledger VALUES (?, ?, ?, ?)",
                   [run_id, datetime.now(timezone.utc).replace(tzinfo=None), json.dumps(summary, ensure_ascii=False), json.dumps(failed)])
    (Path(output) / "run-ledger.json").write_text(json.dumps({"run_id": run_id, **summary}, ensure_ascii=False, indent=2))
    print("RUN_LEDGER " + json.dumps({"run_id": run_id, **summary}, ensure_ascii=False))
    return summary


def main(argv=None):
    a = argparse.ArgumentParser(description="Çalışma özetini run_ledger tablosuna yaz (yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--db", default=None)
    args = a.parse_args(argv)
    record(args.output, args.db or Path(args.output) / "research.duckdb")


if __name__ == "__main__":
    main()
