"""AQUASTAT toplu indirme (editör yüklemesi: AQUASTAT_Statistics_Bulk_Download_-_Review_English.zip, SHA-256 0b8f462d…) -> hazine satırları.
Kurallar (FAOSTAT ile aynı): değer dönüştürülmez/hesaplanmaz. I (taşıma/enterpolasyon) ve W (WaPOR uydu modeli türevi) hiç girilmez.
E (AQUASTAT tahmini/hesabı) miktarlarda girilmez; yalnız oran, yüzde, kişi başı ve endeks göstergelerinde girilir. A ve X girilir.
kayitlar(csv_yolu) -> (iso3, sayfa, alanlar) üreteci."""
import csv, collections, re
from fao_ek import iso_of, sayi

SAYFA = "Su kaynakları AQUASTAT (ek)"
URL = "https://data.apps.fao.org/aquastat/?lang=en"
ERS = "2026-12-12 (editör yüklemesi; AQUASTAT toplu indirme zip'i, SHA-256 0b8f462d…)"
LIS = "FAO AQUASTAT kullanım koşulları (dosyada yazmıyor; FAO veri lisansı doğrulanmalı)"
DOG = "Toplu CSV'den birebir okundu"
GV = {"A": "resmî rakam (AQUASTAT bayrağı A)", "X": "uluslararası kuruluştan alınmış rakam (AQUASTAT bayrağı X)",
      "E": "AQUASTAT hesabı (bayrak E; oran/yüzde/kişi başı/endeks, tahmin miktarı değil)"}
ORAN_B = {"%", "m3/inhab/year", "m3/inhab", "inhab/km2", "US$/m3", "current US$/inhab", ""}
ORAN_K = ("% ", "ratio", "index", "per capita", "intensity", "efficiency", "water stress", "variability", "occurrence")
SAY, ATLA = collections.Counter(), collections.Counter()


def oran_mi(var, unit):
    v = var.lower()
    return unit.strip() in ORAN_B or any(k in v for k in ORAN_K) or v.startswith("%")


def kayitlar(yol):
    for x in csv.DictReader(open(yol, encoding="utf-8-sig")):
        v, f = x["Value"], (x["Symbol"] or "").strip()
        if v in ("", None):
            continue
        y = int(x["Year"]) if x["Year"].isdigit() else None
        var, un = x["Variable"].strip(), (x["Unit"] or "").strip()
        if f == "I" or f == "W" or (f == "E" and not oran_mi(var, un)) or f not in ("A", "X", "E"):
            ATLA[f] += 1
            continue
        iso = iso_of(x["M49"])
        if not iso:
            ATLA["ülke kodu yok (bölge toplamı)"] += 1
            continue
        SAY[f] += 1
        yield iso, SAYFA, dict(İlçe_veya_alt_bölge="Ülke geneli", Yıl=y, Konu=var, Gösterge="AQUASTAT", Ay=None, Değer=sayi(v), Birim=un or None,
                               Kaynak_URL=URL, Belge_sayfası=f"AQUASTAT değişkeni: {var}", Erişim_tarihi=ERS, Kaynak_lisansı=LIS,
                               Güvenilirlik="Uluslararası resmî istatistik: " + GV[f], Doğrulama_durumu=DOG,
                               Not=(f"DİKKAT: {y} değeri, 2026 değil." if y != 2026 else None))
