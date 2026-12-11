"""docs/MOTOR_ENVANTERI.md, kod denetiminden üretilir; elle düzenlenmiş veya eskimiş olmamalı."""
import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("jsonschema")
ROOT = Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location("motor_envanteri", ROOT / "scripts" / "motor_envanteri.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_inventory_doc_is_regenerated_from_code():
    from app import engine_registry as er
    mod = _script()
    reg = er.registry(ROOT / "config" / "engines.json")
    expected = mod.render(er.code_audit(ROOT, reg), reg)
    assert (ROOT / "docs" / "MOTOR_ENVANTERI.md").read_text(encoding="utf-8") == expected, \
        "python scripts/motor_envanteri.py ile yeniden üretin"


def test_inventory_doc_keeps_measured_and_unmeasured_apart():
    text = (ROOT / "docs" / "MOTOR_ENVANTERI.md").read_text(encoding="utf-8")
    assert "ölçülmedi" in text.lower() or "ölçüm dışı" in text.lower()
    for layer in __import__("app.engine_registry", fromlist=["LAYERS"]).LAYERS:
        assert layer in text
