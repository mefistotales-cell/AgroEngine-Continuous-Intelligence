"""Eşzamanlı yazım (app/ai_kopru.es_zamanli): işler aynı anda yürür, hata ötekileri düşürmez, aynı yayın iki kez yazılmaz (ağ ve model yok)."""
import threading
import time

import pytest

from app import ai_kopru, makale, model_router, yazi_masasi as ym
from app.analysis_queue import Queue


def test_isler_ayni_anda_yurur_sinir_asilmaz_hata_otekini_dusurmez():
    engel, kilit, durum = threading.Barrier(3, timeout=10), threading.Lock(), {"suren": 0, "en_cok": 0}

    def yap(i):
        with kilit:
            durum["suren"] += 1
            durum["en_cok"] = max(durum["en_cok"], durum["suren"])
        engel.wait()  # üç iş aynı anda gelmezse zaman aşımı
        with kilit:
            durum["suren"] -= 1
        if i == 4:
            raise ValueError("bozuk")
        return i * 10
    out = {i: (s, type(h).__name__) for i, s, h in ai_kopru.es_zamanli(iter(range(6)), yap, 3)}
    assert durum["en_cok"] == 3 and len(out) == 6
    assert out[4] == (None, "ValueError") and out[5] == (50, "NoneType")


def test_is_ancak_yer_acilinca_istenir_ve_tek_isci_sirayla_calisir():
    istenen = []

    def isler():
        for i in range(5):
            istenen.append(i)
            yield i
    akis = ai_kopru.es_zamanli(isler(), lambda i: i, 2)
    next(akis)
    assert len(istenen) == 2, "süre ve adet sınırına iş alınırken bakılır"
    akis.close()
    assert [i for i, _, _ in ai_kopru.es_zamanli(iter("abc"), str, 1)] == ["a", "b", "c"]


def test_kopya_akibeti_karismaz(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_USAGE_DB", str(tmp_path / "k.duckdb"))
    ana = ai_kopru.ac("deneme", lambda y, **k: "{}")
    a, b = ana.kopya(), ana.kopya()
    a({}), b({})
    a.sonuc(True), b.sonuc(False, ["neden"])
    with model_router._db() as db:
        assert sorted(x for (x,) in db.execute("SELECT sonuc FROM ai_cagri").fetchall()) == ["kabul", "ret"]


@pytest.mark.parametrize("isci", [1, 4])
def test_yazi_masasi_kuyrugu_paralel_bitirir(tmp_path, monkeypatch, isci):
    """Altı konu, biri ötekinin yayınlarıyla aynı, biri geçmiyor: sonuç işçi sayısına bağlı değildir; süre kısalır."""
    db = str(tmp_path / "h.duckdb")
    konu = [{"anahtar": f"k{i}", "puan": 9, "tarih": "2026-12-23", "doi": [], "notlar": {"n": i}, "arama": "x", "urun_metni": "", "ulke": "", "iliski": {},
             "ana": [{"no": 1, "tur": "ana araştırma", "baslik": "b", "yil": 2025, "metin": "Yield rose by 12%.", "kaynak": f"https://doi.org/10.1/{0 if i == 1 else i}"}]} for i in range(6)]
    monkeypatch.setattr(ym.knowledge, "latest", lambda *a, **k: [])
    monkeypatch.setattr(ym, "_havuz_konulari", lambda k, istekler=None: konu)
    monkeypatch.setattr(ym.Hafiza, "ac", lambda db: object())
    monkeypatch.setattr(ym.uygulanabilirlik, "dosya", lambda ana, *a, **k: ana)
    monkeypatch.setattr(ym.makale, "sonuc_kaydi", lambda c, k, **ek: {"status": "editor_review", "baslik": "b", "kaynaklar": [x["kaynak"] for x in k], "govde": c})
    kopruler = []

    def yaz(plan, kaynaklar, notlar, rota, *a):
        kopruler.append(rota)
        time.sleep(0.2)
        if notlar["n"] == 3:
            raise makale.YaziReddi({"yazi": {}, "duzeltmeler": ["yinelenen"], "yazar": "deepseek"})
        return f"yazı {notlar['n']}"
    monkeypatch.setattr(ym.makale, "yaz", yaz)
    basla = time.monotonic()
    r = ym.calistir(None, db, db, en_cok=50, rota=lambda *a, **k: "{}", isci=isci)
    sure = time.monotonic() - basla
    durum = {t["subject"]: t["status"] for t in Queue.load(db).tasks.values()}
    # Eşit puanda anahtarı büyük olan önce: k1 yazılır, aynı yayınlı k0 ilki sürerken de başlamaz.
    assert durum == {"k1": "done", "k2": "done", "k3": "pending", "k4": "done", "k5": "done"}
    assert (r["yazi"], r["denetimden_gecmedi"], r["aday"]) == (4, 1, 5)
    assert isci == 1 and sure >= 1.0 or isci == 4 and len({id(k) for k in kopruler}) == 5
