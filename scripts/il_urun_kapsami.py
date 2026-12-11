"""81 il × ürün × pazar kapsamı ve birincil kaynaktan doğrulanmış borsa fiyatları (yapay zekâ kullanmaz).

Girdi:
  --paket   il-urun-kapsami paketi (Çukurova Defteri deposunun kapsam çıkarımı + TÜİK MEDAS ürün listesi)
  --sayfa   borsa sayfalarının indirilmiş kopyaları (adana_GGAAYYYY.pdf, gtb.html, polatli_GG.AA.YYYY.json, esk_karkas.html)
Çıktı (datasets/pazar/):
  borsa_fiyatlari.csv       yalnız birincil kaynakta okunan fiyatlar; birim kaynakta ne yazıyorsa o, yazmıyorsa kanit_gerekli
  hal_urun_kapsami.csv      hal bültenlerinde geçen ürünler ve ölçü birimi (kg/adet/bağ); fiyat alınmaz (tarih ve kaynak yok)
  il_urun_pazar_matrisi.csv 81 il × katalog ürünü: TÜİK üretim/alan/verim + borsa + hal + Çukurova Defteri yazısı
  il_urun_kapsami.json      karşılaştırmalar, kaynak SHA-256'ları, doğrulama sonuçları

Kurallar: işlem olmayan ürün sıfır fiyat olarak yazılmaz (islem_durumu=islem_yok, fiyat boş). Polatlı servisindeki
üst toplam satırları (fiyat 0, miktar > 0) ürün fiyatı değildir, alınmaz. Adet, bağ ve kg fiyatları birbirine çevrilmez.
Kaynak sayfaların kendisi depoya konmaz (telif: 'Tüm hakları saklıdır'); yalnız değer, adres, tarih ve SHA-256 saklanır.
"""
import argparse
import csv
import gzip
import hashlib
import html
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app.official_tables import MEDAS_PRODUCTS  # noqa: E402

CIKTI = KOK / "datasets" / "pazar"
MEDAS = KOK / "datasets" / "official" / "medas_il.csv.gz"
KG = "kanit_gerekli"
FIYAT_ALAN = ("kayit_id", "kurum", "il", "pazar_turu", "fiyat_sinifi", "bulten_tarihi", "urun_bultendeki", "urun_anahtari",
              "urun_sinifi", "islem_durumu", "en_az", "en_cok", "ortalama", "deger_metni", "para_birimi", "miktar_birimi",
              "birim", "islem_miktari", "islem_miktari_birimi", "islem_sayisi", "kaynak_url", "kaynak_sha256", "erisim_tarihi",
              "olcum_turu", "kanit_duzeyi", "dogrulama", "paket_karsilastirma", "aciklama")

# Bültendeki ad → katalog anahtarı ve ürün sınıfı. Sıra önemli: yan ürün ve işlenmiş ürün önce yakalanır.
SINIF = (
    (r"kepe", "", "yan_urun"), (r"aşur|paketli", "", "islenmis"), (r"çiğit", "", "yan_urun"),
    (r"roll\.|lif", "cotton", "lif"), (r"kütlü pamuk", "cotton", "tarla_urunu"),
    (r"durum", "durum_wheat", "tahil"), (r"buğday", "wheat", "tahil"), (r"arpa", "barley", "tahil"),
    (r"mısır", "maize", "tahil"), (r"yulaf", "oats", "tahil"), (r"soya", "soy", "yagli_tohum"),
    (r"ayçiçe", "sunflower", "yagli_tohum"), (r"mercimek", "lentil", "baklagil"),
    (r"karkas", "cattle", "hayvansal_karkas"),
)
IL_PAZAR = {"Adana Ticaret Borsası": "Adana", "Gaziantep Ticaret Borsası": "Gaziantep", "Polatlı Ticaret Borsası": "Ankara",
            "Konya Ticaret Borsası": "Konya", "Mersin Ticaret Borsası": "Mersin", "Et ve Süt Kurumu": "Türkiye",
            "Ulusal Süt Konseyi": "Türkiye"}


