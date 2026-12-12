"""Saha denemeleri ortak hazineye 'research' kaydı olarak girer; silinen değer yazılmaz, bozuk dosya bilgi adımını durdurmaz."""
import csv

from app import knowledge as kn


def test_trials_file_has_sourced_rows_and_unique_ids():
    with open(kn.FIELD_TRIAL_FILE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 15
    assert len({r["deneme_id"] for r in rows}) == 15
    assert all(r["kaynak_url"].startswith("https://") for r in rows)


def test_trials_become_research_entries_with_literal_values():
    entries = kn.from_field_trials()
    keys = {e["key"] for e in entries}
    assert len(entries) == 13  # DEN-004 ve DEN-008'de iki değer de makalede bulunamadı, silindi
    assert "saha-denemesi:DEN-004" not in keys and "saha-denemesi:DEN-008" not in keys
    e = next(x for x in entries if x["key"] == "saha-denemesi:DEN-001")
    assert e["kind"] == "research" and e["origin"] == "curated"
    assert e["payload"]["control"] == "51.25" and e["payload"]["treatment"] == "11.85" and e["payload"]["unit"] == "L/ha"
    assert e["sources"] == ["https://dergipark.org.tr/tr/pub/tbbbd/article/960335"]
    # silinen kontrol değeri boş kalır, uydurulmaz
    d12 = next(x for x in entries if x["key"] == "saha-denemesi:DEN-012")
    assert d12["payload"]["control"] is None and "kaynakta yok" in d12["payload"]["finding"]


def test_trials_store_once_and_never_block(tmp_path):
    db = tmp_path / "h.duckdb"
    assert kn.store(db, kn.from_field_trials(), "2026-12-12")["added_versions"] == 13
    assert kn.store(db, kn.from_field_trials(), "2026-12-13")["added_versions"] == 0
    bad = tmp_path / "bad.csv"
    bad.write_text("deneme_id\nX\n", encoding="utf-8")
    assert kn.from_field_trials(bad) == [] and kn.from_field_trials(tmp_path / "yok.csv") == []
