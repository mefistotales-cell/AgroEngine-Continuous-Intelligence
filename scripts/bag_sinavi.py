"""Bağ turunun sınavı (yalnız ölçüm dalı): gerçek hazine kopyası ve gerçek modelle iki döngü; kurulan bağlar, hükümleri ve elenme nedenleri aynen yazılır."""
import json
import os
import sys
import time

sys.path.insert(0, os.getcwd())
from app import hipotez_kesfi as hk, hipotez_motoru as hm, kesif_motoru as km  # noqa: E402
from app import art_arda_yil as aa, ogrenme_defteri as od  # noqa: E402

hazine = sys.argv[1]
os.environ["MODEL_USAGE_DB"] = hazine
seri, _ = km.verim_oku("tuik.duckdb")
o = aa.sina(seri, hk.iklim_oku()[0])
print("ARTARDA", len(o), [h["hipotez"] for h in o if h["durum"] != hk.YETERSIZ], od.ekle("hip.sqlite3", od.kesif_kayitlari(o)), flush=True)
for i in range(2):
    b = time.monotonic()
    r = hm.calistir(None, hazine, "hip.sqlite3", "havuz.json", butce_s=600)
    print(f"HIPOTEZ {i}", round(time.monotonic() - b), "sn", json.dumps({"yeni": len(r["yeni"]), "sinanan": len(r["sinanan"]), "acik_taranan": len(r["acik_taranan"]), **{k: r[k] for k in ("bagdan_dogan", "ongoru", "sonuctan_dogan", "aranan", "akla_uymayan", "yeniden_aranacak", "sure_sn", "elenen", "toplam", "hatalar")}}, ensure_ascii=False), r.get("acik_kaynak"), flush=True)
for h in hm.Depo("hip.sqlite3").oku()["hipotezler"].values():
    if (h.get("yol") or h.get("ongoru")) and h["durum"] != hm.AKLA_UYMADI:
        print("ONGORU" if h.get("ongoru") else "BAG", json.dumps({"yenilik": hm.yenilik(h), **{a: h.get(a) for a in ("yol", "ongoru", "eksik_halka", "acik", "durum", "hipotez", "olcum", "uygulama", "curuten", "dayanak")}, "halkalar": [f"{x['iddia']} ({x['sonuc']})" for x in h["halkalar"]]}, ensure_ascii=False), flush=True)
for x in r["yeni_birlesimler"]:
    print("YENIBIRLESIM", json.dumps(x, ensure_ascii=False), flush=True)
for x in r["sinanan"]:
    print("SINANAN", json.dumps({a: x[a] for a in ("durum", "deger", "hipotez", "halkalar")}, ensure_ascii=False), flush=True)
