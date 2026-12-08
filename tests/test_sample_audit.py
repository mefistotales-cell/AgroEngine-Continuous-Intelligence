import pytest

from app import sample_audit as sa

POOLS = {"cost_observations": [(f"c{i}", f"maliyet {i}", [f"https://a.gov.tr/{i}"]) for i in range(30)],
         "knowledge_entries": [(f"k{i}", f"künye {i}", ["https://doi.org/x"]) for i in range(3)],
         "comparisons": [("g1", "Türkiye buğday verimi 3219.9 kg/ha", ["https://www.fao.org/x"])]}


def test_stratified_deterministic_sample():
    a, b = sa.select(POOLS, "2026-W50"), sa.select(POOLS, "2026-W50")
    assert a == b and len(a) == 20
    tables = [t for t, *_ in a]
    assert tables.count("knowledge_entries") == 3 and tables.count("comparisons") == 1  # küçük tablolar dışarıda kalmaz
    assert sa.select(POOLS, "2026-W51") != a  # her hafta farklı örnek


def test_render_and_parse_editor_verdicts():
    items = sa.select(POOLS, "2026-W50", size=4)
    body = sa.render("2026-W50", items)
    assert body.count("- [ ] Doğru") == 4 and "https://" in body
    blocks = body.split("### ")
    blocks[1] = blocks[1].replace("- [ ] Doğru", "- [x] Doğru")
    blocks[2] = blocks[2].replace("- [ ] Yanlış", "- [X] Yanlış") + "\nNot: birim TL/da değil TL/kg.\n"
    blocks[3] = blocks[3].replace("- [ ] Doğru", "- [x] Doğru").replace("- [ ] Yanlış", "- [x] Yanlış")  # iki kutu: sayılmaz
    verdicts = [v for _, _, v in sa.parse("### ".join(blocks))]
    assert verdicts == ["doğru", "yanlış", "yanıtsız", "yanıtsız"]
    assert sa.parse(body)[0][0] == items[0][1]


class FakeIssues:
    def __init__(self, closed=()):
        self.closed, self.created = list(closed), []

    def audits(self, state):
        return self.closed + ([{"number": 9, "title": c[0], "body": c[1]} for c in self.created] if state == "all" else [])

    def ensure_label(self):
        pass

    def create(self, title, body):
        self.created.append((title, body))
        return {"number": 9}


def test_sync_creates_weekly_issue_once_and_records_closed(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import datetime, timezone
    from app.cost_discovery import DDL as CDDL
    path = tmp_path / "a.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(CDDL)
        db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, "
                   "status, first_seen, last_seen) VALUES ('https://a.gov.tr/x','TEPGE','Türkiye','wheat','total_cost','Maliyet',"
                   "'2025','9','TL/kg','s3','aday','t','t')")
    now = datetime(2026, 12, 8, tzinfo=timezone.utc)
    api = FakeIssues()
    assert sa.sync(api, path, now)["created"] == 9 and len(api.created) == 1
    assert sa.sync(api, path, now)["created"] is None  # aynı hafta ikinci issue açılmaz
    body = api.created[0][1].replace("- [ ] Doğru", "- [x] Doğru")
    api.closed = [{"number": 7, "title": "Örneklem denetimi: 2026-W49", "body": body}]
    assert sa.sync(api, path, now)["recorded"] == 1
    assert sa.sync(api, path, now)["recorded"] == 0  # kapanan issue bir kez işlenir
    with duckdb.connect(str(path)) as db:
        assert sa.accuracy(db) == (100.0, 1)
