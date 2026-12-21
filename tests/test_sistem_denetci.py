"""AgroEngine Üst-Denetçi (app/sistem_denetci.py ve scripts/server/denetci.sh) testleri."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from app import oz_onarim, sistem_denetci

jsonschema = pytest.importorskip("jsonschema")

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "config" / "schemas" / "sistem_denetci_raporu.schema.json"
SIMDI = datetime(2026, 12, 21, 16, 0, 0, tzinfo=timezone.utc)


def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _hazirla_saglikli_state(tmp_path: Path, simdi: datetime = SIMDI) -> tuple[Path, Path]:
    state = tmp_path / "state"
    app_dir = tmp_path / "app"
    (state / "export").mkdir(parents=True)
    (state / "locks").mkdir(parents=True)
    (state / "outbox").mkdir(parents=True)
    (state / "runs" / "20261221T150000Z" / "pilot-output").mkdir(parents=True)
    (app_dir / "config").mkdir(parents=True)

    # config/research.json -> publish_enabled=false
    (app_dir / "config" / "research.json").write_text(
        json.dumps({"publish_enabled": False}), encoding="utf-8"
    )

    # Taze heartbeat.json (1 saat önce)
    hb_ts = (simdi - timedelta(hours=1)).strftime("%Y%m%dT%H%M%SZ")
    hb = {
        "ts": hb_ts,
        "status": "ok",
        "failed": "",
        "news_items": 12,
        "github_schedule": "ok",
        "run": f"{state}/runs/20261221T150000Z",
        "publish_enabled": False,
    }
    (state / "heartbeat.json").write_text(json.dumps(hb) + "\n", encoding="utf-8")
    (state / "uptime.log").write_text(json.dumps(hb) + "\n", encoding="utf-8")

    # Taze export/latest.json
    paket = {
        "schema": "server-sync/v1",
        "exported_at": hb_ts,
        "runs": [hb],
    }
    (state / "export" / "latest.json").write_text(json.dumps(paket), encoding="utf-8")

    # Geçerli research.duckdb + server_source_status
    import duckdb

    con = duckdb.connect(str(state / "research.duckdb"))
    try:
        con.execute(
            "CREATE TABLE server_source_status (ts VARCHAR, name VARCHAR, status VARCHAR, error VARCHAR, items INTEGER)"
        )
        rows = [(hb_ts, f"Kaynak-{i}", "ok", None, 5) for i in range(10)]
        con.executemany("INSERT INTO server_source_status VALUES (?,?,?,?,?)", rows)
    finally:
        con.close()

    return state, app_dir


def test_saglikli_sistem_ve_sema_dogrulamasi(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=False, simdi=SIMDI)

    jsonschema.validate(rapor, _schema())
    assert rapor["genel_durum"] == "saglikli"
    assert rapor["mod"] == "check"
    assert rapor["publish_enabled"] is False
    assert rapor["pii_icermiyor"] is True
    assert rapor["ozet_sayilar"]["saglikli_kontrol"] == 6
    assert rapor["ozet_sayilar"]["uyari_kontrol"] == 0
    assert rapor["ozet_sayilar"]["kritik_kontrol"] == 0
    assert rapor["uygulanan_onarimlar"] == []
    assert rapor["onarim_kuyrugu"] == []

    md = sistem_denetci.markdown_ozet(rapor)
    assert "AgroEngine Üst-Denetçi Raporu" in md
    assert "publish_enabled=false" in md
    assert "saglikli" in md


def test_bayat_kilit_temizlenir_canli_pide_dokunulmaz(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    eski_zaman = (SIMDI - timedelta(hours=6)).timestamp()
    yeni_zaman = (SIMDI - timedelta(minutes=20)).timestamp()

    # 1. Bayat kilit (ölü PID + yaş > 4 saat) -> temizlenmeli
    bayat = state / "locks" / "eski_is.lock"
    bayat.write_text("999991\n", encoding="utf-8")
    os.utime(bayat, (eski_zaman, eski_zaman))

    # 2. Canlı PID + yaş > 4 saat -> KESİNLİKLE dokunulmamalı
    canli = state / "locks" / "uzun_calisan.lock"
    canli.write_text(json.dumps({"pid": 424242}), encoding="utf-8")
    os.utime(canli, (eski_zaman, eski_zaman))

    # 3. Ölü PID ama yaş <= 4 saat -> dokunulmamalı
    yeni_olu = state / "locks" / "yeni_biten.lock"
    yeni_olu.write_text("999992\n", encoding="utf-8")
    os.utime(yeni_olu, (yeni_zaman, yeni_zaman))

    # 4. PID'siz eski kilit -> belirsiz_eski, otomatik silinmez
    pidsiz = state / "locks" / "pidsiz.lock"
    pidsiz.write_text("kilitsiz-metin\n", encoding="utf-8")
    os.utime(pidsiz, (eski_zaman, eski_zaman))

    # 5. Denetçinin kendi kilidi -> taranmaz
    kendi = state / "locks" / "denetci.lock"
    kendi.write_text("999993\n", encoding="utf-8")
    os.utime(kendi, (eski_zaman, eski_zaman))

    pid_fn = lambda p: p == 424242  # noqa: E731

    # --check salt okunur: hiçbir kilit silinmez
    check_rapor = sistem_denetci.denetle(
        state, app_dir=app_dir, heal=False, simdi=SIMDI, pid_kontrol=pid_fn
    )
    assert bayat.exists()
    assert canli.exists()
    assert check_rapor["kontroller"]["kilit_dosyalari"]["metrikler"]["bayat_kilit"] == 1
    assert check_rapor["kontroller"]["kilit_dosyalari"]["metrikler"]["canli_kilit"] == 1
    assert check_rapor["uygulanan_onarimlar"] == []

    # --heal: yalnızca bayat kilit temizlenir
    heal_rapor = sistem_denetci.denetle(
        state, app_dir=app_dir, heal=True, simdi=SIMDI, pid_kontrol=pid_fn
    )
    jsonschema.validate(heal_rapor, _schema())
    assert not bayat.exists()
    assert canli.exists()
    assert yeni_olu.exists()
    assert pidsiz.exists()
    assert kendi.exists()

    islemler = [o["islem"] for o in heal_rapor["uygulanan_onarimlar"]]
    assert islemler == ["bayat_kilit_temizlendi"]
    assert heal_rapor["uygulanan_onarimlar"][0]["hedef"] == "locks/eski_is.lock"
    assert (state / "denetci-olaylar.jsonl").exists()


def test_sync_gecikmesi_ve_takilan_outbox_seviye3_kuyruk_uretiyor(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    eski_ts = (SIMDI - timedelta(hours=20)).strftime("%Y%m%dT%H%M%SZ")
    (state / "export" / "latest.json").write_text(
        json.dumps({"schema": "server-sync/v1", "exported_at": eski_ts}),
        encoding="utf-8",
    )
    # 2 gün önce takılmış outbox paketi
    takili = state / "outbox" / "paket-001.zip"
    takili.write_bytes(b"PK\x05\x06")
    eski_mtime = (SIMDI - timedelta(hours=48)).timestamp()
    os.utime(takili, (eski_mtime, eski_mtime))

    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=True, simdi=SIMDI)
    jsonschema.validate(rapor, _schema())

    assert rapor["kontroller"]["server_sync"]["durum"] == "kritik"
    assert rapor["kontroller"]["server_sync"]["metrikler"]["takilan_outbox"] == 1
    kuyruk_idler = {k["id"] for k in rapor["onarim_kuyrugu"]}
    assert "server-sync-gecikme" in kuyruk_idler
    assert "server-sync-outbox-takili" in kuyruk_idler
    assert all(k["seviye"] == 3 and k["otomatik_degil"] is True for k in rapor["onarim_kuyrugu"])
    # Outbox dosyası kesinlikle silinmez
    assert takili.exists()
    # Kuyruk dosyaya yazılır
    kuyruk_dosya = json.loads((state / "denetci_onarim_kuyrugu.json").read_text(encoding="utf-8"))
    assert kuyruk_dosya["publish_enabled"] is False
    assert len(kuyruk_dosya["kayitlar"]) >= 2


def test_dusuk_kaynak_basari_orani_ve_devre_kesici_tetikleme(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    import duckdb

    hb_ts = (SIMDI - timedelta(hours=1)).strftime("%Y%m%dT%H%M%SZ")
    con = duckdb.connect(str(state / "research.duckdb"))
    try:
        con.execute("DELETE FROM server_source_status")
        rows = [
            (hb_ts, "Kaynak-1", "ok", None, 3),
            (hb_ts, "Kaynak-2", "ok", None, 2),
            (hb_ts, "Kaynak-3", "error", "HTTP 503", 0),
            (hb_ts, "Kaynak-4", "error", "timeout", 0),
            (hb_ts, "Kaynak-5", "error", "DNS fail", 0),
            (hb_ts, "Kaynak-6", "error", "HTTP 500", 0),
        ]
        con.executemany("INSERT INTO server_source_status VALUES (?,?,?,?,?)", rows)
    finally:
        con.close()

    # uptime.log'da 3 kez üst üste başarısız olan 'faostat' adımı
    satirlar = []
    for i in range(3):
        ts = (SIMDI - timedelta(hours=3 - i)).strftime("%Y%m%dT%H%M%SZ")
        satirlar.append(json.dumps({"ts": ts, "status": "degraded", "failed": "faostat", "publish_enabled": False}))
    (state / "uptime.log").write_text("\n".join(satirlar) + "\n", encoding="utf-8")

    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=True, simdi=SIMDI)
    jsonschema.validate(rapor, _schema())

    kc = rapor["kontroller"]["kaynak_cekimi"]
    assert kc["durum"] == "kritik"
    assert kc["metrikler"]["basarili_kaynak"] == 2
    assert kc["metrikler"]["toplam_kaynak"] == 6
    assert any(k["id"] == "kaynak-basari-orani-kritik" for k in rapor["onarim_kuyrugu"])

    # Devre kesici tetiklenmiş ve oz_onarim_durum.json'a yazılmış olmalı
    assert any(
        o["islem"] == "devre_kesici_tetiklendi" and o["hedef"] == "faostat"
        for o in rapor["uygulanan_onarimlar"]
    )
    oz_durum = json.loads((state / "oz_onarim_durum.json").read_text(encoding="utf-8"))
    karar = oz_onarim.motor_devre_karari(oz_durum, "faostat", simdi=SIMDI.timestamp())
    assert karar["eylem"] == "devre_kesik"


def test_bozuk_json_silinmeden_karantinaya_kopyalanir(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    bozuk_icerik = "{bozuk-json-satiri"
    (state / "export" / "latest.json").write_text(bozuk_icerik, encoding="utf-8")

    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=True, simdi=SIMDI)
    jsonschema.validate(rapor, _schema())

    # Orijinal dosya ASLA silinmez
    assert (state / "export" / "latest.json").exists()
    assert (state / "export" / "latest.json").read_text(encoding="utf-8") == bozuk_icerik

    karantina_islemleri = [
        o for o in rapor["uygulanan_onarimlar"] if o["islem"] == "bozuk_dosya_karantinaya_kopyalandi"
    ]
    assert len(karantina_islemleri) == 1
    kyol = state / karantina_islemleri[0]["karantina_yolu"]
    assert kyol.exists()
    assert kyol.read_text(encoding="utf-8") == bozuk_icerik

    isaret = Path(f"{kyol}.karantina.json")
    assert isaret.exists()
    meta = json.loads(isaret.read_text(encoding="utf-8"))
    assert meta["orijinal_silindi"] is False
    assert meta["orijinal_goreli_yol"] == "export/latest.json"


def test_yayin_kilidi_ihlali_kritik_ve_otomatik_degistirilmez(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    res_cfg = app_dir / "config" / "research.json"
    res_cfg.write_text(json.dumps({"publish_enabled": True}), encoding="utf-8")

    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=True, simdi=SIMDI)
    jsonschema.validate(rapor, _schema())

    assert rapor["genel_durum"] == "kritik"
    assert rapor["publish_enabled"] is False
    assert rapor["kontroller"]["yayin_kilidi"]["durum"] == "kritik"
    assert any(k["id"] == "yayin-kilidi-config-ihlali" for k in rapor["onarim_kuyrugu"])
    # Denetçi config dosyasını kendiliğinden değiştirmez
    assert json.loads(res_cfg.read_text(encoding="utf-8"))["publish_enabled"] is True


def test_sifir_pii_ve_sifir_sir_garantisi(tmp_path: Path):
    state, app_dir = _hazirla_saglikli_state(tmp_path)
    hassas_hata = (
        "Kullanici mustafa.saygi@example.com /home/mustafa/secret "
        "Bearer abcdef1234567890 ghp_1234567890abcdef1234 "
        "sk-1234567890abcdef1234 api_key=supergizli123 "
        "tel +90 532 123 45 67 ip 192.168.1.55"
    )
    (state / "server_sync_status.json").write_text(
        json.dumps({"error": hassas_hata}), encoding="utf-8"
    )

    rapor = sistem_denetci.denetle(state, app_dir=app_dir, heal=True, simdi=SIMDI)
    jsonschema.validate(rapor, _schema())
    ham_json = json.dumps(rapor, ensure_ascii=False)
    md = sistem_denetci.markdown_ozet(rapor)

    for metin in (ham_json, md):
        assert "mustafa.saygi@example.com" not in metin
        assert "/home/mustafa" not in metin
        assert "abcdef1234567890" not in metin
        assert "ghp_1234567890abcdef1234" not in metin
        assert "sk-1234567890abcdef1234" not in metin
        assert "supergizli123" not in metin
        assert "532 123 45 67" not in metin
        assert "192.168.1.55" not in metin


def test_cli_check_heal_report_md_ve_denetci_sh(tmp_path: Path, capsys):
    state, app_dir = _hazirla_saglikli_state(tmp_path, simdi=datetime.now(timezone.utc))

    # --check --report-md
    rc = sistem_denetci.main(
        ["--check", "--report-md", "--state", str(state), "--app-dir", str(app_dir)]
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "# AgroEngine Üst-Denetçi Raporu" in out
    assert not (state / "sistem_denetci_raporu.json").exists()

    # --heal
    rc2 = sistem_denetci.main(["--heal", "--state", str(state), "--app-dir", str(app_dir)])
    assert rc2 == 0
    assert (state / "sistem_denetci_raporu.json").exists()
    assert (state / "sistem_denetci_raporu.md").exists()

    # scripts/server/denetci.sh uçtan uca test
    env = os.environ.copy()
    env.update(
        {
            "AGROENGINE_APP": str(ROOT),
            "AGROENGINE_STATE": str(state),
            "AGROENGINE_PY": sys.executable,
            "DENETCI_MODE": "--heal",
        }
    )
    proc = subprocess.run(
        ["bash", str(ROOT / "scripts" / "server" / "denetci.sh")],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    yazilan = json.loads((state / "sistem_denetci_raporu.json").read_text(encoding="utf-8"))
    jsonschema.validate(yazilan, _schema())
    assert yazilan["publish_enabled"] is False
