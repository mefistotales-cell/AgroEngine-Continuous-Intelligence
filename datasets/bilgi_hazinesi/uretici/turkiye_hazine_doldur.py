"""Türkiye bilgi hazinesi şablonunu yalnız depodaki kaynaklı verilerle doldurur.
Kural: değer uydurulmaz, hesaplanmaz, dönüştürülmez; boş = bilinmiyor.
Kullanım: python3 -I turkiye_hazine_doldur.py SABLON.xlsx DEPO_KOKU CIKTI.xlsx TEKNO_DENETIMLI.xlsx
"""
import sys, csv, gzip, json, collections, openpyxl
from openpyxl.styles import Font
src, repo, out, tekno = sys.argv[1:5]
P = lambda p: f"{repo}/{p}"
def rd(p):
    f = gzip.open(P(p), "rt", encoding="utf-8") if p.endswith(".gz") else open(P(p), encoding="utf-8")
    return list(csv.DictReader(f))

tpl = openpyxl.load_workbook(src)
H = {ws.title: [c.value for c in ws[1]] for ws in tpl}
seed = [(r[0], r[1]) for r in tpl["Üretim verim"].iter_rows(min_row=2, values_only=True) if r[1]]
KOD = {il: kod for kod, il in seed}

def nk(s):
    s = (s or "").strip().replace("İ", "i").replace("I", "ı").replace("â", "a").replace("Â", "a")
    return s.lower()
NK = {nk(il): il for il in KOD}
NK["hakkari"] = "Hakkâri"; NK["afyon"] = "Afyonkarahisar"; NK["k.maraş"] = "Kahramanmaraş"; NK["ş.urfa"] = "Şanlıurfa"
KOD["Türkiye geneli"] = "00"; NK["türkiye"] = NK["türkiye geneli"] = "Türkiye geneli"
def il_of(s):
    return NK.get(nk(s))
UNMATCHED = collections.Counter()

ROWS = collections.defaultdict(list)
def add(sheet, il, **kv):
    t = il_of(il)
    if t is None:
        UNMATCHED[(sheet, il)] += 1; return
    hdr = H[sheet]; row = [None] * len(hdr)
    row[0] = KOD[t]; row[1] = t
    for k, v in kv.items():
        k = k.replace("_", " ")
        if k not in hdr: raise KeyError((sheet, k))
        row[hdr.index(k)] = v
    ROWS[sheet].append(row)

def num(x):
    if x in (None, ""): return None
    try:
        f = float(x); return int(f) if f.is_integer() else f
    except ValueError: return x

TUIK_LIS = "TÜİK yeniden kullanım (kaynak gösterilerek)"
DOG = "Depoda kaynaklı; AgroEngine işledi (değer kaynaktaki gibi)"

# 1) Üretim verim — TÜİK MEDAS il, tüm yıllar
MEDAS = "https://biruni.tuik.gov.tr/medas/"
U = collections.defaultdict(dict)
for x in rd("datasets/official/medas_il.csv.gz"):
    U[(x["province"], x["product_name"], x["year"], x["group"])][(x["metric"], x["unit"])] = num(x["value"])
for (il, urun, yil, grp), d in U.items():
    meyve = grp.startswith("Meyve")
    akey = ("orchard_area", "Dekar") if meyve else ("sown_area", "Dekar")
    alan = d.get(akey); alan_t = "meyvelik alanı" if meyve else "ekilen alan"
    ver = d.get(("crop_yield", "Kg/Dekar")); vb = "kg/da" if ver is not None else None
    notes = [f"Alan = {alan_t} (TÜİK)."]
    if ver is None and ("crop_yield", "Kg/Meyve Veren Ağaç") in d:
        ver = d[("crop_yield", "Kg/Meyve Veren Ağaç")]; vb = "kg/meyve veren ağaç"
    elif ("crop_yield", "Kg/Meyve Veren Ağaç") in d:
        notes.append(f"Verim kg/meyve veren ağaç: {d[('crop_yield','Kg/Meyve Veren Ağaç')]}.")
    for (m, u), lab in ((("harvested_area", "Dekar"), "hasat alanı (da)"), (("bearing_trees", "Adet Sayısı"), "meyve veren yaşta ağaç (adet)"),
                        (("non_bearing_trees", "Adet Sayısı"), "meyve vermeyen yaşta ağaç (adet)")):
        if (m, u) in d: notes.append(f"{lab}: {d[(m, u)]}.")
    add("Üretim verim", il, İlçe_veya_alt_bölge="İl geneli", Yıl=int(yil), Ürün=urun, Alan=alan, Alan_birimi="da" if alan is not None else None,
        Üretim=d.get(("crop_production", "Ton")), Üretim_birimi="ton" if ("crop_production", "Ton") in d else None, Verim=ver, Verim_birimi=vb,
        Kaynak_URL=MEDAS, Belge_sayfası=f"MEDAS il tablosu: {grp}", Erişim_tarihi="2026-12-08 (depoya giriş)", Kaynak_lisansı=TUIK_LIS,
        Güvenilirlik="Resmî istatistik (TÜİK)", Doğrulama_durumu=DOG, Not=" ".join(notes) + " 0 = TÜİK tablosundaki sıfır.")

# 2) Bitkisel maliyet / Arazi kira — açık maliyet belgeleri (il düzeyi)
cos = json.load(open(P("config/cost_open_sources.json"), encoding="utf-8"))
docs = {d["id"]: d for d in cos["documents"]}
COL = {"seed": "Tohum", "fertilizer": "Gübre", "pesticide": "Mücadele gideri", "diesel": "Mazot", "water_fee": "Sulama",
       "land_rent": "Kira", "harvest": "Hasat", "harvest_haul": "Hasat", "harvest_transport": "Hasat",
       "total_cost": "Toplam maliyet", "total_cost_gross": "Toplam maliyet"}
G = collections.defaultdict(list)
for v in cos["values"]:
    G[(v["document"], v["province"], v.get("district") or "İl geneli", v["crop"], v["period"])].append(v)
