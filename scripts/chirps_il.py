"""CHIRPS günlük yağış: 81 il, 1981–2025 (GitHub Actions'ta çalışır).

Erişim kuralı: data.chc.ucsb.edu robots.txt'i bütün otomatik erişimi yasaklıyor
(``User-agent: *`` için ``Disallow: /``). İndirme yalnız ``config/iklim_ham_veri.json``
içindeki editör kararıyla yapılır; robots.txt yine her çalışmada okunur ve sonucu
manifeste yazılır. İstekler arasında en az ``bekleme_sn`` saniye beklenir.

Alt komutlar:
  kesif               dizin yapısını listeler (::notice:: satırları; veri indirmez)
  yil --year Y        Y yılının günlük NetCDF dosyasını indirir, SHA-256'sını yazar ve
                      81 il için alan ağırlıklı ve tarım (WorldCover 2021) ağırlıklı günlük yağışı çıkarır
"""
import argparse
import csv
import gzip
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from app import robots_gate

KOK = Path(__file__).resolve().parent.parent
AYAR = KOK / "config" / "iklim_ham_veri.json"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))["kaynaklar"]["chirps"]


def getir(url, zaman=120, deneme=3, azami_bekleme=600):
    """HTTP 429/503'te sunucunun Retry-After süresine uyar (yoksa 60, 120… sn); en çok ``deneme`` kez."""
    istek = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for i in range(deneme):
        try:
            with urllib.request.urlopen(istek, timeout=zaman) as y:
                return y.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == deneme - 1:
                raise
            ra = (e.headers.get("Retry-After") or "").strip()
            bekle = min(int(ra) if ra.isdigit() else 60 * (i + 1), azami_bekleme)
            print(f"::warning::{url} HTTP {e.code}; Retry-After={ra or '-'}; {bekle} sn bekleniyor")
            time.sleep(bekle)


def robots_durumu(url):
    """robots.txt okunur; (izinli_mi, gerekçe). Editör kararı ayrıca denetlenir."""
    kurallar = robots_gate.rules_for(url, getir)
    return kurallar.can_fetch(AGENT, url), kurallar.reason


def izin(url, a):
    izinli, neden = robots_durumu(url)
    if izinli:
        return f"robots izin veriyor ({neden})"
    karar = a.get("editor_karari") or {}
    if not karar.get("tarih") or not karar.get("metin"):
        raise SystemExit(f"{url}: robots.txt yasaklıyor ({neden}) ve editör kararı yok; indirilmedi.")
    return f"robots yasaklıyor ({neden}); editör kararı {karar['tarih']}"


AGIRLIK = KOK / "datasets" / "iklim" / "chirps_hucre_agirlik.csv.gz"
# Türkiye kutusu (hücre merkezleri bu aralıkta kalır); ağırlık tablosunun kapsamı
GUNEY, KUZEY, BATI, DOGU = 35.5, 42.5, 25.5, 45.0


def agirliklar(yol=AGIRLIK):
    """plaka -> [(enlem, boylam, il_alani_km2, tarim_alani_km2)] (WorldCover 2021 sabit referans)."""
    sonuc = {}
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sonuc.setdefault(int(r["plaka"]), []).append(
                (float(r["hucre_enlem"]), float(r["hucre_boylam"]),
                 float(r["il_hucre_alani_km2"]), float(r["tarim_alani_km2"])))
    return sonuc


def il_ortalamalari(enlem, boylam, gunler, agirlik):
    """gunler: [(tarih, 2B dizi (enlem × boylam), eksik maskesi)] → satırlar.

    Eksik (dolgu/NaN) hücreler ağırlıktan çıkarılır; ``kapsama`` kullanılan ağırlığın
    toplama oranıdır (1 = eksiksiz). Değer uydurulmaz: bütün hücreler eksikse boş bırakılır.
    """
    import numpy as np

    ei = {round(float(v), 3): i for i, v in enumerate(enlem)}
    bi = {round(float(v), 3): i for i, v in enumerate(boylam)}
    iller = {}
    for plaka, hucreler in agirlik.items():
        sat, sut, wa, wt, yok = [], [], [], [], 0.0
        for la, lo, a, t in hucreler:
            i, j = ei.get(round(la, 3)), bi.get(round(lo, 3))
            if i is None or j is None:
                yok += a
                continue
            sat.append(i); sut.append(j); wa.append(a); wt.append(t)
        iller[plaka] = (np.array(sat), np.array(sut), np.array(wa), np.array(wt), yok)
    satirlar = []
    for tarih, deger, eksik in gunler:
        for plaka in sorted(iller):
            s, u, wa, wt, yok = iller[plaka]
            v, gecerli = deger[s, u], ~eksik[s, u]
            kayit = [tarih, plaka]
            for w, toplam in ((wa, wa.sum() + yok), (wt, wt.sum())):
                ww = w * gecerli
                if toplam <= 0 or ww.sum() <= 0:
                    kayit += ["", ""]
                else:
                    kayit += [round(float((v * ww).sum() / ww.sum()), 2), round(float(ww.sum() / toplam), 4)]
            satirlar.append(kayit)
    return satirlar


