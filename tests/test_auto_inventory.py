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
                # Maliyet kaydı -> envantere alınır (editör, 21 Aralık 2026: maliyet verisi dışlanmaz)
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
    assert snap["toplam_bilgi_kaydi"] == 5  # 2 knowledge (biri maliyet) + 1 intake_news + 1 reviewed + 1 archive
    assert snap["tekillestirilen_tekrar"] == 2
    assert snap["delta"]["ilk_kosu"] is True

    # Ham metin veya PII/kişi bilgisi sızmadı
    raw_dump = json.dumps(snap, ensure_ascii=False)
    assert "kopyalanmamalıdır" not in raw_dump
    assert "Ham haber içeriği" not in raw_dump
    assert "ali@ornek.com" not in raw_dump
    assert "production_cost" in raw_dump  # tür olarak sınıflandırılır; değeri (12500) yazılmaz
    assert "12500" not in raw_dump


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


def test_sema_disi_alan_ve_publish_true_reddedilir(tmp_path: Path):
    src_path = _write_json(tmp_path / "sources.json", _sample_sources())
    snap = auto_inventory.build_auto_inventory(sources_path=src_path)
    out_path = tmp_path / "red.json"

    sema_disi = json.loads(json.dumps(snap))
    sema_disi["cost_summary"] = 100
    with pytest.raises(jsonschema.ValidationError):
        auto_inventory.write_snapshot(sema_disi, out_path)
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


def _arsiv_kur(yol: Path) -> None:
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE livestock_records (kayit_id VARCHAR PRIMARY KEY, kaynak_url VARCHAR, yayin_tarihi VARCHAR, "
                   "ulke VARCHAR, tur VARCHAR, deger DOUBLE, sha256 VARCHAR)")
        db.execute("INSERT INTO livestock_records VALUES ('h1','https://www.fao.org/a','2026-12-01','Türkiye','sığır',1.0,'s1'),"
                   "('h2','https://www.fao.org/a','2026-12-01','Türkiye','sığır',2.0,'s2')")
        db.execute("CREATE TABLE cost_observations (source VARCHAR, product VARCHAR, label VARCHAR, period VARCHAR, unit VARCHAR, "
                   "value DOUBLE, institution VARCHAR, region VARCHAR, status VARCHAR, PRIMARY KEY (source, product, label, period, unit))")
        db.execute("INSERT INTO cost_observations VALUES ('tepge','pamuk','gübre','2026','TL/da',840.0,'TEPGE','Adana','aday')")
        db.execute("CREATE TABLE comparisons (id VARCHAR, digest VARCHAR, type VARCHAR, status VARCHAR, recorded_at VARCHAR, "
                   "PRIMARY KEY (id, digest))")
        db.execute("INSERT INTO comparisons VALUES ('k1','d1','verim','dogrulandi','2026-12-20')")
        db.execute("CREATE TABLE server_runs (ts VARCHAR, status VARCHAR)")
        db.execute("INSERT INTO server_runs VALUES ('20261221T000000Z','ok')")
        db.execute("CREATE TABLE yepyeni_tablo (a INTEGER)")
        db.execute("INSERT INTO yepyeni_tablo VALUES (1)")
    with duckdb.connect(str(yol.with_name("tuik.duckdb"))) as db:
        db.execute("CREATE TABLE tuik_observations (flow VARCHAR, kind VARCHAR, series VARCHAR, period VARCHAR, value DOUBLE, "
                   "last_seen VARCHAR)")
        db.execute("INSERT INTO tuik_observations SELECT 'f1','fiyat','s' || (i % 3), '2026-' || i, i, '2026-12-21' FROM range(30) t(i)")


