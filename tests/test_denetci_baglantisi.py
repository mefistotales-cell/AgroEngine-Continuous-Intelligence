"""Üst denetçi bağlantısı: saatlik birim → rapor → bekçi dosyası → sunucu durumu → sağlık kontrolü."""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import github_watch, server_sync, sistem_denetci
from scripts import health_check

KOK = Path(__file__).resolve().parents[1]
BIRIM = KOK / "deploy" / "systemd"
SIMDI = datetime(2026, 12, 22, 12, 0, tzinfo=timezone.utc)


def _ozet(genel="saglikli", yas_saat=1.0, okundu_once=0.5, **ek):
    return {"okundu": (SIMDI - timedelta(hours=okundu_once)).isoformat(),
            "uretildi_utc": (SIMDI - timedelta(hours=yas_saat)).isoformat(), "genel_durum": genel, **ek}


def _sorun(ozet):
    return health_check.server_problems({"sistem_denetci": ozet}, SIMDI)


def test_kritik_durum_bildirilir_uyari_bildirilmez():
    kontroller = {"cycle": {"durum": "kritik", "ozet": "Döngü durumu kritik.", "bulgular": ["Döngü 14 saattir yazmadı."]},
                  "disk_ve_veri": {"durum": "uyari", "ozet": "Disk yüzde 86.", "bulgular": ["Disk yüzde 86."]}}
    assert _sorun(_ozet("kritik", kontroller=kontroller)) == ["Üst denetçi kritik durum bildirdi: Döngü 14 saattir yazmadı."]
    assert _sorun(_ozet("uyari", kontroller=kontroller)) == []
    assert _sorun(_ozet()) == [] == _sorun(None)


def test_bayat_ve_eksik_rapor_bildirilir():
    assert "3 saat" in _sorun(_ozet(yas_saat=4))[0]
    # Eşitleme gecikmesi denetçinin susması değildir: rapor alındığında tazeydi.
    assert _sorun(_ozet(yas_saat=5, okundu_once=4.5)) == []
    # Özeti taşıyan bekçi de susarsa rapor sonsuza dek taze görünmez.
    assert "3 saat" in _sorun(_ozet(yas_saat=10, okundu_once=9.5))[0]
    assert "rapor vermedi" in _sorun({"okundu": SIMDI.isoformat(), "uretildi_utc": None})[0]


def test_takilan_dongude_rapor_durum_dosyasina_ulasir(tmp_path, monkeypatch):
    """Döngü 14 saattir susuyor ve yeni paket yazmıyor: betik kritik raporu üretir, bekçi dosyası taşır, sağlık kontrolü yazar."""
    state = tmp_path / "state"
    (state / "watch").mkdir(parents=True)
    simdi = datetime.now(timezone.utc)
    ts = (simdi - timedelta(hours=14)).strftime("%Y%m%dT%H%M%SZ")
    (state / "heartbeat.json").write_text(json.dumps({"ts": ts, "status": "ok", "failed": ""}), encoding="utf-8")
    subprocess.run(["bash", str(KOK / "scripts" / "server" / "denetci.sh")], check=True, timeout=60,
                   env={**os.environ, "AGROENGINE_APP": str(KOK), "AGROENGINE_STATE": str(state), "AGROENGINE_PY": sys.executable})
    monkeypatch.setattr(github_watch, "check", lambda: {"status": "ok", "checked_at": simdi.strftime("%Y%m%dT%H%M%SZ")})
    monkeypatch.setattr(github_watch, "kick", lambda *a, **k: [])
    monkeypatch.setattr(sys, "argv", ["github_watch", str(state / "watch"), "--kick"])
    github_watch.main()

    paket = {"schema": server_sync.SCHEMA, "exported_at": ts, "code_version": "abc1234", "runs": [], "github_watch": None}
    server_sync.apply_watch(paket, server_sync.read_watch(state / "watch" / "github-watch.json"))
    durum_yolu = tmp_path / "server-status.json"
    server_sync.ingest(paket, tmp_path / "research.duckdb", durum_yolu)
    durum = json.loads(durum_yolu.read_text(encoding="utf-8"))
    assert durum["sistem_denetci"]["genel_durum"] == "kritik" and "sistem_denetci" not in durum["github_schedule"]
    assert any("Üst denetçi kritik" in s and "son çalışması" in s for s in health_check.server_problems(durum, simdi))

    server_sync.ingest({**paket, "github_watch": None}, tmp_path / "research.duckdb", durum_yolu)  # özet gelmedi: son bilinen kalır
    assert json.loads(durum_yolu.read_text(encoding="utf-8"))["sistem_denetci"] == durum["sistem_denetci"]


def test_bozuk_ya_da_olmayan_rapor_bekciyi_durdurmaz(tmp_path):
    assert sistem_denetci.rapor_ozeti(tmp_path, SIMDI)["uretildi_utc"] is None
    (tmp_path / sistem_denetci.RAPOR_DOSYASI).write_text("{yarım", encoding="utf-8")
    assert sistem_denetci.rapor_ozeti(tmp_path, SIMDI)["genel_durum"] is None


def test_birim_bekciyle_ayni_kullanici_ve_guvenlik_satirlari():
    def servis(ad):
        satirlar = (BIRIM / ad).read_text(encoding="utf-8").split("[Service]")[1].split()
        return {s for s in satirlar if "=" in s and not s.startswith("ExecStart=")}
    assert servis("agroengine-denetci.service") == servis("agroengine-watch.service")
    birim = (BIRIM / "agroengine-denetci.service").read_text(encoding="utf-8")
    assert "scripts/server/denetci.sh" in birim and "agroengine-cycle" not in birim
    assert "OnCalendar=*-*-* *:11:00" in (BIRIM / "agroengine-denetci.timer").read_text(encoding="utf-8")


def test_kurulum_betigi_birimi_kurar_ve_durumu_gosterir():
    betik = (KOK / "scripts" / "server" / "bootstrap.sh").read_text(encoding="utf-8")
    assert "systemctl enable --now agroengine-denetci.timer" in betik
    durum = betik[betik.index("status() {"):]
    assert "agroengine-denetci.timer" in durum[:durum.index("\n}\n")] and "sistem_denetci_raporu.md" in durum
