import asyncio
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import quote, urlsplit

from app import api
from app.consistency import open_archive_db

ADMIN = "x" * 32


class _Resp:
    def __init__(self, status_code: int, body: bytes):
        self.status_code = status_code
        self.body = body
        self.text = body.decode("utf-8", errors="replace")

    def json(self):
        return json.loads(self.text)


def _req(method: str, target: str, token: str | None = ADMIN) -> _Resp:
    parsed = urlsplit(target)
    headers = []
    if token is not None:
        headers.append((b"x-admin-token", token.encode("latin-1")))
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": parsed.path,
        "raw_path": parsed.path.encode("ascii"),
        "query_string": quote(parsed.query, safe="=&").encode("ascii"),
        "headers": headers,
        "client": ("127.0.0.1", 50001),
        "server": ("127.0.0.1", 8000),
    }
    state = {"status": 500, "body": bytearray()}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        if msg["type"] == "http.response.start":
            state["status"] = msg["status"]
        elif msg["type"] == "http.response.body":
            state["body"].extend(msg.get("body", b""))

    asyncio.run(api.app(scope, receive, send))
    return _Resp(state["status"], bytes(state["body"]))


class PanelBackendTests(unittest.TestCase):
    def _seed_fixture(self, root: Path):
        db_path = root / "research.duckdb"
        with open_archive_db(db_path, read_only=False) as db:
            db.execute(
                "CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, "
                "payload JSON, sources JSON, origin VARCHAR, recorded DATE)"
            )
            db.execute(
                "INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)",
                [
                    "research",
                    "cukurova-narenciye-don",
                    "d1",
                    json.dumps(
                        {
                            "title": "Narenciye don dayanıklılığı",
                            "country": "İspanya",
                            "category": "narenciye",
                            "finding": "Yeni anaç denemesi",
                            "turkey_relevance": "Çukurova narenciye bahçeleri için doğrudan ilgili",
                        }
                    ),
                    json.dumps(["https://www.fao.org/citrus-test"]),
                    "science",
                    "2026-12-18",
                ],
            )
            db.execute(
                "CREATE TABLE world_candidates (title VARCHAR, country VARCHAR, source VARCHAR, "
                "published VARCHAR, status VARCHAR, category VARCHAR, url VARCHAR, ts VARCHAR)"
            )
            db.execute(
                "INSERT INTO world_candidates VALUES (?,?,?,?,?,?,?,?)",
                [
                    "Brezilya buğday rekolte güncellemesi",
                    "Brezilya",
                    "CONAB",
                    "2026-12-19",
                    "verified",
                    "üretim",
                    "https://www.conab.gov.br/test",
                    "2026-12-19T10:00:00Z",
                ],
            )
            db.execute(
                "CREATE TABLE indicator_observations (indicator VARCHAR, region VARCHAR, value DOUBLE, "
                "unit VARCHAR, observed_at VARCHAR, source VARCHAR)"
            )
            db.execute(
                "INSERT INTO indicator_observations VALUES (?,?,?,?,?,?)",
                ["zirai_don_riski", "Adana", -2.5, "C", "2026-12-19", "ERA5-Land"],
            )
            db.execute(
                "INSERT INTO indicator_observations VALUES (?,?,?,?,?,?)",
                ["yagis_anomali", "Mersin", 18.4, "mm", "2026-12-19", "CHIRPS"],
            )
            db.execute(
                "CREATE TABLE cost_observations (crop VARCHAR, province VARCHAR, cost_type VARCHAR, "
                "value DOUBLE, unit VARCHAR, year INT, source VARCHAR)"
            )
            db.execute(
                "INSERT INTO cost_observations VALUES (?,?,?,?,?,?,?)",
                ["buğday", "Adana", "gübre", 4250.0, "TRY/da", 2026, "TZOB"],
            )
            db.execute(
                "CREATE TABLE livestock_records (species VARCHAR, region VARCHAR, metric VARCHAR, "
                "value DOUBLE, unit VARCHAR, period VARCHAR, source VARCHAR)"
            )
            db.execute(
                "INSERT INTO livestock_records VALUES (?,?,?,?,?,?,?)",
                ["süt sığırı", "Çukurova", "çiğ süt fiyatı", 17.5, "TRY/L", "2026-12", "USK"],
            )
            db.execute(
                "CREATE TABLE turkey_candidates (title VARCHAR, category VARCHAR, status VARCHAR, "
                "summary VARCHAR, url VARCHAR, source VARCHAR, ts VARCHAR)"
            )
            db.execute(
                "INSERT INTO turkey_candidates VALUES (?,?,?,?,?,?,?)",
                [
                    "Damla sulama sensör pilotu",
                    "sulama",
                    "aday",
                    "Çukurova sulama verimliliği",
                    "https://tarimorman.gov.tr/test",
                    "TAGEM",
                    "2026-12-19T08:00:00Z",
                ],
            )
            db.execute(
                "CREATE TABLE analysis_queue (item_id VARCHAR, topic VARCHAR, status VARCHAR, "
                "category VARCHAR, created_at VARCHAR)"
            )
            db.execute(
                "INSERT INTO analysis_queue VALUES (?,?,?,?,?)",
                ["q1", "Pamuk verim analizi", "pending", "pamuk", "2026-12-19T09:00:00Z"],
            )
            db.execute(
                "CREATE TABLE server_runs (ts VARCHAR, status VARCHAR, failed JSON, steps JSON, "
                "news_items INT, code_version VARCHAR, resources JSON)"
            )
            db.execute(
                "INSERT INTO server_runs VALUES (?,?,?,?,?,?,?)",
                [
                    "2026-12-20T18:00:00Z",
                    "ok",
                    "[]",
                    '["ok intake","ok science"]',
                    9,
                    "2cdcefb",
                    '{"ram_mb": 512, "cpu_pct": 18}',
                ],
            )
            db.execute(
                "CREATE TABLE run_ledger (run_id VARCHAR, ts TIMESTAMP, summary JSON, failed_sources JSON)"
            )
            db.execute(
                "INSERT INTO run_ledger VALUES (?,?,?,?)",
                [
                    "run-1",
                    "2026-12-20T18:05:00Z",
                    json.dumps({"sources_ok": 2, "sources_failed": 1, "degraded_sources": ["Broken Feed"]}),
                    json.dumps(["Broken Feed"]),
                ],
            )

        (root / "server-status.json").write_text(
            json.dumps({"synced_at": "2026-12-20T18:10:00Z", "server_sources": {"total": 3, "failed": 1}}),
            encoding="utf-8",
        )
        (root / "analysis-queue.json").write_text(json.dumps([{"id": "q1"}]), encoding="utf-8")
        (root / "gaps-registry.json").write_text(json.dumps([{"id": "g1"}, {"id": "g2"}]), encoding="utf-8")

        sources_path = root / "global_sources.json"
        sources_path.write_text(
            json.dumps(
                [
                    {
                        "name": "USDA AMS",
                        "region": "ABD",
                        "language": "en",
                        "kind": "official",
                        "homepage": "https://www.ams.usda.gov/",
                        "topics": ["market", "trade"],
                        "status": "ok",
                        "enabled": True,
                        "discovery_method": "rss",
                    },
                    {
                        "name": "Broken Feed",
                        "region": "Avrupa",
                        "language": "en",
                        "kind": "official",
                        "homepage": "https://example.org/broken",
                        "topics": ["climate"],
                        "status": "ok",
                        "enabled": True,
                        "discovery_method": "api",
                    },
                    {
                        "name": "Paused Feed",
                        "region": "Türkiye",
                        "language": "tr",
                        "kind": "official",
                        "homepage": "https://example.org/paused",
                        "topics": ["production"],
                        "status": "manual_review",
                        "enabled": False,
                        "discovery_method": "list",
                    },
                ]
            ),
            encoding="utf-8",
        )
        return db_path, sources_path

    def test_home_renders_all_seven_screens_and_editorial(self):
        res = _req("GET", "/", token=None)
        self.assertEqual(res.status_code, 200)
        for title in (
            "Genel Bakış",
            "Dünyadan",
            "Küresel Kaynak Haritası",
            "İklim / Erken Uyarı",
            "Üretim / Piyasa",
            "Araştırma / Teknoloji",
            "Sistem Sağlığı",
            "Editoryal Kuyruk",
        ):
            self.assertIn(title, res.text)
        self.assertIn("/api/panel/overview", res.text)
        self.assertNotIn(ADMIN, res.text)

    def test_panel_endpoints_require_auth(self):
        with patch.dict(os.environ, {"ADMIN_TOKEN": ADMIN, "ALLOW_LEGACY_ADMIN_TOKEN": "1"}, clear=False):
            for path in (
                "/api/panel/overview",
                "/api/panel/dunyadan",
                "/api/panel/sources",
                "/api/panel/climate",
                "/api/panel/markets",
                "/api/panel/research",
                "/api/panel/system-health",
            ):
                self.assertEqual(_req("GET", path, token=None).status_code, 401)
                self.assertEqual(_req("GET", path, token="wrong").status_code, 401)

    def test_empty_state_when_db_and_files_missing(self):
        with tempfile.TemporaryDirectory() as td:
            empty_dir = Path(td) / "missing-archive"
            missing_sources = Path(td) / "missing-sources.json"
            env = {
                "ADMIN_TOKEN": ADMIN, "ALLOW_LEGACY_ADMIN_TOKEN": "1",
                "AGROENGINE_ARCHIVE_DIR": str(empty_dir),
                "AGROENGINE_RESEARCH_DB": "",
                "AGROENGINE_GLOBAL_SOURCES": str(missing_sources),
                "MZA_ARCHIVE_SNAPSHOT": "",
            }
            with patch.dict(os.environ, env, clear=False):
                h = _req("GET", "/health", token=None)
                self.assertEqual(h.status_code, 200)
                self.assertEqual(h.json()["status"], "ok")
                self.assertFalse(h.json()["readiness"]["research_db_exists"])

                for path in (
                    "/api/panel/overview",
                    "/api/panel/dunyadan",
                    "/api/panel/sources",
                    "/api/panel/climate",
                    "/api/panel/markets",
                    "/api/panel/research",
                    "/api/panel/system-health",
                ):
                    r = _req("GET", path)
                    self.assertEqual(r.status_code, 200, path)
                    data = r.json()
                    self.assertEqual(data["source_mode"], "real_backend")
                    self.assertFalse(data["has_data"], path)
                    self.assertIn("Veri yok", data["message"])
                    if "items" in data:
                        self.assertEqual(data["items"], [])
                        self.assertEqual(data["total"], 0)

    def test_populated_panel_endpoints_filters_and_pagination(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            db_path, sources_path = self._seed_fixture(root)
            env = {
                "ADMIN_TOKEN": ADMIN, "ALLOW_LEGACY_ADMIN_TOKEN": "1",
                "AGROENGINE_ARCHIVE_DIR": str(root),
                "AGROENGINE_RESEARCH_DB": "",
                "AGROENGINE_GLOBAL_SOURCES": str(sources_path),
                "MZA_ARCHIVE_SNAPSHOT": str(db_path),
            }
            with patch.dict(os.environ, env, clear=False):
                ov = _req("GET", "/api/panel/overview").json()
                self.assertTrue(ov["has_data"])
                self.assertEqual(ov["total_sources"], 3)
                self.assertEqual(ov["active_sources"], 2)
                self.assertEqual(ov["failed_sources"], 1)
                self.assertGreaterEqual(ov["collected_records"], 6)
                self.assertTrue(ov["mza_snapshot"]["ready"])

                dun = _req("GET", "/api/panel/dunyadan?verified_only=true&limit=1&offset=0").json()
                self.assertTrue(dun["has_data"])
                self.assertEqual(dun["total"], 2)
                self.assertEqual(len(dun["items"]), 1)

                src_all = _req("GET", "/api/panel/sources").json()
                self.assertEqual(src_all["summary"]["total"], 3)
                self.assertEqual(src_all["summary"]["failed"], 1)
                src_fail = _req("GET", "/api/panel/sources?status=failed").json()
                self.assertEqual(src_fail["total"], 1)
                self.assertEqual(src_fail["items"][0]["name"], "Broken Feed")

                cli = _req("GET", "/api/panel/climate?region=Adana").json()
                self.assertTrue(cli["has_data"])
                self.assertEqual(cli["total"], 1)
                self.assertEqual(cli["items"][0]["indicator"], "zirai_don_riski")

                mkt = _req("GET", "/api/panel/markets?product=süt").json()
                self.assertTrue(mkt["has_data"])
                self.assertEqual(mkt["total"], 1)
                self.assertEqual(mkt["items"][0]["category"], "hayvancılık")

                res = _req("GET", "/api/panel/research?q=sulama").json()
                self.assertTrue(res["has_data"])
                self.assertEqual(res["total"], 1)

                sh = _req("GET", "/api/panel/system-health").json()
                self.assertTrue(sh["has_data"])
                self.assertEqual(sh["api_status"], "ok")
                self.assertEqual(sh["error_rate"], 0.0)
                self.assertEqual(sh["gaps_registry"]["count"], 2)
                self.assertEqual(sh["resources"]["ram_mb"], 512)
                self.assertTrue(sh["mza_snapshot"]["ready"])


    def test_timestamp_columns_do_not_break_climate_and_markets(self):
        """Yerel canlı test (21 Aralık 2026): gerçek arşivde TIMESTAMP sütunu json.dumps'ı kırıyor, ekran 500 veriyordu."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            db_path = root / "research.duckdb"
            with open_archive_db(db_path, read_only=False) as db:
                db.execute(
                    "CREATE TABLE indicator_observations (indicator VARCHAR, region VARCHAR, value DOUBLE, "
                    "unit VARCHAR, observed_at TIMESTAMP, source VARCHAR, last_seen TIMESTAMP)"
                )
                db.execute(
                    "INSERT INTO indicator_observations VALUES ('zirai_don_riski','Adana',-2.5,'C',"
                    "TIMESTAMP '2026-12-19 06:00:00','ERA5-Land',TIMESTAMP '2026-12-21 09:00:00')"
                )
                db.execute(
                    "CREATE TABLE open_data_records (dataset VARCHAR, title VARCHAR, value DOUBLE, fetched_at TIMESTAMP)"
                )
                db.execute(
                    "INSERT INTO open_data_records VALUES ('borsa','Adana pamuk fiyat yağış',31.5,TIMESTAMP '2026-12-20 12:00:00')"
                )
            env = {"ADMIN_TOKEN": ADMIN, "ALLOW_LEGACY_ADMIN_TOKEN": "1", "AGROENGINE_ARCHIVE_DIR": str(root), "AGROENGINE_RESEARCH_DB": ""}
            with patch.dict(os.environ, env, clear=False):
                for yol in ("/api/panel/climate", "/api/panel/markets", "/api/panel/research", "/api/panel/overview"):
                    r = _req("GET", yol)
                    self.assertEqual(r.status_code, 200, f"{yol}: {r.text[:200]}")
                iklim = _req("GET", "/api/panel/climate").json()
                self.assertTrue(iklim["has_data"])
                self.assertIn("2026-12-19", iklim["items"][0]["observed_at"])

    def test_corrupt_db_handled_without_500(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "research.duckdb").write_bytes(b"NOT_A_VALID_DUCKDB_FILE")
            env = {
                "ADMIN_TOKEN": ADMIN, "ALLOW_LEGACY_ADMIN_TOKEN": "1",
                "AGROENGINE_ARCHIVE_DIR": str(root),
                "AGROENGINE_RESEARCH_DB": "",
                "AGROENGINE_GLOBAL_SOURCES": str(root / "missing-sources.json"),
                "MZA_ARCHIVE_SNAPSHOT": "",
            }
            with patch.dict(os.environ, env, clear=False):
                for path in (
                    "/api/panel/overview",
                    "/api/panel/dunyadan",
                    "/api/panel/climate",
                    "/api/panel/markets",
                    "/api/panel/research",
                    "/api/panel/system-health",
                ):
                    r = _req("GET", path)
                    self.assertEqual(r.status_code, 200, path)
                    self.assertEqual(r.json()["source_mode"], "real_backend")


if __name__ == "__main__":
    unittest.main()


def test_dashboard_fmttime_reads_compact_server_timestamps():
    """Yerel canlı test (21 Aralık 2026): server_runs.ts '20261221T081811Z' biçiminde; panel 'Invalid Date' gösteriyordu."""
    import re
    import shutil
    import subprocess

    import pytest

    node = shutil.which("node")
    if not node:
        pytest.skip("node yok")
    html = (Path(__file__).resolve().parents[1] / "app/dashboard.html").read_text(encoding="utf-8")
    fn = re.search(r"function fmtTime\(iso\) \{.*?\n\}", html, re.S).group(0)
    kod = fn + "\nfor (const v of ['20261221T081811Z','2026-12-21T08:18:11Z','bozuk',''])" \
                "console.log(fmtTime(v));"
    cikti = subprocess.run([node, "-e", kod], capture_output=True, text=True, check=True).stdout.splitlines()
    assert "Invalid Date" not in "\n".join(cikti)
    assert cikti[0] == cikti[1] and cikti[0].endswith("TSİ") and "11:18:11" in cikti[0]
    assert cikti[2] == "bozuk" and cikti[3] == "Veri yok"


def test_get_sources_keeps_latest_status_case_insensitively_beyond_1000(tmp_path, monkeypatch):
    import duckdb
    from app import panel_backend

    db_path = tmp_path / "research.duckdb"
    with duckdb.connect(str(db_path)) as db:
        db.execute("CREATE TABLE server_source_status (ts VARCHAR, name VARCHAR, status VARCHAR, error VARCHAR, items INTEGER)")
        rows = [("20261221T140000Z", f"Source {i}", "ok", "", 1) for i in range(1100)]
        # Newer run has Source 0 as ok, older run had Source 0 as failed
        rows.append(("20261221T120000Z", "Source 0", "failed", "HTTP Error 429", 0))
        db.executemany("INSERT INTO server_source_status VALUES (?,?,?,?,?)", rows)

    sources_path = tmp_path / "global_sources.json"
    sources_path.write_text(
        json.dumps(
            [
                {
                    "name": f"Source {i}",
                    "region": "Dünya",
                    "language": "en",
                    "kind": "official",
                    "homepage": f"https://example{i}.org/",
                    "topics": ["crops"],
                    "status": "ok",
                    "feed_url": f"https://example{i}.org/feed",
                    "enabled": True,
                }
                for i in range(1100)
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("AGROENGINE_ARCHIVE_DIR", str(tmp_path))
    monkeypatch.setenv("AGROENGINE_RESEARCH_DB", str(db_path))
    monkeypatch.setenv("AGROENGINE_GLOBAL_SOURCES", str(sources_path))

    res = panel_backend.get_sources(limit=10)
    assert res["summary"]["failed"] == 0
    assert res["summary"]["active"] == 1100