def low(s):
    return " ".join(str(s or "").replace("İ", "i").replace("I", "ı").lower().split())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sayi(s):
    s = str(s or "").strip()
    if not re.fullmatch(r"\d+(,\d+)?", s):
        return None
    return float(s.replace(",", "."))


def sayi_yaz(v):
    return f"{v:.0f}" if float(v).is_integer() else f"{v:.2f}"


def sinif(ad):
    a = low(ad)
    for desen, anahtar, cins in SINIF:
        if re.search(desen, a):
            return anahtar, cins
    return "", "belirsiz"


def metin(path):
    t = Path(path).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)</(tr|p|div|li|h\d|span)>|<br\s*/?>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return [x for x in (re.sub(r"\s+", " ", ln).strip() for ln in t.splitlines()) if x]


def kayit(**k):
    r = {a: "" for a in FIYAT_ALAN}
    r.update(k)
    r["urun_anahtari"], r["urun_sinifi"] = sinif(r["urun_bultendeki"]) if not k.get("urun_sinifi") else (k.get("urun_anahtari", ""), k["urun_sinifi"])
    r["il"] = IL_PAZAR[r["kurum"]]
    r["birim"] = f'{r["para_birimi"]}/{r["miktar_birimi"]}' if KG not in (r["para_birimi"], r["miktar_birimi"]) else KG
    r["olcum_turu"] = r.get("olcum_turu") or "resmi_kurum_bulteni"
    r["kanit_duzeyi"] = r.get("kanit_duzeyi") or "birincil_kaynak"
    r["dogrulama"] = "birincil_kaynakta_okundu"
    anahtar = "|".join((r["kurum"], r["bulten_tarihi"], r["fiyat_sinifi"], r["urun_bultendeki"]))
    r["kayit_id"] = "pzr-" + hashlib.sha256(anahtar.encode()).hexdigest()[:16]
    return r


def adana(pdf, url, erisim):
    """Adana TB günlük işlem fiyatları PDF'i. Başlık yalnız '(TL)' der; miktar birimi yazmaz."""
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    tarih = re.search(r"(\d{1,2}) ARALIK (\d{4})", txt)
    tarih = f"{tarih.group(2)}-12-{int(tarih.group(1)):02d}"
    out, ad, sinif_f, onceki = [], [], "serbest_piyasa", None
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s.startswith("Ürün Adı") or "GÜNLÜK İŞLEM" in s:
            continue
        if "TMO" in s and "ALIM" in s:
            sinif_f, ad, onceki = "tmo_alim", [], None
            continue
        fiyat = re.findall(r"\d+,\d{3}(?:\s*–\s*\d+,\d{3})?|İşlem gerçekleşmemiştir", s)
        isim = re.sub(r"\d+,\d{3}(?:\s*–\s*\d+,\d{3})?|İşlem gerçekleşmemiştir", "", s).strip()
        if not fiyat:
            if onceki and (s.startswith("(") or onceki["urun_bultendeki"].count("(") > onceki["urun_bultendeki"].count(")")):
                onceki["urun_bultendeki"] = (onceki["urun_bultendeki"] + " " + s).strip()
                onceki.update(dict(zip(("urun_anahtari", "urun_sinifi"), sinif(onceki["urun_bultendeki"]))))
            else:
                ad.append(s)
            continue
        urun = " ".join(ad + ([isim] if isim else []))
        ad = []
        fs = "turib_ortalama" if "TÜRİB" in urun else sinif_f
        if fiyat[0].startswith("İşlem"):
            r = dict(islem_durumu="islem_yok", deger_metni="İşlem gerçekleşmemiştir")
        else:
            nums = [float(x.replace(",", ".")) for f in fiyat for x in re.findall(r"\d+,\d{3}", f)]
            r = dict(islem_durumu="islem_var", en_az=f"{min(nums):g}", en_cok=f"{max(nums):g}", deger_metni=" | ".join(fiyat))
        onceki = dict(kurum="Adana Ticaret Borsası", pazar_turu="ticaret_borsasi", fiyat_sinifi=fs, bulten_tarihi=tarih,
                      urun_bultendeki=urun, para_birimi="TL", miktar_birimi=KG, kaynak_url=url, kaynak_sha256=sha(pdf),
                      erisim_tarihi=erisim, aciklama="Başlık '(TL)'; miktar birimi kaynakta yazmıyor", **r)
        out.append(onceki)
    return [kayit(**r) for r in out]


