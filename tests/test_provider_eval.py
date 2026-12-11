import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import provider_eval as pe  # noqa: E402


def test_checks():
    good_tr = {"seo_title": "Mısır verimi", "draft": ("Türkiye'de mısır verimi için bu çalışma, çiftçi ve üretim açısından "
                                                     "önemli bir karşılaştırma sunar. " * 6)}
    assert pe.check_turkce(good_tr)[0]
    assert not pe.check_turkce({"seo_title": "x", "draft": "Maize yield in Turkey is lower. " * 20})[0]
    assert pe.check_uzun({"code": "zk-4471"})[0] and not pe.check_uzun({"code": "ZK-4472"})[0]
    assert pe.check_bilim({"relevant_ids": [2]})[0] and not pe.check_bilim({"relevant_ids": [1, 2]})[0]
    assert pe.check_sayi({"summary": "Türkiye 9394.4 kg/ha, İtalya 10730.7 kg/ha (2023)."})[0]
    assert not pe.check_sayi({"summary": "Türkiye 9394 kg/ha, İtalya 10730.7 kg/ha."})[0]  # sayı yuvarlanmış
    assert not pe.check_sayi({"summary": "Türkiye 9394.4, İtalya 10730.7; fark %15."})[0]  # yeni sayı


def test_needle_in_middle_of_long_text():
    text = pe.TASKS["uzun"][0]["text"]
    assert len(text) > 20000 and 0.4 < text.index("ZK-4471") / len(text) < 0.6


def test_error_kinds():
    assert pe.error_kind("HTTP 429 ... tokens per day (TPD)") == "günlük kota"
    assert pe.error_kind("HTTP 429 Rate limit reached ... per minute") == "dakikalık sınır"
    assert pe.error_kind("HTTP 413 Request too large") == "istek büyük"
    assert pe.error_kind("HTTP 402 A payment method is required") == "ödeme istiyor"


def test_run_task_and_render():
    payload, check = pe.TASKS["bilim"]
    ok = pe.run_task(lambda p, s: json.dumps({"relevant_ids": [2]}), payload, check)
    bad = pe.run_task(lambda p, s: "metin", payload, check)
    err = pe.run_task(lambda p, s: (_ for _ in ()).throw(RuntimeError("HTTP 429 tokens per day (TPD)")), payload, check)
    assert ok["ok"] and not bad["json"] and err["error"] == "günlük kota"
    row = {"provider": "groq", "model": "m", "score": 1, "json_rate": 0.5, "avg_seconds": 1.0, "errors": ["günlük kota"],
           "tasks": {"turkce": ok, "uzun": bad, "bilim": ok, "sayi": err}}
    text = pe.render([row], {"ok": True, "used": "groq", "note": ""})
    assert "| groq | m | ✅ | ❌ | ✅ | ❌ |" in text and "çalışıyor" in text


def test_fallback_uses_next_provider(monkeypatch):
    from app import model_router as router
    monkeypatch.setattr(router, "providers", lambda: {"groq": lambda p, s=None: json.dumps(
        {"summary": "Türkiye 9394.4 kg/ha, İtalya 10730.7 kg/ha (2023)."})})
    monkeypatch.setattr(router, "record", lambda *a, **k: None)
    r = pe.fallback_check(["groq"])
    assert r["ok"] and r["used"] == "groq" and r["task_ok"]


