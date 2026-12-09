"""TÜİK su ve atıksu il tablolarını (tarayıcıdan indirilen CSV, ';' ayraçlı, kod+etiket çiftleri) ortak şemaya çevirir. Ağ kullanmaz.
İl adı yalnızca il_eslestirme.csv'deki MEDAS adından alınır; eşleşmeyen ad boş bırakılır ve raporlanır."""
import csv, glob, hashlib, json, os, re, unicodedata
from collections import Counter

KOK = "/workspace/agroengine-su-toprak"
HAM = f"{KOK}/ham/tuik"; CIKTI = f"{KOK}/cikti"
ERISIM = "2026-12-09"
COLS = ["il","yil","ay","gosterge","deger","birim","kaynak_id","kaynak_turu","erisim_tarihi","ham_dosya","sha256","yontem","lisans"]
EK = ["kaynak_gozlem_durumu","kaynak_gizlilik"]
LISANS = "TÜİK Yasal Uyarı: kaynak gösterilerek izin gerekmeksizin yeniden kullanım (depo config/source_inventory.json, doğrulandı)"
BOS = {"", "-", ":", "..", "...", "c", "x"}

def norm(s):
    s = s.replace("İ", "i").replace("ı", "i").lower()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return "".join(c for c in s if c.isalnum())

# MEDAS adları: il_eslestirme.csv
medas = {}
for r in csv.DictReader(open(f"{CIKTI}/il_eslestirme.csv", encoding="utf-8")):
    medas[int(r["plaka"])] = r["medas_il"]
assert len(medas) == 81
mnorm = {norm(v): (p, v) for p, v in medas.items()}

rows, eslesme, dusen = [], [], Counter()
oz = {}
for fp in sorted(glob.glob(f"{HAM}/*DF_SU_ATIKSU*.csv")):
    fn = os.path.basename(fp)
    m = re.search(r"\((TR,DF_[A-Z0-9_]+),([\d.]+)\)\.csv$", fn)
    df_id, ver = m.group(1), m.group(2)
    tablo = fn.split(" (İllere göre)")[0].strip()
    h = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    data = list(csv.reader(open(fp, encoding="utf-8-sig"), delimiter=";"))
    hdr, data = data[0], [r for r in data[1:] if any(x.strip() for x in r)]
    ai = hdr.index("REF_AREA"); vi = hdr.index("Gözlem Değeri"); ti = hdr.index("Zaman (TIME_PERIOD)"); ui = hdr.index("UNIT_MEASURE")
    gi = hdr.index("GOZLEM_DURUMU"); gi2 = hdr.index("GIZLILIK")
    dims = [i for i in range(ai) if hdr[i].isupper()]
    gostergeler = set(); iller = set()
    for r in data:
        kod, ad = r[ai], r[ai + 1]
        if kod == "TR" or norm(ad) == norm("Türkiye"):
            dusen["Türkiye toplamı"] += 1; continue
        if len(kod) != 5:
            dusen[f"bölge/diğer ({kod})"] += 1; continue
        p_ad = mnorm.get(norm(ad))
        if p_ad is None:
            dusen[f"eşleşmeyen il adı: {ad}"] += 1
            eslesme.append({"plaka": "", "medas_il": "", "kaynak": "TÜİK veri portalı (tarayıcı CSV)", "kaynak_ad": ad,
                            "kaynak_kod": kod, "eslestirme_yolu": "ad (normalize)", "durum": "UYUMSUZ"})
            continue
        il = p_ad[1]; iller.add(il)
        parcalar = []
        for i in dims:
            c, l = r[i], r[i + 1]
            if c == "_Z" or l.strip() in ("", "-"):
                continue
            if hdr[i] in ("SU_KAYNAK_TUR", "ALICI_ORTAM", "BELEDIYE_NITELIK_SU") or (c == "_T"):
                if c == "_T" and l == "Toplam" and hdr[i] == "BELEDIYE_NITELIK_SU":
                    continue
            parcalar.append(l.strip())
        g = " | ".join(parcalar) + f" [{df_id}]"
        gostergeler.add(g)
        v = r[vi].strip()
        if v.lower() in BOS:
            v = ""
        else:
            v = v.replace(",", ".")  # ondalık virgül -> nokta (yalnız ayraç)
        rows.append(dict(il=il, yil=r[ti], ay="", gosterge=g, deger=v, birim=r[ui + 1].strip(), kaynak_id=f"tuik-{df_id.split(',')[1].lower()}",
                         kaynak_turu="resmi_istatistik", erisim_tarihi=ERISIM, ham_dosya=f"ham/tuik/{fn}", sha256=h,
                         yontem="resmi_tablo", lisans=LISANS, kaynak_gozlem_durumu=r[gi].strip(), kaynak_gizlilik=r[gi2].strip(), _tablo=tablo))
    oz[fn] = {"tablo": tablo, "veri_akisi": f"{df_id},{ver}", "ham_satir": len(data), "il_sayisi": len(iller),
              "gosterge_sayisi": len(gostergeler), "gostergeler": sorted(gostergeler)}

