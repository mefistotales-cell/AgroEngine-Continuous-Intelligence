"""2025 zirai don (Karar 10396) için olayla uyumlu kanıt adayları (K2).

Kaynak: Resmî Gazete 14.09.2025, sayı 33017, Karar 10396; Ek-1 (65 il), Ek-2 (16 ürün).
Süzme: A1 tutarlılık sonucunda "sıçrama işaretli" → yıl 2025 → ürün Ek-2'de → il Ek-1'de.
Eşleşme il düzeyindedir; Karar ilçe listesi içermez, ilçe hiçbir zaman ilin yerine geçmez.

Kayıtlar yalnız "olayla uyumlu kanıt adayı (K2)" olur:
- bağımsız sayısal doğrulama sayılmaz (300 hedefine girmez);
- toplu onay yoktur; editöre tek tek ya da küçük gruplar hâlinde sunulur;
- neden-sonuç cümlesi kurulmaz (Karar don olayını ve destek kapsamını gösterir, ilin üretim düşüşünü ölçmez).
Ağ yok, arşive yazma yok, yayın yok.

  python -m app.zirai_don build --out don2025.csv
  python -m app.zirai_don render-issue --out-dir don2025-issue
  python -m app.zirai_don cost-report --out don2025-maliyet.json
"""
import argparse
import csv
import gzip
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "config" / "zirai_don_2025.json"
MEDAS = ROOT / "datasets" / "official" / "medas_il.csv.gz"
STATUS = "olayla uyumlu kanıt adayı (K2)"
GROUP_SIZE = 10
NAME_NOTE = "ad eşlemesi editör yorumu"
COST_LABEL = "destek ödemesi hesap tabanı"
ISSUE_TITLE = "Zirai don 2025: K2 adayları (Karar 10396) — editör incelemesi"
ISSUE_LABEL = "zirai-don-k2"
_VERDICTS = ("k2-kabul", "k2-ret")
_RATIO = re.compile(r"oran ([0-9]+(?:\.[0-9]+)?)")
FIT_OK = "uyumlu: düşüş"
FIT_UP = "uyumsuz: artış (don düşüş bekletir)"
FIT_METRIC = "ölçü uygun değil: meyve veren ağaç sayısı"
UNEXPLAINED = "Don ile açıklanamaz"


def event_fit(metric, jump):
    """Don üretimi ya da verimi düşürür. Artış ve ağaç sayısı olayla uyumlu sayılmaz; editör karar verir."""
    if metric not in ("crop_production", "crop_yield"):
        return FIT_METRIC
    m = _RATIO.search(jump or "")
    if not m:
        return "yön okunamadı"
    return FIT_OK if float(m.group(1)) < 1 else FIT_UP


def load(path=None):
    return json.loads(Path(path or DEFAULT).read_text(encoding="utf-8"))


def product_map(cfg):
    """MEDAS ürün adı → (Ek-2 ürünü, editör yorumu mu). Yalnız açıkça yazılan adlar eşleşir."""
    out = {}
    for row in cfg["ek2"]:
        for name in row["medas_names"]:
            out[name] = (row["product"], False)
        for name in row.get("editor_choice_names", []):
            out[name] = (row["product"], True)
    return out


def problems(cfg):
    out = []
    if cfg.get("publish_enabled") is not False:
        out.append("publish_enabled kapalı kalır")
    if cfg.get("counts_toward_numeric_target") is not False:
        out.append("K2 adayı sayısal doğrulama hedefine sayılmaz")
    if len(cfg["ek1"]) != 65 or len(set(cfg["ek1"])) != 65:
        out.append("Ek-1: 65 tekil il")
    if [r["no"] for r in cfg["ek2"]] != list(range(1, 17)):
        out.append("Ek-2: 16 ürün, sıra 1–16")
    names = [n for r in cfg["ek2"] for n in r["medas_names"] + r.get("editor_choice_names", [])]
    if len(names) != len(set(names)):
        out.append("bir MEDAS adı tek Ek-2 ürününe bağlanır")
    if set(names) & set(cfg.get("not_in_ek2", {})):
        out.append("Ek-2'de olmayan ürün eşleşemez")
    return out


