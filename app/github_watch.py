"""GitHub zamanlanmış iş bekçisi (sunucuda, döngü sonunda).

GitHub'ın zamanlayıcısı durduğunda (7–8 Aralık 2026'da saatlerce olduğu gibi) kaynak okuma, sunucu eşitleme ve
sağlık kontrolü kendiliğinden çalışmaz; sağlık kontrolü de zamanlanmış olduğu için bunu kendisi fark edemez.
Sunucu bağımsız çalıştığından, son zamanlanmış çalışmaların yaşını herkese açık GitHub API'sinden okur ve
sonucu döngü kaydına yazar.

Tetikleme (editör kararı, 8 Aralık 2026): /etc/agroengine/github-dispatch.token varsa (yalnızca bu depoda
"Actions: Read and write" yetkili ince taneli anahtar), gecikmiş iş akışı `workflow_dispatch` ile başlatılır.
Gecikme bekçisi her iş akışını en çok 2 saatte bir tetikler; adres ve iş akışı listesi sabittir. Sunucu yine hiçbir şey yazmaz:
işi GitHub çalıştırır ve hazineye yine GitHub yazar (tek yazar kuralı korunur).

Döngü sonu aktarımı (editör isteği, 23 Aralık 2026): GitHub iki saatte bir başlaması gereken aktarımı 17 saatte yalnız 3 kez
kendisi başlattı, 6 kez bekçi başlattı. Artık döngü paketi yazılınca aktarım beklenmeden başlatılır (`--paket`); saatlik bekçi
yedek olarak kalır. Aynı kilit, süren koşuyu bekleme ve devre kesici burada da geçerlidir.

Kullanım: python -m app.github_watch <çıktı klasörü> [--kick | --paket]   (her durumda 0 ile çıkar; döngüyü bozmaz)
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from app.schedule_limits import GITHUB_LIMITS_H

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
API = f"https://api.github.com/repos/{REPO}/actions/workflows/{{file}}/runs?status=success&per_page=30"
DATA_COMMITS = f"https://api.github.com/repos/{REPO}/commits?sha=data&per_page=50"
# Öz onarım devre kesicisi için durumdan bağımsız son koşular (başarılı, başarısız, süren).
RUNS_ALL = f"https://api.github.com/repos/{REPO}/actions/workflows/{{file}}/runs?branch=main&per_page=15"
# Tazelik, hangi olayla başlatıldığına bakılmaksızın gerçek işin son başarıyla yapıldığı zamandır:
#  - kaynak okuma: hafızanın (data dalı) son "Archive research run" kaydı; kapı işinin atladığı çalışmalar sayılmaz
#  - eşitleme ve sağlık kontrolü: zamanlanmış, elle ya da başka iş akışıyla başlatılmış son başarılı çalışma
# İş akışı adı → en çok kaç saat tazelik kaybı kabul edilir.
WATCH = dict(GITHUB_LIMITS_H)  # eşikler app/schedule_limits.py içinde
MEMORY_COMMIT = "Archive research run"
EVENTS = {"schedule", "workflow_dispatch", "workflow_run"}  # PR çalışmaları üretim işi değildir
FILES = {"Source intake and category validation": "source-intake.yml", "Server sync": "server-sync.yml", "Health check": "health-check.yml"}
TOKEN_FILE = Path("/etc/agroengine/github-dispatch.token")
KICK_EVERY_H = 2
PAKET_ARASI_H = 0.5  # döngü sonu: arka arkaya kısa döngüler aktarımı üst üste başlatmaz
PAKET_IZI = " (paket)"  # döngü sonu başlatmaları ayrı izlenir; bekçinin döngü bitmeden başlattığı aktarım yeni paketi taşımaz


def fetch(url=API, opener=None):
    if opener:
        return json.loads(opener(url))
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "AgroEngine-server-watch"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read(4_000_000))


def _parse(ts):
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def check(opener=None, now=None):
    now = now or datetime.now(timezone.utc)
    try:
        # İş akışı başına ayrı sorgu: yoğun PR günlerinde genel listenin ilk sayfası eski işleri dışarıda bırakabilir.
        runs = [r for name in WATCH if name != "Source intake and category validation"
                for r in fetch(API.format(file=FILES[name]), opener).get("workflow_runs", [])]
        commits = fetch(DATA_COMMITS, opener)
    except Exception as e:  # ağ yoksa: bilinmiyor (sorun sayılmaz, tahmin yapılmaz)
        return {"status": "bilinmiyor", "error": f"{type(e).__name__}: {str(e)[:120]}", "checked_at": now.strftime("%Y%m%dT%H%M%SZ")}
    latest = {}
    for r in runs:
        name, at = r.get("name"), r.get("updated_at") or r.get("created_at")
        if (name in WATCH and name != "Source intake and category validation" and r.get("conclusion") == "success"
                and r.get("event") in EVENTS and at and (name not in latest or at > latest[name])):
            latest[name] = at
    for c in commits if isinstance(commits, list) else []:
        msg, at = (c.get("commit") or {}).get("message", ""), ((c.get("commit") or {}).get("committer") or {}).get("date")
        if msg.startswith(MEMORY_COMMIT) and at:
            at = at.replace("+00:00", "Z")
            key = "Source intake and category validation"
            if key not in latest or at > latest[key]:
                latest[key] = at
    workflows, stale = {}, []
    for name, limit in WATCH.items():
        if name not in latest:
            workflows[name] = {"last": None, "age_h": None, "limit_h": limit}
            stale.append(name)
            continue
        age = round((now - _parse(latest[name])).total_seconds() / 3600, 1)
        workflows[name] = {"last": latest[name], "age_h": age, "limit_h": limit}
        # Tam eşik gecikmedir. `>` saatlik bakışta eşit yaşı bir tur (yaklaşık 1 sa) daha bekletir.
        if age >= limit:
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


def son_kosular(name):
    """Bir iş akışının main üzerindeki son koşuları (yeniden eskiye; herkese açık API, anahtar gerekmez)."""
    return fetch(RUNS_ALL.format(file=FILES[name])).get("workflow_runs", [])


def kick(result, state_file, token=None, now=None, opener=None, kosu_getir=None, pencere_h=KICK_EVERY_H, iz=""):
    """Gecikmiş iş akışlarını başlatır (anahtar varsa). Her iş akışı en çok pencere_h saatte bir.

    Öz onarım (Seviye 1, app/oz_onarim.py): tetiklemeden önce son koşulara bakılır; bir koşu sürüyorsa beklenir,
    iş üst üste `devre_esigi` kez düştüyse tetiklenmez (devre kesici) ve neden `result["oz_onarim"]`a yazılır."""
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
    import fcntl
    lock = open(str(state_file) + ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # aynı anda iki bekçi tetikleme yapmaz
    except OSError:
        result["kick"] = "başka bir bekçi çalışıyor; atlandı"
        lock.close()
        return []
    try:
        return _kick(result, state_file, token, now, opener, kosu_getir, pencere_h, iz)
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()


def _kick(result, state_file, token, now, opener, kosu_getir=None, pencere_h=KICK_EVERY_H, iz=""):
    try:
        last = json.loads(Path(state_file).read_text())
    except (OSError, ValueError):
        last = {}
    kicked = []
    for name in result.get("stale", []):
        prev = last.get(name + iz)
        # Tam pencere_h saatte yeniden başlatılır (`<` eşit süreyi engellemez).
        # Başarısız tetikleme last'a yazılmaz; pencere dolmaz, sonraki bakış yeniden dener.
        if prev and (now - _parse(prev)).total_seconds() < pencere_h * 3600:
            continue
        # Sahte tetikleyiciyle (opener) koşu geçmişi verilmemişse eski davranış korunur; gerçekte API'den okunur.
        getir = kosu_getir or (son_kosular if opener is None else None)
        if getir is not None:
            from app import oz_onarim
            try:
                k = oz_onarim.karar(getir(name))
            except Exception as e:  # geçmiş okunamazsa erişilebilirlik korunur: tetiklenir, durum kaydedilir
                k = {"eylem": "tetikle", "ardisik_hata": None, "neden": f"karar alınamadı: {type(e).__name__}", "son": None}
            result.setdefault("oz_onarim", {})[name] = k
            if k["eylem"] != "tetikle":
                continue
        try:
            dispatch(name, token, opener)
            last[name] = last[name + iz] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
            kicked.append(name)
        except Exception as e:  # tetikleme başarısızsa döngü bozulmaz; raporda görünür
            result.setdefault("kick_errors", {})[name] = f"{type(e).__name__}: {str(e)[:100]}"
    Path(state_file).write_text(json.dumps(last))
    result["kicked"] = kicked
    return kicked


def paket_gonder(state_file, token=None, now=None, opener=None, kosu_getir=None):
    """Döngü paketi yeni yazıldı: gecikme beklenmeden Server sync başlatılır. Süren koşu varsa ya da iş üst üste düştüyse
    başlatılmaz; saatlik bekçi sonra yeniden bakar. Başlatma aynı durum dosyasına yazılır, bekçi ikinci kez başlatmaz.
    Yarım saatlik ara yalnız önceki döngü sonu başlatmasına bakar (25 Aralık 2026: bekçi aktarımı döngü bitmeden başlattı,
    biten döngünün paketi iki saat bekledi)."""
    result = {"status": "gecikme", "stale": ["Server sync"]}
    kick(result, state_file, token, now, opener, kosu_getir, PAKET_ARASI_H, PAKET_IZI)
    return {"status": "paket", **{k: v for k, v in result.items() if k not in ("status", "stale")}}


def main():
    """python -m app.github_watch <klasör> [--kick | --paket]. --kick: saatlik zamanlayıcı, yalnız gecikmiş işi başlatır.
    --paket: döngü sonu, yeni paketin aktarımını başlatır. Döngünün github_watch adımı (bayraksız) yalnız gözler.
    Kilit, ortak durum dosyası ve süren koşu denetimi çift tetiklemeyi önler."""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = Path(args[0]) if args else Path(".")
    out.mkdir(parents=True, exist_ok=True)
    state = Path("/var/lib/agroengine")  # kalıcı: döngü klasörleri her çalışmada yenidir
    if "--paket" in sys.argv:
        try:
            result = paket_gonder((state if state.is_dir() else out) / "github-kick.json")
        except Exception as e:  # aktarım başlatılamazsa döngü bozulmaz; saatlik bekçi dener
            result = {"status": "paket", "error": f"{type(e).__name__}: {str(e)[:120]}"}
        print("GITHUB_PAKET " + json.dumps(result, ensure_ascii=False))
        return
    result = check()
    if "--kick" in sys.argv:
        kick(result, (state if state.is_dir() else out) / "github-kick.json")
        # Üst denetçinin özeti bu dosyayla taşınır: iş akışı bu dosyayı döngü paketinden ayrı çeker; döngü takılıp
        # paket yazılamasa da denetçinin uyarısı durum dosyasına ulaşır.
        from app import sistem_denetci
        result["sistem_denetci"] = sistem_denetci.rapor_ozeti(out.resolve().parent)
    (out / "github-watch.json").write_text(json.dumps(result, ensure_ascii=False))
    print("GITHUB_WATCH " + json.dumps({k: result[k] for k in ("status", "stale", "kicked", "kick", "kick_errors", "oz_onarim", "error")
                                        if k in result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
