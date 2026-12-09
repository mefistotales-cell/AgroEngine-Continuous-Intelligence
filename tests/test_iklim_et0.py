import csv
import gzip
import json

from app import iklim_et0 as et0


def _gunluk(path, gunler):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tarih", "il_plaka", "il", "et0_nokta_mm_gun", "nokta_enlem", "nokta_boylam",
                    "et0_il_alan_agirlikli_mm_gun", "il_gecerli_grid_alan_payi"])
        for t, n, a in gunler:
            w.writerow([t, "1", "Adana", n, "37.4", "35.6", a, "1.0"])


def test_monthly_needs_full_month(tmp_path):
    gun = [(f"2015-02-{d:02d}", "1.5", "1.0") for d in range(1, 29)] + [(f"2015-03-{d:02d}", "2", "2") for d in range(1, 30)]
    _gunluk(tmp_path / "g.csv.gz", gun)
    aylik, yillik, den = et0.ozet(tmp_path / "g.csv.gz")
    assert {(r["ay"], r["yontem"], r["deger"]) for r in aylik} == {(2, "tek_hucre", 42.0), (2, "il_ortalamasi", 28.0)}
    assert yillik == [] and den["gun"] == 57
    assert et0.kayit_sayisi(aylik) == 1  # iki yöntem tek kayıt


def test_repository_et0_data():
    with gzip.open(et0.YILLIK, "rt", encoding="utf-8") as f:
        y = list(csv.DictReader(f))
    with gzip.open(et0.AYLIK, "rt", encoding="utf-8") as f:
        a = list(csv.DictReader(f))
    assert len(y) == 2673 and len(a) == 32076 and len({r["il"] for r in y}) == 81
    assert {r["yontem"] for r in y} == {"tek_hucre", "il_ortalamasi", "tarim_agirlikli"}
    v = {(r["il"], r["yil"], r["yontem"]): float(r["deger"]) for r in y}
    assert round(v[("Mersin", "2024", "il_ortalamasi")]) == 1250 and round(v[("Van", "2024", "il_ortalamasi")]) == 1028
    m = json.loads(et0.MANIFEST.read_text(encoding="utf-8"))
    assert m["kayit"] == {"aylik": 10692, "yillik": 891} and m["denetimler"]["gunluk_satir"] == 325458
    assert m["aylik_sha256"] == et0.sha256_file(et0.AYLIK) and len(m["ham_dosyalar"]) == 33
    assert m["tarim_agirlikli"]["agirlik_sha256"] == et0.sha256_file(et0.TARIM_AGIRLIK)


def test_tarim_agirlikli_ucuncu_yontem(tmp_path):
    gun = [(f"2015-02-{d:02d}", "1.5", "1.0") for d in range(1, 29)]
    _gunluk(tmp_path / "g.csv.gz", gun)
    with gzip.open(tmp_path / "t.csv.gz", "wt", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tarih", "plaka", "il", "et0_tarim_agirlikli_mm_gun", "gecerli_tarim_payi", "et0_il_alan_agirlikli_mm_gun"])
        for d in range(1, 29):
            w.writerow([f"2015-02-{d:02d}", "1", "Adana", "2.0", "1.0", "1.0"])
    aylik, _, den = et0.ozet(tmp_path / "g.csv.gz", tmp_path / "t.csv.gz")
    assert {(r["yontem"], r["deger"]) for r in aylik} >= {("tarim_agirlikli", 56.0)}
    assert den["gunluk_satir"] == 28 and den["tarim_gunluk_satir"] == 28
    assert et0.kayit_sayisi(aylik) == 1  # üç yöntem tek kayıt


def test_worldcover_agirliklari_tutarli():
    d = et0.tarim_agirlik_denetle()
    assert d["il"] == 81 and d["azami_fark_km2"] <= 0.1
    assert round(d["tarim_alani_km2"]) == 194529 and round(d["il_alani_km2"]) == 775947