for (doc, il, ilce, crop, per), vs in G.items():
    dd = docs[doc]; kv = {}; notes = []
    for v in vs:
        c = COL.get(v["item"])
        if c and v["unit"] == "TL/da" and c.replace(" ", "_") not in kv:
            kv[c.replace(" ", "_")] = v["value"]
        else:
            notes.append(f"{v['item_label']}: «{v['value_text']}» ({v['unit']})")
        if v["item"] == "land_rent":
            add("Arazi kira", il, İlçe_veya_alt_bölge=ilce, Yıl=num(per) if per != "belirtilmedi" else "dönem belirtilmemiş", Ürün=crop,
                Kira=v["value"], Para_birimi="TL", Alan_birimi=v["unit"].split("/")[-1], Kaynak_URL=dd["url"],
                Erişim_tarihi=dd.get("robots_checked"), Kaynak_lisansı="Belirtilmemiş (kaynakta lisans cümlesi yok)",
                Güvenilirlik=f"{dd['label']}; {dd['kind']}", Doğrulama_durumu="Belgede birebir okundu (AgroEngine)",
                Not=f"{dd['publisher']}, {dd['published']}. Alıntı: «{v['quote'][:300]}»")
    if kv: kv.update(Para_birimi="TL", Alan_birimi="da")
    add("Bitkisel maliyet", il, İlçe_veya_alt_bölge=ilce, Yıl=num(per) if per != "belirtilmedi" else "dönem belirtilmemiş", Ürün=crop,
        Kaynak_URL=dd["url"], Erişim_tarihi=dd.get("robots_checked"), Kaynak_lisansı="Belirtilmemiş (kaynakta lisans cümlesi yok)",
        Güvenilirlik=f"{dd['label']}; {dd['kind']}", Doğrulama_durumu="Belgede birebir okundu (AgroEngine)",
        Not=(f"{dd['publisher']}, {dd['published']}. " + ("Şablonda sütunu olmayan ya da birimi uymayan kalemler: " + "; ".join(notes) if notes else "")).strip(), **kv)

# 3) Girdi kullanım — agroengine_hesap miktarları
h = json.load(open(P("config/agroengine_hesap.json"), encoding="utf-8"))
hs = {s["id"]: s for s in h["sources"]}
for q in h["quantities"]:
    s = hs[q["source"]]
    add("Girdi kullanım", s["province"], İlçe_veya_alt_bölge="İl geneli", Yıl=num(q["period"]), Ürün=s["crop"], Girdi=q["item"],
        Miktar=q["value"], Birim=q["unit"], Kaynak_URL=s["url"], Erişim_tarihi=h.get("checked"), Kaynak_lisansı="Belirtilmemiş (dergi makalesi)",
        Güvenilirlik="Hakemli/akademik yayın", Doğrulama_durumu="Belgede birebir okundu (AgroEngine)",
        Not=f"{s['publisher']}. Alıntı: «{q['quote'][:250]}»" + (f" {q['note']}" if q.get("note") else ""))

# 4) Girdi fiyat — il düzeyinde girdi fiyatları (TÜİK il işçi ücretleri dahil)
g = json.load(open(P("config/agroengine_girdi_fiyatlari.json"), encoding="utf-8"))
gd = {d["id"]: d for d in g["documents"]}
for x in g["prices"]:
    reg = x["region"]; ilce = "İl geneli"
    if reg.startswith("Türkiye geneli"):
        ilce = reg[len("Türkiye geneli"):].strip(" ()") or "Türkiye geneli"; reg = "Türkiye geneli"
    if "(" in reg and il_of(reg.split(" (")[0]):
        ilce = reg.split(" (", 1)[1].rstrip(")"); reg = reg.split(" (")[0]
    if not il_of(reg): continue
    d = gd[x["document"]]; tuik = x["id"].startswith("tuik-sdmx")
    add("Girdi fiyat", reg, İlçe_veya_alt_bölge=ilce, Yıl=x["year"], Girdi=x["item"], Fiyat=x["value"],
        Para_birimi="TL" if x["unit"].startswith("TL") else None, Birim=x["unit"], Fiyat_tarihi=str(x["date"]),
        Kaynak_URL=d["url"], Erişim_tarihi=d.get("robots_checked"),
        Kaynak_lisansı=TUIK_LIS if tuik else "Belirtilmemiş (kaynakta lisans cümlesi yok)",
        Güvenilirlik="Resmî istatistik (TÜİK)" if tuik else f"{d['label']}; {d['kind']}",
        Doğrulama_durumu="Belgede birebir okundu (AgroEngine)", Not=(x.get("note") or "") + f" Alıntı: «{x['quote'][:200]}»")

# 5) Ürün fiyat — ticaret borsası bültenleri (birincil kaynak)
for x in rd("datasets/pazar/borsa_fiyatlari.csv"):
    for col, lab in (("en_az", "en az"), ("en_cok", "en çok"), ("ortalama", "ortalama")):
        if x[col] in ("", None): continue
        birim = None if x["birim"] == "kanit_gerekli" else x["birim"]
        add("Ürün fiyat", x["il"], İlçe_veya_alt_bölge="İl geneli", Yıl=int(x["bulten_tarihi"][:4]), Ürün=x["urun_bultendeki"],
            Kalite=f"{x['fiyat_sinifi']} — bültende {lab}", Pazar=f"{x['kurum']} (bülten {x['bulten_tarihi']})", Fiyat=num(x[col]), Para_birimi=x["para_birimi"], Birim=birim,
            Kaynak_URL=x["kaynak_url"], Belge_sayfası=f"Bülten tarihi {x['bulten_tarihi']}; SHA-256 {x['kaynak_sha256'][:16]}…",
            Erişim_tarihi=x["erisim_tarihi"], Kaynak_lisansı="Belirtilmemiş (kurum bülteni)", Güvenilirlik="Birincil kaynak (resmî kurum bülteni)",
            Doğrulama_durumu="Birincil kaynakta okundu", Not=f"Bültendeki metin: «{x['deger_metni']}». {x['aciklama']}".strip())

# 6) Meteoroloji istasyon
TAGEM_URL = "doğrulanmadı (TAGEM–DSİ 2017 PDF, editör yüklemesi; SHA-256 1c3033d3…)"
TAGEM_LIS = "Doğrulanmadı (kamu kurumu yayını; metinde lisans cümlesi yok)"
for x in rd("datasets/ekim/tagem_dsi_2017_istasyonlar.csv"):
    add("Meteoroloji istasyon", x["il"], İlçe_veya_alt_bölge=x["istasyon"], İstasyon_kodu=x["istasyon_no"], Ad=x["istasyon"],
        Enlem=num(x["enlem"]), Boylam=num(x["boylam"]), Rakım=num(x["rakim_m"]), Tür="Rehber istasyonu (TAGEM–DSİ 2017)",
        Kaynak_URL=TAGEM_URL, Belge_sayfası="Bölüm 6–8 istasyon listesi", Erişim_tarihi="2026-12-10", Kaynak_lisansı=TAGEM_LIS,
        Güvenilirlik="Resmî kurum yayını", Doğrulama_durumu=DOG + "; yayın adresi doğrulanmadı", Not=f"İklim bölgesi kodu {x['bolge_kodu']}. Rakım birimi m.")
