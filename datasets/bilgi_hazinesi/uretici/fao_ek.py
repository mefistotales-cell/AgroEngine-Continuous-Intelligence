"""FAOSTAT ek veri setleri (bulks-faostat.fao.org, 12 Aralık 2026 indirmesi) -> hazine satırları.
Kurallar (Türkiye ve Dünya hazinesiyle aynı): değer dönüştürülmez/hesaplanmaz; I (modelle doldurulmuş) hiç girilmez;
E (FAO tahmini) miktar/tutarda girilmez, yalnız FAO'nun türettiği oran, endeks ve bilançoda girilir; model ürünleri
(uydu arazi örtüsü LC, FAO emisyon tahminleri, ILO/FAO modelleri, nüfus projeksiyonu) girilmez. Yıllar 2015-2024.
kayitlar(fao_klasoru) -> (iso3, sayfa, alanlar) üreteci; Ticaret satırlarında miktar ve değer aynı satırdadır.
"""
import csv, io, os, zipfile, collections
import pycountry

YS = range(2015, 2025)
ERS = "2026-12-12 (FAOSTAT toplu indirme, bulks-faostat.fao.org)"
LIS = "FAO istatistik veri tabanı kullanım koşulları (CC BY 4.0 ya da CC BY-NC-SA 3.0 IGO; dosyada yazmıyor, FAOSTAT sayfasından doğrulanmalı)"
DOG = "Toplu CSV'den birebir okundu"
GV = {"A": "resmî rakam (FAO bayrağı A)", "X": "uluslararası kuruluştan alınmış rakam (FAO bayrağı X)",
      "E": "FAO hesaplaması (bayrak E; oran/endeks/bilanço, tahmin miktarı değil)", "B": "seri kırılması (FAO bayrağı B; resmî)"}
ORAN_BIRIM = {"%", "", "kg/ha", "kg/cap", "g/Int$", "ha/cap", "USD_PPP/ha", "LSU/ha", "%LSU", "index"}
ORAN_KELIME = ("share", "per ", "ratio", "index", "growth", "efficiency", "orientation", "per unit", "per capita", "%")
SAY, ATLA = collections.Counter(), collections.Counter()
_iso = {}

GEN_H = ["İlçe veya alt bölge", "Yıl", "Konu", "Gösterge", "Ay", "Değer", "Birim", "Kaynak URL", "Belge sayfası", "Erişim tarihi",
         "Kaynak lisansı", "Güvenilirlik", "Doğrulama durumu", "Not"]
KR_H = ["İlçe veya alt bölge", "Yıl", "Kredi türü", "Tutar", "Birim", "Kaynak URL", "Belge sayfası", "Erişim tarihi", "Kaynak lisansı",
        "Güvenilirlik", "Doğrulama durumu", "Not"]
EK_SAYFA = {"Arazi kullanımı (ek)": GEN_H, "Toprak besin bilançosu (ek)": GEN_H, "Makro ve yatırım (ek)": GEN_H,
            "Nüfus ve istihdam (ek)": GEN_H, "Tarım sayımı (ek)": GEN_H, "Döviz kuru (ek)": GEN_H, "Emisyon (ek)": GEN_H,
            "Ticaret göstergesi (ek)": GEN_H, "Hayvan birimi (ek)": GEN_H, "Kalkınma yardımı (ek)": GEN_H, "Tarımsal kredi (ek)": KR_H}


def iso_of(m49):
    m49 = (m49 or "").strip().strip("'")
    if m49.isdigit():  # AQUASTAT CSV kodu sıfırsız yazar ('4' = Afganistan); pycountry üç haneli ister ('004')
        m49 = m49.zfill(3)
    if m49 not in _iso:
        c = pycountry.countries.get(numeric=m49) if m49 else None
        _iso[m49] = c.alpha_3 if c else None
    return _iso[m49]


def oku(klasor, kod):
    z = zipfile.ZipFile(os.path.join(klasor, kod + ".zip"))
    n = [x for x in z.namelist() if "All_Data" in x and "NOFLAG" not in x and x.endswith(".csv")][0]
    with z.open(n) as fh:
        yield from csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1"))


def sayi(v):
    """Sayıysa sayı; '<100' gibi kaynakta metin yazılan değer aynen metin kalır (dönüştürülmez)."""
    try:
        f = float(v)
    except ValueError:
        return v.strip()
    return int(f) if f.is_integer() else f


def oran_mi(el, unit):
    e = (el or "").lower()
    return unit in ORAN_BIRIM or any(k in e for k in ORAN_KELIME)


