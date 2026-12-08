"""server-sync paket aktarımı: paket kesilerek bozulmamalı (8 Aralık 2026 olayı)."""
from pathlib import Path

import yaml

WF = Path(__file__).resolve().parents[1] / ".github/workflows/server-sync.yml"


def _read_step():
    steps = yaml.safe_load(WF.read_text(encoding="utf-8"))["jobs"]["sync"]["steps"]
    return next(s for s in steps if s.get("name", "").startswith("Sunucu paketini oku"))


def test_bundle_is_transferred_compressed_and_checked():
    step = _read_step()
    run = step["run"]
    assert "gzip -c" in run and "gunzip -c bundle.json.gz > bundle.json" in run
    # Düz JSON'u bayt sınırıyla kesmek yasak: kesilen paket JSON hatasıyla eşitlemeyi durdurur.
    assert "head -c 5000000" not in run
    assert int(step["env"]["MAX_GZ"]) >= 20_000_000
    # Aşım ve eksik gelme durumunda açık hata verilir.
    assert "aşıyor" in run and "eksik geldi" in run and "stat -c%s" in run


def test_consistency_decisions_are_read_before_the_run():
    text = WF.read_text(encoding="utf-8")
    assert "python -m app.consistency decisions" in text
    assert text.index("app.consistency decisions") < text.index("app.consistency run")
    assert "Tutarlılık kararları bu çalışmada okunamadı" in text


def test_pull_reads_hourly_watch_before_ingest():
    """Eşitleme, 4 saatlik paketi beklemeden saatlik bekçi dosyasını çeker."""
    text = WF.read_text(encoding="utf-8")
    assert "/var/lib/agroengine/watch/github-watch.json" in text
    assert text.index("watch/github-watch.json") < text.index("apply-watch") < text.index("python -m app.server_sync ingest")
    assert "StrictHostKeyChecking=yes" in text and "PasswordAuthentication=no" in text
    assert 'memory-data/archive/research.duckdb)" -le 90000000' in text


def test_each_archive_database_is_under_the_size_guard():
    text = WF.read_text(encoding="utf-8")
    assert text.count('memory-data/archive/research.duckdb)" -le 90000000') >= 2
    assert text.count('memory-data/archive/consistency.duckdb)" -le 90000000') >= 2
    commit = text.split("data dalına yaz", 1)[-1]
    assert "archive/consistency.duckdb" in commit and "remote-consistency.duckdb" in commit
