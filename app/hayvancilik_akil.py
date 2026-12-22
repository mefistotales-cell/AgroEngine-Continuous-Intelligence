"""Soru, alt soru, kanıt. Aynı köken bağımsız sayılmaz. Çelişki ve belirsizlik açık yazılır.

Reçete üretmez. Altı karar sorusu kanıtsızsa 'kanıt gerekli' kalır. Kök neden şablonundaki
boş yer de atlanmaz.
"""
import re
from decimal import Decimal

from app.hayvancilik_hesap import litre_basi_maliyet, sut_yem_paritesi

KOK_NEDEN = (
    ("turkiye_durumu", "Türkiye'de durum"),
    ("dunya_ornekleri", "Dünyadan örnek"),
    ("bilimsel_kanit", "Bilimsel kanıt"),
    ("ekonomik_etki", "Ekonomik etki"),
    ("uygulanabilir_secenekler", "Uygulanabilir seçenek"),
)
ALTI_SORU = (
    ("problem", "Hangi sorunu, hangi nedeni çözüyor?", "Çiftçinin yaşadığı sorunu ve nedenini gösteren kaynak"),
    ("why_not", "Türkiye'de neden uygulanmıyor?", "Engeli gösteren kurum raporu, saha araştırması ya da üretici kaydı"),
    ("farmer_gain", "Çiftçiye ne kazandırabilir?", "Kaynaklı verim, kalite, kayıp, iş gücü ya da gelir etkisi"),
    ("institutions", "Hangi kurumlar sorumluluk almalı?", "Güncel görev tanımı olan resmî metin"),
    ("cukurova_pilot", "Türkiye'nin hangi bölgesinde, nasıl denenebilir?", "İl, süre ve sayısal hedef"),
    ("failure", "Başarısız olma ihtimali nedir?", "Sayısal olasılık yazılmaz. Kaynaklı risk kaydı gerekir"),
)
UYARI = "Bu metin yem formülü ya da veteriner tedavisi değildir. Uygulama için yetkili uzmanın onayı gerekir."
OLCUM_SIRASI = ("olcum", "tahmin", "model", "hesap", "dis_kurum", "seri_kirilmasi")


def _kayitlar(kayitlar):
    return [k for k in kayitlar if k.get("deger") not in (None, "") and k.get("kanit_duzeyi") != "reklam"]


def filtrele(kayitlar, filtre):
    out = []
    for kayit in _kayitlar(kayitlar):
        if all(kayit.get(alan) == deger for alan, deger in filtre.items()):
            out.append(kayit)
    return out


def ayir(kayitlar):
    out = {ad: [] for ad in OLCUM_SIRASI}
    for kayit in _kayitlar(kayitlar):
        out.setdefault(kayit["olcum_turu"], []).append(kayit)
    return out


def celiskiler(kayitlar):
    """Aynı anahtarda farklı değer. Farklı köken bağımsız çelişkidir. Aynı köken revizyon ya da tablo içi farktır."""
    gruplar = {}
    for kayit in _kayitlar(kayitlar):
        anahtar = (kayit["ulke"], kayit.get("il") or "", kayit["tur"], kayit["gosterge"],
                   kayit["donem"], kayit["birim"], kayit["olcum_turu"])
        gruplar.setdefault(anahtar, []).append(kayit)
    out = []
    for anahtar, rows in gruplar.items():
        koken = {}
        for row in rows:
            koken.setdefault(row["koken_id"], set()).add(str(row["deger"]))
        degerler = set()
        for vals in koken.values():
            degerler |= vals
        if len(degerler) < 2:
            continue
        bagimsiz = len(koken) > 1
        out.append({
            "ulke": anahtar[0], "il": anahtar[1], "tur": anahtar[2], "gosterge": anahtar[3],
            "donem": anahtar[4], "birim": anahtar[5], "olcum_turu": anahtar[6],
            "turu": "bagimsiz_celiski" if bagimsiz else "ayni_koken",
            "kokenler": {ad: sorted(vals) for ad, vals in koken.items()},
        })
    return out


