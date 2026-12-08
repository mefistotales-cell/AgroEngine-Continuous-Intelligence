"""GitHub zamanlanmış iş bekçisi (sunucuda, döngü sonunda).

GitHub'ın zamanlayıcısı durduğunda (7–8 Aralık 2026'da saatlerce olduğu gibi) kaynak okuma, sunucu eşitleme ve
sağlık kontrolü kendiliğinden çalışmaz; sağlık kontrolü de zamanlanmış olduğu için bunu kendisi fark edemez.
Sunucu bağımsız çalıştığından, son zamanlanmış çalışmaların yaşını herkese açık GitHub API'sinden okur ve
sonucu döngü kaydına yazar.

Tetikleme (editör kararı, 8 Aralık 2026): /etc/agroengine/github-dispatch.token varsa (yalnızca bu depoda
"Actions: Read and write" yetkili ince taneli anahtar), gecikmiş iş akışı `workflow_dispatch` ile başlatılır.
Her iş akışı en çok 2 saatte bir tetiklenir; adres ve iş akışı listesi sabittir. Sunucu yine hiçbir şey yazmaz:
işi GitHub çalıştırır ve hazineye yine GitHub yazar (tek yazar kuralı korunur).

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
FILES = {"Source intake and category validation": "source-intake.yml", "Server sync": "server-sync.yml", "Health check": "health-check.yml"}
TOKEN_FILE = Path("/etc/agroengine/github-dispatch.token")
KICK_EVERY_H = 2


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


def dispatch(name, token, opener=None):
    url = f"https://api.github.com/repos/{REPO}/actions/workflows/{FILES[name]}/dispatches"
    body = json.dumps({"ref": "main"}).encode()
    if opener:
        return opener(url, body)
    req = urllib.request.Request(url, data=body, method="POST",
                                 headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                                          "User-Agent": "AgroEngine-server-watch"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status


def kick(result, state_file, token=None, now=None, opener=None):
    """Gecikmiş iş akışlarını başlatır (anahtar varsa). Her iş akışı en çok KICK_EVERY_H saatte bir."""
    now = now or datetime.now(timezone.utc)
    if token is None:
        try:
            token = TOKEN_FILE.read_text().strip()
        except OSError:
            token = ""
    if result.get("status") != "gecikme":
        return []
    if not token:
        result["kick"] = "anahtar yok (yalnızca izleniyor)"
        return []
    try:
        last = json.loads(Path(state_file).read_text())
    except (OSError, ValueError):
        last = {}
    kicked = []
    for name in result.get("stale", []):
        prev = last.get(name)
        if prev and (now - _parse(prev)).total_seconds() < KICK_EVERY_H * 3600:
            continue
        try:
            dispatch(name, token, opener)
            last[name] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
            kicked.append(name)
        except Exception as e:  # tetikleme başarısızsa döngü bozulmaz; raporda görünür
            result.setdefault("kick_errors", {})[name] = f"{type(e).__name__}: {str(e)[:100]}"
    Path(state_file).write_text(json.dumps(last))
    result["kicked"] = kicked
    return kicked


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    out.mkdir(parents=True, exist_ok=True)
    result = check()
    state = Path("/var/lib/agroengine")  # kalıcı: döngü klasörleri her çalışmada yenidir
    kick(result, (state if state.is_dir() else out) / "github-kick.json")
    (out / "github-watch.json").write_text(json.dumps(result, ensure_ascii=False))
    print("GITHUB_WATCH " + json.dumps({"status": result["status"], "stale": result.get("stale", []),
                                         "kicked": result.get("kicked", [])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
