"""main/data koruma uyarısı (ikinci savunma hattı).

Depo herkese açıktır ve GitHub ruleset'leri bu depoda açılabilir: `data` için ruleset 16 Aralık 2026'dan beri
etkindir. Main koruma kural kümesi etkin ("Protect main", ruleset 29840283, 17 Aralık 2026 19.06 UTC). Doğrudan
push, force push ve dal silme engellenmiştir. Zorunlu CI durum kontrolleri henüz etkin olmadığından B02
tamamlanmamıştır: kontrolleri geçmemiş bir PR'ın birleştirilmesini şu an yalnız bu betik (olaydan sonra) görür.
Eski "ücretsiz planda ruleset açılamaz" varsayımı geçersizdir (güvenilirlik denetimi B02, 17 Aralık 2026).
Ruleset asıl engeldir; bu betik engellemez, olaydan sonra uyarır ve ruleset devre dışı kalırsa ya da atlanırsa
iz bırakır:
  - main'e PR dışı doğrudan yükleme
  - Zorunlu kontrolleri (lint, tests, intake, gate) başarısız, eksik ya da bitmemiş bir PR'ın birleştirilmesi
  - main ya da data dalına force push
  - main ya da data dalının silinmesi
Aynı adlı kontroller (B11): her ad, ait olduğu iş akışı koşusuna göre ayrı değerlendirilir. Aynı koşunun yeniden
denemelerinde en son deneme geçerlidir; bir adın geçmesi için o adı taşıyan BÜTÜN koşuların son denemesi başarılı
olmalıdır. Başka bir iş akışındaki aynı adlı başarılı kontrol, başarısız olanı örtemez.
Her uyarı türü için tek açık issue tutulur; yeni olay o issue'ya yorum olarak eklenir.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

REPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
LABEL = "koruma-uyarisi"
REQUIRED = ("lint", "tests", "intake", "gate")
PROTECTED = ("main", "data")
TITLES = {
    "direct_push": "Koruma uyarısı: main'e PR dışı değişiklik",
    "failed_checks": "Koruma uyarısı: kontrolleri geçmemiş PR birleştirildi",
    "force_push": "Koruma uyarısı: korunan dala force push",
    "deleted": "Koruma uyarısı: korunan dal silindi",
}


_RUN_ID = re.compile(r"/actions/runs/(\d+)")


def _run_key(run):
    """Kontrolün ait olduğu iş akışı koşusu: details_url içindeki koşu kimliği, yoksa check suite kimliği.
    Yeniden denemeler aynı koşu kimliğini taşır; farklı iş akışları ya da olaylar (push/pull_request) ayrı koşudur."""
    m = _RUN_ID.search(run.get("details_url") or run.get("html_url") or "")
    if m:
        return "run:" + m.group(1)
    suite = (run.get("check_suite") or {}).get("id")
    return f"suite:{suite}" if suite is not None else ""


def check_status(check_runs):
    """Zorunlu kontrollerin durumu; eksik olan 'missing'.

    Her (ad, koşu) grubunda en son deneme alınır. Bir ad yalnız bütün gruplarının son denemesi 'success' ise
    'success' olur; değilse ilk başarısız grubun sonucu (ya da bitmemişse durumu) döner (fail-closed)."""
    latest = {}
    for run in sorted(check_runs, key=lambda r: r.get("completed_at") or r.get("started_at") or ""):
        latest[(run["name"], _run_key(run))] = run.get("conclusion") or run.get("status")
    status = {}
    for name in REQUIRED:
        results = [v for (n, _), v in sorted(latest.items()) if n == name]
        if not results:
            status[name] = "missing"
        else:
            status[name] = next((v for v in results if v != "success"), "success")
    return status


def evaluate(event_name, event, prs=(), checks_by_sha=None):
    """Olaydan uyarı listesi üretir: [(tür, açıklama)]. Ağ erişimi yoktur, test edilebilir."""
    alerts = []
    if event_name == "delete":
        ref = event.get("ref", "")
        if event.get("ref_type") == "branch" and ref in PROTECTED:
            alerts.append(("deleted", f"`{ref}` dalı silindi. Geri yüklemek için: Branches → All → Restore."))
        return alerts
    if event_name != "push":
        return alerts
    branch = event.get("ref", "").removeprefix("refs/heads/")
    sha = (event.get("after") or "")[:7]
    if branch in PROTECTED and event.get("forced"):
        alerts.append(("force_push", f"`{branch}` dalına force push yapıldı (commit {sha}). Geçmiş yeniden yazılmış olabilir."))
    if branch != "main":
        return alerts
    merged = [p for p in prs if p.get("merged_at") and p.get("base", {}).get("ref") == "main"]
    if not merged:
        alerts.append(("direct_push", f"main'e PR olmadan değişiklik yüklendi (commit {sha}). Kural: her değişiklik PR ile gelir."))
        return alerts
    for pr in merged:
        head = pr.get("head", {}).get("sha", "")
        status = check_status((checks_by_sha or {}).get(head, []))
        bad = {k: v for k, v in status.items() if v != "success"}
        if bad:
            detail = ", ".join(f"{k}: {v}" for k, v in bad.items())
            alerts.append(("failed_checks", f"PR #{pr['number']} zorunlu kontroller geçmeden birleştirildi ({detail}). Commit {sha}."))
    return alerts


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
                     "Content-Type": "application/json", "User-Agent": "AgroEngine-main-guard"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read(8_000_000) or b"null")

    def prs_for_commit(self, sha):
        return self.request("GET", f"/commits/{sha}/pulls")

    def check_runs(self, sha):
        return self.request("GET", f"/commits/{sha}/check-runs?per_page=100")["check_runs"]

    def ensure_label(self):
        try:
            self.request("GET", "/labels/" + LABEL)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.request("POST", "/labels", {"name": LABEL, "color": "b60205", "description": "main/data koruma uyarısı"})

    def open_issues(self):
        return [i for i in self.request("GET", f"/issues?state=open&labels={LABEL}&per_page=100") if "pull_request" not in i]

    def create_issue(self, title, body):
        return self.request("POST", "/issues", {"title": title, "body": body, "labels": [LABEL]})

    def comment(self, number, body):
        return self.request("POST", f"/issues/{int(number)}/comments", {"body": body})


def report(api, alerts, run_url):
    if not alerts:
        return []
    api.ensure_label()
    existing = {i["title"]: i for i in api.open_issues()}
    done = []
    for kind, text in alerts:
        title = TITLES[kind]
        body = f"{text}\n\nİş akışı: {run_url}"
        if title in existing:
            api.comment(existing[title]["number"], body)
            done.append(existing[title]["number"])
        else:
            # Yarış koşulu: aynı anda çalışan başka bir denetim bu türün issue'sunu az önce açmış olabilir;
            # oluşturmadan hemen önce etiketle yeniden aranır.
            fresh = {i["title"]: i for i in api.open_issues()}
            if title in fresh:
                existing[title] = fresh[title]
                api.comment(fresh[title]["number"], body)
                done.append(fresh[title]["number"])
                continue
            created = api.create_issue(title, body + "\n\nİnceledikten sonra bu issue'yu kapatın.")
            existing[title] = created
            done.append(created["number"])
    return done


def main():
    event_name = os.environ["GITHUB_EVENT_NAME"]
    event = json.loads(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8").read())
    api = GitHub(os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY"))
    prs, checks = [], {}
    if event_name == "push" and event.get("ref") == "refs/heads/main" and event.get("after"):
        prs = api.prs_for_commit(event["after"])
        for pr in prs:
            head = pr.get("head", {}).get("sha")
            if head:
                checks[head] = api.check_runs(head)
    alerts = evaluate(event_name, event, prs, checks)
    run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY')}/actions/runs/{os.environ.get('GITHUB_RUN_ID')}"
    issues = report(api, alerts, run_url)
    print(json.dumps({"alerts": [k for k, _ in alerts], "issues": issues}, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
