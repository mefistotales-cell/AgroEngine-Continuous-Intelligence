"""Donmayan veri (app/veri_tazele.py): NASA serisinin sunucuda tazelenmesi, son iyi kopyanın korunması, geciken verinin bildirilmesi."""
from datetime import date, datetime, timedelta, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path

import pytest

from app import kesif_motoru as km, motor_bekcisi, ongoru_defteri, veri_tazele as vt
from app.comparison import faostat
from scripts import nasa_power_indir as npi

BUGUN = date(2026, 3, 10)
KOK = Path(__file__).resolve().parents[1]


def _nasa(url, sicaklik=10.0):
    """NASA cevabı: istenen aralığın her günü; en çok BUGUN'den önceki güne kadar."""
    from urllib.parse import parse_qs, urlsplit
    q = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
    g, son, gunler = datetime.strptime(q["start"], "%Y%m%d"), datetime.strptime(min(q["end"], "20260309"), "%Y%m%d"), []
    while g <= son:
        gunler.append(g.strftime("%Y%m%d"))
        g += timedelta(days=1)
    return 200, json.dumps({"geometry": {"coordinates": [0, 0, 100.0]},
                            "properties": {"parameter": {p: dict.fromkeys(gunler, sicaklik) for p in npi.PARAMETRELER}}}).encode()


def _yok(*a, **k):
    raise OSError("ağ kapalı")


def _tazele(hedef, **k):
    return vt.nasa(hedef, **{"bugun": BUGUN, "getir": _nasa, "opener": _yok, "bekle": 0, **k})


def test_yeni_tam_aylar_eklenir_motorlar_taze_dosyayi_okur(tmp_path, monkeypatch):
    r = _tazele(tmp_path)
    assert r["durum"] == "tazelendi" and r["yol"] == "kaynak" and r["son_ay"] == "2026-02"  # Mart bitmedi, yazılmaz
    monkeypatch.delenv(vt.ORTAM, raising=False)
    assert ("sıcaklık", "Adana", 2026, 2) not in km.iklim_oku()
    monkeypatch.setenv(vt.ORTAM, str(tmp_path))
    iklim = km.iklim_oku()
    assert iklim["sıcaklık", "Adana", 2026, 2] == 10.0 and ("sıcaklık", "Adana", 2026, 3) not in iklim
    assert ("sıcaklık", "Adana", 2025, 12) in iklim and ("yağış", "Adana", 2025, 12) in iklim  # eski seri ve depodaki yağış duruyor
    assert ("yağış", "Adana", 2026, 1) in ongoru_defteri.yagis_oku()
    from app import bulgu_dogrulama
    assert bulgu_dogrulama.dosya_tutuyor("sıcaklık")  # künye yeni dosyanın satır sayısını taşır


def test_verimi_aciklanmamis_yil_bulguyu_yeniden_hesaplatmaz():
    seri = {("buğday", "Adana"): {2024: 1.0, 2025: 1.1}}
    iklim = {("sıcaklık", "Adana", 2025, 1): 8.0}
    assert km.veri_ozeti(seri, iklim) == km.veri_ozeti(seri, {**iklim, ("sıcaklık", "Adana", 2026, 1): 9.0})
    assert km.veri_ozeti(seri, iklim) != km.veri_ozeti(seri, {**iklim, ("sıcaklık", "Adana", 2025, 2): 9.0})


def test_kaynak_kapaliysa_uc_denemede_birakilir_son_iyi_kopya_kalir(tmp_path):
    _tazele(tmp_path)
    once, istek = (tmp_path / vt.NASA).read_bytes(), []

    def kapali(url):
        istek.append(url)
        return 0, b""
    with pytest.raises(ValueError, match="noktanın 0 tanesini"):
        _tazele(tmp_path, getir=kapali)
    assert len(istek) == vt.ART_ARDA_HATA and (tmp_path / vt.NASA).read_bytes() == once
    assert {p.name for p in tmp_path.iterdir()} == {vt.NASA, vt.NASA_KUNYE}  # yarım dosya kalmaz


def _release(tmp_path, bitis):
    m = npi.indir(tmp_path / "rel", 2026, 2026, bekle=0, getir=lambda u: _nasa(u.replace(u.split("end=")[1][:8], bitis), 5.0))
    ham = (tmp_path / "rel" / m["dosya"]).read_bytes()

    def opener(req, timeout=0):
        return io.BytesIO(json.dumps(m).encode() if req.full_url.endswith(".json") else ham)
    return opener, m


def test_kaynak_kapaliysa_release_okunur_ama_eskiye_donulmez(tmp_path):
    opener, _ = _release(tmp_path, "20260131")
    hedef = tmp_path / "taze"
    r = _tazele(hedef, getir=lambda u: (0, b""), opener=opener)
    assert r["yol"] == "release" and r["son_ay"] == "2026-01"
    assert _tazele(hedef)["son_ay"] == "2026-02"
    with pytest.raises(ValueError, match="eldekinden yeni ay yok"):
        _tazele(hedef, getir=lambda u: (0, b""), opener=opener)


def test_ozeti_tutmayan_release_kullanilmaz(tmp_path):
    opener, m = _release(tmp_path, "20260131")
    m["sha256"] = hashlib.sha256(b"baska").hexdigest()
    with pytest.raises(ValueError, match="özeti künyeyle uyuşmuyor"):
        _tazele(tmp_path / "taze", getir=lambda u: (0, b""), opener=opener)


