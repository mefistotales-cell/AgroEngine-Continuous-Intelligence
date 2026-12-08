"""Yaygın grup betimlemesi: gözlem, neden değil. Ağ yok."""
import json
from decimal import Decimal
from pathlib import Path

import pytest

from app import cause_groups as cg
from app.consistency import JUMP

ROOT = Path(__file__).resolve().parents[1]


def ranking_row(**kw):
    base = {
        "group_key": "yaygin:2020:wheat:crop_production:Ton:düşüş",
        "year": "2020", "product": "Buğday", "metric": "crop_production", "unit": "Ton",
        "direction": "düşüş", "product_slug": "wheat", "ranking_provinces": 2,
        "ranking_ratio": "0.40", "cluster_id": "deneme",
    }
    base.update(kw)
    return base


def series(province, year, value, product="wheat", metric="crop_production"):
    return {"province": province, "product": product, "product_code": "", "metric": metric,
            "year": str(year), "value": str(value)}


def test_ranking_file_has_55_groups_and_first_batch():
    rows = cg.load_ranking()
    assert len(rows) == 55
    by_key = {r["group_key"]: r for r in rows}
    kiraz = "yaygin:2025:01_24_24_00_01:crop_production:Ton:düşüş"
    assert by_key[kiraz]["cluster_id"] == "2025 meyve/sert kabuklu"
    assert by_key[kiraz]["ranking_provinces"] == 24
    assert all(r["direction"] in {"düşüş", "artış"} for r in rows)


def test_persistence_labels_return_and_stay_without_calling_it_a_cause():
    values = {}
    for province, nxt in (("Adana", "80"), ("Mersin", "45")):
        values[("Adana" if province == "Adana" else province, "2019")] = Decimal("100")
        values[(province, "2020")] = Decimal("40")
        values[(province, "2021")] = Decimal(nxt)
    values[("Mersin", "2019")] = Decimal("100")
    mixed = cg.persistence(["Adana", "Mersin"], "2020", values)
    assert mixed["durum"] == "karışık" and mixed["aday"] is None and mixed["etiket"] == "gözlem"
    back = cg.persistence(["Adana"], "2020", values)
    assert back["durum"] == "geri_dönüş" and back["aday"] == "olay_adayı"
    stay = cg.persistence(["Mersin"], "2020", values)
    assert stay["durum"] == "kalıcı" and stay["aday"] == "veri_tanim_adayı"
    missing = cg.persistence(["Hatay"], "2020", values)
    assert missing == {"durum": "ölçülemedi", "aday": None, "geri_dönen": 0, "kalan": 0, "ölçülemedi": 1, "etiket": "gözlem"}
    assert cg.persistence([], "2020", values)["durum"] == "ölçülemedi"


def test_counter_jump_national_shock_and_cukurova_are_observations():
    index = {("Adana", "2019", "wheat", "crop_production", "artış")}
    found = cg.counter_jump(["Adana", "Mersin"], "2020", "wheat", "crop_production", "düşüş", index)
    assert found["ters_yön_il"] == 1 and found["etiket"] == "gözlem"
    assert cg.counter_jump([], "2020", "wheat", "crop_production", "düşüş", index)["durum"] == "ölçülemedi"
    national = [{"subject": "wheat", "metric": "crop_production", "year": "2019", "value": "100"},
                {"subject": "wheat", "metric": "crop_production", "year": "2020", "value": "70"}]
    assert cg.national_direction("2020", "crop_production", "wheat", national)["durum"] == "düşüş"
    assert cg.national_direction("2020", "crop_production", "wheat", [])["durum"] == "yok"
    others = [{"group_key": "a", "year": "2020", "provinces": ["Adana"]},
              {"group_key": "b", "year": "2020", "provinces": ["Mersin"]},
              {"group_key": "c", "year": "2019", "provinces": ["Adana"]}]
    shock = cg.common_shock("2020", ["Adana"], others, "a")
    assert shock == {"aynı_yıl_kesişen_grup": 0, "etiket": "gözlem"}
    assert cg.common_shock("2020", ["Adana", "Mersin"], others, "a")["aynı_yıl_kesişen_grup"] == 1
    assert cg.cukurova(["Adana", "İzmir"]) == {"iller": ["Adana"], "sayı": 1, "etiket": "gözlem"}
    assert cg.cukurova([])["durum"] == "ölçülemedi"


