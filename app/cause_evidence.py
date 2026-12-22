"""İlk parti (10 grup) kanıt kayıtları.

Alıntı kaynaktan birebir doğrulanmadan durmaz. Güven kodla kurulur.
Açıklandı iki yolla olur: G3/G4 (iki bağımsız ölçüm ve neden alıntısı) ya da resmî kaynak (editör kararı,
22 Aralık 2026): resmî kurumun belgesi ürünü, yılı, nedeni ve etkiyi yazıyorsa. İkinci yol güveni yükseltmez;
cümle "resmî kaynakla açıklandı" der. Haber en çok G1. Veri/tanım her grupta adaydır.
Kaynak yoksa cümle "Neden bilinmiyor." Ağ yalnız `reverify` komutunda; CI çağırmaz.
Tablo `cause.duckdb` içine yazılır, `research.duckdb` içine yazılmaz.

  python -m app.cause_evidence validate
  python -m app.cause_evidence reverify
  python -m app.cause_evidence build --out cause.duckdb
"""
from app.consistency import open_archive_db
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


def _urun_gecer(group, text):
    """Ürün adı sözcük başında aranır: "appear" içindeki "pear" sayılmaz."""
    return any(re.search(r"\b" + re.escape(token.casefold()), text.casefold()) for token in group["tokens"])


def match_quote(quote, group):
    year = "tam" if group["year"] in quote else "yok"
    product = "tam" if _urun_gecer(group, quote) else "yok"
    metric = "tam" if any(_in_quote(token, quote) for token in group["metric_tokens"]) else "yok"
    region = "kismi" if _in_quote("türkiye", quote) or _in_quote("turkiye", quote) else "yok"
    return {"yil": year, "urun": product, "bolge": region, "olcu": metric}


def _supports(quote, group, stance):
    got = match_quote(quote, group)
    return stance == "destekler" and got["urun"] == "tam" and got["olcu"] == "tam"


DATASET_ORIGIN = "tuik"  # grupların ölçüldüğü veri; aynı kökenli kaynak bağımsız teyit sayılmaz
KANIT = {"K1": "bağımsız sayısal (aynı ölçü)", "K2": "olay/idari", "K3": "yeniden yayımlayan"}
# Sınıf yayımcıya değil belgeye verilir: Bakanlık bülteni TÜİK sayısını aktarıyorsa K3; il müdürlüğünün
# yerinde hasar tespiti gibi kendi ölçümünü veriyorsa o belge K1 olur ve köken (origin_id) ölçeni gösterir.
CAUSAL_ONLY = "nedensellik kanıtı var, sayısal destek yok"


def _row_numeric_match(row, group):
    """Kaynaklar birleştirilmez: yıl, ürün ve ölçü aynı alıntıda tam olmalı."""
    got = match_quote(row["quote"], group)
    return got["yil"] == "tam" and got["urun"] == "tam" and got["olcu"] == "tam" and row["stance"] == "destekler"


def assess(rows, group):
    """Katı G3 (talimat 9 Aralık 2026, madde 3, seçenek b).

    G1: haber, olay/idari kanıt (K2) ya da ölçüyle tam eşleşmeyen alıntı.
    G2: tek birincil kaynak; alıntı tek başına yıl+ürün+ölçü tam ve destekler (K1 ya da K3).
    G3: aynı ölçünün en az iki **bağımsız** sayısal kanıtı (K1): farklı köken, verinin kendi kökeni değil,
        öngörü değil, haber değil. K3 (yeniden yayımlayan) ve K2 bağımsızlık eklemez.
    Neden-sonuç: yalnız `nedensellik` işaretli, ürünü anan ve çürütmeyen alıntı. Yoksa "kanıt yetersiz".
    """
    best, destek = ("G0" if not rows else "G1"), False
    k1_origins, k2, causal = set(), [], []
    for row in rows:
        cls = row.get("kanit_sinifi")
        numeric = _row_numeric_match(row, group)
        destek = destek or _supports(row["quote"], group, row["stance"])
        if cls == "K2":
            k2.append(row["id"])
        if (row.get("nedensellik") and row["stance"] != "çürütür"
                and match_quote(row["quote"], group)["urun"] == "tam"):
            causal.append(row["id"])
        if row.get("news") or cls == "K2" or not numeric or not row.get("primary"):
            continue
        best = "G2"
        if cls == "K1" and not row.get("ongoru") and row["origin_id"] != DATASET_ORIGIN:
            k1_origins.add(row["origin_id"])
    if len(k1_origins) >= 2:
        best = "G3"
    label = CAUSAL_ONLY if causal and LEVEL[best] < LEVEL["G2"] else ""
    return {"level": best, "destek": destek, "k1": sorted(k1_origins), "k2": k2, "nedensellik": causal,
            "g3": "G3" if best == "G3" else "kanıt yetersiz", "etiket": label}


