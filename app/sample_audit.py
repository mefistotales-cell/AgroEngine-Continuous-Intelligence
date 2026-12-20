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
from app.consistency import open_archive_db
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
FORMAT = "<!-- audit-format: 3 -->"  # biçim değişince açık ve işaretlenmemiş haftalık issue yeniden yazılır
TABLE_TR = {"cross_verifications": "Çapraz doğrulanmış değer", "indicator_verifications": "PDF'ten doğrulanan gösterge",
            "cost_observations": "Maliyet adayı", "knowledge_entries": "Bilimsel künye", "comparisons": "Türkiye–dünya karşılaştırması"}
CHECK_TR = {"cross_verifications": "Bu değer, adı geçen en az iki kaynakta aynı dönem ve birimle yazıyor mu?",
            "indicator_verifications": "PDF'te bu değer bu dönem ve birimle yazıyor mu?",
            "cost_observations": "Belgede bu değer bu birim ve dönemle yazıyor mu? Ürün ve kalem doğru mu?",
            "knowledge_entries": "Makale bu başlıkla bu adreste yayımlanmış mı ve tarımla ilgili mi?",
            "comparisons": "Türkiye ve dünya değerleri kaynaklarda bu dönem ve birimle yazıyor mu, karşılaştırma doğru mu?"}
ITEM_TR = {"total_cost": "toplam maliyet", "operating_cost": "işletme gideri", "fertilizer": "gübre", "fuel": "yakıt", "seed": "tohum",
           "irrigation": "sulama", "labor": "işçilik", "energy": "enerji", "feed": "yem", "yield": "verim", "price": "fiyat",
           "net_return": "net getiri", "support": "destek", "parity": "parite", "composite_cost": "bileşik gider", "daily_account": "günlük hesap satırı"}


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


NUMERIC = ("comparisons", "cost_observations", "cross_verifications", "indicator_verifications")
BIBLIO = ("knowledge_entries",)
MAX_BIBLIO_SHARE = 0.4  # künye en çok %40; sayısal (karşılaştırma, birim, yıl) en az %60
GAP_ID = re.compile(r"^[0-9a-f]{16}$")
FAO_AREAS = {223: "Türkiye", 203: "İspanya", 106: "İtalya", 84: "Yunanistan", 68: "Fransa", 231: "ABD", 59: "Mısır"}
PUBLISHERS = {"fao.org": ("FAOSTAT", None), "tuik.gov.tr": ("TÜİK", "Türkiye"), "tarimorman.gov.tr": ("Tarım ve Orman Bakanlığı", "Türkiye"),
              "europa.eu": ("Eurostat / AB", "AB"), "usda.gov": ("USDA", "ABD"), "ulusalsutkonseyi.org.tr": ("Ulusal Süt Konseyi", "Türkiye"),
              "tzob.org.tr": ("TZOB", "Türkiye")}


def _item(table, key, claim, sources, gap=None, warnings=None, **extra):
    return {"table": table, "key": key, "claim": claim, "sources": [s for s in sources if isinstance(s, str)],
            "gap": gap, "warnings": list(warnings or []), **extra}


def source_label(url, period_hint=None):
    """Kaynak etiketi: yayıncı – ülke yıl (ör. 'FAOSTAT – Türkiye 2023'). Kapsam okunamazsa yalnızca yayıncı."""
    from urllib.parse import parse_qs, unquote, urlsplit
    from app.cross_verify import publisher
    pub = publisher(url) or ""
    name, country = PUBLISHERS.get(pub, (pub or "kaynak", None))
    if pub == "fao.org":
        frag = urlsplit(url).fragment
        q = parse_qs(frag.split("?", 1)[1]) if "?" in frag else parse_qs(urlsplit(url).query)
        area, year = (q.get("area") or [None])[0], (q.get("year") or [None])[0]
        country = FAO_AREAS.get(int(area)) if area and area.isdigit() else None
        return name, country, year
    year = period_hint
    if not year:
        m = re.search(r"(?<!\d)(20\d\d)(?!\d)", unquote(url))
        year = m.group(1) if m else None
    return name, country, year


