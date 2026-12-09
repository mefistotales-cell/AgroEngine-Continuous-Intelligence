import csv
import json
from datetime import datetime, timezone

from app import istasyon_noaa as noaa


def test_quality_codes_and_missing():
    assert noaa.sicaklik("+0120,1") == 12.0 and noaa.sicaklik("-0035,5") == -3.5
    assert noaa.sicaklik("+9999,9") is None and noaa.sicaklik("+0120,3") is None and noaa.sicaklik("") is None
    assert noaa.yagis_24s(["06,0040,3,1", "24,0062,3,1"]) == 6.2
    assert noaa.yagis_24s(["24,0000,2,1"]) == 0.0  # iz miktar
    assert noaa.yagis_24s(["24,9999,9,9"]) is None and noaa.yagis_24s(["12,0110,3,1"]) is None


def _saat(gun, saatler, t=10.0):
    return [(datetime(2020, 1, gun, h, tzinfo=timezone.utc), t + h / 10) for h in saatler]


def test_daily_rules_local_day():
    tam = _saat(5, range(0, 24))  # UTC 00–23 → yerel 03–02: 5 Ocak'ın 21 saati + 6 Ocak'ın 3 saati
    d = noaa.gunluk(tam + _saat(4, range(21, 24)), [])
    assert d["2020-01-05"]["saatlik_gozlem"] == 24 and d["2020-01-05"]["tmax_c"] == 12.3 and d["2020-01-05"]["tmin_c"] == 10.0
    eksik = noaa.gunluk(_saat(7, range(0, 15)), [])  # 15 gözlem: boş
    assert eksik["2020-01-07"]["tmax_c"] == "" and eksik["2020-01-07"]["saatlik_gozlem"] == 15
    dilim = noaa.gunluk(_saat(8, range(3, 21)), [])  # 18 gözlem ama yerel 00–05 dilimi yok
    assert dilim["2020-01-08"]["tmean_c"] == ""
    y = noaa.gunluk([], [(datetime(2020, 1, 9, 6, tzinfo=timezone.utc), 4.4)])
    assert y["2020-01-09"]["yagis_24s_06utc_mm"] == 4.4 and y["2020-01-09"]["tmax_c"] == ""


def test_isle_and_compare(tmp_path):
    ham = tmp_path / "ham"
    ham.mkdir()
    alan = ["STATION", "DATE", "SOURCE", "LATITUDE", "LONGITUDE", "ELEVATION", "NAME", "REPORT_TYPE", "TMP", "AA1", "AA2", "AA3", "AA4"]
    with open(ham / "Adana_17352_2020.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(alan)
        for h in range(24):
            w.writerow(["17352099999", f"2020-03-01T{h:02d}:00:00", "4", "36.98", "35.28", "19.8", "ADANA, TU", "FM-15",
                        f"+{100 + h:04d},1", "24,0050,3,1" if h == 6 else "", "", "", ""])
    out = noaa.isle(ham, tmp_path / "g.csv.gz", tmp_path / "m.json")
    assert out == {"satir": 2, "dosya": 1}
    m = json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))
    assert m["dosyalar"][0]["istasyon_no"] == "17352" and "MGM'den bağımsız kaynak değildir" in m["koken"]
    ag = tmp_path / "a.csv.gz"
    import gzip
    with gzip.open(ag, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["il", "plaka", "tarih", "tmax_c", "tmin_c", "tmean_c", "yagis_mm"])
        w.writerow(["Adana", "1", "2020-03-01", "13.0", "9.0", "11.0", "5.0"])
    r = noaa.karsilastir(tmp_path / "g.csv.gz", ag)
    assert r["Adana"]["ortak_gun"] == 1 and r["Adana"]["tmax_c"] == {"n": 1}


