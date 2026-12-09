"""Kaynaklı ekim ve dikim takvimi.

Öncelik: akademik, sonra JRC, sonra TKK. Ay aralığı tek güne indirilmez.
Çok yıllık dikim satırı ekim tarihi sayılmaz. Bilinmeyen alan boş kalır.
"""
import json
from pathlib import Path

from app.iklim_gostergeler import etc_urun

KOK = Path(__file__).resolve().parents[1]
DOSYA = KOK / "config" / "ekim_dikim_takvimi.json"
DISLAMA = "dikim, ekim ile eş anlamlı kabul edilmemeli"
COK_YILLIK = ("narenciye", "turuncu", "mandarin", "zeytin", "üzüm", "kiraz", "muz")
ONCELIK = ("akademik", "jrc", "tkk")
KANIT = {"akademik": "akademik", "jrc": "jrc", "tkk": "ikincil/zayıf kanıt"}


def yukle(yol=None):
    return json.loads(Path(yol or DOSYA).read_text(encoding="utf-8"))


def _aylar(metin):
    """Ay aralığının kapsadığı aylar. Metin değiştirilmez. 9-1 yıl aşımıdır, 9'dan 1'e kadar."""
    if not metin:
        return set()
    nums = []
    for p in str(metin).replace(" ", "").split("-"):
        if p.isdigit():
            n = int(p)
            if 1 <= n <= 12:
                nums.append(n)
    if len(nums) == 1:
        return set(nums)
    if len(nums) == 2:
        a, b = nums
        if a <= b:
            return set(range(a, b + 1))
        return set(range(a, 13)) | set(range(1, b + 1))
    return set(nums)


def _karisik(urun):
    return " - " in urun or "," in urun


def _cok_yillik(urun):
    ad = urun.casefold()
    return any(k in ad for k in COK_YILLIK)


def sinifla_tkk(satir):
    """Ham TKK satırını kurallara göre işaretler. Ay metnini değiştirmez."""
    urun = satir["urun"]
    bayrak = []
    if _karisik(urun):
        bayrak.append("karışık ürün")
    if urun.casefold() == "salatalık" and satir["dikim_ay"] == satir["hasat_ay"]:
        bayrak.append("ekim ayı ile hasat ayı aynı")
    if urun == "Turuncu":
        bayrak.append("ürün adı Turuncu")
    if satir.get("ilce") == "Ödemiş" and urun.casefold() == "kiraz" and satir["hasat_ay"] == "12":
        bayrak.append("hasat ayı 12")
    uclar = [int(x) for x in str(satir["hasat_ay"]).replace(" ", "").split("-") if x.isdigit()]
    if len(uclar) == 2 and uclar[0] > uclar[1]:
        bayrak.append("hasat yıl aşıyor")
    cok = _cok_yillik(urun)
    return {
        "tek_yillik": not cok,
        "karisik": _karisik(urun),
        "durum": "disarida" if cok else "inceleme_gerekli",
        "kanit": None if cok else "ikincil/zayıf kanıt",
        "ekim_olarak_kullan": not cok,
        "dislama_nedeni": DISLAMA if cok else None,
        "bayraklar": bayrak,
    }


def _urun_uyar(sorgu, kayit_urun, karisik):
    if sorgu.casefold() == kayit_urun.casefold():
        return True
    if karisik:
        return False
    return False


def _akademik_uyar(il, urun, sistem, satir):
    if satir.get("urun", "").casefold() != urun.casefold():
        return False
    if not satir.get("ekim_ay") and not satir.get("ekim_gun"):
        return False
    if sistem and satir.get("sistem") not in (sistem, None):
        return False
    iller = satir.get("iller") or []
    if il in iller:
        return True
    return False


def _tkk_uyar(il, urun, satir):
    if satir.get("il") != il or not satir.get("ekim_olarak_kullan"):
        return False
    return _urun_uyar(urun, satir["urun"], satir.get("karisik"))