NOAA_URL = "https://registry.opendata.aws/noaa-ghcn/"
NOAA_LIS = "ABD kamu verisi; NOAA kullanım koşulları (WMO Res. 40 koşulları doğrulanmadı)"
for x in rd("datasets/iklim/noaa_ghcn_istasyon.csv"):
    add("Meteoroloji istasyon", x["il"], İlçe_veya_alt_bölge=x["ad"], İstasyon_kodu=x["istasyon"], Ad=x["ad"], Enlem=num(x["enlem"]),
        Boylam=num(x["boylam"]), Rakım=num(x["rakim_m"]), Tür="NOAA GHCN-Daily istasyonu", Kaynak_URL=NOAA_URL,
        Erişim_tarihi="2026-12-09 (depoya giriş)", Kaynak_lisansı=NOAA_LIS, Güvenilirlik="Ölçüm (istasyon)", Doğrulama_durumu=DOG,
        Not=f"WMO {x['wmo']}. İl ataması: {x['il_yontemi']}. 2015–2025 gün sayısı {x['gun_2015_2025']}; son tarih {x['son_tarih'] or 'yok'}.")

# 7) Günlük iklim — NOAA GHCN-Daily 2015–2025
ist = {x["istasyon"]: x["ad"] for x in rd("datasets/iklim/noaa_ghcn_istasyon.csv")}
for x in rd("datasets/iklim/noaa_ghcn_gunluk_2015_2025.csv.gz"):
    add("Günlük iklim", x["il"], İlçe_veya_alt_bölge=ist.get(x["istasyon"]), Yıl=int(x["tarih"][:4]), İstasyon_kodu=x["istasyon"], Tarih=x["tarih"],
        Tmin_C=num(x["tmin_c"]), Tmax_C=num(x["tmax_c"]), Tort_C=num(x["tavg_c"]), Yağış_mm=num(x["yagis_mm"]),
        Kaynak_URL=NOAA_URL, Erişim_tarihi="2026-12-09 (depoya giriş)", Kaynak_lisansı=NOAA_LIS, Güvenilirlik="Ölçüm (istasyon)", Doğrulama_durumu=DOG)

# 8) İklim karşılaştırma
for x in rd("datasets/iklim/et0_istasyon_karsilastirma_tagem_dsi.csv"):
    add("İklim karşılaştırma", x["il"], İlçe_veya_alt_bölge=x["istasyon"], Değişken="Yıllık ET0", Dönem="rehber dönemi / AgERA5 1985–2014",
        Kaynak_A="TAGEM–DSİ 2017 rehberi (istasyon)", Değer_A=num(x["rehber_et0_mm_yil"]), Kaynak_B="AgERA5 tek hücre (istasyon konumu)",
        Değer_B=num(x["agera5_tek_hucre_mm_yil_1985_2014"]), Birim="mm/yıl", Sapma=num(x["sapma_tek_hucre_yuzde"]), Ağırlık_yöntemi="tek hücre",
        Kaynak_URL="https://doi.org/10.24381/cds.6c68c9bb", Erişim_tarihi="2026-12-10 (depoya giriş)", Kaynak_lisansı="AgERA5: CC-BY; rehber: doğrulanmadı",
        Güvenilirlik="Rehber değeri / model türevi karşılaştırması", Doğrulama_durumu=DOG,
        Not=f"Sapma yüzde, depodaki hesap (tek hücre). AgERA5 il ortalaması 1985–2014: {x['agera5_il_ortalamasi_mm_yil_1985_2014']} mm/yıl.")
A = {(x["il"], x["yil"]): x for x in rd("datasets/iklim/agera5_il_yillik.csv.gz")}
for x in rd("datasets/iklim/era5land_il_yillik.csv.gz"):
    if x["agirlik"] != "alan": continue
    a = A.get((x["il"], x["yil"]))
    if not a: continue
    for deg, ca, cb, b in (("Yıllık toplam yağış", "yagis_toplam_mm", "yagis_toplam_mm", "mm"), ("Yıllık ortalama sıcaklık", "tmean_ort_c", "t2m_ort_c", "°C")):
        add("İklim karşılaştırma", x["il"], İlçe_veya_alt_bölge="İl geneli", Yıl=int(x["yil"]), Değişken=deg, Dönem=x["yil"],
            Kaynak_A="Copernicus AgERA5 v2.0 (il ortalaması)", Değer_A=num(a[ca]), Kaynak_B="ERA5-Land (il alanı ağırlıklı)", Değer_B=num(x[cb]),
            Birim=b, Ağırlık_yöntemi="AgERA5: depodaki il ortalaması; ERA5-Land: alan ağırlıklı",
            Kaynak_URL="https://doi.org/10.24381/cds.6c68c9bb ; https://doi.org/10.24381/cds.e2161bac", Erişim_tarihi="2026-12-09 / 2026-12-11 (depoya giriş)",
            Kaynak_lisansı="CC BY 4.0 (Copernicus)", Güvenilirlik="Model / yeniden analiz türevi (ölçüm değil)", Doğrulama_durumu=DOG,
            Not="Sapma hesaplanmadı (iki kaynak değeri olduğu gibi).")

# 9) Ürün alan maskesi — ESA WorldCover 2021
for x in rd("datasets/iklim/worldcover_il_tarim_alani.csv"):
    add("Ürün alan maskesi", x["il"], İlçe_veya_alt_bölge="İl geneli", Yıl=2021, Ürün="Tüm ekili alan (WorldCover sınıf 40 Cropland)",
        Raster_adresi="esa-worldcover.s3.eu-central-1.amazonaws.com (v200, 19 karo)", Çözünürlük="10 m", Alan=num(x["tarim_alani_km2"]), Birim="km²",
        Sınıflama_yöntemi="ESA WorldCover 2021 v200 sınıf 40", Kaynak_URL="https://doi.org/10.5281/zenodo.7254221",
        Erişim_tarihi="2026-12-09 (depoya giriş)", Kaynak_lisansı="CC BY 4.0", Güvenilirlik="Uydu sınıflaması (ürün ayrımı yok)", Doğrulama_durumu=DOG,
        Not=f"İl alanı {x['il_alani_km2']} km², geçerli piksel alanı {x['worldcover_gecerli_km2']} km², tarım payı {x['tarim_payi']} (depodaki hesap). Ürün bazlı maske değildir.")

# 10) Su altyapısı — DSİ 2024 istatistikleri ve TÜİK 2001 Genel Tarım Sayımı
for x in rd("datasets/su_toprak/dsi_su_kaynaklari_2024.csv.gz"):
    gs = x["gosterge"]
    if x["birim"] != "ha" or not ("ulama" in gs) or x["deger"] in ("", None): continue
    add("Su altyapısı", x["il"], İlçe_veya_alt_bölge="İl geneli", Yıl=num(x["yil"]), Tesis=gs, Sulanan_alan=num(x["deger"]), Alan_birimi="ha",
        Kaynak_URL="doğrulanmadı (dsi.gov.tr istatistik dosyası, editör elle indirdi)", Belge_sayfası=x["ham_dosya"].split("/")[-1],
        Erişim_tarihi=x["erisim_tarihi"], Kaynak_lisansı=x["lisans"], Güvenilirlik="Resmî istatistik (DSİ)", Doğrulama_durumu=DOG + "; SHA-256 indirme listesiyle uyuştu",
        Not=(f"Depo düzeltmesi: {x['duzeltme']}" if x.get("duzeltme") else None))
