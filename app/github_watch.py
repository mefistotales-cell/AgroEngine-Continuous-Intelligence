"""GitHub zamanlanmış iş bekçisi (sunucuda, döngü sonunda).

GitHub'ın zamanlayıcısı durduğunda (7–8 Aralık 2026'da saatlerce olduğu gibi) kaynak okuma, sunucu eşitleme ve
sağlık kontrolü kendiliğinden çalışmaz; sağlık kontrolü de zamanlanmış olduğu için bunu kendisi fark edemez.
Sunucu bağımsız çalıştığından, son zamanlanmış çalışmaların yaşını herkese açık GitHub API'sinden okur ve
sonucu döngü kaydına yazar. Yazma yetkisi yoktur, iş tetiklemez; yalnızca gözler (tek yazar kuralı).

Kullanım: python -m app.github_watch <çıktı klasörü>   (her durumda 0 ile çıkar; döngüyü bozmaz)
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
API = f"https://api.github.com/repos/{REPO}/actions/runs?event=schedule&per_page=50"
# İş akışı adı → en çok kaç saat zamanlanmış çalışma görülmeyebilir (cron aralığı + GitHub gecikme payı).
WATCH = {"Source intake and category validation": 3, "Server sync": 5, "Health check": 3}


def fetch(opener=None):
    if opener:
        return json.loads(opener(API))
    req = urllib.request.Request(API, headers={"Accept": "application/vnd.github+json", "User-Agent": "AgroEngine-server-watch"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read(4_000_000))


def _parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def check(opener=None, now=None):
    now = now or datetime.now(timezone.utc)
    try:
        runs = fetch(opener).get("workflow_runs", [])
    except Exception as e:  # ağ yoksa: bilinmiyor (sorun sayılmaz, tahmin yapılmaz)
        return {"status": "bilinmiyor", "error": f"{type(e).__name__}: {str(e)[:120]}", "checked_at": now.strftime("%Y%m%dT%H%M%SZ")}
    latest = {}
    for r in runs:
        name, at = r.get("name"), r.get("created_at")
        if name in WATCH and at and (name not in latest or at > latest[name]):
            latest[name] = at
    workflows, stale = {}, []
    for name, limit in WATCH.items():
        if name not in latest:
            workflows[name] = {"last": None, "age_h": None, "limit_h": limit}
            stale.append(name)
            continue
        age = round((now - _parse(latest[name])).total_seconds() / 3600, 1)
        workflows[name] = {"last": latest[name], "age_h": age, "limit_h": limit}
        if age > limit:
            stale.append(name)
    return {"status": "gecikme" if stale else "ok", "stale": stale, "workflows": workflows,
            "checked_at": now.strftime("%Y%m%dT%H%M%SZ")}


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out.mkdir(parents=True, exist_ok=True)
    result = check()
    (out / "github-watch.json").write_text(json.dumps(result, ensure_ascii=False))
    print("GITHUB_WATCH " + json.dumps({"status": result["status"], "stale": result.get("stale", [])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
