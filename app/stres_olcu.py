"""Stres görevi ölçümü: motor sayımı, durum sınıfı ve boş kalmayan kimlik alanları.

Sayı üretilmez. Çıktı ya da doğrulama okunamadıysa değer `olculemedi` kalır.
Bir görev birden çok motora yazılmışsa aynı ölçüm her motora işlenir; motor toplamları
birbirine eklenip tekil görev sayısı yapılmaz.
"""
from __future__ import annotations

V2_KATMAN = "Ortak orchestrator"

OLCULEMEDI = "olculemedi"

# Görev günlüğünde boş bırakılmayan alanlar. Ölçülemeyen sayı da bu sözcüktür, boş değildir.
TANIMLI_ALANLAR = (
    "bitis", "gorev", "motorlar", "tur", "sure_sn", "cikis", "durum", "durum_sinifi",
    "hata_sinifi", "tepe_rss_mb", "cpu_sn", "gundem_alani", "gundem_neden", "kaynak",
    "kapsam", "il_kapsami", "tekrar", "sonraki", "cikti_sayisi", "cikti_olcum",
    "dogrulama", "dogrulama_olcum", "kosu",
)

MOTOR_ALANLARI = (
    "motor", "kosu", "atlandi", "basarili", "hatali", "zaman_asimi", "durduruldu",
    "cikti", "cikti_olcum", "dogrulama", "dogrulama_olcum", "paylasilan",
    "ort_sure_sn", "tepe_rss_mb", "cpu_sn", "durum", "gorev",
)


def bos_alanlar(satir, alanlar=TANIMLI_ALANLAR):
    """Tanımlı alanı boş olan anahtarlar. `0` ve `olculemedi` boş değildir."""
    return [a for a in alanlar if str(satir.get(a, "")).strip() == ""]


def kaynak_komuttan(g):
    """Komuttaki `python -m app....` modülü. Yoksa boş (çağıran neden kodu yazar)."""
    parcalar = []
    if g.get("komut"):
        parcalar.append(list(g["komut"]))
    for k in g.get("komutlar") or []:
        parcalar.append(list(k))
    for komut in parcalar:
        for i, x in enumerate(komut):
            if x == "-m" and i + 1 < len(komut):
                return str(komut[i + 1])
    return ""


def kimlik(g, gundem_alani):
    """Görev satırının kimlik alanları. Yapılandırmada yoksa neden kodu; uydurma değer yok."""
    def al(anahtar, yok):
        deger = str(g.get(anahtar) or "").strip()
        return deger or yok

    return {
        "gundem_alani": gundem_alani,
        "gundem_neden": al("gundem_neden", "yapilandirmada_yok"),
        "kaynak": al("kaynak", kaynak_komuttan(g) or "komuttan_cikmadi"),
        "kapsam": al("kapsam", "kapsam_belirtilmedi"),
        "il_kapsami": al("il_kapsami", "il_belirtilmedi"),
    }


def durum_sinifi(durum, neden):
    if durum == "ok":
        return "basarili"
    if durum == "atlandi":
        return "atlandi"
    if durum == "zaman_asimi":
        return "zaman_asimi"
    if durum == "hata":
        return "hata"
    if durum == "durduruldu" and neden == "bellek":
        return "bellek"
    if neden == "test_bitti":
        return "test_bitti"
    return "durduruldu"


def hata_yazisi(durum, sinif):
    """Başarılı ve atlanan koşuda sınıf `yok`. Hata sınıfı boş kalmaz."""
    if durum in ("ok", "atlandi"):
        return "yok"
    return (sinif or "diger").strip() or "diger"


def olcum_hucre(sayi):
    """(yazılacak değer, olcum kodu). None ölçülemedi demektir, 0 değildir."""
    if sayi is None:
        return OLCULEMEDI, OLCULEMEDI
    return sayi, "olculdu"


