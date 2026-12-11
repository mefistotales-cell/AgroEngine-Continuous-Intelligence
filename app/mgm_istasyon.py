"""MGM istasyon listesi ve günlük dosya yükleyici. Veri bu depoda yok.

Ham dosya, config/iklim_ham_veri.json içinde ham_yeniden_dagitim_izni true olmadan okunmaz
ve depoya konamaz. İzin yokken yalnız şema doğrulaması çalışır. mgm.gov.tr taranmaz.
"""
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
AYAR = KOK / "config" / "iklim_ham_veri.json"
SABLON = KOK / "config" / "mgm_istasyon.json"
ISTASYON_ALAN = (
    "istasyon_no", "ad", "il", "ilce", "enlem", "boylam", "rakim_m",
    "acilis", "kapanis", "tur",
)
GUNLUK_ALAN = (
    "istasyon_no", "tarih", "tmax_c", "tmin_c", "tmean_c", "yagis_mm", "nem_yuzde",
    "ruzgar_ms", "gunes_saat", "radyasyon", "cim_min_c", "acik_yuzey_buharlasma_mm",
    "kalite", "eksik_kod",
)


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))["kaynaklar"]["mgm"]


def ham_izin():
    return ayar().get("ham_yeniden_dagitim_izni") is True


def sablon():
    return json.loads(SABLON.read_text(encoding="utf-8"))


def _bos_izin(deger):
    return deger is None or deger == ""


def dogrula(kayit):
    """Şablon ya da gelecek dosya. Sayı uydurulmaz; boş alan serbest, fazla alan yasak."""
    if set(kayit) - {"note", "publish_enabled", "ham_veri_yok", "istasyonlar", "gunluk"}:
        raise ValueError("beklenmeyen alan")
    if kayit.get("publish_enabled") is not False:
        raise ValueError("publish_enabled false olmalı")
    for s in kayit.get("istasyonlar") or []:
        if set(s) != set(ISTASYON_ALAN):
            raise ValueError("istasyon alanları eksik ya da fazla")
        if _bos_izin(s["istasyon_no"]) or _bos_izin(s["ad"]):
            raise ValueError("istasyon numarası ve adı zorunlu")
    for g in kayit.get("gunluk") or []:
        if set(g) != set(GUNLUK_ALAN):
            raise ValueError("günlük alanları eksik ya da fazla")
        if _bos_izin(g["istasyon_no"]) or _bos_izin(g["tarih"]):
            raise ValueError("günlük satırda istasyon ve tarih zorunlu")
        if _bos_izin(g["kalite"]) or _bos_izin(g["eksik_kod"]):
            raise ValueError("kalite ve eksik kodu boş olamaz; kaynak kodu yazılmalı")
    return kayit


def yukle(yol):
    """İzin yokken istasyon veya günlük satırı olan dosya açılmaz."""
    kayit = json.loads(Path(yol).read_text(encoding="utf-8"))
    dogrula(kayit)
    if (kayit.get("istasyonlar") or kayit.get("gunluk")) and not ham_izin():
        raise PermissionError("MGM ham verisi için yazılı yeniden dağıtım izni yok")
    return kayit


# Yayımlanmış rapor değerlerinden türetilen tablolar; istasyon ham verisi değildir.
RAPOR_TURETILMIS = ("mgm_resmi_yagis.csv", "mgm_chirps_karsilastirma.csv")


def _rapor_muaf(kok, iklim):
    """Editör kararıyla depoda tutulan yayımlanmış raporlar (SHA-256 manifest ile eşleşmeli)."""
    import hashlib
    try:
        izinli = ayar().get("rapor_pdf_depoda") is True
    except (OSError, KeyError, ValueError):
        izinli = False
    if not izinli:
        return set()
    klasor = iklim / "mgm_raporlar"
    manifest = klasor / "manifest.json"
    if not manifest.exists():
        return set()
    muaf = {manifest, *(iklim / ad for ad in RAPOR_TURETILMIS)}
    for r in json.loads(manifest.read_text(encoding="utf-8")).get("raporlar", []):
        p = klasor / r.get("dosya", "")
        if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == r.get("sha256"):
            muaf.add(p)
    return muaf


def depoda_ham_var(kok=KOK):
    """İzin kapalıyken depoya girmiş MGM ham dosyası var mı.

    Yalnız manifestte SHA-256'sı kayıtlı rapor PDF'leri ve onlardan türetilen tablolar muaftır;
    manifestte olmayan veya içeriği değişmiş her dosya yine ham sayılır.
    """
    iklim = kok / "datasets" / "iklim"
    if not iklim.exists():
        return []
    muaf = _rapor_muaf(kok, iklim)
    bulunan = []
    for p in iklim.rglob("*"):
        if not p.is_file() or p in muaf:
            continue
        ad = p.name.lower()
        if ad.startswith("mgm_") or ad.startswith("mgm-") or "/mgm/" in str(p).lower() or "/mgm_raporlar/" in str(p).lower():
            bulunan.append(str(p.relative_to(kok)))
    return bulunan
