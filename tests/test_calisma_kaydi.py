"""Kayıpsız çalışma kaydı (app/calisma_kaydi.py): aktarma dursa da hiçbir sunucu çalışmasının kaydı eksilmez."""
import json
from datetime import datetime, timedelta

import duckdb
import pytest

from app import calisma_kaydi as ck
from app import server_sync as ss

ILK = datetime(2026, 12, 19, 18)


def _ts(i):
    return (ILK + timedelta(minutes=84 * i)).strftime("%Y%m%dT%H%M%SZ")


def _kosu(state, i, status="ok", gunluk=True, url=None):
    ts = _ts(i)
    r = state / "runs" / ts
    (r / "pilot-output").mkdir(parents=True)
    (r / "steps.txt").write_text(f"ok adim{i}\n", encoding="utf-8")
    (r / "pilot-output" / "turkey-search.json").write_text(json.dumps({"status": "ok", "items": [
        {"gap_id": "0123456789abcdef", "query": "q", "results": [{"url": url or f"https://ornek.tr/{i}", "domain": "ornek.tr", "title": "t"}]}]}))
    if gunluk:
        with (state / "uptime.log").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": ts, "status": status, "failed": "science" if status == "degraded" else "", "news_items": i, "run": str(r)}) + "\n")
    return ts


def _temizle(state, kalan=12):
    """cycle.sh sonundaki temizlik: yalnız son 12 çalışma klasörü kalır."""
    import shutil
    for p in sorted((state / "runs").iterdir())[:-kalan]:
        shutil.rmtree(p)


def _kopya(arsiv, state):
    """Sonraki döngü hazineyi `data` dalından indirir."""
    (state / "research.duckdb").write_bytes(arsiv.read_bytes())


def _hazine(arsiv, q="SELECT ts FROM server_runs ORDER BY ts"):
    with duckdb.connect(str(arsiv), read_only=True) as db:
        return db.execute(q).fetchall()


@pytest.fixture
def ortam(tmp_path):
    state, arsiv = tmp_path / "state", tmp_path / "hazine.duckdb"
    state.mkdir()
    with duckdb.connect(str(arsiv)) as db:
        db.execute(ss.RUNS_DDL)
    _kopya(arsiv, state)
    return state, arsiv


def test_48_saat_aktarma_kesilince_hicbir_calisma_eksilmez(ortam, tmp_path):
    state, arsiv = ortam
    hepsi = []
    for i in range(35):  # 48 saat, 84 dakikada bir; hiçbir paket okunmuyor
        hepsi.append(_kosu(state, i, "degraded" if i % 7 == 0 else "ok"))
        paket = ss.export(state, tmp_path / "p.json", code_version=f"{i:07x}")
        _temizle(state)
    assert len(list((state / "runs").iterdir())) == 12 and [r["ts"] for r in paket["runs"]] == hepsi
    assert paket["calisma_kaydi"] == {"bekleyen": 35, "ertelenen": 0, "en_eski": hepsi[0], "hazine_okundu": True}
    durum = tmp_path / "durum.json"
    ss.ingest(json.loads((tmp_path / "p.json").read_text()), arsiv, durum)
    assert [r[0] for r in _hazine(arsiv)] == hepsi
    # klasörü silinmiş çalışmanın adımları, sürümü ve aday adresleri de durur
    assert _hazine(arsiv, "SELECT steps->>0, code_version, news_items FROM server_runs ORDER BY ts LIMIT 1") == [("ok adim0", "0000000", 0)]
    assert _hazine(arsiv, "SELECT count(*) FROM turkey_candidates") == [(35,)]
    assert json.loads(durum.read_text())["calisma_kaydi"]["bekleyen"] == 35
    # hazinede görülen kayıt silinir; paket yine son 6 çalışmayı taşır ve ikinci kez yazılınca çoğalmaz
    _kopya(arsiv, state)
    paket = ss.export(state, tmp_path / "p.json", code_version="fffffff")
    assert list((state / ck.KLASOR).glob("*.json")) == [] and [r["ts"] for r in paket["runs"]] == hepsi[-6:]
    ss.ingest(paket, arsiv)
    assert len(_hazine(arsiv)) == 35 and paket["calisma_kaydi"]["bekleyen"] == 0


