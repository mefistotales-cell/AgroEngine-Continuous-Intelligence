"""Merkezi sistem sağlık görünümü (V2 §17): mevcut gözlem kaynaklarını tek görünümde birleştirir.

Yeni izleme altyapısı kurmaz; yalnız okur:
  - `data` dalının arşiv klasörü: server-status.json (sunucu kaynakları, son döngü, GitHub zamanlama gecikmesi),
    analysis-queue.json, gaps-registry.json ve research/consistency/tuik DuckDB arşivleri (server_runs adımları,
    run_ledger motor katkıları ve kaynak erişimi, model_usage, analysis_queue, kayıt tabloları);
  - GitHub Actions REST API (depo açık; anahtarsız okunur, GITHUB_TOKEN varsa yalnız başlıkta kullanılır, yazılmaz):
    iş akışlarının son çalışması, yedekleme ve geri yükleme testi adımı, "Sistem sağlığı" issue'su.
Ölçülemeyen gösterge "ölçülmedi" yazar; tahmin yazılmaz. Çıktı: panel.json ve panel.md. Yayın yok.

    python scripts/sistem_paneli.py --arsiv ARŞİV_KLASÖRÜ --out KLASÖR [--github] [--simdi 2026-12-11T06:00:00Z]
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
API = "https://api.github.com"
# Uyarı eşikleri mevcut sağlık denetiminden (scripts/health_check.py) ve iş akışı zamanlamasından gelir
MAX_PENDING_H = 48
ISLER = ["source-intake.yml", "server-sync.yml", "health-check.yml", "backup.yml", "test.yml", "provider-check.yml",
         "pilot-report.yml", "medas-monthly.yml"]
ARSIVLER = ("research", "consistency", "tuik")


def _zaman(s):
    s = str(s)
    if len(s) == 16 and s[8] == "T" and s.endswith("Z"):  # 20261211T040341Z
        return datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _saat(a, b):
    return round((b - a).total_seconds() / 3600, 1)


def _json(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def arsiv_oku(klasor, simdi):
    """data dalı arşiv klasöründen panel girdileri. Eksik dosya "ölçülmedi" olur."""
    k = Path(klasor)
    out = {"durum": _json(k / "server-status.json"), "kuyruk": _json(k / "analysis-queue.json"),
           "aciklar": _json(k / "gaps-registry.json"), "boyut": {}, "db": {}}
    for ad in ARSIVLER:
        p = k / f"{ad}.duckdb"
        if p.exists():
            out["boyut"][ad] = p.stat().st_size
    rp = k / "research.duckdb"
    if not rp.exists():
        return out
    import duckdb
    with duckdb.connect(str(rp), read_only=True) as db:
        q = lambda sql, *a: db.execute(sql, list(a)).fetchall()  # noqa: E731
        runs = q("SELECT ts, status, failed, steps, code_version FROM server_runs ORDER BY ts DESC LIMIT 12")
        out["db"]["server_runs"] = [{"ts": r[0], "status": r[1], "failed": json.loads(r[2] or "[]"),
                                     "steps": json.loads(r[3] or "[]"), "code_version": r[4]} for r in runs]
        led = q("SELECT run_id, ts, summary FROM run_ledger ORDER BY ts DESC LIMIT 12")
        out["db"]["run_ledger"] = [{"run_id": r[0], "ts": str(r[1]), "summary": json.loads(r[2])} for r in led]
        gun = (simdi - timedelta(days=7)).date()
        out["db"]["model_usage"] = [{"provider": r[0], "toplam": r[1], "basarili": r[2]} for r in q(
            "SELECT provider, count(*), sum(ok::INTEGER) FROM model_usage WHERE day >= ? GROUP BY 1 ORDER BY 1", gun)]
        out["db"]["kuyruk"] = [{"status": r[0], "n": r[1], "en_eski": str(r[2]) if r[2] else None} for r in q(
            "SELECT status, count(*), min(created_at) FROM analysis_queue GROUP BY 1 ORDER BY 1")]
        sinir = simdi - timedelta(hours=24)
        out["db"]["yeni_24s"] = {
            "intake_versions": q("SELECT count(*) FROM intake_versions WHERE first_seen >= ?", sinir)[0][0],
            "knowledge_entries": q("SELECT count(*) FROM knowledge_entries WHERE recorded >= ?", sinir)[0][0]}
        out["db"]["tablo_satir"] = {t: q(f'SELECT count(*) FROM "{t}"')[0][0] for (t,) in q(
            "SELECT table_name FROM duckdb_tables() WHERE schema_name='main' ORDER BY 1")}
        # Kusur hazinesi (V4 §18): her kaydın son sürümünden açık P0/P1 sayısı. Tablo yoksa alan yazılmaz.
        if out["db"]["tablo_satir"].get("defect_log") is not None:
            out["db"]["kusur_acik"] = {f"{r[0]}:{r[1]}": r[2] for r in q(
                "SELECT kaynak, json_extract_string(kayit, '$.oncelik') o, count(*) FROM defect_log d "
                "WHERE surum = (SELECT max(surum) FROM defect_log e WHERE e.kimlik = d.kimlik) "
                "AND json_extract_string(kayit, '$.durum') IN ('açık','düzeltiliyor','doğrulama bekliyor','tekrarladı','gözleniyor') "
                "AND o IN ('P0','P1') GROUP BY 1, 2 ORDER BY 1, 2")}
    return out


def _get(url, token=None):
    h = {"Accept": "application/vnd.github+json", "User-Agent": "agroengine-sistem-paneli"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.loads(r.read())


def github_oku(get=None):
    """İş akışlarının son çalışmaları, yedek/geri yükleme adımı ve sağlık issue'su. Ağ hatası "ölçülmedi" olur."""
    token = os.environ.get("GITHUB_TOKEN")
    get = get or (lambda url: _get(url, token))
    out = {"isler": {}, "yedek": None, "saglik_issue": None, "hata": []}
    for wf in ISLER:
        try:
            runs = get(f"{API}/repos/{REPO}/actions/workflows/{wf}/runs?branch=main&per_page=10")["workflow_runs"]
        except Exception as e:  # tek iş akışının okunamaması diğerlerini durdurmaz
            out["hata"].append(f"{wf}: {type(e).__name__}")
            continue
        bitmis = [r for r in runs if r.get("status") == "completed"]
        son = bitmis[0] if bitmis else None
        basarili = next((r for r in bitmis if r.get("conclusion") == "success"), None)
        out["isler"][wf] = {"son": son and {"conclusion": son["conclusion"], "zaman": son["updated_at"], "url": son["html_url"],
                                            "olay": son["event"]},
                            "son_basarili": basarili and basarili["updated_at"],
                            "son10_basari": f"{sum(r.get('conclusion') == 'success' for r in bitmis)}/{len(bitmis)}"}
        if wf == "backup.yml" and son:
            try:
                jobs = get(f"{API}/repos/{REPO}/actions/runs/{son['id']}/jobs")["jobs"]
                adimlar = {s["name"]: s.get("conclusion") for j in jobs for s in j.get("steps", [])}
                geri = next((v for k, v in adimlar.items() if k.startswith("Geri yükleme testi")), None)
                out["yedek"] = {"zaman": son["updated_at"], "sonuc": son["conclusion"], "geri_yukleme_testi": geri,
                                "url": son["html_url"]}
            except Exception as e:
                out["hata"].append(f"backup jobs: {type(e).__name__}")
    try:
        iss = get(f"{API}/repos/{REPO}/issues?labels=sistem-sagligi&state=all&per_page=1")
        if iss:
            out["saglik_issue"] = {"numara": iss[0]["number"], "durum": iss[0]["state"], "guncelleme": iss[0]["updated_at"]}
    except Exception as e:
        out["hata"].append(f"issue: {type(e).__name__}")
    return out


