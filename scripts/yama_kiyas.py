#!/usr/bin/env python3
"""Ölçüm (birleştirilmez): yazı masasını hazinenin geçici kopyasında üst üste döngülerle koşturur, eski ve yeni yöntemi kıyaslatır."""
import json, os, sys, time
from pathlib import Path

sys.path.insert(0, os.getcwd())
hazine, dongu, en_cok = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.environ["MODEL_USAGE_DB"] = hazine
from app import model_router, yazi_masasi
from app.analysis_queue import Queue

onceki = {k: t.get("updated_at") for k, t in Queue.load(hazine).tasks.items()}
for d in range(1, dongu + 1):
    b = time.monotonic()
    r = yazi_masasi.calistir(Path("cikti"), hazine, hazine, en_cok=en_cok, butce_s=500, isci=3)
    print(f"DONGU {d} {round(time.monotonic() - b)} sn " + json.dumps({k: v for k, v in r.items() if isinstance(v, (int, bool))}, ensure_ascii=False), flush=True)
    for k, t in Queue.load(hazine).tasks.items():
        if t["kind"] == "yazi" and onceki.get(k) != t.get("updated_at"):
            onceki[k] = t.get("updated_at")
            s = t.get("result") or {}
            print(f"  {t['status']} {t['error_kind'] or ''} deneme={t['attempts']} tur={s.get('duzeltme_turu')} cikan={len(s.get('cikarilan_cumleler') or [])} | {k[:70]} | {(t['last_error'] or '')[:230]}", flush=True)
            if t["status"] == "done":
                print("  YAZI " + json.dumps({"baslik": s["baslik"], "govde": s["govde"]}, ensure_ascii=False), flush=True)
u = model_router.USAGE
print("CAGRI", len(u), "basarili", sum(bool(x["ok"]) for x in u), "alanlar", sorted(u[0]) if u else [])
for alan in ("input_tokens", "output_tokens"):
    print(alan, sum(x.get(alan) or 0 for x in u))
from collections import Counter
print(Counter((x["provider"], str(x.get("error"))[:90]) for x in u if not x["ok"]).most_common(8))
