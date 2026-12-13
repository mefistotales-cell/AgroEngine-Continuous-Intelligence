"""Staging tabloları: DDL, satır kuralları ve boş başlama."""
import pytest

from app import staging

T = staging.tablolar()


def test_uc_tablo_bos_ve_tanimli():
    assert set(T) == {"staging_tamsis_81il_maliyet", "staging_dsi_2025_istatistik", "staging_yem_mineral_60_parametre"}
    for t in T.values():
        assert t["durum"] == "veri_yok"
        adlar = [s["ad"] for s in t["sutunlar"]]
        assert len(adlar) == len(set(adlar)) and set(t["anahtar"]) <= set(adlar)
        assert staging.ddl(t).startswith(f"CREATE TABLE IF NOT EXISTS {t['ad']} (")


def _tamsis(**k):
    r = {"yil": 2025, "il_kodu": 1, "il_adi": "Adana", "urun_adi": "Pamuk", "uretim_sekli": "sulu",
         "verim_kg_da": 500.0, "degisen_masraf_tl_da": 30000.0, "sabit_masraf_tl_da": 10000.0,
         "toplam_masraf_tl_da": 40000.0, "birim_maliyet_tl_kg": 80.0, "kaynak": "https://ornek/tamsis.xlsx"}
    r.update(k)
    return r


def test_tamsis_kurallari():
    t = T["staging_tamsis_81il_maliyet"]
    assert staging.denetle(t, [_tamsis()]) == []
    nedenler = lambda r: [n for _, n in staging.denetle(t, [r])]  # noqa: E731
    assert "değişen + sabit masraf toplamı tutmuyor" in nedenler(_tamsis(toplam_masraf_tl_da=45000.0))
    assert "birim maliyet ≠ toplam masraf / verim" in nedenler(_tamsis(birim_maliyet_tl_kg=70.0))
    assert "il_kodu 1–81 dışında" in nedenler(_tamsis(il_kodu=82))
    assert any("zorunlu boş" in n for n in nedenler(_tamsis(kaynak="")))
    assert any("bilinmeyen sütun" in n for n in nedenler(_tamsis(ttl="63d")))
    assert any("yinelenen anahtar" in n for _, n in staging.denetle(t, [_tamsis(), _tamsis()]))


def test_yem_min_ort_max():
    t = T["staging_yem_mineral_60_parametre"]
    r = {"yem_kodu": "Y1", "yem_adi_tr": "Arpa", "parametre_kodu": "CP", "parametre_adi": "Ham protein",
         "baz_tipi": "KM", "ortalama": 12.0, "min_deger": 13.0, "max_deger": 14.0, "birim": "%", "kaynak": "x"}
    assert [n for _, n in staging.denetle(t, [r])] == ["min ≤ ortalama ≤ max değil"]


def test_duckdb_yukleme_hepsi_ya_da_hicbiri():
    duckdb = pytest.importorskip("duckdb")
    con = duckdb.connect()
    staging.olustur(con)
    assert con.execute("select count(*) from staging_tamsis_81il_maliyet").fetchone()[0] == 0
    with pytest.raises(ValueError):
        staging.yukle(con, "staging_tamsis_81il_maliyet", [_tamsis(), _tamsis(il_kodu=99, urun_adi="Mısır")])
    assert con.execute("select count(*) from staging_tamsis_81il_maliyet").fetchone()[0] == 0
    assert staging.yukle(con, "staging_tamsis_81il_maliyet", [_tamsis()]) == 1