for x in rd("datasets/su_toprak/tuik_sulama_il_2001.csv.gz"):
    if "Sulanan alan" not in x["gosterge"] or x["deger"] in ("", None): continue
    add("Su altyapısı", x["il"], İlçe_veya_alt_bölge="İl geneli", Yıl=num(x["yil"]), Tesis=x["gosterge"], Sulanan_alan=num(x["deger"]), Alan_birimi=x["birim"],
        Kaynak_URL="doğrulanmadı (TÜİK 2001 Genel Tarım Sayımı tablosu, depoda ham dosya)", Belge_sayfası=x["ham_dosya"].split("/")[-1],
        Erişim_tarihi=x["erisim_tarihi"], Kaynak_lisansı=x["lisans"], Güvenilirlik="Resmî istatistik (TÜİK sayım)", Doğrulama_durumu=DOG,
        Not="DİKKAT: 2001 sayım değeri, güncel değil.")

# 11) Sulama ihtiyacı — TAGEM–DSİ 2017 istasyon × ürün ETc yıllık toplamı
eto = {(x["bolge_no"], x["istasyon"]): x for x in rd("datasets/ekim/tagem_dsi_2017_eto_dekad_mm.csv")}
kc = {(x["bolge_no"], x["istasyon"], x["urun"].lower()): x for x in rd("datasets/ekim/tagem_dsi_2017_kc.csv.gz")}
for x in rd("datasets/ekim/tagem_dsi_2017_etc_dekad_mm.csv.gz"):
    e = eto.get((x["bolge_no"], x["istasyon"])); k = kc.get((x["bolge_no"], x["istasyon"], x["urun"].lower()))
    notes = [f"İklim bölgesi: {x['bolge']}."]
    if k: notes.append(f"Kc (rehber, s. {k['sayfa']}): başlangıç {k['kc1']}, orta {k['kc3']}, son {k['kc4']}.")
    if e: notes.append(f"ET0 yıllık toplamı rehber s. {e['sayfa']}.")
    add("Sulama ihtiyacı", x["il"], İlçe_veya_alt_bölge=x["istasyon"], Ürün=x["urun"], Dönem="Yıllık toplam (dekadlık değerlerin rehberdeki toplamı)",
        ET0_mm=num(e["toplam"]) if e else None, ETc_mm=num(x["toplam"]), Yöntem="TAGEM–DSİ 2017 rehberi (FAO Penman-Monteith tabanlı)",
        Kaynak_URL=TAGEM_URL, Belge_sayfası=f"s. {x['sayfa']}", Erişim_tarihi="2026-12-10", Kaynak_lisansı=TAGEM_LIS,
        Güvenilirlik="Resmî kurum rehberi", Doğrulama_durumu=DOG + "; yayın adresi doğrulanmadı", Not=" ".join(notes))

# 12) Ekim hasat — rehberdeki bölge ekim dönemleri; bölgeye istasyonu olan il
ist_b = collections.defaultdict(set)
for x in rd("datasets/ekim/tagem_dsi_2017_istasyonlar.csv"):
    ist_b[x["bolge_kodu"]].add((x["il"], x["istasyon"]))
for x in rd("datasets/ekim/tagem_dsi_2017_ekim_donemleri.csv"):
    by = collections.defaultdict(list)
    for il, s in ist_b.get(x["bolge_kodu"], ()): by[il].append(s)
    for il, ss in by.items():
        add("Ekim hasat", il, İlçe_veya_alt_bölge=f"İklim bölgesi {x['bolge_kodu']} ({x['bolge']})", Ürün=x["urun"],
            Ekim_başlangıç=f"{x['ekim_ay']}. ay, {x['ekim_dilim']}. on gün", Kaynak_URL=TAGEM_URL, Belge_sayfası="Bölüm 7 ekim-dikim dönemleri",
            Erişim_tarihi="2026-12-10", Kaynak_lisansı=TAGEM_LIS, Güvenilirlik="Resmî kurum rehberi (bölge değeri)",
            Doğrulama_durumu=DOG + "; yayın adresi doğrulanmadı",
            Not=f"Bölge değeri, il gözlemi değil. Bu ildeki rehber istasyonları: {', '.join(sorted(ss))}. Gelişme dönemleri (gün): {x['donem1_gun']}/{x['donem2_gun']}/{x['donem3_gun']}/{x['donem4_gun']}; vejetasyon {x['vejetasyon_gun']} gün. Hasat tarihi rehberde verilmiyor.")

# 13) Teknoloji saha — DergiPark makaleleriyle denetlenmiş saha denemeleri
tw = openpyxl.load_workbook(tekno)["Saha denemeleri"]
th = [c.value for c in tw[1]]
def fmtv(v): return str(v).replace(".", ",") if v is not None else None
for r in tw.iter_rows(min_row=2, values_only=True):
    d = dict(zip(th, r))
    if d["Kontrol sonucu"] is None and d["Deneme sonucu"] is None: continue
    kon = d["Kontrol grubu"] + (f": {fmtv(d['Kontrol sonucu'])} {d['Birim']}" if d["Kontrol sonucu"] is not None and d["Deneme ID"] != "DEN-013" else "")
    uyg = d["Deneme grubu"] + (f": {fmtv(d['Deneme sonucu'])} {d['Birim']}" if d["Deneme sonucu"] is not None else "")
    add("Teknoloji saha", d["İl"], İlçe_veya_alt_bölge=d["İlçe"], Yıl=d["Yıl"], Teknoloji=d["Deneme grubu"], Ürün_veya_tür=d["Ürün"],
        Kontrol=kon, Uygulama=uyg, Örneklem=d["Örneklem"], Kaynak_URL=d["Kaynak URL"], Erişim_tarihi="2026-12-12",
        Kaynak_lisansı="Açık erişim (DergiPark); lisans türü makale sayfasında doğrulanmalı", Güvenilirlik="Hakemli makale",
        Doğrulama_durumu="Makale metninde birebir okundu (AgroEngine, 2026-12-12)",
        Not=f"{d['Deneme ID']} / {d['Teknoloji ID']}. Ölçüt: {d['Ölçüt']}. {d['AgroEngine denetimi']} Tasarruf/değişim yüzdeleri hesaplanmadı.")