def bagimsiz_kokenler(kayitlar):
    return sorted({k["koken_id"] for k in _kayitlar(kayitlar)})


def belirsizlik(kayitlar, celiski_listesi):
    if any(c["turu"] == "bagimsiz_celiski" for c in celiski_listesi):
        return "celiskili"
    dolu = _kayitlar(kayitlar)
    if not dolu:
        return "kanit_yetersiz"
    # Yüksek, aynı ülke, gösterge, dönem ve birimde iki kökenin örtüşmesidir.
    # Farklı ülkelerin resmi sayıları birbirini doğrulamaz.
    ayni = {}
    for kayit in dolu:
        if kayit["olcum_turu"] != "olcum":
            continue
        anahtar = (kayit["ulke"], kayit["gosterge"], kayit["donem"], kayit["birim"])
        ayni.setdefault(anahtar, set()).add(kayit["koken_id"])
    if any(len(koken) >= 2 for koken in ayni.values()):
        return "yuksek"
    if ayni:
        return "orta"
    if any(k["olcum_turu"] == "hesap" and k["kanit_duzeyi"] in ("K1", "K2") for k in dolu):
        return "orta"
    if any(k["olcum_turu"] in ("tahmin", "model", "dis_kurum") for k in dolu):
        return "dusuk"
    return "dusuk"


def _atif(kayitlar, n=3):
    urls = []
    for kayit in kayitlar:
        url = kayit.get("kaynak_url")
        if url and url not in urls:
            urls.append(url)
        if len(urls) >= n:
            break
    return urls


def _sayi_metin(kayit):
    return f"{kayit['deger']} {kayit['birim']} ({kayit['donem']}, {kayit['olcum_turu']}, {kayit['koken_id']})"


def slot_metni(kayitlar, *, bos_gerekce):
    dolu = _kayitlar(kayitlar)
    if not dolu:
        return {"durum": "kanit gerekli", "metin": "kanıt gerekli: " + bos_gerekce, "kayit_id": [], "atif": []}
    parcalar = []
    for tur in OLCUM_SIRASI:
        grup = [k for k in dolu if k["olcum_turu"] == tur]
        if not grup:
            continue
        ornek = "; ".join(_sayi_metin(k) for k in grup[:4])
        fazlasi = f" Toplam {len(grup)} kayıt." if len(grup) > 4 else ""
        parcalar.append(f"{tur}: {ornek}.{fazlasi}")
    return {"durum": "kayitli", "metin": " ".join(parcalar), "kayit_id": [k["kayit_id"] for k in dolu[:8]],
            "atif": _atif(dolu)}


def kok_neden(slotlar):
    """Beş yerin hepsi durur. Boş yer 'kanıt gerekli' olur."""
    out = []
    for anahtar, baslik in KOK_NEDEN:
        gelen = slotlar.get(anahtar)
        if not gelen or gelen.get("durum") != "kayitli":
            gerekce = (gelen or {}).get("metin") or "kanıt gerekli: bu başlık için kayıt yok"
            out.append({"anahtar": anahtar, "baslik": baslik, "durum": "kanıt gerekli", "metin": gerekce, "atif": []})
        else:
            out.append({"anahtar": anahtar, "baslik": baslik, "durum": "kayitli", "metin": gelen["metin"],
                        "atif": gelen.get("atif") or []})
    return out


def alti_soru():
    return [{"anahtar": anahtar, "soru": soru, "durum": "kanıt gerekli", "gereken": gereken} for anahtar, soru, gereken in ALTI_SORU]


_AYLAR = {"ocak": 1, "şubat": 2, "subat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "mayis": 5, "haziran": 6,
         "temmuz": 7, "ağustos": 8, "agustos": 8, "eylül": 9, "eylul": 9, "ekim": 10, "kasım": 11, "kasim": 11,
         "aralık": 12, "aralik": 12}


