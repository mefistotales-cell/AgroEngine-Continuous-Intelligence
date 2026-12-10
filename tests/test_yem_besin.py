import csv

from app import yem_besin


def _f(s):
    return float(s) if s not in ("", None) else None


def test_besin_degerleri_kaynakli_ve_tutarli():
    rows = yem_besin.besin_degerleri()
    assert len(rows) == 381
    assert len({r["kayit_id"] for r in rows}) == 381
    for r in rows:
        assert r["temel"] in yem_besin.TEMELLER
        assert r["olcum_turu"] in ("olcum", "hesap")
        assert r["doi"].startswith("10.") and r["url"].startswith("https://") and r["sayfa_tablo"]
        o, lo, hi = _f(r["ortalama"]), _f(r["min"]), _f(r["maks"])
        assert o is not None
        if lo is not None:
            assert lo <= o <= hi, r["kayit_id"]
    # Kaynak tablosuyla karşılaştırılan satırlar (Sırakaya ve Küçük 2019 Tablo 1; Şengül ve Ak 2025 Tablo 1)
    arpa = yem_besin._bul(rows, yem_besin.S1, "Arpa", "KM")
    assert (arpa["ortalama"], arpa["std"], arpa["min"], arpa["maks"], arpa["n"]) == ("90.33", "1.79", "86.81", "94.01", "23")
    assert yem_besin._bul(rows, yem_besin.S2, "Yonca", "ME")["ortalama"] == "2249"


def test_maliyet_tablosu_guncel_ve_temel_kurali():
    with open(yem_besin.MALIYET, encoding="utf-8", newline="") as f:
        dosya = list(csv.DictReader(f))
    assert [{k: str(v) for k, v in s.items()} for s in yem_besin.senaryolar()] == dosya
    for s in dosya:
        if s["senaryo"].startswith("Mısır silajı") or s["senaryo"].endswith("kaynak 1 KM"):
            assert s["tl_kg_hp"] == "kanit_gerekli" and s["tl_mj_me"] == "kanit_gerekli"
    sut = next(s for s in dosya if s["senaryo"] == "Süt yemi")
    assert sut["tl_kg_km"] == "kanit_gerekli" and sut["besin_kayit_idleri"] == ""
    y2 = next(s for s in dosya if "kaynak 2" in s["senaryo"])
    assert (y2["tl_mj_me"], y2["tl_kg_hp"]) == ("1.51", "75.62")