# 14) Türkiye geneli ve hayvancılık kayıtları (tahmin/model bayraklı değerler hariç)
UFE = "https://nsiws.tuik.gov.tr/rest/data/TR,DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2,1.0/all?startPeriod=2019"
for x in rd("datasets/pazar/tuik_uretici_fiyat_aylik.csv"):
    if x["deger"] in ("", None): continue
    add("Ürün fiyat", "Türkiye", İlçe_veya_alt_bölge="Türkiye geneli", Yıl=int(x["donem"][:4]), Ürün=x["madde_adi"], Kalite=f"TÜİK madde {x['madde_kodu']}",
        Pazar=f"Üretici fiyatı (aylık ortalama, dönem {x['donem']})", Fiyat=num(x["deger"]), Para_birimi="TL", Birim=x["birim"], Kaynak_URL=UFE, Belge_sayfası=f"Dönem {x['donem']}",
        Kaynak_lisansı=TUIK_LIS, Güvenilirlik="Resmî istatistik (TÜİK)", Doğrulama_durumu=DOG,
        Not=" ".join(t for t in (f"Dönem {x['donem']}.", x["eslesme_notu"], f"Gözlem durumu: {x['gozlem_durumu']}" if x["gozlem_durumu"] else "") if t))
HV = [json.loads(l) for l in open(P("datasets/hayvancilik/kayitlar.jsonl"), encoding="utf-8")]
HV = [x for x in HV if x["ulke"] == "Türkiye" and x["olcum_turu"] not in ("tahmin", "model")]
def hv_ortak(x):
    return dict(Kaynak_URL=x["kaynak_url"], Erişim_tarihi=x["erisim_tarihi"], Kaynak_lisansı=x["lisans"],
                Güvenilirlik=f"Kanıt düzeyi {x['kanit_duzeyi']}; ölçüm türü {x['olcum_turu']}; köken {x['koken_id']}",
                Doğrulama_durumu=DOG)
def yil(x):
    import re
    m = re.search(r"(19|20)\d\d", x["donem"]); return int(m.group(0)) if m else x["donem"]
def hnot(x):
    return " ".join(t for t in (f"Dönem: {x['donem']}.", x["yontem"], f"Alıntı: «{x['alinti'][:200]}»" if x["alinti"] else "", x["aciklama"]) if t)
AKIS = {"fao_ihracat_deger": ("İhracat", "Değer"), "fao_ihracat_miktar": ("İhracat", "Miktar"), "fao_ithalat_deger": ("İthalat", "Değer"), "fao_ithalat_miktar": ("İthalat", "Miktar")}
USK = collections.defaultdict(dict)
for x in HV:
    gs = x["gosterge"]; v = num(x["deger"]); il = x["il"] or "Türkiye"
    if gs in ("fao_uretim", "fao_verim"):
        kv = dict(Üretim=v, Üretim_birimi=x["birim"]) if gs == "fao_uretim" else dict(Verim=v, Verim_birimi=x["birim"])
        add("Üretim verim", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Ürün=f"{x['kalem']} ({x['tur']})", Not=hnot(x), **kv, **hv_ortak(x))
    elif gs in AKIS:
        a, c = AKIS[gs]
        kv = {c: v, ("Birim" if c == "Miktar" else "Para_birimi"): x["birim"]}
        add("Ticaret", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Ürün=x["kalem"], Partner_ülke="Dünya (toplam)", Akış=a, Not=hnot(x), **kv, **hv_ortak(x))
    elif gs == "fao_uretici_fiyat_endeksi":
        add("Fiyat endeksi", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Endeks=f"FAO üretici fiyat endeksi — {x['kalem']}", Baz_yıl="2014-2016",
            Değer=v, Seri_kodu="FAOSTAT PP", Not=hnot(x), **hv_ortak(x))
    elif gs in ("fao_uretici_fiyat_lcu", "fao_uretici_fiyat_usd"):
        add("Ürün fiyat", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Ürün=x["kalem"], Pazar="Üretici fiyatı (FAOSTAT, yıllık)", Fiyat=v,
            Para_birimi="TL (yerel para, LCU)" if gs.endswith("lcu") else "USD", Birim=x["birim"], Not=hnot(x), **hv_ortak(x))
    elif gs in ("yem_fiyati", "sut_yemi_fiyati"):
        add("Girdi fiyat", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Girdi=x["kalem"], Fiyat=v, Para_birimi="TL" if x["birim"].startswith("TL") else None,
            Birim=x["birim"], Fiyat_tarihi=x["donem"], Not=hnot(x), **hv_ortak(x))
    elif gs.startswith("il_") or gs == "karma_yem_uretim":
        add("Girdi kullanım", il, İlçe_veya_alt_bölge="İl geneli" if x["il"] else "Türkiye geneli", Yıl=yil(x), Ürün="Hayvancılık (karma yem)",
            Girdi=f"Karma yem üretimi — {x['kalem']}", Miktar=v, Birim=x["birim"],
            Not="DİKKAT: ildeki karma yem ÜRETİMİ (fabrika çıkışı), çiftlik kullanımı değil. " + hnot(x), **hv_ortak(x))
    elif gs == "cig_sut_tavsiye_fiyati":
        add("Hayvancılık maliyet", il, İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Tür="Sığır", Üretim_sistemi=f"Süt (çiğ süt tavsiye fiyatı, dönem {x.get('donem') or 'belirtilmemiş'})", Satış_fiyatı=v, Para_birimi="TL",
            Not=f"Birim {x['birim']}; çiğ süt TAVSİYE fiyatı. " + hnot(x), **hv_ortak(x))
    elif gs in ("litre_maliyeti", "yem_gideri_tl_gun", "diger_gider_tl_gun", "sut_verimi_lt_gun", "gelir_tl_gun"):
        USK[(x["kaynak_url"], x["donem"])][gs] = x
    else:
        UNMATCHED[("kullanılmadı", gs)] += 1
for (url, donem), d in USK.items():
    x0 = next(iter(d.values()))
    kv = {}
    if "litre_maliyeti" in d: kv["Toplam_maliyet"] = num(d["litre_maliyeti"]["deger"])
    if "yem_gideri_tl_gun" in d: kv["Yem"] = num(d["yem_gideri_tl_gun"]["deger"])
    if "sut_verimi_lt_gun" in d: kv["Üretim_miktarı"] = num(d["sut_verimi_lt_gun"]["deger"])
    birim = "; ".join(f"{k}: {v['deger']} {v['birim']} («{v['alinti'][:80]}»)" for k, v in d.items())
    add("Hayvancılık maliyet", "Türkiye", İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x0), Tür="Sığır", Irk="Holstein (USK kabulü)", Üretim_sistemi=f"Süt, 10 baş ve üzeri (dönem {donem})",
        Para_birimi="TL", Not=f"Birimler farklı: Toplam maliyet TL/L, Yem TL/gün, Üretim miktarı L/gün. USK değerleri: {birim}. {x0['yontem']}", **kv, **hv_ortak(x0))
    if "sut_verimi_lt_gun" in d:
        add("Hayvan performans", "Türkiye", İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x0), Tür="Sığır", Irk="Holstein (USK kabulü)", Üretim_sistemi="Süt",
            Süt_miktarı=num(d["sut_verimi_lt_gun"]["deger"]), Birim=d["sut_verimi_lt_gun"]["birim"], Dönem=donem, Not="USK maliyet hesabındaki kabul değeri. " + x0["yontem"], **hv_ortak(x0))

