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


# xlrd sayısal hücreleri float döndürür (gerçek dosyadaki gibi)
MEDAS = [["", "", "", "Sütunlar", "", ""], ["Satırlar", "", "", "Adana-1", "Hatay-31", "Mersin-33"],
         ["", "", "", "", "", ""], ["", "", "", "", "", ""],
         ["Tahıllar Ve Diğer Bitkisel Ürünler", "Verim ve 01.11.12.00.00. (Mısır) - Kg/Dekar", "2023", 1100.0, "", 950.0],
         ["", "", "2024", 1150.0, 900.0, 0.0],
         ["", "Üretim Miktarı ve 01.11.12.00.01. (Mısır (Slaj)) - Ton", "2024", 5000.0, 1.0, 2.0],
         ["", "Bilinmeyen Ölçü ve 01.11.12.00.00. (Mısır) - Ton", "2024", 7.0, 7.0, 7.0],
         ["", "bozuk etiket", "2024", 9.0, 9.0, 9.0]]


def test_medas_parse_provinces_units_and_exact_products():
    rows = ot.parse_medas(MEDAS, "c" * 64)
    yields = {(r["province"], r["year"], r["value"]) for r in rows if r["metric"] == "crop_yield"}
    assert yields == {("Adana", "2023", "1100"), ("Mersin", "2023", "950"), ("Adana", "2024", "1150"), ("Hatay", "2024", "900"),
                      ("Mersin", "2024", "0")}  # boş hücre alınmaz, sıfır alınır
    assert all(r["product"] == "maize" and r["unit"] == "Kg/Dekar" for r in rows if r["metric"] == "crop_yield")
    silage = [r for r in rows if r["metric"] == "crop_production"]
    assert len(silage) == 3 and all(r["product"] == "" and r["product_name"] == "Mısır (Slaj)" for r in silage)  # silaj mısır değil
    assert {r["province_code"] for r in rows} == {"1", "31", "33"} and len(rows) == 8  # bilinmeyen ölçü ve bozuk etiket yok


def test_medas_import_change_detection_and_deterministic(tmp_path, monkeypatch):
    monkeypatch.setattr(ot, "MEDAS_CSV", tmp_path / "m.csv.gz")
    monkeypatch.setattr(ot, "MEDAS_MANIFEST", tmp_path / "m.json")
    monkeypatch.setattr(ot, "rows_of", lambda p: ("s", MEDAS))
    f = tmp_path / "a.xls"
    f.write_bytes(b"v1")
    assert ot.import_medas([f])[0] == {"file": "a.xls", "status": "yeni", "values": 8}
    first = (tmp_path / "m.csv.gz").read_bytes()
    assert ot.import_medas([f])[0]["status"] == "değişmedi" and (tmp_path / "m.csv.gz").read_bytes() == first
    f.write_bytes(b"v2")  # aynı grup ve iller: eski dosyanın değerleri yenisiyle değişir
    assert ot.import_medas([f])[0]["status"] == "değişti"
    rows, manifest = ot._medas_load()
    assert len(rows) == 8 and len(manifest["files"]) == 1


