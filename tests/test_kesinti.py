"""Sağlayıcı kesintisi: Gemini 402, DeepSeek'e erişilememesi ve yedek; istek katmanından yazı masası ve panel kuyruğuna kadar (ağ yok)."""
import http.client
import io
import json
import urllib.error
import urllib.request

import pytest

from app import ai_kopru, model_draft as md, model_router as r, panel_besleme, uygulanabilirlik, yazi_masasi as ym
from app.comparison.draft import independent_review
from tests.ornek_yazi import UYGUN, yazi
from tests.test_yazi_masasi import _gorev, _hazir
from tests.test_yenilik_takibi import _opener

BAKIYE = {"is_available": True, "balance_infos": [{"currency": "USD", "total_balance": "9"}]}


class _Yanit(io.BytesIO):
    def read(self, *a):
        return super().read()


def _kod(kod):
    return lambda: urllib.error.HTTPError("https://x", kod, "x", {}, io.BytesIO(b'{"error": {"message": "red"}}'))


class Ag:
    """Bütün sağlayıcıların arkasındaki ağ. ariza: {sunucu ya da model adının parçası: hata üreten işlev}; arızasız olan yazıyı yazar ya da denetler."""

    def __init__(self):
        self.giden, self.ariza, self.bakiye = [], {}, BAKIYE

    def __call__(self, istek, timeout=0):
        url = istek.full_url
        self.giden.append(url)
        model = json.loads(istek.data).get("model", "") if istek.data else ""
        for parca, hata in self.ariza.items():
            if parca in url or parca in model:
                h = hata()
                if isinstance(h, http.client.HTTPException):
                    y = _Yanit()
                    y.read = lambda *a: (_ for _ in ()).throw(h)
                    return y
                raise h
        if url.endswith("/user/balance"):
            return _Yanit(json.dumps(self.bakiye).encode())
        denetim = "verdict" in json.loads(istek.data)["messages"][0]["content"]
        return _Yanit(json.dumps({"choices": [{"message": {"content": json.dumps(UYGUN if denetim else yazi())}}]}).encode())

    def say(self, parca):
        return sum(parca in u for u in self.giden)


@pytest.fixture
def ag(monkeypatch):
    a = Ag()
    monkeypatch.setattr(urllib.request, "urlopen", a)
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *x, **k: [])
    monkeypatch.setattr(r, "USAGE", [])
    monkeypatch.setattr(md, "DEEPSEEK_BALANCE", {})
    for ad in ("MODEL_KAPALI", "MODEL_USAGE_DB", "MODEL_PROVIDER", "MODEL_YEDEK", "NANOGPT_API_KEY", "ZERO_SPEND", "MODEL_DAILY_LIMITS", "DEEPSEEK_MIN_BALANCE_USD"):
        monkeypatch.delenv(ad, raising=False)
    for ad, deger in {"DEEPSEEK_API_KEY": "d", "GEMINI_API_KEY": "g", "MODEL_ORDER": "deepseek", "PAID_PROVIDERS": "deepseek,nanogpt",
                      "NANOGPT_MODEL": "x/y"}.items():
        monkeypatch.setenv(ad, deger)
    return a


def _yedekli(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "n")


def _iste():
    return r.route({"a": 1}, system="verdict", validate=lambda t: True)


# --- Gemini 402 ---

def test_gemini_kapaliyken_anahtari_dursa_da_hic_cagrilmaz(ag, monkeypatch):
    monkeypatch.setenv("MODEL_ORDER", "gemini,deepseek")
    _iste()
    assert ag.say("google") == 0 and r.last_provider() == "deepseek"


def test_gemini_yeniden_acilirsa_402_bir_kez_gorulur_deepseek_surdurur(ag, monkeypatch):
    monkeypatch.setenv("MODEL_ORDER", "gemini,deepseek")
    monkeypatch.setenv("MODEL_KAPALI", "")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    ag.ariza["google"] = _kod(402)
    for _ in range(4):
        _iste()
        assert r.last_provider() == "deepseek"
    assert ag.say("generateContent") == 1 and r.cooling("gemini")[1] == "HTTP 402 ödeme"
    assert ag.say("chat/completions") == 4 and r.cooling("deepseek") is None, "Gemini'nin borcu DeepSeek'i durdurmaz"


# --- DeepSeek'e erişilemiyor ---

ARIZA = {
    "anahtar reddi": ("deepseek", _kod(401), 1, "anahtar reddedildi"), "yasak": ("chat/completions", _kod(403), 1, "anahtar reddedildi"),
    "bakiye bitti": ("chat/completions", _kod(402), 1, "HTTP 402 ödeme"), "sunucu hatası": ("chat/completions", _kod(503), 3, "erişim kesintisi"),
    "zaman aşımı": ("chat/completions", TimeoutError, 3, "erişim kesintisi"), "bakiye okunamıyor": ("balance", lambda: urllib.error.URLError("x"), 3, "erişim kesintisi"),
    "yarıda kopma": ("chat/completions", lambda: http.client.IncompleteRead(b"x"), 3, "erişim kesintisi"),
}