# 15) Yem besin — makale ölçümleri (ortalama sütunu kaynaktaki gibi)
PCOL = {("KM", "%"): "Kuru madde yüzde", ("HP", "%"): "Ham protein yüzde", ("NDF", "%"): "NDF yüzde", ("ADF", "%"): "ADF yüzde",
        ("HY", "%"): "Ham yağ yüzde", ("HK", "%"): "Kül yüzde"}
YB = collections.defaultdict(list)
for x in rd("datasets/hayvancilik/yem_besin_degerleri.csv"):
    YB[(x["il"], x["yem_adi"], x["cesit_islem"], x["yer"], x["donem"], x["url"])].append(x)
for (il, ad, ces, yer, donem, url), xs in YB.items():
    kv = {}; notes = []
    for x in xs:
        c = PCOL.get((x["parametre"], x["birim"]))
        if c and c.replace(" ", "_") not in kv: kv[c.replace(" ", "_")] = num(x["ortalama"])
        else: notes.append(f"{x['parametre']} {x['ortalama']} {x['birim']}")
    x0 = xs[0]
    add("Yem besin", il or "Türkiye", İlçe_veya_alt_bölge=yer or ("İl geneli" if il else "Türkiye geneli"), Yıl=x0["donem"], Yem_maddesi=ad + (f" ({ces})" if ces else ""),
        Analiz_bazı=x0["temel"], Kaynak_URL=url, Belge_sayfası=x0["sayfa_tablo"], Erişim_tarihi=x0["erisim_tarihi"], Kaynak_lisansı=x0["lisans"],
        Güvenilirlik=f"Hakemli/akademik ölçüm; n={x0['n'] or 'belirtilmemiş'}", Doğrulama_durumu="Belgede birebir okundu (AgroEngine)",
        Not=f"{x0['kaynak_kunye'][:200]}. Değerler kaynaktaki ortalama. Yöntem: {x0['yontem']}." + (" Şablonda sütunu olmayan / birimi uymayan: " + "; ".join(notes) if notes else ""), **kv)


# 16) Editörün 12 Aralık'ta yüklediği belgeler (birebir değerler)
import importlib.util, os
_sp = importlib.util.spec_from_file_location("belge_ekleri", os.path.join(os.path.dirname(os.path.abspath(__file__)), "belge_ekleri.py"))
B = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B)
YUK = "2026-12-12 (editör yüklemesi)"
hy = B.HATAY
for g_, v, u, n, sf in B.HATAY_GIRDI:
    add("Girdi kullanım", "Hatay", İlçe_veya_alt_bölge="7 ilçe anket örneklemi", Yıl="belirtilmedi (anket; ÇKS 2021 çerçevesi)", Ürün="Buğday", Girdi=g_, Miktar=v, Birim=u,
        Kaynak_URL=hy["url"], Belge_sayfası=sf, Erişim_tarihi=YUK, Kaynak_lisansı=hy["lis"], Güvenilirlik=f"Hakemli makale, anket ortalaması (N={n})",
        Doğrulama_durumu="Makale metninde birebir okundu (AgroEngine)", Not=f"{hy['kunye']}. {hy['orn']}. N={n}: değeri bildiren işletme sayısı; ortalama yalnız bu işletmelere aittir.")
add("Üretim verim", "Hatay", İlçe_veya_alt_bölge="7 ilçe anket örneklemi", Yıl="belirtilmedi (anket)", Ürün="Buğday", Alan=16539, Alan_birimi="da", Verim=555, Verim_birimi="kg/da",
    Kaynak_URL=hy["url"], Belge_sayfası="Çizelge 7, s.611", Erişim_tarihi=YUK, Kaynak_lisansı=hy["lis"], Güvenilirlik="Hakemli makale, anket (N=104)",
    Doğrulama_durumu="Makale metninde birebir okundu (AgroEngine)", Not=f"{hy['kunye']}. Alan = 104 işletmenin toplam buğday alanı; verim anket ortalaması (en düşük 200, en yüksek 837).")
for ilce, a, u in B.HATAY_ILCE_2021:
    add("Üretim verim", "Hatay", İlçe_veya_alt_bölge=ilce, Yıl=2021, Ürün="Buğday", Alan=a, Alan_birimi="da", Üretim=u, Üretim_birimi="ton",
        Kaynak_URL=hy["url"], Belge_sayfası="Çizelge 4, s.610 (kaynak: TÜİK 2022)", Erişim_tarihi=YUK, Kaynak_lisansı=hy["lis"], Güvenilirlik="Resmî istatistik (makale aktarımı, ikincil)",
        Doğrulama_durumu="Makale metninde birebir okundu (AgroEngine)", Not="İlçe değeri; TÜİK'in makaledeki aktarımı. TÜİK'te doğrudan karşılaştırılmadı.")
for ur, a23, a24, u23, u24 in B.CORUM_T3:
    for y_, a_, u_ in ((2023, a23, u23), (2024, a24, u24)):
        add("Üretim verim", "Çorum", İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Ürün=ur, Alan=a_, Alan_birimi="ha (tablo başlığındaki birim)", Üretim=u_, Üretim_birimi="ton",
            Kaynak_URL=B.CORUM["url"], Belge_sayfası="Tablo 3, s.29", Erişim_tarihi=YUK, Kaynak_lisansı=B.CORUM["lis"], Güvenilirlik="Resmî kurum raporu (il müdürlüğü)",
            Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı",
            Not="DİKKAT: tablo alanı 'ha' diye veriyor; TÜİK MEDAS dekar değerleriyle karşılaştırılmadı, birim dönüştürülmedi.")