def donem_aylari(donem):
    """Metindeki ay adlarının aralığı. '1 Ocak - 31 Mart 2026' ocak, şubat ve martı kapsar."""
    metin = str(donem).lower()
    tam = re.fullmatch(r"(20\d\d)-(\d\d)", str(donem).strip())
    if tam:
        return {str(donem).strip()}
    yil = re.search(r"(20\d\d)", metin)
    if not yil:
        return set()
    nolar = sorted({no for ad, no in _AYLAR.items() if re.search(rf"(?<![a-zçğıöşü]){ad}(?![a-zçğıöşü])", metin)})
    if not nolar:
        return set()
    return {f"{yil.group(1)}-{i:02d}" for i in range(nolar[0], nolar[-1] + 1)}


def parite_karsilastir(kayitlar, *, ay, sut_gosterge="cig_sut_tavsiye_fiyati", yem_gosterge="sut_yemi_fiyati",
                      parite_gosterge="sut_yem_paritesi"):
    """Yayımlanmış parite ile fiyat oranını yan yana koyar. Örtüşme formül kanıtı sayılmaz."""
    pariteler = [k for k in filtrele(kayitlar, {"gosterge": parite_gosterge, "donem": ay, "ulke": "Türkiye"})]
    yemler = [k for k in filtrele(kayitlar, {"gosterge": yem_gosterge, "donem": ay, "ulke": "Türkiye"})]
    sutler = [k for k in _kayitlar(kayitlar) if k["gosterge"] == sut_gosterge and k["ulke"] == "Türkiye" and ay in donem_aylari(k["donem"])]
    if len(pariteler) != 1 or len(yemler) != 1 or not sutler:
        return {"durum": "kanit_gerekli", "neden": "aynı ay için tek parite, tek yem fiyatı ve süt fiyatı birlikte yok",
                "oranlar": []}
    oranlar = []
    for sut in sutler:
        hesap = sut_yem_paritesi(sut["deger"], yemler[0]["deger"], sut_birim="TL/L", yem_birim="TL/kg")
        if hesap["durum"] != "hesap":
            continue
        fark = abs(Decimal(hesap["deger"]) - Decimal(pariteler[0]["deger"]))
        oranlar.append({"sut_donem": sut["donem"], "sut_deger": sut["deger"], "yem_deger": yemler[0]["deger"],
                        "oran": hesap["deger"], "yayinlanan_parite": pariteler[0]["deger"],
                        "fark": format(fark, "f"), "yakin": fark <= Decimal("0.02")})
    return {"durum": "hesap", "olcum_turu": "hesap", "koken_id": pariteler[0]["koken_id"],
            "neden": "Aynı kurumun fiyatları. Örtüşme, parite sepetinin tanımı sayfada yoksa formül kanıtı değildir.",
            "oranlar": oranlar, "atif": _atif(pariteler + yemler + sutler)}


def maliyet_denetle(kayitlar, donem):
    """Aynı dönemin ara toplamlarından litre maliyetini yeniden hesaplar. Kaynak değeri değiştirmez."""
    def tek(gosterge):
        rows = filtrele(kayitlar, {"gosterge": gosterge, "donem": donem, "ulke": "Türkiye"})
        return rows[0] if len(rows) == 1 else None
    stated = tek("litre_maliyeti")
    yem, diger, gelir, sut = tek("yem_gideri_tl_gun"), tek("diger_gider_tl_gun"), tek("gelir_tl_gun"), tek("sut_verimi_lt_gun")
    if not all((stated, yem, diger, gelir, sut)):
        return {"durum": "kanit_gerekli", "neden": "aynı dönemde maliyet ve dört ara toplam birlikte yok"}
    hesap = litre_basi_maliyet(yem_tl_gun=yem["deger"], diger_tl_gun=diger["deger"], gelir_tl_gun=gelir["deger"],
                               sut_lt_gun=sut["deger"], kapsam=stated.get("yontem") or "kaynakta yazılı kapsam")
    if hesap["durum"] != "hesap":
        return hesap
    fark = abs(Decimal(hesap["deger"]) - Decimal(stated["deger"]))
    return {"durum": "hesap", "kaynak_deger": stated["deger"], "yeniden": hesap["deger"], "birim": "TL/L",
            "fark": format(fark, "f"), "ortusuyor": fark <= Decimal("0.02"),
            "neden": "Aynı belgenin ara toplamı. İkinci bağımsız kaynak değildir.",
            "atif": _atif([stated, yem, diger, gelir, sut])}


