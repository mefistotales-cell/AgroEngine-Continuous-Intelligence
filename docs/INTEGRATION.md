> **Kaldırıldı (22 Aralık 2026, editör kararı).** Bu belgedeki `app/integration.py` modülü ve onu çalıştıran `live-pilot.yml` depodan silindi; metin geçmiş kayıt olarak durur.

# Shared local integration
app.integration connects the existing research planner, site inventory, visual/calculation functions, engine registry and Master Orchestrator to a common run ID and SQLite file. Planning coverage is not actual web coverage. Source discovery is explicitly blocked until a real provider is connected. Site inventory is a local snapshot, not live validation. Visual preview does not mark publication steps complete. No automated publication.

Production work remains: real provider adapters, runtime orchestration and scheduler binding, authenticated control interface, evidence verification, backups, live Cloudflare publishing contract, end-to-end deployment tests. The repository is not a running production service.
