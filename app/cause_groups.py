"""55 yaygın grubun kümesi ve hazine içi betimlemesi.

Kayıtlar neden değildir: etiket her zaman "gözlem"dir. Kalıcı kayma veri/tanım adayı,
geri dönüş olay adayı diye işaretlenir; ikisi de açıklama sayılmaz.
Dış istek yok. Tablo `research.duckdb` içine yazılmaz. Ayrı `cause.duckdb`, üst sınır 5 MB.

  python -m app.cause_groups build --archive ARCHIVE --out cause.duckdb
"""
from app.consistency import open_archive_db
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app.consistency import _product_key, _ratio, _slug, group_jumps, load_national, stored

ROOT = Path(__file__).resolve().parents[1]
RANKING = ROOT / "docs/neden/55_yaygin_gruplar_siralama.csv"
MAX_BYTES = 5_000_000
CUKUROVA = ("Adana", "Mersin", "Hatay")
DDL = ("CREATE TABLE IF NOT EXISTS cause_groups (group_key VARCHAR PRIMARY KEY, year VARCHAR, product VARCHAR, "
       "metric VARCHAR, direction VARCHAR, province_count INTEGER, median_ratio VARCHAR, cluster_id VARCHAR, "
       "evidence JSON, recorded_at TIMESTAMP DEFAULT current_timestamp)")


def _dec(value):
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError):
        return None
    return number


