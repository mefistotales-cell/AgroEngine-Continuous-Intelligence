import json

import pytest

from app.comparison import store as cs

GAP = {"id": "6500564cb7308b64", "type": "indicator_behind", "title": "Bitkisel verim (buğday, 2023)", "metric": "crop_yield",
       "subjects": ["wheat"], "period": "2023", "turkey_value": "3219.9", "world_value": "3691.7", "comparison_world_region": "İtalya",
       "unit": "kg/ha", "percent_difference": "-12.78002004496573394371156920", "direction": "higher", "status": "open",
       "confidence": "orta", "evidence": ["https://www.fao.org/faostat/x"], "evidence_domains": 2, "cukurova_priority": True,
       "first_seen": "2026-12-01", "last_seen": "2026-12-07", "possible_turkey_counterparts": [{"url": "https://a"}]}


def test_volatile_fields_do_not_create_versions():
    assert cs.digest(GAP) == cs.digest(dict(GAP, last_seen="2026-12-08", possible_turkey_counterparts=[]))
    assert cs.digest(GAP) != cs.digest(dict(GAP, status="closed"))


def test_store_versions_history_and_target_count(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import date
    from app import target_progress as tp
    path = tmp_path / "a.duckdb"
    duckdb.connect(str(path)).close()
    practice = dict(GAP, id="30ef8733814997a7", type="practice_absent", metric=None, turkey_value=None, world_value=None)
    old = dict(GAP, id="aaaaaaaaaaaaaaaa", superseded_on="2026-12-05")
    assert cs.store({"gaps": [GAP, practice, old]}, path) == {"input": 3, "new_versions": 3, "versions": 3, "comparisons": 3}
    # aynı kayıt, yalnızca son görülme değişti: yeni sürüm yok, son görülme güncellenir
    assert cs.store({"gaps": [dict(GAP, last_seen="2026-12-08")]}, path)["new_versions"] == 0
    # durum değişti: yeni sürüm, eskisi kalır
    assert cs.store({"gaps": [dict(GAP, status="closed")]}, path)["new_versions"] == 1
    with duckdb.connect(str(path)) as db:
        hist = db.execute("SELECT status FROM comparisons WHERE id = ? ORDER BY recorded_at", [GAP["id"]]).fetchall()
        assert sorted(h[0] for h in hist) == ["closed", "open"]
        assert db.execute("SELECT last_seen FROM comparisons WHERE id = ? AND status = 'open'", [GAP["id"]]).fetchone()[0] == "2026-12-08"
        assert json.loads(db.execute("SELECT subjects FROM comparisons LIMIT 1").fetchone()[0]) == ["wheat"]
        m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["comparisons"] == 2  # aşılmış karşılaştırma sayılmaz