def comparison_item(gid, digest, title, payload):
    """Karşılaştırma maddesi: kayıttaki TÜM kaynaklar etiketli; iddiadaki her ülke/yıl bir kaynakla eşleşmeli."""
    sources = list(payload.get("evidence") or [])
    for c in payload.get("comparisons") or []:
        sources += c.get("sources") or []
    hints = {}
    for c in payload.get("turkey_corroboration") or []:
        if c.get("source"):
            sources.append(c["source"])
            hints[c["source"]] = str(c.get("period") or "")
    sources = list(dict.fromkeys(sources))
    labelled, covered = [], set()
    for u in sources:
        name, country, year = source_label(u, hints.get(u))
        labelled.append({"url": u, "label": " – ".join(x for x in (name, " ".join(y for y in (country, year) if y)) if x)})
        if country and year:
            covered.add((country, year[:4]))
    period = str(payload.get("period") or "")[:4]
    needed = {("Türkiye", period)} | {(c.get("region"), str(c.get("period"))[:4]) for c in payload.get("comparisons") or []
                                      if str(c.get("period"))[:4] == period and c.get("region")}
    if payload.get("comparison_world_region"):
        needed.add((payload["comparison_world_region"], period))
    missing = sorted(f"{c} {y}" for c, y in needed if (c, y) not in covered)
    warnings = [f"kaynak eksik: {', '.join(missing)}"] if missing else []
    return _item("comparisons", f"{gid}|{digest}", title, sources, gap=gid, warnings=warnings, labelled=labelled)


