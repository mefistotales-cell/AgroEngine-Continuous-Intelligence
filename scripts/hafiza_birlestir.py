"""Source intake hazine birleştirmesi (persist-memory ve kuru çalışma aynı kodu kullanır).

Kullanım: python scripts/hafiza_birlestir.py [gelen.duckdb] [hedef.duckdb]. Önceki veri silinmez (INSERT OR IGNORE;
durum tabloları INSERT OR REPLACE), eşiği aşan hazine sıkıştırılır, 90 MB üstü reddedilir."""
import duckdb
from pathlib import Path
import sys
incoming=Path(sys.argv[1] if len(sys.argv)>1 else 'incoming/research.duckdb').resolve()
dest=Path(sys.argv[2] if len(sys.argv)>2 else 'memory-data/archive/research.duckdb')
if not incoming.is_file():
    raise RuntimeError('Missing archive')
if not dest.exists():
    import shutil
    shutil.copyfile(incoming,dest)
else:
    c=duckdb.connect(str(dest))
    c.execute(f"ATTACH '{incoming}' AS incoming (READ_ONLY)")
    c.execute("BEGIN")
    for table in ('intake_versions','intake_sightings'):
        c.execute(f"INSERT OR IGNORE INTO {table} SELECT * FROM incoming.{table}")
    # Kalıcı bilgi birikimi: sürümler eklenir, hiçbiri silinmez.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='knowledge_entries'").fetchone()[0]:
        from app.knowledge import DDL
        c.execute(DDL)
        c.execute("INSERT OR IGNORE INTO knowledge_entries SELECT * FROM incoming.knowledge_entries")
    # Model kullanımı (günlük kota sayacı) çalışmalar arasında kalıcı.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='model_usage'").fetchone()[0]:
        from app.model_router import DDL as USAGE_DDL
        c.execute(USAGE_DDL)
        c.execute("INSERT OR IGNORE INTO model_usage SELECT * FROM incoming.model_usage")
    # Çalışma özeti (run ledger) ve kaynak devre kesici geçmişi.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='run_ledger'").fetchone()[0]:
        from app.run_ledger import DDL as LEDGER_DDL
        c.execute(LEDGER_DDL)
        c.execute("INSERT OR IGNORE INTO run_ledger SELECT * FROM incoming.run_ledger")
    # V9 B: gösterge gözlemleri (sürümlü; değer değişirse yeni satır, eskisi silinmez).
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='indicator_observations'").fetchone()[0]:
        from app.comparison.indicators import DDL as INDICATOR_DDL
        c.execute(INDICATOR_DDL)
        c.execute("INSERT OR IGNORE INTO indicator_observations SELECT * FROM incoming.indicator_observations")
    # Kaynak erişim hafızası (Aşama 4.1): onarım zincirinin öğrendiği yol ve ardışık sonuç; yalnız GitHub
    # okuması yazar, en son çalışmanın satırı geçerlidir.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='erisim_hafizasi'").fetchone()[0]:
        from app.erisim_onarim import DDL as HAFIZA_DDL
        c.execute(HAFIZA_DDL)
        c.execute("INSERT OR REPLACE INTO erisim_hafizasi SELECT * FROM incoming.erisim_hafizasi")
    # Ortam başarı hafızası (V7 §25): yalnız ortam='github' satırları; sunucu satırları server-sync.yml ile
    # yazılır ve gelen (eski) kopya onları ezmez.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='kaynak_ortam_basari'").fetchone()[0]:
        from app.toplama_paketi import ORTAM_DDL
        c.execute(ORTAM_DDL)
        c.execute("INSERT OR REPLACE INTO kaynak_ortam_basari SELECT * FROM incoming.kaynak_ortam_basari WHERE ortam = 'github'")
    # Bekleyen analiz kuyruğu: görev durumu değişir (bekliyor → tamamlandı), bu yüzden en son çalışmanın
    # satırı geçerlidir (INSERT OR REPLACE). Gelen arşiv data dalından geri yüklenip güncellendiği için eskisini içerir.
    # Sunucu tabloları (server_runs, turkey_candidates) yalnızca server-sync.yml ile yazılır; burada dokunulmaz.
    if c.execute("SELECT count(*) FROM duckdb_tables() WHERE database_name='incoming' AND table_name='analysis_queue'").fetchone()[0]:
        from app.analysis_queue import DDL as QUEUE_DDL, COLUMNS as QUEUE_COLUMNS
        c.execute(QUEUE_DDL)
        cols = ", ".join(QUEUE_COLUMNS)
        c.execute(f"INSERT OR REPLACE INTO analysis_queue ({cols}) SELECT {cols} FROM incoming.analysis_queue")
    c.execute("COMMIT")
    c.close()
# Birincil anahtarlı tabloya yazım dosyayı büyütür (boş bloklar kalır; 16 Aralık 2026 ölçümü: 130 yeni satır
# +12,6 MB). Eşiği aşan hazine, satır sayısı ve kısıtlar aynı kalarak yeniden yazılır; satır silinmez.
if dest.exists():
    from app.consistency import shrink_if_large
    try:
        shrink_if_large(dest)
    except Exception as e:  # sıkıştırma hatası boyut denetimini atlatmaz
        print("::warning::Hazine sıkıştırılamadı:", type(e).__name__, str(e)[:160])
if dest.stat().st_size > 90_000_000:
    raise RuntimeError('Archive exceeds Git data branch limit; migrate to object storage')
