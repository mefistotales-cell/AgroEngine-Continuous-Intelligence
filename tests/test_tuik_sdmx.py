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
    rows, cut = ts.parse(CSV, spec, "https://nsiws.tuik.gov.tr/rest/data/DF_X/all?startPeriod=2019", "2026-12-08", 100)
    assert cut is False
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
    rep = ts.collect(tmp_path, key, opener=fake(), sleep=lambda s: None)
    assert rep["flows"]["DF_X"] == {"status": "yeni", "rows": 2}
    assert len(list((tmp_path / "tuik/files").glob("DF_X-*.csv"))) == 1
    rep2 = ts.collect(tmp_path, key, opener=fake(), sleep=lambda s: None)
    assert rep2["flows"]["DF_X"]["status"] == "değişmedi"
    rep3 = ts.collect(tmp_path, key, opener=fake(CSV.replace(b"1500", b"1600")), sleep=lambda s: None)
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
    rep = ts.collect(tmp_path, key, opener=opener, sleep=lambda s: None)
    assert rep["status"] == "belirteç alınamadı" and "gizli" not in json.dumps(rep)


def test_merge_into_archive(tmp_path, monkeypatch):
    duckdb = pytest.importorskip("duckdb")
    monkeypatch.setattr(ts, "config", lambda: {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}",
                                               "flows": [{"id": "DF_X", "label": "Ücret", "kind": "labor_wage"}]})
    key = tmp_path / "k"
    key.write_text("gizli")
    ts.collect(tmp_path, key, opener=fake(), sleep=lambda s: None)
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


CFG2 = {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}", "max_rows_per_flow": 1,
        "flows": [{"id": "DF_A", "label": "A", "kind": "labor_wage"}, {"id": "DF_B", "label": "B", "kind": "dairy"}]}


class Clock:
    """Sahte saat: sleep saati ilerletir; istekler arası bekleme ölçülür."""

    def __init__(self):
        self.t, self.sleeps = 0.0, []

    def clock(self):
        return self.t

    def sleep(self, s):
        self.sleeps.append(round(s, 2))
        self.t += s


def test_pacing_401_refresh_partial_and_truncation(tmp_path, monkeypatch):
    import urllib.error
    monkeypatch.setattr(ts, "config", lambda: CFG2)
    key = tmp_path / "k"
    key.write_text("gizli")
    clock, calls, state = Clock(), [], {"a401": 0}

    def opener(url, body):
        calls.append((url.split("/data/")[-1].split("/")[0] if url != "token" else "token", clock.t))
        clock.t += 1.0  # her istek 1 sn sürer
        if url == "token":
            return f"TOKEN{sum(c[0] == 'token' for c in calls)}"
        if "DF_A" in url and state["a401"] == 0:
            state["a401"] += 1
            raise urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)
        if "DF_B" in url:
            raise urllib.error.HTTPError(url, 500, "Server Error", {}, None)
        return CSV
    rep = ts.collect(tmp_path, key, opener=opener, sleep=clock.sleep, clock=clock.clock)
    starts = [t for _, t in calls]
    assert all(b - a >= ts.MIN_INTERVAL_S for a, b in zip(starts, starts[1:]))  # her istek arası ≥ 12,5 sn
    assert [c for c, _ in calls] == ["token", "DF_A", "token", "DF_A", "DF_B"]  # 401: belirteç bir kez yenilendi
    assert rep["status"] == "kısmi" and rep["flows"]["DF_A"]["kesildi"] is True and rep["kesildi"] == ["DF_A"]
    assert rep["errors"] == ["DF_B: HTTPError: 500"] and "gizli" not in json.dumps(rep) and "TOKEN" not in json.dumps(rep)


def test_second_401_not_retried_again(tmp_path, monkeypatch):
    import urllib.error
    monkeypatch.setattr(ts, "config", lambda: {**CFG2, "flows": CFG2["flows"][:1]})
    key = tmp_path / "k"
    key.write_text("gizli")
    calls = []

    def opener(url, body):
        calls.append(url)
        if url == "token":
            return "T"
        raise urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)
    rep = ts.collect(tmp_path, key, opener=opener, sleep=lambda s: None)
    assert sum(u == "token" for u in calls) == 2 and rep["status"] == "erişilemedi"