def kabul(kod, f, oran, izin=("A", "X")):
    """Bayrak kuralı. oran=True ise E de kabul."""
    if f in izin or (oran and f == "E"):
        return True
    ATLA[(kod, f)] += 1
    return False


def kv(url, sf, y, f, not_=""):
    return dict(Kaynak_URL=url, Belge_sayfası=sf, Erişim_tarihi=ERS, Kaynak_lisansı=LIS, Güvenilirlik="Uluslararası resmî istatistik: " + GV.get(f, f"FAO bayrağı {f}"),
                Doğrulama_durumu=DOG, Not=(f"DİKKAT: {y} değeri, 2026 değil." + (" " + not_ if not_ else "")))


def url(kod):
    return f"https://www.fao.org/faostat/en/#data/{kod}"


def yil(x, k="Year"):
    y = (x.get(k) or "")[:4]
    return int(y) if y.isdigit() else None


def _genel(kod, sayfa, klasor, konu, gosterge, flagizin=("A", "X"), filtre=None, ay=None, yil_ust=2024, alan="Area Code (M49)"):
    for x in oku(klasor, kod):
        y = yil(x)
        if y is None or not (2015 <= y <= yil_ust) or x["Value"] in ("", None):
            continue
        if filtre and not filtre(x):
            continue
        iso = iso_of(x.get(alan))
        if not iso:
            continue
        el, un, f = x.get("Element") or x.get("Indicator") or "", x.get("Unit") or "", x.get("Flag")
        if not kabul(kod, f, oran_mi(el, un), flagizin):
            continue
        SAY[kod] += 1
        yield iso, sayfa, dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Konu=konu(x), Gösterge=gosterge(x), Ay=(x.get(ay) if ay else None),
                              Değer=sayi(x["Value"]), Birim=un or None, **kv(url(kod), f"{kod}, {el}", y, f))


def _ticaret(kod, klasor, etiket, filtre=None, ortak=False, sadece_tur=False):
    T = {}
    for x in oku(klasor, kod):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] in ("", None):
            continue
        el = x["Element"]
        if not (el.startswith("Import") or el.startswith("Export")):
            continue
        iso = iso_of(x.get("Reporter Country Code (M49)") if ortak else x.get("Area Code (M49)"))
        if not iso or (sadece_tur and iso != "TUR"):
            continue
        if filtre and not filtre(x):
            continue
        f = x["Flag"]
        if not kabul(kod, f, False):
            continue
        ak = "İthalat" if el.startswith("Import") else "İhracat"
        par = (x.get("Partner Countries") or "Dünya") if ortak else "Dünya"
        k = (iso, x["Item"], (x.get("Item Code (CPC)") or x.get("Item Code") or "").strip("'"), y, ak, par)
        d = T.setdefault(k, {})
        if "value" in el.lower():
            d["deg"], d["fd"], d["bd"] = sayi(x["Value"]), f, x["Unit"]
        else:
            d["mik"], d["fm"], d["bm"] = sayi(x["Value"]), f, x["Unit"]
    for (iso, item, ic, y, ak, par), d in T.items():
        f = d.get("fm") or d.get("fd")
        deg, bd = d.get("deg"), d.get("bd")
        SAY[kod] += 1
        yield iso, "Ticaret", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün=f"{item} [{etiket}, kod {ic}]", HS_kodu="FAO kalemi (GTİP değil)",
                                   Partner_ülke=par, Akış=ak, Miktar=d.get("mik"), Birim=d.get("bm"), Değer=deg,
                                   Para_birimi=("bin USD" if bd == "1000 USD" else bd) if deg is not None else None,
                                   **kv(url(kod), f"{kod}, {ak.lower()} miktar/değer", y, f,
                                        "Miktar ve değer aynı FAO satırından." + (f" Değer bayrağı {d['fd']}." if d.get("fd") and d.get("fd") != f else "")))


