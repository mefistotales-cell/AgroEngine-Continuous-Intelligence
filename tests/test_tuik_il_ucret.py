import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tuik_il_ucret as tu  # noqa: E402

HEAD = ("REF_AREA;Coğrafi Kapsam;FREQ;Gözlem Sıklığı;INDICATOR;İstatistiksel Gösterge;TARIM_ISGUCU_GOSTERGE;Tarım İşgücü Gösterge;SEX;Cinsiyet;"
        "Zaman (TIME_PERIOD);Gözlem Değeri;UNIT_MEAS;Ölçü Birimi;OBS_STATUS;Gözlem Durumu;CONF_STATUS;Gizlilik Durumu")
G1 = "1;Mevsimlik İşçilere Ödenen Günlük Ortalama Ücret (TL)"
G4 = "4;Sürekli İşçilere Ödenen Aylık Ortalama Ücret (TL)"


def row(code, il, g, sex, yr, val, conf="F"):
    return f"{code};{il};A;Yıllık;IM_TIIUY;Tarımsal İşletme İşgücü Ücret Yapısı;{g};{sex};{'Erkek' if sex == '1' else 'Kadın'};{yr};{val};;;;;{conf};x"


def write(tmp_path, lines):
    p = tmp_path / "t.csv"
    p.write_bytes(("﻿" + "\r\n".join([HEAD] + lines) + "\r\n").encode("utf-8"))
    return p


def test_build_daily_only_skips_confidential_and_monthly(tmp_path):
    p = write(tmp_path, [row("TR621", "Adana", G1, "1", 2021, "112,9"), row("TR621", "Adana", G1, "2", 2021, "96,8"),
                         row("TR621", "Adana", G4, "2", 2023, "-", "C"), row("TR621", "Adana", G4, "1", 2023, "15000")])
    rows, lines, sha = tu.read_csv(p)
    assert tu.province_map(rows) == {"TR621": "Adana"}
    prices, skipped = tu.build(rows, lines, sha, {("Adana", 2021, "işçilik:gün_erkek"): "basın:14"})
    assert skipped == {"gizli": 0, "gösterge_4": 2}
    assert [(x["id"], x["key"], x["value"], x["region"], x["year"]) for x in prices] == [
        ("tuik-sdmx-isgucu-illere-gore:TR621:2021:e", "işçilik:gün_erkek", 112.9, "Adana", 2021),
        ("tuik-sdmx-isgucu-illere-gore:TR621:2021:k", "işçilik:gün_kadın", 96.8, "Adana", 2021)]
    assert all(x["value_text"] in x["quote"] and x["unit"] == "TL/gün" and x["official"] is False for x in prices)
    assert "basın:14" in prices[0]["note"] and "basın" not in prices[1]["note"]


def test_confidential_daily_is_left_empty_not_zero(tmp_path):
    p = write(tmp_path, [row("TR621", "Adana", G1, "1", 2021, "-", "C")])
    prices, skipped = tu.build(*tu.read_csv(p))
    assert prices == [] and skipped["gizli"] == 1


def test_conflicting_province_label_and_missing_column_fail(tmp_path):
    p = write(tmp_path, [row("TR621", "Adana", G1, "1", 2021, "1"), row("TR621", "Mersin", G1, "2", 2021, "1")])
    with pytest.raises(ValueError):
        tu.province_map(tu.read_csv(p)[0])
    bad = tmp_path / "b.csv"
    bad.write_text("REF_AREA;X\nTR621;1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        tu.read_csv(bad)


def test_merge_is_idempotent_and_keeps_other_documents(tmp_path):
    p = write(tmp_path, [row("TR621", "Adana", G1, "1", 2021, "112,9")])
    rows, lines, sha = tu.read_csv(p)
    prices, _ = tu.build(rows, lines, sha)
    cfg = {"documents": [{"id": "eski"}], "prices": [{"id": "eski:1", "document": "eski"}], "missing_notes": ["n"]}
    once = tu.merge(cfg, tu.document(sha, 1), prices, sha)
    twice = tu.merge(once, tu.document(sha, 1), prices, sha)
    assert once == twice and len(once["prices"]) == 2 and len(once["documents"]) == 2 and len(once["missing_notes"]) == 2


def test_compare_db_detects_difference(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    p = write(tmp_path, [row("TR621", "Adana", G1, "1", 2021, "112,9")])
    prices, _ = tu.build(*tu.read_csv(p))
    db = tmp_path / "t.duckdb"
    con = duckdb.connect(str(db))
    con.execute("CREATE TABLE tuik_observations (flow VARCHAR, dims VARCHAR, period VARCHAR, value VARCHAR)")
    dims = json.dumps({"REF_AREA": "TR621", "TARIM_ISGUCU_GOSTERGE": "1", "SEX": "1"})
    con.execute("INSERT INTO tuik_observations VALUES (?, ?, '2021', '112.9')", [tu.FLOW, dims])
    con.close()
    assert tu.compare_db(prices, db) == []
    prices[0]["value"] = 113.0
    assert tu.compare_db(prices, db)


def test_config_tuik_wages_agree_with_published_bulletin_rounding():
    """Gerçek veri: TÜİK bülteninin basın aktarımındaki yuvarlanmış değerler SDMX değerlerinin yuvarlamasına eşit."""
    cfg = json.loads((ROOT / "config" / "agroengine_girdi_fiyatlari.json").read_text(encoding="utf-8"))
    sdmx = {(p["region"], p["year"], p["key"]): p["value"] for p in cfg["prices"] if p["document"] == tu.DOC_ID}
    press = [p for p in cfg["prices"] if p["document"] == tu.PRESS_DOC]
    assert len(sdmx) == 410 and len({r for r, _, _ in sdmx}) == 35 and len(press) == 10
    for p in press:
        assert round(sdmx[(p["region"], p["year"], p["key"])]) == p["value"], p["id"]
