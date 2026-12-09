"""İklim katmanı (Aşama 2): 81 il × 2015–2025 günlük tarımsal iklim serisi; model/yeniden analiz türevi veridir, ölçüm değildir.

Kaynaklar (köken türü ayrı tutulur):
- Copernicus AgERA5 (C3S, `sis-agrometeorological-indicators`, yeniden analiz türevi, 0,1°): lisanslı CDS API, resmî `cdsapi`
  istemcisiyle. Editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı.
  Anahtar yalnız ortam değişkeninden (`CDSAPI_KEY`) okunur; yazdırılmaz, dosyaya ya da komut satırına yazılmaz.
- NASA POWER (MERRA-2 / CERES türevi model verisi): robots.txt `/api/` yolunu yasaklıyor. Bu yüzden çekim, robots kapısından
  geçmeden ve editör kararı kaydedilmeden çalışmaz (`power_fetch` → `RobotsBlocked`).

Korelasyon nedensellik değildir: ürün bağı yalnız il × yıl aday eşleşmesidir (`crop_links`).
Büyük veri `main`'e girmez; tam günlük dosya depo dışında durur (docs/IKLIM_KATMANI.md), depoda yıllık özet ve örnek vardır.
"""
import csv
import datetime
import gzip
import hashlib
import io
import json
import math
import os
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CENTROIDS = ROOT / "config/il_merkezleri.json"
MEDAS_CSV = ROOT / "datasets/official/medas_il.csv.gz"
CDS_URL = "https://cds.climate.copernicus.eu/api"
CDS_DATASET = "sis-agrometeorological-indicators"
AGERA5_VERSION = "2_0"
AREA = [42.2, 25.5, 35.7, 45.0]  # K, B, G, D: Türkiye sınır kutusu (il merkezleri bu kutudadır)
EDITOR_KARARI_AGERA5 = "editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı"
PROVENANCE_AGERA5 = {
    "kaynak": "Copernicus C3S AgERA5 (sis-agrometeorological-indicators)", "kok_turu": "model_yeniden_analiz_turevi",
    "olcum_degil": True, "cozunurluk_derece": 0.1, "doi": "https://doi.org/10.24381/cds.6c68c9bb",
    "uretici": "Wageningen Environmental Research (C3S adına)", "lisans": "CC-BY (CDS 'CC-BY licence (rev. 1)')",
}
# grup -> (CDS istek parçası, NetCDF değişkeni -> (çıktı sütunu, birim dönüşümü))
GROUPS = {
    "tmax": ({"variable": ["2m_temperature"], "statistic": ["24_hour_maximum"]}, {"Temperature_Air_2m_Max_24h": "tmax_c"}),
    "tmin": ({"variable": ["2m_temperature"], "statistic": ["24_hour_minimum"]}, {"Temperature_Air_2m_Min_24h": "tmin_c"}),
    "tmean": ({"variable": ["2m_temperature"], "statistic": ["24_hour_mean"]}, {"Temperature_Air_2m_Mean_24h": "tmean_c"}),
    "yagis": ({"variable": ["precipitation_flux"]}, {"Precipitation_Flux": "yagis_mm"}),
    "radyasyon": ({"variable": ["solar_radiation_flux"]}, {"Solar_Radiation_Flux": "radyasyon_mj_m2"}),
    "nem": ({"variable": ["2m_relative_humidity"], "time": ["12_00"]}, {"Relative_Humidity_2m_12h": "nem12_yuzde"}),
    "ruzgar": ({"variable": ["10m_wind_speed"], "statistic": ["24_hour_mean"]}, {"Wind_Speed_10m_Mean_24h": "ruzgar_ms"}),
}
KAYNAK_ID = "copernicus-agera5"  # config/source_inventory.json kimliği
KAYNAK_TURU = "model_yeniden_analiz_turevi"  # istasyon ölçümü (MGM) değil; MGM kayıtları gelirse "istasyon_olcumu"
KAYIT_SAYILMAYAN = ("gdd_taban10", "tmax_ge35_gun")  # sabit eşikli türetilmiş değerler: tabloda durur, kayıt sayılmaz
GOSTERGELER = ("tmean_ort_c", "tmax_ort_c", "tmin_ort_c", "yagis_toplam_mm", "radyasyon_ort_mj_m2", "nem12_ort_yuzde", "ruzgar_ort_ms",
               "don_gunu_tmin_lt0", "yaz_gunu_tmax_gt25", "yagisli_gun_ge1mm", "en_uzun_kurak_dizi_gun", "gunluk_yagis_maks_mm")