def test_repository_station_data():
    """Depodaki veri: Adana ve Mersin 2015–2024; karşılaştırma belgesindeki sayılar."""
    import gzip
    with gzip.open(noaa.GUNLUK, "rt", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 7285 and {r["il"] for r in rows} == {"Adana", "Mersin"}
    assert {r["kaynak_turu"] for r in rows} == {"istasyon_olcumu"}
    r = noaa.karsilastir()
    assert r["Mersin"]["tmean_c"]["yanlilik"] == -10.85 and r["Adana"]["tmean_c"]["yanlilik"] == -1.15
    assert r["Adana"]["aylik_yagis"]["tam_ay"] == 0
    m = json.loads(noaa.MANIFEST.read_text(encoding="utf-8"))
    assert len(m["dosyalar"]) == 20 and m["gunluk_sha256"] == noaa.sha256_file(noaa.GUNLUK)


SINIR = {"features": [
    {"properties": {"shapeISO": "TR-01"}, "geometry": {"type": "Polygon", "coordinates": [[[35, 37], [36, 37], [36, 38], [35, 38], [35, 37]],
                                                                                        [[35.4, 37.4], [35.6, 37.4], [35.6, 37.6], [35.4, 37.6], [35.4, 37.4]]]}},
    {"properties": {"shapeISO": "TR-33"}, "geometry": {"type": "MultiPolygon", "coordinates": [[[[34, 36.5], [35, 36.5], [35, 37], [34, 37], [34, 36.5]]]]}},
]}


def test_point_in_province_and_coastal_fallback():
    assert noaa.il_bul(35.2, 37.2, SINIR) == 1
    assert noaa.il_bul(35.5, 37.5, SINIR) is None  # delik
    assert noaa.il_bul(34.5, 36.8, SINIR) == 33
    plaka, km = noaa.en_yakin_il(34.5, 36.49, SINIR)  # kıyıdan ~1 km açıkta
    assert plaka == 33 and km < 10
    assert noaa.en_yakin_il(30.0, 30.0, SINIR) == (None, 10.0)


def test_ghcn_isle_quality_and_period(tmp_path):
    d = tmp_path / "g"
    (d / "istasyon").mkdir(parents=True)
    (d / "ghcnd-stations.txt").write_text(
        "TUM00017340  36.8000   34.6330    3.0    MERSIN                                  17340\n", encoding="utf-8")
    with open(d / "istasyon" / "TUM00017340.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ID", "DATE", "ELEMENT", "DATA_VALUE", "M_FLAG", "Q_FLAG", "S_FLAG", "OBS_TIME"])
        w.writerow(["TUM00017340", "20150101", "TMAX", "165", "", "", "S", ""])
        w.writerow(["TUM00017340", "20150101", "TMIN", "-12", "", "I", "S", ""])  # kalite bayraklı: alınmaz
        w.writerow(["TUM00017340", "20150101", "PRCP", "0", "", "", "S", ""])
        w.writerow(["TUM00017340", "20140101", "TMAX", "100", "", "", "S", ""])  # dönem dışı
        w.writerow(["TUM00017340", "20150101", "SNWD", "5", "", "", "S", ""])  # alınmayan öğe
    out = noaa.ghcn_isle(d, tmp_path / "s.json" if False else _sinir(tmp_path), tmp_path / "g.csv.gz", tmp_path / "i.csv", tmp_path / "m.json")
    assert out["satir"] == 1 and out["ayiklanan"] == {"I": 1}
    import gzip
    with gzip.open(tmp_path / "g.csv.gz", "rt", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    assert r == [{"istasyon": "TUM00017340", "il": "Mersin", "tarih": "2015-01-01", "tmax_c": "16.5", "tmin_c": "", "tavg_c": "", "yagis_mm": "0.0"}]


def _sinir(tmp_path):
    p = tmp_path / "sinir.geojson"
    p.write_text(json.dumps(SINIR), encoding="utf-8")
    return p


def test_repository_ghcn_data():
    with open(noaa.GHCN_ISTASYON, encoding="utf-8") as f:
        st = list(csv.DictReader(f))
    assert len(st) == 59 and all(s["il"] for s in st)
    assert {s["il"] for s in st if int(s["tmax_gun"])} and len({s["il"] for s in st if int(s["tmax_gun"])}) == 54
    m = json.loads(noaa.GHCN_MANIFEST.read_text(encoding="utf-8"))
    assert m["satir"] == 212101 and m["gunluk_sha256"] == noaa.sha256_file(noaa.GHCN_GUNLUK)
    r = noaa.ghcn_karsilastir()
    assert r["TUM00017340"]["tmin_c"]["yanlilik"] == -12.33 and r["TUM00017130"]["tmax_c"]["yanlilik"] == -1.84