def test_medas_consecutive_year_files_do_not_replace_each_other(tmp_path, monkeypatch):
    """81 il hasat dosyaları yıl aralığına bölünür (2004–2006, 2007–2009, …); aynı grup ve iller olsa da yılları
    çakışmayan dosya öncekini silmez. Yılları çakışan yeni sürüm eskisinin yerini alır."""
    monkeypatch.setattr(ot, "MEDAS_CSV", tmp_path / "m.csv.gz")
    monkeypatch.setattr(ot, "MEDAS_MANIFEST", tmp_path / "m.json")
    from pathlib import Path

    def table(year):
        return [MEDAS[0], MEDAS[1], MEDAS[2], MEDAS[3],
                ["Tahıllar Ve Diğer Bitkisel Ürünler", "Verim ve 01.11.12.00.00. (Mısır) - Kg/Dekar", year, 1100.0, 1000.0, 950.0]]
    tables = {}
    monkeypatch.setattr(ot, "rows_of", lambda p: ("s", tables[Path(p).name]))
    for name, year in (("a.xls", "2004"), ("b.xls", "2005")):
        tables[name] = table(year)
        (tmp_path / name).write_bytes(name.encode())
    assert [r["status"] for r in ot.import_medas([tmp_path / "a.xls", tmp_path / "b.xls"])] == ["yeni", "yeni"]
    rows, manifest = ot._medas_load()
    assert len(rows) == 6 and len(manifest["files"]) == 2
    tables["c.xls"] = table("2005")  # b ile yılı çakışır: b'nin yerini alır, a durur
    (tmp_path / "c.xls").write_bytes(b"c")
    assert ot.import_medas([tmp_path / "c.xls"])[0]["status"] == "değişti"
    rows, manifest = ot._medas_load()
    assert len(rows) == 6 and sorted(f["file"] for f in manifest["files"]) == ["a.xls", "c.xls"]


def test_medas_different_metrics_same_group_years_do_not_replace_each_other(tmp_path, monkeypatch):
    """Aynı grup, aynı iller, aynı yıllar; ama ölçü kümesi farklı dosyalar (hasat alanı+verim ve üretim) birbirini silmez."""
    monkeypatch.setattr(ot, "MEDAS_CSV", tmp_path / "m.csv.gz")
    monkeypatch.setattr(ot, "MEDAS_MANIFEST", tmp_path / "m.json")
    from pathlib import Path
    head = [MEDAS[0], MEDAS[1], MEDAS[2], MEDAS[3]]
    tables = {"verim.xls": head + [["Tahıllar Ve Diğer Bitkisel Ürünler", "Verim ve 01.11.12.00.00. (Mısır) - Kg/Dekar", "2005", 1.0, 2.0, 3.0]],
              "uretim.xls": head + [["Tahıllar Ve Diğer Bitkisel Ürünler", "Üretim Miktarı ve 01.11.12.00.00. (Mısır) - Ton", "2005", 4.0, 5.0, 6.0]],
              "uretim2.xls": head + [["Tahıllar Ve Diğer Bitkisel Ürünler", "Üretim Miktarı ve 01.11.12.00.00. (Mısır) - Ton", "2005", 7.0, 8.0, 9.0]]}
    monkeypatch.setattr(ot, "rows_of", lambda p: ("s", tables[Path(p).name]))
    for name in tables:
        (tmp_path / name).write_bytes(name.encode())
    assert [r["status"] for r in ot.import_medas([tmp_path / "verim.xls", tmp_path / "uretim.xls"])] == ["yeni", "yeni"]
    rows, manifest = ot._medas_load()
    assert len(rows) == 6 and len(manifest["files"]) == 2
    assert ot.import_medas([tmp_path / "uretim2.xls"])[0]["status"] == "değişti"  # aynı ölçü kümesi: yerini alır
    rows, manifest = ot._medas_load()
    assert len(rows) == 6 and sorted(f["file"] for f in manifest["files"]) == ["uretim2.xls", "verim.xls"]
    assert {r["value"] for r in rows if r["metric"] == "crop_production"} == {"7", "8", "9"}


