"""Kaynaklı ekim ve dikim takvimi. Kayıtlar 81 il adıyla durur.

Öncelik: akademik, resmî rehber (TAGEM–DSİ 2017), JRC, TKK, en sonda uzman beyanı. Ay aralığı tek güne indirilmez.
Çok yıllık dikim satırı ekim tarihi sayılmaz. Bilinmeyen alan boş kalır.
"""
import csv
import json
import math
from pathlib import Path

from app.iklim_gostergeler import etc_urun

KOK = Path(__file__).resolve().parents[1]
DOSYA = KOK / "config" / "ekim_dikim_takvimi.json"
ILLER_DOSYA = KOK / "config" / "il_merkezleri.json"
DISLAMA = "dikim, ekim ile eş anlamlı kabul edilmemeli"
COK_YILLIK = ("narenciye", "turuncu", "mandarin", "zeytin", "üzüm", "kiraz", "muz")
ONCELIK = ("akademik", "resmi_rehber", "jrc", "tkk", "uzman_beyani")
KANIT = {"akademik": "akademik", "resmi_rehber": "resmî rehber (iklim bölgesi)", "jrc": "jrc",
         "tkk": "ikincil/zayıf kanıt", "uzman_beyani": "D"}
REHBER_EKIM = KOK / "datasets" / "ekim" / "tagem_dsi_2017_ekim_donemleri.csv"
REHBER_ISTASYON = KOK / "datasets" / "ekim" / "tagem_dsi_2017_istasyonlar.csv"
REHBER_ADI = "TAGEM–DSİ (2017). Türkiye'de Sulanan Bitkilerin Bitki Su Tüketimleri. Ankara."
DILIM = {"I": "1–10", "II": "11–20", "III": "21–ay sonu"}
# Rehber açıklaması (s. 28): "Mart -III dönemi bitkinin 21 Mart tarihinde ekildiğini göstermektedir."
DILIM_ILK_GUN = {"I": 1, "II": 11, "III": 21}
# Çok yıllıklarda tablo tarihi dikim değil gelişme döneminin başlangıcıdır; biçim numaralı satırlar biçim dönemidir.
REHBER_COK_YILLIK = ("antepfıstığı", "armut", "avokado", "ayva", "badem", "ceviz", "dut", "elma", "enginar", "erik",
                     "fındık", "incir", "kayısı", "kestane", "kiraz", "kivi", "muz", "nar", "narenciye", "trabzon hurması",
                     "vişne", "zeytin", "üzüm", "şeftali", "çay", "çilek", "şerbetçiotu", "çayır", "gül")
AY_ADI = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım",
          "Aralık")
_IL = None
_REHBER = None


def yukle(yol=None):
    return json.loads(Path(yol or DOSYA).read_text(encoding="utf-8"))


def il_tablosu():
    """Resmî 81 il: ad -> plaka. config/il_merkezleri.json."""
    global _IL
    if _IL is None:
        data = json.loads(ILLER_DOSYA.read_text(encoding="utf-8"))
        _IL = {i["ad"]: i["plaka"] for i in data["iller"]}
    return _IL


def cozumle_il(il):
    """İl adı veya plaka. Listede yoksa None."""
    tablo = il_tablosu()
    if isinstance(il, int) or (isinstance(il, str) and str(il).isdigit()):
        kod = int(il)
        for ad, plaka in tablo.items():
            if plaka == kod:
                return ad
        return None
    if il in tablo:
        return il
    return None


def _il_buyuk(ad):
    return ad.replace("i", "İ").replace("ı", "I").upper()


