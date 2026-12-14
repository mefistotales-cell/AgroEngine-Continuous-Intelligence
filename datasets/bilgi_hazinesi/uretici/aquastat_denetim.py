"""AQUASTAT toplu CSV tam denetimi: ülke/M49, gösterge, dönem, birim, kalite (Symbol) kodları, mükerrer, sayı ayrıştırma.
Ham arşiv değiştirilmez; Parquet + DuckDB kopyası ayrı yazılır (ham satırlar, SHA-256 ile).
Kullanım: python3 -I aquastat_denetim.py <aquastat.csv> <zip> <uretici_dizini> <cikti_dizini>"""
import sys, csv, json, hashlib, collections, os
csvp, zipp, ured, outd = sys.argv[1:5]
sys.path.insert(0, ured)
from fao_ek import iso_of  # noqa: E402
import aquastat as AQ  # noqa: E402
import pyarrow as pa, pyarrow.parquet as pq, duckdb  # noqa: E401,E402

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
R = dict(ham_zip_sha256=sha(zipp), ham_csv_sha256=sha(csvp))
rows = list(csv.DictReader(open(csvp, encoding="utf-8-sig")))
R["satir"] = len(rows); R["sutunlar"] = list(rows[0].keys())
ulke = collections.Counter(); m49ad = collections.defaultdict(set); bolge = collections.Counter()
var_birim = collections.defaultdict(collections.Counter); sym = collections.Counter(); symdesc = collections.defaultdict(set)
yil = collections.Counter(); bad_yil = collections.Counter(); bad_val = []; bos = 0; anah = collections.Counter()
var_sym = collections.defaultdict(collections.Counter)
for x in rows:
    m49ad[x["M49"]].add(x["Country"])
    (ulke if iso_of(x["M49"]) else bolge)[x["Country"]] += 1
    var_birim[x["Variable"].strip()][(x["Unit"] or "").strip()] += 1
    s = (x["Symbol"] or "").strip(); sym[s] += 1; symdesc[s].add(x["Symbol Description"]); var_sym[x["Variable"].strip()][s] += 1
    (yil if x["Year"].isdigit() else bad_yil)[x["Year"]] += 1
    if x["Value"] in ("", None): bos += 1
    else:
        try: float(x["Value"])
        except ValueError: bad_val.append(x)
    anah[(x["M49"], x["Variable"].strip(), x["Year"])] += 1
muk = [(k, n) for k, n in anah.items() if n > 1]
R["ulke_sayisi"] = len(ulke); R["bolge_toplami_sayisi"] = len(bolge); R["bolge_toplamlari"] = sorted(bolge)
R["m49_birden_cok_ad"] = {k: sorted(v) for k, v in m49ad.items() if len(v) > 1}
R["gosterge_sayisi"] = len(var_birim)
R["birden_cok_birimli_gosterge"] = {v: dict(c) for v, c in var_birim.items() if len(c) > 1}
R["birimsiz_gosterge"] = sorted(v for v, c in var_birim.items() if "" in c)
R["gosterge_birim"] = {v: list(c)[0] for v, c in var_birim.items() if len(c) == 1}
R["kalite_kodlari"] = {k: dict(say=n, aciklama=sorted(symdesc[k])) for k, n in sym.items()}
R["yil_araligi"] = [min(map(int, yil)), max(map(int, yil))]; R["gecersiz_yil"] = dict(bad_yil)
R["bos_deger"] = bos; R["sayi_olmayan_deger"] = len(bad_val); R["sayi_olmayan_ornek"] = bad_val[:5]
R["mukerrer_anahtar_ulke_gosterge_yil"] = len(muk); R["mukerrer_ornek"] = [list(k) + [n] for k, n in muk[:10]]
# kabul/dışlama (üreticiyle aynı kural)
kab = collections.Counter(); dis = collections.Counter(); tur_kab = 0
for x in rows:
    v, f = x["Value"], (x["Symbol"] or "").strip()
    if v in ("", None): dis["boş değer"] += 1; continue
    if f in ("I", "W") or (f == "E" and not AQ.oran_mi(x["Variable"].strip(), (x["Unit"] or "").strip())) or f not in ("A", "X", "E"):
        dis[f"bayrak {f or '(boş)'}"] += 1; continue
    if not iso_of(x["M49"]): dis["bölge toplamı"] += 1; continue
    kab[f] += 1; tur_kab += x["M49"] == "792"
R["kabul"] = dict(kab); R["kabul_toplam"] = sum(kab.values()); R["disarida"] = dict(dis); R["disarida_toplam"] = sum(dis.values())
R["turkiye_kabul"] = tur_kab; R["turkiye_ham_satir"] = sum(x["M49"] == "792" for x in rows)
assert R["kabul_toplam"] + R["disarida_toplam"] == R["satir"]
os.makedirs(outd, exist_ok=True)
json.dump(R, open(os.path.join(outd, "aquastat_denetim.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# Parquet (ham, değiştirilmemiş metin sütunları + kaynak sha)
cols = {k: [x[k] for x in rows] for k in rows[0]}
t = pa.table(cols).append_column("kaynak_sha256", pa.array([R["ham_csv_sha256"]] * len(rows)))
pq.write_table(t, os.path.join(outd, "aquastat_ham.parquet"), compression="zstd")
pq.write_table(t.filter(pa.compute.equal(t["M49"], "792")), os.path.join(outd, "aquastat_turkiye_ham.parquet"), compression="zstd")
pq.write_table(t.filter(pa.compute.not_equal(t["M49"], "792")), os.path.join(outd, "aquastat_dunya_ham.parquet"), compression="zstd")
dbp = os.path.join(outd, "aquastat.duckdb")
if os.path.exists(dbp): os.remove(dbp)
con = duckdb.connect(dbp)
for ad in ("ham", "turkiye_ham", "dunya_ham"):
    con.execute(f"CREATE TABLE aquastat_{ad} AS SELECT * FROM read_parquet('{os.path.join(outd, 'aquastat_' + ad + '.parquet')}')")
con.close()
print(json.dumps({k: R[k] for k in ("satir", "ulke_sayisi", "bolge_toplami_sayisi", "gosterge_sayisi", "yil_araligi", "bos_deger", "sayi_olmayan_deger",
      "mukerrer_anahtar_ulke_gosterge_yil", "kabul", "kabul_toplam", "disarida", "turkiye_ham_satir", "turkiye_kabul")}, ensure_ascii=False))
print("cok birimli:", R["birden_cok_birimli_gosterge"]); print("m49 cok ad:", R["m49_birden_cok_ad"]); print("kodlar:", {k: v["say"] for k, v in R["kalite_kodlari"].items()})
