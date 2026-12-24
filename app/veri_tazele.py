"""Donmayan veri: depoyla gelen veri dosyalarını sunucuda tazeler, geciken veriyi bekçiye bildirir.

14 Aralık 2026'da iş GitHub'dan sunucuya taşınırken NASA POWER'ın aylık tazelemesi sunucuya geçmedi; sıcaklık serisi Aralık 2025'te
kaldı ve kimse fark etmedi. Bu modül iki iş yapar:

  tazele : NASA POWER'ın depodaki seriden sonraki aylarını haftada bir kaynağından okur (`scripts/nasa_power_indir.py`); olmazsa
           `veri-nasa-power` Release kopyasından. Depodaki seri + yeni tam aylar `$VERI_TAZE` klasörüne yazılır. Kaynak okunamazsa
           eldeki son iyi dosya olduğu gibi kalır; daha eski bir kopya yenisinin yerine geçmez.
  dosya  : motorlar iklim dosyasını buradan sorar: taze kopya varsa o, yoksa depodaki.

`config/veri_takvimi.json` her veri dosyasının ne zamana kadar yenilenmiş olması gerektiğini söyler; `gecikenler` süresi geçeni bulur
(motor bekçisi, `donmus_veri` kuralı). Sayı tahmin edilmez: tamamlanmamış ay yazılmaz.
"""
from __future__ import annotations

import argparse
import calendar
import contextlib
import csv
from datetime import date, datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import tempfile
import time
import urllib.request

from app import yanit

V2_KATMAN = "Veri toplama"
KOK = Path(__file__).resolve().parents[1]
IKLIM = KOK / "datasets" / "iklim"
TAKVIM = KOK / "config" / "veri_takvimi.json"
ORTAM = "VERI_TAZE"
NASA, NASA_KUNYE = "nasa_power_nokta_aylik.csv.gz", "nasa_power_nokta_aylik_manifest.json"
NASA_RELEASE = "https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/releases/download/veri-nasa-power/"
BUTCE_SN, ART_ARDA_HATA, EN_COK_BAYT = 900, 3, 200_000_000


def dosya(dizin, ad) -> Path:
    """Verinin okunacak yeri. Taze kopya yalnız depodaki klasör sorulunca devreye girer; başka klasör veren (test) onu görür."""
    taze = os.environ.get(ORTAM, "").strip()
    if taze and Path(dizin) == IKLIM and (Path(taze) / ad).is_file():
        return Path(taze) / ad
    return Path(dizin) / ad


def _satirlar(yol):
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def _son_ay(satirlar):
    return max(((int(r["yil"]), int(r["ay"])) for r in satirlar), default=(0, 0))


def _tam_aylar(satirlar):
    return [r for r in satirlar if int(r["gun"]) == calendar.monthrange(int(r["yil"]), int(r["ay"]))[1]]


def _butceli(getir, butce, saat):
    """Kaynak cevap vermiyorsa 141 noktanın her biri ayrı ayrı beklenmez: art arda üç hata ya da süre bitince kalan sorulmaz."""
    durum = {"hata": 0, "bas": saat()}

    def al(url):
        if durum["hata"] >= ART_ARDA_HATA or saat() - durum["bas"] > butce:
            return 0, b""
        kod, ham = getir(url)
        durum["hata"] = 0 if kod == 200 else durum["hata"] + 1
        return kod, ham
    return al


def _tek_istek(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "AgroEngine/1.0"}), timeout=60) as r:
            return r.status, r.read()
    except OSError as e:  # HTTPError de OSError'dır
        return getattr(e, "code", 0) or 0, b""


def _getir(url):
    kod, ham = _tek_istek(url)
    if kod != 200:
        time.sleep(5)
        kod, ham = _tek_istek(url)
    return kod, ham


def _kaynaktan(gecici, ilk_yil, bugun, getir, bekle, saat):
    from scripts import nasa_power_indir, nasa_power_ozet
    with contextlib.redirect_stdout(io.StringIO()):  # 141 noktanın satırı döngü günlüğünü doldurmasın
        m = nasa_power_indir.indir(gecici, ilk_yil, bugun.year, bekle=bekle, getir=_butceli(getir, BUTCE_SN, saat))
    if m["basarili"] != m["nokta"]:
        raise ValueError(f"NASA POWER {m['nokta']} noktanın {m['basarili']} tanesini verdi")
    return nasa_power_ozet.ozetle(Path(gecici) / m["dosya"]), m


