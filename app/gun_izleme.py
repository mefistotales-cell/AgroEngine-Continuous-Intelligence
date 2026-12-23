"""Son 24 saatin birlikte izlenmesi: denetim, veri tutarlılığı ve panel kuyruğu aynı pencerede (editör isteği, 23 Aralık 2026).

Stres testi (app/stres_yurutucu.py) olağan döngüyü durdurup ayrı veritabanında çalışır; bu modül olağan döngüyü hiç durdurmadan izler. Her döngü
tek satır bırakır, son 24 saatin satırları birlikte okunur. Koşu klasörleri silindiği için satırlar kalıcı dosyada durur (30 gün).

  döngü   : düşen adım ve iki döngü arasındaki en uzun boşluk
  denetim : yazı denetimi ve hafıza yargıcı iş yaptı mı, sağlayıcı kesildi mi
  veri    : bilgi sayısı iki ayrı sayımda tuttu mu, süzgeçler sınavı geçti mi
  panel   : bekleyen yazı sayısı okunabildi mi, nasıl değişti

Durum: "sürüyor" (24 saat dolmadı), "geçti" (dolu 24 saatte sorun yok) ya da "kaldı". Ölçülemeyen değer sorun sayılır, sıfır yazılmaz.
Yalnız okur ve kendi dosyasına yazar; yapay zekâ, ağ ve yayın yok.
"""
from __future__ import annotations

from datetime import datetime, timedelta
import json
from pathlib import Path

from app.motor_sayim import ADIM_ADI, adim_satirlari

V2_KATMAN = "Raporlama ve görselleştirme"
PENCERE_SAAT, EN_UZUN_ARA_SAAT, SAKLA_GUN = 24, 6, 30


def _oku(yol) -> dict:
    try:
        d = json.loads(Path(yol).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):  # yol verilmemiş, dosya yok ya da bozuk
        return {}
    return d if isinstance(d, dict) else {}