# Resmî kaynak yolu (editör kararı, 22 Aralık 2026). Yayımcı kimlikleri `config/cause_sources.json` kataloğundadır.
# Sunucunun Bakanlık belgelerinden kendisinin bulduğu alıntı (app/resmi_kanit.py) katalogda tek tek yazmaz; alan adı denetlenir.
OTOMATIK_KAYNAK, OTOMATIK_YAYIMCI = "oto-tarim-orman-bakanligi", "tarim-orman-bakanligi"
_OTOMATIK_ADRES = re.compile(r"https://(?:[a-z0-9-]+\.)*tarimorman\.gov\.tr/")
RESMI_YAYIMCI = frozenset({"resmi-gazete", "tarim-orman-bakanligi", "tepge", "tmo", "mgm", "tuik", "usda-fas", "fao"})
_OLAY = re.compile(r"\b(?:don(?:u|un|dan|lar\w*)?\b(?!['’]t)|kurakl\w*|yağış\w*|sel\b|dolu\b|frost\w*|drought\w*|dry\b|rain\w*|weather)", re.I)
_HASAR = r"hasar|zarar|damage"
_ETKI = {"düşüş": re.compile(rf"\b(?:{_HASAR}|azal|düş|gerile|kayıp|kayb|lower|depress|declin|reduc|affected|loss)", re.I),
         "artış": re.compile(r"\b(?:arttı|artış|artar|yüksel|rekor|increas|record|higher)", re.I)}
_GECEN_YIL = re.compile(r"last year['’]s|geçen yılki", re.I)


def _yil_tamam(alinti, ekler, yil):
    """Belge "geçen yılki" diyorsa yılı aynı belgenin kendi başlığı verir ("2026/27" → 2025). Yoksa yıl açıkça yazılı olmalı."""
    if _GECEN_YIL.search(alinti):
        return any(f"{int(yil) + 1}/{(int(yil) + 2) % 100:02d}" in e["quote"] for e in ekler)
    return yil in alinti or any(yil in e["quote"] for e in ekler)


def resmi_neden(rows, group, yayimci=None):
    """Nedeni resmî belgede yazan kanıtlar: [(satır, kullanılan ekler)].

    Belge resmî kurumun olacak; haber, öngörü ya da çürüten alıntı olmayacak. Olay ve etki aynı alıntıda geçecek,
    etkinin yönü grubun yönüyle aynı olacak. Ürün ve yıl alıntıda ya da **aynı belgenin** başlığında/ek listesinde
    (`ekler`) yazacak. Ekilen alan için alan sözcüğü aranır: ürün hasarı ekim kararını açıklamaz.
    """
    if yayimci is None:
        yayimci = {s["id"]: s["publisher_id"] for s in load_sources()["sources"]}
    yon, olcu, sonuc = group["group_key"].rsplit(":", 1)[-1], group["group_key"].split(":")[-3], []
    for row in rows:
        if (yayimci.get(row.get("source_id")) not in RESMI_YAYIMCI or not row.get("nedensellik") or not row.get("primary")
                or row.get("news") or row.get("ongoru") or row["stance"] != "destekler"):
            continue
        alinti, ekler = row["quote"], row.get("ekler") or []
        if not _OLAY.search(alinti) or yon not in _ETKI or not _ETKI[yon].search(alinti):
            continue
        olculu = any(_in_quote(t, alinti) for t in group["metric_tokens"])
        if not olculu and (olcu == "harvested_area" or not re.search(_HASAR, alinti, re.I)):
            continue
        urunlu = [e for e in ekler if _urun_gecer(group, e["quote"])]
        if not (_urun_gecer(group, alinti) or urunlu) or not _yil_tamam(alinti, ekler, group["year"]):
            continue
        # Cümlede yalnız işe yarayan ekler görünür: önce ürünü, sonra (hâlâ eksikse) yılı veren.
        ek = [] if _urun_gecer(group, alinti) else urunlu[:1]
        if not _yil_tamam(alinti, ek, group["year"]):
            ek = ek + [e for e in ekler if _yil_tamam(alinti, [e], group["year"])][:1]
        sonuc.append((row, ek))
    return sonuc


def resmi_cumle(kanitlar, guven):
    """Cümle yalnız belgede yazanı aktarır; payı ölçülmemiş etkiye sayı ya da kesinlik eklemez."""
    parca = []
    for row, ekler in kanitlar:
        ek = "".join(f" [{e['locator']}: «{e['quote']}»]" for e in ekler)
        parca.append(f"{row['publisher']}, {row['locator']}: «{row['quote']}»{ek} (erişim {row['retrieved_at']})")
    kac = "Resmî kaynak nedeni yazıyor" if len({r["origin_id"] for r, _ in kanitlar}) == 1 else "Ayrı resmî kaynaklar nedeni yazıyor"
    return (f"{kac}. Kaynak: {'; '.join(parca)}. Güven: {guven}. Resmî kaynakla açıklandı; "
            "değişimin ne kadarının bu nedenden geldiği ölçülmedi.")