def _releaseden(gecici, ilk_yil, opener):
    from scripts import nasa_power_ozet

    def al(ad):
        with opener(urllib.request.Request(NASA_RELEASE + ad, headers={"User-Agent": "AgroEngine/1.0"}), timeout=300) as r:
            ham = r.read(EN_COK_BAYT + 1)
        if len(ham) > EN_COK_BAYT:
            raise ValueError("Release eki beklenenden büyük")
        return ham
    m = yanit.sozluk(json.loads(al("nasa_power_manifest.json")))
    if not re.fullmatch(r"nasa_power_gunluk_\d{4}_\d{4}\.csv\.gz", str(m.get("dosya"))):
        raise ValueError("Release künyesindeki dosya adı beklenen biçimde değil")
    ham = al(m["dosya"])
    if hashlib.sha256(ham).hexdigest() != m.get("sha256"):
        raise ValueError("Release ekinin özeti künyeyle uyuşmuyor")
    tam, dar = Path(gecici) / "tam.csv.gz", Path(gecici) / "dar.csv.gz"
    tam.write_bytes(ham)
    with gzip.open(tam, "rt", encoding="utf-8", newline="") as g, gzip.open(dar, "wt", encoding="utf-8", newline="") as c:
        okur = csv.DictReader(g)
        yazar = csv.DictWriter(c, fieldnames=okur.fieldnames)
        yazar.writeheader()
        yazar.writerows(r for r in okur if int(r["tarih"][:4]) >= ilk_yil)  # 45 yılın hepsi belleğe alınmaz
    return nasa_power_ozet.ozetle(dar), m


def nasa(hedef, dizin=IKLIM, bugun=None, getir=_getir, opener=urllib.request.urlopen, bekle=1.0, saat=time.monotonic) -> dict:
    """Depodaki seri + sonraki tam aylar → hedef/nasa_power_nokta_aylik.csv.gz ve künyesi. Hiçbir yol okunamazsa ValueError."""
    from scripts import nasa_power_ozet
    bugun, hedef = bugun or datetime.now(timezone.utc).date(), Path(hedef)
    hedef.mkdir(parents=True, exist_ok=True)
    depo = list(_satirlar(Path(dizin) / NASA))
    ilk_yil = _son_ay(depo)[0] + 1
    if ilk_yil > bugun.year:
        return {"durum": "depo güncel", "son_ay": "%d-%02d" % _son_ay(depo)}
    onceki = _son_ay(_satirlar(hedef / NASA)) if (hedef / NASA).is_file() else (0, 0)
    hatalar = []
    with tempfile.TemporaryDirectory(dir=hedef) as gecici:
        for yol, oku in (("kaynak", lambda: _kaynaktan(gecici, ilk_yil, bugun, getir, bekle, saat)),
                         ("release", lambda: _releaseden(gecici, ilk_yil, opener))):
            try:
                yeni, m = oku()
            except (OSError, ValueError, KeyError) as e:
                hatalar.append(f"{yol}: {type(e).__name__}: {str(e)[:150]}")
                continue
            yeni = _tam_aylar(yeni)
            if _son_ay(yeni) < onceki or not yeni:
                hatalar.append(f"{yol}: eldekinden yeni ay yok")
                continue
            satirlar = depo + yeni
            ara = Path(gecici) / "yeni" / NASA
            nasa_power_ozet.yaz(satirlar, {
                "kaynak": m.get("kaynak"), "api": m.get("api"), "atif": m.get("atif"), "indirme_zamani": m.get("indirme_zamani"),
                "okunan_yol": yol, "donem": [int(satirlar[0]["yil"]), _son_ay(yeni)[0]], "son_ay": "%d-%02d" % _son_ay(yeni),
                "satir": len(satirlar), "kaynak_turu": "model_yeniden_analiz_turevi", "publish_enabled": False,
                "not": "Depodaki seri + sonraki tam aylar (app/veri_tazele.py). Model ve uydu türevi, ölçüm değil."}, ara)
            for ad in (NASA, NASA_KUNYE):
                os.replace(ara.with_name(ad), hedef / ad)
            return {"durum": "tazelendi", "yol": yol, "yeni_satir": len(yeni), "son_ay": "%d-%02d" % _son_ay(yeni), "hatalar": hatalar}
    raise ValueError("; ".join(hatalar))


def _veri_sonu(satir, durum):
    """Verinin kapsadığı son gün; okunamazsa None."""
    if "durum_dosyasi" in satir:
        yol = Path(durum) / satir["durum_dosyasi"]
        return date.fromisoformat(json.loads(yol.read_text(encoding="utf-8"))[satir["alan"]][:10]) if yol.is_file() else None
    yol = dosya(KOK / Path(satir["dosya"]).parent, Path(satir["dosya"]).name)
    ay = satir.get("ay")
    yil_, ay_ = max(((int(r[satir["yil"]]), int(r[ay]) if ay else 12) for r in _satirlar(yol)), default=(0, 0))
    return date(yil_, ay_, calendar.monthrange(yil_, ay_)[1]) if yil_ else None


def gecikenler(bugun, durum, takvim=TAKVIM) -> list[dict]:
    """Takvimdeki süresi geçmiş veriler: [{id, ad, son, gun, izin, yapilacak}]."""
    out = []
    for s in json.loads(Path(takvim).read_text(encoding="utf-8"))["veriler"]:
        son = _veri_sonu(s, durum)
        if son is None or (bugun - son).days > s["en_cok_gun"]:
            out.append({"id": s["id"], "ad": s["ad"], "son": son.isoformat() if son else None,
                        "gun": (bugun - son).days if son else None, "izin": s["en_cok_gun"], "yapilacak": s["yenileme"]})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("hedef", help="taze kopyaların klasörü ($VERI_TAZE)")
    r = nasa(p.parse_args(argv).hedef)
    print("VERI_TAZELE " + json.dumps(r, ensure_ascii=False))
    return r


if __name__ == "__main__":
    main()
