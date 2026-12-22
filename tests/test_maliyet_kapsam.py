import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import maliyet_kapsam as mk  # noqa: E402
from app import agroengine_hesap as ah  # noqa: E402

CSV = ROOT / "datasets" / "maliyet" / "il_urun_maliyet_kapsami.csv"
OZET = ROOT / "datasets" / "maliyet" / "il_urun_maliyet_ozeti.json"


def rows():
    return list(csv.DictReader(open(CSV, encoding="utf-8")))


def test_reason_classes_follow_engine_wording():
    assert mk.neden(["kullanım miktarı kaynağı yok (X, y)"]) == "miktar_yok"
    assert mk.neden(["a ve 3 fiyat daha: dönem uyuşmuyor (miktar 2013, fiyat 2019-2025)"]) == "donem_farki"
    assert mk.neden(["işçilik:saat: bölge uyumsuz (X için fiyat yok; …)"]) == "bolge_fiyati_yok"
    assert mk.neden(["ilaç:kg: kaynaklı fiyat yok"]) == "fiyat_yok"
    assert mk.neden(["başka bir şey"]) == "diger"


def test_production_status_never_invents_zero(tmp_path):
    p = tmp_path / "p.csv"
    p.write_text("il,urun_anahtari,tuik_yil,tuik_uretim_ton,uretim_durumu\nA,wheat,2025,10,uretim_var\nA,orange,2025,5,uretim_var\n"
                 "B,orange,2025,0,tuik_sifir_uretim\n", encoding="utf-8")
    pz = mk.uretim_matrisi(p)
    assert mk.uretim(pz, "A", "wheat") == ("uretim_var", "2025", "10")
    assert mk.uretim(pz, "A", "maize") == ("tuik_kaydi_yok", "", "")  # kayıt yok ≠ sıfır üretim
    assert mk.uretim(pz, "A", "citrus")[0].startswith("uretim_var (alt ürün: orange")
    assert mk.uretim(pz, "B", "citrus")[0] == "tuik_sifir_uretim"
    assert mk.uretim(pz, "A", "cattle")[0] == "hayvansal_medas_bitkisel_degil"


def test_matrix_is_81_provinces_and_every_cell_classified():
    r = rows()
    assert len({x["il"] for x in r}) == 81 and len(r) == 81 * len({x["urun_anahtari"] for x in r})
    assert {x["kapsam_sinifi"] for x in r} <= {"tam", "kismi", "hesap_yok", "miktar_kaynagi_yok", "uygulanmaz_hayvansal", "katalogda_yok"}
    for x in r:
        if x["kapsam_sinifi"] in ("kismi", "tam", "hesap_yok", "miktar_kaynagi_yok"):
            assert all(x[f"b_{c}"] for c in ah.COMPONENTS)  # boş hücre yok: ya "var" ya neden sınıfı
            assert (x["kismi_alt_tl_da"] != "") == (int(x["hesaplanan_bilesen"]) > 0)
        else:
            assert x["hesaplanan_bilesen"] == "" and x["kismi_alt_tl_da"] == ""


def test_committed_matrix_matches_engine_for_sample_cells():
    """Gerçek veri regresyonu: dosyadaki hücreler motorun bugünkü sonucuyla aynı (betik yeniden çalıştırılmadan değişiklik girerse yakalanır)."""
    by = {(x["il"], x["urun_anahtari"]): x for x in rows()}
    data = ah.load()
    pz = mk.uretim_matrisi()
    names = {}
    for il, key in [("Çanakkale", "rice"), ("Edirne", "wheat"), ("Aydın", "olive"), ("İzmir", "potato"), ("Hatay", "avocado"),
                    ("Adana", "citrus"), ("Mersin", "citrus"), ("Ankara", "wheat")]:
        got = mk.satir(data, il, by[(il, key)]["plaka"], key, True, pz, names)
        want = by[(il, key)]
        for k in ["kapsam_sinifi", "hesaplanan_bilesen", "kismi_alt_tl_da", "kismi_ust_tl_da", "fiyat_yillari"] + [f"b_{c}" for c in ah.COMPONENTS]:
            assert str(got[k]) == want[k], (il, key, k)


def test_summary_is_internal_only_and_consistent():
    s = json.loads(OZET.read_text(encoding="utf-8"))
    assert s["counts_toward_province_coverage"] is False and s["site_visible"] is False and s["il"] == 81
    r = rows()
    assert s["satir"] == len(r) and sum(s["sinif"].values()) == len(r)
    assert s["sinif"].get("tam", 0) == 0  # bugün hiçbir il-ürün çiftinde yedi kalem tam değil
    assert all(len(v) == 64 for v in s["girdiler"].values())
