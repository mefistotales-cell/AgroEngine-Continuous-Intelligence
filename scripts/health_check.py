"""Sistem sağlığı: kesintisiz çalışmanın izlenmesi (yalnızca okur, tek bir issue açar/günceller/kapatır).

Denetlenenler:
  - Kaynak okuma iş akışının main üzerindeki son çalışmaları: üst üste başarısızlık
  - Süre sınırında yarıda kesilen okuma (GitHub bunu "cancelled" yazar) ve süresi sınıra yaklaşan iş
  - Son başarılı çalışmanın yaşı (her 4 saatte bir çalışması beklenir)
  - `data` dalındaki son araştırma hafızası kaydının yaşı
  - Bekleyen analiz kuyruğu (`data` dalı, archive/analysis-queue.json): 48 saatten uzun süredir yapay zekâ bekleyen
    ya da model çıktısı üst üste denetimden geçtiği için editör bekleyen analizler
  - Sunucu dosyalarının son yedeği (`sunucu-yedek-*` yayını, .github/workflows/sunucu-yedegi.yml): 50 saatten eskiyse
  - Sunucudaki motor bekçisinin bulguları (app/motor_bekcisi.py) ve bekçinin susup susmadığı
Sorun varsa "Sistem sağlığı" issue'su açılır; sorun listesi değişmedikçe yeni yorum yazılmaz, yalnız sayılar tazelenir. Sorun
kalmayınca issue kapatılır.
"""
import base64
import hashlib
import json
import os
import re
import sys
from pathlib import Path
import urllib.error
import urllib.request
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app.schedule_limits as _limits  # noqa: E402

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
WORKFLOW = "source-intake.yml"
LABEL = "sistem-sagligi"
TITLE = "Sistem sağlığı uyarısı"
MAX_CONSECUTIVE_FAILURES = 2
MAX_SUCCESS_AGE_H = 9      # 4 saatlik zamanlama + bir kaçırma payı
MAX_DATA_AGE_H = 12
MAX_YEDEK_AGE_H = 50       # sunucu yedeği günlüktür; bir gün kaçırma payı


def hours_since(stamp, now):
    return (now - datetime.fromisoformat(stamp.replace("Z", "+00:00"))).total_seconds() / 3600


def evaluate(runs, data_commit_time, now):
    """runs: en yeniden eskiye, tamamlanmış çalışmalar [{conclusion, created_at, html_url}]. Sorun listesi döner."""
    problems = []
    done = [r for r in runs if r.get("conclusion") not in (None, "cancelled", "skipped")]
    streak = 0
    for r in done:
        if r["conclusion"] == "success":
            break
        streak += 1
    if streak >= MAX_CONSECUTIVE_FAILURES:
        problems.append(f"Kaynak okuma üst üste {streak} kez başarısız oldu. Son çalışma: {done[0].get('html_url')}")
    last_ok = next((r for r in done if r["conclusion"] == "success"), None)
    if not last_ok:
        problems.append("Son çalışmalar arasında başarılı kaynak okuma yok.")
    elif hours_since(last_ok["created_at"], now) > MAX_SUCCESS_AGE_H:
        problems.append(f"Son başarılı kaynak okuma {hours_since(last_ok['created_at'], now):.0f} saat önce "
                        f"(beklenen en çok {MAX_SUCCESS_AGE_H} saat).")
    if data_commit_time is None:
        problems.append("`data` dalında araştırma hafızası kaydı bulunamadı.")
    elif hours_since(data_commit_time, now) > MAX_DATA_AGE_H:
        problems.append(f"Araştırma hafızası {hours_since(data_commit_time, now):.0f} saattir güncellenmedi "
                        f"(beklenen en çok {MAX_DATA_AGE_H} saat).")
    return problems


OKUMA_ISLERI = ("intake", "kod-testi")
OKUMA_SINIR_DK = 20        # source-intake.yml timeout-minutes (tests/test_health_check.py eşitliği denetler)
OKUMA_UYARI_ORANI = 0.8