def sonuc_durumu(cikis, neden, override, json_sinif, pozitif):
    """(durum, hata_sinifi). Zaman aşımı kendi sınıfıdır. Çıkış 0 iken JSON sınıfı
    ve pozitif çıktı yoksa bu bir hatadır (sessiz boş başarı değil)."""
    if neden == "bellek":
        return "durduruldu", "bellek"
    if neden == "test_bitti":
        return "durduruldu", "test_bitti"
    if cikis == 124 or (json_sinif == "zaman_asimi" and not pozitif):
        return "zaman_asimi", "zaman_asimi"
    if cikis not in (0, None) and cikis != 0:
        return "hata", ""  # metin sınıfı çağıran doldurur
    if json_sinif and json_sinif not in ("yok", "olculemedi") and not pozitif:
        return "hata", json_sinif
    if override == "atlandi":
        return "atlandi", "yok"
    return "ok", "yok"


def _say(deger):
    if deger is None or deger == "" or deger == OLCULEMEDI:
        return None
    try:
        return int(float(deger))
    except (TypeError, ValueError):
        return None


def motor_olculeri(gor, motorlar, sure_ozet):
    """Her motor için ayrı sayım. `sure_ozet(degerler)` → {ort, max, ...} (stres_yurutucu.ozet_istatistik)."""
    satirlar = []
    for m in motorlar:
        r = [x for x in gor if m in (x.get("motorlar") or "").split("|")]
        ok = [x for x in r if x.get("durum") == "ok"]
        kosu = [x for x in r if x.get("durum") != "atlandi"]
        cikti_var = [_say(x.get("cikti_sayisi")) for x in kosu if x.get("cikti_olcum") == "olculdu"]
        dogr_var = [_say(x.get("dogrulama")) for x in kosu if x.get("dogrulama_olcum") == "olculdu"]
        cikti_var = [n for n in cikti_var if n is not None]
        dogr_var = [n for n in dogr_var if n is not None]
        paylasilan = "evet" if any("|" in (x.get("motorlar") or "") for x in r) else ("hayir" if r else "gorev_yok")
        if ok:
            mdurum = "gercek_gorev"
        elif r and all(x.get("durum") == "atlandi" for x in r):
            mdurum = "atlandi"
        elif r:
            mdurum = "baslatildi_basarisiz"
        else:
            mdurum = "gorev_yok"
        ort = sure_ozet([x.get("sure_sn") for x in ok])["ort"] if ok else None
        tepe = sure_ozet([x.get("tepe_rss_mb") for x in r])["max"] if r else None
        cpu = round(sum(float(x["cpu_sn"]) for x in r if _say(x.get("cpu_sn")) is not None), 1) if r else 0
        satirlar.append({
            "motor": m,
            "kosu": len(kosu),
            "atlandi": sum(x.get("durum") == "atlandi" for x in r),
            "basarili": len(ok),
            "hatali": sum(x.get("durum") == "hata" for x in r),
            "zaman_asimi": sum(x.get("durum") == "zaman_asimi" for x in r),
            "durduruldu": sum(x.get("durum") == "durduruldu" for x in r),
            "cikti": sum(cikti_var) if cikti_var else OLCULEMEDI,
            "cikti_olcum": "olculdu" if cikti_var else OLCULEMEDI,
            "dogrulama": sum(dogr_var) if dogr_var else OLCULEMEDI,
            "dogrulama_olcum": "olculdu" if dogr_var else OLCULEMEDI,
            "paylasilan": paylasilan,
            "ort_sure_sn": OLCULEMEDI if ort is None else ort,
            "tepe_rss_mb": OLCULEMEDI if tepe is None else tepe,
            "cpu_sn": cpu,
            "durum": mdurum,
            "gorev": len(r),
        })
    return satirlar


def kurban_sec(calisan, rss_mb):
    """Bellek baskısında durdurulacak görev: en yüksek RSS, eşitlikte ağır görev, sonra en yeni.

    Hafif görevi sırayla öldürmek baskıyı düşürmüyordu (14 Aralık: 123 bellek durdurması).
    """
    if not calisan:
        return None

    def anahtar(k):
        pid = getattr(k.get("p"), "pid", 0) or 0
        return (rss_mb(pid) or 0, 1 if k["g"].get("tur") == "agir" else 0, k.get("bas") or 0)

    return max(calisan, key=anahtar)


def bellek_durdur_gerekli(son, simdi, aralik_sn=60):
    """Baskı sürerken her örneklemede yeni kurban seçilmez."""
    return simdi - (son or 0) >= aralik_sn
