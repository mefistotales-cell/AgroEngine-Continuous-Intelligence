"""Türkiye yem besin değeri eksikleri: Türkiye ölçümleri uluslararası referans tablolarla değerlendirilir.

Amaç değerlendirmedir. Referans değerler (INRAE-CIRAD-AFZ, Feedipedia; `app.yem_besin.dis_tablolar`) hiçbir hesapta
Türkiye değerinin yerine geçmez. Kıyas ölçütü olarak üç soruya cevap verir:

1. Referans tablolardaki yemlerden hangisinin Türkiye'de kaynaklı ölçümü var, hangisinin yok?
2. Türkiye ölçümü olan yemde hangi parametreler (mineraller, nişasta, PDI, ...) Türkiye'de ölçülmemiş?
3. Ölçülen değer referanstan ne kadar sapıyor? Sapma bir hata kanıtı değildir: çeşit, iklim ve yöntem farkını da
   gösterebilir. Bu yüzden yalnızca "kontrol edilmeli" diye işaretlenir.

Kurallar:
- Temeller karıştırılmaz. Türkiye satırının temeli `belirtilmemis` ise fark hem KM temelli referansa hem de
  referansın kendi KM'siyle hesaplanan yaş eşdeğerine karşı verilir. Hangisinin doğru olduğu yazılmaz, yalnızca hangisine
  yakın olduğu not edilir.
- Enerji sistemleri birbirine çevrilmez. Yalnızca aynı sistemdeki parametreler kıyaslanır (NRC 2001 ↔ NRC). Birim
  dönüşümü yalnızca tanım çarpanıyla yapılır (g/kg → %).
- Yem eşleşmesi aşağıdaki elle yazılmış `ESLESME` tablosundan gelir. Eşleşmesi olmayan Türkiye yemi kıyaslanmaz.

Çıktılar git dışındaki `data/` klasöründe kalır ve yayımlanmaz, çünkü referans değerleri içerir:

    python -m app.yem_eksik [yol]  ->  data/yem_turkiye_eksikleri_ic.csv, data/yem_turkiye_eksikleri_ic.md

Açık referans (USDA FoodData Central SR Legacy, CC0 1.0): `datasets/hayvancilik/yem_usda_referans.csv`
(`scripts/usda_fdc_yem_referans.py`). Lisans yeniden yayına izin verdiği için bu kıyas depoya yazılır. Aynı kurallar
geçerlidir; eşleşme `ESLESME_USDA` tablosundan gelir. Referans insan gıdası analizidir; ABD örnekleridir.

    python -m app.yem_eksik usda  ->  datasets/hayvancilik/yem_usda_kiyas.csv, datasets/hayvancilik/yem_usda_kiyas.md
"""
import csv
import io
import json
import sys
from pathlib import Path

from app.yem_besin import ROOT, besin_degerleri, dis_tablolar, usk_fiyatlari

CIKTI_CSV = ROOT / "data" / "yem_turkiye_eksikleri_ic.csv"
CIKTI_MD = ROOT / "data" / "yem_turkiye_eksikleri_ic.md"
USDA_REF = ROOT / "datasets" / "hayvancilik" / "yem_usda_referans.csv"
USDA_CSV = ROOT / "datasets" / "hayvancilik" / "yem_usda_kiyas.csv"
USDA_MD = ROOT / "datasets" / "hayvancilik" / "yem_usda_kiyas.md"