def okuma_problems(calismalar):
    """calismalar: en yeniden eskiye, her çalışmanın işleri [{name, conclusion, dakika}].

    22 Aralık 2026: süre sınırında kesilen 16 çalışma "cancelled" sayılıp atlandığı için hiç uyarı üretmedi. Sırada beklerken
    yerini yenisine bırakan çalışmanın işi yoktur, sayılmaz; hafıza taze olduğu için okuma yapmayan çalışma da sayılmaz."""
    out = []
    for ad in OKUMA_ISLERI:
        isler = [i for c in calismalar for i in c if i["name"] == ad and i["conclusion"] in ("success", "failure", "cancelled") and i["dakika"] > 0]
        kesilen = sum(i["conclusion"] == "cancelled" for i in isler[:5])
        if kesilen >= MAX_CONSECUTIVE_FAILURES:
            out.append(f"Kaynak okumanın `{ad}` işi son {len(isler[:5])} çalışmanın {kesilen} tanesinde yarıda kesildi (süre sınırı {OKUMA_SINIR_DK} dakika).")
        elif isler and isler[0]["conclusion"] == "success" and isler[0]["dakika"] >= OKUMA_UYARI_ORANI * OKUMA_SINIR_DK:
            out.append(f"Kaynak okumanın `{ad}` işi süre sınırına yaklaştı: {isler[0]['dakika']:.0f} / {OKUMA_SINIR_DK} dakika.")
    return out


def yedek_problems(etiketler, now):
    """Son sunucu yedeğinin yaşı; zaman etiketin içindedir (sunucu-yedek-YYYYAAGG-SSDD)."""
    zaman = sorted(m.group(1) for m in (re.fullmatch(r"sunucu-yedek-(\d{8}-\d{4})", str(e)) for e in etiketler) if m)
    if not zaman:
        return ["Sunucu dosyalarının yedeği bulunamadı (sunucu-yedegi.yml)."]
    yas = (now - datetime.strptime(zaman[-1], "%Y%m%d-%H%M").replace(tzinfo=timezone.utc)).total_seconds() / 3600
    return [f"Sunucu dosyalarının son yedeği {yas:.0f} saat önce alındı (sunucu-yedegi.yml)."] if yas > MAX_YEDEK_AGE_H else []


MAX_SERVER_SILENCE_H = _limits.MAX_SERVER_SILENCE_H  # 4 saatlik döngü + bir kaçırma payı (app/schedule_limits.py)
MAX_SYNC_AGE_H = 6        # paket 2 saatte bir okunur
MAX_DENETCI_AGE_H = 3     # üst denetçi saatte bir çalışır
MAX_BEKCI_AGE_H = 12      # bekçi her döngünün son adımıdır; susması ayrıca sorundur


def stamp_hours(ts, now):
    return (now - datetime.strptime(ts, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)).total_seconds() / 3600


def github_alarm(gh):
    """Bekçinin gecikme dediği işlerden uyarı gerektirenler (app/schedule_limits.py GITHUB_ALARM_H).

    Bekçi bu bakışta işi başlattıysa ve yaş uyarı eşiğinin altındaysa olağan düzendir, uyarı yoktur.
    Başlatılmadıysa (anahtar yok, hata, ya da önceki tetikleme hâlâ işe yaramadı) ya da yaş eşiği aştıysa uyarı.
    """
    if gh.get("status") != "gecikme":
        return []
    kicked = set(gh.get("kicked") or [])
    out = []
    for name in gh.get("stale", []):
        age = ((gh.get("workflows") or {}).get(name) or {}).get("age_h")
        limit = _limits.GITHUB_ALARM_H.get(name)
        if name not in kicked or age is None or limit is None or age >= limit:
            out.append(name)
    return out