def _text(number):
    if number is None:
        return None
    if not isinstance(number, Decimal):
        number = _dec(number)
        if number is None:
            return None
    text = format(number, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def group_id(anahtar):
    text = str(anahtar or "").strip().strip("`")
    prefix = "doğru: grup:"
    return text[len(prefix):] if text.startswith(prefix) else text


def split_id(gid):
    parts = str(gid).split(":")
    if len(parts) != 6 or parts[0] != "yaygin":
        return None
    kind, year, product, metric, unit, direction = parts
    return {"year": year, "product_slug": product, "metric": metric, "unit": unit, "direction": direction}


def load_ranking(path=None):
    rows = []
    with Path(path or RANKING).open(encoding="utf-8", newline="") as handle:
        for raw in csv.DictReader(handle):
            gid = group_id(raw.get("anahtar"))
            parsed = split_id(gid) or {}
            rows.append({
                "group_key": gid,
                "year": raw.get("yil") or parsed.get("year") or "",
                "product": raw.get("urun") or "",
                "metric": parsed.get("metric") or raw.get("olcu") or "",
                "unit": parsed.get("unit") or "",
                "direction": parsed.get("direction") or raw.get("yon") or "",
                "product_slug": parsed.get("product_slug") or "",
                "ranking_provinces": int(raw["il"]) if str(raw.get("il") or "").isdigit() else None,
                "ranking_ratio": raw.get("oran") or "",
                "cluster_id": raw.get("kume") or "",
            })
    return rows


def _moved_back(pre, jumped, nxt):
    gap = jumped - pre
    if gap == 0:
        return False
    back = nxt - jumped
    return back * (pre - jumped) > 0 and abs(back) * 2 >= abs(gap)


def persistence(provinces, year, values):
    """Sonraki yıl yarıdan fazla geri geldiyse geri dönüş, değilse kalıcı. Eksik yıl ölçülemedi."""
    unknown = returned = stayed = 0
    try:
        y = int(year)
    except (TypeError, ValueError):
        return {"durum": "ölçülemedi", "geri_dönen": 0, "kalan": 0, "ölçülemedi": 0, "etiket": "gözlem"}
    for province in provinces:
        pre, jumped, nxt = (values.get((province, str(y + shift))) for shift in (-1, 0, 1))
        if pre is None or jumped is None or nxt is None:
            unknown += 1
            continue
        if _moved_back(pre, jumped, nxt):
            returned += 1
        else:
            stayed += 1
    if returned + stayed == 0:
        durum, aday = "ölçülemedi", None
    elif returned > stayed:
        durum, aday = "geri_dönüş", "olay_adayı"
    elif stayed > returned:
        durum, aday = "kalıcı", "veri_tanim_adayı"
    else:
        durum, aday = "karışık", None
    return {"durum": durum, "aday": aday, "geri_dönen": returned, "kalan": stayed,
            "ölçülemedi": unknown, "etiket": "gözlem"}


def counter_jump(provinces, year, product_slug, metric, direction, jump_index):
    if not provinces:
        return {"durum": "ölçülemedi", "etiket": "gözlem"}
    try:
        previous = str(int(year) - 1)
    except (TypeError, ValueError):
        return {"durum": "ölçülemedi", "etiket": "gözlem"}
    opposite = "artış" if direction == "düşüş" else "düşüş"
    found = sum(1 for province in provinces if (province, previous, product_slug, metric, opposite) in jump_index)
    return {"önceki_yıl": previous, "ters_yön_il": found, "il": len(provinces), "etiket": "gözlem"}


def national_direction(year, metric, product_slug, national):
    try:
        y = int(year)
    except (TypeError, ValueError):
        return {"durum": "yok", "etiket": "gözlem"}
    cur = prev = None
    for row in national:
        if row.get("metric") != metric or _slug(row.get("subject")) != product_slug:
            continue
        number = _dec(row.get("value"))
        if str(row.get("year")) == str(y):
            cur = number
        elif str(row.get("year")) == str(y - 1):
            prev = number
    if cur is None or prev is None or prev == 0:
        return {"durum": "yok", "etiket": "gözlem"}
    if cur < prev:
        durum = "düşüş"
    elif cur > prev:
        durum = "artış"
    else:
        durum = "aynı"
    return {"durum": durum, "etiket": "gözlem"}


def common_shock(year, provinces, others, group_key):
    if not provinces:
        return {"durum": "ölçülemedi", "etiket": "gözlem"}
    own = set(provinces)
    count = 0
    for other in others:
        if other["group_key"] == group_key or other["year"] != str(year):
            continue
        if own & set(other["provinces"]):
            count += 1
    return {"aynı_yıl_kesişen_grup": count, "etiket": "gözlem"}


def cukurova(provinces):
    if not provinces:
        return {"durum": "ölçülemedi", "etiket": "gözlem"}
    names = [name for name in CUKUROVA if name in set(provinces)]
    return {"iller": names, "sayı": len(names), "etiket": "gözlem"}


def _series_index(series, product_slug, metric):
    out = {}
    for row in series:
        if row.get("metric") != metric:
            continue
        if _slug(row.get("product")) != product_slug and _slug(row.get("product_code")) != product_slug:
            continue
        number = _dec(row.get("value"))
        if number is None:
            continue
        out[(row.get("province"), str(row.get("year")))] = number
    return out


def build(ranking, widespread=None, series=None, national=None, jump_index=None):
    widespread = widespread or {}
    series = series or []
    national = national or []
    jump_index = jump_index or set()
    membership = []
    for group in ranking:
        found = widespread.get(group["group_key"]) or {}
        membership.append({"group_key": group["group_key"], "year": str(group["year"]),
                           "provinces": list(found.get("provinces") or [])})
    records = []
    for group, own in zip(ranking, membership):
        provinces = own["provinces"]
        values = _series_index(series, group["product_slug"], group["metric"])
        treasury = widespread.get(group["group_key"]) or {}
        median = _text(treasury.get("median")) if treasury else None
        evidence = {
            "etiket": "gözlem",
            "kume": group["cluster_id"],
            "siralama_orani": group["ranking_ratio"],
            "siralama_il": group["ranking_provinces"],
            "hazine_il": len(provinces) if provinces else None,
            "kalicilik": persistence(provinces, group["year"], values),
            "karsi_sicrama": counter_jump(provinces, group["year"], group["product_slug"], group["metric"],
                                           group["direction"], jump_index),
            "ulusal": national_direction(group["year"], group["metric"], group["product_slug"], national),
            "ortak_sok": common_shock(group["year"], provinces, membership, group["group_key"]),
            "cukurova": cukurova(provinces),
        }
        records.append({
            "group_key": group["group_key"],
            "year": str(group["year"]),
            "product": group["product"],
            "metric": group["metric"],
            "direction": group["direction"],
            "province_count": len(provinces) if provinces else group["ranking_provinces"],
            "median_ratio": median or group["ranking_ratio"],
            "cluster_id": group["cluster_id"],
            "evidence": evidence,
        })
    return records


def write_groups(path, records):
    path = Path(path)
    if path.name == "research.duckdb":
        raise ValueError("cause_groups research.duckdb içine yazılmaz")
    path.parent.mkdir(parents=True, exist_ok=True)
    import duckdb
    with open_archive_db(str(path)) as db:
        db.execute(DDL)
        db.execute("DELETE FROM cause_groups")
        db.executemany(
            "INSERT INTO cause_groups (group_key, year, product, metric, direction, province_count, median_ratio, "
            "cluster_id, evidence) VALUES (?,?,?,?,?,?,?,?,?)",
            [(r["group_key"], r["year"], r["product"], r["metric"], r["direction"], r["province_count"],
              r["median_ratio"], r["cluster_id"], json.dumps(r["evidence"], ensure_ascii=False)) for r in records])
    if path.stat().st_size > MAX_BYTES:
        path.unlink()
        raise RuntimeError("cause.duckdb 5 MB sınırını aştı")
    return path


def _read_series(db):
    from app.official_tables import medas_view
    if not medas_view(db):  # tablo kardeş tuik.duckdb'de (10 Aralık 2026)
        return []
    cols = ("province", "product", "product_code", "metric", "year", "value")
    return [dict(zip(cols, row)) for row in db.execute(
        "SELECT province, product, product_code, metric, year, value FROM regional_statistics").fetchall()]


def _jump_index(rows):
    found = set()
    for row in rows:
        if row.get("status") != "sıçrama işaretli":
            continue
        ratio = _ratio(row)
        if not ratio:
            continue
        direction = "düşüş" if ratio < 1 else "artış"
        found.add((row.get("province"), str(row.get("year")), _slug(_product_key(row)), row.get("metric"), direction))
    return found


def from_archive(archive, ranking_path=None, out=None, tuik=None, tutarlilik=None):
    """Hazineyi salt okur. Yazılan dosya archive ile aynı klasörde cause.duckdb olur.

    `tuik` ve `tutarlilik`: hazineyle aynı klasörde durmayan tuik.duckdb ve consistency.duckdb (sunucu döngüsü)."""
    archive = Path(archive) if archive else None
    if out:
        out = Path(out)
    elif archive:
        out = archive.parent / "cause.duckdb"
    else:
        raise ValueError("çıktı yolu gerekli")
    ranking = load_ranking(ranking_path)
    series, national, jumps = [], [], []
    if archive and archive.exists():
        import duckdb
        with open_archive_db(str(archive), read_only=True) as db:
            series = [] if tuik else _read_series(db)
            national = load_national(db)
        from app.consistency import consistency_file
        if tuik and Path(tuik).exists():
            with open_archive_db(str(tuik), read_only=True) as db:
                series = _read_series(db)
        store = Path(tutarlilik) if tutarlilik else consistency_file(archive)
        if store.exists():
            with open_archive_db(str(store), read_only=True) as db:
                jumps = stored(db)
    widespread = {g["id"]: g for g in group_jumps(jumps)["widespread"]} if jumps else {}
    records = build(ranking, widespread, series, national, _jump_index(jumps))
    write_groups(out, records)
    return records


def main(argv=None):
    parser = argparse.ArgumentParser(description="Yaygın sıçrama gruplarının hazine içi betimlemesi (neden yazılmaz)")
    parser.add_argument("cmd", choices=["build"])
    parser.add_argument("--archive")
    parser.add_argument("--ranking", default=str(RANKING))
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    records = from_archive(args.archive, args.ranking, args.out)
    print(f"grup {len(records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