def panel(arsiv, gh, simdi):
    """15 V2 göstergesi. Her biri {deger, kaynak} ya da {deger: 'ölçülmedi', neden}."""
    d, db = arsiv.get("durum") or {}, arsiv.get("db") or {}
    runs, led = db.get("server_runs") or [], db.get("run_ledger") or []
    yok = lambda neden: {"deger": "ölçülmedi", "neden": neden}  # noqa: E731
    p, uyari = {}, []

    if runs:
        son = runs[0]
        adim = [s.split(" ", 1) for s in son["steps"]]
        bas = [a for durum, a in adim if durum != "ok"]
        sik = {}
        for r in runs:
            for s in r["steps"]:
                durum, a = s.split(" ", 1)
                sik.setdefault(a, [0, 0])
                sik[a][0] += durum == "ok"
                sik[a][1] += 1
        katki = (led[0]["summary"].get("engine_contributions") if led else {}) or {}
        p["motorlar"] = {"deger": {"son_dongu": son["ts"], "calisan": len(adim) - len(bas), "basarisiz": bas,
                                   "son_donguler_adim_basarisi": {a: f"{o}/{n}" for a, (o, n) in sorted(sik.items()) if o < n},
                                   "katki_yok": sorted(m for m, v in katki.items() if not v.get("new_records"))},
                         "kaynak": "research.server_runs, run_ledger"}
        if bas:
            uyari.append(f"Son sunucu döngüsünde başarısız adım: {', '.join(bas)}")
        sci = next((r["ts"] for r in runs if "ok science" in r["steps"]), None)
        p["son_arastirma"] = {"deger": sci, "yas_saat": sci and _saat(_zaman(sci), simdi), "kaynak": "server_runs: science adımı"}
    else:
        p["motorlar"] = yok("server_runs okunamadı")
        p["son_arastirma"] = yok("server_runs okunamadı")
    if d.get("synced_at"):
        p["son_hafiza_yazma"] = {"deger": d["synced_at"], "yas_saat": _saat(_zaman(d["synced_at"]), simdi),
                                 "eklenen_surum": led[0]["summary"].get("memory_versions_added") if led else None,
                                 "kaynak": "data dalı server-status.json (synced_at) + run_ledger"}
    else:
        p["son_hafiza_yazma"] = yok("server-status.json yok")
    if led:
        s = led[0]["summary"]
        p["kaynak_erisimi"] = {"deger": {"kayitli": s.get("sources_registered"), "calisan": s.get("sources_ok"),
                                         "basarisiz": s.get("sources_failed"), "bozuk_ornek": (s.get("degraded_sources") or [])[:10],
                                         # Neden sınıfları: eski kayıtlarda yoktur, o durumda "kayıtlı değil" yazılır.
                                         "neden": s.get("failure_kinds") or "kayıtlı değil (bu sürümden önceki çalışma)"},
                               "kaynak": f"run_ledger {led[0]['run_id']}"}
    else:
        p["kaynak_erisimi"] = yok("run_ledger okunamadı")
    # Arama motoru başına bağımsız başarı (SearXNG; sunucunun son döngüsü). Ölçüm yoksa yazılmaz, tahmin yok.
    se = d.get("search_engines")
    if "kaynak_erisimi" in p and p["kaynak_erisimi"].get("deger") != "ölçülmedi":
        p["kaynak_erisimi"]["deger"]["arama_motorlari"] = (
            {e: f"{s.get('sorgu_yaniti')}/{s.get('sorgu')} sorgu, {s.get('cevapsiz')} cevapsız" for e, s in sorted(se.items())}
            if se else "ölçülmedi (sunucu henüz motor ölçümü göndermedi)")
        for e, s in (se or {}).items():
            if s.get("sorgu") and not s.get("sorgu_yaniti"):
                uyari.append(f"Arama motoru {e}: son döngüde {s['sorgu']} sorgunun hiçbirinde sonuç yok")
    kq = db.get("kuyruk")
    if kq is not None:
        bekleyen = next((x for x in kq if x["status"] == "pending"), None)
        yas = bekleyen and bekleyen["en_eski"] and _saat(_zaman(bekleyen["en_eski"]), simdi)
        p["arastirma_kuyrugu"] = {"deger": {x["status"]: x["n"] for x in kq}, "en_eski_bekleyen_saat": yas,
                                  "kaynak": "research.analysis_queue"}
        if yas and yas > MAX_PENDING_H:
            uyari.append(f"Analiz kuyruğunda {bekleyen['n']} kayıt bekliyor; en eskisi {yas} saat (sınır {MAX_PENDING_H})")
    else:
        p["arastirma_kuyrugu"] = yok("analysis_queue okunamadı")
    p["hazine_buyuklugu"] = {"deger": db.get("tablo_satir") or "ölçülmedi", "kaynak": "research.duckdb tablo satırları"}
    p["yeni_benzersiz_kayit_24s"] = {"deger": db.get("yeni_24s") or "ölçülmedi",
                                     "kaynak": "intake_versions.first_seen, knowledge_entries.recorded"}
    ac = arsiv.get("aciklar") or {}
    p["bilgi_aciklari"] = {"deger": ac.get("counts") or (led[0]["summary"].get("open_gaps") if led else "ölçülmedi"),
                           "kaynak": "data dalı gaps-registry.json"}
    mu = db.get("model_usage")
    p["yz_basari_7g"] = {"deger": {x["provider"]: f"{x['basarili']}/{x['toplam']}" for x in mu} if mu is not None else "ölçülmedi",
                         "kaynak": "research.model_usage (sunucu ve iş akışı çağrıları)"}
    r = d.get("resources")
    p["kaynak_kullanimi"] = {"deger": r and {"load1": r.get("load1"), "bellek_bos_mb": r.get("mem_available_mb"),
                                             "bellek_toplam_mb": r.get("mem_total_mb"), "disk_bos_gb": r.get("disk_free_gb")},
                             "zaman": d.get("exported_at"), "kaynak": "server-status.json",
                             "not": "CPU yalnız 1 dakikalık yük ortalaması; adım başına süre ve bellek kaydı yok"} \
        if r else yok("server-status.json yok")
    p["veritabani_boyutlari"] = {"deger": {k: round(v / 1e6, 1) for k, v in arsiv.get("boyut", {}).items()},
                                 "birim": "MB", "sinir": "90 MB (data dalı tek dosya)", "kaynak": "data dalı archive/"}
    for k, v in arsiv.get("boyut", {}).items():
        if v > 80e6:
            uyari.append(f"{k}.duckdb {v / 1e6:.1f} MB: 90 MB sınırına yakın")
    y = (gh or {}).get("yedek")
    p["son_yedek"] = {"deger": y["zaman"], "sonuc": y["sonuc"], "url": y["url"], "kaynak": "backup.yml"} if y else \
        yok("GitHub okunmadı" if not gh else "backup.yml çalışması yok")
    p["son_geri_yukleme_testi"] = {"deger": y["geri_yukleme_testi"], "zaman": y["zaman"], "kaynak": "backup.yml 'Geri yükleme testi' adımı"} \
        if y and y.get("geri_yukleme_testi") else yok("adım sonucu okunamadı")
    if y and y.get("geri_yukleme_testi") not in (None, "success"):
        uyari.append(f"Son geri yükleme testi: {y['geri_yukleme_testi']}")
    isler = (gh or {}).get("isler")
    p["github_actions"] = {"deger": {wf: {"son": v["son"] and v["son"]["conclusion"], "zaman": v["son"] and v["son"]["zaman"],
                                          "son10": v["son10_basari"]} for wf, v in isler.items()}, "kaynak": "GitHub Actions REST"} \
        if isler else yok("GitHub okunmadı")
    for wf, v in (isler or {}).items():
        if v["son"] and v["son"]["conclusion"] not in ("success", "skipped"):
            uyari.append(f"{wf} son çalışması: {v['son']['conclusion']}")
        ok, n = (int(x) for x in v["son10_basari"].split("/"))
        if n >= 3 and ok / n < 0.8:
            uyari.append(f"{wf} son {n} çalışmanın {ok}'i başarılı (%{100 * ok / n:.0f})")
    for x in mu or []:
        if x["toplam"] >= 10 and not x["basarili"]:
            uyari.append(f"Yapay zekâ sağlayıcısı {x['provider']}: 7 günde {x['toplam']} çağrının hiçbiri başarılı değil")
    gs = d.get("github_schedule") or {}
    if gs.get("stale"):
        uyari.append(f"Zamanlanmış iş gecikmesi: {', '.join(gs['stale'])}")
    iss = (gh or {}).get("saglik_issue")
    if iss and iss["durum"] == "open":
        uyari.append(f"Sistem sağlığı issue'su #{iss['numara']} açık")
    acik = db.get("kusur_acik") or {}
    if acik:
        uyari.append("Açık P0/P1 kusur (V4 §19; açıkken üretime hazır denmez): "
                     + ", ".join(f"{k} {v}" for k, v in sorted(acik.items())))
    p["uyarilar"] = {"deger": uyari, "zamanlama": gs.get("status"), "saglik_issue": iss,
                     "kaynak": "server-status.github_schedule, health-check issue, yukarıdaki eşikler"}
    return {"olusturma": simdi.strftime("%Y-%m-%dT%H:%M:%SZ"), "kod_surumu": d.get("code_version"),
            "gostergeler": p, "okuma_hatalari": (gh or {}).get("hata", []), "yayin": False}


