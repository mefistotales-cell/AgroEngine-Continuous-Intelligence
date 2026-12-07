"""Sistem sağlığı: kesintisiz çalışmanın izlenmesi (yalnızca okur, tek bir issue açar/günceller/kapatır).

Denetlenenler:
  - Kaynak okuma iş akışının main üzerindeki son çalışmaları: üst üste başarısızlık
  - Son başarılı çalışmanın yaşı (her 4 saatte bir çalışması beklenir)
  - `data` dalındaki son araştırma hafızası kaydının yaşı
  - Bekleyen analiz kuyruğu (`data` dalı, archive/analysis-queue.json): 48 saatten uzun süredir yapay zekâ bekleyen
    ya da model çıktısı üst üste denetimden geçtiği için editör bekleyen analizler
Sorun varsa "Sistem sağlığı" issue'su açılır ya da güncellenir; sorun kalmayınca issue kapatılır.
"""
import base64
import json
import os
import sys
from pathlib import Path
import urllib.error
import urllib.request
from datetime import datetime, timezone

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
WORKFLOW = "source-intake.yml"
LABEL = "sistem-sagligi"
TITLE = "Sistem sağlığı uyarısı"
MAX_CONSECUTIVE_FAILURES = 2
MAX_SUCCESS_AGE_H = 9      # 4 saatlik zamanlama + bir kaçırma payı
MAX_DATA_AGE_H = 12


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
            return json.loads(r.read(8_000_000) or b"null")

    def runs(self):
        data = self.request("GET", f"/actions/workflows/{WORKFLOW}/runs?branch=main&status=completed&per_page=10")
        return data.get("workflow_runs", [])

    def data_commit_time(self):
        try:
            commit = self.request("GET", "/commits/data")
        except urllib.error.HTTPError:
            return None
        return commit["commit"]["committer"]["date"]

    def queue_report(self):
        """data dalındaki bekleyen analiz özeti; yoksa None (kuyruk henüz kurulmadı)."""
        try:
            data = self.request("GET", "/contents/archive/analysis-queue.json?ref=data")
        except urllib.error.HTTPError:
            return None
        return json.loads(base64.b64decode(data["content"]))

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


def report(api, problems, now, run_url):
    """Tek issue: sorun varsa aç/güncelle, yoksa kapat. Yapılan işlemi döner."""
    issue = api.open_issue()
    if problems:
        body = ("**Kesintisiz çalışma denetimi.** Aşağıdaki sorunlar bulundu:\n\n" + "\n".join(f"- {p}" for p in problems)
                + f"\n\nDenetim: {now.isoformat(timespec='minutes')} · {run_url}\n\nSorun giderilince bu issue kendiliğinden kapanır.")
        if issue:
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
    problems = evaluate(api.runs(), api.data_commit_time(), now)
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from app.analysis_queue import problems as queue_problems
    problems += queue_problems(api.queue_report() or {})
    run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{REPO}/actions/runs/{os.environ.get('GITHUB_RUN_ID')}"
    action = report(api, problems, now, run_url)
    print(json.dumps({"problems": problems, "action": action}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
