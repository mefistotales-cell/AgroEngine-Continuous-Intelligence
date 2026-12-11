# Sistem sağlık görünümü (V2 §17)

`scripts/sistem_paneli.py` mevcut gözlem kaynaklarını tek görünümde birleştirir. Yeni izleme altyapısı, sunucu servisi ya da veritabanı kurmaz. Yalnız okur:
- `data` dalının arşiv klasörü: `server-status.json`, `analysis-queue.json`, `gaps-registry.json`, DuckDB arşivleri;
- GitHub Actions REST API: depo açık olduğu için anahtarsız okunur; `GITHUB_TOKEN` varsa yalnız istek başlığında kullanılır, hiçbir yere yazılmaz.

Ölçülemeyen gösterge "ölçülmedi" ve nedenini yazar. Tek bir okuma hatası diğer göstergeleri durdurmaz.

```
python scripts/sistem_paneli.py --arsiv DATA_DALI_ARCHIVE_KOPYASI --out KLASOR --github
```

Uyarı eşikleri:
- analiz kuyruğunda 48 saatten eski bekleyen kayıt (`health_check` ile aynı);
- son sunucu döngüsünde başarısız adım;
- son 10 çalışmada başarı oranı %80'in altında olan iş akışı;
- 7 günde 10'dan fazla çağrının hiçbiri başarılı olmayan yapay zekâ sağlayıcısı;
- 80 MB'ı geçen arşiv (data dalı sınırı 90 MB);
- zamanlanmış iş gecikmesi;
- açık sistem sağlığı issue'su;
- başarısız geri yükleme testi.

**Sınır.** CPU yalnız sunucunun 1 dakikalık yük ortalamasıdır. Sunucu döngüsü adım başına süre ve bellek kaydetmiyor (`cycle.sh`). Bunun eklenmesi dondurma sonrasına (14 Aralık 13.50 TSİ) önerildi. Panelin bir iş akışına bağlanması da dondurma sonrasıdır; o zamana kadar elle çalıştırılır.

## Anlık görüntü: 11 Aralık 2026 08:10 UTC

Girdi: `data` dalı `6c0de65` (11 Aralık 05:06 UTC) ve GitHub Actions. Değerler ölçülmüştür.

Oluşturma: 2026-12-11T08:10:00Z · sunucu kod sürümü `fb400c5` · yalnız okur; ölçülemeyen gösterge 'ölçülmedi' yazar.

