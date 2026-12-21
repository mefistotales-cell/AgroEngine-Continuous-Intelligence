"""Otonom giren-bilgi ve kaynak envanteri testleri."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

import duckdb
import jsonschema
import pytest

from app import auto_inventory, panel_backend
from app.engine_registry import LAYERS

REPO_ROOT = Path(__file__).resolve().parents[1]


def _write_json(path: Path, data: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _sample_sources(enabled_second: bool = True, extra: bool = False) -> dict:
    items = [
        {
            "id": "fao-news",
            "name": "FAO News",
            "kind": "official",
            "region": "Dünya",
            "topics": ["crops", "policy"],
            "discovery_method": "rss",
            "language": "en",
            "homepage": "https://www.fao.org",
            "enabled": True,
        },
        {
            "id": "tarim-haber",
            "name": "Tarım Haber",
            "kind": "media",
            "region": "Türkiye",
            "topics": ["market", "livestock"],
            "discovery_method": "api",
            "language": "tr",
            "homepage": "https://ornek-tarim.example.org",
            "enabled": enabled_second,
        },
    ]
    if extra:
        items.append(
            {
                "id": "yeni-enstitu",
                "name": "Yeni Enstitü",
                "kind": "research",
                "region": "Avrupa",
                "topics": ["science"],
                "discovery_method": "api",
                "language": "en",
                "homepage": "https://yeni-enstitu.example.org",
                "enabled": True,
            }
        )
    return {"sources": items}


def test_v2_katman_gecerli():
    assert auto_inventory.V2_KATMAN in LAYERS


def test_otomatik_siniflandirma_ve_tekillestirme(tmp_path: Path):
    src_path = _write_json(tmp_path / "global_sources.json", _sample_sources())
    ke_path = _write_json(
        tmp_path / "knowledge_entries.json",
        {
            "entries": [
                {
                    "kind": "research",
                    "key": "bugday-2026-adana",
                    "sources": ["https://doi.org/10.1234/bugday.2026"],
                    "payload": {
                        "subjects": ["wheat", "irrigation"],
                        "location": "Türkiye",
                        "year": 2026,
                        "finding": "Bu ham metin envantere kopyalanmamalıdır.",
                    },
                },
                # Aynı kayıt tekrar geliyor -> tekilleştirilmeli
                {
                    "kind": "research",
                    "key": "bugday-2026-adana",
                    "sources": ["https://doi.org/10.1234/bugday.2026"],
                    "payload": {"subjects": ["wheat", "irrigation"], "location": "Türkiye", "year": 2026},
                },
                # Maliyetlendirme kaydı -> dışlanmalı
                {
                    "kind": "production_cost",
                    "key": "yem-maliyeti-2026",
                    "payload": {"subject": "yem", "region": "Adana", "value": 12500},
                },
            ]
        },
    )
    run_out = tmp_path / "pilot-output"
    _write_json(
        run_out / "source-intake.json",
        {
            "candidates": [
                {
                    "id": "haber-1",
                    "source_id": "fao-news",
                    "url": "https://www.fao.org/news/story-1",
                    "region": "Dünya",
                    "topics": ["crops"],
                    "language": "en",
                    "published": "2026-12-21",
                    "body": "Ham haber içeriği saklanmaz",
                },
                {
                    "id": "haber-1",
                    "source_id": "fao-news",
                    "url": "https://www.fao.org/news/story-1",
                    "region": "Dünya",
                    "topics": ["crops"],
                    "language": "en",
                    "published": "2026-12-21",
                },
            ]
        },
    )
    rev_dir = tmp_path / "reviewed"
    _write_json(
        rev_dir / "abc12345.json",
        {
            "review_status": "reviewed",
            "prepared_by": "ali@ornek.com",
            "sources": [{"url": "https://www.cimmyt.org/news/test/"}],
            "region": "Afrika",
            "topics": ["maize"],
            "language": "en",
        },
    )

    # Salt okunur DuckDB arşivi
    db_path = tmp_path / "research.duckdb"
    con = duckdb.connect(str(db_path))
    con.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE)")
    con.execute(
        "INSERT INTO intake_versions VALUES (?, ?, ?, ?)",
        ["arsiv-1", "deadbeef12345678", json.dumps({"region": "Avrupa", "topics": ["soil"], "language": "de"}), "2026-12-20"],
    )
    con.close()

    snap = auto_inventory.build_auto_inventory(
        sources_path=src_path,
        archive_path=db_path,
        run_out=run_out,
        knowledge_file=ke_path,
        reviewed_dir=rev_dir,
    )
    auto_inventory.validate_snapshot(snap)

    assert snap["publish_enabled"] is False
    assert snap["pii_icermiyor"] is True
    assert snap["toplam_kaynak"] == 2
    assert snap["aktif_kaynak"] == 2
    assert snap["toplam_bilgi_kaydi"] == 4  # 1 knowledge + 1 intake_news + 1 reviewed + 1 archive (maliyet hariç)
    assert snap["tekillestirilen_tekrar"] == 2
    assert snap["delta"]["ilk_kosu"] is True

    # Ham metin veya PII/kişi bilgisi sızmadı
    raw_dump = json.dumps(snap, ensure_ascii=False)
    assert "kopyalanmamalıdır" not in raw_dump
    assert "Ham haber içeriği" not in raw_dump
    assert "ali@ornek.com" not in raw_dump
    assert "production_cost" not in raw_dump


def test_delta_hesabi_yeni_guncellenen_pasiflesen(tmp_path: Path):
    src_path = _write_json(tmp_path / "sources.json", _sample_sources(enabled_second=True, extra=False))
    extra_dir = tmp_path / "extra"
    _write_json(
        extra_dir / "batch.json",
        {
            "records": [
                {
                    "id": "kayit-1",
                    "record_type": "document",
                    "source_id": "tob",
                    "region": "Türkiye",
                    "topics": ["irrigation"],
                    "status": "active",
                    "ingested_at": "2026-12-20",
                },
                {
                    "id": "kayit-2",
                    "record_type": "document",
                    "source_id": "dsi",
                    "region": "Türkiye",
                    "topics": ["water"],
                    "status": "active",
                    "ingested_at": "2026-12-20",
                },
            ]
        },
    )

    out_json = tmp_path / "state" / "auto-inventory.json"
    snap1 = auto_inventory.build_auto_inventory(sources_path=src_path, extra_dirs=[extra_dir])
    auto_inventory.write_snapshot(snap1, out_json)
    assert out_json.is_file()
    assert not list(out_json.parent.glob("*.tmp.*"))

    # İkinci tur:
    # - 1 yeni kaynak (yeni-enstitu), 1 pasifleşen kaynak (tarim-haber enabled=False)
    # - kayit-1 güncellendi (topics değişti), kayit-2 silindi/pasifleşti, kayit-3 yeni eklendi
    _write_json(tmp_path / "sources.json", _sample_sources(enabled_second=False, extra=True))
    _write_json(
        extra_dir / "batch.json",
        {
            "records": [
                {
                    "id": "kayit-1",
                    "record_type": "document",
                    "source_id": "tob",
                    "region": "Türkiye",
                    "topics": ["irrigation", "drought"],
                    "status": "active",
                    "ingested_at": "2026-12-21",
                },
                {
                    "id": "kayit-3",
                    "record_type": "open_data",
                    "source_id": "tuik",
                    "region": "Türkiye",
                    "topics": ["crops"],
                    "status": "active",
                    "ingested_at": "2026-12-21",
                },
            ]
        },
    )

    snap2 = auto_inventory.build_auto_inventory(
        sources_path=src_path,
        extra_dirs=[extra_dir],
        previous_snapshot=snap1,
    )
    auto_inventory.write_snapshot(snap2, out_json)

    assert snap2["delta"]["ilk_kosu"] is False
    assert snap2["delta"]["kaynak_delta"] == {"yeni_eklenen": 1, "guncellenen": 0, "pasiflesen": 1}
    assert snap2["delta"]["bilgi_delta"] == {"yeni_eklenen": 1, "guncellenen": 1, "pasiflesen": 1}
    assert snap2["delta"]["yeni_eklenen"] == 2
    assert snap2["delta"]["guncellenen"] == 1
    assert snap2["delta"]["pasiflesen"] == 2


@pytest.mark.parametrize(
    "bad_value",
    [
        "kullanici@ornek.com",
        "+90 532 123 45 67",
        "ghp_abcdefghijklmnopqrstuvwxyz123456",
        "sk-1234567890abcdef1234",
        "TR33 0006 1005 1978 6457 8413 26",
        "/home/gizli_kullanici/dosya",
        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abc123def456",
    ],
)
def test_pii_ve_sir_sizintisi_yazimi_engeller_fail_closed(tmp_path: Path, bad_value: str):
    src_path = _write_json(tmp_path / "sources.json", _sample_sources())
    snap = auto_inventory.build_auto_inventory(sources_path=src_path)
    # Bilerek sızıntı enjekte et
    snap["bilgi_envanteri"]["son_kayitlar"] = [
        {
            "fingerprint": "0123456789abcdef",
            "record_type": "document",
            "source_id": bad_value,
            "kind": "document",
            "region": "Türkiye",
            "topics": ["crops"],
            "language": "tr",
            "discovery_method": "api",
            "status": "active",
            "ingested_at": "2026-12-21",
        }
    ]
    out_path = tmp_path / "engellenmeli.json"
    with pytest.raises(auto_inventory.InventorySecurityError):
        auto_inventory.write_snapshot(snap, out_path)
    assert not out_path.exists()


def test_maliyet_anahtari_ve_publish_true_reddedilir(tmp_path: Path):
    src_path = _write_json(tmp_path / "sources.json", _sample_sources())
    snap = auto_inventory.build_auto_inventory(sources_path=src_path)
    out_path = tmp_path / "red.json"

    bad_cost = json.loads(json.dumps(snap))
    bad_cost["cost_summary"] = 100
    with pytest.raises(auto_inventory.InventorySecurityError):
        auto_inventory.write_snapshot(bad_cost, out_path)
    assert not out_path.exists()

    bad_pub = json.loads(json.dumps(snap))
    bad_pub["publish_enabled"] = True
    with pytest.raises(auto_inventory.InventorySecurityError):
        auto_inventory.write_snapshot(bad_pub, out_path)
    assert not out_path.exists()

    bad_schema = json.loads(json.dumps(snap))
    del bad_schema["delta"]
    with pytest.raises(jsonschema.ValidationError):
        auto_inventory.write_snapshot(bad_schema, out_path)
    assert not out_path.exists()


def test_cli_ve_panel_canli_okuma(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    src_path = _write_json(tmp_path / "sources.json", _sample_sources())
    json_out = tmp_path / "auto-inventory.json"
    summary_out = tmp_path / "auto-inventory-summary.json"

    rc = auto_inventory.main(
        [
            "--sources",
            str(src_path),
            "--knowledge-file",
            str(REPO_ROOT / "config" / "knowledge_entries.json"),
            "--reviewed-dir",
            str(REPO_ROOT / "reviewed-evidence"),
            "--json-out",
            str(json_out),
            "--summary-out",
            str(summary_out),
        ]
    )
    assert rc == 0
    assert json_out.is_file()
    assert summary_out.is_file()

    monkeypatch.setenv("AGROENGINE_GLOBAL_SOURCES", str(src_path))
    monkeypatch.setenv("AGROENGINE_AUTO_INVENTORY", str(summary_out))
    data = panel_backend.get_sources()
    ai = data["summary"]["auto_inventory"]
    assert ai["publish_enabled"] is False
    assert ai["pii_icermiyor"] is True
    assert ai["toplam_kaynak"] == 2
    assert ai["toplam_bilgi_kaydi"] > 0
    assert "delta" in ai
    assert "bilgi_kirilimlari" in ai


def test_cycle_sh_kancasi_ve_dashboard_baglantisi():
    cycle = (REPO_ROOT / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    assert "step auto_inventory" in cycle
    assert "-m app.auto_inventory" in cycle
    assert "--json-out" in cycle

    # Tüm sunucu betikleri sözdizimi açısından temiz olmalı
    for sh in sorted((REPO_ROOT / "scripts" / "server").glob("*.sh")):
        proc = subprocess.run(["bash", "-n", str(sh)], capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"bash -n başarısız ({sh.name}): {proc.stderr}"

    html = (REPO_ROOT / "app" / "dashboard.html").read_text(encoding="utf-8")
    assert "auto-inventory-wrap" in html
    assert "renderAutoInventory" in html


def test_arsivdeki_tum_kayitlar_okunur_ve_sira_kararlidir(tmp_path: Path):
    """5.000 kayıt sınırı kaldırıldı (21 Aralık 2026): envanter arşivdeki her bilgi kaydını, her çalışmada aynı
    sırayla okur; aksi halde kayıtların bir kısmı hiç görülmez ve fark (delta) hesabı yanlış yeni/pasif üretir."""
    arsiv = tmp_path / "research.duckdb"
    with duckdb.connect(str(arsiv)) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, recorded VARCHAR)")
        db.execute(
            "INSERT INTO knowledge_entries SELECT 'research', 'k' || i, 'd' || i, '2026-12-21' "
            "FROM range(7000) t(i) ORDER BY random()"
        )
    a = auto_inventory._collect_from_archive(arsiv)
    b = auto_inventory._collect_from_archive(arsiv)
    assert len(a) == 7000
    assert a == b
