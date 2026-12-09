"""Hayvancılık hesapları. Kaynaksız katsayı koymaz.

Süt-yem paritesi, litre başı maliyet ve besin başına yem maliyeti yalnız verilen sayılarla
çalışır. Eksik girdi boş sonuçtur. Para, SAGP ve endeks çevirisi de aynı kurala uyar.
Ölçüm, tahmin ve model aynı karşılaştırmaya girmez.
"""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# Tanımı birebir olan çarpanlar. Litre-kilogram ve döviz burada yok.
BIRIM_CARPAN = {
    ("t", "kg"): Decimal(1000),
    ("kg", "t"): Decimal("0.001"),
    ("ton", "kg"): Decimal(1000),
    ("kg", "ton"): Decimal("0.001"),
    ("1000 head", "head"): Decimal(1000),
    ("1000 Head", "Head"): Decimal(1000),
    ("1000 An", "An"): Decimal(1000),
}


def sayi(value, ad="sayı"):
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f"{ad} sayı olmalı")
    if not number.is_finite():
        raise ValueError(f"{ad} sonlu olmalı")
    return number


def _para(number):
    return format(number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def sut_yem_paritesi(sut_fiyati, yem_fiyati, *, sut_birim, yem_birim):
    """TL/L bölü TL/kg. Sonuç, bir litre süt fiyatının aldığı yem kütlesi (kg/L)."""
    if (sut_birim, yem_birim) not in {("TL/L", "TL/kg"), ("TL/litre", "TL/kg"), ("TL/lt", "TL/kg")}:
        return {"durum": "karsilastirilamaz", "deger": None,
                "neden": f"tanımlı çarpan yok: {sut_birim} / {yem_birim}"}
    sut, yem = sayi(sut_fiyati, "süt fiyatı"), sayi(yem_fiyati, "yem fiyatı")
    if yem == 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "yem fiyatı sıfır"}
    if sut < 0 or yem < 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "negatif fiyat"}
    return {"durum": "hesap", "olcum_turu": "hesap", "deger": _para(sut / yem), "birim": "kg/L",
            "tanim": "Süt fiyatı (TL/L) / yem fiyatı (TL/kg). Destek eklenmez.",
            "neden": ""}


def litre_basi_maliyet(*, yem_tl_gun, diger_tl_gun, gelir_tl_gun, sut_lt_gun, kapsam):
    """(yem + diğer gider - düşülen gelir) / günlük süt. Kapsam metni zorunlu. Eksik kalemde toplam yok."""
    alanlar = {"yem_tl_gun": yem_tl_gun, "diger_tl_gun": diger_tl_gun,
               "gelir_tl_gun": gelir_tl_gun, "sut_lt_gun": sut_lt_gun}
    eksik = [ad for ad, deger in alanlar.items() if deger in (None, "")]
    if not str(kapsam or "").strip():
        eksik.append("kapsam")
    if eksik:
        return {"durum": "kanit_gerekli", "deger": None, "birim": "TL/L", "eksik": eksik,
                "neden": "eksik kalemle litre maliyeti yazılmaz"}
    yem, diger, gelir, sut = (sayi(alanlar[k], k) for k in ("yem_tl_gun", "diger_tl_gun", "gelir_tl_gun", "sut_lt_gun"))
    if sut <= 0:
        return {"durum": "hesaplanamadi", "deger": None, "birim": "TL/L", "neden": "süt miktarı sıfır ya da negatif"}
    net = yem + diger - gelir
    return {"durum": "hesap", "olcum_turu": "hesap", "deger": _para(net / sut), "birim": "TL/L",
            "kapsam": str(kapsam).strip(), "net_tl_gun": _para(net), "neden": ""}


def besin_maliyeti(fiyat_tl_kg, *, km_orani=None, enerji_mj_kg=None, enerji_temeli=None, protein_orani=None):
    """Kuru madde, enerji ve protein başına TL. Besin değeri yoksa o kalem kanıt gerekli kalır."""
    fiyat = sayi(fiyat_tl_kg, "fiyat") if fiyat_tl_kg not in (None, "") else None
    out = {"durum": "hesap", "olcum_turu": "hesap", "kalemler": {}}
    if fiyat is None or fiyat < 0:
        out["kalemler"]["fiyat"] = {"durum": "kanit_gerekli", "deger": None, "neden": "yem fiyatı yok"}
        return out
    if km_orani in (None, ""):
        out["kalemler"]["km"] = {"durum": "kanit_gerekli", "deger": None, "neden": "kuru madde oranı kaydı yok"}
    else:
        km = sayi(km_orani, "kuru madde")
        if not (Decimal(0) < km <= 1):
            raise ValueError("kuru madde oranı 0 ile 1 arasında olmalı")
        out["kalemler"]["km"] = {"durum": "hesap", "deger": _para(fiyat / km), "birim": "TL/kg KM"}
    if enerji_mj_kg in (None, ""):
        out["kalemler"]["enerji"] = {"durum": "kanit_gerekli", "deger": None, "neden": "enerji değeri kaydı yok"}
    elif enerji_temeli not in ("yas", "km"):
        out["kalemler"]["enerji"] = {"durum": "karsilastirilamaz", "deger": None,
                                     "neden": "enerji temeli yas ya da km olarak yazılmalı"}
    else:
        enerji = sayi(enerji_mj_kg, "enerji")
        if enerji <= 0:
            out["kalemler"]["enerji"] = {"durum": "hesaplanamadi", "deger": None, "neden": "enerji sıfır"}
        elif enerji_temeli == "km" and km_orani in (None, ""):
            out["kalemler"]["enerji"] = {"durum": "kanit_gerekli", "deger": None,
                                         "neden": "kuru madde başına enerji için kuru madde oranı da gerekli"}
        else:
            payda = enerji if enerji_temeli == "yas" else enerji * sayi(km_orani, "kuru madde")
            out["kalemler"]["enerji"] = {"durum": "hesap", "deger": _para(fiyat / payda), "birim": "TL/MJ",
                                         "temel": enerji_temeli}
    if protein_orani in (None, ""):
        out["kalemler"]["protein"] = {"durum": "kanit_gerekli", "deger": None, "neden": "protein oranı kaydı yok"}
    else:
        protein = sayi(protein_orani, "protein")
        if not (Decimal(0) < protein <= 1):
            raise ValueError("protein oranı 0 ile 1 arasında olmalı")
        out["kalemler"]["protein"] = {"durum": "hesap", "deger": _para(fiyat / protein), "birim": "TL/kg protein"}
    return out


