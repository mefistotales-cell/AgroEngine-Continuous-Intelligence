"""Tarım fuarları: haber tespiti ve yaklaşan fuar takvimi. Yayın yoktur."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

from app.category_map import normalize

CALENDAR = Path(__file__).resolve().parents[1] / "config/fairs.json"
# Genel fuar sözcükleri (normalize edilmiş metin). "expo" tam sözcük: "export" eşleşmez.
GENERIC = r"\b(?:fuar\w*|expo|exhibition|trade show|farm show|agri show|feria\w*|feira\w*|fieldays|salon de l agriculture|salon international|landtechnik messe)\b"


def calendar():
    return json.loads(CALENDAR.read_text(encoding="utf-8"))["fairs"]


def detect(item, fairs=None):
    """Haber bir fuarla ilgiliyse {"id", "name"} döner; bilinen fuar adı yoksa genel eşleşme."""
    text = normalize((item.get("title") or "") + " " + (item.get("summary") or ""))
    for fair in fairs if fairs is not None else calendar():
        for alias in fair["aliases"]:
            if re.search(r"\b" + re.escape(normalize(alias)) + r"\b", text):
                return {"id": fair["id"], "name": fair["name"]}
    title = normalize(item.get("title") or "")
    if re.search(GENERIC, title):
        return {"id": None, "name": None}
    return None


def upcoming(day, days=90, fairs=None):
    """Bugünden itibaren `days` gün içinde başlayan veya süren fuarlar; tarihi doğrulanmamışlar dahil edilmez."""
    today = date.fromisoformat(day)
    out = []
    for fair in fairs if fairs is not None else calendar():
        if not fair.get("next_start") or fair.get("date_status") not in ("verified", "aggregator"):
            continue
        start, end = date.fromisoformat(fair["next_start"]), date.fromisoformat(fair["next_end"])
        if end >= today and start <= today + timedelta(days=days):
            out.append({**fair, "days_until": (start - today).days})
    return sorted(out, key=lambda f: f["next_start"])