def pool(db):
    """Denetlenebilir kayıtlar: {tablo: [madde]}."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    out = {}
    if "cross_verifications" in names:
        out["cross_verifications"] = [_item("cross_verifications", k, f"{tr(s)}, {tr(m).lower()}, {r}, {p}: {v} {u} ({len(json.loads(pubs))} yayıncıda uyuşuyor)",
                                            json.loads(src))
                                      for k, m, s, r, p, v, u, pubs, src in db.execute(
                                          "SELECT key, metric, subject, region, period, value, unit, publishers, sources "
                                          "FROM cross_verifications WHERE status = 'doğrulandı'").fetchall()]
    if "indicator_verifications" in names:
        out["indicator_verifications"] = [_item("indicator_verifications", f"{src}|{m}|{s}|{r}|{p}|{v}",
                                                f"{tr(s)}, {tr(m).lower()}, {r}, {p}: {v} (PDF'teki yeri: {rec})", [src])
                                          for src, m, s, r, p, v, rec in db.execute(
                                              "SELECT source, metric, subject, region, period, value, source_record "
                                              "FROM indicator_verifications WHERE status = 'doğrulandı'").fetchall()]
    if "cost_observations" in names:
        out["cost_observations"] = [_item("cost_observations", f"{src}|{prod}|{lab}|{p}|{u}",
                                          f"{tr(prod)}, {tr(item)}, {reg}, {p}: {v} {u} (belgedeki satır: \"{lab[:80]}\"; yeri: {rec})", [src])
                                    for src, prod, item, reg, lab, p, v, u, rec in db.execute(
                                        "SELECT DISTINCT source, product, item, region, label, period, value, unit, record "
                                        "FROM cost_observations WHERE coalesce(status, 'aday') <> 'eski ayrıştırma'").fetchall()]
    if "knowledge_entries" in names:
        rows = []
        for k, pl, src, origin in db.execute(
                "SELECT key, payload, sources, origin FROM (SELECT *, row_number() OVER (PARTITION BY kind, key "
                "ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries WHERE kind = 'research') WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true'").fetchall():
            p = json.loads(pl)
            gap = str(k).rsplit("|", 1)[-1] if "|" in str(k) and GAP_ID.match(str(k).rsplit("|", 1)[-1]) else None
            doi = p.get("doi") or (str(k).split("|")[0][4:] if str(k).startswith("doi:") else None)
            rows.append(_item("knowledge_entries", f"research|{k}", f"Makale (özgün başlığıyla): «{p.get('title') or k}»",
                              json.loads(src), gap=gap, title=p.get("title"), doi=doi, curated=origin == "curated",
                              title_verified=p.get("title_verified")))
        out["knowledge_entries"] = rows
    if "comparisons" in names:
        out["comparisons"] = [comparison_item(i, d, t, json.loads(pl))
                              for i, d, t, pl in db.execute(
                                  "SELECT id, digest, title, payload FROM (SELECT *, row_number() OVER (PARTITION BY id "
                                  "ORDER BY recorded_at DESC, digest) rn FROM comparisons) WHERE rn = 1 AND status <> 'superseded' "
                                  "AND type = 'indicator_behind'").fetchall()]
    return {t: rows for t, rows in out.items() if rows}


def select(pools, week, size=SIZE):
    """Haftaya bağlı belirlenimci, dengeli örnek.
    - Sayısal maddeler (karşılaştırma, maliyet, doğrulanmış değer) en az %60, künye en çok %40: künye sayısı sayısal
      madde sayısının 2/3'ünü geçemez (yeterli sayısal madde yoksa örnek küçülür, oran bozulmaz).
    - Aynı eksik kaydına (gap id) bağlı iki madde aynı haftaya düşmez; aynı DOI da bir kez.
    - Sayısal tablolar arasında sırayla (tabakalı) seçilir."""
    def order(rows):
        return sorted(rows, key=lambda r: hashlib.sha256(f"{week}|{r['key']}".encode()).hexdigest())
    used_gaps, used_doi = set(), set()

    def ok(it):
        if it.get("gap") and it["gap"] in used_gaps:
            return False
        if it.get("doi") and it["doi"].lower() in used_doi:
            return False
        return True

    def take(it):
        if it.get("gap"):
            used_gaps.add(it["gap"])
        if it.get("doi"):
            used_doi.add(it["doi"].lower())

    numeric = {t: order(r) for t, r in sorted(pools.items()) if t in NUMERIC}
    biblio = [it for t in BIBLIO for it in order(pools.get(t, []))]
    num_target = size - int(size * MAX_BIBLIO_SHARE)
    picked_num, i = [], 0
    while len(picked_num) < num_target and any(i < len(r) for r in numeric.values()):
        for rows in numeric.values():
            if i < len(rows) and len(picked_num) < num_target and ok(rows[i]):
                picked_num.append(rows[i])
                take(rows[i])
        i += 1
    bib_cap = min(int(size * MAX_BIBLIO_SHARE), (len(picked_num) * 2) // 3)
    picked_bib = []
    for it in biblio:
        if len(picked_bib) >= bib_cap:
            break
        if ok(it):
            picked_bib.append(it)
            take(it)
    return picked_num + picked_bib


# ---------------------------------------------------------------- denetim öncesi kontroller (ağ; GitHub'da)
def _http(url, opener=None, method="GET", timeout=12):
    """(durum kodu, gövde). Ağ hatası: (None, hata)."""
    if opener:
        return opener(url)
    import urllib.request
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "AgroEngine-audit (+https://github.com/mefistotales-cell)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(200_000)
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception as e:
        return None, str(e).encode()[:200]


def check_links(items, opener=None, limit=80):
    """Ölü bağlantı: 404/410 dönen kaynak işaretlenir, Wayback Machine arşivi varsa eklenir. Ağ hatası 'kontrol
    edilemedi' sayılır, ölü sayılmaz. FAOSTAT sayfa parçası (#) sunucuya gitmez; ana sayfa kontrol edilir."""
    from urllib.parse import quote
    seen, checked = {}, 0
    for it in items:
        it["dead"] = {}
        for u in it["sources"]:
            base = u.split("#", 1)[0]
            if base not in seen and checked < limit:
                code, _ = _http(base, opener)
                checked += 1
                archive = None
                if code in (404, 410):
                    acode, body = _http("https://archive.org/wayback/available?url=" + quote(base, safe=""), opener)
                    try:
                        snap = json.loads(body or b"{}").get("archived_snapshots", {}).get("closest") or {}
                        archive = snap.get("url") if snap.get("available") else None
                    except ValueError:
                        archive = None
                seen[base] = (code, archive)
            code, archive = seen.get(base, (None, None))
            if code in (404, 410):
                it["dead"][u] = archive
        if it["dead"]:
            it["warnings"].append("ölü bağlantı: " + ", ".join(f"{u[-60:]} ({'arşiv: ' + a if a else 'arşiv yok'})"
                                                                 for u, a in it["dead"].items()))
    return items


def _norm_title(t):
    import unicodedata
    t = unicodedata.normalize("NFKC", str(t or "")).replace("’", "'").casefold()
    return re.sub(r"[^\w]+", " ", t).strip()


