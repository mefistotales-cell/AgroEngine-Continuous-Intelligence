"""agtech_discovery hata görünürlüğü: stres testinde 3 ardışık "diger" hatasının nedeni günlüğe düşmüyordu."""

import io
import json
from email.message import Message
from urllib.error import HTTPError, URLError

import pytest

from app import agtech_discovery as ad
from app import knowledge, robots_gate


def _http(code, retry_after=None):
    h = Message()
    if retry_after is not None:
        h["Retry-After"] = str(retry_after)
    return HTTPError("https://api.openalex.org/works", code, "x", h, io.BytesIO(b""))


class _Opener:
    def __init__(self, olaylar):
        self.olaylar = list(olaylar)

    def open(self, req, timeout=None):
        o = self.olaylar.pop(0)
        if isinstance(o, Exception):
            raise o

        class R(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        return R(o)


def test_429_bir_kez_bekleyip_yeniden_dener(monkeypatch):
    bekle = []
    op = _Opener([_http(429, 7), b"{}"])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    assert ad.fetch("https://api.openalex.org/works?x=1", sleep=bekle.append) == b"{}"
    assert bekle == [7]


def test_retry_after_ust_siniri(monkeypatch):
    bekle = []
    op = _Opener([_http(429, 9999), b"{}"])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    ad.fetch("https://api.openalex.org/works", sleep=bekle.append)
    assert bekle == [ad.RETRY_429_MAX_SN]


def test_ikinci_429_kodu_mesajda_ve_code_yok(monkeypatch):
    op = _Opener([_http(429), _http(429)])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    with pytest.raises(PermissionError) as e:
        ad.fetch("https://api.openalex.org/works", sleep=lambda s: None)
    assert "HTTP 429" in str(e.value)
    # robots.txt'de 429 "erişilemez" kalmalı (4xx serbestliğine dönmemeli)
    assert not isinstance(getattr(e.value, "code", None), int)


def test_403_yeniden_denenmez(monkeypatch):
    bekle = []
    op = _Opener([_http(403)])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    with pytest.raises(PermissionError, match="HTTP 403"):
        ad.fetch("https://api.openalex.org/works", sleep=bekle.append)
    assert bekle == []


def test_robots_429_tumu_yasak_ve_neden_kayitta(tmp_path):
    robots_gate.clear()

    def fetch(url):
        raise PermissionError("HTTP 429 erişim veya kota engeli")

    out = tmp_path / "d.json"
    errors = ad.discover(out, terms=["x"], pause=0, fetch=fetch)
    assert len(errors) == 1 and "robots erişimi doğrulanamadı" in errors[0][1]
    robots_gate.clear()


def test_kismi_hata_gunluge_yazilir_ama_cikis_0(tmp_path):
    out = tmp_path / "d.json"
    out.write_text(json.dumps({"records": [{"doi": "a"}]}), encoding="utf8")
    akis = io.StringIO()
    assert ad.report([[2, "PermissionError: HTTP 429 erişim veya kota engeli"]], out, akis) == 0
    metin = akis.getvalue()
    assert "sorgu 2" in metin and "HTTP 429" in metin and "1 kayıt, 1 hata" in metin
    assert "anahtar var" in metin or "anahtar yok" in metin
    from app.stres_yurutucu import hata_sinifi
    assert hata_sinifi(metin, 1) == "429"


def test_hatayla_birlikte_hic_kayit_yoksa_cikis_1(tmp_path):
    out = tmp_path / "d.json"
    out.write_text(json.dumps({"records": []}), encoding="utf8")
    assert ad.report([[1, "URLError"]], out, io.StringIO()) == 1


def test_sonucsuz_govde_kapatilir_ve_sinif_gorunur(tmp_path):
    robots_gate.clear()

    def fetch(url):
        if str(url).endswith("/robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        return b'{"error":"rate limit","message":"daily quota"}'

    out = tmp_path / "d.json"
    errors = ad.discover(out, terms=["a", "b"], pause=0, fetch=fetch)
    assert len(errors) == 1
    assert "HTTP 429" in errors[0][1]
    akis = io.StringIO()
    assert ad.report(errors, out, akis) == 1
    from app.stres_yurutucu import hata_sinifi
    assert hata_sinifi(akis.getvalue(), 1) == "429"
    robots_gate.clear()


def test_rapor_hatasiz_cikis_0(tmp_path):
    out = tmp_path / "d.json"
    out.write_text(json.dumps({"records": []}), encoding="utf8")
    akis = io.StringIO()
    assert ad.report([], out, akis) == 0
    assert "0 kayıt, 0 hata" in akis.getvalue()


@pytest.mark.parametrize("hata", [_http(503), TimeoutError("timed out"), URLError(TimeoutError("timed out"))])
def test_gecici_hata_bir_kez_yeniden_denenir(monkeypatch, hata):
    bekle = []
    op = _Opener([hata, b"{}"])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    assert ad.fetch("https://api.openalex.org/works", sleep=bekle.append) == b"{}"
    assert bekle == [5]


def test_kalici_ag_hatasi_yeniden_denenmez(monkeypatch):
    op = _Opener([URLError("ad çözülemedi"), b"{}"])
    monkeypatch.setattr(ad, "build_opener", lambda *a: op)
    with pytest.raises(URLError):
        ad.fetch("https://api.openalex.org/works", sleep=lambda s: pytest.fail("beklememeliydi"))


def _tara(tmp_path, hatalar, sayi=20):
    """`hatalar`: {sorgu sırası: istisna ya da ham cevap}. Öteki her sorgu bir yayın döndürür. Döner: (hatalar, dosya, aranan)."""
    robots_gate.clear()
    aranan = []

    def fetch(url):
        if str(url).endswith("/robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        aranan.append(url)
        n = len(aranan)
        if isinstance(hatalar.get(n), Exception):
            raise hatalar[n]
        return hatalar.get(n) or json.dumps({"results": [{
            "id": f"https://openalex.org/W{n}", "doi": f"https://doi.org/10.1234/TARIM.{n}", "title": f"Drip irrigation of wheat, trial {n}",
            "publication_date": "2026-12-01", "authorships": []}]}).encode()

    out = tmp_path / "agtech" / "discovery.json"
    errors = ad.discover(out, terms=ad.QUERIES[:sayi], pause=0, fetch=fetch)
    robots_gate.clear()
    return errors, out, len(aranan)


@pytest.mark.parametrize("hata", [ad.ErisimEngeli(429), _http(503), TimeoutError("timed out"), b"<html>"])
def test_20_sorgudan_biri_hata_verince_19_sorgunun_kaydi_hafizada(tmp_path, hata):
    errors, out, aranan = _tara(tmp_path, {3: hata})
    assert aranan == 20 and [e[0] for e in errors] == [3]
    assert ad.report(errors, out, io.StringIO()) == 0
    db = tmp_path / "h.duckdb"
    say = knowledge.main(["--db", str(db), "--agtech-kesfi", str(out)])
    assert (say["okunan"], say["yeni"]) == (19, 19)
    kayitlar = knowledge.latest(db, ["research"])
    assert len(kayitlar) == 19
    assert all(k["payload"]["finding"].startswith("künye: bulgu metni okunmadı") and k["origin"] == "science" for k in kayitlar)
    # Aynı tarama ikinci kez: yeni kayıt yok
    say = knowledge.main(["--db", str(db), "--agtech-kesfi", str(out)])
    assert (say["yeni"], say["hafizada"]) == (0, 19)
    assert knowledge.store(db, [], "2026-12-22")["total_versions"] == 19


@pytest.mark.parametrize("hatalar,aranan", [({3: ad.ErisimEngeli(403)}, 3), ({3: ad.ErisimEngeli(401)}, 3),
                                            ({3: ad.ErisimEngeli(429), 4: ad.ErisimEngeli(429)}, 4)])
def test_erisim_ve_kota_engelinde_durur_eldeki_yazilir(tmp_path, hatalar, aranan):
    errors, out, n = _tara(tmp_path, hatalar)
    assert n == aranan and len(errors) == len(hatalar)
    veri = json.loads(out.read_text(encoding="utf8"))
    assert len(veri["records"]) == 2 and veri["errors"] == errors and veri["queries"] == 20


def test_ayri_429lar_kota_sayilmaz(tmp_path):
    errors, _, n = _tara(tmp_path, {3: ad.ErisimEngeli(429), 5: ad.ErisimEngeli(429)})
    assert n == 20 and len(errors) == 2


def test_hafizadaki_doi_konu_disi_ve_sinir(tmp_path):
    db, out = tmp_path / "h.duckdb", tmp_path / "d.json"
    # DOI hafızada başka biçimde ve başka anahtarla duruyor
    knowledge.store(db, [knowledge.entry("research", "doi:10.1/x|g1", {
        "title": "Wheat", "subjects": ["buğday"], "finding": "Yield rose 12%", "location": "-", "design": "-", "doi": "https://doi.org/10.1234/VAR"},
        ["https://doi.org/10.1234/var"], origin="science")], "2026-12-01")
    kayit = lambda doi, baslik: {"doi": doi, "title": baslik, "publication_date": "2026-12-01"}
    out.write_text(json.dumps({"records": [
        kayit("https://doi.org/10.1234/var", "Wheat irrigation"), kayit("", "Wheat irrigation"),
        kayit("https://doi.org/10.1234/tip", "Endoscopy water quality in hospitals"),
        kayit("https://doi.org/10.1234/a", "Wheat irrigation"), kayit("https://doi.org/10.1234/b", "Maize irrigation")]}), encoding="utf8")
    kayitlar, say = knowledge.from_agtech_kesfi(out, db, en_cok=1)
    assert [k["key"] for k in kayitlar] == ["agtech:10.1234/a"]
    assert say == {"okunan": 5, "yeni": 1, "hafizada": 1, "konu_disi": 1, "eksik_alan": 1, "sinir_asan": 1}


def test_dongude_kunye_taramadan_hemen_sonra_yazilir():
    from pathlib import Path
    satir = next(x for x in (Path(ad.ROOT) / "scripts/server/cycle.sh").read_text(encoding="utf-8").splitlines() if x.startswith("periyot agtech "))
    assert satir.index("app.agtech_discovery") < satir.index("--agtech-kesfi") < satir.index("app.agtech_catalog")