def test_medas_manifest_drops_fully_superseded_file(tmp_path, monkeypatch):
    """3 il dosyasının bütün anahtarları 81 il dosyasında varsa 3 il kaydı manifestten düşer (store_medas idempotent kalır)."""
    monkeypatch.setattr(ot, "MEDAS_CSV", tmp_path / "m.csv.gz")
    monkeypatch.setattr(ot, "MEDAS_MANIFEST", tmp_path / "m.json")
    from pathlib import Path
    row = ["Tahıllar Ve Diğer Bitkisel Ürünler", "Verim ve 01.11.12.00.00. (Mısır) - Kg/Dekar", "2005"]
    tables = {"uc.xls": [MEDAS[0], MEDAS[1], MEDAS[2], MEDAS[3], row + [1.0, 2.0, 3.0]],
              "iki.xls": [MEDAS[0], ["Satırlar", "", "", "Adana-1", "Hatay-31", "Mersin-33", "Ankara-6"], MEDAS[2], MEDAS[3],
                          row + [1.0, 2.0, 3.0, 4.0]]}
    monkeypatch.setattr(ot, "rows_of", lambda p: ("s", tables[Path(p).name]))
    for name in tables:
        (tmp_path / name).write_bytes(name.encode())
    ot.import_medas([tmp_path / "uc.xls", tmp_path / "iki.xls"])
    rows, manifest = ot._medas_load()
    assert len(rows) == 4 and [f["file"] for f in manifest["files"]] == ["iki.xls"]


def test_committed_medas_data():
    rows, manifest = ot._medas_load()
    three = [f for f in manifest["files"] if f["provinces"] == ["Adana-1", "Hatay-31", "Mersin-33"]]
    il81 = [f for f in manifest["files"] if len(f["provinces"]) >= 80]  # sebze 2009–2013 dosyasında 80 il (Kars sütunu yok)
    # 3 il dosyalarının değerleri 81 il dosyalarıyla tamamen yer değiştirdi (meyve verimi ve ağaç sayısı: 8 Aralık 2026, 12 xls)
    assert len(three) == 0 and len(il81) == 41
    # her tablo (grup + ölçü kümesi) 2004–2025 yıllarını tam, çakışmasız örter; üretim dosyaları hasat/verim dosyalarını silmemiştir
    tables = {}
    for f in il81:
        tables.setdefault((f["group"], tuple(f["metrics"])), []).extend(range(int(f["years"][0]), int(f["years"][1]) + 1))
    assert len(tables) == 7 and all(sorted(y) == list(range(2004, 2026)) for y in tables.values())
    assert any(set(k[1]) == {"harvested_area", "crop_yield"} for k in tables)
    assert {r["province_code"] for r in rows if r["metric"] == "harvested_area"} >= {str(i) for i in range(1, 82)}
    assert len({r["province_code"] for r in rows if r["metric"] in ("sown_area", "orchard_area")}) == 81
    assert 0 < len(rows) <= sum(f["values"] for f in manifest["files"])
    assert any(r["product"] == "orange" and r["metric"] == "crop_yield" and r["province"] == "Adana" for r in rows)
    # meyve verimi ve meyve veren ağaç 81 ilde (elma: kg/meyve veren ağaç; üzüm: kg/dekar)
    assert len({r["province_code"] for r in rows if r["metric"] == "bearing_trees"}) == 81
    assert len({r["province_code"] for r in rows if r["metric"] == "crop_yield" and r["product"] == "apple"}) >= 70
    national = ot.national_harvest_observations(rows)
    wheat = next(o for o in national if o["metric"] == "crop_area" and o["subject"] == "wheat" and o["period"] == "2015")
    assert 78_000_000 < float(wheat["value"]) < 79_500_000  # dekar; 7,8 milyon ha (USDA 7,86 milyon ha)


def test_medas_store_idempotent(tmp_path):
    pytest = __import__("pytest")
    pytest.importorskip("duckdb")
    a = tmp_path / "a.duckdb"
    n = ot.store_medas(a)
    assert n > 20000 and ot.store_medas(a) == 0  # değişmediyse yazılmaz