def test_hazine_okunamazsa_kayit_silinmez(ortam, tmp_path):
    state, _ = ortam
    hepsi = [_kosu(state, i) for i in range(8)]
    ss.export(state, tmp_path / "p.json", code_version="a" * 7)
    (state / "research.duckdb").write_bytes(b"bozuk" * 900)
    paket = ss.export(state, tmp_path / "p.json", code_version="a" * 7)
    assert [r["ts"] for r in paket["runs"]] == hepsi and paket["calisma_kaydi"]["hazine_okundu"] is False
    assert len(list((state / ck.KLASOR).glob("*.json"))) == 8


def test_eskiden_kaybolan_calisma_gunluk_satirindan_geri_gelir(ortam, tmp_path):
    state, arsiv = ortam
    hepsi = [_kosu(state, i) for i in range(20)]
    _temizle(state)
    paket = ss.export(state, tmp_path / "p.json", code_version="b" * 7)
    ss.ingest(paket, arsiv)
    ilk, son = _hazine(arsiv, "SELECT ts, steps::VARCHAR, code_version FROM server_runs ORDER BY ts")[::19]
    assert ilk == (hepsi[0], "[]", None)          # bilinmeyen adım ve sürüm uydurulmaz
    assert son[0] == hepsi[-1] and son[2] == "b" * 7


def test_yarida_kesilen_calisma_da_kaydedilir_suren_calisma_edilmez(ortam, tmp_path):
    state, arsiv = ortam
    _kosu(state, 0)
    yarim = _kosu(state, 1, gunluk=False)
    _kosu(state, 2)
    suren = _kosu(state, 3, gunluk=False)
    paket = ss.export(state, tmp_path / "p.json", code_version="c" * 7)
    ss.ingest(paket, arsiv)
    satir = dict((r[0], r[1:]) for r in _hazine(arsiv, "SELECT ts, status, failed->>0 FROM server_runs"))
    assert satir[yarim] == ("degraded", ck.YARIM) and suren not in satir and len(satir) == 3


def test_bozuk_arama_sonucu_oteki_calismalari_kilitlemez(ortam, tmp_path):
    state, arsiv = ortam
    bozuk = _kosu(state, 0, url="javascript:alert(1)")
    garip = _kosu(state, 1, status="tuhaf")
    saglam = _kosu(state, 2)
    paket = ss.export(state, tmp_path / "p.json", code_version="d" * 7)
    ss.ingest(paket, arsiv)
    assert _hazine(arsiv, "SELECT ts, status FROM server_runs ORDER BY ts") == [(bozuk, "ok"), (garip, "degraded"), (saglam, "ok")]
    assert "arama sonucu geçersiz" in paket["runs"][0]["kayit_sorunu"]


def test_paket_dolunca_eski_once_gider_kalan_siradadir(ortam, tmp_path, monkeypatch):
    state, arsiv = ortam
    hepsi = [_kosu(state, i) for i in range(30)]
    ss.export(state, tmp_path / "p.json", code_version="e" * 7)
    monkeypatch.setattr(ck, "BUTCE", 3000)
    tur = 0
    while True:
        paket = ss.export(state, tmp_path / "p.json", code_version="e" * 7)
        assert paket["runs"][-1]["ts"] == hepsi[-1]  # durum özeti hep son çalışmayı görür
        ss.ingest(paket, arsiv)
        _kopya(arsiv, state)
        tur += 1
        if not paket["calisma_kaydi"]["ertelenen"]:
            break
        assert tur < 30
    assert tur > 1 and [r[0] for r in _hazine(arsiv)] == hepsi


def test_bozuk_kayit_dosyasi_yeniden_kurulur(ortam, tmp_path):
    state, _ = ortam
    ts = _kosu(state, 0)
    ss.export(state, tmp_path / "p.json", code_version="f" * 7)
    (state / ck.KLASOR / f"{ts}.json").write_text('{"ts": "yarım')
    paket = ss.export(state, tmp_path / "p.json", code_version="f" * 7)
    assert paket["runs"][0]["steps"] == ["ok adim0"]