def _zaman(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y%m%dT%H%M%SZ")


def satir(kosu, bekleyen: int | None = None) -> dict:
    """Bir döngünün izleme satırı. bekleyen: panelde onay bekleyen kayıt (yalnız o döngüde sorulabilir)."""
    kosu = Path(kosu)
    yazi, bilgi = _oku(kosu / "pilot-output" / "yazi-masasi.json"), _oku(kosu / "pilot-output" / "bilgi-bekcisi.json")
    yargic, olcum = bilgi.get("yargic") or {}, bilgi.get("olcum") or {}
    adimlar = kosu / "steps.txt"
    return {"dusen": [a for d, a in adim_satirlari(adimlar.read_text(encoding="utf-8")) if d == "FAIL"] if adimlar.is_file() else [],
            "aday": yazi.get("aday"), "yazi": yazi.get("yazi"), "gecmedi": yazi.get("denetimden_gecmedi"), "yazi_hata": yazi.get("hata"),
            "yargi": yargic.get("sorulan"), "yargi_hata": bool(yargic.get("hata")), "sinav": bilgi.get("sinav"),
            "bilgi": olcum.get("bilgi"), "ikinci_sayim": olcum.get("ikinci_sayim"), "bekleyen": bekleyen}


def guncelle(yol, kosu, kosular=None, bekleyen: int | None = None) -> dict[str, dict]:
    """Kalıcı dosyaya bu döngüyü ekler. Önceki döngüler yeniden okunur: bu modülden sonra düşen adım ancak sonraki döngüde görülür."""
    kosu, kayit = Path(kosu), _oku(yol).get("donguler") or {}
    for k in Path(kosular).glob("*/") if kosular else []:
        if k.name != kosu.name and (k / "pilot-output" / "motor-bekcisi.json").is_file():
            kayit[k.name] = satir(k, (kayit.get(k.name) or {}).get("bekleyen"))
    kayit[kosu.name] = satir(kosu, bekleyen)
    sinir = _zaman(kosu.name) - timedelta(days=SAKLA_GUN)
    kayit = {ts: s for ts, s in sorted(kayit.items()) if _zaman(ts) >= sinir}
    if yol:
        yol = Path(yol)
        yol.parent.mkdir(parents=True, exist_ok=True)
        gecici = yol.with_name(yol.name + ".tmp")
        gecici.write_text(json.dumps({"donguler": kayit}, ensure_ascii=False), encoding="utf-8")
        gecici.replace(yol)
    return kayit


def degerlendir(kayit: dict[str, dict], son: datetime) -> dict:
    """Son 24 saatin sonucu. Pencereden hemen önceki döngü kapsama girer: 24 saat, o döngünün başlangıcından sayılır."""
    zamanlar = sorted((_zaman(ts), s) for ts, s in kayit.items() if _zaman(ts) <= son)
    bas = son - timedelta(hours=PENCERE_SAAT)
    onceki = [z for z in zamanlar if z[0] <= bas][-1:]
    pencere = [z for z in zamanlar if z[0] > bas]
    s, zaman = [x for _, x in pencere], [z for z, _ in onceki + pencere]
    ara = max(((b - a).total_seconds() / 3600 for a, b in zip(zaman, zaman[1:])), default=0)
    topla = lambda ad: sum(x[ad] or 0 for x in s)
    sorun = []
    dusen = sorted({ADIM_ADI.get(a, a) for x in s for a in x["dusen"]})
    if dusen:
        sorun.append(f"{sum(bool(x['dusen']) for x in s)} döngüde adım düştü: {', '.join(dusen[:6])}.")
    if ara > EN_UZUN_ARA_SAAT:
        sorun.append(f"İki döngü arasında {ara:.0f} saat boşluk var.")
    if s and all(x["aday"] is None for x in s):
        sorun.append("Yazı masasının sonucu okunamadı.")
    elif topla("aday") and not topla("yazi") + topla("gecmedi"):
        sorun.append(f"Yazı denetimi hiç sonuç vermedi ({topla('aday')} aday).")
    kesik = sum(x["yargi_hata"] for x in s)
    if kesik:
        sorun.append(f"Hafıza yargıcı {kesik} döngüde çalışamadı.")
    olculen = [x for x in s if x["bilgi"] is not None and x["ikinci_sayim"] is not None]
    farkli = [x for x in olculen if x["bilgi"] != x["ikinci_sayim"]]
    if farkli:
        sorun.append(f"Bilgi sayısı {len(farkli)} döngüde iki sayımda tutmadı (son fark {abs(farkli[-1]['bilgi'] - farkli[-1]['ikinci_sayim'])} kayıt).")
    if len(olculen) < len(s):
        sorun.append(f"Bilgi sayısı {len(s) - len(olculen)} döngüde ölçülemedi.")
    kalan = sum(x["sinav"] not in (None, "geçti") for x in s)
    if kalan:
        sorun.append(f"Bilgi süzgeci {kalan} döngüde sınavdan kaldı.")
    panel = [x["bekleyen"] for x in s if x["bekleyen"] is not None]
    if s and not panel:
        sorun.append("Panel kuyruğu hiç okunamadı.")
    doldu = bool(onceki)
    return {"durum": "sürüyor" if not doldu else "kaldı" if sorun else "geçti", "dongu": len(s),
            "izlenen_saat": round((son - zaman[0]).total_seconds() / 3600, 1) if zaman and not doldu else float(PENCERE_SAAT) if doldu else 0.0,
            "en_uzun_ara_saat": round(ara, 1),
            "denetim": {"aday": topla("aday"), "gecen": topla("yazi"), "gecmeyen": topla("gecmedi"), "hata": topla("yazi_hata"), "yargica_sorulan": topla("yargi")},
            "veri": {"olculen": len(olculen), "tutmayan": len(farkli), "bilgi": olculen[-1]["bilgi"] if olculen else None},
            "panel": {"okunan": len(panel), "ilk": panel[0] if panel else None, "son": panel[-1] if panel else None, "en_cok": max(panel, default=None)},
            "sorunlar": sorun}
