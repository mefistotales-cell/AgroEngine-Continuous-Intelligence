"""ERA5-Land günlük istatistik: toprak nemi, toprak sıcaklığı, kabuk sıcaklığı.

Veri kümesi `derived-era5-land-daily-statistics`. İstek alanları 2026-12-09'da CDS süreç
şemasından okundu (daily_mean / daily_minimum, frequency 1_hourly, time_zone utc+00:00).
Anahtar yalnız CDSAPI_KEY ortam değişkeninden gelir (`app.iklim_katmani.prepare_cds_env`).
Başındaki ve sonundaki boşluk atılır; boşsa indirme durur. Anahtar yazdırılmaz.

Ham dosya depoya girmez. İl ortalaması, AgERA5 ile aynı WorldCover 2021 hücre ağırlıklarını
kullanır. Hücre merkezi tabloda yoksa ağırlık uydurulmaz.
"""
import argparse
import csv
import gzip
import hashlib
import json
import time
from pathlib import Path

from app.iklim_katmani import AREA, cds_ayrinti, make_client, prepare_cds_env

KOK = Path(__file__).resolve().parents[1]
AYAR = KOK / "config" / "iklim_ham_veri.json"
AGIRLIK = KOK / "datasets" / "iklim" / "worldcover_agera5_hucre_agirlik.csv.gz"
MERKEZ = KOK / "config" / "il_merkezleri.json"
VERI_KUMESI = "derived-era5-land-daily-statistics"
ISTATISTIK = ("daily_mean", "daily_maximum", "daily_minimum")
FREKANS = "1_hourly"
SAAT_DILIMI = "utc+00:00"
TOPRAK_NEM = (
    "volumetric_soil_water_layer_1", "volumetric_soil_water_layer_2",
    "volumetric_soil_water_layer_3", "volumetric_soil_water_layer_4",
)
TOPRAK_SICAKLIK = (
    "soil_temperature_level_1", "soil_temperature_level_2",
    "soil_temperature_level_3", "soil_temperature_level_4",
)
KABUK = ("skin_temperature",)
SICAKLIK = set(TOPRAK_SICAKLIK) | set(KABUK)
DUMAN_ALAN = [37.1, 34.7, 36.8, 35.1]  # AgERA5 ET₀ duman kutusu: Tarsus çevresi (K, B, G, D)


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))["kaynaklar"]["era5_land"]


def istek(degiskenler, yil, aylar, gunler, istatistik, alan):
    if istatistik not in ISTATISTIK:
        raise ValueError(f"istatistik şemada yok: {istatistik}")
    return {
        "variable": list(degiskenler),
        "year": str(yil),
        "month": [f"{int(m):02d}" for m in aylar],
        "day": [f"{int(d):02d}" for d in gunler],
        "daily_statistic": istatistik,
        "time_zone": SAAT_DILIMI,
        "frequency": FREKANS,
        "area": list(alan),
    }


