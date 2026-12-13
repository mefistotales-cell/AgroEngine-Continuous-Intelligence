"""Türkiye tarım ekonomisi girdi literatürü: OpenAlex üstverisinden tarımla ilgili kayıtlar.

Girdi, editörün verdiği ara dosya (başka bir araçla OpenAlex'ten üç konu sorgusuyla derlenmiş,
1.167 kayıt). OpenAlex üstverisi CC0'dır. Ara dosyada konu dışı kayıtlar çok (özellikle
``enerji_etkinlik``: bankacılık, hastane, otomotiv veri zarflama çalışmaları), bu yüzden kural
tabanlı bir başlık süzgeci uygulanır (yapay zekâ yok):

  * başlık Türkçe harf kurallarıyla küçültülür (İ→i, I→ı);
  * tarım terimleri kelime başına bağlıdır (Türkçe ekler sonda kalır: "pamuk" → "pamukta");
  * kısa ve çok anlamlı kökler (sera, elma, bağ, bal) tam sözcük ya da sayılı biçimlerle sınırlanır;
  * aynı başlık (küçültülmüş) bir kez tutulur, atıfı yüksek olan kalır.

Kullanım: python scripts/girdi_literaturu.py --dosya ARA.parquet|ARA.csv
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "datasets" / "maliyet"
ALANLAR = ["openalex_id", "kategori", "yil", "tur", "baslik", "yazarlar", "kurumlar", "dergi_kaynak",
           "atif_sayisi", "acik_erisim", "pdf_veya_url", "doi", "eslesen_terim"]

_KOKLER = [
    # genel tarım ve işletme
    r"tar[ıi]m", r"tarla", r"çiftçi", r"çiftlik", r"zirai", r"ziraat", r"üretici", r"mekanizasyon", r"traktör",
    r"hasat", r"tohum", r"fide", r"gübre", r"pestisit", r"zirai ilaç", r"sulama", r"yem\b", r"yemler", r"yem bitki",
    r"organik tarım", r"kooperatif", r"tarımsal",
    # hayvancılık
    r"hayvanc", r"sığır", r"buzağı", r"inek", r"manda", r"koyun", r"keçi", r"kuzu", r"kanatlı", r"tavuk", r"broiler",
    r"yumurta", r"arıcılık", r"bal\b", r"bal üretim", r"süt\b", r"süt sığır", r"sütçü", r"besi\b", r"besicilik",
    r"su ürünleri", r"alabalık", r"çipura", r"levrek",
    # bitkisel üretim
    r"sera\b", r"seralar", r"seracılık", r"örtüaltı", r"bahçe", r"meyve", r"sebze", r"bağ\b", r"bağlar", r"bağcılık",
    r"üzüm", r"zeytin", r"fındık", r"fıstık", r"ceviz", r"badem", r"narenciye", r"turunçgil", r"portakal", r"limon",
    r"mandalina", r"elma\b", r"elma üretim", r"kayısı", r"kiraz", r"şeftali", r"çilek", r"muz\b", r"domates",
    r"biber", r"patates", r"soğan", r"hıyar", r"karpuz", r"kavun", r"pamuk", r"buğday", r"arpa\b", r"arpa üretim",
    r"mısır (?:bitki|çeşit|üret|tarım|piyasa|sap|ekim|hasat|yetiş|silaj|tarla)", r"zea mays", r"dane mısır",
    r"şekerpancar", r"keten", r"safran", r"kahve üretim", r"piliç", r"ruminant", r"küspe", r"büyükbaş", r"küçükbaş",
    r"kırsal", r"tkdk", r"üretimden bağımsız destek", r"organik (?:üret|ürün|süt|vadi)", r"arazi kullan", r"hayvan besle", r"silajlık", r"silaj", r"çeltik", r"ayçiçeği", r"soya", r"kanola", r"şeker pancar",
    r"tütün", r"çay\b", r"çay üretim", r"nohut", r"mercimek", r"fasulye", r"baklagil", r"hububat", r"tahıl", r"yonca",
    r"anason", r"kimyon", r"haşhaş", r"lavanta", r"gül\b", r"yağ gülü", r"mantar üretim", r"kekik", r"aspir",
    r"ayva", r"armut", r"susam", r"kivi", r"nar\b", r"nar üretim", r"incir", r"erik", r"vişne", r"kestane", r"dut\b",
    r"kabak", r"patlıcan", r"ıspanak", r"marul", r"havuç", r"sarımsak", r"lahana", r"brokoli", r"karnabahar",
    r"enginar", r"yulaf", r"çavdar", r"tritikale", r"kenevir", r"yetiştiricil",
    # İngilizce
    r"agricultur", r"agro", r"agri", r"farm", r"crop", r"livestock", r"dairy", r"cattle", r"poultry", r"broiler",
    r"irrigat", r"fertili[sz]", r"pesticide", r"wheat", r"maize", r"cotton", r"hazelnut", r"olive", r"greenhouse",
    r"orchard", r"harvest", r"pepper", r"saffron", r"rural", r"tomato", r"sugar beet", r"tobacco", r"sheep", r"goat", r"beekeep", r"honey",
]
TERIM = re.compile(r"(?<![\wçğıöşü])(?:" + "|".join(_KOKLER) + r")")
# Kökün içinde geçse de tarım sayılmayan sözcükler
DISLA = re.compile(r"(?<![\wçğıöşü])(?:rüzg[aâ]r çiftli\w*|seramik|elmas|bahçeşehir|limon\w*\s+asid|muz\w*ik|farmas\w*|farmakol\w*)")


def kucult(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower()


def tarim_terimi(baslik):
    """Başlıkta geçen ilk tarım terimi; yoksa ``None``.

    Türkçe küçültme (I→ı) büyük harfli İngilizce başlıkta terimi bozar ("AGRICULTURAL" → "agrıcultural"),
    bu yüzden düz küçültme de denenir.
    """
    for k in (kucult(baslik), (baslik or "").lower()):
        m = TERIM.search(DISLA.sub(" ", k))
        if m:
            return m.group(0)
    return None


def oku(dosya):
    dosya = Path(dosya)
    if dosya.suffix == ".parquet":
        import pandas as pd

        return pd.read_parquet(dosya).to_dict("records")
    with open(dosya, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def temiz(v):
    if v is None or (isinstance(v, float) and v != v):
        return ""
    return v


def sec(kayitlar):
    secilen = {}
    for r in kayitlar:
        terim = tarim_terimi(r.get("baslik"))
        if not terim:
            continue
        s = {k: temiz(r.get(k)) for k in ALANLAR[:-1]}
        s["yil"] = int(float(s["yil"])) if s["yil"] != "" else ""
        s["atif_sayisi"] = int(float(s["atif_sayisi"] or 0))
        s["acik_erisim"] = int(str(s["acik_erisim"]).lower() in ("true", "1"))
        s["eslesen_terim"] = terim
        anahtar = " ".join(kucult(s["baslik"]).split())
        eski = secilen.get(anahtar)
        if eski is None or (s["atif_sayisi"], s["openalex_id"]) > (eski["atif_sayisi"], eski["openalex_id"]):
            secilen[anahtar] = s
    return sorted(secilen.values(), key=lambda s: (s["kategori"], -(s["yil"] or 0), s["openalex_id"]))


def yaz(dosya, cikti=CIKTI):
    dosya, cikti = Path(dosya), Path(cikti)
    kayit = oku(dosya)
    secilen = sec(kayit)
    eslesen = sum(1 for r in kayit if tarim_terimi(r.get("baslik")))
    t = io.StringIO()
    w = csv.DictWriter(t, fieldnames=ALANLAR, lineterminator="\n")
    w.writeheader()
    w.writerows(secilen)
    (cikti / "girdi_literaturu.csv.gz").write_bytes(gzip.compress(t.getvalue().encode("utf-8"), mtime=0))

    def say(satirlar, alan):
        d = {}
        for s in satirlar:
            d[str(s.get(alan))] = d.get(str(s.get(alan)), 0) + 1
        return dict(sorted(d.items()))

    manifest = {
        "kaynak": {
            "tur": "ara_dosya",
            "dosya": dosya.name.split("-", 1)[-1],
            "bayt": dosya.stat().st_size,
            "sha256": hashlib.sha256(dosya.read_bytes()).hexdigest(),
            "satir": len(kayit),
            "kategori": say(kayit, "kategori"),
            "koken": ("Editörün 11 Aralık 2026'da verdiği dosya; başka bir araçla OpenAlex'ten üç konu sorgusuyla "
                      "(girdi_kullanimi, uretim_maliyeti, enerji_etkinlik) derlenmiş. Sorgu metinleri ve tarih bilinmiyor."),
        },
        "uretim": date.today().isoformat(),
        "lisans": "OpenAlex üstverisi CC0; tam metinlerin lisansı her yayının kendisine aittir.",
        "yontem": {"kural": "yalnız başlık, Türkçe küçültme, kelime başına bağlı terim",
                   "terimler": TERIM.pattern, "dislanan": DISLA.pattern,
                   "tekrar": "küçültülmüş başlık aynıysa atıfı yüksek olan kalır"},
        "sinirlar": [
            "Ön elemedir, kanıt değildir: kayıtlar okunmadı, bulgu çıkarılmadı.",
            "Başlığında tarım terimi olmayan tarım çalışmaları (ör. yalnız ilçe adı ve 'etkinlik' geçen) elenmiş olabilir.",
            "Türkçe başlıkta 'Mısır' ülke adı da olabilir; yalnız 'mısır üretim' ve 'dane mısır' alınır.",
            "Kategori ara dosyanınkidir; yeniden sınıflandırılmadı.",
        ],
        "ozet": {
            "kayit": len(secilen),
            "elenen_konu_disi": len(kayit) - eslesen,
            "elenen_tekrar": eslesen - len(secilen),
            "kategori": say(secilen, "kategori"),
            "tur": say(secilen, "tur"),
            "acik_erisim": sum(s["acik_erisim"] for s in secilen),
            "doi_var": sum(bool(s["doi"]) for s in secilen),
        },
    }
    (cikti / "girdi_literaturu_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                                         encoding="utf-8")
    print(json.dumps(manifest["ozet"], ensure_ascii=False))
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dosya", required=True)
    yaz(ap.parse_args(argv).dosya)


if __name__ == "__main__":
    main()
