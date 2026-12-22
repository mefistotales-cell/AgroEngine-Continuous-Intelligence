"""Her döngü adımının sonucu bir yere ulaşır: ya raporu durum dosyasına girer ya da neden girmediği yazılıdır."""
import json
import re
from pathlib import Path

from app import panel_backend, server_sync, source_discovery

KOK = Path(__file__).resolve().parents[1]
DONGU = (KOK / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")


def _adimlar(metin):
    return set(re.findall(r"^\s*(?:step|periyot) (\w+) ", metin, re.M)) | set(re.findall(r'echo "ok (\w+)"', metin))


def _eksik(metin):
    return _adimlar(metin) - set(server_sync.RAPORLAR) - set(server_sync.RAPORSUZ)


def test_her_adim_raporlu_ya_da_gerekceli():
    assert not _eksik(DONGU), "adımın raporu server_sync.RAPORLAR'a ya da nedeni RAPORSUZ'a yazılmalı"
    assert _eksik(DONGU + '\nstep yeni_adim "$PY" -m app.yeni "$OUT"\n') == {"yeni_adim"}


def test_gerekce_listesi_guncel():
    assert not set(server_sync.RAPORSUZ) - _adimlar(DONGU), "döngüden çıkan adım gerekçe listesinden de çıkar"
    assert not set(server_sync.RAPORSUZ) & set(server_sync.RAPORLAR)
    assert all(len(neden) > 10 for neden in server_sync.RAPORSUZ.values())


def test_bes_soru_dongude_yok():
    assert "bes_soru" not in _adimlar(DONGU)


def _kaynak_sonucu(n):
    return {"name": f"K{n}", "homepage": f"https://k{n}.example.org", "status": "verified", "feed_url": f"https://k{n}.example.org/feed",
            "items": 5, "latest": f"2026-12-{n:02d}T00:00:00Z", "country": "TR"}


def test_yeni_raporlar_durum_dosyasina_ve_panele_ulasir(tmp_path, monkeypatch):
    """Örnek döngü çıktısı → sunucu paketi → durum dosyası → panel."""
    state, ts = tmp_path / "state", "20261222T100000Z"
    out = state / "runs" / ts / "pilot-output"
    out.mkdir(parents=True)
    sonuc = [_kaynak_sonucu(n) for n in range(1, 26)] + [{"name": "X", "homepage": "https://x.example.org", "status": "failed", "reason": "yok"}]
    monkeypatch.setattr(source_discovery, "pool", lambda *a: (sonuc, 3))
    monkeypatch.setattr(source_discovery, "verify", lambda r: r)
    source_discovery.run(out / "kaynak-arama")
    for ad in ("yazi-masasi", "yenilik-takibi", "motor-sayim"):
        (out / f"{ad}.json").write_text(json.dumps({"deneme": ad}), encoding="utf-8")
    (state / "uptime.log").write_text(json.dumps({"ts": ts, "status": "ok"}) + "\n", encoding="utf-8")

    paket = tmp_path / "paket.json"
    server_sync.export(state, paket, code_version="abc1234")
    arsiv = tmp_path / "archive"
    arsiv.mkdir()
    durum_yolu = arsiv / "server-status.json"
    server_sync.ingest(json.loads(paket.read_text(encoding="utf-8")), arsiv / "research.duckdb", durum_yolu)
    durum = json.loads(durum_yolu.read_text(encoding="utf-8"))
    assert [durum[a]["deneme"] for a in ("yazi_masasi", "yenilik_takibi", "motor_sayim")] == ["yazi-masasi", "yenilik-takibi", "motor-sayim"]
    k = durum["kaynak_arama"]
    assert (k["bakilan"], k["dogrulanan"], k["elenen"]) == (26, 25, 1)
    assert [a["name"] for a in k["adaylar"]][:2] == ["K25", "K24"] and len(k["adaylar"]) == 20

    monkeypatch.setattr(panel_backend, "_archive_dir", lambda: arsiv)
    assert panel_backend.get_system_health()["kaynak_arama"]["dogrulanan"] == 25