def sha256_dosya(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def manifest_denetle(kayit):
    """Lisans, SHA-256 ve eksik değer alanı yoksa kayıt kabul edilmez."""
    eksik = []
    if not kayit.get("lisans"):
        eksik.append("lisans")
    sha = kayit.get("sha256") or ""
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        eksik.append("sha256")
    if "eksik_hucre" not in kayit:
        eksik.append("eksik_hucre")
    if not str(kayit.get("url") or "").startswith("https://"):
        eksik.append("url")
    if eksik:
        raise ValueError("manifest eksik: " + ", ".join(eksik))
    return kayit


def sicaklik_cevir(degisken, deger):
    """Toprak ve kabuk sıcaklığı CDS'te kelvin. Nem m³/m³ olduğu gibi kalır."""
    if deger is None:
        return None
    if degisken in SICAKLIK:
        return deger - 273.15
    return deger


def agirlik_tablosu(yol=AGIRLIK):
    """plaka -> [(enlem, boylam, il_alan, tarim_alan)]."""
    sonuc = {}
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sonuc.setdefault(int(r["plaka"]), []).append(
                (round(float(r["hucre_enlem"]), 3), round(float(r["hucre_boylam"]), 3),
                 float(r["il_hucre_alani_km2"]), float(r["tarim_alani_km2"])))
    return sonuc


def _ortalama(ciftler):
    """(değer, ağırlık) listesi. Hepsi eksikse (None, 0.0)."""
    pay, payda = 0.0, 0.0
    for deger, agirlik in ciftler:
        if deger is None or agirlik <= 0:
            continue
        pay += deger * agirlik
        payda += agirlik
    if payda <= 0:
        return None, 0.0
    return pay / payda, payda


def il_satirlari(enlem, boylam, deger, eksik, agirlik, merkezler, degisken):
    """Tek hücre, il alanı ve tarım alanı. Eşleşmeyen hücre ağırlığı kapsama paydasında kalır, değer uydurulmaz."""
    ei = {round(float(v), 3): i for i, v in enumerate(enlem)}
    bi = {round(float(v), 3): i for i, v in enumerate(boylam)}
    if not ei or not bi:
        raise ValueError("ızgara boş")
    satirlar = []
    eksik_hucre = 0
    for plaka in sorted(agirlik):
        alan, tarim, yok_alan = [], [], 0.0
        for la, lo, a, t in agirlik[plaka]:
            i, j = ei.get(la), bi.get(lo)
            if i is None or j is None:
                yok_alan += a
                eksik_hucre += 1
                continue
            v = None if eksik[i][j] else sicaklik_cevir(degisken, deger[i][j])
            alan.append((v, a))
            tarim.append((v, t))
        il_ort, il_pay = _ortalama(alan)
        tar_ort, tar_pay = _ortalama(tarim)
        alan_toplam = sum(a for _, a in alan) + yok_alan
        tar_toplam = sum(t for _, _, _, t in agirlik[plaka])
        merkez = merkezler.get(plaka)
        tek = None
        if merkez is not None:
            la = min(ei, key=lambda x: abs(x - merkez[0]))
            lo = min(bi, key=lambda x: abs(x - merkez[1]))
            i, j = ei[la], bi[lo]
            if not eksik[i][j]:
                tek = sicaklik_cevir(degisken, deger[i][j])
        def yaz(v):
            return "" if v is None else round(v, 4)
        def kap(pay, toplam):
            return "" if toplam <= 0 else round(pay / toplam, 4)
        satirlar.append({
            "plaka": plaka,
            "tek_hucre": yaz(tek),
            "il_alan": yaz(il_ort),
            "kapsama_alan": kap(il_pay, alan_toplam),
            "il_tarim": yaz(tar_ort),
            "kapsama_tarim": kap(tar_pay, tar_toplam),
        })
    return satirlar, eksik_hucre


def merkezler_yukle(yol=MERKEZ):
    data = json.loads(Path(yol).read_text(encoding="utf-8"))
    return {int(p["plaka"]): (float(p["enlem"]), float(p["boylam"])) for p in data["iller"]}


def indir(cikti, istek_govdesi, istemci=None):
    """CDS isteği. Anahtar yazdırılmaz. Döner: (yol, sha256)."""
    a = ayar()
    karar = a.get("editor_karari") or {}
    if not karar.get("tarih") or not karar.get("metin"):
        raise SystemExit("ERA5-Land editör kararı yok; indirilmedi.")
    anahtar = prepare_cds_env()
    cikti = Path(cikti)
    cikti.parent.mkdir(parents=True, exist_ok=True)
    istemci = istemci or make_client()
    gecici = cikti.with_suffix(cikti.suffix + ".part")
    try:
        istemci.retrieve(VERI_KUMESI, istek_govdesi, str(gecici))
        gecici.replace(cikti)
    except Exception as e:  # noqa: BLE001
        gecici.unlink(missing_ok=True)
        ileti = (str(e) + cds_ayrinti(e)).replace(anahtar, "***")
        raise SystemExit(ileti[:500]) from None
    return cikti, sha256_dosya(cikti)


def manifest_yaz(yol, kayit):
    manifest_denetle(kayit)
    Path(yol).write_text(json.dumps(kayit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def duman_istegi(yil=2024, ay=4, gun=15):
    """Tek gün, tek değişken, küçük kutu. Tam dönem değildir."""
    return istek(["volumetric_soil_water_layer_1"], yil, [ay], [gun], "daily_mean", DUMAN_ALAN)


def yil_istekleri(yil, alan=AREA):
    """Bir yıl, Türkiye kutusu. İstatistikler ayrı istek: şema daily_statistic alanını dizi kabul etmiyor."""
    aylar, gunler = list(range(1, 13)), list(range(1, 32))
    return [
        istek(TOPRAK_NEM, yil, aylar, gunler, "daily_mean", alan),
        istek(TOPRAK_SICAKLIK, yil, aylar, gunler, "daily_mean", alan),
        istek(TOPRAK_SICAKLIK, yil, aylar, gunler, "daily_minimum", alan),
        istek(KABUK, yil, aylar, gunler, "daily_minimum", alan),
    ]


def ay_istekleri(yil, parca=None, alan=AREA):
    """Yıl istekleri aylara bölünür: (parça, ay, gövde). CDS günlük istatistiği istek anında hesapladığı için
    yıllık istek iş akışının süresini aşabiliyor (9 Aralık çalışması 48382443377, 3 saatte bitmedi). Aylık istek
    küçüktür; biten her ay ayrı dosya olarak kalır ve yeniden çalıştırmada atlanır."""
    out = []
    for n, govde in enumerate(yil_istekleri(yil, alan), 1):
        if parca and n != parca:
            continue
        for ay in range(1, 13):
            out.append((n, ay, dict(govde, month=[f"{ay:02d}"])))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description="ERA5-Land toprak nemi ve sıcaklığı")
    alt = p.add_subparsers(dest="komut", required=True)
    d = alt.add_parser("duman", help="Tarsus çevresinde bir gün, katman 1 nem")
    d.add_argument("--yil", type=int, default=2024)
    d.add_argument("--ay", type=int, default=4)
    d.add_argument("--gun", type=int, default=15)
    d.add_argument("--cikti", type=Path, required=True)
    y = alt.add_parser("yil", help="Bir yıl, Türkiye kutusu (ağır iş; elle başlatılır)")
    y.add_argument("--yil", type=int, required=True)
    y.add_argument("--cikti", type=Path, required=True)
    y.add_argument("--parca", type=int, choices=[1, 2, 3, 4], help="yalnız bu istek (1 nem, 2 sıcaklık ort., "
                   "3 sıcaklık min., 4 kabuk min.)")
    args = p.parse_args(argv)
    a = ayar()
    lisans = a.get("lisans") or ""
    if args.komut == "duman":
        govde = duman_istegi(args.yil, args.ay, args.gun)
        hedef = args.cikti / "era5_land_duman.nc"
        yol, sha = indir(hedef, govde)
        kayit = {
            "url": "https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics",
            "istek": govde, "sha256": sha, "lisans": lisans, "eksik_hucre": None,
            "not": "Duman indirmesi. İl ortalaması bu adımda yok; NetCDF iş akışı çıktısındadır, depoda değil.",
            "indirme_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        # eksik_hucre duman dosyasında ızgara okunmadan bilinemez; alan yine de bulunmalı
        kayit["eksik_hucre"] = "okunmadi"
        manifest_yaz(args.cikti / "era5_land_duman_manifest.json", kayit)
        print(json.dumps({"sha256": sha, "bayt": yol.stat().st_size}, ensure_ascii=False))
        return 0
    args.cikti.mkdir(parents=True, exist_ok=True)
    istekler = ay_istekleri(args.yil, args.parca)
    for n, ay, govde in istekler:
        hedef = args.cikti / f"era5_land_{args.yil}_{n}_{ay:02d}.nc"
        if hedef.exists() and hedef.stat().st_size > 0:
            print(f"{hedef.name} var, atlandı")
            continue
        yol, sha = indir(hedef, govde)
        kayit = {
            "url": "https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics",
            "istek": govde, "sha256": sha, "lisans": lisans, "eksik_hucre": "okunmadi",
            "indirme_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        manifest_yaz(args.cikti / f"era5_land_{args.yil}_{n}_{ay:02d}_manifest.json", kayit)
        print(f"{hedef.name} indi")
        time.sleep(float(a.get("bekleme_sn") or 2))
    print(json.dumps({"yil": args.yil, "parca": args.parca, "istek": len(istekler)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
