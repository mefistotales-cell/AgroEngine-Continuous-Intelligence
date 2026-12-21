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


CHECK = "python -m app.consistency check-sizes"
ARSIV_DOSYALARI = ("research.duckdb", "consistency.duckdb", "tuik.duckdb")


def _check_sizes_cagrilari(text):
    """İş akışındaki her `check-sizes` çağrısını (devam satırı dahil) tek metin olarak, sırayla döndürür."""
    satirlar = text.splitlines()
    cagrilar = []
    for i, s in enumerate(satirlar):
        if CHECK in s:
            parca = [s.strip()]
            j = i
            while satirlar[j].rstrip().endswith("\\") and j + 1 < len(satirlar):
                j += 1
                parca.append(satirlar[j].strip())
            cagrilar.append(" ".join(parca))
    return cagrilar


def _cagri(text, stage):
    eslesen = [c for c in _check_sizes_cagrilari(text) if f"--stage {stage} " in c + " "]
    assert len(eslesen) == 1, (stage, eslesen)
    return eslesen[0]


def test_pull_reads_hourly_watch_before_ingest():
    """Eşitleme, 4 saatlik paketi beklemeden saatlik bekçi dosyasını çeker; ingest sonrası boyut denetimi
    çıplak stat yerine aşama adlı check-sizes ile yapılır."""
    text = WF.read_text(encoding="utf-8")
    assert "/var/lib/agroengine/watch/github-watch.json" in text
    assert text.index("watch/github-watch.json") < text.index("apply-watch") < text.index("python -m app.server_sync ingest")
    assert "StrictHostKeyChecking=yes" in text and "PasswordAuthentication=no" in text
    # ingest -> check-sizes (server-sync:ingest-sonrasi), research.duckdb zorunlu
    i_ingest = text.index("python -m app.server_sync ingest")
    i_check = text.index("--stage server-sync:ingest-sonrasi")
    assert i_ingest < i_check
    assert CHECK in text[i_ingest:i_check]
    cagri = _cagri(text, "server-sync:ingest-sonrasi")
    assert "--dir memory-data/archive" in cagri
    assert "--required research.duckdb" in cagri
    # PR-1: çalışma kopyası data dalına yazılmaz; ingest sonrası ölçüm tanısaldır, sınır commit öncesi data-kapisi'nda.
    assert "--no-enforce" in cagri


def test_each_archive_database_is_under_the_size_guard():
    """Üç arşiv dosyası her check-sizes çağrısında ayrı ayrı denetlenir; 90.000.000 bayt sınırı korunur;
    sıkıştırma ve boyut denetimi doğru sıradadır; eksik zorunlu dosya sessizce atlanmaz."""
    from app import consistency

    text = WF.read_text(encoding="utf-8")
    cagrilar = _check_sizes_cagrilari(text)
    assert len(cagrilar) >= 4
    for cagri in cagrilar:
        for dosya in ARSIV_DOSYALARI:  # her dosya tam bir kez, zorunlu ya da isteğe bağlı olarak açıkça geçer
            n = cagri.split().count(dosya)
            assert n == 1, (dosya, cagri)
            assert f"--required {dosya}" in cagri or f"--optional {dosya}" in cagri, (dosya, cagri)
    # Eksik zorunlu dosya sessizce atlanmaz: research her çağrıda, consistency tutarlılık sonrası zorunlu
    assert all("--required research.duckdb" in c for c in cagrilar)
    assert "--required consistency.duckdb" in _cagri(text, "server-sync:consistency-sonrasi")
    assert "--required consistency.duckdb" in _cagri(text, "server-sync:target-progress-sonrasi")
    # Sıkıştırma öncesi ara ölçümler tanısaldır (--no-enforce var): >90 MB dosya shrink adımına ulaşabilmelidir
    for stage in ("server-sync:consistency-sonrasi",
                  "server-sync:target-progress-oncesi",
                  "server-sync:target-progress-sonrasi-sikistirma-oncesi"):
        assert "--no-enforce" in _cagri(text, stage), stage
    # PR-1: research çalışma kopyası Parquet'e yazılır ve data dalına gitmez; check-sizes ölçümleri tanısaldır.
    # 90 MB sınırı, eski research.duckdb geri dönüş kopyasına döndürüldükten sonra data-kapisi ile uygulanır.
    for stage in ("server-sync:ingest-sonrasi",
                  "server-sync:target-progress-sonrasi",
                  "server-sync:livestock-sonrasi"):
        assert "--no-enforce" in _cagri(text, stage), stage
    # data-kapisi: sync işinde tuik.duckdb varsa research ve tuik Parquet'i birlikte zorunlu (#546), yoksa yalnız research;
    # livestock-archive işinde yalnız research. Üç çağrının hepsi research Parquet'ini zorunlu tutar.
    assert text.count("app.hazine_store data-kapisi memory-data/archive --parquet-zorunlu research") == 3
    assert text.count("data-kapisi memory-data/archive --parquet-zorunlu research --parquet-zorunlu tuik") == 1
    assert text.index("eski-yerinde memory-data/archive --ad research") < text.index("data-kapisi memory-data/archive")
    # 90.000.000 bayt sınırı korunur; iş akışı sınırı yükselten --limit geçmez
    assert consistency.HARD_SIZE_LIMIT == 90_000_000
    assert not any("--limit" in c for c in cagrilar)
    # Sıra: ingest -> check-sizes; consistency run -> consistency-sonrasi (--no-enforce) -> feasibility ->
    # target_progress record -> shrink -> nihai check-sizes (zorunlu)
    i_ingest = text.index("python -m app.server_sync ingest")
    i_ingest_check = text.index("--stage server-sync:ingest-sonrasi")
    i_run = text.index("python -m app.consistency run --archive")
    i_run_check = text.index("--stage server-sync:consistency-sonrasi")
    i_feas = text.index("python -m app.feasibility")
    i_tp = text.index("python -m app.target_progress record")
    i_shrink = text.index("python -m app.consistency shrink --archive memory-data/archive/research.duckdb")
    i_son_check = text.index("--stage server-sync:target-progress-sonrasi ")
    assert i_ingest < i_ingest_check < i_run < i_run_check < i_feas < i_tp < i_shrink < i_son_check
    assert CHECK in text[i_son_check - 120:i_son_check]
    commit = text.split("data dalına yaz", 1)[-1]
    assert "archive/consistency.duckdb" in commit and "remote-consistency.duckdb" in commit
