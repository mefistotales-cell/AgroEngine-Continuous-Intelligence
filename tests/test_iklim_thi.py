import csv
import gzip

from app import iklim_thi


def test_formul():
    # NRC 1971: T=30 °C, RH=50 % → 86 − 0,275·28 = 78,3
    assert round(iklim_thi.thi(30, 50), 2) == 78.3


def test_depo_verisi_yeniden_uretilir():
    s, bos = iklim_thi.uret()
    with gzip.open(iklim_thi.CIKTI, "rt", encoding="utf-8") as f:
        d = list(csv.DictReader(f))
    assert bos == 0 and len(d) == len(s) == 10692
    assert iklim_thi.kayit_sayisi(d) == 10692
    assert [str(r["deger"]) for r in s[:50]] == [r["deger"] for r in d[:50]]
    assert {r["yontem"] for r in d} == {"tek_hucre"}
