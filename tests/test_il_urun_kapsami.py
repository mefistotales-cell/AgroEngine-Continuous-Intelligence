"""il-urun-kapsami: borsa fiyatları, hal kapsamı, 81 il matrisi ve hazine bağlantısı (ağsız)."""
import csv
import importlib.util
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
PAZAR = KOK / "datasets" / "pazar"
FIYAT = list(csv.DictReader(open(PAZAR / "borsa_fiyatlari.csv", encoding="utf-8")))
HAL = list(csv.DictReader(open(PAZAR / "hal_urun_kapsami.csv", encoding="utf-8")))
MATRIS = list(csv.DictReader(open(PAZAR / "il_urun_pazar_matrisi.csv", encoding="utf-8")))
RAPOR = json.loads((PAZAR / "il_urun_kapsami.json").read_text(encoding="utf-8"))


def _betik():
    spec = importlib.util.spec_from_file_location("il_urun_kapsami", KOK / "scripts" / "il_urun_kapsami.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_kayit_kimligi_tekil_ve_kaynak_https():
    ids = [r["kayit_id"] for r in FIYAT]
    assert len(ids) == len(set(ids)) and FIYAT
    assert all(r["kaynak_url"].startswith("https://") and len(r["kaynak_sha256"]) == 64 for r in FIYAT)


def test_islem_yok_sifir_fiyat_degil():
    for r in FIYAT:
        if r["islem_durumu"] == "islem_yok":
            assert r["en_az"] == r["en_cok"] == r["ortalama"] == ""
        else:
            assert float(r["en_az"]) > 0 and float(r["en_cok"]) >= float(r["en_az"])
    assert any(r["islem_durumu"] == "islem_yok" for r in FIYAT)


def test_birim_kaynakta_yazmiyorsa_kanit_gerekli_ve_adet_bag_yok():
    for r in FIYAT:
        if "kanit_gerekli" in (r["para_birimi"], r["miktar_birimi"]):
            assert r["birim"] == "kanit_gerekli"
        else:
            assert r["birim"] == f'{r["para_birimi"]}/{r["miktar_birimi"]}'
        assert not any(u in r["miktar_birimi"] for u in ("adet", "bağ"))


def test_fiyat_siniflari_ayri_ve_yan_urun_bugday_sayilmaz():
    m = _betik()
    assert m.sinif("Buğday kepeği") == ("", "yan_urun")
    assert m.sinif("Buğday aşur.paketli") == ("", "islenmis")
    assert m.sinif("Çiğit (Roll.Mak.Top %5 Emp.)") == ("", "yan_urun")
    assert m.sinif("STANDART DIŞI MISIR") == ("maize", "tahil")
    assert m.sinif("Roll. Çuk. Std. 1B (51-52R)") == ("cotton", "lif")
    assert {r["fiyat_sinifi"] for r in FIYAT} >= {"salon_satis", "tmo_alim", "sozlesmeli_geri_alim"}


def test_hal_olcu_birimi_addan_ve_fiyat_alinmaz():
    assert {r["olcu_birimi"] for r in HAL} == {"kg", "adet", "bağ"}
    for r in HAL:
        ad = r["urun_bultendeki"].lower()
        if "(adet)" in ad:
            assert r["olcu_birimi"] == "adet"
        if "(bağ)" in ad:
            assert r["olcu_birimi"] == "bağ"
        assert r["fiyat"] == "alinmadi"
        assert not (r["urun_bultendeki"].startswith("Mısır") and r["urun_anahtari"] == "maize")


def test_matris_81_il_ve_uretim_durumu_tutarli():
    assert len({r["il"] for r in MATRIS}) == 81
    for r in MATRIS:
        if r["uretim_durumu"] == "uretim_var":
            assert float(r["tuik_uretim_ton"]) > 0
        if r["uretim_durumu"] == "tuik_sifir_uretim":
            assert float(r["tuik_uretim_ton"]) == 0
        assert "e+" not in r["tuik_uretim_ton"] + r["ekilen_alan_da"]


def test_tuik_kod_karsilastirmasi_ve_cukurova_defteri_ayri():
    t = RAPOR["tuik_kod_karsilastirma"]
    assert (t["paket_kod"], t["ortak"], len(t["yalniz_pakette"])) == (99, 96, 3)
    assert "AgroEngine veri kapsamı değildir" in RAPOR["cukurova_defteri_icerik_kapsami"]["not"]
    assert RAPOR["hayvansal"]["eksik"] == "hay-11"
    assert set(RAPOR["borsa_paket_ozet"]) <= {"ayni", "farkli", "dogrulanamadi", "hazinede_var"}


def test_hazineye_mukerrersiz_girer(tmp_path):
    from app import knowledge
    e = knowledge.from_market()
    assert len(e) == len(FIYAT) and {x["kind"] for x in e} == {"market_price"}
    db = tmp_path / "k.duckdb"
    knowledge.store(db, e, "2026-12-10")
    knowledge.store(db, knowledge.from_market(), "2026-12-11")
    import duckdb
    n = duckdb.connect(str(db)).execute("SELECT count(*) FROM knowledge_entries WHERE kind='market_price'").fetchone()[0]
    assert n == len(FIYAT)


def test_bozuk_satir_hazineye_girmez(tmp_path):
    from app import knowledge
    p = tmp_path / "f.csv"
    satir = dict(FIYAT[0])
    sifir = dict(satir, kayit_id="x1", islem_durumu="islem_var", en_az="0", en_cok="0")
    yok_fiyatli = dict(satir, kayit_id="x2", islem_durumu="islem_yok", en_az="5", en_cok="5")
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(satir))
        w.writeheader()
        w.writerows([sifir, yok_fiyatli])
    assert knowledge.from_market(p) == []


def test_agrovoc_belirsiz_adlar_dislanir():
    # Yalnız AGROVOC'tan gelen adlar denetlenir; elle yazılmış adlar (match.PRODUCTS) editör listesidir.
    # Aday kavramlar dosyaya girerse dışlama listesi hazır olmalı; elle yazılmış adlar (match.PRODUCTS) editör listesidir.
    from app.comparison.match import AGROVOC, AGROVOC_EXCLUDE, normalize
    assert len(AGROVOC) == 23  # maliyet motoru kapsamı: editör kararı olmadan genişletilmez
    assert {normalize(x) for x in ("thé", "Té", "Tè", "chá", "Tee", "tea", "Ceci", "Linse", "lentille", "damasco")} <= AGROVOC_EXCLUDE
    assert len(RAPOR["agrovoc_aday_kavramlar"]["kavramlar"]) == 9