def server_problems(status, now):
    """Sunucu: son çalışma çok eskiyse, paket okunamıyorsa ya da son iki çalışma 'degraded' ise sorun."""
    if not status:
        return []
    out = []
    latest = status.get("latest_run") or {}
    if status.get("synced_at") and stamp_hours(status["synced_at"], now) > MAX_SYNC_AGE_H:
        out.append(f"Sunucu paketi {stamp_hours(status['synced_at'], now):.0f} saattir okunamıyor (server-sync.yml).")
    if latest.get("ts") and stamp_hours(latest["ts"], now) > MAX_SERVER_SILENCE_H:
        out.append(f"Sunucu {stamp_hours(latest['ts'], now):.0f} saattir çalışma bildirmedi (beklenen en çok {MAX_SERVER_SILENCE_H} saat).")
    gh = status.get("github_schedule") or {}
    alarm = github_alarm(gh)
    if alarm:
        detail = ", ".join(f"{n} ({(gh.get('workflows') or {}).get(n, {}).get('age_h') or '?'} saat)" for n in alarm)
        kick = (f"Sunucu tetikledi: {', '.join(gh['kicked'])}." if gh.get("kicked")
                else f"Tetikleme: {gh['kick']}." if gh.get("kick") else "")
        out.append(f"GitHub işleri gecikiyor (sunucu bekçisi, {gh.get('checked_at')}): {detail}. {kick} "
                   "İşler Actions sekmesinden elle başlatılabilir; sunucu araştırmaya devam ediyor.")
    if gh.get("kick_errors"):
        out.append("Sunucu bekçisi işi başlatamadı: " + "; ".join(f"{k}: {v}" for k, v in gh["kick_errors"].items())
                   + " (anahtarın süresi ya da yetkisi kontrol edilmeli).")
    recent = status.get("recent_statuses") or []
    if len(recent) >= 2 and recent[-2:] == ["degraded", "degraded"]:
        out.append("Sunucunun son iki çalışması 'degraded': başarısız adımlar " + ", ".join(latest.get("failed") or []) + ".")
    bilgi = status.get("bilgi_bekcisi") or {}
    if bilgi.get("ts") and stamp_hours(bilgi["ts"], now) <= MAX_BEKCI_AGE_H:  # susan döngüyü yukarıdaki satırlar bildirir
        out += [b["cumle"] for b in bilgi.get("bulgular") or [] if b.get("oncelik") in ("P0", "P1", "P2") and b.get("cumle")]
    bekci = status.get("motor_bekcisi") or {}
    if bekci.get("ts"):
        if stamp_hours(bekci["ts"], now) > MAX_BEKCI_AGE_H:
            out.append(f"Motor bekçisi {stamp_hours(bekci['ts'], now):.0f} saattir rapor vermedi; motorların kusuru şu an izlenmiyor.")
        else:  # P3 yalnız panelde görünür
            out += [b["cumle"] for b in bekci.get("bulgular") or [] if b.get("oncelik") in ("P0", "P1", "P2") and b.get("cumle")]
    return out + denetci_problems(status.get("sistem_denetci"), now)


def denetci_problems(denetci, now):
    """Üst denetçi (döngüden bağımsız, saatte bir): kritik kontrol ya da susan denetçi. Rapor yaşı, özetin sunucuda alındığı
    ana (`okundu`) göre ölçülür; özetin kendisi de tazelenmiyorsa eşitleme payı eklenerek şimdiye göre."""
    if not isinstance(denetci, dict):  # henüz kurulmadı
        return []
    uretildi, okundu = iso(denetci.get("uretildi_utc")), iso(denetci.get("okundu"))
    if uretildi is None:
        return ["Üst denetçi rapor vermedi ya da raporu okunamıyor (agroengine-denetci.timer)."]
    yas = (now - uretildi).total_seconds() / 3600
    if (okundu and (okundu - uretildi).total_seconds() / 3600 > MAX_DENETCI_AGE_H) or yas > MAX_DENETCI_AGE_H + MAX_SYNC_AGE_H:
        return [f"Üst denetçinin son raporu {yas:.0f} saat önce (beklenen en çok {MAX_DENETCI_AGE_H} saat); "
                "döngünün takılması şu an dışarıdan izlenmiyor (agroengine-denetci.timer)."]
    if denetci.get("genel_durum") != "kritik":
        return []
    kritik = [k for k in (denetci.get("kontroller") or {}).values() if k.get("durum") == "kritik"]
    return ["Üst denetçi kritik durum bildirdi: "
            + (" ".join((k.get("bulgular") or [k.get("ozet") or ""])[0] for k in kritik) or "ayrıntı yok")]