def rehber():
    """TAGEM–DSİ 2017 rehberi: {'ekim': {bölge: [satır]}, 'il_bolgeleri': {il: [bölge, ...]}, 'merkez_bolge': {il: bölge}}.

    İl bölgeleri ilin içindeki rehber istasyonlarından gelir; merkez bölge il merkezine en yakın rehber istasyonunun
    bölgesidir. Bölge iklim tipidir, il sınırı değildir.
    """
    global _REHBER
    if _REHBER is not None:
        return _REHBER
    if not REHBER_EKIM.exists():
        _REHBER = {"ekim": {}, "il_bolgeleri": {}, "merkez_bolge": {}}
        return _REHBER
    ekim = {}
    with open(REHBER_EKIM, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ekim.setdefault(r["bolge_kodu"], []).append(r)
    buyuk = {_il_buyuk(ad): ad for ad in il_tablosu()}
    buyuk["AFYON"] = "Afyonkarahisar"
    istasyonlar = {}
    with open(REHBER_ISTASYON, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ad = buyuk.get(r["il"])
            if ad is None:
                raise ValueError(f"Rehber istasyonunun ili 81 il listesinde yok: {r['il']}")
            istasyonlar.setdefault(ad, []).append(r)
    merkezler = {i["ad"]: (float(i["enlem"]), float(i["boylam"]))
                 for i in json.loads(ILLER_DOSYA.read_text(encoding="utf-8"))["iller"]}
    il_bolgeleri, merkez = {}, {}
    for ad, rs in istasyonlar.items():
        il_bolgeleri[ad] = sorted({r["bolge_kodu"] for r in rs})
        la, lo = merkezler[ad]
        en_yakin = min(rs, key=lambda r: math.hypot(float(r["enlem"]) - la,
                                                    (float(r["boylam"]) - lo) * math.cos(math.radians(la))))
        merkez[ad] = en_yakin["bolge_kodu"]
    _REHBER = {"ekim": ekim, "il_bolgeleri": il_bolgeleri, "merkez_bolge": merkez}
    return _REHBER


def rehber_tarih_turu(urun):
    ad = urun.casefold()
    if "_" in ad:
        return "bicim_donemi"
    if any(ad.startswith(k) for k in REHBER_COK_YILLIK):
        return "gelisme_baslangici"
    return "ekim"


def _rehber_satiri(r, il, merkez):
    ay = int(r["ekim_ay"])
    return {
        "tarih_turu": rehber_tarih_turu(r["urun"]),
        "rehber_ekim_gunu": f"{DILIM_ILK_GUN[r['ekim_dilim']]:02d}-{ay:02d}",
        "urun": r["urun"], "il": il, "bolge_kodu": r["bolge_kodu"], "bolge": r["bolge"],
        "merkez_bolgesi": r["bolge_kodu"] == merkez,
        "ekim_ay": [ay], "ekim_gun": None,
        "ekim_metin": f"{AY_ADI[ay - 1]} {r['ekim_dilim']}. on gün ({DILIM[r['ekim_dilim']]})",
        "donem_gun": [int(r["donem1_gun"]), int(r["donem2_gun"]), int(r["donem3_gun"]), int(r["donem4_gun"])],
        "vejetasyon_gun": int(r["vejetasyon_gun"]),
        "donem_toplami_tutuyor": r["donem_toplami_tutuyor"] == "1",
        "kaynak_ad": REHBER_ADI, "sira": int(r["sira"]),
    }


def _rehber_uyar(il, urun, sistem):
    """Ürün adı tam eşleşir; parantezsiz sorgu çeşitleri (kışlık/yazlık) birlikte döndürür, 2. ürün yalnız
    sistem 'ikinci_urun' ise. Bütün il bölgeleri aday; merkez bölge işaretli."""
    rb = rehber()
    bolgeler = rb["il_bolgeleri"].get(il) or []
    merkez = rb["merkez_bolge"].get(il)
    q = urun.casefold().strip()
    out = []
    for b in bolgeler:
        for r in rb["ekim"].get(b, []):
            ad = r["urun"].casefold()
            ikinci = "2. ürün" in ad
            if ad == q:
                pass
            elif "(" not in q and ad.split(" (")[0] == q:
                if ikinci != (sistem == "ikinci_urun"):
                    continue
            else:
                continue
            if rehber_tarih_turu(r["urun"]) != "ekim":
                continue
            out.append(_rehber_satiri(r, il, merkez))
    return out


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
        "ekim_sirasi": "belirsiz",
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


def _uzman_uyar(il, urun, satir):
    return satir.get("il") == il and satir.get("urun", "").casefold() == urun.casefold()


def ekim_girdisi(il, urun, sistem=None, veri=None):
    """İl adı veya plaka. Aralık tek güne çevrilmez. Uzman beyanı en sonda, ötekilerle birleşmez."""
    veri = veri if veri is not None else yukle()
    il = cozumle_il(il)
    if il is None:
        return {
            "il": None, "urun": urun, "sistem": sistem, "katman": None, "kanit_duzeyi": None,
            "secilen": [], "adaylar": {"akademik": [], "resmi_rehber": [], "jrc": [], "tkk": [], "uzman_beyani": []},
            "celiski": [], "ekim_gun": None, "neden": "il 81 il listesinde yok",
        }
    akademik = [s for s in veri.get("akademik") or [] if _akademik_uyar(il, urun, sistem, s)]
    jrc = [s for s in (veri.get("jrc_il") or []) if s.get("il") == il and s.get("urun", "").casefold() == urun.casefold()]
    tkk = [s for s in veri.get("tkk") or [] if _tkk_uyar(il, urun, s)]
    if sistem:
        tkk = [s for s in tkk if s.get("sistem") in (None, sistem)]
    uzman = [s for s in veri.get("uzman_beyani") or [] if _uzman_uyar(il, urun, s)]
    resmi = _rehber_uyar(il, urun, sistem)
    havuz = {"akademik": akademik, "resmi_rehber": resmi, "jrc": jrc, "tkk": tkk, "uzman_beyani": uzman}
    katman = next((k for k in ONCELIK if havuz[k]), None)
    secilen = havuz[katman] if katman else []
    if katman == "resmi_rehber":
        merkezdeki = [s for s in resmi if s["merkez_bolgesi"]]
        secilen = merkezdeki or resmi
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
        "adaylar": havuz,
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


def il_kapsami(veri=None):
    """81 il. Dolu: en az bir kaynaklı ekim kaydı (TKK, akademik veya uzman beyanı). Resmî rehber (iklim bölgesi
    tablosu) ayrı sayılır: 'rehberle_dolu'. Önceki sayım 'dolu' olarak değişmeden kalır."""
    veri = veri if veri is not None else yukle()
    tablo = il_tablosu()
    dolu = set()
    for s in veri.get("tkk") or []:
        if s.get("il") in tablo and s.get("ekim_olarak_kullan"):
            dolu.add(s["il"])
    for s in veri.get("akademik") or []:
        if not s.get("ekim_ay") and not s.get("ekim_gun"):
            continue
        for ad in s.get("iller") or []:
            if ad in tablo:
                dolu.add(ad)
    for s in veri.get("uzman_beyani") or []:
        if s.get("il") in tablo:
            dolu.add(s["il"])
    sirali = list(tablo)
    rehberli = set(rehber()["il_bolgeleri"]) & set(tablo)
    return {
        "il_sayisi": len(tablo),
        "rehberle_dolu_sayisi": len(dolu | rehberli),
        "rehber_il_sayisi": len(rehberli),
        "dolu_sayisi": len(dolu),
        "dolu": [ad for ad in sirali if ad in dolu],
        "bos": [ad for ad in sirali if ad not in dolu],
    }