def candidates(results, cfg=None):
    """→ (K2 adayları, il Ek-1 dışında kalanlar). Ayrıntı: `classify`."""
    got = classify(results, cfg)
    return got["k2"], got["il_disi"]


def classify(results, cfg=None):
    """results: A1 sonuç satırları (status, source, province, product_code, product_name, year, metric, unit, reason).

    k2: yıl 2025, ürün Ek-2, il Ek-1 ve üretimde ya da verimde düşüş (editör kararı, 9 Aralık 2026).
    don_ile_aciklanamaz: aynı süzmeden geçen ama artış gösteren ya da meyve veren ağaç sayısına ait kayıtlar;
    silinmez, "Don ile açıklanamaz" notuyla ayrı inceleme listesine gider.
    il_disi: yıl ve ürün tutup ili Ek-1'de olmayanlar."""
    from app.consistency import JUMP
    cfg = cfg or load()
    msgs = problems(cfg)
    if msgs:
        raise ValueError("; ".join(msgs))
    ek1 = set(cfg["ek1"])
    pmap = product_map(cfg)
    year = cfg["event"]["record_year"]
    kept, dropped, unexplained = [], [], []
    for r in results:
        if r.get("status") != JUMP or str(r.get("year")) != year:
            continue
        hit = pmap.get(r.get("product_name"))
        if hit is None:
            continue
        row = {"key": "|".join(str(r[k]) for k in ("source", "province", "product_code", "year", "metric", "unit")),
               "province": r["province"], "product_name": r["product_name"], "product_code": r["product_code"],
               "metric": r["metric"], "unit": r["unit"], "jump": r.get("reason") or "",
               "ek2_product": hit[0], "editor_choice": hit[1], "note": NAME_NOTE if hit[1] else "", "match_level": "il",
               "event_fit": event_fit(r["metric"], r.get("reason")),
               "status": STATUS, "counts_toward_numeric_target": False}
        if r["province"] not in ek1:
            dropped.append(row)
        elif row["event_fit"] != FIT_OK:
            unexplained.append({**row, "status": UNEXPLAINED, "note": "; ".join(x for x in (row["note"], UNEXPLAINED) if x)})
        else:
            kept.append(row)
    order = lambda x: (x["ek2_product"], x["province"], x["product_name"], x["metric"])  # noqa: E731
    kept.sort(key=order)
    unexplained.sort(key=order)
    return {"k2": kept, "il_disi": dropped, "don_ile_aciklanamaz": unexplained}


def editor_groups(rows, size=GROUP_SIZE):
    """Toplu onay yok: aynı Ek-2 ürünü içinde en çok `size` kayıtlık gruplar."""
    out = []
    for row in rows:
        if not out or out[-1][0]["ek2_product"] != row["ek2_product"] or len(out[-1]) >= size:
            out.append([])
        out[-1].append(row)
    return out


def numbered_groups(rows, size=GROUP_SIZE):
    out, seen = [], {}
    for group in editor_groups(rows, size):
        product = group[0]["ek2_product"]
        seen[product] = seen.get(product, 0) + 1
        slug = (product.split("/")[0].strip().lower().replace("ı", "i").replace("ş", "s").replace("ü", "u")
                .replace("ğ", "g").replace("ç", "c").replace("ö", "o").replace(" ", "-"))
        out.append({"id": f"{slug}-{seen[product]:02d}", "rows": group})
    return out


