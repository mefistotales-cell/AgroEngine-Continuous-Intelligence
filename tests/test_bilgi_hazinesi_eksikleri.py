"""Merkezi eksik envanteri: tekil kimlik, geçerli bağlar, sonuçsuz saha talepleri, tekrar yok."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "config" / "bilgi_hazinesi_eksikleri.json").read_text(encoding="utf-8"))
EKSIKLER = [e for h in DATA["hazineler"] for e in h["eksikler"]]


def test_yayin_kapali():
    assert DATA["publish_enabled"] is False


def test_eksik_kimlikleri_tekil():
    ids = [e["id"] for e in EKSIKLER]
    assert len(ids) == len(set(ids))


def test_hazine_kimlikleri_tekil_ve_oncelik_sirasinda():
    ids = [h["id"] for h in DATA["hazineler"]]
    assert len(ids) == len(set(ids))
    sirali = [x for v in DATA["oncelik_sirasi"].values() for x in v]
    assert sorted(ids) == sorted(sirali)
    for h in DATA["hazineler"]:
        assert h["id"] in DATA["oncelik_sirasi"][h["oncelik"]]


def test_p0_ekonomi():
    assert DATA["oncelik_sirasi"]["P0"] == ["ekonomi"]


def test_saha_talepleri_sonuc_uretmez_ve_bagli_eksik_var():
    ids = {e["id"] for e in EKSIKLER}
    for s in DATA["saha_kanit_talepleri"]:
        assert s["sonuc"] is None and s["gerceklesen_deneme"] is None
        assert set(s["bagli_eksik"]) <= ids, s["id"]


def test_mevcut_yolu_depoda_var():
    """Mevcut kapsam yolları depoda gerçekten bulunmalı (data dalı ve dal adları hariç)."""
    for h in DATA["hazineler"]:
        for m in h["mevcut"]:
            for parca in m["yer"].split(","):
                yol = parca.strip().split(" ")[0]
                if not yol or "/" not in yol or yol.startswith(("archive/", "ai/")):
                    continue
                assert list(ROOT.glob(yol)), (h["id"], yol)


def test_tekrar_yasagi_260_283_atlandi():
    iklim = next(h for h in DATA["hazineler"] if h["id"] == "iklim")
    metin = " ".join(iklim["atlanan_tekrarlar"])
    assert "#260" in metin and "#283" in metin
    assert not any("ERA5-Land saatlik" in e["konu"] or "SPI" in e["konu"] for e in iklim["eksikler"])


def test_veri_standardi_alanlari_tam():
    alanlar = {a["alan"] for a in DATA["veri_standardi"]["alanlar"]}
    for gerekli in ("benzersiz kayıt kimliği", "kaynak URL veya DOI", "lisans ve erişim koşulları",
                    "kanıt düzeyi", "doğrulama durumu", "sürüm ve SHA-256"):
        assert gerekli in alanlar


def test_sonuc_gerceklesen_deneme_olmadan_girilemez():
    """Pilot tasarımı gerçekleşmiş saha denemesi gibi kaydedilemez: sonuç ancak yer, tarih ve kaynaklı deneme kaydıyla."""
    import copy
    jsonschema = __import__("pytest").importorskip("jsonschema")
    schema = json.loads((ROOT / "config" / "schemas" / "bilgi_hazinesi_eksikleri.schema.json").read_text(encoding="utf-8"))
    x = copy.deepcopy(DATA)
    s = x["saha_kanit_talepleri"][0]
    s["durum"], s["sonuc"] = "deneme_tamamlandi", {"verim": "+%20"}
    with __import__("pytest").raises(jsonschema.ValidationError):
        jsonschema.validate(x, schema)
    s["gerceklesen_deneme"] = {"yer": "Adana", "tarih": "2027-09", "kaynak": "https://example.org/rapor"}
    jsonschema.validate(x, schema)