def test_build_uses_treasury_membership_and_does_not_invent_a_cause():
    ranking = [ranking_row(), ranking_row(group_key="yaygin:2020:barley:crop_yield:Kg_Dekar:artış",
                                           product="Arpa", metric="crop_yield", product_slug="barley",
                                           direction="artış", cluster_id="arpa", ranking_provinces=1)]
    widespread = {"yaygin:2020:wheat:crop_production:Ton:düşüş": {
        "provinces": ["Adana", "Mersin"], "median": Decimal("0.4")}}
    rows = []
    for province in ("Adana", "Mersin"):
        rows += [series(province, year, value) for year, value in (("2019", "100"), ("2020", "40"), ("2021", "90"))]
    records = cg.build(ranking, widespread, rows, [], set())
    wheat = records[0]
    assert wheat["province_count"] == 2 and wheat["median_ratio"] == "0.4"
    assert wheat["evidence"]["etiket"] == "gözlem"
    assert wheat["evidence"]["kalicilik"]["durum"] == "geri_dönüş"
    assert wheat["evidence"]["kalicilik"]["aday"] == "olay_adayı"
    assert wheat["evidence"]["cukurova"]["sayı"] == 2
    assert "G3" not in json.dumps(wheat["evidence"])
    barley = records[1]
    assert barley["province_count"] == 1  # sıralama sayısı; üyelik yok
    assert barley["evidence"]["kalicilik"]["durum"] == "ölçülemedi"
    assert barley["evidence"]["cukurova"]["durum"] == "ölçülemedi"


def test_write_rejects_the_research_archive_and_the_size_guard(tmp_path, monkeypatch):
    records = cg.build(cg.load_ranking(), {}, [], [], set())
    assert len(records) == 55
    with pytest.raises(ValueError):
        cg.write_groups(tmp_path / "research.duckdb", records)
    out = cg.write_groups(tmp_path / "cause.duckdb", records)
    assert out.stat().st_size < cg.MAX_BYTES
    import duckdb
    with duckdb.connect(str(out), read_only=True) as db:
        assert db.execute("SELECT count(*) FROM cause_groups").fetchone()[0] == 55
        evidence = json.loads(db.execute("SELECT evidence FROM cause_groups LIMIT 1").fetchone()[0])
    assert evidence["etiket"] == "gözlem"
    monkeypatch.setattr(cg, "MAX_BYTES", 1)
    with pytest.raises(RuntimeError):
        cg.write_groups(tmp_path / "buyuk.duckdb", records)
    assert not (tmp_path / "buyuk.duckdb").exists()


def test_archive_read_matches_jump_group(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app.official_tables import MEDAS_DDL
    from app.consistency import consistency_file, write_store
    archive = tmp_path / "research.duckdb"
    provinces = ["Adana", "Mersin", "Hatay", "Antalya", "İzmir", "Aydın", "Bursa", "Konya", "Sivas", "Van", "Trabzon", "Erzurum"]
    with duckdb.connect(str(archive)) as db:
        db.execute(MEDAS_DDL)
        for year, value in (("2019", "10"), ("2020", "68"), ("2021", "12")):
            db.execute("INSERT INTO regional_statistics VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       ["TÜİK MEDAS", "g", "harvested_area", "m", "Dekar", "01.19.10.31.00", "Bezelye",
                        "01.19.10.31.00", "Adana", "1", year, value, "abc"])
    reason = "yıldan yıla oran 6.84 (10 → 68)"
    rows = []
    for i, name in enumerate(provinces):
        rows.append({"key": f"k{i}", "source": "TÜİK MEDAS", "province": name, "product_code": "01.19.10.31.00",
                     "product_name": "Bezelye", "product": "01.19.10.31.00", "year": "2020", "metric": "harvested_area",
                     "unit": "Dekar", "value": "68", "status": JUMP, "tests": ["türetme"], "reason": reason, "file_sha": "abc"})
    assert consistency_file(archive) == tmp_path / "consistency.duckdb"
    write_store(tmp_path / "consistency.duckdb", rows)
    built = cg.from_archive(archive, out=tmp_path / "cause.duckdb")
    pea = next(r for r in built if r["group_key"] == "yaygin:2020:01_19_10_31_00:harvested_area:Dekar:artış")
    assert pea["province_count"] == 12
    assert pea["evidence"]["cukurova"]["sayı"] == 3
    assert pea["evidence"]["kalicilik"]["durum"] == "geri_dönüş"
    with duckdb.connect(str(archive), read_only=True) as db:
        names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    assert "cause_groups" not in names


def test_cause_groups_stay_out_of_server_sync():
    text = (ROOT / ".github/workflows/server-sync.yml").read_text(encoding="utf-8")
    assert "cause_groups" not in text
    assert "cause.duckdb" not in text