KAYIT_ANAHTARI = "kaynak + il + ürün/tür (iklim) + dönem + gösterge"  # docs/KAYIT_TANIMI.md, editör kararı 9 Aralık 2026
SAMPLE_PROVINCES = (1, 6, 31, 33)  # Adana, Ankara, Hatay, Mersin: depoda günlük örnek (tam dosya depo dışında)
COLUMNS = ("tmax_c", "tmin_c", "tmean_c", "yagis_mm", "radyasyon_mj_m2", "nem12_yuzde", "ruzgar_ms")


class RobotsBlocked(RuntimeError):
    pass


def load_centroids(path=CENTROIDS):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["iller"]


# ---------------------------------------------------------------- AgERA5 çekimi
def agera5_request(group, year):
    """Bir grup × yıl için CDS isteği (yıllık parça; Türkiye kutusu). Tek değişken ve tek istatistik: üç istatistik birden maliyet sınırını aştı (403, 'cost limits exceeded')."""
    part, _ = GROUPS[group]
    req = dict(part)
    req.update({"year": [str(year)], "month": [f"{m:02d}" for m in range(1, 13)], "day": [f"{d:02d}" for d in range(1, 32)],
                "area": list(AREA), "version": AGERA5_VERSION})
    return req


def zip_name(group, year):
    return f"agera5_{group}_{year}.zip"


def cds_ayrinti(exc):
    """CDS hata yanıtının gövdesi (title/detail); yalnız HTTP yanıtı taşıyan hatalarda. Çağıran anahtarı maskeler."""
    metin = getattr(getattr(exc, "response", None), "text", "") or ""
    return f" | CDS yanıtı: {metin[:400]}" if metin else ""


def prepare_cds_env():
    """CDSAPI_KEY ve varsa CDSAPI_URL başındaki ve sonundaki boşluğu atar.

    GitHub sırrının sonundaki satır sonu HTTP başlığını bozar. Anahtar yazdırılmaz.
    Boş anahtar, ya da tanımlı ama boş adres, açık hata verir.
    """
    key = os.environ.get("CDSAPI_KEY", "").strip()
    if not key:
        raise SystemExit("CDSAPI_KEY tanımlı değil.")
    os.environ["CDSAPI_KEY"] = key
    if "CDSAPI_URL" in os.environ:
        url = os.environ["CDSAPI_URL"].strip()
        if not url:
            raise SystemExit("CDSAPI_URL tanımlı değil.")
        os.environ["CDSAPI_URL"] = url
    return key


def make_client():
    """Resmî cdsapi istemcisi. Anahtar yalnız ortam değişkeninden gelir; hiçbir yere yazılmaz ve yazdırılmaz."""
    import cdsapi
    return cdsapi.Client(url=CDS_URL, key=prepare_cds_env(), quiet=True, progress=False, retry_max=3, sleep_max=30)


def agera5_fetch(out_dir, years, groups=None, client=None, sleep=2.0, log=print):
    """Yıllık parçalar halinde sırayla çeker (en çok bir istek; kuyruk kuralına saygı). Var olan dosya atlanır (devam edilebilir).
    Döner: {'ok': n, 'atlandi': n, 'hata': [(grup, yıl, ileti)], 'sure_s': x}."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    client = client or make_client()
    res = {"ok": 0, "atlandi": 0, "hata": [], "sure_s": 0.0}
    t0 = time.time()
    for year in years:
        for g in groups or GROUPS:
            target = out / zip_name(g, year)
            if target.exists() and target.stat().st_size > 0:
                res["atlandi"] += 1
                continue
            tmp = target.with_suffix(f".{os.getpid()}.part")
            try:
                client.retrieve(CDS_DATASET, agera5_request(g, year), str(tmp))
                tmp.replace(target)
                res["ok"] += 1
                log(f"tamam {g} {year}")
            except Exception as e:  # noqa: BLE001 — hata sayılır, sonraki parçaya geçilir
                msg = str(e)
                key = os.environ.get("CDSAPI_KEY", "")
                if key:
                    msg = msg.replace(key, "***")
                res["hata"].append((g, year, msg[:300]))
                log(f"HATA {g} {year}: {msg[:200]}")
                tmp.unlink(missing_ok=True)
            time.sleep(sleep)
    res["sure_s"] = round(time.time() - t0, 1)
    return res


# ---------------------------------------------------------------- AgERA5 çıkarımı
def nearest_index(values, x):
    return min(range(len(values)), key=lambda i: abs(values[i] - x))


def convert(column, value):
    """AgERA5 birimleri: sıcaklık K → °C; ışınım J m-2 gün-1 → MJ m-2 gün-1; yağış mm gün-1, rüzgâr m s-1, nem % olduğu gibi."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    if column in ("tmax_c", "tmin_c", "tmean_c"):
        return round(value - 273.15, 2)
    if column == "radyasyon_mj_m2":
        return round(value / 1e6, 3)
    return round(value, 2)


