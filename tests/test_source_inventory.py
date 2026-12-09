"""Aşama 1 kaynak envanteri (config/source_inventory.json) tutarlılık sınamaları. Ağa çıkmaz."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from source_inventory_render import OUT, render  # noqa: E402

TIER1 = {"nasa-power", "copernicus-agera5", "faostat", "feedipedia", "ilri", "agris", "cordis", "cgiar"}
NAME_KEYED = {"global_sources", "source_candidates"}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def inventory():
    return load(ROOT / "config/source_inventory.json")


def catalog_keys(catalog):
    data = load(ROOT / "config" / f"{catalog}.json")
    if catalog == "global_sources":
        return {x["name"] for x in data}
    if catalog == "source_candidates":
        return {x["name"] for x in data["candidates"]}
    return {x["id"] for x in data["sources"]}


def test_ids_unique(inventory):
    ids = [s["id"] for s in inventory["kaynaklar"]]
    assert len(ids) == len(set(ids))


def test_publication_off(inventory):
    assert inventory["publish_enabled"] is False


def test_tier1_is_exactly_editor_priority(inventory):
    assert {s["id"] for s in inventory["kaynaklar"] if s["oncelik"] == 1} == TIER1


def test_main_layer_listed(inventory):
    for s in inventory["kaynaklar"]:
        assert s["ana_katman"] in s["katmanlar"], s["id"]


def test_catalog_status_matches_references(inventory):
    for s in inventory["kaynaklar"]:
        refs = s["katalog_kayitlari"]
        if s["katalog_durumu"] == "yeni":
            assert refs == [], s["id"]
        else:
            assert refs, s["id"]


def test_catalog_references_exist(inventory):
    cache = {}
    for s in inventory["kaynaklar"]:
        for ref in s["katalog_kayitlari"] + s.get("ilgili_kayitlar", []):
            catalog, key = ref.split(":", 1)
            if catalog == "kod":
                assert (ROOT / key).exists(), (s["id"], ref)
                continue
            if catalog not in cache:
                cache[catalog] = catalog_keys(catalog)
            assert key in cache[catalog], (s["id"], ref)


def test_verified_license_has_evidence(inventory):
    for s in inventory["kaynaklar"]:
        if s["lisans_durumu"] == "dogrulandi":
            assert s["kanit"], s["id"]


def test_blocked_or_unreachable_in_gap_atlas(inventory):
    for s in inventory["kaynaklar"]:
        if s["robots"]["durum"] in {"engelli", "erisilemedi"}:
            assert s["bosluk_atlasi"]["var"], s["id"]
        if s["bosluk_atlasi"]["var"]:
            assert s["bosluk_atlasi"]["neden"].strip(), s["id"]


def test_no_server_word_in_turkish_outputs():
    for path in (ROOT / "config/source_inventory.json", OUT):
        assert "server" not in path.read_text(encoding="utf-8").lower(), path.name


def test_document_is_generated_and_current(inventory):
    assert OUT.exists()
    assert OUT.read_text(encoding="utf-8") == render(inventory)


def test_document_starts_with_tier1(inventory):
    text = OUT.read_text(encoding="utf-8")
    tier1 = text.index("1. Birinci öncelik")
    tier2 = text.index("2. İkinci öncelik")
    tier3 = text.index("3. Diğer kaynaklar")
    assert tier1 < tier2 < tier3
    for sid in TIER1:
        pos = text.index(f"(`{sid}`)")
        assert tier1 < pos < tier2, sid


def by_id(inventory, sid):
    return next(s for s in inventory["kaynaklar"] if s["id"] == sid)


def test_feedipedia_editor_decision_non_commercial(inventory):
    karar = by_id(inventory, "feedipedia")["editor_karari"]["karar"]
    assert "ticari değildir" in karar
    assert "Crawl-delay: 10" in karar


def test_agera5_licensed_api_use_approved_and_active(inventory):
    src = by_id(inventory, "copernicus-agera5")
    ek = src["editor_karari"]
    assert ek["durum"] == "aktif" and ek["kaynak"] == "editör iletisi t1219u"
    assert "editör kararı 2026-12-09 11:11: robots /api/ tarayıcılar içindir, lisanslı API kullanımı onaylandı" in ek["karar"]
    assert src["aktivasyon"]["durum"] == "aktif" and src["aktivasyon"]["son_basarili_cekim"]
    nasa = by_id(inventory, "nasa-power")  # karar yalnız AgERA5 için; NASA POWER robots /api/ yasağı nedeniyle bekliyor
    assert nasa["robots"]["durum"] == "kismen" and nasa["aktivasyon"]["durum"] == "bekliyor"


def test_no_credentials_in_inventory():
    text = (ROOT / "config/source_inventory.json").read_text(encoding="utf-8").lower()
    for word in ("password", "parola", "api_key", "token=", "secret"):
        assert word not in text, word


def test_dsi_alternative_route_without_petition(inventory):
    dsi = by_id(inventory, "dsi")
    assert dsi["erisim_durumu"] == "kısmen alternatif kaynakla karşılanıyor"
    assert "bilgi edinme başvurusu yapılmayacak" in dsi["editor_karari"]["karar"]
    alts = dsi["alternatif_kaynaklar"]
    ids = {s["id"] for s in inventory["kaynaklar"]}
    for alt in alts:
        assert alt["envanter_kaydi"] is None or alt["envanter_kaydi"] in ids, alt["kaynak"]
    # köken türleri ayrı tutulur: ölçüm/istatistik ile model ve uydu karışmaz
    kinds = {alt["koken_turu"] for alt in alts}
    assert "resmi_istatistik" in kinds and "model" in kinds and "uydu_tahmini" in kinds
    assert "Başvuru taslağı hazırlanmadı" in dsi["editor_karari"]["karar"]




def test_activation_status_consistent(inventory):
    for s in inventory["kaynaklar"]:
        ak = s.get("aktivasyon")
        if not ak:
            continue
        assert (ak["durum"] == "aktif") == bool(ak.get("son_basarili_cekim")), s["id"]
        assert ak["baglayici"].startswith("app."), s["id"]