# Türkiye yem adı -> referans yem adları (birden çok varyant varsa aralık olarak kullanılır). Emin olunmayan eşleşme
# yazılmaz: Malt posası (yaş) ≠ kurutulmuş bira posası; silajlık mısır (taze bitki) ≠ mısır silajı; karma yemler,
# fındık küspesi, fiğ+hububat, çayır otu, bonkalite ve yonca silajının referans karşılığı yok.
ESLESME = {
    "Arpa": ["Barley"],
    "Buğday": ["Wheat, soft"],
    "Buğday (dane)": ["Wheat, soft"],
    "Buğday kepeği": ["Wheat bran"],
    "Buğday samanı": ["Wheat straw", "Buğday samanı (Wheat straw)"],
    "Dane mısır": ["Maize"],
    "Mısır": ["Maize"],
    "Mısır silajı": ["Mısır silajı, KM < %25", "Mısır silajı, KM %25-30", "Mısır silajı, KM %30-35",
                     "Mısır silajı, KM %35-40"],
    "Ayçiçeği tohumu küspesi (ATK)": ["Sunflower meal, oil < 5%, non dehulled", "Sunflower meal, oil < 5%, dehulled",
                                      "Sunflower meal, oil 5-20%, non dehulled", "Sunflower meal, oil 5-20%, dehulled"],
    "Pamuk tohumu küspesi (PTK)": ["Cottonseed meal, oil < 5%, crude fibre < 15%",
                                   "Cottonseed meal, oil < 5%, crude fibre 15-20%",
                                   "Cottonseed meal, oil 5-20%, crude fibre < 15%",
                                   "Cottonseed meal, oil 5-20%, crude fibre 15-20%"],
    "Soya fasulyesi küspesi (SFK)": ["Soybean meal, oil < 5%, 46% protein + oil", "Soybean meal, oil < 5%, 48% protein + oil",
                                     "Soybean meal, oil < 5%, 50% protein + oil"],
    "Tavuk unu": ["Processed animal proteins, poultry, protein 45-60%", "Processed animal proteins, poultry, protein 60-70%",
                  "Processed animal proteins, poultry, protein > 70%"],
    "Yonca (kuru ot)": ["Yonca kuru otu (Alfalfa hay)"],
    "Yulaf (dane)": ["Oats"],
    "Çiğit (pamuk tohumu)": ["Cottonseed, whole"],
}
# Türkiye yem adı -> USDA SR Legacy ürün adları. Yalnız aynı ürün olanlar: tüm dane buğday (altı ABD sınıfı, aralık),
# sarı mısır danesi, buğday kepeği, yağı alınmış soya küspesi (ısıl işlemsiz; kimyasal bileşim kıyaslanır). Yazılmayanlar:
# "Barley, hulled" ve "Oats" kavuzu alınmış insan gıdasıdır, yem arpası/yulafı kavuzludur; pamuk küspesi (glandless, %1 su)
# ve ayçiçeği unu yem küspesiyle aynı ürün değildir.
ESLESME_USDA = {
    "Buğday": ["Wheat, hard red spring", "Wheat, hard red winter", "Wheat, soft red winter", "Wheat, hard white",
               "Wheat, soft white", "Wheat, durum"],
    "Buğday (dane)": ["Wheat, hard red spring", "Wheat, hard red winter", "Wheat, soft red winter", "Wheat, hard white",
                      "Wheat, soft white", "Wheat, durum"],
    "Buğday kepeği": ["Wheat bran, crude"],
    "Dane mısır": ["Corn grain, yellow"],
    "Mısır": ["Corn grain, yellow"],
    "Soya fasulyesi küspesi (SFK)": ["Soy meal, defatted, raw"],
}
REF_DIS = ("Referans: INRAE-CIRAD-AFZ yem tabloları ve Feedipedia (© INRAE, CIRAD, AFZ, FAO). Araştırma amaçlı alıntı; "
           "referans değerler Türkiye değeri yerine kullanılmaz.")
REF_USDA = ("Referans: USDA ARS FoodData Central, SR Legacy (April 2018), CC0 1.0 (kamu malı). ABD örnekleri, insan gıdası "
            "analizi; HP N × 6,25'e, mineraller KM temeline tanımsal olarak çevrildi (`scripts/usda_fdc_yem_referans.py`). "
            "Referans değerler Türkiye değeri yerine kullanılmaz.")
# Türkiye satırındaki enerji sistemi -> referans tablodaki aynı sistem. Burada olmayan sistem kıyaslanmaz.
SISTEM = {"NRC 2001 (süt sığırı)": "NRC"}
# USK fiyat kalemi -> Türkiye yem adı (fiyatı izlenen yem; eksik varsa öncelik yüksek)
USK_YEM = {"Mısır Silajı": "Mısır silajı", "Yonca Kuru Otu": "Yonca (kuru ot)", "Saman": "Buğday samanı"}
ALANLAR = ("tr_yem", "yem_sinifi", "parametre", "enerji_sistemi", "birim", "durum", "tr_kayit", "tr_kaynak", "tr_temel",
           "tr_ort", "tr_min", "tr_max", "ref_ort", "ref_min", "ref_max", "ref_varyant", "fark_yuzde_km",
           "fark_yuzde_yas", "yakin_temel", "degerlendirme", "oncelik", "ref_yemler")
