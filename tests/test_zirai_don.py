"""2025 zirai don K2 adayları: resmî Ek-1/Ek-2 ile yeniden üretim, sayısal hedefe sayılmama, il düzeyi."""
import copy

import pytest

from app import zirai_don as zd
from app.consistency import JUMP


def _row(province="Malatya", name="Kayısı", year="2025", status=JUMP, metric="crop_production"):
    return {"status": status, "source": "TÜİK MEDAS", "province": province, "product_code": "x", "product_name": name,
            "year": year, "metric": metric, "unit": "Ton", "reason": "yıldan yıla oran 0.10"}


def test_config_has_official_source_and_threshold():
    cfg = zd.load()
    assert zd.problems(cfg) == []
    assert cfg["source"]["decision_number"] == 10396 and cfg["source"]["rg_number"] == 33017
    assert cfg["event"]["damage_threshold_percent"] == 20  # Madde 1 ve 3: %20 ve üzeri
    assert "Zerdali" in cfg["not_in_ek2"]


def test_k2_candidate_never_counts_toward_numeric_target():
    kept, _ = zd.candidates([_row()])
    assert kept[0]["status"] == zd.STATUS and kept[0]["counts_toward_numeric_target"] is False
    cfg = copy.deepcopy(zd.load())
    cfg["counts_toward_numeric_target"] = True
    with pytest.raises(ValueError):
        zd.candidates([_row()], cfg)


def test_filter_steps_and_il_level():
    rows = [_row(), _row(year="2024"), _row(status="eşleşti ve tutarlı"), _row(name="Zerdali"),
            _row(province="Kars", name="Erik"), _row(province="Yeşilyurt")]  # ilçe adı il yerine geçmez
    kept, dropped = zd.candidates(rows)
    assert [(r["province"], r["product_name"]) for r in kept] == [("Malatya", "Kayısı")]
    assert [r["province"] for r in dropped] == ["Kars", "Yeşilyurt"]
    assert kept[0]["match_level"] == "il"


def test_lemon_is_an_editor_choice_not_an_automatic_match():
    kept, _ = zd.candidates([_row(province="Osmaniye", name="Limon Ve Misket Limonu")])
    assert kept[0]["ek2_product"] == "Limon" and kept[0]["editor_choice"] is True


def test_editor_groups_are_small_and_single_product():
    rows = [_row(province=p) for p in zd.load()["ek1"][:23]]
    groups = zd.editor_groups(zd.candidates(rows)[0])
    assert [len(g) for g in groups] == [10, 10, 3]
    assert all(len({r["ek2_product"] for r in g}) == 1 for g in groups)


def test_real_medas_reproduces_744():
    kept, dropped = zd.candidates(zd.medas_results())
    assert len(kept) == 744
    assert sorted((r["province"], r["product_name"]) for r in dropped) == [
        ("Erzurum", "Elma (Granny Smith)"), ("Hakkari", "Kurutmalık Üzüm, Çekirdekli"), ("Kars", "Erik"),
        ("Siirt", "Şeftali"), ("Şırnak", "Şaraplık Üzümler")]
    assert sum(r["editor_choice"] for r in kept) == 2  # Osmaniye limon: üretim ve verim
