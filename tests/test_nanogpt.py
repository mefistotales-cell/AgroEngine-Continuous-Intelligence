"""NanoGPT bağlantısı (paket): yazar DeepSeek V4 Pro, denetçiler GLM 5.3 ve 5.4, ikisi de susarsa DeepSeek; model adı açıkça istenir, izinsiz çağrılmaz (ağ yok)."""
from datetime import datetime
import json
from pathlib import Path

import pytest

from app import model_draft as md, model_router as r

ENV = {"DEEPSEEK_API_KEY": "d", "NANOGPT_API_KEY": "gizli", "MODEL_ORDER": "deepseek,nanogpt"}


def test_izinsiz_ve_anahtarsiz_cagrilmaz(monkeypatch):
    monkeypatch.delenv("MODEL_KAPALI", raising=False)
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek,nanogpt", "NANOGPT_API_KEY": ""}) == ["deepseek"]
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek"}) == ["deepseek"]
    assert r.order(ENV | {"PAID_PROVIDERS": "deepseek,nanogpt"}) == ["deepseek", "nanogpt"]
    assert "nanogpt" not in r.DEFAULT_ORDER + r.AUTONOMOUS_ORDER + r.DENETCILER


def _sunucu(monkeypatch, sira):
    """Sunucudaki yazı adımının ortamı; cevap(ad) sağlayıcının davranışıdır."""
    monkeypatch.delenv("MODEL_KAPALI", raising=False)
    for ad, deger in (ENV | {"PAID_PROVIDERS": "deepseek,nanogpt", "MODEL_ORDER": sira}).items():
        monkeypatch.setenv(ad, deger)
    monkeypatch.setattr(r, "USAGE", [])