def read_day(path):
    """Tek günlük AgERA5 NetCDF dosyası → (tarih, enlem[], boylam[], {değişken: 2B değer(satır=enlem)}). netCDF4 gerekir (CI'da yok)."""
    import netCDF4
    nc = netCDF4.Dataset(path)
    try:
        days = float(nc["time"][0])
        date = datetime.date(1900, 1, 1) + datetime.timedelta(days=int(days))
        lats, lons = [float(v) for v in nc["lat"][:]], [float(v) for v in nc["lon"][:]]
        data = {}
        for name, var in nc.variables.items():
            if len(var.dimensions) == 3:
                data[name] = var[0, :, :].filled(float("nan")).tolist()
        return date, lats, lons, data
    finally:
        nc.close()


def cells_for(provinces, lats, lons):
    """Her il için (enlem indeksi, boylam indeksi, hücre enlemi, hücre boylamı)."""
    out = {}
    for p in provinces:
        i, j = nearest_index(lats, p["enlem"]), nearest_index(lons, p["boylam"])
        out[p["plaka"]] = (i, j, lats[i], lons[j])
    return out


def extract_zip(zip_path, group, provinces, reader=read_day, workdir=None):
    """Bir zip → {(plaka, tarih): {sütun: değer}} ve il hücre koordinatları. reader sınama için değiştirilebilir."""
    import tempfile
    mapping = GROUPS[group][1]
    rows, cells = {}, {}
    with tempfile.TemporaryDirectory(dir=workdir) as tmp, zipfile.ZipFile(zip_path) as z:
        for name in sorted(n for n in z.namelist() if n.endswith(".nc")):
            z.extract(name, tmp)
            date, lats, lons, data = reader(os.path.join(tmp, name))
            os.remove(os.path.join(tmp, name))
            if not cells:
                cells = cells_for(provinces, lats, lons)
            for var, column in mapping.items():
                grid = data.get(var)
                if grid is None:
                    continue
                for plaka, (i, j, _, _) in cells.items():
                    rows.setdefault((plaka, date.isoformat()), {})[column] = convert(column, grid[i][j])
    return rows, cells


def write_daily(rows, path, names=None):
    """Geniş biçim: il × gün satırı (ham dosya; kayıt sayılmaz). `il` yazımı MEDAS ve zirai don kayıtlarıyla aynıdır."""
    names = names or {i["plaka"]: i["ad"] for i in load_centroids()}
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(("il", "plaka", "tarih") + COLUMNS + ("kaynak_turu",))
        for (plaka, date) in sorted(rows):
            r = rows[(plaka, date)]
            w.writerow([names[plaka], plaka, date] + ["" if r.get(c) is None else r[c] for c in COLUMNS] + [KAYNAK_TURU])