YAKIN, ORTA = 10.0, 25.0  # |fark| eşikleri (%): ön tarama, doğrulama değil


def _f(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


def _ort(xs):
    return sum(xs) / len(xs) if xs else None


def _yuz(a, b):
    return None if a is None or not b else round((a - b) / b * 100, 1)


def _r(x, n=3):
    return "" if x is None else round(x, n)


def _anahtar(r):
    """Referans satırı için kıyas anahtarı: (parametre, sistem). Sistemsiz bileşim satırlarında sistem boş."""
    return r["parametre"], r.get("enerji_sistemi") or ""


def _tr_anahtar(r):
    sis = r.get("enerji_sistemi") or ""
    return r["parametre"], (SISTEM.get(sis) if sis else "")


def _birim_carpani(tr_birim, ref_birim):
    """Türkiye birimi cinsinden referans çarpanı; dönüşüm tanımlı değilse None."""
    tr, ref = (tr_birim or "").strip(), (ref_birim or "").strip()
    if tr == ref or (tr == "%" and ref in ("% KM", "% (yaş)")):
        return 1.0
    if tr.startswith("Mcal/kg") and ref.startswith("Mcal/kg"):
        return 1.0
    if tr == "%" and ref == "g/kg KM":
        return 0.1
    if tr == "g/kg KM" and ref == "g/kg KM" or tr == "mg/kg KM" and ref == "mg/kg KM":
        return 1.0
    return None


def _degerlendir(fark, lo, hi, tr):
    if fark is None:
        return ""
    if lo is not None and hi is not None and hi > lo and lo <= tr <= hi:
        return "referans aralığında"
    a = abs(fark)
    if a <= YAKIN:
        return "yakın (≤%10)"
    if a <= ORTA:
        return "orta sapma (%10-25)"
    return "büyük sapma (>%25): kontrol edilmeli"


def eksikler(dis_rows, tr_rows=None, fiyat=None, eslesme=None):
    tr_rows = besin_degerleri() if tr_rows is None else tr_rows
    fiyat = usk_fiyatlari() if fiyat is None else fiyat
    fiyatli = {USK_YEM[k] for k in fiyat if k in USK_YEM}
    ref = {}
    for r in dis_rows:
        ref.setdefault(r["yem_adi"], []).append(r)
    tr = {}
    for r in tr_rows:
        tr.setdefault(r["yem_adi"], []).append(r)
    out = []
    for ad, refler in sorted((ESLESME if eslesme is None else eslesme).items()):
        trs = tr.get(ad)
        if not trs:
            continue
        rs = [x for n in refler for x in ref.get(n, [])]
        if not rs:
            continue
        km_ref = _ort([v for x in rs if x["parametre"] == "KM" and x["temel"] == "yas" for v in [_f(x["ortalama"])]
                       if v is not None])
        ref_grup, tr_grup = {}, {}
        for x in rs:
            ref_grup.setdefault(_anahtar(x), []).append(x)
        for x in trs:
            k = _tr_anahtar(x)
            if k[1] is not None:
                tr_grup.setdefault(k, []).append(x)
        oncelik = "yüksek (USK fiyatı izleniyor)" if ad in fiyatli else "normal"
        sinif = trs[0].get("yem_sinifi", "")
        for k in sorted(set(ref_grup) | set(tr_grup)):
            rr, tt = ref_grup.get(k, []), tr_grup.get(k, [])
            satir = {"tr_yem": ad, "yem_sinifi": sinif, "parametre": k[0], "enerji_sistemi": k[1], "oncelik": oncelik,
                     "ref_yemler": " | ".join(refler)}
            if not rr:
                satir.update(durum="referansta yok", tr_kayit=len(tt), birim=tt[0]["birim"])
                out.append(satir)
                continue
            satir["birim"] = rr[0]["birim"]
            satir["ref_varyant"] = len({x["yem_adi"] for x in rr})
            if not tt:
                satir.update(durum="Türkiye ölçümü yok", tr_kayit=0)
                out.append(satir)
                continue
            temeller = sorted({x["temel"] for x in tt})
            carpan = _birim_carpani(tt[0]["birim"], rr[0]["birim"])
            trv = [v for x in tt for v in [_f(x["ortalama"])] if v is not None]
            refv = [v for x in rr for v in [_f(x["ortalama"])] if v is not None]
            satir.update(tr_kayit=len(tt), tr_kaynak=len({x.get("doi") or x.get("url") for x in tt}),
                         tr_temel="/".join(temeller), tr_ort=_r(_ort(trv)), tr_min=_r(min(trv, default=None)),
                         tr_max=_r(max(trv, default=None)))
            if carpan is None or not trv or not refv:
                satir.update(durum="kıyaslanamadı (birim ya da değer)")
                out.append(satir)
                continue
            refv = [v * carpan for v in refv]
            ro, lo, hi, to = _ort(refv), min(refv), max(refv), _ort(trv)
            satir.update(birim=tt[0]["birim"], ref_ort=_r(ro), ref_min=_r(lo), ref_max=_r(hi))
            ref_temel = rr[0]["temel"]
            if temeller == [ref_temel]:
                f = _yuz(to, ro)
                satir.update(durum="kıyaslandı (temel uyumlu)", fark_yuzde_km=f if ref_temel == "km" else "",
                             fark_yuzde_yas=f if ref_temel == "yas" else "", degerlendirme=_degerlendir(f, lo, hi, to))
            elif temeller == ["belirtilmemis"] and ref_temel == "km" and km_ref:
                fk, fy = _yuz(to, ro), _yuz(to, ro * km_ref / 100)
                yakin = "ayırt edilemez" if abs(fk - fy) < ORTA else ("KM" if abs(fk) < abs(fy) else "yaş")
                satir.update(durum="temel belirtilmemiş (yön göstergesi)", fark_yuzde_km=fk, fark_yuzde_yas=fy,
                             yakin_temel=yakin,
                             degerlendirme="temel yazılmadığı için sapma değerlendirilmedi")
            else:
                satir.update(durum="temel farklı, kıyaslanmadı")
            out.append(satir)
    return out


def ozet(rows, dis_rows, eslesme=None):
    eslesen = {n for v in (ESLESME if eslesme is None else eslesme).values() for n in v}
    ref_yem = {r["yem_adi"]: r.get("yem_sinifi", "") for r in dis_rows}
    siniflar = {}
    for ad, s in ref_yem.items():
        d = siniflar.setdefault(s or "belirtilmemis", [0, 0])
        d[0] += 1
        d[1] += ad in eslesen
    say = {}
    for r in rows:
        say[r["durum"]] = say.get(r["durum"], 0) + 1
    return {"ref_yem": len(ref_yem), "tr_olcumlu_ref_yem": sum(v[1] for v in siniflar.values()),
            "tr_yem_eslesen": len({r["tr_yem"] for r in rows}), "durum": say,
            "buyuk_sapma": sum(1 for r in rows if str(r.get("degerlendirme", "")).startswith("büyük")),
            "sinif": {k: {"ref_yem": v[0], "tr_olcumlu": v[1]} for k, v in sorted(siniflar.items())}}


MINERAL = {"Ca", "P", "Mg", "K", "Na", "Cl", "S", "Mn", "Zn", "Cu", "Fe", "Se", "Co", "Mo", "I", "Phytate P"}
KARBONHIDRAT = {"nisasta", "seker", "NDF", "ADF", "ADL", "HS"}


def ihtiyaclar(rows):
    """[(başlık, yemler, parametreler)]: eksik parametrelerden türetilmiş aday ölçüm ihtiyaçları, öncelik sırasıyla."""
    eksik = {}
    for r in rows:
        if r["durum"] == "Türkiye ölçümü yok":
            eksik.setdefault(r["tr_yem"], set()).add(r["parametre"])
    fiyatli = sorted({r["tr_yem"] for r in rows if r["oncelik"].startswith("yüksek")})
    out = []

    def ekle(baslik, yemler, grup):
        yemler = [y for y in yemler if eksik.get(y, set()) & grup]
        if yemler:
            out.append((baslik, yemler, sorted(set().union(*(eksik[y] & grup for y in yemler)))))

    ekle("Fiyatı izlenen kaba yemlerde mineral içeriği (USK kalemleri)", fiyatli, MINERAL)
    ekle("Fiyatı izlenen kaba yemlerde karbonhidrat ve lif fraksiyonları", fiyatli, KARBONHIDRAT)
    digerleri = sorted(set(eksik) - set(fiyatli))
    ekle("Diğer eşleşen yemlerde (tahıl, küspe, tavuk unu) mineral içeriği", digerleri, MINERAL)
    ekle("Diğer eşleşen yemlerde nişasta, şeker ve lif fraksiyonları", digerleri, KARBONHIDRAT)
    temelsiz = sorted({r["tr_yem"] for r in rows if r["durum"].startswith("temel belirtilmemiş")})
    if temelsiz:
        out.append(("Temeli yazılmamış Türkiye değerlerinin kaynağından doğrulanması (KM / yaş)", temelsiz,
                    sorted({r["parametre"] for r in rows if r["durum"].startswith("temel belirtilmemiş")})))
    return out


def rapor(rows, dis_rows, durum, eslesme=None, baslik=None, referans=REF_DIS):
    eslesme = ESLESME if eslesme is None else eslesme
    o = ozet(rows, dis_rows, eslesme)
    eslesen = {n for v in eslesme.values() for n in v}
    L = [baslik or "# Türkiye yem besin değeri eksikleri (iç değerlendirme, yayımlanmaz)", "",
         referans + " Sapma, hata kanıtı değildir; çeşit, iklim ve yöntem farkını "
         "da gösterebilir. Eşikler ön taramadır (≤%10 yakın, %10-25 orta, >%25 kontrol).", "",
         f"Dosya: {durum.get('durum')} ({durum.get('satir', 0)} referans değer).", "",
         "## Özet", "",
         f"- Referans tablolardaki yem: {o['ref_yem']}; Türkiye'de kaynaklı ölçümü olan: {o['tr_olcumlu_ref_yem']} "
         f"(eşleşen {o['tr_yem_eslesen']} Türkiye yemi).",
         "- Eşleşen yemlerde parametre durumu: " + ", ".join(f"{k} {v}" for k, v in sorted(o["durum"].items())) + ".",
         f"- Büyük sapma (kontrol edilmeli): {o['buyuk_sapma']}.", "",
         "## Yem sınıfına göre kapsam", "", "| Sınıf | Referans yem | Türkiye ölçümü olan | Eksik |", "|---|---:|---:|---:|"]
    for s, v in o["sinif"].items():
        L.append(f"| {s} | {v['ref_yem']} | {v['tr_olcumlu']} | {v['ref_yem'] - v['tr_olcumlu']} |")
    L += ["", "## Türkiye ölçümü olan yemlerde ölçülmemiş parametreler", "",
          "| Türkiye yemi | Öncelik | Eksik parametre sayısı | Eksik parametreler |", "|---|---|---:|---|"]
    yemler = sorted({r["tr_yem"] for r in rows}, key=lambda a: (not any(
        r["tr_yem"] == a and r["oncelik"].startswith("yüksek") for r in rows), a))
    for a in yemler:
        ek = [r for r in rows if r["tr_yem"] == a and r["durum"] == "Türkiye ölçümü yok"]
        onc = next(r["oncelik"] for r in rows if r["tr_yem"] == a)
        adlar = ", ".join(f"{r['parametre']}" + (f" ({r['enerji_sistemi']})" if r["enerji_sistemi"] else "") for r in ek)
        L.append(f"| {a} | {onc} | {len(ek)} | {adlar} |")
    L += ["", "## Ölçülen değerlerin referansla kıyası (temel uyumlu)", "",
          "| Türkiye yemi | Parametre | Birim | Türkiye ort. (kayıt) | Referans ort. [aralık] | Fark % | Değerlendirme |",
          "|---|---|---|---|---|---:|---|"]
    for r in rows:
        if r["durum"] == "kıyaslandı (temel uyumlu)":
            f = r["fark_yuzde_km"] if r["fark_yuzde_km"] != "" else r["fark_yuzde_yas"]
            L.append(f"| {r['tr_yem']} | {r['parametre']} {r['enerji_sistemi']} | {r['birim']} | {r['tr_ort']} "
                     f"({r['tr_kayit']}) | {r['ref_ort']} [{r['ref_min']}-{r['ref_max']}] | {f} | {r['degerlendirme']} |")
    L += ["", "## Temeli yazılmamış Türkiye değerleri (yön göstergesi)", "",
          "Makale temeli (KM / yaş) yazmamış. Fark iki temele göre verilir. Bu raporda temel belirlenmez; makalenin "
          "kendisinden doğrulanmalıdır.", "",
          "| Türkiye yemi | Parametre | Türkiye ort. | Fark % (KM ref.) | Fark % (yaş eşdeğeri) | Yakın olduğu temel |",
          "|---|---|---|---:|---:|---|"]
    for r in rows:
        if r["durum"].startswith("temel belirtilmemiş"):
            L.append(f"| {r['tr_yem']} | {r['parametre']} {r['enerji_sistemi']} | {r['tr_ort']} | {r['fark_yuzde_km']} | "
                     f"{r['fark_yuzde_yas']} | {r['yakin_temel']} |")
    L += ["", "## Öneri projeleri için aday ölçüm ihtiyaçları", "",
          "Proje taslağına girdi olmak için hazırlanmıştır; öneri değildir. Taslak hazırlanırken altı soru "
          "(`app/comparison/decision.py`) ayrıca cevaplanır. Maliyet, sorumlu kurum ve başarısızlık olasılığı için "
          "burada kanıt yoktur: **kanıt gerekli**.", ""]
    for i, (baslik, yemler_, parametre) in enumerate(ihtiyaclar(rows), 1):
        L.append(f"{i}. **{baslik}**: {', '.join(yemler_)}. Parametreler: {', '.join(parametre)}.")
    L += ["", "## Türkiye ölçümü hiç olmayan referans yemler", ""]
    by = {}
    for r in dis_rows:
        if r["yem_adi"] not in eslesen:
            by.setdefault(r.get("yem_sinifi") or "belirtilmemis", set()).add(r["yem_adi"])
    for s in sorted(by):
        L.append(f"- **{s}** ({len(by[s])}): " + "; ".join(sorted(by[s])))
    L += ["", "Bulunamamak yokluğun kanıtı değildir. Yalnızca bu hazinedeki 603 kaynaklı Türkiye satırına göre "
          "eksiktir; Türkiye'de yayımlanmış ama hazineye girmemiş ölçümler olabilir.", ""]
    return "\n".join(L)


def yaz(rows, md, csv_yol=CIKTI_CSV, md_yol=CIKTI_MD):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ALANLAR, lineterminator="\r\n", restval="")
    w.writeheader()
    w.writerows(rows)
    Path(csv_yol).parent.mkdir(parents=True, exist_ok=True)
    Path(csv_yol).write_bytes(buf.getvalue().encode("utf-8"))
    Path(md_yol).write_text(md, encoding="utf-8")