def test_arsivin_her_tablosu_kapsam_raporunda_ve_maliyet_dahil(tmp_path: Path):
    arsiv = tmp_path / "research.duckdb"
    _arsiv_kur(arsiv)
    snap = auto_inventory.build_auto_inventory(sources_path=_write_json(tmp_path / "s.json", _sample_sources()), archive_path=arsiv)
    auto_inventory.validate_snapshot(snap)
    kapsam = {k["tablo"]: k for k in snap["arsiv_kapsami"]}
    assert kapsam["livestock_records"] == {"tablo": "livestock_records", "satir": 2, "alinan": 2, "durum": "envanterde", "neden": ""}
    assert kapsam["cost_observations"]["alinan"] == 1 and kapsam["cost_observations"]["durum"] == "envanterde"
    assert kapsam["comparisons"]["alinan"] == 1
    assert kapsam["server_runs"]["durum"] == "isletim_kaydi" and kapsam["server_runs"]["neden"]
    assert kapsam["yepyeni_tablo"]["durum"] == "tanimsiz", "yeni tablo sessizce kaybolmaz"
    assert kapsam["tuik.tuik_observations"] == {"tablo": "tuik.tuik_observations", "satir": 30, "alinan": 3,
                                                "durum": "seri_duzeyinde", "neden": "30 satır, 3 seri olarak"}
    turler = {r["record_type"] for r in snap["bilgi_envanteri"]["son_kayitlar"]}
    assert {"hayvancilik", "maliyet", "karsilastirma", "tuik_serisi"} <= turler
    assert snap["toplam_bilgi_kaydi"] == 2 + 1 + 1 + 3
    dokum = json.dumps(snap, ensure_ascii=False)
    assert "840" not in dokum, "değer envantere yazılmaz, yalnız sınıflandırma"


def test_siniflari_ayni_farkli_kayitlar_tekrar_sayilmaz(tmp_path: Path):
    """Aynı gün aynı kaynaktan iki farklı kayıt (h1, h2) ayrı kalır; tekrar yalnız aynı kimliktir."""
    arsiv = tmp_path / "research.duckdb"
    _arsiv_kur(arsiv)
    kayitlar = auto_inventory._collect_from_archive(arsiv)
    tekil, tekrar = auto_inventory._deduplicate_records(kayitlar + kayitlar[:1])
    assert len(tekil) == len(kayitlar) and tekrar == 1


def test_icerik_degisince_guncellenen_sayilir(tmp_path: Path):
    arsiv = tmp_path / "research.duckdb"
    _arsiv_kur(arsiv)
    kaynak = _write_json(tmp_path / "s.json", _sample_sources())
    once = auto_inventory.build_auto_inventory(sources_path=kaynak, archive_path=arsiv)
    with duckdb.connect(str(arsiv)) as db:
        db.execute("UPDATE livestock_records SET deger = 9.0, sha256 = 's1-yeni' WHERE kayit_id = 'h1'")
    sonra = auto_inventory.build_auto_inventory(sources_path=kaynak, archive_path=arsiv, previous_snapshot=once)
    d = sonra["delta"]["bilgi_delta"]
    assert d["guncellenen"] == 1 and d["yeni_eklenen"] == 0 and d["pasiflesen"] == 0


def test_her_giren_bilgi_alanina_gore_siniflanir():
    """Editör yönü (22 Aralık 2026): "Her giren bilgi envantere girecek ve sınıflanacak"."""
    from app import alan_siniflama, auto_inventory as ai
    _, k = ai.classify_incoming_record({"kind": "development", "payload": {"title": "Dairy cow cooling under heat stress"}}, record_type="knowledge_entry")
    assert alan_siniflama.IKLIM_HAYVAN in k["alanlar"] and "Dairy" not in str(k), "sınıf yazılır, ham başlık envantere girmez"
    _, ayni = ai.classify_incoming_record({"kind": "development", "payload": {"title": "başka"}}, record_type="knowledge_entry")
    assert ayni["alanlar"] == [alan_siniflama.YOK] and ayni["fingerprint"] == k["fingerprint"]
    kirilim = {x["value"]: x["total"] for x in ai._build_record_breakdowns({"a": k, "b": ayni})["alanlar"]}
    assert kirilim[alan_siniflama.YOK] == 1