def _level_for(rows, group):
    got = assess(rows, group)
    return got["level"], got["destek"]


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
        if ev.get("source_id") == OTOMATIK_KAYNAK:
            if not _OTOMATIK_ADRES.match(url):
                out.append(f"{ev.get('id')}: otomatik kanıt yalnız Bakanlık alan adından")
        elif src is None or src.get("url") != url:
            out.append(f"{ev.get('id')}: katalog adresi")
        if any(not 1 <= len(e.get("quote") or "") <= 200 or not e.get("locator") for e in ev.get("ekler") or []):
            out.append(f"{ev.get('id')}: ek alıntı 1–200 karakter ve yeri yazılı")
        if ev.get("news") and ev.get("primary"):
            out.append(f"{ev.get('id')}: haber birincil sayılmaz")
        if ev.get("stance") not in {"destekler", "çürütür", "bağlam"}:
            out.append(f"{ev.get('id')}: duruş")
        if ev.get("kanit_sinifi") not in KANIT:
            out.append(f"{ev.get('id')}: kanıt sınıfı K1/K2/K3")
        if not isinstance(ev.get("nedensellik"), bool):
            out.append(f"{ev.get('id')}: nedensellik evet/hayır")
    batch = data.get("batch") or []
    if not 10 <= len(batch) <= len(ranking):
        out.append("parti en az 10, en çok sıralamadaki grup sayısı kadar")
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
    yayimci = {row["id"]: row["publisher_id"] for row in load_sources()["sources"]} | {OTOMATIK_KAYNAK: OTOMATIK_YAYIMCI}
    groups = []
    hypotheses = []
    evidence_rows = []
    for group in data["batch"]:
        links = [row for row in data["links"] if row["group_key"] == group["group_key"]]
        hyps = []
        best = "G0"
        any_destek = False
        all_rows = {}
        for link in links:
            rows = [by_id[eid] for eid in link.get("evidence_ids") or []]
            all_rows.update({ev["id"]: ev for ev in rows})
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
        overall = assess(list(all_rows.values()), group)
        if LEVEL[overall["level"]] > LEVEL[best]:
            best = overall["level"]
        explained = best in {"G3", "G4"} and bool(overall["nedensellik"])
        resmi = [] if explained else resmi_neden(list(all_rows.values()), group, yayimci)
        if explained or resmi:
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
        if resmi:
            sentence = resmi_cumle(resmi, best)
        elif durum == "neden bilinmiyor":
            sentence = "Neden bilinmiyor."
        else:
            tail = "Açıklandı." if explained else "Açıklandı sayılmaz."
            if not overall["nedensellik"]:
                tail = "Neden-sonuç kanıtı yok: kanıt yetersiz."
            ongoru = ""
            for hyp in hyps:
                for ev in hyp["rows"]:
                    if ev.get("ongoru") and _supports(ev["quote"], group, ev["stance"]):
                        ongoru = "Öngörü, gerçekleşen ölçüm değil. "
            lead = "Aday neden kaynaktan." if overall["nedensellik"] else "Değişim kaynakta var."
            sentence = (f"{ongoru}{lead} Kaynak: {publisher}, {locator}: «{quote}» "
                        f"(erişim {retrieved}). Güven: {best}. {tail}")
        for hyp in hyps:
            digest = "Veri/tanım değişikliği aday. Kanıt gerekli." if hyp["category"] == "veri_tanim" and not hyp["rows"] else sentence
            hypotheses.append({**{k: hyp[k] for k in ("id", "group_key", "category", "subtype", "confidence")},
                              "status": "aday" if hyp["category"] == "veri_tanim" or durum == "aday" else durum,
                              "digest": digest})
        groups.append({"group_key": group["group_key"], "confidence": best, "durum": durum, "sentence": sentence,
                       "k1": overall["k1"], "k2": overall["k2"], "nedensellik": overall["nedensellik"],
                       "dayanak": "bağımsız ölçüm" if explained else "resmî kaynak" if resmi else "",
                       "kaynaklar": sorted({r["source_url"] for r, _ in resmi} if resmi else {r["source_url"] for r in all_rows.values()}),
                       "g3": "G3" if best in {"G3", "G4"} else "kanıt yetersiz",
                       "etiket": CAUSAL_ONLY if overall["nedensellik"] and LEVEL[best] < LEVEL["G2"] and not resmi else ""})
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
        elif all(normalize(q) in normalize(payload) for q in [ev["quote"], *(e["quote"] for e in ev.get("ekler") or [])]):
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
    with open_archive_db(str(path)) as db:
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