def birim_donustur(deger, kaynak, hedef, *, yogunluk_kg_l=None):
    if kaynak == hedef:
        return {"durum": "ayni_birim", "deger": format(sayi(deger), "f"), "birim": hedef, "neden": ""}
    carpan = BIRIM_CARPAN.get((kaynak, hedef))
    if carpan is not None:
        return {"durum": "hesap", "deger": format(sayi(deger) * carpan, "f"), "birim": hedef, "neden": ""}
    if {kaynak, hedef} <= {"L", "kg", "litre"}:
        if yogunluk_kg_l in (None, ""):
            return {"durum": "karsilastirilamaz", "deger": None, "birim": hedef,
                    "neden": "litre ile kilogram için kaynaklı yoğunluk yok"}
        yogunluk = sayi(yogunluk_kg_l, "yoğunluk")
        if yogunluk <= 0:
            return {"durum": "hesaplanamadi", "deger": None, "neden": "yoğunluk sıfır"}
        say = sayi(deger)
        sonuc = say * yogunluk if kaynak in ("L", "litre") else say / yogunluk
        return {"durum": "hesap", "deger": format(sonuc, "f"), "birim": hedef, "neden": ""}
    return {"durum": "karsilastirilamaz", "deger": None, "birim": hedef,
            "neden": f"tanımlı çarpan yok: {kaynak} -> {hedef}"}


def endeksle(deger, endeks_donem, endeks_baz, *, ayni_endeks):
    """Aynı endeksin iki noktası. Tüketici enflasyonu ya da SAGP diye adlandırılmaz."""
    if not ayni_endeks:
        return {"durum": "karsilastirilamaz", "deger": None, "neden": "endeks kimliği farklı"}
    if endeks_donem in (None, "") or endeks_baz in (None, ""):
        return {"durum": "kanit_gerekli", "deger": None, "neden": "endeks noktası yok"}
    donem, baz = sayi(endeks_donem, "endeks"), sayi(endeks_baz, "baz endeks")
    if donem == 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "endeks sıfır"}
    return {"durum": "hesap", "olcum_turu": "hesap", "deger": _para(sayi(deger) * baz / donem),
            "neden": "aynı endeks, SAGP değil"}


def doviz_cevir(deger, kur, *, yon):
    if kur in (None, ""):
        return {"durum": "kanit_gerekli", "deger": None, "neden": "kaynaklı kur yok"}
    if yon not in ("carpan", "bolen"):
        raise ValueError("yon carpan ya da bolen olmalı")
    oran = sayi(kur, "kur")
    if oran <= 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "kur sıfır ya da negatif"}
    sonuc = sayi(deger) * oran if yon == "carpan" else sayi(deger) / oran
    return {"durum": "hesap", "olcum_turu": "hesap", "deger": _para(sonuc), "neden": ""}


def sagp(deger, katsayi):
    if katsayi in (None, ""):
        return {"durum": "karsilastirilamaz", "deger": None,
                "neden": "SAGP katsayısı bu kayıtlarda yok"}
    oran = sayi(katsayi, "SAGP")
    if oran <= 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "SAGP katsayısı sıfır ya da negatif"}
    return {"durum": "hesap", "olcum_turu": "hesap", "deger": _para(sayi(deger) / oran), "neden": ""}


def kiyas(a, b):
    """Aynı gösterge, dönem, birim ve ölçüm türü değilse sayı yazılmaz."""
    for alan in ("gosterge", "donem", "birim", "olcum_turu", "tur"):
        if a.get(alan) != b.get(alan):
            return {"durum": "karsilastirilamaz", "deger": None, "neden": f"{alan} farklı"}
    sol, sag = sayi(a["deger"]), sayi(b["deger"])
    if sol == 0:
        return {"durum": "hesaplanamadi", "deger": None, "neden": "taban değer sıfır"}
    fark = (sag - sol) / abs(sol) * 100
    return {"durum": "hesap", "deger": _para(fark), "birim": "yuzde",
            "neden": "aynı gösterge, dönem, birim ve ölçüm türü"}