def gaziantep(path, url, erisim):
    """GTB salon satış fiyatları sayfası: ad, en az, en çok. Para ve miktar birimi sayfada yazmıyor."""
    ln = metin(path)
    i = next(i for i, x in enumerate(ln) if re.match(r"\d\d\.\d\d\.\d{4} - Salon Satış Fiyatları", x))
    g, a, y = ln[i][:10].split(".")
    out, j = [], i + 1
    while j + 2 < len(ln) and not ln[j].startswith("Erişilebilirlik"):
        if sayi(ln[j + 1]) is not None and sayi(ln[j + 2]) is not None:
            out.append(kayit(kurum="Gaziantep Ticaret Borsası", pazar_turu="ticaret_borsasi", fiyat_sinifi="salon_satis",
                             bulten_tarihi=f"{y}-{a}-{g}", urun_bultendeki=ln[j], islem_durumu="islem_var",
                             en_az=f"{sayi(ln[j + 1]):g}", en_cok=f"{sayi(ln[j + 2]):g}", deger_metni=f"{ln[j + 1]} | {ln[j + 2]}",
                             para_birimi=KG, miktar_birimi=KG, kaynak_url=url, kaynak_sha256=sha(path), erisim_tarihi=erisim,
                             aciklama="Sayfada para ve miktar birimi yazmıyor"))
            j += 3
        else:
            j += 1
    return out


def polatli(path, url, erisim):
    """Polatlı TB günlük bülten servisi (sayfanın kendi JSON'u). Birimi alanı miktar birimidir (Kg); para birimi yazmaz.
    Fiyatı 0 olan üst satırlar (HUBUBAT, BUĞDAY, ARPA...) alt satırların toplamıdır, ürün fiyatı değildir."""
    tarih = re.search(r"(\d\d)\.(\d\d)\.(\d{4})", Path(path).name)
    out = []
    for r in json.loads(Path(path).read_text(encoding="utf-8"))["Bulten"]:
        if r["MinFiyat"] in ("0", "") and r["MaxFiyat"] in ("0", ""):
            continue  # toplam satırı
        out.append(kayit(kurum="Polatlı Ticaret Borsası", pazar_turu="ticaret_borsasi", fiyat_sinifi="salon_satis",
                         bulten_tarihi=f"{tarih.group(3)}-{tarih.group(2)}-{tarih.group(1)}", urun_bultendeki=r["UrunAdi"],
                         islem_durumu="islem_var", en_az=f'{sayi(r["MinFiyat"]):g}', en_cok=f'{sayi(r["MaxFiyat"]):g}',
                         ortalama=f'{float(r["OrtFiyat"].replace(",", ".")):g}', deger_metni=f'{r["MinFiyat"]} | {r["MaxFiyat"]} | {r["OrtFiyat"]}',
                         para_birimi=KG, miktar_birimi=r["Birimi"].lower(), islem_miktari=r["Miktar"],
                         islem_miktari_birimi=r["Birimi"].lower(), islem_sayisi=r["MuamAd"],
                         kaynak_url=f"{url}?tarih={tarih.group(0)}", kaynak_sha256=sha(path), erisim_tarihi=erisim,
                         aciklama="Satış şekli " + r["Satis"] + "; para birimi serviste yazmıyor"))
    return out