def iso(metin):
    try:
        t = datetime.fromisoformat(str(metin).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


class GitHub:
    def __init__(self, token, repo):
        if repo != REPO or not token:
            raise ValueError("Invalid repository or token")
        self.base = "https://api.github.com/repos/" + repo
        self.token = token

    def request(self, method, path, payload=None):
        req = urllib.request.Request(
            self.base + path, method=method,
            data=json.dumps(payload).encode() if payload is not None else None,
            headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                     "Content-Type": "application/json", "User-Agent": "AgroEngine-health"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read(16_000_000) or b"null")

    def runs(self):
        data = self.request("GET", f"/actions/workflows/{WORKFLOW}/runs?branch=main&status=completed&per_page=10")
        return data.get("workflow_runs", [])

    def okuma_isleri(self, runs):
        """Her çalışmanın işleri ve süreleri (dakika)."""
        out = []
        for r in runs:
            isler = self.request("GET", f"/actions/runs/{int(r['id'])}/jobs?per_page=30").get("jobs", [])
            out.append([{"name": i["name"], "conclusion": i.get("conclusion"),
                         "dakika": hours_since(i["started_at"], datetime.fromisoformat(i["completed_at"].replace("Z", "+00:00"))) * 60
                         if i.get("started_at") and i.get("completed_at") else 0} for i in isler])
        return out

    def data_commit_time(self):
        try:
            commit = self.request("GET", "/commits/data")
        except urllib.error.HTTPError:
            return None
        return commit["commit"]["committer"]["date"]

    def yayin_etiketleri(self):
        return [r.get("tag_name") for r in self.request("GET", "/releases?per_page=100")]

    def archive_json(self, path):
        """data dalındaki JSON dosyası; yoksa None.

        İçerik API'si 1 MB'tan büyük dosyada `content` alanını boş döndürür (encoding "none"); bu durumda aynı
        dosya git blob API'sinden (100 MB'a kadar, base64) okunur. server-status.json 13 Aralık 2026'da 1,5 MB'a
        büyüdü ve sağlık denetimi boş metni JSON diye çözmeye çalışırken çöküyordu.
        """
        try:
            data = self.request("GET", f"/contents/{path}?ref=data")
        except urllib.error.HTTPError:
            return None
        content = data.get("content") or ""
        if not content.strip() or data.get("encoding") == "none":
            data = self.request("GET", f"/git/blobs/{data['sha']}")
            content = data.get("content") or ""
        return json.loads(base64.b64decode(content))

    def queue_report(self):
        """data dalındaki bekleyen analiz özeti; yoksa None (kuyruk henüz kurulmadı)."""
        return self.archive_json("archive/analysis-queue.json")

    def server_status(self):
        """Sunucunun son paketi (data: archive/server-status.json); yoksa None (eşitleme henüz kurulmadı)."""
        return self.archive_json("archive/server-status.json")

    def ensure_label(self):
        try:
            self.request("GET", "/labels/" + LABEL)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.request("POST", "/labels", {"name": LABEL, "color": "d93f0b", "description": "Kesintisiz çalışma uyarısı"})

    def open_issue(self):
        rows = self.request("GET", f"/issues?state=open&labels={LABEL}&per_page=10")
        return next((i for i in rows if "pull_request" not in i and i["title"] == TITLE), None)


def iz(problems):
    """Sorun listesinin izi: sayılar dışarıda bırakılır ("13 saattir" → "14 saattir" yeni sorun değildir)."""
    return hashlib.sha256("\n".join(sorted(re.sub(r"\d+(?:[.,]\d+)*", "#", p) for p in problems)).encode()).hexdigest()[:16]


def report(api, problems, now, run_url):
    """Tek issue: sorun varsa aç, listesi değişince yorum yaz, aynıysa yalnız metni tazele, yoksa kapat."""
    issue = api.open_issue()
    if problems:
        damga = f"<!-- sorun-izi: {iz(problems)} -->"
        body = ("**Kesintisiz çalışma denetimi.** Aşağıdaki sorunlar bulundu:\n\n" + "\n".join(f"- {p}" for p in problems)
                + f"\n\nDenetim: {now.isoformat(timespec='minutes')} · {run_url}\n\nSorun giderilince bu issue kendiliğinden kapanır.\n{damga}")
        if issue:
            degisti = damga not in (issue.get("body") or "")
            api.request("PATCH", f"/issues/{issue['number']}", {"body": body})
            if not degisti:
                return "updated"
            api.request("POST", f"/issues/{issue['number']}/comments", {"body": body})
            return "commented"
        api.ensure_label()
        api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})
        return "opened"
    if issue:
        api.request("POST", f"/issues/{issue['number']}/comments", {"body": f"Denetim temiz ({now.isoformat(timespec='minutes')}). Kapatılıyor."})
        api.request("PATCH", f"/issues/{issue['number']}", {"state": "closed"})
        return "closed"
    return "healthy"


def main():
    api = GitHub(os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY"))
    now = datetime.now(timezone.utc)
    runs = api.runs()
    problems = evaluate(runs, api.data_commit_time(), now)
    problems += okuma_problems(api.okuma_isleri(runs))
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from app.analysis_queue import problems as queue_problems
    problems += queue_problems(api.queue_report() or {})
    problems += server_problems(api.server_status(), now)
    problems += yedek_problems(api.yayin_etiketleri(), now)
    run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{REPO}/actions/runs/{os.environ.get('GITHUB_RUN_ID')}"
    action = report(api, problems, now, run_url)
    print(json.dumps({"problems": problems, "action": action}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