def _dunya_fiyat_metni(kayitlar):
    olcum = [k for k in kayitlar if k["olcum_turu"] == "olcum" and k["gosterge"] == "fao_uretici_fiyat_usd"]
    if not olcum:
        return slot_metni(kayitlar, bos_gerekce="USD cinsinden ölçüm kaydı yok. FAOSTAT üretici fiyatı maliyet değildir, SAGP uygulanmadı")
    yillar = sorted({k["donem"] for k in olcum})
    yil = yillar[-1]
    ayni = [k for k in olcum if k["donem"] == yil]
    birimler = {k["birim"] for k in ayni}
    if len(birimler) != 1:
        return {"durum": "kayitli", "metin": f"{yil} için birim tek değil ({', '.join(sorted(birimler))}). Karşılaştırma yazılmadı. Maliyet değildir, SAGP uygulanmadı.",
                "kayit_id": [k["kayit_id"] for k in ayni[:8]], "atif": _atif(ayni)}
    birim = next(iter(birimler))
    metin = f"{yil} FAOSTAT üretici fiyatı, ölçüm, {birim}. Maliyet değildir. SAGP uygulanmadı. "
    metin += "; ".join(f"{k['ulke']} {k['deger']}" for k in ayni[:8])
    return {"durum": "kayitli", "metin": metin, "kayit_id": [k["kayit_id"] for k in ayni[:8]], "atif": _atif(ayni)}


def sor(tanim, kayitlar):
    """Bir pilot tanımını kayıtlar üzerinde çalıştırır. Sayı uydurmaz."""
    alt = []
    slotlar = {anahtar: None for anahtar, _ in KOK_NEDEN}
    kullanilan = []
    for madde in tanim["alt"]:
        bulunan = filtrele(kayitlar, madde["filtre"])
        if madde.get("id") == "dunya_fiyat":
            metin = _dunya_fiyat_metni(bulunan)
        else:
            metin = slot_metni(bulunan, bos_gerekce=madde.get("bos", "bu alt soru için kayıt yok"))
        if madde.get("uyari"):
            metin = dict(metin)
            metin["metin"] = (metin["metin"] + " " + madde["uyari"]).strip()
        alt.append({"id": madde["id"], "zorunlu": bool(madde.get("zorunlu")), "adet": len(bulunan), **metin})
        kullanilan.extend(bulunan)
        slot = madde.get("slot")
        if slot and (slotlar.get(slot) is None or (slotlar[slot].get("durum") != "kayitli" and metin["durum"] == "kayitli")):
            slotlar[slot] = metin
    for anahtar, _ in KOK_NEDEN:
        if slotlar[anahtar] is None:
            slotlar[anahtar] = {"durum": "kanıt gerekli", "metin": "kanıt gerekli: bu başlık için kayıt bağlanmadı", "atif": []}
    celiski = celiskiler(kullanilan)
    belirsiz = belirsizlik(kullanilan, celiski)
    zorunlu_eksik = [a["id"] for a in alt if a["zorunlu"] and a["durum"] != "kayitli"]
    if not kullanilan:
        durum = "veri_yok"
    elif zorunlu_eksik or belirsiz in ("celiskili", "kanit_yetersiz"):
        durum = "kismi"
    elif belirsiz in ("yuksek", "orta"):
        durum = "tamam"
    else:
        durum = "kismi"
    return {
        "soru": tanim["soru"],
        "durum": durum,
        "belirsizlik": belirsiz,
        "kayit_sayisi": len(kullanilan),
        "bagimsiz_koken": bagimsiz_kokenler(kullanilan),
        "alt_sorular": alt,
        "zorunlu_eksik": zorunlu_eksik,
        "celiskiler": celiski,
        "ayrim": {tur: len(rows) for tur, rows in ayir(kullanilan).items()},
        "kok_neden": kok_neden(slotlar),
        "alti_soru": alti_soru(),
        "uyari": UYARI,
    }
