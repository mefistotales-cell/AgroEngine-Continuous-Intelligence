import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import provider_check as pc  # noqa: E402


def test_check_reports_ok_and_errors_without_content():
    assert pc.check("x", lambda p, s: json.dumps({"ok": True}))["ok"]
    bad = pc.check("y", lambda p, s: (_ for _ in ()).throw(RuntimeError("HTTP 401 invalid key")))
    assert not bad["ok"] and "401" in bad["result"]
    assert pc.check("z", lambda p, s: "merhaba")["ok"] is False