BASLIK = {"motorlar": "Aktif ve başarısız motorlar", "son_arastirma": "Son başarılı araştırma",
          "son_hafiza_yazma": "Son başarılı hafıza yazma", "kaynak_erisimi": "Kaynak erişim durumu",
          "arastirma_kuyrugu": "Araştırma kuyruğu", "hazine_buyuklugu": "Bilgi hazinesi büyüklüğü (satır)",
          "yeni_benzersiz_kayit_24s": "Yeni benzersiz kayıtlar (24 saat)", "bilgi_aciklari": "Bilgi açıkları",
          "yz_basari_7g": "Yapay zekâ başarı oranı (7 gün)", "kaynak_kullanimi": "CPU, RAM ve disk",
          "veritabani_boyutlari": "Veritabanı boyutları", "son_yedek": "Son yedekleme",
          "son_geri_yukleme_testi": "Son geri yükleme testi", "github_actions": "GitHub Actions", "uyarilar": "Hata ve gecikme uyarıları"}


def md(pn):
    L = ["# Sistem sağlık görünümü", "", f"Oluşturma: {pn['olusturma']} · sunucu kod sürümü `{(pn['kod_surumu'] or '?')[:7]}` · "
         "yalnız okur; ölçülemeyen gösterge 'ölçülmedi' yazar.", "", "| # | Gösterge | Değer | Kaynak |", "|---|---|---|---|"]
    for i, (k, b) in enumerate(BASLIK.items(), 1):
        g = pn["gostergeler"].get(k, {})
        v = g.get("deger")
        ek = {x: y for x, y in g.items() if x not in ("deger", "kaynak")}
        metin = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
        if ek:
            metin += " · " + "; ".join(f"{x}: {json.dumps(y, ensure_ascii=False) if not isinstance(y, str) else y}" for x, y in ek.items())
        L.append(f"| {i} | {b} | {metin.replace('|', '/')} | {g.get('kaynak', '')} |")
    u = pn["gostergeler"]["uyarilar"]["deger"]
    L += ["", "## Uyarılar", ""] + ([f"- {x}" for x in u] or ["- Uyarı yok."])
    if pn["okuma_hatalari"]:
        L += ["", "Okunamayanlar: " + "; ".join(pn["okuma_hatalari"])]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arsiv", required=True, help="data dalı archive/ klasörünün kopyası")
    ap.add_argument("--out", required=True)
    ap.add_argument("--github", action="store_true", help="GitHub Actions REST'ten oku")
    ap.add_argument("--simdi")
    a = ap.parse_args(argv)
    simdi = _zaman(a.simdi) if a.simdi else datetime.now(timezone.utc)
    pn = panel(arsiv_oku(a.arsiv, simdi), github_oku() if a.github else None, simdi)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "panel.json").write_text(json.dumps(pn, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    (out / "panel.md").write_text(md(pn), encoding="utf-8")
    print(f"PANEL uyarı={len(pn['gostergeler']['uyarilar']['deger'])} okunamayan={len(pn['okuma_hatalari'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
