"""Kesin sıfır API harcaması denetimi: arşivdeki model_usage tablosundan ücretlendirilebilir çağrıları bulur.

- Claude yalnızca son denetçidir (yönetici rolü): günlük sınırı yoktur; --review-limit verilirse aşan çağrı ihlaldir.
- DeepSeek ön ödemeli bütçeyle izinlidir (editör, 11 Aralık 2026, pilot dönemi); günlük çağrı sınırı
  22 Aralık 2026'da kalktı. Harcamanın üst sınırı bakiye tabanıyla koddadır (app.model_draft.deepseek).
- NanoGPT aylık paketle izinlidir (editör, 23 Aralık 2026); abonelik adresi bakiyeden düşmez, paket bitince DeepSeek sürdürür.
- Diğer ücretlendirilebilir sağlayıcılara (Ollama bulut) --since sonrasında yapılan HER çağrı ihlaldir (çıkış 1).
- OpenRouter'da ":free" ile bitmeyen model adı uyarıdır (otomatik seçim fiyatı 0 olan modeli seçer; adı yine de kontrol edilir).
- Groq, Gemini ve SambaNova ücretsiz katmanda çağrılır; hesapta ödeme yöntemi tanımlı değilse harcama oluşamaz.
  Bu, kod dışında hesap ayarıyla doğrulanır (docs/ZERO_SPEND.md).
Çıktı: SPEND {...} satırı.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.model_router import BILLABLE  # noqa: E402

REVIEWER = "claude"  # ücretli denetçi (22 Aralık 2026'dan beri kapalı; açılırsa ihlal sayılmaz)

BUTCELI = {"deepseek", "nanogpt", "nanogpt_denetci", "nanogpt_denetci2"}  # editör izinli, ücretli sağlayıcılar (DeepSeek ön ödemeli, NanoGPT paketli); günlük çağrı sınırı yok (editör, 22 Aralık 2026)


def audit(rows, since, review_limit=None):
    """rows: (day, provider, model, ok) demetleri. Saf işlev. review_limit: Claude'un günlük üst sınırı; None ise sınır yok."""
    after = [r for r in rows if str(r[0]) >= since]
    violations = [r for r in after if r[1] in BILLABLE and r[1] != REVIEWER and r[1] not in BUTCELI]
    butceli = {}
    for r in after:
        if r[1] in BUTCELI:
            butceli.setdefault((r[1], str(r[0])), []).append(r)
    per_day = {}
    for r in after:
        if r[1] == REVIEWER:
            per_day.setdefault(str(r[0]), []).append(r)
    over = {d: len(v) for d, v in per_day.items() if review_limit is not None and len(v) > review_limit}
    violations += [r for d in over for r in per_day[d][review_limit:]]
    warnings = [r for r in after if r[1] == "openrouter" and r[3] and not str(r[2]).endswith(":free")]
    by_provider = {}
    for _, provider, _, ok in after:
        p = by_provider.setdefault(provider, {"calls": 0, "ok": 0})
        p["calls"] += 1
        p["ok"] += bool(ok)
    history = sorted({(str(r[0]), r[1]) for r in rows if r[1] in BILLABLE and str(r[0]) < since})
    return {"since": since, "calls_by_provider": by_provider,
            "billable_calls": [{"day": str(d), "provider": p, "model": m, "ok": bool(o)} for d, p, m, o in violations],
            "openrouter_check": sorted({str(r[2]) for r in warnings}),
            "billable_before_since": [{"day": d, "provider": p} for d, p in history],
            "review_calls_by_day": {d: len(v) for d, v in sorted(per_day.items())}, "review_limit": review_limit,
            "budgeted_calls_by_day": {f"{p} {d}": len(v) for (p, d), v in sorted(butceli.items())},
            "status": "ihlal" if violations else ("bütçeli ücretli çağrı" if butceli else
                                                  "yalnızca bütçeli son denetim" if per_day else "sıfır harcama")}


def load(db):
    import duckdb
    con = duckdb.connect(db, read_only=True)
    try:
        names = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
        if "model_usage" not in names:
            return []
        return con.execute("SELECT day, provider, model, ok FROM model_usage ORDER BY ts").fetchall()
    finally:
        con.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sıfır API harcaması denetimi (yalnızca okur)")
    ap.add_argument("--db", required=True)
    ap.add_argument("--since", required=True, help="Sıfır harcama kipinin başladığı gün (YYYY-AA-GG)")
    ap.add_argument("--review-limit", type=int, default=None, help="Claude son denetim günlük üst sınırı (verilmezse sınır yok)")
    a = ap.parse_args(argv)
    result = audit(load(a.db), a.since, a.review_limit)
    print("SPEND " + json.dumps(result, ensure_ascii=False))
    for v in result["billable_calls"]:
        print(f"::error::Ücretlendirilebilir çağrı: {v['day']} {v['provider']} {v['model']}")
    for m in result["openrouter_check"]:
        print(f"::warning::OpenRouter model adı ':free' ile bitmiyor, fiyatını kontrol edin: {m}")
    return 1 if result["billable_calls"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