def render_issue(cfg, groups):
    src = cfg["source"]
    return (f"Resmî Gazete {src['rg_date']} / {src['rg_number']}, Karar {src['decision_number']}: {src['url']}\n"
            f"SHA-256 `{src['sha256']}`. Ek-1 s. {src['ek1_page']}, Ek-2 s. {src['ek2_page']}. "
            f"Hasar eşiği %{cfg['event']['damage_threshold_percent']}.\n\n"
            f"Kayıtlar **{STATUS}**. Bağımsız sayısal doğrulama sayılmaz; 300 hedefine girmez; neden-sonuç cümlesi kurulmaz.\n"
            f"{sum(len(g['rows']) for g in groups)} kayıt, {len(groups)} grup; her yorumda en çok {GROUP_SIZE} kayıt. "
            f"Yalnız üretimde ve verimde düşüşler K2 adayıdır; artışlar ve meyve veren ağaç sayısı "
            f"\"{UNEXPLAINED}\" notuyla ayrı listededir (son yorum).\n\n"
            "**Karar yazımı (yorumun ilk satırı):**\n"
            "- `k2-kabul: grup:<kimlik>` ya da `k2-kabul: <anahtar>`\n"
            "- `k2-ret: grup:<kimlik> <neden>` ya da ``k2-ret: `<anahtar>` <neden>``\n\n"
            "Grup yorumları bu biçimle başlamaz; karar okunurken yalnız bu iki sözcükle başlayan ilk satır alınır. "
            "Otomatik karar yorumu yazılmaz. Yayın yok.\n")


def render_group(group):
    """Anahtarda `|` olduğu için tablo değil liste: anahtar olduğu gibi kopyalanabilir."""
    lines = [f"**Grup {group['id']}** ({len(group['rows'])} kayıt, Ek-2: {group['rows'][0]['ek2_product']})", ""]
    for r in group["rows"]:
        note = f" — **{r['note']}**" if r["note"] else ""
        lines.append(f"- `{r['key']}` — {r['province']}, {r['product_name']}, {r['metric']}; {r['jump']}{note}")
    return "\n".join(lines)


def render_unexplained(rows, part=1, parts=1):
    lines = [f"**Ayrı inceleme listesi: {UNEXPLAINED}** (bölüm {part}/{parts}, {len(rows)} kayıt)", "",
             "Ek-1 ve Ek-2 süzmesinden geçti, ama don bunları açıklamaz: artış (don düşüş bekletir) ya da meyve veren "
             "ağaç sayısı (bahar donu çiçeği ve meyveyi vurur; ağaç sayısındaki değişim büyük olasılıkla sökme ya da "
             "kayıt değişikliği). K2 adayı değildir; silinmedi.", ""]
    for r in rows:
        lines.append(f"- `{r['key']}` — {r['province']}, {r['product_name']}, {r['metric']}; {r['jump']} — **{r['event_fit']}**")
    return "\n".join(lines)


def parse_decision(line, index):
    """`k2-kabul:` / `k2-ret:` satırı → anahtarlar. Bilinmeyen grup anahtar üretmez."""
    line = (line or "").strip()
    verdict = next((v for v in _VERDICTS if line.startswith(v + ":")), None)
    if not verdict:
        return None
    rest = line[len(verdict) + 1:].strip()
    reason = ""
    if rest.startswith("`"):
        end = rest.find("`", 1)
        if end < 0:
            return None
        token, reason = rest[1:end].strip(), rest[end + 1:].strip()
    else:
        token, _, reason = rest.partition(" ")
    if not token:
        return None
    keys = list(index.get(token[5:], [])) if token.startswith("grup:") else [token]
    if verdict == "k2-ret" and not reason:
        return None
    return {"verdict": verdict, "keys": keys, "reason": reason}


def decisions_from_comments(comments, groups):
    """Yalnız editör yorumlarının ilk satırı; aynı anahtarda son karar kalır. Grup yorumları karar değildir."""
    from app.consistency import _comment_stamp, comment_authorized
    index = {g["id"]: [r["key"] for r in g["rows"]] for g in groups}
    known = {k for keys in index.values() for k in keys}
    chosen = {}
    for comment in sorted(comments or [], key=_comment_stamp):
        if not comment_authorized(comment):
            continue
        body = (comment.get("body") or "").strip()
        parsed = parse_decision(body.splitlines()[0] if body else "", index)
        if not parsed:
            continue
        for key in parsed["keys"]:
            if key in known:
                chosen[key] = {"key": key, "verdict": parsed["verdict"], "reason": parsed["reason"],
                               "comment_url": comment.get("html_url") or "", "decided_at": _comment_stamp(comment)}
    return [chosen[k] for k in sorted(chosen)]


