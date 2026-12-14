"""SPB hücre ve standart kayıtlarını depo için sıkıştırılmış CSV'ye, teslim için Parquet + DuckDB'ye yazar.
Kullanım: python3 -I spb_disa_aktar.py <hucre.json> <std.json> <std_rapor.json> <uretici_dizini> <teslim_dizini>"""
import sys, json, csv, gzip, re, os, collections, hashlib
import pyarrow as pa, pyarrow.parquet as pq, duckdb
hp, sp, rp, ud, td = sys.argv[1:6]
H = json.load(open(hp, encoding="utf-8")); S = json.load(open(sp, encoding="utf-8")); RAP = json.load(open(rp, encoding="utf-8"))
akt = {tuple(o["hucre"]): o["sayfa"] for o in S}
def birincil(k):
    if not k:
        return "Belirtilmemiş (tabloda kaynak satırı yok)"
    m = re.search(r"Kaynak\s*:?\s*(.*)", k, re.S)
    t = (m.group(1) if m else k).strip()
    t = re.split(r"\(\s*Erişim|Erişim [Tt]arihi|\*", t)[0].strip(" ,.;")
    t = re.sub(r"^Tablo altı kaynak satırı:\s*", "", t).strip("() ")
    return t or "Belirtilmemiş (kaynak satırı boş)"
HC = ["belge", "tablo", "tablo_basligi", "pdf_sayfa", "satir", "sutun", "satir_etiketi", "sutun_basligi", "belgedeki_yazim", "sayi", "yil",
      "belge_ici_kaynak", "birincil_kaynak_belgeye_gore", "projeksiyon", "dogrulama", "sutun_denetimi", "uyarilar", "yapi_uyarilari", "gorsel", "standart_sayfa", "disarida_tablo_nedenleri"]
rows = []
for r in H:
    k = (r["belge"], r["tablo"], r["sayfa"], r["satir"], r["sutun"])
    rap = RAP.get(f"{r['belge']}|{r['tablo']}", {})
    rows.append(dict(belge=r["belge"], tablo=r["tablo"], tablo_basligi=r["tablo_basligi"], pdf_sayfa=r["sayfa"], satir=r["satir"], sutun=r["sutun"],
                     satir_etiketi=r["satir_etiketi"], sutun_basligi=r["sutun_basligi"], belgedeki_yazim=r["belgedeki_yazim"], sayi=r["sayi"],
                     yil=str(r["yil"]) if r["yil"] else None, belge_ici_kaynak=r["belge_ici_kaynak"], birincil_kaynak_belgeye_gore=birincil(r["belge_ici_kaynak"]),
                     projeksiyon=bool(r["projeksiyon"]), dogrulama=r["dogrulama"], sutun_denetimi=r.get("sutun_denetimi"), uyarilar="; ".join(r["uyarilar"]) or None,
                     yapi_uyarilari="; ".join(r["yapi_uyarilari"]) or None, gorsel=r.get("gorsel"), standart_sayfa=akt.get(k),
                     disarida_tablo_nedenleri=None if k in akt else ("; ".join(f"{a} ({b})" for a, b in rap.get("disarida", {}).items()) or None)))
assert sum(1 for x in rows if x["standart_sayfa"]) == len(S), "her standart kayıt bir hücreye bağlanmalı"
SC = ["sayfa", "il", "belge", "tablo", "pdf_sayfa", "hucre_satir", "hucre_sutun", "alanlar_json", "dogrulama", "not_"]
srows = [dict(sayfa=o["sayfa"], il=o["il"], belge=o["belge"], tablo=o["tablo"], pdf_sayfa=o["pdf_sayfa"], hucre_satir=o["hucre"][3], hucre_sutun=o["hucre"][4],
              alanlar_json=json.dumps(o["alanlar"], ensure_ascii=False), dogrulama=o["dogrulama"], not_=o["not_"]) for o in S]
def wcsv(p, cols, rs):
    with gzip.GzipFile(p, "wb", mtime=0) as g:
        with open(os.devnull, "w"): pass
        import io
        t = io.TextIOWrapper(g, encoding="utf-8", newline="")
        w = csv.DictWriter(t, cols); w.writeheader(); w.writerows(rs); t.flush(); t.detach()
wcsv(os.path.join(ud, "spb_hucre.csv.gz"), HC, rows)
wcsv(os.path.join(ud, "spb_std.csv.gz"), SC, srows)
os.makedirs(td, exist_ok=True)
for ad, cols, rs in (("spb_hucre", HC, rows), ("spb_std", SC, srows)):
    tb = pa.Table.from_pylist(rs)
    pq.write_table(tb, os.path.join(td, ad + ".parquet"), compression="zstd")
db = os.path.join(td, "spb.duckdb")
if os.path.exists(db): os.remove(db)
con = duckdb.connect(db)
for ad in ("spb_hucre", "spb_std"):
    con.execute(f"CREATE TABLE {ad} AS SELECT * FROM read_parquet('{os.path.join(td, ad + '.parquet')}')")
print(con.execute("SELECT belge, count(*), count(standart_sayfa) FROM spb_hucre GROUP BY 1 ORDER BY 1").fetchall())
con.close()
print("hücre", len(rows), "standart", len(srows), {p: os.path.getsize(os.path.join(ud, p)) for p in ("spb_hucre.csv.gz", "spb_std.csv.gz")})
