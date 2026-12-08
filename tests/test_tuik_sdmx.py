import json

import pytest

from app import tuik_sdmx as ts

# Sunucudan alınan gerçek başlık biçimi (DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2, 8 Aralık 2026)
CSV = (b"STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,INDICATOR,TARIM_ISGUCU_GOSTERGE,TARIMSAL_HIZMET,SEX,TARIM_URUN,TIME_PERIOD,"
       b"OBS_VALUE,UNIT_MEAS,OBS_STATUS,CONF_STATUS,DECIMALS,TIME_FORMAT,UNIT_MULT\n"
       b"DATAFLOW,TR:DF_X(1.0),I,TR62,A,IM_TIIUY,1,_Z,1,_Z,2024,1250.5,TRY,,F,,,\n"
       b"DATAFLOW,TR:DF_X(1.0),I,TR62,A,IM_TIIUY,1,_Z,1,_Z,2025,1500,TRY,,F,,,\n"
       b"DATAFLOW,TR:DF_X(1.0),I,TR62,A,IM_TIIUY,2,_Z,1,_Z,2025,,TRY,M,F,,,\n")  # değer yok: alınmaz


def fake(csv=CSV, calls=None):
    def opener(url, body):
        if calls is not None:
            calls.append(url)
        if url == "token":
            assert b"nsi-ws-consumer" in body and b"grant_type=password" in body
            return "TOKEN"
        return csv
    return opener


def test_parse_series_period_unit_and_citation():
    spec = {"id": "DF_X", "label": "Ücret", "kind": "labor_wage"}
    rows = ts.parse(CSV, spec, "https://nsiws.tuik.gov.tr/rest/data/DF_X/all?startPeriod=2019", "2026-12-08", 100)
    assert [(r["period"], r["value"]) for r in rows] == [("2024", "1250.5"), ("2025", "1500")]
    assert rows[0]["series"] == ("FREQ=A.INDICATOR=IM_TIIUY.REF_AREA=TR62.SEX=1.TARIMSAL_HIZMET=_Z.TARIM_ISGUCU_GOSTERGE=1."
                                 "TARIM_URUN=_Z") and rows[0]["unit"] == "TRY"
    assert "CONF_STATUS" not in rows[0]["dims"]  # özellik boyut sayılmaz
    assert "TÜİK" in rows[0]["citation"] and "DF_X" in rows[0]["citation"] and "2026-12-08" in rows[0]["citation"]


def test_collect_change_detection_and_local_archive(tmp_path, monkeypatch):
    monkeypatch.setattr(ts, "config", lambda: {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}",
                                               "flows": [{"id": "DF_X", "label": "Ücret", "kind": "labor_wage"}]})
    key = tmp_path / "k"
    key.write_text("gizli")
    rep = ts.collect(tmp_path, key, opener=fake())
    assert rep["flows"]["DF_X"] == {"status": "yeni", "rows": 2}
    assert len(list((tmp_path / "tuik/files").glob("DF_X-*.csv"))) == 1
    rep2 = ts.collect(tmp_path, key, opener=fake())
    assert rep2["flows"]["DF_X"]["status"] == "değişmedi"
    rep3 = ts.collect(tmp_path, key, opener=fake(CSV.replace(b"1500", b"1600")))
    assert rep3["flows"]["DF_X"]["status"] == "değişti" and len(list((tmp_path / "tuik/files").glob("*.csv"))) == 2
    b = ts.bundle(tmp_path)
    assert {o["value"] for o in b["observations"]} == {"1250.5", "1600"}
    assert "gizli" not in json.dumps(b) and "TOKEN" not in json.dumps(b)


def test_no_key_no_request(tmp_path):
    calls = []
    rep = ts.collect(tmp_path, tmp_path / "yok", opener=fake(calls=calls))
    assert rep["status"] == "anahtar yok" and calls == []


def test_token_failure_hides_details(tmp_path):
    key = tmp_path / "k"
    key.write_text("gizli")

    def opener(url, body):
        raise PermissionError("gizli anahtar reddedildi")
    rep = ts.collect(tmp_path, key, opener=opener)
    assert rep["status"] == "belirteç alınamadı" and "gizli" not in json.dumps(rep)


def test_merge_into_archive(tmp_path, monkeypatch):
    duckdb = pytest.importorskip("duckdb")
    monkeypatch.setattr(ts, "config", lambda: {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}",
                                               "flows": [{"id": "DF_X", "label": "Ücret", "kind": "labor_wage"}]})
    key = tmp_path / "k"
    key.write_text("gizli")
    ts.collect(tmp_path, key, opener=fake())
    db = duckdb.connect(str(tmp_path / "a.duckdb"))
    assert ts.merge(db, ts.bundle(tmp_path), "t1")["new"] == 2
    assert ts.merge(db, ts.bundle(tmp_path), "t2")["new"] == 0  # tekrar yazılmaz
    assert db.execute("SELECT status FROM tuik_flows").fetchone()[0] == "yeni"
    db.close()


def test_bundle_validation_rejects_foreign_source():
    from app import server_sync
    bad = {"schema": server_sync.SCHEMA, "runs": [], "tuik": {"observations": [{"flow": "DF_X", "period": "2025",
                                                                                   "source": "https://evil.example/x"}]}}
    with pytest.raises(ValueError):
        server_sync.validate(bad)
