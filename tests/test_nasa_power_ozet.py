"""NASA POWER nokta × ay özeti: eksik günlü değişken boş, don günü T2M_MIN < 0, THI günlük ortalama, mükerrer gün durur."""
import csv
import gzip
import io

import pytest

oz = pytest.importorskip("scripts.nasa_power_ozet")
BAS = "nokta_turu,nokta_id,ad,il,enlem,boylam,power_rakim_m,tarih,T2M,T2M_MAX,T2M_MIN,T2MDEW,RH2M,WS2M,ALLSKY_SFC_SW_DWN,PRECTOTCORR,PS"


def _dosya(tmp_path, satirlar):
    p = tmp_path / "g.csv.gz"
    with gzip.open(p, "wt", encoding="utf-8") as f:
        f.write(BAS + "\n" + "\n".join(satirlar) + "\n")
    return p


def test_month_summary_rules(tmp_path):
    n = "noaa_istasyon,X1,ADANA,Adana,37.0,35.4,80.9"
    p = _dosya(tmp_path, [
        f"{n},2025-01-01,5.0,10.0,-1.0,0.0,80.0,1.0,,2.0,101",
        f"{n},2025-01-02,7.0,12.0,0.5,1.0,60.0,2.0,9.0,0.0,101",
        f"{n},2025-02-01,9.0,14.0,2.0,1.0,70.0,1.0,10.0,1.5,101",
    ])
    s = oz.ozetle(p)
    oca, sub = s
    assert (oca["yil"], oca["ay"], oca["gun"], oca["don_gunu"], oca["t2m_min_en_dusuk"]) == (2025, 1, 2, 1, -1.0)
    assert oca["isinim_mj_ort"] == "" and sub["isinim_mj_ort"] == 10.0  # bir gün eksik → ay boş, tahmin yok
    assert oca["yagis_mm_top"] == 2.0 and oca["t2m_ort"] == 6.0
    from app.iklim_thi import thi
    assert oca["thi_gunluk_ort_max"] == round(max(thi(5.0, 80.0), thi(7.0, 60.0)), 2)
    assert {r["kaynak_turu"] for r in s} == {"model_yeniden_analiz_turevi"}
    kunye = oz.kunye_olustur(s, p, {"dosya": "g.csv.gz"})
    assert kunye["publish_enabled"] is False and kunye["nokta"] == 1 and kunye["satir"] == 2
    with pytest.raises(SystemExit, match="SHA-256"):
        oz.kunye_olustur(s, p, {"sha256": "0" * 64})
    out = tmp_path / "o.csv.gz"
    oz.yaz(s, kunye, out)
    b1 = out.read_bytes()
    oz.yaz(s, kunye, out)
    assert out.read_bytes() == b1  # belirlenimci
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(b1).decode("utf-8"))))
    assert rows[0]["isinim_mj_ort"] == "" and rows[0]["don_gunu"] == "1"


def test_duplicate_day_stops(tmp_path):
    n = "noaa_istasyon,X1,ADANA,Adana,37.0,35.4,80.9"
    p = _dosya(tmp_path, [f"{n},2025-01-01,5,10,-1,0,80,1,1,2,101", f"{n},2025-01-01,5,10,-1,0,80,1,1,2,101"])
    with pytest.raises(SystemExit, match="mükerrer"):
        oz.ozetle(p)


def test_committed_summary_is_complete():
    from pathlib import Path
    import json
    root = Path(__file__).resolve().parents[1]
    yol = root / "datasets" / "iklim" / "nasa_power_nokta_aylik.csv.gz"
    k = json.loads((yol.with_name("nasa_power_nokta_aylik_manifest.json")).read_text(encoding="utf-8"))
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(yol.read_bytes()).decode("utf-8"))))
    assert len(rows) == k["satir"] and len({r["nokta_id"] for r in rows}) == k["nokta"]
    assert len({(r["nokta_id"], r["yil"], r["ay"]) for r in rows}) == len(rows)
    assert k["publish_enabled"] is False and k["kaynak_turu"] == "model_yeniden_analiz_turevi"
