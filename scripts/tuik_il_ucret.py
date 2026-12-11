"""TÜİK il bazında mevsimlik tarım işçisi günlük ücretlerini maliyet motorunun fiyat dosyasına bağlar.

Kaynak: TÜİK SDMX akışı DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2. Girdi, TÜİK veri portalının
etiketli CSV dışa aktarımıdır (REF_AREA kodu ile il adı yan yana; il eşlemesi TÜİK'in kendi etiketidir,
uydurulmaz). Yalnız gösterge 1 ("Mevsimlik İşçilere Ödenen Günlük Ortalama Ücret (TL)") alınır; gösterge 4
(sürekli işçi aylık ücreti) maliyet motorunda aylık miktar olmadığı için alınmaz. "Gizli veri" (CONF_STATUS C)
satırları boş kalır, sıfır yazılmaz. Yeni motor değildir: mevcut `işçilik:gün_erkek` / `işçilik:gün_kadın`
anahtarlarına fiyat kaydı üretir; saat ücretine çevrim yalnız config'teki kaynaklı gün→saat dönüşümüyle olur.

    python scripts/tuik_il_ucret.py --csv TUIK.csv [--db tuik.duckdb] [--write]

--db verilirse her değer hazinedeki SDMX gözlemiyle birebir karşılaştırılır; tek fark bile varsa yazılmaz.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "agroengine_girdi_fiyatlari.json"
FLOW = "DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2"
DOC_ID = "tuik-sdmx-isgucu-illere-gore"
PREFIX = DOC_ID + ":"
DAILY = "1"
SEX_KEY = {"1": ("işçilik:gün_erkek", "erkek"), "2": ("işçilik:gün_kadın", "kadın")}
REQUIRED = ["REF_AREA", "Coğrafi Kapsam", "TARIM_ISGUCU_GOSTERGE", "Tarım İşgücü Gösterge", "SEX", "Cinsiyet",
            "Zaman (TIME_PERIOD)", "Gözlem Değeri", "CONF_STATUS"]
DAILY_LABEL = "Mevsimlik İşçilere Ödenen Günlük Ortalama Ücret (TL)"
PRESS_DOC = "tuik-ucret-2021-gazette"


def read_csv(path):
    """(satırlar, ham satır metinleri, sha256). Başlık eksikse ValueError."""
    raw = Path(path).read_bytes()
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    rows = list(csv.DictReader(lines, delimiter=";"))
    miss = [c for c in REQUIRED if rows and c not in rows[0]] or ([] if rows else ["(satır yok)"])
    if miss:
        raise ValueError(f"CSV başlığında eksik sütun: {miss}")
    return rows, lines[1:], hashlib.sha256(raw).hexdigest()


def province_map(rows):
    """REF_AREA → il adı, TÜİK etiketinden. Bir koda iki ad düşerse ValueError."""
    m = {}
    for r in rows:
        code, name = r["REF_AREA"].strip(), r["Coğrafi Kapsam"].strip()
        if m.setdefault(code, name) != name:
            raise ValueError(f"{code} için iki farklı il adı: {m[code]} / {name}")
    if len(set(m.values())) != len(m):
        raise ValueError("iki kod aynı il adına düşüyor")
    return m


def _value(text):
    return float(text.strip().replace(".", "").replace(",", ".")) if "," in text else float(text.strip())


def build(rows, lines, sha, press=None):
    """Fiyat kayıtları ve sayım. `press`: aynı verinin basın aktarımı fiyatları {(il, yıl, anahtar): kimlik}."""
    press = press or {}
    out, skipped = [], {"gizli": 0, "gösterge_4": 0}
    for r, line in zip(rows, lines):
        if r["TARIM_ISGUCU_GOSTERGE"].strip() != DAILY:
            skipped["gösterge_4"] += 1
            continue
        if r["Tarım İşgücü Gösterge"].strip() != DAILY_LABEL:
            raise ValueError(f"gösterge 1 etiketi beklenenden farklı: {r['Tarım İşgücü Gösterge']!r}")
        vt = r["Gözlem Değeri"].strip()
        if r["CONF_STATUS"].strip() != "F" or vt in ("", "-"):
            skipped["gizli"] += 1
            continue
        code, il, sex, yr = r["REF_AREA"].strip(), r["Coğrafi Kapsam"].strip(), r["SEX"].strip(), r["Zaman (TIME_PERIOD)"].strip()
        key, label = SEX_KEY[sex]
        note = (f"TÜİK SDMX {FLOW}, gösterge 1 '{DAILY_LABEL}', {label}; il adı TÜİK etiketi (REF_AREA {code}); "
                f"yıllık ortalama; kaç saatlik gün olduğu tabloda yok, saat ücretine yalnız kaynaklı gün→saat dönüşümüyle çevrilir")
        dup = press.get((il, int(yr), key))
        if dup:
            note += f"; aynı TÜİK verisinin yuvarlanmış basın aktarımı {dup} ile bağımsız ikinci kanıt değildir"
        out.append({"id": f"{PREFIX}{code}:{yr}:{'e' if sex == '1' else 'k'}", "document": DOC_ID, "component": "işçilik",
                    "key": key, "item": f"mevsimlik tarım işçisi günlük ortalama ücreti, {label} (TÜİK, il)",
                    "value": _value(vt), "value_text": vt, "unit": "TL/gün", "region": il, "year": int(yr), "date": yr,
                    "quote": line.strip(), "official": False, "note": note})
    ids = [p["id"] for p in out]
    if len(set(ids)) != len(ids):
        raise ValueError("aynı il, yıl ve cinsiyet için birden çok satır")
    return out, skipped


def document(sha, n_codes):
    return {"id": DOC_ID, "url": f"https://nsiws.tuik.gov.tr/rest/data/{FLOW}/all?startPeriod=2019",
            "title": "İllere göre tarım işçilerine ödenen ortalama ücret (Tarımsal İşletme İşgücü Ücret Yapısı)",
            "publisher": f"TÜİK (Türkiye İstatistik Kurumu), SDMX akışı {FLOW}; {n_codes} il, TÜİK veri portalı etiketli CSV dışa aktarımı (sha256 {sha[:16]})",
            "published": "2026-12-08", "press_report": False,
            "kind": ("resmî istatistik (TÜİK SDMX); 'published' yayım değil hazineye erişim tarihidir; robots_checked: SDMX API kullanıcı anahtarıyla "
                     "okunur, alan editörün portal dışa aktarım tarihidir. Dosya kuralı gereği 'resmî değil' etiketlidir: editör onaylı resmî hedef değildir"),
            "official": False, "label": "resmî değil", "robots_checked": "2026-12-11"}


def compare_db(prices, db_path):
    """Hazinedeki SDMX gözlemleriyle birebir karşılaştırma; farklar listesi."""
    import duckdb
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        got = {}
        for dims, period, value in con.execute("SELECT dims, period, value FROM tuik_observations WHERE flow = ?", [FLOW]).fetchall():
            d = json.loads(dims)
            if d.get("TARIM_ISGUCU_GOSTERGE") == DAILY:
                got[(d["REF_AREA"], str(period), d["SEX"])] = float(value)
    finally:
        con.close()
    want = {}
    for p in prices:
        _, code, yr, s = p["id"].rsplit(":", 3)
        want[(code, yr, "1" if s == "e" else "2")] = p["value"]
    diffs = [f"{k}: CSV {want[k]} ≠ hazine {got.get(k)}" for k in sorted(want) if got.get(k) is None or abs(got[k] - want[k]) > 1e-9]
    diffs += [f"{k}: hazinede var, CSV'de yok" for k in sorted(set(got) - set(want))]
    return diffs


def merge(cfg, doc, prices, sha):
    """Bu belgenin eski kayıtlarını yenileriyle değiştirir (başka belgeye dokunmaz); idempotent."""
    cfg = dict(cfg)
    cfg["documents"] = [d for d in cfg["documents"] if d.get("id") != DOC_ID] + [doc]
    cfg["prices"] = [p for p in cfg["prices"] if p.get("document") != DOC_ID] + prices
    # Aynı TÜİK verisinin yuvarlanmış basın aktarımı silinmez; ayrıntılı kayda bağlanır, hesapta aday olmaz.
    new_ids = {(p["region"], p["year"], p["key"]): p["id"] for p in prices}
    cfg["prices"] = [({**p, "superseded_by": new_ids[(p["region"], p["year"], p["key"])]}
                      if p.get("document") == PRESS_DOC and (p.get("region"), p.get("year"), p.get("key")) in new_ids else p)
                     for p in cfg["prices"]]
    marker = "TÜİK il ücretleri (SDMX " + FLOW + ")"
    note = (f"{marker}: {len(prices)} il-yıl-cinsiyet günlük ücreti, {len({p['region'] for p in prices})} il; TÜİK'in yayımlamadığı iller ve "
            "'Gizli veri' hücreleri boştur (sıfır değil). Hatay erkek ücreti artık bu kaynaktan gelir; eski basın aktarımı kayıtları silinmedi.")
    cfg["missing_notes"] = [n for n in cfg["missing_notes"] if not n.startswith(marker)] + [note]
    return cfg


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--csv", required=True)
    ap.add_argument("--db")
    ap.add_argument("--config", default=str(CONFIG))
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args(argv)
    rows, lines, sha = read_csv(a.csv)
    pmap = province_map(rows)
    cfg = json.loads(Path(a.config).read_text(encoding="utf-8"))
    press = {(p["region"], p["year"], p["key"]): p["id"] for p in cfg["prices"] if p.get("document") == PRESS_DOC}
    prices, skipped = build(rows, lines, sha, press)
    print(f"il kodu {len(pmap)}; fiyat {len(prices)}; atlanan {skipped}; sha256 {sha}")
    if a.db:
        diffs = compare_db(prices, a.db)
        print(f"hazine karşılaştırması: {len(prices)} değer, fark {len(diffs)}")
        if diffs:
            print("\n".join(diffs[:20]))
            return 1
    if a.write:
        new = merge(cfg, document(sha, len(pmap)), prices, sha)
        Path(a.config).write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"yazıldı: {a.config}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