for il, src, rows in (("Çorum", B.CORUM, B.CORUM_DESTEK), ("Gümüşhane", B.GUM, B.GUM_DESTEK)):
    for y_, prog, uyg, tut, sf, nt in rows:
        add("Destek politika", il, İlçe_veya_alt_bölge="İl geneli", Yıl=y_ if y_ else "tabloda yazmıyor", Program=prog, Uygunluk=uyg, Tutar=tut,
            Para_birimi="TL" if tut is not None else None, Birim="il toplamı (TL)" if tut is not None else None, Kaynak_URL=src["url"], Belge_sayfası=sf,
            Erişim_tarihi=YUK, Kaynak_lisansı=src["lis"], Güvenilirlik="Resmî kurum raporu (il müdürlüğü)", Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı", Not=nt)
for ilce, pol, sep, dp, tp, sb in B.GUM_TARSIM:
    add("Destek politika", "Gümüşhane", İlçe_veya_alt_bölge=ilce if ilce != "Toplam" else "İl toplamı", Yıl=2025, Program="TARSİM devlet prim desteği", Uygunluk=f"{pol} poliçe",
        Tutar=dp, Para_birimi="TL", Birim="ilçe toplamı (TL)", Kaynak_URL=B.GUM["url"], Belge_sayfası="Tablo 25, s.35", Erişim_tarihi=YUK, Kaynak_lisansı=B.GUM["lis"],
        Güvenilirlik="Resmî kurum raporu (il müdürlüğü)", Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı",
        Not=f"Sigortalı ettiren primi {sep} TL, toplam prim {tp} TL, sigorta bedeli {sb} TL. 2025 sezonunda ödenen tazminat 7.851.708 TL (Tablo 26).")
add("Arazi kira", "Gümüşhane", İlçe_veya_alt_bölge="68 yayla (mera)", Yıl=2025, Ürün="Mera/yayla otlatma", Arazi_türü="Mera (yayla) kiralama", Para_birimi="TL", Alan_birimi="da",
    Kaynak_URL=B.GUM["url"], Belge_sayfası="s.38 (12.6)", Erişim_tarihi=YUK, Kaynak_lisansı=B.GUM["lis"], Güvenilirlik="Resmî kurum raporu (il müdürlüğü)",
    Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı",
    Not="Belge: 270.209 da alan kiralandı, 36.251 küçükbaş yararlandı, 85 çiftçiye kiralanan alanların bedeli 2.268.750,00 ₺. Dekar başına kira belgede yok; hesaplanmadı.")
for il, y_, ur, v, b, sf, nt in B.URETIM_HAYVANSAL:
    add("Üretim verim", il, İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Ürün=ur, Üretim=v, Üretim_birimi=b, Kaynak_URL=(B.CORUM if il == "Çorum" else B.GUM)["url"],
        Belge_sayfası=sf, Erişim_tarihi=YUK, Kaynak_lisansı=B.CORUM["lis"], Güvenilirlik="Resmî kurum raporu (il müdürlüğü)",
        Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı", Not=nt)
HV_EK_H = ["İl kodu", "İl", "İlçe veya alt bölge", "Yıl", "Tür", "Sayı", "Birim", "Kaynak URL", "Belge sayfası", "Erişim tarihi", "Kaynak lisansı", "Güvenilirlik", "Doğrulama durumu", "Not"]
H["Hayvan varlığı (ek)"] = HV_EK_H
for il, y_, tur, txt, v, sf, nt in B.HAYVAN:
    src = B.CORUM if il == "Çorum" else B.GUM
    add("Hayvan varlığı (ek)", il, İlçe_veya_alt_bölge="İl geneli", Yıl=y_, Tür=tur, Sayı=v, Birim="baş/adet" if v is not None else None, Kaynak_URL=src["url"], Belge_sayfası=sf,
        Erişim_tarihi=YUK, Kaynak_lisansı=src["lis"], Güvenilirlik="Resmî kurum raporu (il müdürlüğü)", Doğrulama_durumu="Belgede birebir okundu; yayın adresi doğrulanmadı",
        Not=(f"Belgedeki yazım: {txt}. " + (nt or "")).strip())
for x in [x for x in HV if x["gosterge"] in ("fao_stok", "fao_sagilan", "fao_kesilen", "fao_yumurtaci")]:
    add("Hayvan varlığı (ek)", x["il"] or "Türkiye", İlçe_veya_alt_bölge="Türkiye geneli", Yıl=yil(x), Tür=f"{x['kalem']} ({x['gosterge'].replace('fao_', '')})",
        Sayı=num(x["deger"]), Birim=x["birim"], Not=hnot(x), **hv_ortak(x))


pr = B.PIRASA; PD = "Belgede birebir okundu; yayın adresi doğrulanmadı"
add("Bitkisel maliyet", "İzmir", İlçe_veya_alt_bölge="Ödemiş, Torbalı, Bayındır, Menemen (27 üretici)", Yıl="2005-2006", Ürün="Pırasa", Para_birimi="YTL", Alan_birimi="da",
    Kaynak_URL=pr["url"], Belge_sayfası="Çizelge 1, 3, 4 (s.154-157)", Erişim_tarihi=YUK, Kaynak_lisansı=pr["lis"], Güvenilirlik="Hakemli makale, anket ortalaması (N=27)",
    Doğrulama_durumu=PD, Not="DİKKAT: 2005-2006 dönemi değerleri, 2026 değil. Para birimi YTL (belgedeki gibi). " + pr["kunye"] + ". " + B.PIRASA_NOT, **B.PIRASA_MALIYET)
for g_, v, u in B.PIRASA_GIRDI:
    add("Girdi kullanım", "İzmir", İlçe_veya_alt_bölge="Ödemiş, Torbalı, Bayındır, Menemen (27 üretici)", Yıl="2005-2006", Ürün="Pırasa", Girdi=g_, Miktar=v, Birim=u,
        Kaynak_URL=pr["url"], Belge_sayfası="Çizelge 2 ve metin (s.154-155)", Erişim_tarihi=YUK, Kaynak_lisansı=pr["lis"], Güvenilirlik="Hakemli makale, anket ortalaması",
        Doğrulama_durumu=PD, Not="DİKKAT: 2005-2006 dönemi değerleri, 2026 değil. " + pr["kunye"] + ". Ticari gübre satırları metinden; kullanan üreticilerin ortalaması olabilir, makale N vermiyor.")
add("Ürün fiyat", "İzmir", İlçe_veya_alt_bölge="Ödemiş, Torbalı, Bayındır, Menemen (27 üretici)", Yıl="2005-2006", Ürün="Pırasa", Kalite="ortalama (en az 0.15, en çok 0.45)",
    Pazar="Üretici eline geçen fiyat", Fiyat=0.35, Para_birimi="YTL", Birim="YTL/kg", Kaynak_URL=pr["url"], Belge_sayfası="Çizelge 1, s.154", Erişim_tarihi=YUK,
    Kaynak_lisansı=pr["lis"], Güvenilirlik="Hakemli makale, anket (N=27)", Doğrulama_durumu=PD, Not="DİKKAT: 2005-2006 dönemi değerleri, 2026 değil. Pazarlama: %59.11 tüccar-komisyoncu, %38.51 fabrika, %2.19 hal, %0.19 semt pazarı.")
add("Üretim verim", "İzmir", İlçe_veya_alt_bölge="Ödemiş, Torbalı, Bayındır, Menemen (27 üretici)", Yıl="2005-2006", Ürün="Pırasa", Alan=42.19, Alan_birimi="da (ortalama işletme pırasa alanı)",
    Verim=3690.74, Verim_birimi="kg/da", Kaynak_URL=pr["url"], Belge_sayfası="Çizelge 1, s.154", Erişim_tarihi=YUK, Kaynak_lisansı=pr["lis"], Güvenilirlik="Hakemli makale, anket (N=27)",
    Doğrulama_durumu=PD, Not="DİKKAT: 2005-2006 dönemi değerleri, 2026 değil. Makale ayrıca İzmir İl Tarım Müdürlüğü 2005 verisiyle il verimini 2633 kg/da, TÜİK 2004 Türkiye verimini 2269 kg/da veriyor.")

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ek2.py"), encoding="utf-8").read())

# --- yaz ---
wb = openpyxl.Workbook(write_only=True)
bold = Font(bold=True)
from openpyxl.cell import WriteOnlyCell
def hdr(ws, vals):
    out = []
    for v in vals:
        c = WriteOnlyCell(ws, value=v); c.font = bold; out.append(c)
    ws.append(out)
NOW = {"Üretim verim", "Bitkisel maliyet", "Arazi kira", "Girdi kullanım", "Girdi fiyat", "Ürün fiyat", "Meteoroloji istasyon", "Günlük iklim",
       "İklim karşılaştırma", "Ürün alan maskesi", "Su altyapısı", "Sulama ihtiyacı", "Ekim hasat", "Teknoloji saha"}
ozet = []
for ws0 in tpl:
    ws = wb.create_sheet(ws0.title)
    if ws0.title == "Kılavuz":
        for r in ws0.iter_rows(values_only=True): ws.append(list(r))
        continue
    hdr(ws, H[ws0.title])
    rows = ROWS.get(ws0.title, [])
    have = {r[1] for r in rows}; n = len(rows)
    for kod, il in [("00", "Türkiye geneli")] * 0 + seed:
        if il not in have:
            rows.append([kod, il] + [None] * (len(H[ws0.title]) - 2))
    rows.sort(key=lambda r: (r[0], str(r[2] or ""), str(r[3] or ""), str(r[4] or "")))
    for r in rows: ws.append(r)
    ozet.append((ws0.title, n, len(have - {"Türkiye geneli"})))
ws = wb.create_sheet("Hayvan varlığı (ek)")
hdr(ws, HV_EK_H)
_r = sorted(ROWS["Hayvan varlığı (ek)"], key=lambda r: (r[0], str(r[3]), str(r[4])))
for r in _r: ws.append(r)
ozet.append(("Hayvan varlığı (ek)", len(_r), len({r[1] for r in _r} - {"Türkiye geneli"})))
ws = wb.create_sheet("Tarım GSYH (ek)")
hdr(ws, GSYH_H)
_r = ROWS["Tarım GSYH (ek)"]
for r in _r: ws.append(r)
ozet.append(("Tarım GSYH (ek)", len(_r), 0))
ws = wb.create_sheet("Tarımsal kredi (ek)")
hdr(ws, KR_H)
_r = sorted(ROWS["Tarımsal kredi (ek)"], key=lambda r: (r[0], str(r[2]), str(r[3]), str(r[4])))
for r in _r: ws.append(r)
ozet.append(("Tarımsal kredi (ek)", len(_r), len({r[1] for r in _r} - {"Türkiye geneli"})))
for _t, _h in list(H.items()):
    if _t.endswith("(ek)") and _t not in ("Hayvan varlığı (ek)", "Tarım GSYH (ek)", "Tarımsal kredi (ek)") and ROWS.get(_t):
        ws = wb.create_sheet(_t[:31])
        hdr(ws, _h)
        _r = sorted(ROWS[_t], key=lambda r: (r[0], str(r[3]), str(r[4]), str(r[5])))
        for r in _r: ws.append(r)
        ozet.append((_t, len(_r), 0))
ac = wb.create_sheet("AgroEngine açıklama")
hdr(ac, ["Sayfa", "Kaynaklı satır", "Verisi olan il", "Açıklama"])
NEDEN = {
 "Hayvancılık maliyet": "Depoda il düzeyinde kaynaklı hayvancılık maliyet kalemi yok (USK süt maliyeti Türkiye geneli, doğrulanmamış aday).",
 "Destek politika": "Depoda il bazlı destek tutarı tablosu yok.", "Ticaret": "Depodaki ticaret verileri ülke düzeyinde; il kırılımı yok.",
 "Fiyat endeksi": "TÜİK tarım ÜFE yalnız Türkiye geneli; il endeksi yok.", "Toprak saha": "Depoda saha numunesi yok; SoilGrids il ortalaması model tahmini olduğu için saha sayfasına konmadı.",
 "Su tarifesi": "Depoda il/tesis bazlı tarife kararı yok.", "Bitki saha denemesi": "Denetlenen 15 saha denemesi teknoloji denemesi olduğu için 'Teknoloji saha' sayfasında (çift kayıt yapılmadı).",
 "Bitki sağlığı": "Depoda il bazlı hastalık/zararlı gözlemi yok.", "Yem besin": "Depodaki yem besin değerleri il bazlı değil.",
 "Hayvan performans": "Depoda il bazlı hayvan performans ölçümü yok.", "Hayvan sağlık": "Depoda il bazlı vaka verisi yok.",
 "Makine ekipman": "Teknoloji/alet dosyası ürün bazlı, il bazlı değil.", "Makine varlığı": "TÜİK il makine varlığı depoda yok (kullanıcı dosyasındaki tablo kaynakla doğrulanmadı).",
 "Bilimsel makale": "Depodaki okuma listelerinde il bilgisi yok.", "Bilimsel bulgu": "İl bağlı bulgu kaydı yok (saha denemeleri ayrı sayfada).",
 "Tez araştırma": "İl bağlı tez kaydı yok.", "ArGe proje": "CORDIS kayıtlarında şehir alanı yok; pilot önerileri gerçek proje değil.",
 "Açık veri model": "İl bağlı değil.", "Kaynak denetim": "Kaynak denetimleri il bağlı değil.", "Veri çelişki": "İl bağlı çelişki kaydı yok.",
 "Bilgi açığı": "Bu açıklama sayfası sayfa düzeyindeki açıkları listeler.", "Türkiye dünya kıyas": "Dünya şablonu doldurulunca yapılacak.",
 "Pilot doğrulama": "Gerçek pilot sonucu yok.", "Yedek denetim": "İl bağlı değil.", "Görsel izin": "İl bağlı değil.",
}
for t, n, k in ozet:
    ac.append([t, n, k, "Dolduruldu." if n else NEDEN.get(t, "Kaynaklı veri yok.")])
ac.append([])
ac.append(["Kurallar", None, None, "Yalnız depodaki ve editörün yüklediği belgelerdeki kaynaklı değerler; hesap, dönüşüm, ortalama, tahmin yok. Boş = bilinmiyor. Verisi olmayan il için boş tohum satırı korunur. Model ürünleri (AgERA5, ERA5-Land, WorldCover) 'ölçüm değil' olarak işaretlidir. Kaynak URL'si doğrulanmayan kayıtlar (TAGEM–DSİ rehberi, DSİ, TÜİK 2001) 'doğrulanmadı' yazar; üretime aktarılmadan önce adres doğrulanmalıdır."])
wb.save(out)
for t, n, k in ozet: print(f"{t:22s} {n:7d} {k:3d}")
print("eşleşmeyen il:", UNMATCHED.most_common(20))