@pytest.mark.parametrize("ad", ARIZA)
def test_deepseek_arizasinda_istek_sinirli_kalir(ag, ad):
    """23 Aralık 2026: devre kesici yalnız 402'yi biliyordu; öteki arızalarda her iş üç dakikaya kadar yeniden bekliyordu."""
    parca, hata, deneme, neden = ARIZA[ad]
    ag.ariza[parca] = hata
    for _ in range(10):
        with pytest.raises(RuntimeError):
            _iste()
    assert ag.say(parca) == deneme and r.cooling("deepseek")[1] == neden


def test_bozuk_bakiye_cevabi_adimi_dusurmez(ag):
    ag.bakiye = ["beklenmeyen"]
    with pytest.raises(RuntimeError, match="bakiyesi okunamadı"):
        _iste()
    assert ag.say("chat/completions") == 0, "bakiye bilinmeden ücretli istek gitmez"


def test_kesinti_bitince_bir_denemeyle_doner(ag):
    from datetime import datetime, timedelta, timezone
    ag.ariza["chat/completions"] = _kod(503)
    for _ in range(5):
        with pytest.raises(RuntimeError):
            _iste()
    eski = (datetime.now(timezone.utc) - timedelta(minutes=r.KESINTI_DK + 1)).isoformat()
    for u in r.USAGE:
        u["ts"] = eski
    with pytest.raises(RuntimeError):
        _iste()
    assert ag.say("chat/completions") == 4 and r.cooling("deepseek"), "süre dolunca tek deneme; tutmazsa bekleme yenilenir"
    for u in r.USAGE:
        u["ts"] = eski
    ag.ariza.clear()
    _iste()
    assert r.cooling("deepseek") is None


def test_gecersiz_cevap_ve_kisa_kesinti_beklemeye_almaz():
    r.USAGE.clear()
    for hata in ("Model çağrısı başarısız: HTTP 503", "geçersiz JSON", "Model çağrısı başarısız: TimeoutError", "Model çağrısı başarısız: HTTP 503"):
        r.record("deepseek", False, hata)
    assert r.cooling("deepseek") is None
    r.USAGE.clear()


# --- yedek ---

def test_yedek_yalniz_deepseek_susunca_dener(ag, monkeypatch):
    _yedekli(monkeypatch)
    _iste()
    assert ag.say("nano-gpt") == 0 and r.last_provider() == "deepseek"
    ag.ariza["deepseek"] = _kod(503)
    for _ in range(5):
        _iste()
        assert r.last_provider() == "nanogpt"
    assert ag.say("nano-gpt") == 5 and ag.say("deepseek.com/chat") == 4


def test_yedek_izinsiz_ya_da_kapaliyken_denenmez(ag, monkeypatch):
    _yedekli(monkeypatch)
    ag.ariza["deepseek"] = _kod(503)
    for ad, deger in (("PAID_PROVIDERS", "deepseek"), ("MODEL_KAPALI", "nanogpt"), ("MODEL_YEDEK", "")):
        with monkeypatch.context() as m:
            m.setenv(ad, deger)
            assert r.yedek() == []
            with pytest.raises(RuntimeError):
                _iste()
    assert ag.say("nano-gpt") == 0


def test_deepseek_calisirken_yedek_denetci_olmaz(ag, monkeypatch):
    """Yedek model zor metinlerde hataların yarısını kaçırdı: DeepSeek'in yazısına önce DeepSeek'in ikinci bakışı bakar."""
    _yedekli(monkeypatch)
    monkeypatch.setenv("MODEL_ORDER", "nanogpt,deepseek")
    monkeypatch.setenv("NANOGPT_DENETCI_MODEL", "denetci/m")
    assert r.denet(r.route, {"a": 1}, "verdict", lambda t: True, "deepseek")[1] is True and r.last_provider() == "nanogpt_denetci"
    ag.giden.clear()
    for ad in r.PAKET_DENETCILERI:  # asıl denetçiler yokken eski kural geçerlidir
        monkeypatch.setitem(r.KEYS, ad, ("ANAHTAR_YOK",))
    assert r.denet(r.route, {"a": 1}, "verdict", lambda t: True, "deepseek")[1] is False and ag.say("nano-gpt") == 0
    ag.ariza["deepseek"] = _kod(503)
    r.denet(r.route, {"a": 1}, "verdict", lambda t: True, "deepseek")
    assert r.last_provider() == "nanogpt"
    assert "yedek model denetledi" in panel_besleme._denetim_notu({"verdict": "uygun", "reviewer": "nanogpt"})
    assert "yedek" not in panel_besleme._denetim_notu({"verdict": "uygun", "reviewer": "deepseek"})


# --- uçtan uca: yazı masası ve panel kuyruğu ---

def _dongu(db):
    return ym.calistir(None, db, db, rota=ai_kopru.ac("yazi_masasi", None), opener=_opener(), isci=1)


def _panelde(db):
    return [x for x in panel_besleme.adaylar(db) if x["tur"] == "yazi"]


