"""Editör örneklem denetimi (bilimsel doğruluk ölçümü).

Her ISO haftası hazineden tabakalı rastgele 20 kayıt seçilir: çapraz doğrulanmış değerler, PDF'ten doğrulanan
göstergeler, maliyet adayları, bilimsel künyeler ve Türkiye–dünya karşılaştırmaları. Editöre bir GitHub issue'su
açılır; her kayıt için iddia, kaynak bağlantısı ve iki kutu (Doğru / Yanlış) vardır. Editör kutuları işaretleyip
issue'yu kapatınca kararlar `audit_results` tablosuna yazılır. Doğruluk = doğru / (doğru + yanlış); yalnızca
editörün karar verdiği kayıtlar sayılır, boş bırakılan ya da iki kutusu işaretli kayıt "yanıtsız"dır.

Seçim haftaya bağlı ve belirlenimcidir (aynı hafta aynı örnek). Yapay zekâ kullanılmaz; issue'ya yazılır, siteye değil.

Kullanım (GitHub, server-sync; GITHUB_TOKEN issues:write):
  python -m app.sample_audit sync --archive memory-data/archive/research.duckdb
"""
import argparse
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LABEL = "ornekleme-denetimi"
FORMAT = "<!-- audit-format: 2 -->"  # biçim değişince açık ve işaretlenmemiş haftalık issue yeniden yazılır
TABLE_TR = {"cross_verifications": "Çapraz doğrulanmış değer", "indicator_verifications": "PDF'ten doğrulanan gösterge",
            "cost_observations": "Maliyet adayı", "knowledge_entries": "Bilimsel künye", "comparisons": "Türkiye–dünya karşılaştırması"}
CHECK_TR = {"cross_verifications": "Bu değer, adı geçen en az iki kaynakta aynı dönem ve birimle yazıyor mu?",
            "indicator_verifications": "PDF'te bu değer bu dönem ve birimle yazıyor mu?",
            "cost_observations": "Belgede bu değer bu birim ve dönemle yazıyor mu? Ürün ve kalem doğru mu?",
            "knowledge_entries": "Makale bu başlıkla bu adreste yayımlanmış mı ve tarımla ilgili mi?",
            "comparisons": "Türkiye ve dünya değerleri kaynaklarda bu dönem ve birimle yazıyor mu, karşılaştırma doğru mu?"}
ITEM_TR = {"total_cost": "toplam maliyet", "operating_cost": "işletme gideri", "fertilizer": "gübre", "fuel": "yakıt", "seed": "tohum",
           "irrigation": "sulama", "labor": "işçilik", "energy": "enerji", "feed": "yem", "yield": "verim", "price": "fiyat",
           "net_return": "net getiri", "support": "destek", "parity": "parite", "composite_cost": "bileşik gider"}


def tr(code):
    """Ürün, kalem ve ölçü kodlarının Türkçe adı (bilinmiyorsa kod)."""
    from app.comparison.gaps import PRODUCT_TR
    metrics = _metric_names()
    return PRODUCT_TR.get(code) or ITEM_TR.get(code) or metrics.get(code) or code


_METRICS = {}


def _metric_names():
    if not _METRICS:
        path = Path(__file__).resolve().parents[1] / "config/indicators.json"
        try:
            for m in json.loads(path.read_text(encoding="utf-8")).get("indicators", []):
                if m.get("id") and m.get("label"):
                    _METRICS[m["id"]] = m["label"]
        except (OSError, ValueError):
            pass
    return _METRICS
SIZE = 20
DDL = ("CREATE TABLE IF NOT EXISTS audit_results (issue INTEGER, week VARCHAR, item_key VARCHAR, source_table VARCHAR, "
       "verdict VARCHAR, recorded_at TIMESTAMP, PRIMARY KEY (issue, item_key))")
KEY = re.compile(r"<!-- audit-key: (\S+) table: (\S+) -->")


def week_of(now=None):
    y, w, _ = (now or datetime.now(timezone.utc)).isocalendar()
    return f"{y}-W{w:02d}"


