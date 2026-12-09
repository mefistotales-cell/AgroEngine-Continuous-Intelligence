"""Dokuz dil izleme ve dönem raporu. Haber, patent ve çalışma sürümü ayrı durur."""

import json

from app.agtech_records import DATA, load_config

EMPTY = {
    "yeni_arastirma": "bu pencerede yayın kuyruğu boş",
    "yeni_patent": "otomatik patent kaydı yok",
    "basarisiz_saha": "başarısız saha kaydı yok",
    "maliyet_degisimi": "kaynaklı maliyet değişimi yok",
}


def languages():
    return list(load_config()["languages"])


def language_queries():
    rows = json.loads((DATA / "language_watch.json").read_text())
    found = [row["lang"] for row in rows]
    if found != languages():
        raise ValueError("Dil izleme dosyası dokuz dili aynı sırada içermeli")
    for row in rows:
        if not row.get("q") or not row.get("pages"):
            raise ValueError("Dil sorgusu ve en az bir sayfa gerekli")
    return rows


def funding_calls():
    book = json.loads((DATA / "funding_watch.json").read_text())
    return book


def _pack(rows, empty):
    return {"kayit": list(rows), "durum": "kayıt var" if rows else empty}


def period_report(start, end, cadence, research, patents, failures, costs, deduped):
    if cadence not in {"gunluk", "haftalik", "aylik"}:
        raise ValueError("Dönem günlük, haftalık veya aylık olmalı")
    book = funding_calls()
    return {
        "start": start,
        "end": end,
        "cadence": cadence,
        "diller": [row["lang"] for row in language_queries()],
        "dil_sorgulari": [
            {"lang": row["lang"], "q": row["q"], "aday_sayfa": len(row["pages"])}
            for row in language_queries()
        ],
        "yeni_arastirma": _pack(research, EMPTY["yeni_arastirma"]),
        "yeni_patent": _pack(patents, EMPTY["yeni_patent"]),
        "basarisiz_saha": _pack(failures, EMPTY["basarisiz_saha"]),
        "maliyet_degisimi": _pack(costs, EMPTY["maliyet_degisimi"]),
        "finansman_cagrisi": {
            "kayit": book["calls"],
            "durum": "uygunluk bilinmiyor",
            "kapsam": f"{book['checked']} defteri; pencere süzümü değil",
        },
        "ayiklanan": dict(deduped or {}),
        "publish_enabled": False,
    }