@pytest.mark.parametrize("kod", [401, 402, 503])
def test_iki_saglayici_da_susunca_yazi_bekler_panele_girmez_donunce_yazilir(ag, monkeypatch, tmp_path, kod):
    _yedekli(monkeypatch)
    db = _hazir(tmp_path)
    ag.ariza |= {"deepseek": _kod(kod), "nano-gpt": _kod(kod)}
    s = _dongu(db)
    assert (s["yazi"], s["hata"]) == (0, 1) and _gorev(db)["status"] == "pending" and _panelde(db) == []
    ag.ariza.clear()
    r.USAGE.clear()
    s = _dongu(db)
    assert s["yazi"] == 1 and _gorev(db)["status"] == "done" and len(_panelde(db)) == 1


def test_denetci_susarsa_denetimsiz_yazi_panele_girmez(ag, monkeypatch, tmp_path):
    """DeepSeek yazdı, denetime sıra gelince kesildi, yedek de yok: yazı kaybolmaz ve panele girmez; dönünce yalnız denetimi yapılır."""
    db, asil = _hazir(tmp_path), Ag.__call__

    def yalniz_yazar(self, istek, timeout=0):
        if istek.data and "verdict" in json.loads(istek.data)["messages"][0]["content"]:
            self.giden.append("denetim")
            raise TimeoutError
        return asil(self, istek, timeout)
    with monkeypatch.context() as m:
        m.setattr(Ag, "__call__", yalniz_yazar)
        assert _dongu(db)["yazi"] == 0
    g = _gorev(db)
    assert g["status"] == "pending" and g["result"]["kalan"]["yazi"] and _panelde(db) == [] and ag.say("denetim") >= 1
    r.USAGE.clear()
    ag.giden.clear()
    assert _dongu(db)["yazi"] == 1 and ag.say("chat/completions") == 1, "yazı baştan yazılmaz"
    assert len(_panelde(db)) == 1


def test_deepseek_susunca_paketteki_denetci_bagimsiz_denetler(ag, monkeypatch, tmp_path):
    """24 Aralık 2026: DeepSeek bakiyesi tabanın altına inince yazıyı yazan model denetliyordu."""
    _yedekli(monkeypatch)
    db = _hazir(tmp_path)
    ag.bakiye = {"is_available": True, "balance_infos": [{"currency": "USD", "total_balance": "1.95"}]}
    assert _dongu(db)["yazi"] == 1 and ag.say("api.deepseek.com/chat") == 0
    d = _gorev(db)["result"]["denetim"]
    assert (d["writer"], d["reviewer"], d["ikinci_denetci"]) == ("nanogpt", "nanogpt_denetci", "nanogpt_denetci2") and d.get("bagimsiz") is not False
    (k,) = _panelde(db)
    assert "yedek model" not in k["source_verification_note"] and "İki ayrı model denetledi" in k["source_verification_note"]


def test_ikinci_denetci_susunca_yazi_beklemez_ve_editor_gorur(ag, monkeypatch, tmp_path):
    _yedekli(monkeypatch)
    db = _hazir(tmp_path)
    ag.ariza |= {"deepseek": _kod(503), "glm-5.4": _kod(503)}
    assert _dongu(db)["yazi"] == 1
    d = _gorev(db)["result"]["denetim"]
    assert d["reviewer"] == "nanogpt_denetci" and d["ikinci_denetci"] is None
    assert "İkinci denetçi cevap vermedi" in _panelde(db)[0]["source_verification_note"]


def test_iki_denetciden_biri_hata_bulursa_yazi_duzeltilir(ag, monkeypatch):
    _yedekli(monkeypatch)
    uygun, hatali = {"verdict": "uygun", "issues": ["üslup notu"]}, {"verdict": "düzeltilmeli", "issues": ["sayı yanlış"], "sentences": ["C."]}
    kanit = {"sources": [{"url": "https://x", "excerpt": "a"}]}
    for bir, iki in ((uygun, hatali), (hatali, uygun)):
        monkeypatch.setattr(r, "providers", lambda bir=bir, iki=iki: {"nanogpt_denetci": lambda *a: json.dumps(bir), "nanogpt_denetci2": lambda *a: json.dumps(iki)})
        d = independent_review({"draft": "C."}, {"facts": []}, kanit, writer="nanogpt")
        assert (d["verdict"], d["issues"], d["cumleler"]) == ("düzeltilmeli", ["sayı yanlış"], ["C."])
        assert (d["reviewer"], d["ikinci_denetci"]) == r.PAKET_DENETCILERI


def test_deepseek_susunca_yedek_yazar_denetler_ve_editor_gorur(ag, monkeypatch, tmp_path):
    _yedekli(monkeypatch)
    db = _hazir(tmp_path)
    ag.ariza |= {"deepseek": _kod(503), "glm": _kod(503)}
    assert _dongu(db)["yazi"] == 1
    d = _gorev(db)["result"]["denetim"]
    assert (d["writer"], d["reviewer"], d["bagimsiz"]) == ("nanogpt", "nanogpt", False)
    (k,) = _panelde(db)
    assert "yedek model denetledi" in k["source_verification_note"]