# eşleştirme tablosuna TÜİK satırları
seen = {}
for fp in sorted(glob.glob(f"{HAM}/*DF_SU_ATIKSU*.csv")):
    data = list(csv.reader(open(fp, encoding="utf-8-sig"), delimiter=";")); hdr = data[0]; ai = hdr.index("REF_AREA")
    for r in data[1:]:
        if len(r) > ai + 1 and r[ai] != "TR":
            seen[r[ai]] = r[ai + 1]
for kod, ad in sorted(seen.items()):
    p_ad = mnorm.get(norm(ad))
    if p_ad:
        eslesme.append({"plaka": p_ad[0], "medas_il": p_ad[1], "kaynak": "TÜİK veri portalı (tarayıcı CSV)", "kaynak_ad": ad,
                        "kaynak_kod": kod, "eslestirme_yolu": "ad (normalize)", "durum": "birebir" if ad == p_ad[1] else "yazim_farki"})

empl = f"{CIKTI}/il_eslestirme.csv"
old = [r for r in csv.DictReader(open(empl, encoding="utf-8")) if not r["kaynak"].startswith("TÜİK veri portalı")]
with open(empl, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["plaka","medas_il","kaynak","kaynak_ad","kaynak_kod","eslestirme_yolu","durum"]); w.writeheader()
    w.writerows(sorted(old + eslesme, key=lambda x: (x["kaynak"], int(x["plaka"]) if str(x["plaka"]).isdigit() else 999)))

plaka_of = {v: p for p, v in medas.items()}
rows.sort(key=lambda r: (plaka_of[r["il"]], r["gosterge"]))
with open(f"{CIKTI}/su_tuik_il.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS + EK, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

rap = {"satir": len(rows), "dosya": {k: {kk: vv for kk, vv in v.items() if kk != "gostergeler"} for k, v in oz.items()},
       "dosya_basina_satir": Counter(r["_tablo"] for r in rows),
       "bos_deger": sum(1 for r in rows if r["deger"] == ""), "sifir_deger": sum(1 for r in rows if r["deger"] == "0"),
       "dusen": dusen, "il_sayisi": len(set(r["il"] for r in rows)), "yillar": Counter(r["yil"] for r in rows),
       "gosterge_sayisi": len(set(r["gosterge"] for r in rows)),
       "tuik_eslesme": Counter(e["durum"] for e in eslesme),
       "gozlem_durumu": Counter(r["kaynak_gozlem_durumu"] for r in rows), "gizlilik": Counter(r["kaynak_gizlilik"] for r in rows),
       "anahtar_yinelenen": sum(v - 1 for v in Counter((r["il"], r["yil"], r["gosterge"]) for r in rows).values() if v > 1),
       "gostergeler": {v["tablo"]: v["gostergeler"] for v in oz.values()}}
print(json.dumps(rap, ensure_ascii=False, indent=1))
json.dump(rap, open(f"{KOK}/is/tuik_ozet.json", "w"), ensure_ascii=False, indent=1)