def test_paket_modeli_yazar_baska_model_denetler(monkeypatch):
    dongu = (Path(__file__).parents[1] / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    assert 'YAZI_SIRASI="${YAZI_SIRASI:-nanogpt,deepseek}"' in dongu
    assert "COZUM_SURE=800 YAZI_SURE=800" in dongu, "süre yalnız yerel model yazarken uzar"
    for adim, sure in (("cozum_uretici", "COZUM_SURE"), ("yazi_masasi", "YAZI_SURE")):
        assert f'step {adim} timeout "${sure}" env MODEL_ORDER="$YAZI_SIRASI"' in dongu
    _sunucu(monkeypatch, "nanogpt,deepseek")
    giden = []
    monkeypatch.setattr(r, "providers", lambda: {ad: lambda *a, ad=ad: giden.append(ad) or '{"x": 1}' for ad in r.KEYS})
    r.route("{}", validate=lambda t: True)
    assert r.last_provider() == "nanogpt"
    assert r.denet(r.route, "{}", "s", lambda t: True, "nanogpt")[1] is True and giden == ["nanogpt", "nanogpt_denetci"]
    monkeypatch.setattr(r, "cooling", lambda n, now=None: (datetime(2030, 1, 1), "x") if n in r.PAKET_DENETCILERI else None)
    assert r.denet(r.route, "{}", "s", lambda t: True, "nanogpt")[1] is True and giden[-1] == "deepseek", "iki denetçi de susarsa DeepSeek denetler"


def test_paket_bitince_deepseek_surdurur(monkeypatch):
    _sunucu(monkeypatch, "nanogpt,deepseek")
    giden = []

    def paket(*a):
        giden.append("nanogpt")
        raise RuntimeError("HTTP 402: insufficient balance")
    monkeypatch.setattr(r, "providers", lambda: {"nanogpt": paket, **dict.fromkeys(r.PAKET_DENETCILERI, paket), "deepseek": lambda *a: giden.append("deepseek") or '{"x": 1}'})
    for _ in range(2):
        r.route("{}", validate=lambda t: True)
        assert r.last_provider() == "deepseek"
    assert giden == ["nanogpt", "deepseek", "deepseek"], "paketi biten sağlayıcı beklemeye alınır, her yazıda yeniden denenmez"
    cevap, bagimsiz = r.denet(r.route, "{}", "s", lambda t: True, "deepseek")
    assert cevap == '{"x": 1}' and bagimsiz is False, "paket susunca DeepSeek ikinci bakışla denetler ve bu yazılır"


def test_eszamanli_istek_siniri_dolunca_bekler_baska_hatada_beklemez(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.setenv("NANOGPT_MODEL", "x/y")
    uyku, sira = [], [RuntimeError("HTTP 429 Too many concurrent requests. Please wait"), RuntimeError("HTTP 429 Too many requests. Please slow down"), {"choices": [{"message": {"content": '{"a": 1}'}}]}]
    monkeypatch.setattr(md.time, "sleep", uyku.append)

    def post(*a, **k):
        c = sira.pop(0)
        if isinstance(c, Exception):
            raise c
        return c
    assert json.loads(md.nanogpt({}, post=post)) == {"a": 1} and uyku == [3, 6]
    sira[:] = [RuntimeError("HTTP 402 insufficient balance")]
    with pytest.raises(RuntimeError, match="402"):
        md.nanogpt({}, post=post)
    kesik = {"choices": [{"finish_reason": "length", "message": {"content": '{"a": 1'}}]}
    sira[:] = [kesik, {"choices": [{"finish_reason": "stop", "message": {"content": '{"a": 2}'}}]}]
    assert json.loads(md.nanogpt({}, post=post)) == {"a": 2} and sira == [], "yarıda kesilen cevap bir kez daha sorulur"
    sira[:] = [kesik, kesik, {"choices": []}]
    with pytest.raises(RuntimeError, match="kesildi"):
        md.nanogpt({}, post=post)
    assert uyku == [3, 6] and len(sira) == 1, "ikinci kez de kesilirse üçüncü istek gitmez"


def test_denetci_izni_ve_anahtari_paketle_ortaktir(monkeypatch):
    monkeypatch.delenv("MODEL_KAPALI", raising=False)
    izinli = ENV | {"PAID_PROVIDERS": "deepseek,nanogpt"}
    assert r.review_order(izinli)[:2] == list(r.PAKET_DENETCILERI) and not set(r.PAKET_DENETCILERI) & set(r.order(izinli)), "denetler, yazmaz"
    assert "nanogpt_denetci" not in r.review_order(ENV | {"PAID_PROVIDERS": "deepseek"})
    assert "nanogpt_denetci" not in r.review_order(izinli | {"NANOGPT_API_KEY": ""})
    monkeypatch.setenv("MODEL_KAPALI", "nanogpt")
    assert r.review_order(izinli) == ["deepseek"], "paket kapatılınca denetçisi de kapanır"


def test_denetci_yazandan_ayri_modeli_cagirir(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.setenv("NANOGPT_MODEL", "x/y")
    for ad in ("NANOGPT_DENETCI_MODEL", "NANOGPT_DENETCI2_MODEL"):
        monkeypatch.delenv(ad, raising=False)
    giden = []

    def post(url, body, headers, timeout):
        giden.append((url, body["model"]))
        return {"choices": [{"message": {"content": '{"a": 1}'}}]}
    md.nanogpt({}, post=post), md.nanogpt_denetci({}, post=post), md.nanogpt_denetci2({}, post=post)
    assert [m for _, m in giden] == ["x/y", md.NANOGPT_DENETCI, md.NANOGPT_DENETCI2] and all("/subscription/" in u for u, _ in giden), "hepsi yalnız paketten"


def test_model_adi_yoksa_istek_gitmez(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.delenv("NANOGPT_MODEL", raising=False)
    with pytest.raises(RuntimeError, match="not configured"):
        md.nanogpt({}, post=lambda *a, **k: pytest.fail("istek gitti"))


def test_istek_ve_cevap(monkeypatch, capsys):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.setenv("NANOGPT_MODEL", "x/y")
    giden = {}

    def post(url, body, headers, timeout):
        giden.update(url=url, body=body, headers=headers)
        return {"choices": [{"message": {"content": '```json\n{"a": 1}\n```'}}]}
    assert json.loads(md.nanogpt({"k": 1}, system="yönerge", post=post)) == {"a": 1}
    assert giden["url"] == "https://nano-gpt.com/api/subscription/v1/chat/completions" and giden["body"]["model"] == "x/y"
    assert giden["body"]["messages"][0]["content"] == "yönerge" and giden["headers"]["Authorization"] == "Bearer gizli"
    assert "gizli" not in capsys.readouterr().out
    for bozuk in ({}, {"choices": [{"message": {"content": "metin"}}]}):
        with pytest.raises(RuntimeError):
            md.nanogpt({}, post=lambda *a, **k: bozuk)


def _nano_402(monkeypatch, tmp_path, provider="nanogpt"):
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "kullanim.duckdb"))
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    monkeypatch.setattr(r, "_NANOGPT_402_SURECTE", set())
    monkeypatch.setattr(r, "_NANOGPT_KULLANIM", {"zaman": None, "acik": None})
    r.record(provider, False, "Model çağrısı başarısız: HTTP 402 Insufficient balance")
    # kayıt bu süreçte yeni 402 sayılır; önceki süreçten kalan 402'yi sınamak için iz silinir
    r._NANOGPT_402_SURECTE.clear()


@pytest.mark.parametrize("provider", ["nanogpt", "nanogpt_denetci", "nanogpt_denetci2"])
def test_nanogpt_402_beklemesi_paket_istegi_aciksa_kalkar(monkeypatch, tmp_path, provider):
    """1 Ocak 2027: NanoGPT 402 ile 24 saat bekletiliyordu; abonelik kullanım ucu paket isteğine izin veriyorsa bekleme kalkar."""
    _nano_402(monkeypatch, tmp_path, provider)
    monkeypatch.setattr(r, "nanogpt_paket_acik", lambda get=None: True)
    assert r.cooling(provider) is None


def test_nanogpt_402_beklemesi_paket_kapaliysa_ya_da_okunamazsa_surer(monkeypatch, tmp_path):
    _nano_402(monkeypatch, tmp_path)
    monkeypatch.setattr(r, "nanogpt_paket_acik", lambda get=None: False)
    bekleme = r.cooling("nanogpt")
    assert bekleme is not None and bekleme[1] == "HTTP 402 ödeme"


def test_ayni_surecte_yeni_402_gorulunce_uc_yeniden_sorulmaz(monkeypatch, tmp_path):
    _nano_402(monkeypatch, tmp_path)
    monkeypatch.setattr(r, "nanogpt_paket_acik", lambda get=None: True)
    assert r.cooling("nanogpt") is None
    r.record("nanogpt", False, "Model çağrısı başarısız: HTTP 402 Insufficient balance")
    assert r.cooling("nanogpt") is not None


def test_deepseek_402_beklemesi_nanogpt_ucuna_bakmaz(monkeypatch, tmp_path):
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "kullanim.duckdb"))
    monkeypatch.setattr(r, "nanogpt_paket_acik", lambda get=None: True)
    r.record("mistral", False, "Model çağrısı başarısız: HTTP 402 Insufficient balance")
    assert r.cooling("mistral") is not None


def test_kullanim_ucu_yorumu(monkeypatch):
    monkeypatch.setenv("NANOGPT_API_KEY", "gizli")
    acik = {"active": True, "routing": {"subscriptionRequestsPermitted": True, "subscriptionQuotaAvailable": True}}
    kapali = {"active": True, "routing": {"subscriptionRequestsPermitted": False, "subscriptionQuotaAvailable": False}}
    assert r.nanogpt_paket_acik(get=lambda: acik) is True
    assert r.nanogpt_paket_acik(get=lambda: kapali) is False
    assert r.nanogpt_paket_acik(get=lambda: {"active": False, "routing": {"subscriptionRequestsPermitted": True}}) is False

    def bozuk():
        raise OSError("ağ")
    assert r.nanogpt_paket_acik(get=bozuk) is False

