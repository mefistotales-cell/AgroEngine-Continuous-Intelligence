#!/usr/bin/env python3
"""Ölçüm (birleştirilmez): öğrenme sınavı, gerçek modelle. Döngüler koşar, sonra aynı yeni görev hafızalı ve hafızasız verilir. Hiçbir yere yazmaz."""
import json, os, shutil, sys, time
from pathlib import Path
sys.path.insert(0, os.getcwd())
hazine, tur = sys.argv[1], int(sys.argv[2])
os.environ["MODEL_USAGE_DB"] = hazine
from app import gelecek_motoru as gm, hipotez_motoru as hm, ogrenme_defteri as od
from app.analysis_queue import Queue
A = ("defter", "sinanmayi_bekleyen", "hafizasi_olan", "hafizadan_ogrenen", "umut_veren", "aranan", "yeni_yayin", "atlanan", "elenen", "hatalar", "toplam")
def yaz(ad, b, r, alan): print(ad, round(time.monotonic() - b), "sn", json.dumps({"yeni": len(r["yeni"]), **{k: r[k] for k in alan}}, ensure_ascii=False), flush=True)
for i in range(tur):
    b = time.monotonic(); yaz(f"GELECEK {i}", b, gm.calistir("cikti", hazine, hazine, hipotezler="hip.sqlite3", tuik="tuik.duckdb"), A)
    b = time.monotonic(); yaz(f"HIPOTEZ {i}", b, hm.calistir(None, hazine, "hip.sqlite3", "havuz.json", butce_s=480), ("defter", "senaryodan", "sonuctan_dogan", "hafizadan_gelen_iddia", "hafiza_sinavi", "elenen", "toplam", "hatalar"))
defter = od.oku("hip.sqlite3")
for d in defter: print("DEFTER", d["kimlik"][:30], "|", od.cumle(d), flush=True)
for a, b_, o in od.karsitlar(defter, 10): print("KARSIT", o, "|", a["hipotez"], "><", b_["hipotez"], b_["hukum"], flush=True)
for soru in ("kurak yılda buğdayda ne denedik", "süt sığırında sıcak"): print("SORU", soru, [d["hipotez"][:120] + " -> " + d["hukum"] for d in od.ilgili(soru, defter)], flush=True)
gm.SINANMAMIS = 10 ** 6
for kol, hip in (("HAFIZALI", "hip.sqlite3"), ("HAFIZASIZ", "bos.sqlite3")):
    k = f"{kol}.duckdb"; shutil.copy(hazine, k)
    once = set(hm.gelecekler(Queue.load(k)))
    b = time.monotonic(); r = gm.calistir(None, k, k, istek=4, hipotezler=hip, tuik="tuik.duckdb"); yaz("SINAV " + kol, b, r, A)
    for ad, s in hm.gelecekler(Queue.load(k)).items():
        if ad in once: continue
        en = max(((len(x & y) / max(1, len(x | y)), d) for d in defter if (y := od._kokler([d["fikir"] or d["hipotez"]])) for x in [od._kokler([s["fikir"]])]), key=lambda x: x[0], default=(0, None))
        print("YENI", kol, json.dumps({a: s[a] for a in ("baslik", "alan", "is", "kosul", "neden", "fikir", "hipotez", "kayit", "ogrenilen", "dersten")} | {"kayit_sonuc": s.get("kayit_sonuc"), "en_yakin_eski": round(en[0], 2), "eski_hukum": (en[1] or {}).get("hukum")}, ensure_ascii=False), flush=True)
