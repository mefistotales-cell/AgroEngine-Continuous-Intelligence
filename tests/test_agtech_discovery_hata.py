"""agtech_discovery hata görünürlüğü: stres testinde 3 ardışık "diger" hatasının nedeni günlüğe düşmüyordu."""

import io
import json
from email.message import Message
from urllib.error import HTTPError

import pytest

from app import agtech_discovery as ad
from app import robots_gate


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


def test_rapor_hatayi_gunluge_yazar_ve_cikis_1(tmp_path):
    out = tmp_path / "d.json"
    out.write_text(json.dumps({"records": [{"doi": "a"}]}), encoding="utf8")
    akis = io.StringIO()
    assert ad.report([[2, "PermissionError: HTTP 429 erişim veya kota engeli"]], out, akis) == 1
    metin = akis.getvalue()
    assert "sorgu 2" in metin and "HTTP 429" in metin and "1 kayıt, 1 hata" in metin
    assert "anahtar var" in metin or "anahtar yok" in metin
    from app.stres_yurutucu import hata_sinifi
    assert hata_sinifi(metin, 1) == "429"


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