def usda_referans(yol=USDA_REF):
    with open(yol, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def usda_kiyas(ref_yol=USDA_REF, csv_yol=USDA_CSV, md_yol=USDA_MD):
    ref = usda_referans(ref_yol)
    rows = eksikler(ref, eslesme=ESLESME_USDA)
    md = rapor(rows, ref, {"durum": "okundu", "satir": len(ref)}, eslesme=ESLESME_USDA, referans=REF_USDA,
               baslik="# Türkiye yem besin değerleri: USDA FoodData Central ile kıyas (açık referans, CC0 1.0)")
    yaz(rows, md, csv_yol, md_yol)
    return rows, ref


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["usda"]:
        rows, ref = usda_kiyas()
        print(json.dumps({**{k: v for k, v in ozet(rows, ref, ESLESME_USDA).items() if k != "sinif"},
                          "cikti": [str(USDA_CSV.relative_to(ROOT)), str(USDA_MD.relative_to(ROOT))],
                          "lisans": "CC0 1.0"}, ensure_ascii=False))
        return 0
    dis, durum = dis_tablolar(argv[0] if argv else None)
    if not dis:
        print(json.dumps({"durum": durum, "not": "değerlendirme yapılmadı"}, ensure_ascii=False))
        return 1
    rows = eksikler(dis)
    yaz(rows, rapor(rows, dis, durum))
    print(json.dumps({"durum": durum["durum"], **{k: v for k, v in ozet(rows, dis).items() if k != "sinif"},
                      "cikti": [str(CIKTI_CSV), str(CIKTI_MD)], "yayin": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