def _ay_kumesi(satirlar, alan="ekim_ay"):
    out = set()
    for s in satirlar:
        deger = s.get(alan)
        if isinstance(deger, list):
            out.update(int(a) for a in deger)
        elif alan == "ekim_ay" and s.get("dikim_ay"):
            out |= _aylar(s["dikim_ay"])
    return out


def _tek_gun(satirlar):
    """Hepsi aynı ISO günüyse o gün. Aralık veya birden fazla gün varsa None."""
    gunler = []
    for s in satirlar:
        if s.get("bayraklar"):
            return None
        g = s.get("ekim_gun")
        if not g:
            return None
        gunler.append(g)
    if len(set(gunler)) == 1:
        return gunler[0]
    return None


def ekim_girdisi(il, urun, sistem=None, veri=None):
    """İl ve ürün için ekim girdisi. Aralık tek güne çevrilmez, alt katman silinmez."""
    veri = veri if veri is not None else yukle()
    akademik = [s for s in veri.get("akademik") or [] if _akademik_uyar(il, urun, sistem, s)]
    jrc = [s for s in (veri.get("jrc_il") or []) if s.get("il") == il and s.get("urun", "").casefold() == urun.casefold()]
    tkk = [s for s in veri.get("tkk") or [] if _tkk_uyar(il, urun, s)]
    if sistem:
        tkk = [s for s in tkk if s.get("sistem") in (None, sistem)]
    havuz = {"akademik": akademik, "jrc": jrc, "tkk": tkk}
    katman = next((k for k in ONCELIK if havuz[k]), None)
    secilen = havuz[katman] if katman else []
    celiski = []
    if katman == "akademik" and tkk:
        acik = [s for s in akademik if s.get("sistem") not in ("ortu_alti", "ikinci_urun")]
        if acik:
            a, b = _ay_kumesi(acik), _ay_kumesi(tkk)
            if a and b and a != b:
                celiski.append({
                    "urun": urun, "il": il, "akademik_ay": sorted(a), "tkk_ay": sorted(b),
                    "not": "İki kaynak duruyor. TKK ayı düzeltilmedi.",
                })
        elif all(s.get("sistem") == "ortu_alti" for s in akademik):
            celiski.append({
                "urun": urun, "il": il, "akademik_ay": sorted(_ay_kumesi(akademik)),
                "tkk_ay": sorted(_ay_kumesi(tkk)),
                "not": "Akademik satır örtü altı, TKK ilçe satırı. İkisi de duruyor.",
            })
    gun = _tek_gun(secilen) if secilen else None
    if not katman:
        neden = "ekim tarihi yok"
    elif gun:
        neden = ""
    elif any(s.get("bayraklar") for s in secilen):
        neden = "satır bayraklı; tek gün seçilmedi"
    else:
        neden = "ekim aralık; tek gün seçilmedi"
    return {
        "il": il,
        "urun": urun,
        "sistem": sistem,
        "katman": katman,
        "kanit_duzeyi": KANIT.get(katman),
        "secilen": secilen,
        "adaylar": {"akademik": akademik, "jrc": jrc, "tkk": tkk},
        "celiski": celiski,
        "ekim_gun": gun,
        "neden": neden,
    }


def etc_takvimden(et0, kc_ini, kc_mid, kc_end, sureler, il, urun, sistem=None, veri=None):
    """ETc yalnız takvim tek bir ISO gün veriyorsa hesaplanır."""
    girdi = ekim_girdisi(il, urun, sistem, veri)
    if not girdi["ekim_gun"]:
        return {
            "durum": "kanıt gerekli",
            "neden": girdi["neden"],
            "etc": None,
            "kanit_duzeyi": girdi["kanit_duzeyi"],
            "katman": girdi["katman"],
            "celiski": girdi["celiski"],
            "girdi": girdi,
        }
    sonuc = etc_urun(et0, kc_ini, kc_mid, kc_end, sureler, girdi["ekim_gun"])
    sonuc["kanit_duzeyi"] = girdi["kanit_duzeyi"]
    sonuc["katman"] = girdi["katman"]
    sonuc["celiski"] = girdi["celiski"]
    sonuc["ekim_gun"] = girdi["ekim_gun"]
    return sonuc