def test_source_claim_and_calculation_checks():
    assert pe.check_kaynak({"a": "K1", "b": "k2", "c": "K3"})[0]
    assert not pe.check_kaynak({"a": "K3", "b": "K2", "c": "K1"})[0]  # yakın sayılı çeldirici karıştı
    good = {"claims": [{"text": "Haziran ekimi daha verimli", "quote": "Haziran ekimi, Temmuz ekimine göre ortalama %12 daha yüksek verim verdi"},
                       {"text": "Damla daha az su", "quote": "damla sulama, karık sulamaya göre %31 daha az su kullandı"}],
            "unanswerable": ["Azotlu gübre dozu kanıtta yok"]}
    assert pe.check_iddia(good)[0] and pe.unsupported(good) == (2, 0)
    made_up = {"claims": good["claims"] + [{"text": "Dekara 25 kg azotlu gübre önerilir", "quote": "25 kg azot"}],
               "unanswerable": []}
    assert not pe.check_iddia(made_up)[0] and pe.unsupported(made_up) == (3, 1)
    paraphrase = {"claims": [{"text": "x", "quote": "Haziran ekimi %12 daha iyi"}, good["claims"][1]],
                  "unanswerable": ["gübre"]}
    assert not pe.check_iddia(paraphrase)[0]  # alıntı birebir değil
    assert pe.check_hesap({"gelir_tl_da": 11750, "brut_kar_tl_da": "3320,0", "basabas_fiyat_tl_kg": 6.744})[0]
    assert not pe.check_hesap({"gelir_tl_da": 11750, "brut_kar_tl_da": 3320, "basabas_fiyat_tl_kg": 6.74})[0]
    assert pe.COST["verim_kg_da"] * pe.COST["fiyat_tl_kg"] == pe.COST_ANSWERS["gelir_tl_da"]


def test_budget_stops_new_models_and_report_shows_metrics(monkeypatch):
    def fake(payload, system=None):
        t = payload["task"]
        if "kaynak id" in t:
            return json.dumps({"a": "K1", "b": "K2", "c": "K3"})
        if "kanıtı kullanarak" in t:
            return json.dumps({"claims": [{"text": "x", "quote": "Dekara 25 kg azot verildi"}], "unanswerable": []})
        raise RuntimeError("HTTP 500 sunucu hatası")
    monkeypatch.setattr(pe.router, "providers", lambda: {"groq": fake})
    monkeypatch.setattr(pe, "models_for", lambda p, n: ["m1", "m2"])
    ticks = iter([0, 0, 1000])
    results, skipped = pe.evaluate(["groq"], 2, pause=0, budget=500, clock=lambda: next(ticks))
    assert [r["model"] for r in results] == ["m1"] and skipped == ["groq m2"]
    r = results[0]
    assert r["tasks"]["kaynak"]["ok"] and not r["tasks"]["iddia"]["ok"] and r["tasks"]["iddia"]["unsupported"] == 1
    text = pe.render(results, {"ok": False, "note": "x"}, skipped, 500)
    assert "| 1/7 |" in text and "Başarılı çağrı oranı:** 2/7" in text and "diğer 5" in text
    assert "- `HTTP 500 sunucu hatası`" in text
    assert "Desteksiz iddia oranı:** 1/1" in text and "- Kaynak: groq m1" in text and "denenmedi:** groq m2" in text


def test_each_task_measured_independently_and_quota_not_retried(monkeypatch):
    calls = []

    def flaky(payload, system=None):
        calls.append(payload["task"][:12])
        if len(calls) == 1:
            pe.md.EXHAUSTED.setdefault("groq", set()).add("m1")  # model_draft modeli "tükendi" sayar
            raise RuntimeError("groq m1: geçersiz JSON")
        assert not pe.md.EXHAUSTED.get("groq"), "önceki görevin hatası sonraki görevi etkilememeli"
        raise RuntimeError("HTTP 429 tokens per day (TPD) sk-abcdefghijklmnop")
    monkeypatch.setattr(pe.router, "providers", lambda: {"groq": flaky})
    monkeypatch.setattr(pe, "models_for", lambda p, n: ["m1"])
    results, _ = pe.evaluate(["groq"], 1, pause=0)
    t = results[0]["tasks"]
    assert len(calls) == 2  # kota hatasından sonra istek yok
    assert t["turkce"]["error"] == "geçersiz JSON" and t["uzun"]["error"] == "günlük kota"
    assert all(x["skipped"] and x["error"] == "günlük kota" for n, x in t.items() if n not in ("turkce", "uzun"))
    text = pe.render(results, {"ok": True, "used": "groq", "note": ""})
    assert "istek atılmayan görev:** 5" in text and "Başarılı çağrı oranı:** 0/2" in text
    assert pe.error_kind("groq: kullanılabilir model kalmadı — hepsi bu çalışmada tükendi") == "model atlandı (önceki hata)"
    assert pe._maskele("key sk-abcdefghijklmnop failed") == "key [gizli] failed"
