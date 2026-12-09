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
    assert kept[0]["note"] == "ad eşlemesi editör yorumu"


def test_editor_groups_are_small_and_single_product():
    rows = [_row(province=p) for p in zd.load()["ek1"][:23]]
    groups = zd.editor_groups(zd.candidates(rows)[0])
    assert [len(g) for g in groups] == [10, 10, 3]
    assert all(len({r["ek2_product"] for r in g}) == 1 for g in groups)


def test_real_medas_reproduces_744():
    got = zd.classify(zd.medas_results())
    kept, dropped, unexplained = got["k2"], got["il_disi"], got["don_ile_aciklanamaz"]
    assert len(kept) + len(unexplained) == 744  # Ek-1/Ek-2 süzmesi editör taslağıyla aynı
    assert len(kept) == 722 and len(unexplained) == 22
    assert sorted((r["province"], r["product_name"]) for r in dropped) == [
        ("Erzurum", "Elma (Granny Smith)"), ("Hakkari", "Kurutmalık Üzüm, Çekirdekli"), ("Kars", "Erik"),
        ("Siirt", "Şeftali"), ("Şırnak", "Şaraplık Üzümler")]
    assert sum(r["editor_choice"] for r in kept) == 2  # Osmaniye limon: üretim ve verim
    from collections import Counter
    assert {r["event_fit"] for r in kept} == {zd.FIT_OK}
    assert Counter(r["event_fit"] for r in unexplained) == {zd.FIT_UP: 9, zd.FIT_METRIC: 13}
    assert all(r["status"] == zd.UNEXPLAINED and zd.UNEXPLAINED in r["note"] for r in unexplained)


def test_event_fit_marks_increases_and_tree_counts():
    assert zd.event_fit("crop_yield", "yıldan yıla oran 0.22 (227 → 50)") == zd.FIT_OK
    assert zd.event_fit("crop_production", "yıldan yıla oran 3.40 (10 → 34)") == zd.FIT_UP
    assert zd.event_fit("bearing_trees", "yıldan yıla oran 0.10") == zd.FIT_METRIC


def _comment(body, login="mefistotales-cell", stamp="2026-12-10T10:00:00Z"):
    return {"body": body, "user": {"login": login, "type": "User"}, "author_association": "OWNER",
            "created_at": stamp, "html_url": "https://example.org/c"}


def test_group_comments_are_never_read_as_decisions():
    groups = zd.numbered_groups(zd.candidates([_row(province=p) for p in zd.load()["ek1"][:12]])[0])
    assert [g["id"] for g in groups] == ["kayisi-01", "kayisi-02"]
    own = [_comment(zd.render_group(g)) for g in groups] + [_comment(zd.render_issue(zd.load(), groups))]
    assert zd.decisions_from_comments(own, groups) == []


def test_editor_first_line_decides_and_later_wins():
    groups = zd.numbered_groups(zd.candidates([_row(province=p) for p in zd.load()["ek1"][:3]])[0])
    key = groups[0]["rows"][0]["key"]
    comments = [_comment("k2-kabul: grup:kayisi-01", stamp="2026-12-10T10:00:00Z"),
                _comment(f"k2-ret: `{key}` ilçe düzeyinde kanıt yok", stamp="2026-12-10T11:00:00Z"),
                _comment("k2-ret: grup:kayisi-01", stamp="2026-12-10T12:00:00Z"),  # nedensiz ret okunmaz
                _comment("k2-kabul: grup:yok-99"),
                _comment("açıklama\nk2-ret: grup:kayisi-01 neden"),  # ilk satır değil
                _comment("k2-kabul: grup:kayisi-01", login="baskasi")]
    got = {d["key"]: d for d in zd.decisions_from_comments(comments, groups)}
    assert len(got) == 3 and got[key]["verdict"] == "k2-ret" and got[key]["reason"] == "ilçe düzeyinde kanıt yok"
    assert sum(d["verdict"] == "k2-kabul" for d in got.values()) == 2


def test_ek2_costs_are_support_basis_not_production_cost():
    from app.cost_discovery import NOT_COST
    report = zd.cost_report()
    values = report["values"]
    assert len(values) == 16 and all(v["item"] == "support" and v["unit"] == "TL/da" for v in values)
    assert "support" in NOT_COST and all(zd.COST_LABEL in v["label"] for v in values)
    by = {v["products"][0]: v["value"] for v in values}
    assert by["Fındık"] == "4200" and by["Kiraz"] == "6500" and by["Şeftali/ Nektarin"] == "6500"
    assert report["publish_enabled"] is False


def test_increase_or_tree_count_never_enters_frost_candidates():
    rows = [_row(), _row(province="Konya", metric="crop_yield"),
            {**_row(province="Niğde"), "reason": "yıldan yıla oran 3.40 (10 → 34)"},
            {**_row(province="Kayseri", metric="bearing_trees"), "unit": "Adet Sayısı"},
            {**_row(province="Sivas", metric="bearing_trees"), "unit": "Adet Sayısı", "reason": "yıldan yıla oran 5.0"}]
    got = zd.classify(rows)
    assert sorted(r["province"] for r in got["k2"]) == ["Konya", "Malatya"]
    assert sorted(r["province"] for r in got["don_ile_aciklanamaz"]) == ["Kayseri", "Niğde", "Sivas"]
    assert all(r["counts_toward_numeric_target"] is False for r in got["don_ile_aciklanamaz"])
