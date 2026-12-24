#!/usr/bin/env python3
"""Ölçüm (birleştirilmez): hazinenin geçici kopyasında hipotez → deneme planı → deneme yazısı, gerçek modelle. Hiçbir yere yazmaz."""
import json, os, sys, time
from pathlib import Path

sys.path.insert(0, os.getcwd())
hazine, tur = sys.argv[1], int(sys.argv[2])
os.environ["MODEL_USAGE_DB"] = hazine
from app import deneme_masasi as dm, hipotez_motoru as hm, yazi_masasi as ym
from app.analysis_queue import Queue

for i in range(tur):
    b = time.monotonic()
    r = hm.calistir(None, hazine, "hip.sqlite3", "havuz.json", butce_s=480)
    print(f"HIPOTEZ {i} {round(time.monotonic() - b)} sn", json.dumps({"yeni": len(r["yeni"]), "sonuctan_dogan": r["sonuctan_dogan"], "elenen": r["elenen"], "toplam": r["toplam"], "hatalar": r["hatalar"][:3]}, ensure_ascii=False), flush=True)
for k, h in hm.oku("hip.sqlite3").items():
    print("FIKIR", h["durum"], h.get("deger") or "-", h["kusak"], h["hipotez"], "||", " | ".join(f"{x['iddia']} ({x.get('sonuc') or '?'})" for x in h["halkalar"]), flush=True)
r = dm.calistir("cikti", hazine, hazine, "hip.sqlite3", en_cok=12, butce_s=420)
print("DENEME", json.dumps(r, ensure_ascii=False), flush=True)
for t in Queue.load(hazine).tasks.values():
    if t["kind"] == "deneme":
        print("PLAN", t["status"], t["last_error"] or "", json.dumps((t["result"] or {}).get("sayfa") or t["result"], ensure_ascii=False), flush=True)
r = ym.calistir("cikti", hazine, hazine, en_cok=min(r["hazir_plan"], 6), butce_s=500, isci=3) if r["hazir_plan"] else {}
print("YAZI", json.dumps(r, ensure_ascii=False), flush=True)
for t in Queue.load(hazine).tasks.values():
    if t["kind"] == "yazi" and t["subject"].startswith("deneme|"):
        s = t["result"] or {}
        print("SONUC", t["status"], t["last_error"] or "", json.dumps({a: s.get(a) for a in ("baslik", "govde", "cikarilan_cumleler", "duzeltme_turu")}, ensure_ascii=False), flush=True)
