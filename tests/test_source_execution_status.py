"""source_execution_status: GitHub'da sorgulanmayan kaynak ile sunucuda başarıyla sorgulanan kaynak karışmaz."""
import json
from pathlib import Path

from app import source_intake as si


def _r(ad, durum):
    return {"name": ad, "status": durum}


def test_sunucuya_yonlendirilen_basarili_sayilmaz_saglik_yoksa():
    d = si.source_execution_status([_r("A", "sunucuda"), _r("B", "ok"), _r("C", "failed")], None)
    assert d["sayim"] == {"github_basarili": 1, "github_basarisiz": 1, "sunucu_basarili": 0, "sunucu_basarisiz": 0,
                          "sunucu_sonucu_bilinmiyor": 1}
    assert d["dogrulanmis_calisan"] == 1 and d["sunucu_ozeti"] is None


def test_sunucu_sagligi_ile_ayri_sayim():
    r = [_r("A", "sunucuda"), _r("B", "sunucuda"), _r("C", "sunucuda")]
    d = si.source_execution_status(r, {"total": 3, "ok": 2, "failed": ["B"]})
    assert d["sayim"]["sunucu_basarili"] == 2 and d["sayim"]["sunucu_basarisiz"] == 1
    assert d["sayim"]["github_basarili"] == 0 and d["dogrulanmis_oran"] == round(2 / 3, 4)
    assert [x["execution"] for x in r] == ["sunucu_basarili", "sunucu_basarisiz", "sunucu_basarili"]
    assert d["sunucu_ozeti"] == {"total": 3, "ok": 2, "failed": 1}


def test_sunucu_durumu_sagligi_saklar(monkeypatch):
    from datetime import datetime, timezone
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    simdi = datetime(2026, 12, 16, 20, tzinfo=timezone.utc)
    govde = {"kaynak_yonlendirme": {"uretildi": "20261216T194328Z", "ilke": "sunucu", "kaynaklar": {"A": "sunucu"}},
             "server_sources": {"total": 1, "ok": 1, "failed": []}}
    yon, _ = si.sunucu_durumu(simdi=simdi, getir=lambda u: json.dumps(govde).encode())
    assert yon["*"] == "sunucu" and si.sunucu_durumu.saglik == {"total": 1, "ok": 1, "failed": []}
