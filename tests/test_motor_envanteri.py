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
    """Belge koddan üretilmiş bir anlık görüntüdür: üretim belirlenimci, bölüm yapısı güncel üretimle aynı.

    Satır satır eşitlik aranmaz: bundan sonra kod değiştiren her birleştirme ana dalı kırardı. Sayılar
    `python scripts/motor_envanteri.py` ile yenilenir; sistem sağlığı adımına bağlanması dondurma sonrasıdır.
    """
    from app import engine_registry as er
    mod = _script()
    reg = er.registry(ROOT / "config" / "engines.json")
    expected = mod.render(er.code_audit(ROOT, reg), reg)
    assert expected == mod.render(er.code_audit(ROOT, reg), reg)
    text = (ROOT / "docs" / "MOTOR_ENVANTERI.md").read_text(encoding="utf-8")

    def basliklar(t):
        return [x for x in t.splitlines() if x.startswith("#")]
    assert basliklar(text) == basliklar(expected), "python scripts/motor_envanteri.py ile yeniden üretin"


def test_inventory_doc_keeps_measured_and_unmeasured_apart():
    text = (ROOT / "docs" / "MOTOR_ENVANTERI.md").read_text(encoding="utf-8")
    assert "ölçülmedi" in text.lower() or "ölçüm dışı" in text.lower()
    for layer in __import__("app.engine_registry", fromlist=["LAYERS"]).LAYERS:
        assert layer in text


def test_modules_md_comparison_finds_unmentioned_and_codeless(tmp_path):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "config").mkdir()
    (tmp_path / "scripts" / "betik.py").write_text("", encoding="utf-8")
    (tmp_path / "MODULES.md").write_text("| Modül | Katkı |\n|---|---|\n| alfa / betik | x |\n| hayalet | `beta` anılır |\n",
                                         encoding="utf-8")
    mods = {"alfa": {}, "comparison.beta": {}, "gama": {}}
    anilmayan, kodsuz = _script().modules_md(mods, root=tmp_path)
    assert anilmayan == ["gama"]
    assert kodsuz == ["hayalet"]