def pool(db):
    """Denetlenebilir kayıtlar: {tablo: [(anahtar, iddia, kaynaklar)]}."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    out = {}
    if "cross_verifications" in names:
        out["cross_verifications"] = [(k, f"{tr(s)}, {tr(m).lower()}, {r}, {p}: {v} {u} ({len(json.loads(pubs))} yayıncıda uyuşuyor)", json.loads(src))
                                      for k, m, s, r, p, v, u, pubs, src in db.execute(
                                          "SELECT key, metric, subject, region, period, value, unit, publishers, sources "
                                          "FROM cross_verifications WHERE status = 'doğrulandı'").fetchall()]
    if "indicator_verifications" in names:
        out["indicator_verifications"] = [(f"{src}|{m}|{s}|{r}|{p}|{v}", f"{tr(s)}, {tr(m).lower()}, {r}, {p}: {v} (PDF'teki yeri: {rec})", [src])
                                          for src, m, s, r, p, v, rec in db.execute(
                                              "SELECT source, metric, subject, region, period, value, source_record "
                                              "FROM indicator_verifications WHERE status = 'doğrulandı'").fetchall()]
    if "cost_observations" in names:
        out["cost_observations"] = [(f"{src}|{prod}|{lab}|{p}|{u}", f"{tr(prod)}, {tr(item)}, {reg}, {p}: {v} {u} (belgedeki satır: \"{lab[:80]}\"; yeri: {rec})", [src])
                                    for src, prod, item, reg, lab, p, v, u, rec in db.execute(
                                        "SELECT DISTINCT source, product, item, region, label, period, value, unit, record "
                                        "FROM cost_observations").fetchall()]
    if "knowledge_entries" in names:
        out["knowledge_entries"] = [(f"research|{k}", f"Makale (özgün başlığıyla): «{json.loads(pl).get('title') or k}»", json.loads(src))
                                    for k, pl, src in db.execute(
                                        "SELECT key, payload, sources FROM (SELECT *, row_number() OVER (PARTITION BY kind, key "
                                        "ORDER BY recorded DESC, digest) rn FROM knowledge_entries WHERE kind = 'research') WHERE rn = 1").fetchall()]
    if "comparisons" in names:
        out["comparisons"] = [(f"{i}|{d}", f"{t}", json.loads(ev)[:3])
                              for i, d, t, ev in db.execute(
                                  "SELECT id, digest, title, evidence FROM (SELECT *, row_number() OVER (PARTITION BY id "
                                  "ORDER BY recorded_at DESC, digest) rn FROM comparisons) WHERE rn = 1 AND status <> 'superseded' "
                                  "AND type = 'indicator_behind'").fetchall()]
    return {t: rows for t, rows in out.items() if rows}


def select(pools, week, size=SIZE):
    """Tabakalı, haftaya bağlı belirlenimci örnek: her tablodan eşit pay, kalan yer sırayla doldurulur."""
    def order(rows):
        return sorted(rows, key=lambda r: hashlib.sha256(f"{week}|{r[0]}".encode()).hexdigest())
    ordered = {t: order(rows) for t, rows in sorted(pools.items())}
    picked, i = [], 0
    while len(picked) < size and any(i < len(rows) for rows in ordered.values()):
        for t, rows in ordered.items():
            if i < len(rows) and len(picked) < size:
                picked.append((t, *rows[i]))
        i += 1
    return picked


def render(week, items):
    lines = [FORMAT, f"Haftalık örneklem denetimi ({week}). Her kaydı kaynağına bakarak denetle ve **bir** kutuyu işaretle; "
             "yanlışsa altına kısa not yaz. Bitince sayfanın altındaki \"Close issue\" düğmesiyle kapat; kararlar hazineye yazılır ve doğruluk oranı hedef "
             "takibinde görünür (hedef ≥ %98). Boş ya da iki kutusu işaretli kayıt sayılmaz.", ""]
    for n, (table, key, claim, sources) in enumerate(items, 1):
        lines += [f"### {n}. {TABLE_TR.get(table, table)}", claim, f"**Neye bakılacak:** {CHECK_TR.get(table, 'Kaynakta bu bilgi yazıyor mu?')}",
                  "Kaynak: " + (" , ".join(sources[:3]) or "—"),
                  f"<!-- audit-key: {key.replace(' ', '%20')} table: {table} -->", "- [ ] Doğru", "- [ ] Yanlış", ""]
    lines.append("Yayın yok; bu sayfa yalnızca denetim içindir.")
    return "\n".join(lines)


def parse(body):
    """[(anahtar, tablo, karar)]; karar 'doğru' | 'yanlış' | 'yanıtsız'."""
    out = []
    blocks = KEY.split(body or "")
    # split: [önce, anahtar1, tablo1, sonrası1, anahtar2, ...]
    for k in range(1, len(blocks) - 1, 3):
        key, table, rest = blocks[k], blocks[k + 1], blocks[k + 2]
        ok = bool(re.search(r"- \[[xX]\] Doğru", rest))
        bad = bool(re.search(r"- \[[xX]\] Yanlış", rest))
        out.append((key.replace("%20", " "), table, "doğru" if ok and not bad else "yanlış" if bad and not ok else "yanıtsız"))
    return out


class Issues:
    def __init__(self, token, repo):
        self.base, self.token = f"https://api.github.com/repos/{repo}", token

    def request(self, method, path, payload=None):
        req = urllib.request.Request(self.base + path, method=method,
                                     data=json.dumps(payload).encode() if payload is not None else None,
                                     headers={"Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
                                              "User-Agent": "AgroEngine-audit"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read(8_000_000) or b"null")

    def audits(self, state):
        return [i for i in self.request("GET", f"/issues?state={state}&labels={LABEL}&per_page=50") if "pull_request" not in i]

    def ensure_label(self):
        try:
            self.request("GET", "/labels/" + LABEL)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.request("POST", "/labels", {"name": LABEL, "color": "0e8a16", "description": "Editör örneklem denetimi"})

    def create(self, title, body):
        return self.request("POST", "/issues", {"title": title, "body": body, "labels": [LABEL]})

    def update(self, number, body):
        return self.request("PATCH", f"/issues/{number}", {"body": body})


def sync(api, archive, now=None):
    import duckdb
    week = week_of(now)
    title = f"Örneklem denetimi: {week}"
    report = {"week": week, "created": None, "recorded": 0}
    with duckdb.connect(str(archive)) as db:
        db.execute(DDL)
        # Kapanan denetimler: kararlar hazineye (bir kez)
        done = {r[0] for r in db.execute("SELECT DISTINCT issue FROM audit_results").fetchall()}
        for issue in api.audits("closed"):
            if issue["number"] in done:
                continue
            wk = issue["title"].split(":")[-1].strip()
            stamp = datetime.now(timezone.utc).replace(tzinfo=None)
            for key, table, verdict in parse(issue.get("body")):
                db.execute("INSERT OR IGNORE INTO audit_results VALUES (?,?,?,?,?,?)", [issue["number"], wk, key, table, verdict, stamp])
                report["recorded"] += 1
        # Bu haftanın denetimi eski biçimdeyse ve henüz hiçbir kutu işaretlenmemişse yeni biçimle yeniden yazılır
        current = next((i for i in api.audits("open") if i["title"] == title), None)
        if current and FORMAT not in (current.get("body") or "") and not re.search(r"- \[[xX]\]", current.get("body") or ""):
            items = select(pool(db), week)
            if items:
                api.update(current["number"], render(week, items))
                report["refreshed"] = current["number"]
        # Bu haftanın denetimi yoksa açılır
        if not any(i["title"] == title for i in api.audits("all")):
            items = select(pool(db), week)
            if items:
                api.ensure_label()
                report["created"] = api.create(title, render(week, items))["number"]
    print("SAMPLE_AUDIT " + json.dumps(report, ensure_ascii=False))
    return report


def accuracy(db):
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if "audit_results" not in names:
        return None, 0
    ok, bad = db.execute("SELECT count(*) FILTER (WHERE verdict = 'doğru'), count(*) FILTER (WHERE verdict = 'yanlış') "
                         "FROM audit_results").fetchone()
    return (round(100 * ok / (ok + bad), 1) if ok + bad else None), ok + bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync")
    s.add_argument("--archive", required=True)
    a = ap.parse_args()
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not token or not repo or not Path(a.archive).exists():
        print("SAMPLE_AUDIT anahtar ya da hazine yok; atlandı")
        return
    sync(Issues(token, repo), a.archive)


if __name__ == "__main__":
    main()