def check_titles(items, opener=None):
    """Künye başlığı: DOI varsa Crossref'teki başlıkla karşılaştırılır; elle girilen künyede PDF/Crossref doğrulama
    kaydı (title_verified) aranır. Uyuşmazlık ya da doğrulama yoksa madde uyarı alır."""
    import difflib
    from urllib.parse import quote
    for it in items:
        if it["table"] != "knowledge_entries":
            continue
        if it.get("doi"):
            code, body = _http("https://api.crossref.org/works/" + quote(it["doi"], safe="/:"), opener)
            if code == 200:
                try:
                    titles = json.loads(body).get("message", {}).get("title") or []
                except ValueError:
                    titles = []
                if titles and max(difflib.SequenceMatcher(None, _norm_title(it["title"]), _norm_title(x)).ratio() for x in titles) < 0.9:
                    it["warnings"].append(f"başlık Crossref ile uyuşmuyor: «{titles[0][:160]}»")
                elif titles:
                    it["title_check"] = "Crossref"
            continue
        if it.get("curated"):
            tv = it.get("title_verified") or {}
            if tv.get("method") in ("pdf", "crossref"):
                it["title_check"] = f"{tv['method'].upper()} ({tv.get('checked')})"
            else:
                it["warnings"].append("elle girilen künye: başlık PDF ya da Crossref'ten doğrulanmamış")
    return items


def render(week, items):
    lines = [FORMAT, f"Haftalık örneklem denetimi ({week}). Her kaydı kaynağına bakarak denetle ve **bir** kutuyu işaretle; "
             "yanlışsa altına kısa not yaz. Bitince sayfanın altındaki \"Close issue\" düğmesiyle kapat; kararlar hazineye yazılır ve doğruluk oranı hedef "
             "takibinde görünür (hedef ≥ %98). Boş ya da iki kutusu işaretli kayıt sayılmaz.", ""]
    for n, it in enumerate(items, 1):
        table = it["table"]
        lines += [f"### {n}. {TABLE_TR.get(table, table)}", it["claim"]]
        for w in it.get("warnings", []):
            lines.append(f"⚠️ **{w}**")
        lines.append(f"**Neye bakılacak:** {CHECK_TR.get(table, 'Kaynakta bu bilgi yazıyor mu?')}")
        if it.get("title_check"):
            lines.append(f"Başlık doğrulandı: {it['title_check']}")
        labelled = it.get("labelled") or [{"url": u, "label": None} for u in it["sources"]]
        lines.append("Kaynaklar:" if labelled else "Kaynak: —")
        for s in labelled:
            dead = (it.get("dead") or {})
            mark = f" — ⚠️ açılmıyor{' · arşiv: ' + dead[s['url']] if dead.get(s['url']) else ''}" if s["url"] in dead else ""
            lines.append(f"- {s['label'] + ': ' if s.get('label') else ''}{s['url']}{mark}")
        lines += [f"<!-- audit-key: {it['key'].replace(' ', '%20')} table: {table} -->", "- [ ] Doğru", "- [ ] Yanlış", ""]
    lines.append("Yayın yok; bu sayfa yalnızca denetim içindir.")
    return "\n".join(lines)


def notes(body):
    """{anahtar: editör notu}: 'Yanlış' işaretli maddenin kutularından sonra yazılan metin."""
    out = {}
    blocks = KEY.split(body or "")
    for k in range(1, len(blocks) - 1, 3):
        rest = blocks[k + 2].split("\n### ", 1)[0]
        text = re.sub(r"- \[[ xX]\] (Doğru|Yanlış)", "", rest)
        text = re.sub(r"Yayın yok; bu sayfa yalnızca denetim içindir\.", "", text).strip()
        if text:
            out[blocks[k].replace("%20", " ")] = text[:500]
    return out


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

    def upsert_corrections(self, body):
        """'Denetimde yanlış bulunan kayıtlar' issue'su: açıksa gövdesi güncellenir, yoksa açılır."""
        title, label = "Denetimde yanlış bulunan kayıtlar", "denetim-duzeltme"
        rows = [i for i in self.request("GET", f"/issues?state=open&labels={label}&per_page=10") if "pull_request" not in i]
        if rows:
            if rows[0].get("body") != body:
                self.update(rows[0]["number"], body)
            return rows[0]["number"]
        try:
            self.request("GET", "/labels/" + label)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            self.request("POST", "/labels", {"name": label, "color": "d93f0b", "description": "Denetimde yanlış bulunan kayıtlar"})
        return self.request("POST", "/issues", {"title": title, "body": body, "labels": [label]})["number"]


def prepare(items, opener=None):
    """Denetime girmeden önce: ölü bağlantı ve künye başlığı kontrolü."""
    return check_titles(check_links(items, opener), opener)


