"""Kesin sıfır API harcaması denetimi: arşivdeki model_usage tablosundan ücretlendirilebilir çağrıları bulur.

- Ücretlendirilebilir sağlayıcıya (Claude, Ollama bulut) --since tarihinden sonra yapılan HER çağrı ihlaldir (çıkış 1).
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


def audit(rows, since):
    """rows: (day, provider, model, ok) demetleri. Saf işlev."""
    after = [r for r in rows if str(r[0]) >= since]
    violations = [r for r in after if r[1] in BILLABLE]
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
            "status": "ihlal" if violations else "sıfır harcama"}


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
    a = ap.parse_args(argv)
    result = audit(load(a.db), a.since)
    print("SPEND " + json.dumps(result, ensure_ascii=False))
    for v in result["billable_calls"]:
        print(f"::error::Ücretlendirilebilir çağrı: {v['day']} {v['provider']} {v['model']}")
    for m in result["openrouter_check"]:
        print(f"::warning::OpenRouter model adı ':free' ile bitmiyor, fiyatını kontrol edin: {m}")
    return 1 if result["billable_calls"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
