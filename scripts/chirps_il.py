"""CHIRPS günlük yağış: 81 il, 1981–2025 (GitHub Actions'ta çalışır).

Erişim kuralı: data.chc.ucsb.edu robots.txt'i bütün otomatik erişimi yasaklıyor
(``User-agent: *`` için ``Disallow: /``). İndirme yalnız ``config/iklim_ham_veri.json``
içindeki editör kararıyla yapılır; robots.txt yine her çalışmada okunur ve sonucu
manifeste yazılır. İstekler arasında en az ``bekleme_sn`` saniye beklenir.

Alt komutlar:
  kesif               dizin yapısını listeler (::notice:: satırları; veri indirmez)
  yil --year Y        Y yılının günlük NetCDF dosyasını indirir, SHA-256'sını yazar ve
                      81 il için alan ağırlıklı ve tarım (WorldCover 2021) ağırlıklı günlük yağışı çıkarır
  birlestir --dizin D yıllık çıktıları birleştirir: günlük seri, aylık toplamlar,
                      1991–2020 aylık ve yıllık normaller, birleşik manifest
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
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if i == deneme - 1:
                raise
            bekle = min(120 * (i + 1), azami_bekleme)
            print(f"::warning::{url} bağlantı hatası ({e}); {bekle} sn bekleniyor")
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


def kesit_yaz(yol, enlem, boylam, gunler, url, sha):
    """Türkiye kutusunu sıkıştırılmış NetCDF olarak yazar (eksik hücreler -9999)."""
    import netCDF4
    import numpy as np

    with netCDF4.Dataset(yol, "w") as nc:
        nc.kaynak_url = url
        nc.kaynak_sha256 = sha
        nc.not_ = "CHIRPS v3.0 rnl günlük; Türkiye kutusu kesiti (35.5–42.5 K, 25.5–45.0 D)."
        nc.createDimension("time", len(gunler))
        nc.createDimension("latitude", len(enlem))
        nc.createDimension("longitude", len(boylam))
        nc.createVariable("latitude", "f8", ("latitude",))[:] = enlem
        nc.createVariable("longitude", "f8", ("longitude",))[:] = boylam
        z = nc.createVariable("time", "i4", ("time",))
        z.units = f"days since {gunler[0][0]}"
        z[:] = np.arange(len(gunler))
        v = nc.createVariable("precip", "f4", ("time", "latitude", "longitude"), zlib=True, complevel=6,
                              fill_value=-9999.0)
        v.units = "mm/day"
        for k, (_, d, m) in enumerate(gunler):
            v[k] = np.where(m, -9999.0, d)


def yil(a, year, cikti):
    url = a["yil_dosyasi"].format(yil=year)
    print(f"::notice::{izin(url, a)}")
    time.sleep(a["bekleme_sn"])
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    ham = cikti / Path(urllib.parse.urlsplit(url).path).name
    istek = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for i in range(3):
        h = hashlib.sha256()
        try:
            with urllib.request.urlopen(istek, timeout=600) as y, ham.open("wb") as f:
                while parca := y.read(1 << 20):
                    h.update(parca)
                    f.write(parca)
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == 2:
                raise
            ra = (e.headers.get("Retry-After") or "").strip()
            bekle = min(int(ra) if ra.isdigit() else 120 * (i + 1), 600)
            print(f"::warning::{url} HTTP {e.code}; {bekle} sn bekleniyor")
            time.sleep(bekle)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError) or i == 2:
                raise
            print(f"::warning::{url} bağlantı hatası ({e}); {180 * (i + 1)} sn bekleniyor")
            time.sleep(180 * (i + 1))
    boyut = ham.stat().st_size
    enlem, boylam, gunler = netcdf_oku(ham)
    kesit = cikti / f"chirps_tr_{year}.nc"
    kesit_yaz(kesit, enlem, boylam, gunler, url, h.hexdigest())
    ham.unlink()  # tam küresel dosya saklanmaz; SHA-256'sı manifestte, Türkiye kesiti artifact'ta
    satirlar = il_ortalamalari(enlem, boylam, gunler, agirliklar())
    with gzip.open(cikti / f"chirps_il_gunluk_{year}.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(SUTUNLAR)
        w.writerows(satirlar)
    kayit = {"yil": year, "url": url, "dosya": ham.name, "bayt": boyut,
             "turkiye_kesiti": kesit.name, "kesit_sha256": hashlib.sha256(kesit.read_bytes()).hexdigest(),
             "sha256": h.hexdigest(), "gun_sayisi": len(gunler), "robots": robots_durumu(url)[1],
             "indirme_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (cikti / f"chirps_manifest_{year}.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1))
    print(f"::notice::{year}: {len(gunler)} gün, {kayit['bayt']} bayt, sha256 {kayit['sha256']}")


NORMAL = (1991, 2020)  # WMO standart normal dönemi


def aylik_toplamlar(gunluk):
    """gunluk satırları → {(yil, ay, plaka): [alan_toplam, tarim_toplam, gun, eksik_alan, eksik_tarim]}.

    Bir ayda tek gün bile eksikse o ayın toplamı boş bırakılır (eksik gün sayısı yazılır).
    """
    import calendar

    t = {}
    for r in gunluk:
        y, m = int(r["tarih"][:4]), int(r["tarih"][5:7])
        k = t.setdefault((y, m, int(r["plaka"])), [0.0, 0.0, 0, 0, 0])
        k[2] += 1
        for i, ad in ((0, "yagis_mm_alan"), (1, "yagis_mm_tarim")):
            if r[ad] == "":
                k[3 + i] += 1
            else:
                k[i] += float(r[ad])
    satir = []
    for (y, m, plaka), (a, tr, gun, ea, et) in sorted(t.items()):
        beklenen = calendar.monthrange(y, m)[1]
        ea += beklenen - gun
        et += beklenen - gun
        satir.append([y, m, plaka, round(a, 1) if ea == 0 else "", ea, round(tr, 1) if et == 0 else "", et])
    return satir


def normaller(aylik, donem=NORMAL):
    """Aylık toplamlardan il×ay ve il yıllık normal (ortalama); eksik aylar atlanır ve sayılır."""
    from statistics import mean

    kume = {}
    for y, m, plaka, a, _, tr, _ in aylik:
        if donem[0] <= y <= donem[1]:
            k = kume.setdefault((plaka, m), ([], []))
            if a != "":
                k[0].append(a)
            if tr != "":
                k[1].append(tr)
    n = donem[1] - donem[0] + 1
    satir = []
    for (plaka, m), (a, tr) in sorted(kume.items()):
        satir.append([plaka, m, round(mean(a), 1) if a else "", len(a), round(mean(tr), 1) if tr else "", len(tr)])
    for plaka in sorted({k[0] for k in kume}):
        aylar = [r for r in satir if r[0] == plaka and r[1] != 0]
        tam_a = all(r[3] == n for r in aylar) and len(aylar) == 12
        tam_t = all(r[5] == n for r in aylar) and len(aylar) == 12
        satir.append([plaka, 0, round(sum(r[2] for r in aylar), 1) if tam_a else "", n if tam_a else "",
                      round(sum(r[4] for r in aylar), 1) if tam_t else "", n if tam_t else ""])
    return sorted(satir, key=lambda r: (r[0], r[1]))


def birlestir(a, dizin, cikti):
    dizin, cikti = Path(dizin), Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    yillar = sorted(dizin.rglob("chirps_il_gunluk_*.csv.gz"))
    manifestler = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(dizin.rglob("chirps_manifest_*.json"))]
    gunluk = []
    with gzip.open(cikti / "chirps_il_gunluk.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(SUTUNLAR)
        for yol in yillar:
            with gzip.open(yol, "rt", encoding="utf-8") as g:
                for r in csv.DictReader(g):
                    gunluk.append(r)
                    w.writerow([r[s] for s in SUTUNLAR])
    aylik = aylik_toplamlar(gunluk)
    with gzip.open(cikti / "chirps_il_aylik.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["yil", "ay", "plaka", "yagis_mm_alan", "eksik_gun_alan", "yagis_mm_tarim", "eksik_gun_tarim"])
        w.writerows(aylik)
    with gzip.open(cikti / "chirps_il_normal_1991_2020.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["plaka", "ay", "normal_mm_alan", "yil_sayisi_alan", "normal_mm_tarim", "yil_sayisi_tarim"])
        w.writerows(normaller(aylik))
    eksik = sum(1 for r in gunluk if r["yagis_mm_alan"] == "")
    ozet = {
        "kaynak": a["ad"], "tanitim": a.get("tanitim_adresi"), "lisans": a.get("lisans"),
        "erisim": {"robots": a["robots"], "editor_karari": a["editor_karari"]},
        "agirlik": {"dosya": "datasets/iklim/chirps_hucre_agirlik.csv.gz",
                    "sha256": hashlib.sha256(AGIRLIK.read_bytes()).hexdigest(),
                    "not": "ESA WorldCover 2021 v200 sınıf 40 (ekili alan); 2021 haritası bütün yıllar için sabit referanstır."},
        "normal_donemi": list(NORMAL),
        "yillar": [m["yil"] for m in manifestler],
        "eksik_yil": [y for y in range(a["donem"][0], a["donem"][1] + 1) if y not in {m["yil"] for m in manifestler}],
        "gunluk_satir": len(gunluk), "eksik_alan_gunu": eksik,
        "ham_dosyalar": manifestler,
        "ciktilar": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in sorted(cikti.glob("chirps_il_*.csv.gz"))},
    }
    (cikti / "chirps_manifest.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"::notice::{len(manifestler)} yıl, {len(gunluk)} il-gün, eksik yıl: {ozet['eksik_yil']}")


def belge(a, alt):
    """Kök altındaki bir metin belgesini (README) okur; lisans/atıf/dosya adı satırlarını yazdırır."""
    url = urllib.parse.urljoin(a["indirme_koku"], alt)
    print(f"::notice::{izin(url, a)}")
    time.sleep(a["bekleme_sn"])
    metin = getir(url).decode("utf-8", "replace")
    print(f"::notice title=belge {alt}::sha256 {hashlib.sha256(metin.encode()).hexdigest()} {len(metin)} karakter")
    print(metin)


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
    o = alt.add_parser("belge")
    o.add_argument("--alt", required=True)
    b = alt.add_parser("birlestir")
    b.add_argument("--dizin", required=True)
    b.add_argument("--out", default="output")
    arg = p.parse_args(argv)
    if arg.komut == "kesif":
        kesif(ayar(), arg.alt, arg.derinlik)
    elif arg.komut == "yil":
        yil(ayar(), arg.year, arg.out)
    elif arg.komut == "belge":
        belge(ayar(), arg.alt)
    elif arg.komut == "birlestir":
        birlestir(ayar(), arg.dizin, arg.out)


if __name__ == "__main__":
    main()