def test_discover_all_agriculture_flows():
    cfg = {"flows": [{"id": "DF_KNOWN", "label": "k", "kind": "dairy"}],
           "discover": {"keywords": ["TARIM", "tarım", "hayvan"], "max_flows": 2}}
    flows = [("DF_KNOWN", "Tarım bilinen"), ("DF_TARIM_A", "x"), ("DF_B", "Hayvansal üretim"), ("DF_C", "Tarım C"), ("DF_NUFUS", "Nüfus")]
    got = ts.discover(flows, cfg)
    assert [f["id"] for f in got] == ["DF_B", "DF_C"] and all(f["kind"] == "auto" for f in got)  # sınır 2, bilinen hariç
    assert ts.discover(flows, {"flows": []}) == []


def test_collect_includes_discovered_flows(tmp_path, monkeypatch):
    cfg = {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}", "flows": [],
           "discover": {"keywords": ["TARIM"], "max_flows": 5}}
    monkeypatch.setattr(ts, "config", lambda: cfg)
    key = tmp_path / "k"
    key.write_text("gizli")
    listing = json.dumps({"data": {"dataflows": [{"id": "DF_TARIM_X", "names": {"tr": "Tarım X"}}, {"id": "DF_NUFUS"}]}}).encode()

    def opener(url, body):
        if url == "token":
            return "T"
        return listing if url.endswith("dataflow/TR/all/latest") else CSV
    rep = ts.collect(tmp_path, key, opener=opener, sleep=lambda s: None)
    assert rep["discovered"] == ["DF_TARIM_X"] and rep["flows"]["DF_TARIM_X"]["rows"] == 2 and rep["status"] == "ok"


def test_bundle_carries_only_recently_changed_flows(tmp_path, monkeypatch):
    from datetime import datetime, timedelta, timezone
    monkeypatch.setattr(ts, "config", lambda: {"start_period": "2019", "citation": "TÜİK {label} {flow} {date}",
                                               "flows": [{"id": "DF_X", "label": "Ücret", "kind": "labor_wage"}]})
    key = tmp_path / "k"
    key.write_text("gizli")
    ts.collect(tmp_path, key, opener=fake(), sleep=lambda s: None)
    assert len(ts.bundle(tmp_path)["observations"]) == 2
    later = datetime.now(timezone.utc) + timedelta(hours=ts.RESEND_HOURS + 1)
    b = ts.bundle(tmp_path, now=later)
    assert b["observations"] == [] and "DF_X" in b["flows"]  # değişmeyen akış hazinede, pakete yeniden girmez


def test_tables_move_to_sibling_file_and_archive_shrinks(tmp_path, monkeypatch):
    """8 Aralık 2026: TÜİK SDMX hazineyi 90 MB sınırına yaklaştırdı; tablolar archive/tuik.duckdb'ye taşınır."""
    duckdb = pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE intake_versions (x INTEGER)")
        db.execute(ts.DDL)
        db.execute(ts.FLOWS_DDL)
        db.execute("""
            INSERT INTO tuik_observations
            SELECT 'DF_X', 'labor_wage', 's' || i::VARCHAR, '{}', '2025',
                   i::VARCHAR, 'TRY', 'https://nsiws.tuik.gov.tr/x', 'c', 't', 't'
            FROM range(20000) AS rows(i)
        """)
        db.execute("INSERT INTO tuik_flows VALUES ('DF_X','Ücret','labor_wage','h',20000,'yeni','t','t')")
    before = archive.stat().st_size
    out = ts.merge_file(archive, {"observations": [{"flow": "DF_X", "kind": "labor_wage", "series": "s1", "period": "2025",
                                                     "value": "1", "source": "https://nsiws.tuik.gov.tr/x"},
                                                    {"flow": "DF_X", "kind": "labor_wage", "series": "yeni", "period": "2025",
                                                     "value": "9", "source": "https://nsiws.tuik.gov.tr/x"}]}, "t2")
    assert out["migrated"] is True and out["new"] == 1 and out["total"] == 20001
    with duckdb.connect(str(archive), read_only=True) as db:
        tables = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    assert "tuik_observations" not in tables and "intake_versions" in tables
    assert archive.stat().st_size < before
    assert ts.series_counts(archive) == {"labor_wage": 20001}
    # ikinci çalışma: taşınacak bir şey yok, tekrar yazılmaz
    again = ts.merge_file(archive, None, "t3")
    assert again["migrated"] is False and again["total"] == 20001


def test_target_progress_reads_tuik_from_sibling_file(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from app import target_progress as tp
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(ts.tuik_file(archive))) as tdb:
        tdb.execute(ts.DDL)
        tdb.execute("INSERT INTO tuik_observations VALUES ('DF_X','dairy','s','{}','2025','1','TRY','https://nsiws.tuik.gov.tr/x','c','t','t')")
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE x (a INTEGER)")
        from datetime import date
        m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["tuik_series"] == {"dairy": 1}