@pytest.mark.parametrize("cevap", [b"[]", b"null", b"\xff\x00", b""])
def test_bicimsiz_release_kunyesi_acik_hatayla_biter(tmp_path, cevap):
    with pytest.raises(ValueError, match="kaynak: .*release: "):
        _tazele(tmp_path / "taze", getir=lambda url: (0, b""), opener=lambda *a, **k: io.BytesIO(cevap))


def test_takvim_gecikeni_soyler(tmp_path, monkeypatch):
    monkeypatch.delenv(vt.ORTAM, raising=False)
    (tmp_path / "faostat-son.json").write_text(json.dumps({"okundu": "2026-03-08T00:00:00+00:00", "veri_sonu": "2024-12-31"}), encoding="utf-8")
    assert vt.gecikenler(date(2026, 1, 20), tmp_path) == []
    assert [x["id"] for x in vt.gecikenler(date(2026, 3, 25), tmp_path)] == ["nasa-sicaklik"]
    assert [x["id"] for x in vt.gecikenler(date(2026, 4, 5), tmp_path)] == ["nasa-sicaklik", "faostat-okuma"]
    (tmp_path / "faostat-son.json").unlink()
    assert {x["id"]: x["son"] for x in vt.gecikenler(date(2026, 1, 20), tmp_path)} == {"faostat-okuma": None, "faostat-yil": None}


def test_bekci_donan_veriyi_bildirir(tmp_path, monkeypatch):
    monkeypatch.delenv(vt.ORTAM, raising=False)

    class B:
        tablolar, simdi, kosu_dizini = {"server_runs"}, datetime(2026, 3, 25), tmp_path / "runs" / "20260325T000000Z"
    (tmp_path / "faostat-son.json").write_text(json.dumps({"okundu": "2026-03-20T00:00:00+00:00", "veri_sonu": "2024-12-31"}), encoding="utf-8")
    x, = motor_bekcisi.donmus_veri(B)
    assert x["kimlik"] == "M-donmus_veri-nasa-sicaklik" and "31.12.2025, 84 gün geçti, sınır 60 gün" in x["kanit"]


# --- FAO -----------------------------------------------------------------------------------------------------------------

SIMDI = datetime(2026, 12, 23, tzinfo=timezone.utc)


def _fao(acik=True, istek=None):
    def opener(req, timeout=0):
        if istek is not None:
            istek.append(req.full_url)
        if not acik or "fenixservices" not in req.full_url:
            raise OSError("HTTP Error 521")
        pp = "/PP?" in req.full_url
        return io.BytesIO(json.dumps({"data": [
            {"Area Code": 223, "Item Code": 15, "Year": y, "Element": "Producer Price (USD/tonne)" if pp else "Yield",
             "Element Code": 5532 if pp else 5412, "Unit": "USD" if pp else "kg/ha", "Value": 3000 + y} for y in (2023, 2024)]}).encode())
    return opener


def test_fao_haftada_bir_okunur_kapaliyken_son_iyi_okuma_kullanilir(tmp_path):
    durum, yillar = tmp_path / "faostat-son.json", faostat.tum_yillar(SIMDI.date())
    assert yillar[0] == 2001 and yillar[-1] == 2026
    r = faostat.guncel(tmp_path / "a", yillar, durum, _fao(), SIMDI)
    assert {o["period"] for o in r["observations"]} == {"2023", "2024"} and json.loads(durum.read_text())["veri_sonu"] == "2024-12-31"
    istek = []
    r = faostat.guncel(tmp_path / "b", yillar, durum, _fao(istek=istek), SIMDI + timedelta(days=3))
    assert istek == [] and len(r["observations"]) == 2 and (tmp_path / "b" / "faostat-production.json").is_file()
    once = durum.read_bytes()
    r = faostat.guncel(tmp_path / "c", yillar, durum, _fao(acik=False), SIMDI + timedelta(days=30))
    assert r["status"] == "ok" and r["saklanan_kopya"].startswith("2026-12-23") and r["okunamadi"]["qcl"] and durum.read_bytes() == once
    assert json.loads((tmp_path / "c" / "faostat-observations.json").read_text(encoding="utf-8"))["observations"] == r["observations"]


def test_fao_hic_okunamadiysa_bos_kayit_saklanmaz(tmp_path):
    r = faostat.guncel(tmp_path, [2024], tmp_path / "d.json", _fao(acik=False), SIMDI)
    assert r["status"] == "unavailable" and not (tmp_path / "d.json").exists()


@pytest.mark.parametrize("gun, ilk", [(10, "release"), (60, "bulk")])
def test_bayat_release_faodan_sonra_denenir(tmp_path, gun, ilk):
    def opener(req, timeout=0):
        if req.full_url == faostat.RELEASE_KUNYE:
            return io.BytesIO(json.dumps({"indirme_zamani": (SIMDI - timedelta(days=gun)).isoformat()}).encode())
        raise OSError("kapalı")
    r = faostat.guncel(tmp_path, [2024], tmp_path / "d.json", opener, SIMDI)
    assert [x["method"] for x in r["attempts"]][1] == ilk


def test_dongude_yil_sabitlenmez():
    dongu = (KOK / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    fao = next(s for s in dongu.splitlines() if s.startswith("step faostat"))
    assert "--years" not in fao and "--durum" in fao
    assert dongu.index("export VERI_TAZE=") < dongu.index("periyot veri_tazele") < dongu.index("periyot kesif_motoru")
    gosterge = next(s for s in dongu.splitlines() if s.startswith("step indicators"))
    assert "config/official_tables.json" in gosterge and "faostat-production.json" in gosterge


def test_depodaki_seri_okunur():
    with gzip.open(KOK / "datasets" / "iklim" / vt.NASA, "rt", encoding="utf-8") as f:
        assert f.readline().startswith("nokta_turu,")