def kayitlar(k, sadece_tur_tm=True):
    # Fiyat endeksi: CP tüketici fiyatları (FAO derlemesi; E endeks kabul), PD deflatör
    for x in oku(k, "CP"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("CP", x["Flag"], True):
            continue
        yuzde = x["Unit"] == "%"
        SAY["CP"] += 1
        yield iso, "Fiyat endeksi", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Endeks=f"Tüketici fiyatları: {x['Item']}" + (" (bir önceki yılın aynı ayına göre değişim, %)" if yuzde else ""),
                                         Baz_yıl="2015 = 100" if "2015 = 100" in x["Item"] else None, Ay=x["Months"], Değer=sayi(x["Value"]), Seri_kodu=f"FAO CP {x['Item Code']}",
                                         **kv(url("CP"), "CP, " + x["Element"], y, x["Flag"]))
    for x in oku(k, "PD"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("PD", x["Flag"], True):
            continue
        SAY["PD"] += 1
        yield iso, "Fiyat endeksi", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Endeks=f"Deflatör: {x['Item']} ({x['Element']})", Baz_yıl="2015 = 100",
                                         Değer=sayi(x["Value"]), Seri_kodu=f"FAO PD {x['Item Code']}", **kv(url("PD"), "PD, " + x["Element"], y, x["Flag"]))
    # Döviz kuru
    yield from _genel("PE", "Döviz kuru (ek)", k, lambda x: f"{x['Currency']} ({x['ISO Currency Code']})", lambda x: x["Element"], ay="Months")
    # Arazi kullanımı: alan A/X, oranlar E kabul; karbon stoku model tahmini (E) girilmez
    yield from _genel("RL", "Arazi kullanımı (ek)", k, lambda x: x["Item"], lambda x: x["Element"],
                      filtre=lambda x: not (x["Element"].startswith("Carbon") and x["Flag"] == "E"))
    # Pestisit kullanımı -> Girdi kullanım
    for x in oku(k, "RP"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("RP", x["Flag"], oran_mi(x["Element"], x["Unit"])):
            continue
        SAY["RP"] += 1
        yield iso, "Girdi kullanım", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün="Tarım (toplam)", Girdi=f"Pestisit: {x['Item']} ({x['Element']})",
                                          Miktar=sayi(x["Value"]), Birim=x["Unit"], **kv(url("RP"), "RP, " + x["Element"], y, x["Flag"]))
    yield from _ticaret("RT", k, "FAO pestisit ticareti")
    # Gübre (ürün bazında)
    for x in oku(k, "RFB"):
        y = yil(x)
        el = x["Element"]
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "" or el not in ("Agricultural Use", "Production"):
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("RFB", x["Flag"], False):
            continue
        SAY["RFB"] += 1
        if el == "Production":
            yield iso, "Üretim verim", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün=f"Gübre üretimi: {x['Item']} [FAO RFB]", Üretim=sayi(x["Value"]),
                                            Üretim_birimi=x["Unit"], **kv(url("RFB"), "RFB, Production", y, x["Flag"]))
        else:
            yield iso, "Girdi kullanım", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün="Tarım (toplam)", Girdi=f"Gübre (ürün): {x['Item']}",
                                              Miktar=sayi(x["Value"]), Birim=x["Unit"], **kv(url("RFB"), "RFB, Agricultural Use", y, x["Flag"]))
    yield from _ticaret("RFB", k, "FAO gübre ticareti (ürün)")
    # Toprak besin bilançosu (FAO bilançosu; E kabul)
    yield from _genel("ESB", "Toprak besin bilançosu (ek)", k, lambda x: x["Item"], lambda x: x["Element"], flagizin=("A", "X", "E"))
    # Kredi
    for x in oku(k, "IC"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("IC", x["Flag"], oran_mi(x["Element"], x["Unit"])):
            continue
        SAY["IC"] += 1
        yield iso, "Tarımsal kredi (ek)", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Kredi_türü=f"{x['Item']} — {x['Element']} [FAO IC]", Tutar=sayi(x["Value"]),
                                               Birim=x["Unit"] or None, **kv(url("IC"), "IC, " + x["Element"], y, x["Flag"]))
    # Kamu harcaması -> Destek politika
    for x in oku(k, "IG"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("IG", x["Flag"], oran_mi(x["Element"], x["Unit"])):
            continue
        un = x["Unit"]
        SAY["IG"] += 1
        yield iso, "Destek politika", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün=f"Kamu harcaması kalemi: {x['Item']}", Program=f"FAO IG kamu harcaması — {x['Element']} (tarım dışı kalemler de var; kalem adına bakın)",
                                           Tutar=sayi(x["Value"]), Para_birimi=("USD" if "USD" in un else ("SLC" if "SLC" in un else None)), Birim=un or None,
                                           **kv(url("IG"), "IG, " + x["Element"], y, x["Flag"]))
    # Makro ve yatırım: MK, CS (amount A/X, oran E), FDI (yalnız X; P geçici değer girilmez)
    yield from _genel("MK", "Makro ve yatırım (ek)", k, lambda x: x["Item"], lambda x: x["Element"])
    yield from _genel("CS", "Makro ve yatırım (ek)", k, lambda x: "Sermaye stoku: " + x["Item"], lambda x: x["Element"])
    yield from _genel("FDI", "Makro ve yatırım (ek)", k, lambda x: "Doğrudan yabancı yatırım: " + x["Item"], lambda x: x["Element"], flagizin=("X", "A"))
    # Nüfus (WPP tahmin yılları; 2024 sonrası projeksiyon girilmez) ve istihdam (anket kaynakları; model kaynakları girilmez)
    yield from _genel("OA", "Nüfus ve istihdam (ek)", k, lambda x: "Nüfus", lambda x: x["Element"], yil_ust=2023)
    yield from _genel("OEA", "Nüfus ve istihdam (ek)", k, lambda x: f"İstihdam: {x['Indicator']} ({x['Sex']})", lambda x: f"{x['Source']}",
                      flagizin=("A", "X", "B"), filtre=lambda x: "model" not in x["Source"].lower())
    # Tarım sayımı: sayım turları (yıl süzgeci yok; sayım yılı Yıl sütununda)
    for x in oku(k, "WCAD"):
        iso = iso_of(x["Area Code (M49)"])
        if not iso or x["Value"] == "" or not kabul("WCAD", x["Flag"], oran_mi(x["Element"], x["Unit"]), ("A", "X")):
            continue
        y = x["Census Year"]
        SAY["WCAD"] += 1
        yield iso, "Tarım sayımı (ek)", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Konu=f"{x['Item']} ({x['WCA Round']})", Gösterge=x["Element"],
                                             Değer=sayi(x["Value"]), Birim=x["Unit"] or None, **kv(url("WCAD"), "WCAD, " + x["Element"], y, x["Flag"]))
    # Ticaret göstergeleri (FAO türetilmiş oranlar; E kabul)
    yield from _genel("TCLI", "Ticaret göstergesi (ek)", k, lambda x: x["Item"], lambda x: x["Indicator"], flagizin=("A", "X", "E"))
    # Hayvan birimi: yalnız oran öğeleri (LSU stoku dönüştürülmüş miktar, girilmez)
    yield from _genel("EK", "Hayvan birimi (ek)", k, lambda x: x["Item"], lambda x: x["Element"], filtre=lambda x: x["Element"] != "Stocks")
    # Emisyon: yalnız resmî ulusal bildirim (A); FAO tahmini (E) model olduğu için girilmez
    yield from _genel("GT", "Emisyon (ek)", k, lambda x: f"{x['Item']} ({x['Source']})", lambda x: x["Element"], flagizin=("A",))
    # Kalkınma yardımı: yalnız FAO'nun 'All Donors' toplam satırları, alıcı ülkeye göre
    for x in oku(k, "EA"):
        if x["Donor"] != "All Donors":
            continue
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Recipient Country Code (M49)"])
        if not iso or not kabul("EA", x["Flag"], oran_mi(x["Element"], x["Unit"])):
            continue
        SAY["EA"] += 1
        yield iso, "Kalkınma yardımı (ek)", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Konu=f"{x['Item']} / {x['Purpose']}", Gösterge=x["Element"],
                                                 Değer=sayi(x["Value"]), Birim=x["Unit"] or None, **kv(url("EA"), "EA, All Donors, " + x["Element"], y, x["Flag"]))
    # Ayrıntılı ticaret matrisi (ortak ülke bazında): yalnız Türkiye raportör
    if sadece_tur_tm:
        yield from _ticaret("TM", k, "FAO ayrıntılı ticaret matrisi", ortak=True, sadece_tur=True)
    # ASTI harcamaları -> Bilimsel bulgu
    for x in oku(k, "AE"):
        y = yil(x)
        if y is None or not (2015 <= y <= 2024) or x["Value"] == "":
            continue
        iso = iso_of(x["Area Code (M49)"])
        if not iso or not kabul("AE", x["Flag"], x["Unit"] == "%"):
            continue
        SAY["AE"] += 1
        yield iso, "Bilimsel bulgu", dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Ürün_veya_tür="Tarım (Ar-Ge harcaması)", Yöntem="ASTI anketi (FAO/IFPRI)",
                                          Örneklem=x["Institution"], Sonuç=f"{x['Indicator']} — {x['Cost Category']}: {float(x['Value']):g}", Birim=x["Unit"],
                                          Sayfa_tablo="ASTI Expenditures", **kv(url("AE"), "ASTI Expenditures", y, x["Flag"]))