def esk(path, url, erisim):
    """ESK karkas geri alım fiyat listesi: sözleşmeli besicilik geri alımı, piyasa fiyatı değildir."""
    ln = metin(path)
    baslik = next(x for x in ln if "KARKAS GERİ ALIM FİYAT LİSTESİ" in x)
    gecer = re.search(r"(\d\d)\.(\d\d)\.(\d{4})-(\d\d)\.(\d\d)\.(\d{4})", " ".join(ln))
    birim = next(x for x in ln if "TL/kg" in x)
    out, i = [], 0
    while i < len(ln):
        if ln[i] == "Geri alımlı" and i + 4 < len(ln):
            kap, deger = ln[i + 2], ln[i + 4]
            if sayi(deger) is not None:
                out.append(kayit(kurum="Et ve Süt Kurumu", pazar_turu="kamu_kurumu", fiyat_sinifi="sozlesmeli_geri_alim",
                                 bulten_tarihi=f"{gecer.group(3)}-{gecer.group(2)}-{gecer.group(1)}",
                                 urun_bultendeki=f"Karkas geri alım ({kap}, {ln[i + 3].lower()})", urun_anahtari="cattle",
                                 urun_sinifi="hayvansal_karkas", islem_durumu="liste_fiyati", en_az=f"{sayi(deger):g}",
                                 en_cok=f"{sayi(deger):g}", deger_metni=deger, para_birimi="TL", miktar_birimi="kg karkas",
                                 kaynak_url=url, kaynak_sha256=sha(path), erisim_tarihi=erisim,
                                 aciklama=f"{baslik}; geçerlilik {gecer.group(0)}; {birim}; ithal besilik sözleşmeli geri alım"))
            i += 5
        else:
            i += 1
    return out


def paket_karsilastir(paket, fiyatlar):
    """Paketin borsa satırlarını birincil kaynakla karşılaştırır: ayni / farkli / dogrulanamadi (neden)."""
    rows = list(csv.DictReader(open(paket / "depo-kapsami" / "borsa-urunleri.csv", encoding="utf-8-sig")))
    sonuc = []
    for r in rows:
        tarih = re.search(r"(\d{1,2}) Aralık (\d{4})", r["bulten"])
        tarih = f"{tarih.group(2)}-12-{int(tarih.group(1)):02d}" if tarih else ""
        aday = [f for f in fiyatlar if f["kurum"] == r["borsa"] and f["bulten_tarihi"] == tarih]
        if r["borsa"] == "Ulusal Süt Konseyi":
            durum = "hazinede_var: datasets/hayvancilik USK kaydı 24.30 TL/L (2026: 1 Mayıs -); yeni kayıt açılmadı"
            if r["en_az"].replace(",", ".") != "24.30":
                durum = "farkli: hazinedeki USK değeri 24.30"
        elif r["borsa"] == "Mersin Ticaret Borsası":
            durum = "dogrulanamadi: mersintb.org.tr bu ortamdan yanıt vermedi"
        elif r["borsa"] == "Et ve Süt Kurumu":
            durum = "dogrulanamadi: gösterilen adreste bu kalem yok; aynı sayfadaki yalnız karkas geri alım listesi alındı"
        elif not aday:
            durum = "dogrulanamadi: kaynak sayfa artık başka tarihi gösteriyor"
        else:
            if r["en_az"] == "İşlem yok":
                anahtar = sinif(r["urun"])[0]
                es = [f for f in aday if f["islem_durumu"] == "islem_yok" and f["urun_anahtari"] == anahtar]
            else:
                pk = sorted(float(x.replace(",", ".")) for x in re.findall(r"\d+,\d+", r["en_az"] + " " + r["en_cok"]))
                es = [f for f in aday if f["en_az"] and pk and abs(float(f["en_az"]) - pk[0]) < 0.006
                      and abs(float(f["en_cok"]) - pk[-1]) < 0.006]
            durum = ("ayni: " + ";".join(f["kayit_id"] for f in es)) if es else "farkli: aynı tarihli bültende bu değer yok"
        sonuc.append({"kurum": r["borsa"], "bulten": r["bulten"], "urun": r["urun"], "durum": durum})
    return sonuc


