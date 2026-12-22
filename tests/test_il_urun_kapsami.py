"""81 il × ürün üretim kapsamı (yalnız TÜİK) ve depo sınırı: borsa ve hal fiyatı AgroEngine'de tutulmaz."""
import csv
import importlib.util
import json
import re
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
PAZAR = KOK / "datasets" / "pazar"
MATRIS = list(csv.DictReader(open(PAZAR / "il_urun_uretim_matrisi.csv", encoding="utf-8")))
RAPOR = json.loads((PAZAR / "il_urun_kapsami.json").read_text(encoding="utf-8"))


def _betik():
    spec = importlib.util.spec_from_file_location("il_urun_kapsami", KOK / "scripts" / "il_urun_kapsami.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_matris_81_il_ve_uretim_durumu_tutarli():
    assert len({r["il"] for r in MATRIS}) == 81
    assert len({(r["il"], r["urun_anahtari"]) for r in MATRIS}) == len(MATRIS)
    for r in MATRIS:
        if r["uretim_durumu"] == "uretim_var":
            assert float(r["tuik_uretim_ton"]) > 0
        if r["uretim_durumu"] == "tuik_sifir_uretim":
            assert float(r["tuik_uretim_ton"]) == 0
        assert "e+" not in r["tuik_uretim_ton"] + r["ekilen_alan_da"]


def test_dosyalar_tuik_verisinden_yeniden_uretilir(tmp_path):
    _betik().main(["--cikti", str(tmp_path)])
    for ad in ("il_urun_uretim_matrisi.csv", "il_urun_kapsami.json"):
        assert (tmp_path / ad).read_bytes() == (PAZAR / ad).read_bytes(), ad


def test_kaydi_olmayan_il_urun_sifir_yazilmaz():
    m = _betik()
    r = m.matris("2025", {("A", "wheat"): {"uretim_ton": 5.0}, ("B", "wheat"): {"ekilen_alan_da": 2.5}, ("C", "wheat"): {}})
    assert [(x["il"], x["tuik_uretim_ton"], x["uretim_durumu"]) for x in r] == [
        ("A", "5", "uretim_var"), ("B", "", "tuik_tablosunda_yok")]  # C: hiçbir göstergesi yok, satır yok


def test_tuik_kod_karsilastirmasi_ve_eksik_hayvan_sayisi():
    t = RAPOR["tuik_kod_karsilastirma"]
    assert (t["paket_kod"], t["ortak"], len(t["yalniz_pakette"])) == (99, 96, 3)
    assert RAPOR["hayvansal"]["eksik"] == "hay-11"


def test_agrovoc_belirsiz_adlar_dislanir():
    # Yalnız AGROVOC'tan gelen adlar denetlenir; elle yazılmış adlar (match.PRODUCTS) editör listesidir.
    # Aday kavramlar dosyaya girerse dışlama listesi hazır olmalı; elle yazılmış adlar (match.PRODUCTS) editör listesidir.
    from app.comparison.match import AGROVOC, AGROVOC_EXCLUDE, normalize
    assert len(AGROVOC) == 23  # maliyet motoru kapsamı: editör kararı olmadan genişletilmez
    assert {normalize(x) for x in ("thé", "Té", "Tè", "chá", "Tee", "tea", "Ceci", "Linse", "lentille", "damasco")} <= AGROVOC_EXCLUDE
    assert len(RAPOR["agrovoc_aday_kavramlar"]["kavramlar"]) == 9


# --- Depo sınırı (AGENTS.md madde 13; editör kararı, 22 Aralık 2026) -----------------------------------------------------
BULTEN = re.compile(r"adanatb\.org\.tr/(category/)?bultenler|gtb\.org\.tr/(gunluk-bulten|salon-satis)|bulten\.polatliborsa|"
                    r"mersintb\.org\.tr/(SecilenTarih|bulten)|step borsa\b", re.I)


def test_borsa_ve_hal_fiyati_toplayan_kod_ve_veri_yok():
    """Borsa bülteni okuyan kod ya da borsa/hal fiyat dosyası bu depoya geri gelmez; yeri Çukurova Defteri deposudur."""
    kod = [p for d in ("app", "scripts") for p in (KOK / d).rglob("*") if p.suffix in (".py", ".sh")]
    assert len(kod) > 100
    assert [str(p.relative_to(KOK)) for p in kod if BULTEN.search(p.read_text(encoding="utf-8", errors="replace"))] == []
    assert sorted(p.name for p in PAZAR.iterdir()) == [
        "il_urun_kapsami.json", "il_urun_uretim_matrisi.csv", "tuik_uretici_fiyat_aylik.csv", "tuik_uretici_fiyat_manifest.json"]


def test_borsa_kaydi_etkin_hafizada_kalmaz(tmp_path):
    """Arşivdeki eski borsa kaydı silinmez ama editör kararıyla geri çekilir: araştırma onu görmez."""
    from app import knowledge
    cekilen = [key for (kind, key) in knowledge.geri_cekilenler() if kind == "market_price"]
    assert len(cekilen) == 46
    db = tmp_path / "k.duckdb"
    p = {"product": "wheat", "market": "Örnek", "date": "2026-12-09", "unit": "TL/kg", "price_class": "salon_satis", "trade_status": "islem_var"}
    knowledge.store(db, [knowledge.entry("market_price", cekilen[0], p, ["https://ornek.org/b"], origin="curated")], "2026-12-11")
    assert len(knowledge.latest(db, ["market_price"])) == 1
    knowledge.store(db, knowledge.from_withdrawals(db), "2026-12-22")
    assert knowledge.latest(db, ["market_price"]) == []
    assert len(knowledge.latest(db, ["market_price"], include_withdrawn=True)) == 1  # sürümü tabloda durur
