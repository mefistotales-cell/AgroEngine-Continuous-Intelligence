import asyncio
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from app import mza_read_api
from app.consistency import open_archive_db
from tests.fixture_schema import KNOWLEDGE_DDL, LEDGER_DDL

TOKEN = "a" * 44


class _Resp:
    def __init__(self, status_code: int, headers: dict[str, str], body: bytes):
        self.status_code = status_code
        self.headers = headers
        self.body = body
        self.text = body.decode("utf-8", errors="replace")

    def json(self):
        return json.loads(self.text)


def _asgi_request(app, method: str, target: str, headers: list[tuple[str, str]] | None = None) -> _Resp:
    parsed = urlsplit(target)
    raw_headers = [(k.lower().encode("latin-1"), v.encode("latin-1")) for k, v in (headers or [])]
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": parsed.path,
        "raw_path": parsed.path.encode("ascii"),
        "query_string": parsed.query.encode("ascii"),
        "headers": raw_headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8788),
    }
    state = {"status": 500, "headers": {}, "body": bytearray()}

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        if msg["type"] == "http.response.start":
            state["status"] = msg["status"]
            state["headers"] = {
                k.decode("latin-1").lower(): v.decode("latin-1") for k, v in msg.get("headers", [])
            }
        elif msg["type"] == "http.response.body":
            state["body"].extend(msg.get("body", b""))

    asyncio.run(app(scope, receive, send))
    return _Resp(state["status"], state["headers"], bytes(state["body"]))


class ReadBridgeTests(unittest.TestCase):
    def get(self, target: str, headers=None) -> _Resp:
        return _asgi_request(mza_read_api.app, "GET", target, headers)

    def test_auth(self):
        with patch.dict(os.environ, {"MZA_READ_TOKEN": TOKEN}, clear=False):
            self.assertEqual(self.get("/v1/engines").status_code, 401)
            self.assertEqual(self.get("/v1/engines", [("X-MZA-Token", "wrong")]).status_code, 401)
            res = self.get("/v1/engines", [("X-MZA-Token", TOKEN)])
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()["mode"], "registry_not_live_health")
            self.assertEqual(res.headers.get("x-content-type-options"), "nosniff")
            self.assertEqual(res.headers.get("cache-control"), "no-store")

    def test_bearer_and_fail_closed_tokens(self):
        with patch.dict(os.environ, {"MZA_READ_TOKEN": TOKEN}, clear=False):
            res = self.get("/v1/engines", [("Authorization", f"Bearer {TOKEN}")])
            self.assertEqual(res.status_code, 200)
            self.assertEqual(
                self.get("/v1/engines", [("Authorization", f"Basic {TOKEN}")]).status_code,
                401,
            )
            self.assertEqual(
                self.get(f"/v1/engines?token={TOKEN}", [("X-MZA-Token", TOKEN)]).status_code,
                401,
            )
            self.assertEqual(
                self.get(
                    "/v1/engines",
                    [("X-MZA-Token", TOKEN), ("Authorization", f"Bearer {TOKEN}")],
                ).status_code,
                401,
            )
            self.assertEqual(
                self.get("/v1/engines", [("X-MZA-Token", TOKEN), ("X-MZA-Token", TOKEN)]).status_code,
                401,
            )
        for bad in ("", "short", "a" * 39, ("a" * 20) + " " + ("b" * 20)):
            with patch.dict(os.environ, {"MZA_READ_TOKEN": bad}, clear=False):
                self.assertEqual(
                    self.get("/v1/engines", [("X-MZA-Token", bad or TOKEN)]).status_code,
                    401,
                )

    def test_methods_and_bind_and_query_hardening(self):
        with patch.dict(os.environ, {"MZA_READ_TOKEN": TOKEN}, clear=False):
            self.assertEqual(
                _asgi_request(mza_read_api.app, "POST", "/v1/engines", [("X-MZA-Token", TOKEN)]).status_code,
                405,
            )
            self.assertEqual(self.get("/docs", [("X-MZA-Token", TOKEN)]).status_code, 404)
            self.assertEqual(self.get("/v1/engines?extra=1", [("X-MZA-Token", TOKEN)]).status_code, 422)
            self.assertEqual(
                self.get("/v1/knowledge?q=..%2Fetc&limit=5", [("X-MZA-Token", TOKEN)]).status_code,
                422,
            )
            self.assertEqual(
                self.get("/v1/knowledge?q=sulama&limit=25", [("X-MZA-Token", TOKEN)]).status_code,
                422,
            )
            self.assertEqual(
                self.get("/v1/knowledge?q=sulama&extra=1", [("X-MZA-Token", TOKEN)]).status_code,
                422,
            )
        self.assertEqual(mza_read_api.resolve_bind(), ("127.0.0.1", 8788))
        with self.assertRaises(ValueError):
            mza_read_api.resolve_bind("0.0.0.0", 8788)

    def test_missing_and_symlink_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            real_file = Path(tmp) / "real.duckdb"
            real_file.write_bytes(b"")
            link = Path(tmp) / "link.duckdb"
            link.symlink_to(real_file)
            for bad_path in ("/tmp/does-not-exist-mza.duckdb", "relative/path.duckdb", str(link)):
                with patch.dict(
                    os.environ,
                    {"MZA_READ_TOKEN": TOKEN, "MZA_ARCHIVE_SNAPSHOT": bad_path},
                    clear=False,
                ):
                    res = self.get("/v1/status", [("X-MZA-Token", TOKEN)])
                    self.assertEqual(res.status_code, 503)
                    self.assertNotIn(bad_path, res.text)

    def test_real_archive_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "snapshot.duckdb"
            with open_archive_db(path, read_only=False) as db:
                db.execute(KNOWLEDGE_DDL)
                db.execute(LEDGER_DDL)
                db.execute("CREATE TABLE IF NOT EXISTS server_runs (ts VARCHAR, status VARCHAR, news_items INT, code_version VARCHAR, resources JSON, received_at TIMESTAMP)")
                db.execute(
                    "INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)",
                    [
                        "research",
                        "damla-sulama",
                        "v1",
                        json.dumps({"title": "Damla sulama verimi", "finding": "Su tasarrufu"}),
                        json.dumps(["https://www.fao.org/land-water"]),
                        "science",
                        "2026-12-08",
                    ],
                )
                db.execute("INSERT INTO run_ledger VALUES (?,?,?,?)", ["r1", "2026-12-08T00:00:00Z", "{}", "[]"])
                db.execute(
                    "INSERT INTO server_runs VALUES (?,?,?,?,?,?)",
                    ["2026-12-08T00:00:00Z", "ok", 12, "abc123", "{}", "2026-12-08T00:05:00Z"],
                )
            with patch.dict(
                os.environ,
                {"MZA_READ_TOKEN": TOKEN, "MZA_ARCHIVE_SNAPSHOT": str(path)},
                clear=False,
            ):
                st = self.get("/v1/status", [("X-MZA-Token", TOKEN)])
                self.assertEqual(st.status_code, 200)
                self.assertEqual(st.json()["knowledge_versions"], 1)
                self.assertEqual(st.json()["last_server_run"]["news_items"], 12)
                found = self.get("/v1/knowledge?q=sulama&limit=3", [("X-MZA-Token", TOKEN)])
                self.assertEqual(found.status_code, 200)
                self.assertEqual(found.json()["results"][0]["key"], "damla-sulama")


if __name__ == "__main__":
    unittest.main()