def hal(paket, aliases):
    """Hal ürünleri: ölçü birimi adın parantezinden (adet, bağ); yoksa paketin sütun başlığı (kg) ama kaynakta doğrulanmadı."""
    out = []
    for r in csv.DictReader(open(paket / "depo-kapsami" / "hal-urunleri.csv", encoding="utf-8-sig")):
        ad = r["urun_adi_bultendeki"].strip()
        olcu = "adet" if re.search(r"\(adet\)", ad, re.I) else "bağ" if re.search(r"\(bağ\)", ad, re.I) else "kg"
        taban = low(re.sub(r"\(.*", "", ad))
        anahtar = next((k for k, names in aliases.items() if taban in names or taban.split()[0] in names), "")
        if anahtar == "maize":
            anahtar = ""  # haldeki taze mısır sebzedir; tane mısırla (borsa, TÜİK tahıl) birleştirilmez
        out.append({"hal": r["hal"], "urun_bultendeki": ad, "olcu_birimi": olcu,
                    "olcu_kaynagi": "urun_adi_parantezi" if olcu != "kg" else "paket_sutun_basligi_dogrulanmadi",
                    "urun_anahtari": anahtar, "eslesme": "ad_tabani_yaklasik" if anahtar else "", "fiyat": "alinmadi",
                    "neden": "pakette bülten tarihi ve kaynak adresi yok; birim karışık (adet/bağ satırları TL/kg sütununda)"})
    return out