# ---------------------------------------------------------------- özetler
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def yearly_summary(daily_rows, gdd_base=10.0, by="yil", names=None):
    """Günlük satırlardan il × yıl özeti. Tanımlar: don günü Tmin<0 °C ve yaz günü Tmax>25 °C (ETCCDI FD ve SU); Tmax≥35 °C sabit eşiktir,
    bilimsel bir tanım değildir; GDD = Σ max(0, (Tmax+Tmin)/2 − taban), taban 10 °C. Yağışlı gün: günlük yağış ≥ 1 mm (ETCCDI R1mm); en uzun kurak dizi: ardışık < 1 mm gün sayısı (ETCCDI CDD); günlük yağış maksimumu (ETCCDI Rx1day).
    Eksik günler sayılmaz (gun_sayisi yazılır). Göstergeler model verisinden türetilir, ölçüm değildir."""
    acc = {}
    for (plaka, date), r in daily_rows:
        key = (plaka, int(date[:4])) if by == "yil" else (plaka, int(date[:4]), int(date[5:7]))
        a = acc.setdefault(key, {"n": 0, "tmean": [], "tmax": [], "tmin": [], "p": 0.0, "np": 0, "rad": [], "fd": 0,
                                                    "su25": 0, "tmax35": 0, "gdd": 0.0, "nem": [], "ruz": [], "r1": 0, "rx1": None,
                                                    "run": 0, "cdd": 0})
        a["n"] += 1
        if r.get("tmean_c") is not None:
            a["tmean"].append(r["tmean_c"])
        if r.get("tmax_c") is not None:
            a["tmax"].append(r["tmax_c"])
            a["su25"] += r["tmax_c"] > 25
            a["tmax35"] += r["tmax_c"] >= 35
        if r.get("tmin_c") is not None:
            a["tmin"].append(r["tmin_c"])
            a["fd"] += r["tmin_c"] < 0
        if r.get("tmax_c") is not None and r.get("tmin_c") is not None:
            a["gdd"] += max(0.0, (r["tmax_c"] + r["tmin_c"]) / 2 - gdd_base)
        if r.get("yagis_mm") is not None:
            a["p"] += r["yagis_mm"]
            a["np"] += 1
            a["r1"] += r["yagis_mm"] >= 1.0
            a["rx1"] = r["yagis_mm"] if a["rx1"] is None else max(a["rx1"], r["yagis_mm"])
            a["run"] = a["run"] + 1 if r["yagis_mm"] < 1.0 else 0
            a["cdd"] = max(a["cdd"], a["run"])
        if r.get("nem12_yuzde") is not None:
            a["nem"].append(r["nem12_yuzde"])
        if r.get("ruzgar_ms") is not None:
            a["ruz"].append(r["ruzgar_ms"])
        if r.get("radyasyon_mj_m2") is not None:
            a["rad"].append(r["radyasyon_mj_m2"])
    mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else ""  # noqa: E731
    out = []
    names = names or {i["plaka"]: i["ad"] for i in load_centroids()}
    for key, a in sorted(acc.items()):
        plaka, year = key[0], key[1]
        period = {"yil": year} if by == "yil" else {"yil": year, "ay": key[2]}
        out.append({"il": names[plaka], "plaka": plaka, **period, "kaynak_id": KAYNAK_ID, "kaynak_turu": KAYNAK_TURU, "gun_sayisi": a["n"], "tmean_ort_c": mean(a["tmean"]), "tmax_ort_c": mean(a["tmax"]),
                    "tmin_ort_c": mean(a["tmin"]), "yagis_toplam_mm": round(a["p"], 1) if a["np"] else "", "radyasyon_ort_mj_m2": mean(a["rad"]),
                    "don_gunu_tmin_lt0": a["fd"], "yaz_gunu_tmax_gt25": a["su25"], "tmax_ge35_gun": a["tmax35"],
                    "gdd_taban10": round(a["gdd"], 1), "nem12_ort_yuzde": mean(a["nem"]), "ruzgar_ort_ms": mean(a["ruz"]),
                    "yagisli_gun_ge1mm": a["r1"], "en_uzun_kurak_dizi_gun": a["cdd"], "gunluk_yagis_maks_mm": "" if a["rx1"] is None else round(a["rx1"], 1)})
    return out


def kayit_anahtarlari(rows):
    """İklim kayıt anahtarları: (kaynak, il, "iklim", dönem, gösterge). Dönem yıl (il × yıl) ya da yıl-ay (il × ay). Ölçülmüş günlük
    değerlerin toplulaştırması (don günü, ortalama, toplam) kayıttır; sabit eşikli türetilmiş göstergeler (KAYIT_SAYILMAYAN) ve
    değeri boş hücreler kayıt değildir. Günlük satırlar bu işleve verilmez; ham dosyada kalır."""
    keys = []
    for r in rows:
        donem = str(r["yil"]) + (f"-{int(r['ay']):02d}" if str(r.get("ay") or "").strip() else "")
        keys += [(r["kaynak_id"], r["il"], "iklim", donem, g) for g in GOSTERGELER if str(r.get(g, "")).strip() != ""]
    return keys