SUTUNLAR = ["tarih", "plaka", "yagis_mm_alan", "kapsama_alan", "yagis_mm_tarim", "kapsama_tarim"]


def netcdf_oku(yol):
    """Yıllık CHIRPS NetCDF → (enlem, boylam, [(tarih, 2B, maske)]) yalnız Türkiye kutusu."""
    import netCDF4
    import numpy as np

    with netCDF4.Dataset(yol) as nc:
        ad = next(k for k in ("precip", "precipitation", "pr") if k in nc.variables)
        la = nc.variables["latitude" if "latitude" in nc.variables else "lat"][:]
        lo = nc.variables["longitude" if "longitude" in nc.variables else "lon"][:]
        zv = nc.variables["time"]
        zaman = netCDF4.num2date(zv[:], zv.units, getattr(zv, "calendar", "standard"))
        ia = np.nonzero((la >= GUNEY) & (la <= KUZEY))[0]
        ib = np.nonzero((lo >= BATI) & (lo <= DOGU))[0]
        v = nc.variables[ad]
        v.set_auto_mask(True)
        gunler = []
        for k, z in enumerate(zaman):
            d = v[k, ia.min():ia.max() + 1, ib.min():ib.max() + 1]
            maske = np.ma.getmaskarray(d) | ~np.isfinite(np.ma.filled(d, np.nan)) | (np.ma.filled(d, -1) < 0)
            gunler.append((f"{z.year:04d}-{z.month:02d}-{z.day:02d}", np.ma.filled(d, 0.0).astype(float), maske))
        return la[ia.min():ia.max() + 1], lo[ib.min():ib.max() + 1], gunler


def yil(a, year, cikti):
    url = a["yil_dosyasi"].format(yil=year)
    print(f"::notice::{izin(url, a)}")
    time.sleep(a["bekleme_sn"])
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    ham = cikti / Path(urllib.parse.urlsplit(url).path).name
    h = hashlib.sha256()
    istek = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(istek, timeout=600) as y, ham.open("wb") as f:
        while parca := y.read(1 << 20):
            h.update(parca)
            f.write(parca)
    enlem, boylam, gunler = netcdf_oku(ham)
    satirlar = il_ortalamalari(enlem, boylam, gunler, agirliklar())
    with gzip.open(cikti / f"chirps_il_gunluk_{year}.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(SUTUNLAR)
        w.writerows(satirlar)
    kayit = {"yil": year, "url": url, "dosya": ham.name, "bayt": ham.stat().st_size,
             "sha256": h.hexdigest(), "gun_sayisi": len(gunler), "robots": robots_durumu(url)[1],
             "indirme_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (cikti / f"chirps_manifest_{year}.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1))
    print(f"::notice::{year}: {len(gunler)} gün, {kayit['bayt']} bayt, sha256 {kayit['sha256']}")


def baglantilar(html):
    return sorted({h for h in re.findall(r'href="([^"?#]+)"', html) if not h.startswith(("/", "http", ".."))})


def kesif(a, alt="", derinlik=3):
    kok = urllib.parse.urljoin(a["indirme_koku"], alt)
    print(f"::notice::{izin(kok, a)}")
    time.sleep(a["bekleme_sn"])
    kuyruk, gorulen = [(kok, 0)], 0
    while kuyruk and gorulen < 40:
        url, d = kuyruk.pop(0)
        try:
            html = getir(url).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            print(f"::warning::{url} HTTP {e.code}")
            continue
        gorulen += 1
        ogeler = baglantilar(html)
        print(f"::notice title=dizin {urllib.parse.urlsplit(url).path}::" + " | ".join(ogeler[:40])
              + (f" … ({len(ogeler)} öğe) … " + " | ".join(ogeler[-5:]) if len(ogeler) > 40 else ""))
        if d < derinlik:
            for o in ogeler:
                if o.endswith("/") and re.search(r"daily|netcdf|p05|final|global|tifs|cogs|rnl|sat|byyear", o, re.I):
                    kuyruk.append((urllib.parse.urljoin(url, o), d + 1))
        time.sleep(a["bekleme_sn"])


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m scripts.chirps_il")
    alt = p.add_subparsers(dest="komut", required=True)
    k = alt.add_parser("kesif")
    k.add_argument("--alt", default="", help="indirme kökünden göreli başlangıç dizini")
    k.add_argument("--derinlik", type=int, default=3)
    y = alt.add_parser("yil")
    y.add_argument("--year", type=int, required=True)
    y.add_argument("--out", default="output")
    arg = p.parse_args(argv)
    if arg.komut == "kesif":
        kesif(ayar(), arg.alt, arg.derinlik)
    elif arg.komut == "yil":
        yil(ayar(), arg.year, arg.out)


if __name__ == "__main__":
    main()