def cost_report(cfg=None):
    """Ek-2 girdi maliyeti: `support` kalemi, maliyet özetlerine girmez (cost_discovery.NOT_COST). Hazineye yazmaz."""
    cfg = cfg or load()
    src = cfg["source"]
    values = []
    for row in cfg["ek2"]:
        values.append({"source": src["url"], "institution": "Cumhurbaşkanlığı (Karar 10396), Tarım ve Orman Bakanlığı",
                       "region": "Türkiye (Ek-1'deki 65 il)", "products": [row["product"]], "item": "support",
                       "label": f"{COST_LABEL}: girdi maliyeti, {row['product']} (Ek-2 sıra {row['no']})",
                       "period": f"{cfg['event']['cost_period'][0]}/{cfg['event']['cost_period'][1]}",
                       "value": str(row["input_cost_tl_da"]), "unit": "TL/da",
                       "record": f"sayfa {src['ek2_page']}, Ek-2 sıra {row['no']}",
                       "method": f"{COST_LABEL}; gerçek üretim maliyeti değildir", "vintage": "tarihsel", "data_year": 2025})
    return {"values": values, "note": cfg["cost_note"], "publish_enabled": False}


def medas_results(path=MEDAS):
    from app.consistency import evaluate
    cols = ("province", "product_code", "product_name", "product", "year", "metric", "unit", "value", "file_sha")
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        rows = [{**{k: x[k] for k in cols}, "source": "TÜİK MEDAS"} for x in csv.DictReader(fh)]
    return evaluate(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description="2025 zirai don K2 adayları (yayın yok)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    build = sub.add_parser("build")
    build.add_argument("--out", required=True)
    issue = sub.add_parser("render-issue", help="Issue gövdesi ve grup yorumları (dosyaya; GitHub'a yazmaz)")
    issue.add_argument("--out-dir", required=True)
    cost = sub.add_parser("cost-report", help="Ek-2 destek hesap tabanı (JSON; hazineye yazmaz)")
    cost.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    cfg = load()
    if args.cmd == "cost-report":
        Path(args.out).write_text(json.dumps(cost_report(cfg), ensure_ascii=False, indent=1), encoding="utf-8")
        return 0
    if args.cmd == "render-issue":
        got = classify(medas_results(), cfg)
        groups = numbered_groups(got["k2"])
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "issue.md").write_text(render_issue(cfg, groups), encoding="utf-8")
        for n, group in enumerate(groups, 1):
            (out / f"grup-{n:03d}-{group['id']}.md").write_text(render_group(group), encoding="utf-8")
        rest = got["don_ile_aciklanamaz"]
        for n in range(0, len(rest), GROUP_SIZE):
            part = rest[n:n + GROUP_SIZE]
            (out / f"zz-don-ile-aciklanamaz-{n // GROUP_SIZE + 1}.md").write_text(
                render_unexplained(part, n // GROUP_SIZE + 1, -(-len(rest) // GROUP_SIZE)), encoding="utf-8")
        print(f"{len(groups)} grup yazıldı: {out}")
        return 0
    got = classify(medas_results(), cfg)
    kept, dropped = got["k2"], got["il_disi"]
    fields = list(kept[0]) if kept else []
    with open(args.out, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(kept)
    print(f"K2 adayı {len(kept)} (sayısal doğrulama sayılmaz); il Ek-1 dışında {len(dropped)}; "
          f"editör grubu {len(editor_groups(kept))}; editör yorumu gereken {sum(r['editor_choice'] for r in kept)}; "
          f"{UNEXPLAINED} (ayrı liste) {len(got['don_ile_aciklanamaz'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