def sync(api, archive, now=None, opener=None):
    import duckdb
    week = week_of(now)
    title = f"Örneklem denetimi: {week}"
    report = {"week": week, "created": None, "recorded": 0}
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        db.execute("ALTER TABLE audit_results ADD COLUMN IF NOT EXISTS note VARCHAR")
        # Kapanan denetimler: kararlar hazineye (bir kez)
        done = {r[0] for r in db.execute("SELECT DISTINCT issue FROM audit_results").fetchall()}
        for issue in api.audits("closed"):
            if issue["number"] in done:
                continue
            wk = issue["title"].split(":")[-1].strip()
            stamp = datetime.now(timezone.utc).replace(tzinfo=None)
            note = notes(issue.get("body"))
            for key, table, verdict in parse(issue.get("body")):
                db.execute("INSERT OR IGNORE INTO audit_results (issue, week, item_key, source_table, verdict, recorded_at, note) "
                           "VALUES (?,?,?,?,?,?,?)", [issue["number"], wk, key, table, verdict, stamp, note.get(key)])
                report["recorded"] += 1
        report["applied"] = apply(db)
        wrong = wrong_items(db)
        if wrong and hasattr(api, "upsert_corrections"):
            report["corrections_issue"] = api.upsert_corrections(render_corrections(wrong))
        # Bu haftanın denetimi eski biçimdeyse ve henüz hiçbir kutu işaretlenmemişse yeni biçimle yeniden yazılır
        current = next((i for i in api.audits("open") if i["title"] == title), None)
        if current and FORMAT not in (current.get("body") or "") and not re.search(r"- \[[xX]\]", current.get("body") or ""):
            items = prepare(select(pool(db), week), opener)
            if items:
                api.update(current["number"], render(week, items))
                report["refreshed"] = current["number"]
        # Bu haftanın denetimi yoksa açılır
        if not any(i["title"] == title for i in api.audits("all")):
            items = prepare(select(pool(db), week), opener)
            if items:
                api.ensure_label()
                report["created"] = api.create(title, render(week, items))["number"]
    print("SAMPLE_AUDIT " + json.dumps(report, ensure_ascii=False))
    return report


def latest_verdicts(db):
    """Her madde için en son (en büyük issue numaralı) yanıtlı karar: {(tablo, anahtar): (karar, not, hafta)}."""
    cols = {r[0] for r in db.execute("DESCRIBE audit_results").fetchall()}
    note = "note" if "note" in cols else "NULL"
    rows = db.execute(f"SELECT source_table, item_key, verdict, {note}, week FROM (SELECT *, row_number() OVER (PARTITION BY "
                      "source_table, item_key ORDER BY issue DESC) rn FROM audit_results WHERE verdict IN ('doğru','yanlış')) "
                      "WHERE rn = 1").fetchall()
    return {(t, k): (v, n, w) for t, k, v, n, w in rows}


def apply(db):
    """Editör kararını kayda yansıtır. Maliyet adayı: 'Doğru' → onaylı (fizibilitede kullanılabilir kanıt), 'Yanlış' →
    reddedildi (adaylardan çıkar). Karşılaştırma ve künye kayıtları değiştirilmez; karar audit_results'ta kalır ve hedef
    takibi oradan okur. Künye için 'Doğru' yalnızca künyenin (başlık, adres) doğruluğudur, bulgunun onayı değildir."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    if "cost_observations" not in names or "audit_results" not in names:
        return 0
    n = 0
    for (table, key), (verdict, _, _) in latest_verdicts(db).items():
        if table != "cost_observations":
            continue
        parts = key.split("|")
        if len(parts) != 5:
            continue
        status = "onaylı" if verdict == "doğru" else "reddedildi"
        n += db.execute("UPDATE cost_observations SET status = ? WHERE source=? AND product=? AND label=? AND period=? AND unit=? "
                        "AND status <> ?", [status, *parts, status]).fetchone()[0]
    return n


def wrong_items(db):
    return sorted(((w, t, k, note) for (t, k), (v, note, w) in latest_verdicts(db).items() if v == "yanlış"), reverse=True)


def render_corrections(items):
    lines = ["Örneklem denetiminde **Yanlış** işaretlenen kayıtlar. Maliyet adayları otomatik olarak `reddedildi` yapıldı ve "
             "hesaplara girmez; diğerleri (karşılaştırma, künye, gösterge) düzeltme bekler. Düzeltince ilgili satırı işaretle.", ""]
    for week, table, key, note in items:
        lines.append(f"- [ ] **{week}** · {TABLE_TR.get(table, table)} · `{key[:120]}`" + (f" — editör notu: {note}" if note else ""))
    return "\n".join(lines)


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