def medas_ozet():
    son, oz = {}, defaultdict(dict)
    with gzip.open(MEDAS, "rt", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    yil = max(r["year"] for r in rows)
    kodlar = defaultdict(lambda: defaultdict(set))
    for r in rows:
        if r["year"] != yil:
            continue
        key = MEDAS_PRODUCTS.get(r["product_name"], "")
        v = float(r["value"] or 0)
        if r["metric"] == "crop_production" and v > 0:
            kodlar[r["province"]][r["group"]].add(r["product_code"])
        if not key:
            continue
        d = oz[(r["province"], key)]
        alan = {"crop_production": "uretim_ton", "sown_area": "ekilen_alan_da", "orchard_area": "meyvelik_alan_da",
                "harvested_area": "hasat_alan_da"}.get(r["metric"])
        if alan:
            d[alan] = d.get(alan, 0) + v
    son["yil"] = yil
    return son, oz, kodlar, sorted({r["province"] for r in rows}), {r["product_code"]: r for r in rows}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--paket", required=True)
    a.add_argument("--sayfa", required=True)
    a.add_argument("--erisim", required=True)
    a.add_argument("--cikti", default=str(CIKTI))
    args = a.parse_args(argv)
    paket, sayfa, cikti = Path(args.paket), Path(args.sayfa), Path(args.cikti)
    cikti.mkdir(parents=True, exist_ok=True)

    fiyat = []
    for p in sorted(sayfa.glob("adana_*.pdf")):
        g = re.search(r"(\d\d)(\d\d)(\d{4})", p.name)
        fiyat += adana(p, f"https://adanatb.org.tr/wp-content/uploads/{g.group(3)}/{g.group(2)}/{g.group(0)}.pdf", args.erisim)
    if (sayfa / "gtb.html").exists():
        fiyat += gaziantep(sayfa / "gtb.html", "https://www.gtb.org.tr/salon-satis-fiyatlari", args.erisim)
    for p in sorted(sayfa.glob("polatli_??.??.????.json")):
        fiyat += polatli(p, "https://bulten.polatliborsa.org.tr/BultenGunluk.ashx", args.erisim)
    if (sayfa / "esk_karkas.html").exists():
        fiyat += esk(sayfa / "esk_karkas.html", "https://www.esk.gov.tr/tr/17489/Karkas-Geri-Alim-Fiyat-Listesi", args.erisim)
    ids = Counter(r["kayit_id"] for r in fiyat)
    if any(n > 1 for n in ids.values()):
        raise SystemExit(f"Mükerrer kayıt kimliği: {[k for k, n in ids.items() if n > 1]}")
    karsi = paket_karsilastir(paket, fiyat)
    eslesen = {i for k in karsi if k["durum"].startswith("ayni: ") for i in k["durum"][6:].split(";")}
    for f in fiyat:
        f["paket_karsilastirma"] = "pakette_ayni" if f["kayit_id"] in eslesen else "pakette_yok_ya_da_baska_tarih"
    fiyat.sort(key=lambda r: (r["kurum"], r["bulten_tarihi"], r["fiyat_sinifi"], r["urun_bultendeki"]))
    with open(cikti / "borsa_fiyatlari.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIYAT_ALAN)
        w.writeheader()
        w.writerows(fiyat)

    from app.comparison.match import ALIASES, normalize
    aliases = {k: {normalize(x) for x in v} for k, v in ALIASES.items()}
    aliases = {k: v | {low(x) for x in ALIASES[k]} for k, v in aliases.items()}
    hal_rows = hal(paket, aliases)
    with open(cikti / "hal_urun_kapsami.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(hal_rows[0]))
        w.writeheader()
        w.writerows(hal_rows)

    son, oz, kodlar, iller, kod_satir = medas_ozet()
    il_cd = {r["il"]: r for r in csv.DictReader(open(paket / "depo-kapsami" / "il-kapsami.csv", encoding="utf-8-sig"))}
    hal_il = {"Adana": "Adana", "Antalya": "Antalya", "Mersin": "Mersin"}
    anahtarlar = sorted(set(MEDAS_PRODUCTS.values()) | {f["urun_anahtari"] for f in fiyat if f["urun_anahtari"]})
    matris = []
    for il in iller:
        for k in anahtarlar:
            d = oz.get((il, k), {})
            fk = [f for f in fiyat if f["il"] == il and f["urun_anahtari"] == k]
            hk = [h for h in hal_rows if hal_il.get(h["hal"]) == il and h["urun_anahtari"] == k]
            if not d and not fk and not hk:
                continue
            uretim = d.get("uretim_ton")
            matris.append({
                "il": il, "urun_anahtari": k, "tuik_yil": son["yil"],
                "tuik_uretim_ton": "" if uretim is None else sayi_yaz(uretim),
                "uretim_durumu": "tuik_tablosunda_yok" if uretim is None else ("uretim_var" if uretim > 0 else "tuik_sifir_uretim"),
                "ekilen_alan_da": sayi_yaz(d["ekilen_alan_da"]) if "ekilen_alan_da" in d else "",
                "meyvelik_alan_da": sayi_yaz(d["meyvelik_alan_da"]) if "meyvelik_alan_da" in d else "",
                "borsa_fiyat_kaydi": len(fk), "borsa_kurumlari": ";".join(sorted({f["kurum"] for f in fk})),
                "borsa_islem_yok_kaydi": sum(f["islem_durumu"] == "islem_yok" for f in fk),
                "hal_bulteninde": "evet_dogrulanmadi" if hk else "",
                "hal_olcu_birimleri": ";".join(sorted({h["olcu_birimi"] for h in hk})),
            })
    with open(cikti / "il_urun_pazar_matrisi.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(matris[0]))
        w.writeheader()
        w.writerows(matris)

    tuik = list(csv.DictReader(open(paket / "tuik" / "tuik-urunler-tahillar.csv", encoding="utf-8-sig")))
    tahil_kod = {c for c, r in kod_satir.items() if r["group"].startswith("Tahıl")}
    rapor = {
        "note": "il-urun-kapsami paketi ile AgroEngine hazinelerinin karşılaştırması. Fiyatlar yalnız birincil kaynaktan; "
                "Çukurova Defteri içerik kapsamı AgroEngine veri kapsamından ayrı tutulur.",
        "publish_enabled": False, "erisim_tarihi": args.erisim,
        "paket_dosyalari": {str(p.relative_to(paket)): sha(p) for p in sorted(paket.rglob("*")) if p.is_file()},
        "kaynak_sayfalar": sorted({(f["kaynak_url"], f["kaynak_sha256"]) for f in fiyat}),
        "tuik_kod_karsilastirma": {
            "paket_kod": len(tuik), "agroengine_medas_tahil_kod": len(tahil_kod),
            "ortak": len({r["urun_kodu"] for r in tuik} & tahil_kod),
            "yalniz_pakette": [{"kod": r["urun_kodu"], "ad": r["urun_adi"]} for r in tuik if r["urun_kodu"] not in tahil_kod],
            "ad_farki": [{"kod": r["urun_kodu"], "paket": r["urun_adi"], "agroengine": kod_satir[r["urun_kodu"]]["product_name"]}
                         for r in tuik if r["urun_kodu"] in kod_satir and kod_satir[r["urun_kodu"]]["product_name"] != r["urun_adi"]],
            "katalog_anahtarli_kod": sum(1 for r in tuik if r["urun_kodu"] in kod_satir
                                         and MEDAS_PRODUCTS.get(kod_satir[r["urun_kodu"]]["product_name"])),
            "agroengine_sebze_kod": len({c for c, r in kod_satir.items() if r["group"] == "Sebzeler"}),
            "agroengine_meyve_kod": len({c for c, r in kod_satir.items() if r["group"].startswith("Meyve")}),
            "medas_yillar": "2004-" + son["yil"], "medas_il": len(iller),
        },
        "borsa_paket_dogrulama": karsi,
        "borsa_paket_ozet": dict(Counter(k["durum"].split(":")[0] for k in karsi)),
        "fiyat_kaydi": len(fiyat), "fiyat_birim_tam": sum(f["birim"] != KG for f in fiyat),
        "fiyat_islem_yok": sum(f["islem_durumu"] == "islem_yok" for f in fiyat),
        "hal_olcu": {f"{a}|{b}": n for (a, b), n in sorted(Counter((h["hal"], h["olcu_birimi"]) for h in hal_rows).items())},
        "il_kapsami": [{"il": il, "tuik_tahil_kod_uretim": len(kodlar[il].get("Tahıllar Ve Diğer Bitkisel Ürünler", ())),
                        "tuik_sebze_kod_uretim": len(kodlar[il].get("Sebzeler", ())),
                        "tuik_meyve_kod_uretim": len(kodlar[il].get("Meyveler Içecek Ve Baharat Bitkileri", ())),
                        "borsa_fiyat_kaydi": sum(f["il"] == il for f in fiyat),
                        "hal_bulteni": il in hal_il.values(), "hayvan_sayisi": "veri_yok"} for il in iller],
        "hayvansal": {"il_hayvan_sayisi": "AgroEngine'de yok (yalnız il karma yem üretimi 2025, K3). TÜİK MEDAS 'Hayvancılık "
                                          "İstatistikleri' bu ortamdan kapalı; editör Excel indirmesiyle official_tables MEDAS yoluna alınabilir.",
                      "eksik": "hay-11"},
        "cukurova_defteri_icerik_kapsami": {
            "not": "Bu bölüm Çukurova Defteri (ayrı depo) yazı kapsamıdır; AgroEngine veri kapsamı değildir.",
            "yazida_gecmeyen_il": sorted(il for il, r in il_cd.items() if str(r.get("adi_gecen_yazi_sayfa_sayisi", "0")) in ("0", "")),
            "fiyat_sayfasi_olan_il": sorted(il for il, r in il_cd.items() if r.get("hal_fiyat_sayfasi") or r.get("borsa_verisi")),
            "hayvansal": {r["hayvan_veya_urun"]: r[next(c for c in r if c.startswith("gecen"))]
                          for r in csv.DictReader(open(paket / "depo-kapsami" / "hayvansal-kapsam.csv", encoding="utf-8-sig"))},
        },
    }
    onceki = cikti / "il_urun_kapsami.json"
    if onceki.exists():  # elle doğrulanmış AGROVOC aday listesi yeniden üretimde korunur
        eski = json.loads(onceki.read_text(encoding="utf-8"))
        if "agrovoc_aday_kavramlar" in eski:
            rapor["agrovoc_aday_kavramlar"] = eski["agrovoc_aday_kavramlar"]
    (cikti / "il_urun_kapsami.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"fiyat": len(fiyat), "hal": len(hal_rows), "matris": len(matris),
                      "paket_dogrulama": rapor["borsa_paket_ozet"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