def test_national_harvest_sums_81_provinces_and_skips_partial_and_vegetables():
    from decimal import Decimal
    rows = []
    for i in range(1, 82):
        prov = f"İl{i}"
        for product, code, area, yld in (("wheat", "w", "1000", "200"), ("durum_wheat", "d", "1000", "100")):
            rows.append({"product": product, "product_code": code, "metric": "harvested_area", "unit": "Dekar",
                         "province": prov, "year": "2015", "value": area})
            rows.append({"product": product, "product_code": code, "metric": "crop_yield", "unit": "Kg/Dekar",
                         "province": prov, "year": "2015", "value": yld})
        rows.append({"product": "tomato", "product_code": "t", "metric": "harvested_area", "unit": "Dekar",
                     "province": prov, "year": "2015", "value": "5"})
    for prov in ("Adana", "Hatay", "Mersin"):
        rows.append({"product": "maize", "product_code": "m", "metric": "harvested_area", "unit": "Dekar",
                     "province": prov, "year": "2016", "value": "100"})  # 2016'da yalnız 3 il tablosu var: ulusal sayılmaz
    # Ürünün hiç ekilmediği iller (boş hücre) 81 il tablosunda toplamı etkilemez: arpa yalnız 1 ilde
    rows.append({"product": "barley", "product_code": "b", "metric": "harvested_area", "unit": "Dekar",
                 "province": "İl1", "year": "2015", "value": "7"})
    out = ot.national_harvest_observations(rows)
    assert {o["subject"] for o in out} == {"wheat", "barley"} and {o["period"] for o in out} == {"2015"}
    assert [o for o in out if o["subject"] == "barley"][0]["value"] == "7" and len([o for o in out if o["subject"] == "barley"]) == 1  # verimi yok: yalnız alan
    area = next(o for o in out if o["metric"] == "crop_area" and o["subject"] == "wheat")
    yld = next(o for o in out if o["metric"] == "crop_yield" and o["subject"] == "wheat")
    assert Decimal(area["value"]) == Decimal("162000") and area["unit"] == "dekar"  # 81 × (1000+1000) dekar = 16.200 ha
    assert Decimal(yld["value"]) == Decimal("150") and yld["unit"] == "kg/da"  # (200×1000 + 100×1000) / 2000
    assert area["source"] == ot.MEDAS_SOURCE and "köken TÜİK" in area["method"] and "ekilen alan değildir" in area["method"]
    from app.cross_verify import _norm, _num
    unit, ha = _norm("dekar", _num(area["value"]))
    assert unit == "ha" and ha == Decimal("16200")


def test_medas_monthly_reminder_and_issue():
    from datetime import date as d
    from app import robots_gate
    body = ot.medas_reminder(today=d(2027, 1, 2), robots=lambda u: robots_gate.evaluate(503))
    assert "Ay: 2027-01" in body and "otomatik bağlantı yok" in body and "- [ ] Sebzeler" in body
    assert "2004–2025" in body or "2004" in body

    class Api:
        def __init__(self):
            self.calls = []

        def request(self, m, path, payload=None):
            self.calls.append((m, path, payload))
            if path.startswith("/issues?"):
                return [{"number": 5, "title": "MEDAS aylık indirme: 2027-01", "state": "closed", "body": "x"}]
            return {"number": 6}
    api = Api()
    assert ot.medas_issue(api, body, "2027-01") == 5 and not any(c[0] == "POST" for c in api.calls)  # bu ay kapatıldıysa yeniden açılmaz
    assert ot.medas_issue(api, body, "2027-02") == 6


def test_medas_workflow_monthly():
    import yaml
    from pathlib import Path
    wf = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/medas-monthly.yml").read_text(encoding="utf-8"))
    on = wf.get("on", wf.get(True))
    assert on["schedule"][0]["cron"] == "23 6 2 * *" and "secrets." not in str(wf)


def test_medas_data_file_is_tracked_not_ignored():
    """Veri dosyası depoda olmalı: .gitignore'daki data/ kuralına takılırsa main'de veri boş kalır (#155 sonrası hata)."""
    import subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    rel = ot.MEDAS_CSV.relative_to(root).as_posix()
    ignored = subprocess.run(["git", "check-ignore", "-q", rel], cwd=root).returncode == 0
    assert not ignored and ot.MEDAS_CSV.exists()
