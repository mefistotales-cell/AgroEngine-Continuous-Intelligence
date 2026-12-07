import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import golden_eval as ge  # noqa: E402


def test_golden_set_passes_thresholds(capsys):
    assert ge.main([]) == 0
    assert capsys.readouterr().out.count("GOLDEN ") == 3


def test_regression_is_detected(tmp_path):
    golden = json.loads((ROOT / "config/golden_set.json").read_text(encoding="utf-8"))
    golden["topic"] = [{"title": "Gübre fiyatları", "expected": "livestock"}]
    golden["draft_check"][0]["expected"] = ["Kaynaksız sayı"]
    path = tmp_path / "g.json"
    path.write_text(json.dumps(golden, ensure_ascii=False), encoding="utf-8")
    assert ge.main(["--golden", str(path)]) == 1
