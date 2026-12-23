"""OpenAlex günlük hakkı: kurum kanalları günde bir kez okunur, son bölüm araştırma havuzuna kalır (22 Aralık 2026)."""
import json
from pathlib import Path

import pytest

from app import dis_kaynak_erisim as dke, multilingual_pilot as mp, source_intake as si
from app.comparison import science

ARAMA = "https://api.openalex.org/works?search=maize&per-page=10"
LISTE = "https://api.openalex.org/works?filter=doi:10.1/a|10.1/b"


@pytest.fixture(autouse=True)
def temiz():
    dke.KALAN_USD.clear()
    yield
    dke.KALAN_USD.clear()


def _kaynak(ad, **ek):
    return {"name": ad, "region": "ABD", "language": "en", "homepage": "https://openalex.org/" + ad, "topics": [], "enabled": True, **ek}


def test_openalex_kanali_gunde_bir_kez_okunur(tmp_path, monkeypatch):
    kaynaklar = [_kaynak("I1", api="openalex_kurum", openalex_kurum="I1"), _kaynak("I2", api="openalex_kurum", openalex_kurum="I2"),
                 _kaynak("I3", api="openalex_kurum", openalex_kurum="I3"), _kaynak("haber")]
    okunan, bozuk = [], {"I2"}

    def oku(s, day):
        okunan.append(s["name"])
        if s["name"] in bozuk:
            return {"name": s["name"], "status": "failed", "error": "HTTP Error 429", "items": []}
        if s["name"] == "I3":
            return {"name": "I3", "status": "ok", "method": "haftalik", "atlandi": "haftalık", "items": []}
        return {"name": s["name"], "status": "ok", "method": "api" if s.get("api") else None, "feed_url": "u",
                "items": [{"url": f"https://doi.org/10.1/{s['name']}", "title": s["name"], "published": day, "suggested_category": "arastirma"}]}
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(si, "registry", lambda: kaynaklar)
    monkeypatch.setattr(si, "read_source", oku)
    yol = tmp_path / "gunluk.json"
    ilk = si.run(tmp_path / "1", yol)
    assert sorted(okunan) == ["I1", "I2", "I3", "haber"] and len(ilk["candidates"]) == 2
    okunan.clear()
    bozuk.clear()
    iki = si.run(tmp_path / "2", yol)
    assert sorted(okunan) == ["I2", "I3", "haber"], "okunan kanal yeniden sorulmaz; hata alan ve günü gelmeyen sorulur"
    assert sorted(c["title"] for c in iki["candidates"]) == ["I1", "I2", "haber"], "haber sayısı düşmez"
    assert [r.get("onbellek") for r in iki["sources"]] == [True, None, None, None]
    okunan.clear()
    yol.write_text("bozuk", encoding="utf-8")
    si.run(tmp_path / "3", yol)
    assert "I1" in okunan, "bozuk dosya okumayı durdurmaz"
    assert si._onbellek_anahtari(kaynaklar[0], "2026-12-22") != si._onbellek_anahtari(kaynaklar[0], "2026-12-23"), "ertesi gün yeniden okunur"
    assert len(json.loads(yol.read_text(encoding="utf-8"))) == 2


def test_son_hak_havuza_kalir():
    giden = []
    istemci = lambda **ek: mp.Istemci(get=lambda u: giden.append(u) or b"{}", robots_get=lambda u: b"User-agent: *\nAllow: /\n", sleep=lambda s: None, **ek)
    istemci().ham(ARAMA)
    dke.openalex_kalan_yaz(ARAMA, {"X-RateLimit-Remaining-USD": "0.2"})
    with pytest.raises(mp.Erisilemedi, match="havuzuna ayrıldı"):
        istemci().ham(ARAMA)
    with pytest.raises(RuntimeError, match="havuzuna ayrıldı"):
        science.get_json(ARAMA)
    istemci().ham(LISTE)
    istemci(ayrilan=0).ham(ARAMA)
    assert giden == [ARAMA, LISTE, ARAMA], "liste sorgusu ucuzdur, havuzun araması durmaz"
    dke.openalex_kalan_yaz(ARAMA, {})
    dke.openalex_kalan_yaz("https://api.crossref.org/works", {"X-RateLimit-Remaining-USD": "9"})
    assert dke.KALAN_USD == {"openalex": 0.2}


def test_dongu_onbellegi_kalici_klasore_yazar():
    metin = (Path(__file__).resolve().parents[1] / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert 'app.source_intake "$OUT" "$STATE/openalex-gunluk.json"' in metin