def write_table(rows, path):
    rows = list(rows)
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def read_daily(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            yield (int(r["plaka"]), r["tarih"]), {c: (float(r[c]) if r[c] != "" else None) for c in COLUMNS}


def crop_groups():
    """23 ürünlük kapsam listesi (config/consistency_checks.json → coverage.products): grup → MEDAS ürün anahtarları."""
    cov = json.loads((ROOT / "config/consistency_checks.json").read_text(encoding="utf-8"))["coverage"]
    return cov["products"], tuple(cov["years"])


def crop_links(summary, medas_path=MEDAS_CSV, groups=None):
    """İl × yıl × ürün grubu ADAY bağı: iklim özeti ile MEDAS üretim ve alan değerleri aynı il ve yılda yan yana durur.
    Alt kalemler (ör. buğday ve durum buğdayı) toplanır. Nedensellik ya da korelasyon iddiası yoktur; yalnız birleştirme."""
    groups = groups or crop_groups()[0]
    group_of = {p: g for g, ps in groups.items() for p in ps}
    by = {(s["plaka"], s["yil"]): s for s in summary}
    names = {i["plaka"]: i["ad"] for i in load_centroids()}
    acc = {}
    with gzip.open(medas_path, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            g = group_of.get(r["product"])
            if not g or r["metric"] not in ("crop_production", "harvested_area", "sown_area"):
                continue
            key = (int(r["province_code"]), int(r["year"]), g)
            if (key[0], key[1]) in by:
                m = acc.setdefault(key, {})
                m[r["metric"]] = m.get(r["metric"], 0.0) + float(r["value"])
    out = []
    for (plaka, year, g), m in sorted(acc.items()):
        out.append({"il": names[plaka], "plaka": plaka, "yil": year, "urun_grubu": g, "iklim_kaynak_turu": KAYNAK_TURU, "uretim_ton": round(m["crop_production"], 1) if "crop_production" in m else "",
                    "hasat_alan_da": round(m["harvested_area"], 1) if "harvested_area" in m else "",
                    "ekilen_alan_da": round(m["sown_area"], 1) if "sown_area" in m else "",
                    "baglanti": "aday", "not": "aynı il ve yıl; neden değildir"})
    return out


# ---------------------------------------------------------------- NASA POWER (robots kapılı)
POWER_PARAMS = ("T2M_MAX", "T2M_MIN", "T2M", "PRECTOTCORR", "ALLSKY_SFC_SW_DWN", "RH2M", "WS2M")
POWER_HOST = "power.larc.nasa.gov"
POWER_PATH = "/api/temporal/daily/point"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"


def power_url(lat, lon, start, end):
    return (f"https://{POWER_HOST}{POWER_PATH}?parameters={','.join(POWER_PARAMS)}&community=AG&longitude={lon}&latitude={lat}"
            f"&start={start}&end={end}&format=JSON&time-standard=UTC")


def power_check_robots(fetch):
    """robots.txt önce okunur (RFC 9309, depodaki kapı). İzin yoksa RobotsBlocked."""
    from app import robots_gate
    url = power_url(0, 0, "20150101", "20150102")
    if not robots_gate.allowed(url, AGENT, fetch):
        raise RobotsBlocked(f"{POWER_HOST}{POWER_PATH} robots.txt ile yasak; editör kararı gerekir")


def power_fetch(provinces, fetch_json, robots_fetch, editor_karari=None, start="20150101", end="20251231", sleep=1.5, log=print):
    """Yalnız robots izin verirse ya da editör kararı açıkça verilirse çalışır. Tek il tek istek (0,5° ızgarada aynı hücreyi tekrar sorma)."""
    if not editor_karari:
        power_check_robots(robots_fetch)
    out = {}
    for p in provinces:
        out[p["plaka"]] = fetch_json(power_url(p["enlem"], p["boylam"], start, end))
        time.sleep(sleep)
    return out


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python -m app.iklim_katmani")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("agera5-fetch", help="AgERA5 yıllık parçaları çeker (CDSAPI_KEY ortam değişkeni)")
    f.add_argument("--out", required=True)
    f.add_argument("--years", default="2015-2025")
    f.add_argument("--groups", default=",".join(GROUPS))
    e = sub.add_parser("agera5-extract", help="indirilen zip dosyalarından il serisi çıkarır")
    e.add_argument("--dir", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--years", default="2015-2025")
    a = ap.parse_args(argv)
    y0, y1 = (int(x) for x in a.years.split("-"))
    years = range(y0, y1 + 1)
    if a.cmd == "agera5-fetch":
        res = agera5_fetch(a.out, years, groups=a.groups.split(","))
        print(json.dumps({k: res[k] for k in ("ok", "atlandi", "sure_s")} | {"hata_sayisi": len(res["hata"])}, ensure_ascii=False))
        return 1 if res["hata"] else 0
    provinces = load_centroids()
    t0 = time.time()
    daily, cells_all = {}, {}
    for year in years:
        for g in GROUPS:
            zp = Path(a.dir) / zip_name(g, year)
            if not zp.exists():
                print(f"eksik: {zp.name}", file=sys.stderr)
                continue
            rows, cells = extract_zip(zp, g, provinces)
            for k, v in rows.items():
                daily.setdefault(k, {}).update(v)
            cells_all = cells or cells_all
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "agera5_il_gunluk.csv.gz"
    write_daily(daily, target)
    write_daily({k: v for k, v in daily.items() if k[0] in SAMPLE_PROVINCES}, out / "agera5_il_gunluk_ornek.csv.gz")
    summary = yearly_summary(read_daily(target))
    write_table(summary, out / "agera5_il_yillik.csv.gz")
    monthly = yearly_summary(read_daily(target), by="ay")
    write_table(monthly, out / "agera5_il_aylik.csv.gz")
    links = crop_links(summary)
    write_table(links, out / "iklim_urun_aday_bagi.csv.gz")
    eksik = {c: sum(1 for r in daily.values() if r.get(c) is None) for c in COLUMNS}
    manifest = {
        "uretim_tarihi": datetime.date.today().isoformat(), "alma_tarihi": datetime.date.today().isoformat(), "surum": "AgERA5 v2.0 (final-v2.0.0)",
        **PROVENANCE_AGERA5, "editor_karari": EDITOR_KARARI_AGERA5, "yil_araligi": [y0, y1],
        "il_sayisi": len({k[0] for k in daily}), "gun_satiri": len(daily), "eksik_deger_sayisi": eksik,
        "kayit_kurali": ("kayıt = kaynak + il + gösterge + yıl (aylık tabloda ay); günlük satırlar ham dosyadadır ve sayılmaz; "
                         "ölçülmüş günlük değerlerin toplulaştırması (don günü, ortalama, toplam) kayıttır; "
                         "sabit eşikli türetilmiş değerler (gdd_taban10, tmax_ge35_gun) tabloda durur ama kayıt sayılmaz"),
        "kayit_anahtari": KAYIT_ANAHTARI,
        "kayit_sayilan_gostergeler": list(GOSTERGELER),
        "kayit_sayisi_yillik": len(set(kayit_anahtarlari(summary))), "kayit_sayisi_aylik": len(set(kayit_anahtarlari(monthly))),
        "il_hucreleri": {str(p["plaka"]): {"istek_enlem": p["enlem"], "istek_boylam": p["boylam"], "hucre_enlem": round(cells_all[p["plaka"]][2], 2),
                                           "hucre_boylam": round(cells_all[p["plaka"]][3], 2)} for p in provinces if p["plaka"] in cells_all},
        "kapsam_il_yil_gun": {f"{pl}-{yr}": n for (pl, yr), n in sorted(Counter((k[0], int(k[1][:4])) for k in daily).items())},
        "dosyalar": {f.name: {"sha256": sha256_file(f), "bayt": f.stat().st_size} for f in sorted(out.glob("*.csv.gz"))},
        "sure_s": round(time.time() - t0, 1)}
    (out / "agera5_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"satir": len(daily), "yillik": len(summary), "aylik": len(monthly), "aday_bag": len(links), "sure_s": manifest["sure_s"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
