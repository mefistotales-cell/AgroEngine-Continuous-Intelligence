> **Kaldırıldı (22 Aralık 2026, editör kararı).** Bu belgedeki `app/engine_evolution.py` modülü ve onu çalıştıran `live-pilot.yml` depodan silindi; metin geçmiş kayıt olarak durur.

# Engine Evolution — V7 extension

This is a review-gated registry and routing scaffold, not a live plugin executor. Existing engines and research memory are unchanged. No candidate is installed, verified, or enabled automatically.

## Review lifecycle
Discover candidates weekly from official repositories, release notes, package indexes and technical research. Record exact versions, licensing, maintenance and security evidence. Compare incumbent and candidate on identical versioned test suites, with separate language/region/topic contexts. Record actual quality, cost and latency measurements; the scoring API accepts normalized measurements, it does not collect them.

Security, license and compatibility approval is mandatory. Promotion requires a comparable benchmark and by default five points improvement. Keep prior approved versions available, choose by context and filter unavailable engines. Rollback requires a reason. Registry entries should identify a specific engine version. Approval is a trusted operator action, not an automatic security audit.

## Pending
Real discovery provider, executable adapter protocol and isolated benchmark runner; authenticated admin interface and audit log for every approval/rollback; scheduler integration, durable backup, health checks and live routing. Do not execute untrusted repositories or install from discovered links automatically. Test in separate containers without production secrets. No Cloudflare publication changes.

## Run tests
python -m pytest -q tests/test_engine_evolution.py
