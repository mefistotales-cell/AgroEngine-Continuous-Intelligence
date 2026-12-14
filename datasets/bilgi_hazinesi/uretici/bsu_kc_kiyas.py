"""bsu_kc.py çıktısını depodaki tagem_dsi_2017_kc.csv.gz ile karşılaştırır. Anahtar: (bölge no, sıra no).
Kullanım: python3 -I bsu_kc_kiyas.py <kc.json> <depo_kc.csv.gz> <rapor.json>"""
import sys, json, csv, gzip, collections
d = json.load(open(sys.argv[1])); rep = list(csv.DictReader(gzip.open(sys.argv[2], "rt", encoding="utf-8")))
R = {(int(r["bolge_no"]), int(r["sira"])): r for r in rep}
B = {(k["bolge"][0], k["sira"]): k for k in d["kayit"]}
def n(s): return " ".join(s.lower().replace("i̇", "i").split())
fark = collections.defaultdict(list)
for key, r in R.items():
    k = B.get(key)
    if not k: fark["depoda var, okumada yok"].append(key); continue
    if n(k["urun"]) != n(r["urun"]): fark["ürün adı farklı"].append((key, r["urun"], k["urun"], r["urun_kitapta_kesik"]))
    if [float(r["kc1"]), float(r["kc3"]), float(r["kc4"])] != k["kc"]: fark["Kc farklı"].append((key, r["urun"], [r["kc1"], r["kc3"], r["kc4"]], k["kc"]))
for key in B:
    if key not in R: fark["okumada var, depoda yok"].append(key)
# istasyon: her etiketin dikeyde en yakın satırının depodaki istasyonu etiketle aynı mı
ist_ok = ist_f = 0; ist_fark = []
for e in d["etiket"]:
    if any(ch.isdigit() for ch in e["ad"]): continue
    ad = [k for k in d["kayit"] if k["sayfa"] == e["sayfa"] and k["yari"] == e["yari"]]
    if not ad: continue
    k = min(ad, key=lambda k: abs(k["y"] - e["y"]))
    r = R.get((k["bolge"][0], k["sira"]))
    if r and n(r["istasyon"]) == n(e["ad"]): ist_ok += 1
    else: ist_f += 1; ist_fark.append((e["sayfa"], e["ad"], r["istasyon"] if r else None, k["sira"]))
rap = dict(depo=len(R), okuma=len(B), fark={k: len(v) for k, v in fark.items()}, ornek={k: v[:15] for k, v in fark.items()},
           istasyon_etiket_uyumlu=ist_ok, istasyon_etiket_farkli=ist_f, istasyon_fark=ist_fark[:40], okuma_sorunu=d["sorun"])
json.dump(rap, open(sys.argv[3], "w"), ensure_ascii=False, indent=1, default=str)
print({k: rap[k] for k in ("depo", "okuma", "fark", "istasyon_etiket_uyumlu", "istasyon_etiket_farkli")})
for k, v in rap["ornek"].items(): print(k, v[:8])
print(ist_fark[:15])