| # | Gösterge | Değer | Kaynak |
|---|---|---|---|
| 1 | Aktif ve başarısız motorlar | {"son_dongu": "20261211T040341Z", "calisan": 19, "basarisiz": [], "son_donguler_adim_basarisi": {}, "katki_yok": ["draft", "editor_feedback", "indicators", "pdf_tables"]} | research.server_runs, run_ledger |
| 2 | Son başarılı araştırma | 20261211T040341Z · yas_saat: 4.1 | server_runs: science adımı |
| 3 | Son başarılı hafıza yazma | 20261211T050239Z · yas_saat: 3.1; eklenen_surum: 1794 | data dalı server-status.json (synced_at) + run_ledger |
| 4 | Kaynak erişim durumu | {"kayitli": 168, "calisan": 119, "basarisiz": 49, "bozuk_ornek": ["ABARES", "AHDB", "AMIS", "Agbiz South Africa", "Agri-Pulse", "Agrodigital", "Agronotizie", "All About Feed", "CEPEA", "CONAB"]} | run_ledger 48707878959 |
| 5 | Araştırma kuyruğu | {"done": 97, "pending": 5} · en_eski_bekleyen_saat: 88.5 | research.analysis_queue |
| 6 | Bilgi hazinesi büyüklüğü (satır) | {"analysis_queue": 102, "audit_results": 20, "comparisons": 124, "cost_doc_progress": 15, "cost_observations": 2565, "cross_verifications": 703, "decisions": 15, "feasibility_studies": 1, "indicator_observations": 2716, "indicator_verifications": 5, "intake_sightings": 7188, "intake_versions": 4073, "knowledge_entries": 6294, "livestock_identity": 30460, "livestock_records": 30460, "livestock_versions": 30460, "model_usage": 926, "open_data_records": 3773, "review_queue_listings": 282, "run_ledger": 44, "server_runs": 34, "source_files": 1, "source_yield": 3, "target_progress": 4, "turkey_candidates": 481} | research.duckdb tablo satırları |
| 7 | Yeni benzersiz kayıtlar (24 saat) | {"intake_versions": 709, "knowledge_entries": 1794} | intake_versions.first_seen, knowledge_entries.recorded |
| 8 | Bilgi açıkları | {"practice_absent": 87, "indicator_behind": 10, "data_missing": 1, "superseded": 19} | data dalı gaps-registry.json |
| 9 | Yapay zekâ başarı oranı (7 gün) | {"claude": "44/44", "gemini": "0/62", "groq": "106/340", "mistral": "0/177", "ollama": "0/23", "openrouter": "14/249", "sambanova": "0/31"} | research.model_usage (sunucu ve iş akışı çağrıları) |
| 10 | CPU, RAM ve disk | {"load1": 0.09, "bellek_bos_mb": 3037, "bellek_toplam_mb": 3915, "disk_bos_gb": 70.3} · zaman: 20261211T041951Z; not: CPU yalnız 1 dakikalık yük ortalaması; adım başına süre ve bellek kaydı yok | server-status.json |
| 11 | Veritabanı boyutları | {"research": 62.9, "consistency": 37.5, "tuik": 64.2} · birim: MB; sinir: 90 MB (data dalı tek dosya) | data dalı archive/ |
| 12 | Son yedekleme | 2026-12-10T10:50:54Z · sonuc: success; url: https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/actions/runs/48529183013 | backup.yml |
| 13 | Son geri yükleme testi | success · zaman: 2026-12-10T10:50:54Z | backup.yml 'Geri yükleme testi' adımı |
| 14 | GitHub Actions | {"source-intake.yml": {"son": "success", "zaman": "2026-12-11T03:56:55Z", "son10": "1/10"}, "server-sync.yml": {"son": "success", "zaman": "2026-12-11T06:47:10Z", "son10": "10/10"}, "health-check.yml": {"son": "success", "zaman": "2026-12-11T06:42:24Z", "son10": "10/10"}, "backup.yml": {"son": "success", "zaman": "2026-12-10T10:50:54Z", "son10": "3/3"}, "test.yml": {"son": "success", "zaman": "2026-12-11T07:35:49Z", "son10": "10/10"}, "provider-check.yml": {"son": "success", "zaman": "2026-12-10T19:59:16Z", "son10": "4/4"}, "pilot-report.yml": {"son": "success", "zaman": "2026-12-10T19:39:55Z", "son10": "3/3"}, "medas-monthly.yml": {"son": null, "zaman": null, "son10": "0/0"}} | GitHub Actions REST |
| 15 | Hata ve gecikme uyarıları | ["Analiz kuyruğunda 5 kayıt bekliyor; en eskisi 88.5 saat (sınır 48)", "source-intake.yml son 10 çalışmanın 1'i başarılı (%10)", "Yapay zekâ sağlayıcısı gemini: 7 günde 62 çağrının hiçbiri başarılı değil", "Yapay zekâ sağlayıcısı mistral: 7 günde 177 çağrının hiçbiri başarılı değil", "Yapay zekâ sağlayıcısı ollama: 7 günde 23 çağrının hiçbiri başarılı değil", "Yapay zekâ sağlayıcısı sambanova: 7 günde 31 çağrının hiçbiri başarılı değil", "Sistem sağlığı issue'su #251 açık"] · zamanlama: ok; saglik_issue: {"numara": 251, "durum": "open", "guncelleme": "2026-12-11T06:42:11Z"} | server-status.github_schedule, health-check issue, yukarıdaki eşikler |

## Uyarılar

- Analiz kuyruğunda 5 kayıt bekliyor; en eskisi 88.5 saat (sınır 48)
- source-intake.yml son 10 çalışmanın 1'i başarılı (%10)
- Yapay zekâ sağlayıcısı gemini: 7 günde 62 çağrının hiçbiri başarılı değil
- Yapay zekâ sağlayıcısı mistral: 7 günde 177 çağrının hiçbiri başarılı değil
- Yapay zekâ sağlayıcısı ollama: 7 günde 23 çağrının hiçbiri başarılı değil
- Yapay zekâ sağlayıcısı sambanova: 7 günde 31 çağrının hiçbiri başarılı değil
- Sistem sağlığı issue'su #251 açık
