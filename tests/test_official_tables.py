import json

from app import official_tables as ot

# TÜİK TD 6.1_2 biçimi (veri portalından indirilen gerçek tablonun yapısı, kısaltılmış)
TAHIL = [["Tahıllar ve diğer bitkisel ürünlerin alan ve üretim miktarları (Seçilmiş ürünlerde), 2001-2025", "", "", ""],
         ["Area and production of cereals", "", "", ""],
         ["Yıl", "Buğday", "Mısır  ", ""], ["Year", "Wheat", "Maize  ", ""],
         ["Ekilen alan  (Dekar)                ", "", "", ""], ["Sown area (Decare)", "", "", ""],
         [2023.0, 68326019.0, 7000000.0, ""],
         ["Üretim (Ton)                     ", "", "", ""], ["Production (Tonnes)", "", "", ""],
         [2023.0, 22000000.0, 9000000.0, " "], [2025.0, 17950000.0, 8500000.0, "(r)"],
         ["Kaynak: Tarım ve Orman Bakanlığı", "", "", ""]]
MEYVE = [["Meyveler, içecek ve baharat bitkilerin üretim miktarları (Seçilmiş ürünlerde), 2001-2025", "", ""],
         ["Production of fruits", "", ""], ["", "", "(Ton - Tonnes)"],
         ["Yıl", "Portakal", "Fındık", ""], ["Year", "Oranges", "Hazelnuts", ""],
         [2024.0, 1610000.0, 717000.0, ""], [2025.0, 1328304.0, 441000.0, "*"],
         ["Kaynak: Tarım ve Orman Bakanlığı", "", "", ""], ["* Bilgi geçicidir.", "", "", ""]]


def test_sections_units_and_location():
    obs, prov, info = ot.parse("TD 6.1_2", TAHIL, "t.xls", "a" * 64)
    got = {(o["metric"], o["subject"], o["period"], o["unit"], o["value"]) for o in obs}
    assert got == {("sown_area", "wheat", "2023", "da", "68326019"), ("sown_area", "maize", "2023", "da", "7000000"),
                   ("crop_production", "wheat", "2023", "t", "22000000"), ("crop_production", "maize", "2023", "t", "9000000"),
                   ("crop_production", "wheat", "2025", "t", "17950000"), ("crop_production", "maize", "2025", "t", "8500000")}
    assert prov == [] and info["source_note"] == "Kaynak: Tarım ve Orman Bakanlığı"
    w = next(o for o in obs if o["metric"] == "crop_production" and o["period"] == "2023" and o["subject"] == "wheat")
    assert "satır 10 '2023', sütun 'Buğday'" in w["source_record"] and "Tarım ve Orman Bakanlığı" in w["method"]
    from app import policy
    catalog = {r["id"] for r in json.loads((ot.OUT.parent / "indicators.json").read_text())["indicators"]}
    assert all(policy.observation(o) and o["metric"] in catalog for o in obs)  # gösterge kataloğuna uygun


def test_provisional_rows_kept_out_of_comparison():
    obs, prov, _ = ot.parse("TD 6.1_4", MEYVE, "m.xls", "b" * 64)
    assert {o["period"] for o in obs} == {"2024"} and {p["period"] for p in prov} == {"2025"}
    assert {o["subject"] for o in obs} == {"citrus", "hazelnut"}


def test_import_change_detection(tmp_path, monkeypatch):
    monkeypatch.setattr(ot, "OUT", tmp_path / "official.json")
    f = tmp_path / "t.xls"
    f.write_bytes(b"v1")
    monkeypatch.setattr(ot, "rows_of", lambda p: ("TD 6.1_2", TAHIL))
    assert ot.import_files([f])[0]["status"] == "yeni"
    assert ot.import_files([f])[0]["status"] == "değişmedi"
    f.write_bytes(b"v2")  # aynı tablonun yeni sürümü: eskisinin gözlemleri yenileriyle değişir
    assert ot.import_files([f])[0]["status"] == "değişti"
    data = json.loads((tmp_path / "official.json").read_text())
    assert len(data["files"]) == 1 and len(data["observations"]) == 6


def test_committed_tables_valid_and_match_fao_shape():
    data = ot.load()
    assert {f["sheet"] for f in data["files"]} == {"TD 6.1_2", "TD 6.1_3", "TD 6.1_4"}
    wheat = [o for o in data["observations"] if o["metric"] == "crop_production" and o["subject"] == "wheat" and o["period"] == "2023"]
    assert len(wheat) == 1 and wheat[0]["value"] == "22000000" and wheat[0]["source"].startswith("https://veriportali.tuik.gov.tr/")


def test_real_xls_import_end_to_end(tmp_path, monkeypatch):
    """Gerçek .xls (BIFF8) dosyası xlrd ile okunur; değerler sentetiktir (TÜİK verisi değil)."""
    from pathlib import Path
    monkeypatch.setattr(ot, "OUT", tmp_path / "official.json")
    f = Path(__file__).parent / "fixtures/official/td_6_1_2_sentetik.xls"
    rep = ot.import_files([f])
    assert rep == [{"file": f.name, "status": "yeni", "observations": 8, "provisional": 2}]
    data = json.loads((tmp_path / "official.json").read_text())
    got = {(o["metric"], o["subject"], o["period"], o["value"]) for o in data["observations"]}
    assert ("crop_production", "wheat", "2023", "3100000") in got and ("sown_area", "maize", "2022", "200000") in got
    assert data["files"][0]["provisional"] == [{"metric": "crop_production", "subject": "wheat", "period": "2024", "value": "2900000"},
                                               {"metric": "crop_production", "subject": "maize", "period": "2024", "value": "1850000"}]
    assert ot.import_files([f])[0]["status"] == "değişmedi"
