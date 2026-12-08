"""İlk parti (10 grup) kanıt kayıtları.

Alıntı kaynaktan birebir doğrulanmadan durmaz. Güven kodla kurulur.
Açıklandı yalnız G3 veya G4. Haber en çok G1. Veri/tanım her grupta adaydır.
Kaynak yoksa cümle "Neden bilinmiyor." Ağ yalnız `reverify` komutunda; CI çağırmaz.
Tablo `cause.duckdb` içine yazılır, `research.duckdb` içine yazılmaz.

  python -m app.cause_evidence validate
  python -m app.cause_evidence reverify
  python -m app.cause_evidence build --out cause.duckdb
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from app.cause_groups import MAX_BYTES, load_ranking
from app.cause_sources import load as load_sources

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "config" / "cause_evidence.json"
_SPACE = re.compile(r"\s+")
LEVEL = {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}
HYP_DDL = ("CREATE TABLE IF NOT EXISTS cause_hypotheses (hyp_id VARCHAR PRIMARY KEY, group_key VARCHAR, "
           "category VARCHAR, subtype VARCHAR, confidence VARCHAR, status VARCHAR, digest VARCHAR)")
EV_DDL = ("CREATE TABLE IF NOT EXISTS cause_evidence (evidence_id VARCHAR, hyp_id VARCHAR, source_url VARCHAR, "
          "source_id VARCHAR, publisher VARCHAR, origin_id VARCHAR, doc_date VARCHAR, retrieved_at VARCHAR, "
          "locator VARCHAR, quote VARCHAR, quote_sha256 VARCHAR, match_json JSON, stance VARCHAR, "
          "verification VARCHAR, PRIMARY KEY (evidence_id, hyp_id))")


def load(path=None):
    return json.loads(Path(path or DEFAULT).read_text(encoding="utf-8"))


def normalize(text):
    return _SPACE.sub(" ", str(text or "")).strip()


def _in_quote(needle, quote):
    return needle.casefold() in quote.casefold()


def match_quote(quote, group):
    year = "tam" if group["year"] in quote else "yok"
    product = "tam" if any(_in_quote(token, quote) for token in group["tokens"]) else "yok"
    metric = "tam" if any(_in_quote(token, quote) for token in group["metric_tokens"]) else "yok"
    region = "kismi" if _in_quote("türkiye", quote) or _in_quote("turkiye", quote) else "yok"
    return {"yil": year, "urun": product, "bolge": region, "olcu": metric}


def _supports(quote, group, stance):
    got = match_quote(quote, group)
    return stance == "destekler" and got["urun"] == "tam" and got["olcu"] == "tam"


def _level_for(rows, group):
    """Aynı adresteki alıntılar birlikte okunur. Bölge tam eşleşmeden G3 yazılmaz."""
    if not rows:
        return "G0", False
    by_url = {}
    for row in rows:
        by_url.setdefault(row["source_url"], []).append(row)
    best, destek = "G0", False
    strong_origins = set()
    for url, bunch in by_url.items():
        if any(row.get("news") for row in bunch):
            candidate = "G1"
        else:
            year_tam = any(group["year"] in row["quote"] for row in bunch)
            product_tam = any(match_quote(row["quote"], group)["urun"] == "tam" for row in bunch)
            metric_tam = any(match_quote(row["quote"], group)["olcu"] == "tam" for row in bunch)
            region_tam = any(match_quote(row["quote"], group)["bolge"] == "tam" for row in bunch)
            destek_here = any(_supports(row["quote"], group, row["stance"]) for row in bunch)
            primary = any(row.get("primary") and not row.get("news") for row in bunch)
            if primary and year_tam and product_tam and metric_tam and destek_here:
                candidate = "G2"
                if region_tam:
                    strong_origins.add(bunch[0]["origin_id"])
            else:
                candidate = "G1"
            destek = destek or destek_here
        if LEVEL[candidate] > LEVEL[best]:
            best = candidate
    if len(strong_origins) >= 2 and best == "G2":
        best = "G3"
    return best, destek


def problems(data):
    out = []
    if not isinstance(data, dict) or data.get("publish_enabled") is not False:
        return ["publish_enabled kapalı kalır"]
    sources = {row["id"]: row for row in load_sources()["sources"]}
    ranking = {row["group_key"] for row in load_ranking()}
    evidence = data.get("evidence") or []
    by_id = {}
    for ev in evidence:
        if ev.get("id") in by_id:
            out.append(f"çift kanıt {ev.get('id')}")
        by_id[ev.get("id")] = ev
        url = ev.get("source_url") or ""
        if not str(url).startswith("https://") or "token=" in url or "password=" in url:
            out.append(f"{ev.get('id')}: adres https")
        quote = ev.get("quote") or ""
        if not quote or len(quote) > 400:
            out.append(f"{ev.get('id')}: alıntı 1–400 karakter")
        if not re.fullmatch(r"20\d\d-\d\d-\d\d", str(ev.get("retrieved_at") or "")):
            out.append(f"{ev.get('id')}: erişim tarihi")
        src = sources.get(ev.get("source_id"))
        if src is None or src.get("url") != url:
            out.append(f"{ev.get('id')}: katalog adresi")
        if ev.get("news") and ev.get("primary"):
            out.append(f"{ev.get('id')}: haber birincil sayılmaz")
        if ev.get("stance") not in {"destekler", "çürütür", "bağlam"}:
            out.append(f"{ev.get('id')}: duruş")
    batch = data.get("batch") or []
    if len(batch) != 10:
        out.append("ilk parti 10 grup")
    keys = [row.get("group_key") for row in batch]
    if len(keys) != len(set(keys)):
        out.append("grup anahtarı tekil")
    for row in batch:
        if row.get("group_key") not in ranking:
            out.append(f"sıralamada yok: {row.get('group_key')}")
    linked = {row.get("group_key") for row in data.get("links") or [] if row.get("category") == "veri_tanim"}
    if set(keys) - linked:
        out.append("veri/tanım adayı eksik")
    for link in data.get("links") or []:
        for eid in link.get("evidence_ids") or []:
            if eid not in by_id:
                out.append(f"{link.get('id')}: kanıt yok {eid}")
    return out


def evaluate(data):
    if problems(data):
        raise ValueError("\n".join(problems(data)))
    by_id = {ev["id"]: ev for ev in data["evidence"]}
    groups = []
    hypotheses = []
    evidence_rows = []
    for group in data["batch"]:
        links = [row for row in data["links"] if row["group_key"] == group["group_key"]]
        hyps = []
        best = "G0"
        any_destek = False
        for link in links:
            rows = [by_id[eid] for eid in link.get("evidence_ids") or []]
            level, destek = _level_for(rows, group)
            any_destek = any_destek or (destek and level in {"G1", "G2", "G3", "G4"})
            if LEVEL[level] > LEVEL[best]:
                best = level
            if not rows and link["category"] == "veri_tanim":
                level = "G0"
            hyps.append({"id": link["id"], "group_key": group["group_key"], "category": link["category"],
                         "subtype": link["subtype"], "confidence": level, "rows": rows, "destek": destek})
            for ev in rows:
                evidence_rows.append((link["id"], ev, match_quote(ev["quote"], group)))
        explained = best in {"G3", "G4"}
        if explained:
            durum = "açıklandı"
        elif any_destek:
            durum = "aday"
        else:
            durum = "neden bilinmiyor"
        quote = ""
        publisher = locator = retrieved = ""
        for hyp in hyps:
            for ev in hyp["rows"]:
                if _supports(ev["quote"], group, ev["stance"]) or not quote:
                    quote, publisher, locator, retrieved = ev["quote"], ev["publisher"], ev["locator"], ev["retrieved_at"]
                    if _supports(ev["quote"], group, ev["stance"]):
                        break
        if durum == "neden bilinmiyor":
            sentence = "Neden bilinmiyor."
        else:
            tail = "Açıklandı." if explained else "Açıklandı sayılmaz."
            ongoru = ""
            for hyp in hyps:
                for ev in hyp["rows"]:
                    if ev.get("ongoru") and _supports(ev["quote"], group, ev["stance"]):
                        ongoru = "Öngörü, gerçekleşen ölçüm değil. "
            sentence = (f"{ongoru}Aday neden kaynaktan. Kaynak: {publisher}, {locator}: «{quote}» "
                        f"(erişim {retrieved}). Güven: {best}. {tail}")
        for hyp in hyps:
            digest = "Veri/tanım değişikliği aday. Kanıt gerekli." if hyp["category"] == "veri_tanim" and not hyp["rows"] else sentence
            hypotheses.append({**{k: hyp[k] for k in ("id", "group_key", "category", "subtype", "confidence")},
                              "status": "aday" if hyp["category"] == "veri_tanim" or durum == "aday" else durum,
                              "digest": digest})
        groups.append({"group_key": group["group_key"], "confidence": best, "durum": durum, "sentence": sentence})
    return {"groups": groups, "hypotheses": hypotheses, "evidence_rows": evidence_rows}


def reverify(data, fetch):
    """Ulaşılmayan adres kaydı düşürmez. Ulaşılıp alıntı yoksa reddedildi."""
    cache = {}
    out = []
    for ev in data["evidence"]:
        url = ev["source_url"]
        if url not in cache:
            try:
                cache[url] = ("ok", fetch(url))
            except Exception as exc:  # noqa: BLE001 — erişilemezlik CI'yı düşürmez
                cache[url] = ("erişilemedi", type(exc).__name__)
        state, payload = cache[url]
        if state == "metin":
            verification = "metin çıkarılamadı"
        elif state != "ok":
            verification = "erişilemedi"
        elif normalize(ev["quote"]) in normalize(payload):
            verification = "doğrulandı"
        else:
            verification = "reddedildi"
        out.append({"id": ev["id"], "verification": verification})
    return out


def write_evidence(path, data):
    path = Path(path)
    if path.name == "research.duckdb":
        raise ValueError("kanıt research.duckdb içine yazılmaz")
    evaluated = evaluate(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    import duckdb
    with duckdb.connect(str(path)) as db:
        db.execute(HYP_DDL)
        db.execute(EV_DDL)
        db.execute("DELETE FROM cause_evidence")
        db.execute("DELETE FROM cause_hypotheses")
        db.executemany(
            "INSERT INTO cause_hypotheses VALUES (?,?,?,?,?,?,?)",
            [(h["id"], h["group_key"], h["category"], h["subtype"], h["confidence"], h["status"], h["digest"])
             for h in evaluated["hypotheses"]])
        db.executemany(
            "INSERT INTO cause_evidence VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [(ev["id"], hyp_id, ev["source_url"], ev["source_id"], ev["publisher"], ev["origin_id"],
              ev.get("doc_date") or "", ev["retrieved_at"], ev["locator"], ev["quote"],
              hashlib.sha256(ev["quote"].encode("utf-8")).hexdigest(), json.dumps(match, ensure_ascii=False),
              ev["stance"], "kaynakta doğrulandı")
             for hyp_id, ev, match in evaluated["evidence_rows"]])
    if path.stat().st_size > MAX_BYTES:
        raise RuntimeError("cause.duckdb 5 MB sınırını aştı")
    return evaluated


def main(argv=None):
    parser = argparse.ArgumentParser(description="Neden kanıtı (alıntı birebir, yayın yok)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("reverify")
    build = sub.add_parser("build")
    build.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    data = load()
    msgs = problems(data)
    if msgs:
        print("\n".join(msgs))
        return 2
    if args.cmd == "validate":
        done = evaluate(data)
        print(f"grup {len(done['groups'])}")
        return 0
    if args.cmd == "build":
        write_evidence(args.out, data)
        print("yazıldı")
        return 0
    from app import tls
    import urllib.request

    def fetch(url):
        req = urllib.request.Request(url, headers={"User-Agent": "AgroEngineResearch"})
        with tls.urlopen(req, timeout=30) as resp:
            raw = resp.read(2_000_000)
        return raw.decode("utf-8", errors="replace")

    for row in reverify(data, fetch):
        print(f"{row['id']}\t{row['verification']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
