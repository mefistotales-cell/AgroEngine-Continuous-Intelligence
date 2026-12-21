"""90 MB DuckDB sıkıştırma güvenceleri, ölçüm günlükleri, sınırlı yeniden deneme ve iş akışı boyut denetimi testleri.

Tüm testler izole tmp_path üzerinde yerel olarak çalışır; canlı ağ, git veya iş akışı çağrısı yapmaz.
"""
import hashlib
import json
import os
from pathlib import Path

import duckdb
import pytest

from app import consistency as c

KOK = Path(__file__).resolve().parents[1]


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _kuculebilen_arsiv(path, n=20000):
    """Parça parça yazılıp yarısı silinmiş tablo: sıkıştırma dosyayı gerçekten küçültür."""
    with duckdb.connect(str(path)) as db:
        db.execute(
            "CREATE TABLE knowledge_entries ("
            "kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
            "PRIMARY KEY (kind, key, digest))"
        )
        for j in range(0, n, 1000):
            db.execute(
                "INSERT INTO knowledge_entries SELECT 'research', 'k' || (i + ?), 'd' || (i + ?), "
                "md5(i::VARCHAR) || md5((i + 1)::VARCHAR) FROM range(?) t(i)",
                [j, j, min(1000, n - j)],
            )
            db.execute("CHECKPOINT")
        db.execute("DELETE FROM knowledge_entries WHERE hash(key) % 2 = 0")
        db.execute("CHECKPOINT")


def _sikisik_arsiv(path, n=100):
    """Zaten sıkışık küçük arşiv (yeniden yazım küçültmez)."""
    with duckdb.connect(str(path)) as db:
        db.execute("CREATE TABLE t (k INT PRIMARY KEY, v VARCHAR)")
        db.execute("INSERT INTO t SELECT i, 'v' || i FROM range(?) r(i)", [n])
        db.execute("CHECKPOINT")


def _beklenmeyen_dosyalar(tmp_path, izinli):
    return sorted(p.name for p in tmp_path.iterdir() if p.name not in izinli)


def _attempt_loglari(stdout):
    out = []
    for line in stdout.splitlines():
        if line.startswith("ARCHIVE_SHRINK_ATTEMPT "):
            out.append(json.loads(line.split(" ", 1)[1]))
    return out


# 1 — Güvence 1: Atomik yedekleme ve bayt-bayt doğrulama ------------------------------------------------------------
def test_yedek_bayt_dogrulama_hatasinda_sikistirma_hic_baslamaz(tmp_path, monkeypatch):
    """Yedekleme/bayt karşılaştırması başarısızsa DuckDB hiç açılmaz, özgün DB ve WAL değişmez."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 1000)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"sahte-wal-icerik")
    db_sha, wal_sha = _sha(a), _sha(wal)

    duckdb_acildi = []
    monkeypatch.setattr(duckdb, "connect", lambda *x, **k: duckdb_acildi.append(x))
    # Geçici kopyanın SHA-256 doğrulamasını boz (kaynak ile .tmp farklıymış gibi)
    gercek_sha = c._sha256_and_size

    def bozuk_tmp_sha(p):
        boyut, ozet = gercek_sha(p)
        if Path(p).name.endswith(".tmp"):
            return boyut, "0" * 64
        return boyut, ozet

    monkeypatch.setattr(c, "_sha256_and_size", bozuk_tmp_sha)

    with pytest.raises(RuntimeError, match="Yedek bayt karşılaştırması başarısız"):
        c.shrink_if_large(a, limit=0)

    assert duckdb_acildi == []  # DuckDB bağlantısı hiç açılmadı
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_yedek_kopya_io_hatasinda_ozgun_db_ve_wal_korunur(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 1000)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"wal-verisi")
    db_sha, wal_sha = _sha(a), _sha(wal)

    monkeypatch.setattr(c.shutil, "copyfileobj", lambda *x, **k: (_ for _ in ()).throw(OSError("disk dolu")))
    with pytest.raises(OSError, match="disk dolu"):
        c.shrink_if_large(a, limit=0)

    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


# 2 — Güvence 2: WAL yaşam döngüsü ve başarısızlıkta birlikte korunma ------------------------------------------------
def test_wal_basarisiz_parmak_izi_uyusmazliginda_silinmez(tmp_path, monkeypatch):
    """Parmak izi uyuşmazlığında özgün DB de .wal da bayt-bayt korunur (eski _drop_wal hatası giderildi)."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 2000)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"")  # geçerli boş WAL dosyası
    db_sha, wal_sha = _sha(a), _sha(wal)

    sayac = iter([({"t": (1, 1)}, []), ({"t": (1, 2)}, [])])
    monkeypatch.setattr(c, "_fingerprint", lambda p: next(sayac))

    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is False and r["same_content"] is False
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_wal_kucultmeyen_sikistirmada_silinmez(tmp_path):
    """Sıkıştırma dosyayı küçültmezse (after >= before) özgün DB ve .wal aynen kalır."""
    a = tmp_path / "research.duckdb"
    _sikisik_arsiv(a, 50)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"")
    db_sha, wal_sha = _sha(a), _sha(wal)

    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is False and r["same_content"] is True
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_wal_yalniz_dogrulanmis_os_replace_sonrasinda_silinir(tmp_path, monkeypatch):
    """Başarılı sıkıştırmada .wal, os.replace(dest, path) anında hâlâ yerindedir ve yalnızca sonrasında silinir."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"")

    gercek_replace = os.replace
    wal_replace_aninda = []

    def izle_replace(src, dst):
        if Path(dst) == a:
            wal_replace_aninda.append(wal.exists())
        return gercek_replace(src, dst)

    monkeypatch.setattr(c.os, "replace", izle_replace)
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is True
    assert wal_replace_aninda == [True]  # os.replace öncesinde özgün WAL silinmedi
    assert not wal.exists()  # doğrulanmış os.replace sonrasında temizlendi
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_son_os_replace_hatasinda_ozgun_db_ve_wal_korunur(tmp_path, monkeypatch):
    """Yedek ve sıkıştırma başarılı olsa da nihai os.replace(dest, path) hata verirse özgün DB ve WAL korunur."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"")
    db_sha, wal_sha = _sha(a), _sha(wal)

    gercek_replace = os.replace

    def bozuk_son_replace(src, dst):
        if Path(dst) == a:
            raise OSError("deneme: nihai replace hatasi")
        return gercek_replace(src, dst)

    monkeypatch.setattr(c.os, "replace", bozuk_son_replace)
    with pytest.raises(OSError, match="nihai replace hatasi"):
        c.shrink_if_large(a, limit=0)

    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


# 3 — Güvence 3: Sınırlı yeniden deneme (maks +2 = toplam 3), kaynak izolasyonu ve ölçüm günlüğü --------------------
def test_yeniden_deneme_siniri_ve_kaynak_izolasyonu(tmp_path, monkeypatch, capsys):
    """90 MB sınırı (testte hard_limit=100) aşılırsa en fazla 2 ek deneme (toplam 3) yapılır.

    Her deneme önceki denemenin geçici çıktısından değil, doğrulanmış özgün yedeğin taze kopyasından başlar.
    Sonuç hâlâ sınır üstündeyse özgün DB + WAL korunur ve dosya adı + bayt bilgisiyle RuntimeError fırlatılır.
    """
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 4000)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"")
    db_sha, wal_sha = _sha(a), _sha(wal)

    kopya_kayitlari = []
    gercek_kopya = c._copy_file_atomic_verified

    def izle_kopya(src, dst):
        src_p, dst_p = Path(src), Path(dst)
        if ".shrink-work-" in dst_p.name and not dst_p.name.endswith(".wal"):
            # Önceki denemenin .shrink-out-* çıktısı mevcut olmamalı
            kalan_out = list(tmp_path.glob("*.shrink-out-*"))
            kopya_kayitlari.append((src_p.name, dst_p.name, kalan_out))
        return gercek_kopya(src, dst)

    monkeypatch.setattr(c, "_copy_file_atomic_verified", izle_kopya)

    with pytest.raises(RuntimeError) as exc_info:
        c.shrink_if_large(a, limit=0, hard_limit=100, max_extra_retries=2)

    err = str(exc_info.value)
    assert "research.duckdb" in err
    assert f"bytes={a.stat().st_size}" in err
    assert "attempts=3" in err

    # Toplam 3 deneme yapıldı (1 ilk + 2 ek), sonsuz döngü yok
    assert len(kopya_kayitlari) == 3
    for src_name, _dst_name, kalan_out in kopya_kayitlari:
        assert ".shrink-bak-" in src_name  # Her deneme özgün yedekten üretildi
        assert ".shrink-out-" not in src_name  # Asla önceki denemenin geçici çıktısından değil
        assert kalan_out == []  # Önceki denemenin çıktısı temizlenmiş

    # Günlük ölçüm alanları her denemede mevcut
    logs = _attempt_loglari(capsys.readouterr().out)
    assert [x["attempt"] for x in logs] == [1, 2, 3]
    for rec in logs:
        assert rec["max_attempts"] == 3
        assert rec["file"] == "research.duckdb"
        assert isinstance(rec["before"], int) and isinstance(rec["after"], int)
        assert isinstance(rec["duration_ms"], (int, float)) and rec["duration_ms"] >= 0
        assert rec["duckdb_version"] == duckdb.__version__
        assert set(rec["settings"].keys()) == {"threads", "memory_limit", "preserve_insertion_order"}
        assert rec["within_hard_limit"] is False

    # Özgün DB ve WAL bayt-bayt korundu, geçici artık kalmadı
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_duckdb_ayari_okunamazsa_olculemedi_kaydedilir():
    class _BozukConn:
        def execute(self, sql):
            raise RuntimeError("ayar okunamadi")

    ayarlar = c._read_duckdb_settings(_BozukConn())
    assert ayarlar == {
        "threads": "ölçülemedi",
        "memory_limit": "ölçülemedi",
        "preserve_insertion_order": "ölçülemedi",
    }


def test_sinir_alti_ve_ustu_esik_davranisi(tmp_path, capsys):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 6000)
    boyut = a.stat().st_size
    # Sınır altı: dokunulmaz
    assert c.shrink_if_large(a, limit=boyut) is None
    assert _attempt_loglari(capsys.readouterr().out) == []
    # Sınır üstü ve hard_limit altı: tek denemede sıkıştırır
    r = c.shrink_if_large(a, limit=boyut - 1, hard_limit=c.HARD_SIZE_LIMIT)
    assert r["replaced"] is True and r["after"] < boyut
    logs = _attempt_loglari(capsys.readouterr().out)
    assert len(logs) == 1 and logs[0]["attempt"] == 1 and logs[0]["within_hard_limit"] is True


# 4 — Güvence 4: Üç dosya ayrı ayrı boyut denetimi ve eksik dosya şeffaflığı ----------------------------------------
def test_boyut_denetimi_uc_dosyayi_ayri_raporlar_ve_eksigi_gizlemez(tmp_path, capsys):
    (tmp_path / "research.duckdb").write_bytes(b"x" * 100)
    (tmp_path / "consistency.duckdb").write_bytes(b"y" * 200)
    # tuik.duckdb yok -> sessizce atlanmamalı, YOK_ISTEGE_BAGLI olarak raporlanmalı
    rapor = c.check_archive_sizes(
        tmp_path,
        stage="deneme-asama",
        required=("research.duckdb", "consistency.duckdb"),
        optional=("tuik.duckdb",),
        hard_limit=500,
        enforce=True,
    )
    durumlar = {r["file"]: r for r in rapor}
    assert durumlar["research.duckdb"]["status"] == "OK" and durumlar["research.duckdb"]["bytes"] == 100
    assert durumlar["consistency.duckdb"]["status"] == "OK" and durumlar["consistency.duckdb"]["bytes"] == 200
    assert durumlar["tuik.duckdb"]["status"] == "YOK_ISTEGE_BAGLI" and durumlar["tuik.duckdb"]["bytes"] is None

    out = capsys.readouterr().out
    assert out.count("ARCHIVE_SIZE_CHECK ") == 3
    assert '"file": "tuik.duckdb"' in out and '"status": "YOK_ISTEGE_BAGLI"' in out


def test_boyut_denetimi_eksik_zorunlu_ve_sinir_ustunde_hata_verir(tmp_path):
    (tmp_path / "research.duckdb").write_bytes(b"x" * 600)
    # consistency.duckdb zorunlu ama yok; research.duckdb sınır üstünde
    with pytest.raises(RuntimeError) as exc_info:
        c.check_archive_sizes(
            tmp_path,
            stage="server-sync:target-progress-sonrasi",
            required=("research.duckdb", "consistency.duckdb"),
            optional=("tuik.duckdb",),
            hard_limit=500,
            enforce=True,
        )
    msg = str(exc_info.value)
    assert "server-sync:target-progress-sonrasi" in msg
    assert "file=research.duckdb" in msg and "bytes=600" in msg
    assert "file=consistency.duckdb" in msg and "EKSIK_ZORUNLU" in msg


def test_cli_check_sizes_alt_komutu(tmp_path, capsys):
    (tmp_path / "research.duckdb").write_bytes(b"a" * 50)
    c.main([
        "check-sizes",
        "--dir", str(tmp_path),
        "--stage", "cli-test",
        "--required", "research.duckdb",
        "--optional", "consistency.duckdb",
        "--optional", "tuik.duckdb",
        "--limit", "100",
    ])
    out = capsys.readouterr().out
    assert '"stage": "cli-test"' in out
    assert '"file": "consistency.duckdb"' in out
    assert '"file": "tuik.duckdb"' in out


# 5 — İş akışları statik kontrolleri (server-sync.yml ve source-intake.yml) -----------------------------------------
def test_server_sync_is_akisi_boyut_gorunurlugu_ve_target_progress_sonrasi_sikistirma():
    wf = (KOK / ".github/workflows/server-sync.yml").read_text(encoding="utf-8")
    # Çıplak stat -c%s arşiv kontrolleri kaldırıldı
    assert 'test "$(stat -c%s memory-data/archive/research.duckdb)"' not in wf
    assert 'test "$(stat -c%s memory-data/archive/consistency.duckdb)"' not in wf
    assert 'test "$(stat -c%s memory-data/archive/tuik.duckdb)"' not in wf
    # DuckDB sürüm kısıtı sabitlenmedi (karar gereği)
    assert "'duckdb>=1.1,<2'" in wf
    # target_progress record sonrasında sıkıştırma ve 3 dosyalı boyut kontrolü var
    i_tp = wf.index("python -m app.target_progress record")
    i_shrink = wf.index("python -m app.consistency shrink --archive memory-data/archive/research.duckdb", i_tp)
    i_check = wf.index("--stage server-sync:target-progress-sonrasi", i_shrink)
    assert i_tp < i_shrink < i_check
    for dosya in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
        assert dosya in wf[i_check:i_check + 220]


def test_source_intake_is_akisi_sikistirma_oncesi_sonrasi_kayit_ve_aciklayici_hata():
    wf = (KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    assert "'duckdb>=1.1,<2'" in wf
    assert 'test "$(stat -c%s archive/research.duckdb)"' not in wf
    i_pre = wf.index('stage="persist-memory:sikistirma-oncesi"')
    i_shrink = wf.index("shrink_if_large(dest)")
    i_post = wf.index('stage="persist-memory:sikistirma-sonrasi"')
    # PR-1: sabit 90 MB reddi çalışma kopyasından kaldırıldı; sınır data-kapisi ile commit öncesi uygulanır.
    i_limit = wf.index("app.hazine_store data-kapisi memory-data/archive --parquet-zorunlu research")
    assert i_pre < i_shrink < i_post < i_limit
    assert "if dest.stat().st_size > 90_000_000:" not in wf
    assert "--stage source-intake:editorial-queue-sonrasi" in wf


def test_source_intake_son_denetim_analiz_ozetinden_sonra_commit_oncesi_calisir():
    """persist-memory: 'Bekleyen analiz özeti' yazılabilir DuckDB bağlantısı açıp arşivi değiştirebilir; bu yüzden
    zorunlu son boyut denetimi (persist-memory:son-denetim) o adımdan sonra ve 'Commit and push archive' adımından
    hemen önce, arada başka adım olmadan çalışmalıdır."""
    import yaml

    wf = yaml.safe_load((KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["persist-memory"]["steps"]
    adlar = [s.get("name") for s in steps]
    i_merge = adlar.index("Merge research versions without overwriting previous data")
    i_ozet = adlar.index("Bekleyen analiz özeti")
    son = [i for i, s in enumerate(steps) if "persist-memory:son-denetim" in str(s.get("run", ""))]
    assert len(son) == 1  # son denetim tek yerde
    i_son = son[0]
    i_commit = adlar.index("Commit and push archive")
    assert "app.analysis_queue" in steps[i_ozet]["run"]
    assert i_merge < i_ozet < i_son < i_commit
    # PR-1: son denetim ile commit arasında Parquet yazımı, eski dosyayı geri alma ve data-kapisi vardır.
    assert [s.get("name", "").split(" (")[0] for s in steps[i_son + 1:i_commit]] == [
        "Parquet yaz ve doğrula", "Eski research.duckdb geri dönüş kopyasına döndürülür", "data yazım kapısı"]
    denetim = steps[i_son]["run"]
    assert "check-sizes" in denetim
    assert "--no-enforce" in denetim  # PR-1: çalışma kopyası ölçümü tanısaldır; sınır data-kapisi'nda
    assert "--limit" not in denetim  # varsayılan 90_000_000 bayt sınırı
    for dosya in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
        assert dosya in denetim
    # data dalındaki memory-data/app (consistency.py yok) modülü gölgeler: son denetim depo kökünden,
    # PYTHONPATH=queue-code ve çalışma dizinini sys.path'e koymayan python -P ile çalışır.
    assert steps[i_son].get("working-directory") in (None, ".")
    assert steps[i_son].get("working-directory") != "memory-data"
    assert steps[i_son].get("env", {}).get("PYTHONPATH") == "queue-code"
    satirlar = [s.strip() for s in denetim.splitlines() if "check-sizes" in s]
    assert len(satirlar) == 1
    assert satirlar[0].startswith("python -P -m app.consistency check-sizes ")
    assert "--dir memory-data/archive" in denetim
    assert "--dir archive " not in denetim
    assert steps[i_commit].get("working-directory") == "memory-data"


def _source_intake_check_sizes_adimlari():
    import yaml

    wf = yaml.safe_load((KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8"))
    return [s for s in wf["jobs"]["persist-memory"]["steps"] if "app.consistency check-sizes" in str(s.get("run", ""))]


def _check_sizes_satirlari(run):
    satirlar = run.splitlines()
    cagrilar = []
    for i, s in enumerate(satirlar):
        if "app.consistency check-sizes" not in s or s.strip().startswith("#"):
            continue
        metin = s.strip()
        j = i
        while metin.endswith(chr(92)):
            j += 1
            metin = metin[:-1].strip() + " " + satirlar[j].strip()
        cagrilar.append(shlex.split(metin))
    return cagrilar


def test_source_intake_memory_data_check_sizes_cagrilari_app_golgelemesine_karsi_korumali():
    """persist-memory içindeki her check-sizes çağrısı, data dalının memory-data/app paketinin app.consistency'yi
    gölgelemesine karşı korunmalı: ya depo kökünden çalışır ya da memory-data içinden python -P ile."""
    adimlar = _source_intake_check_sizes_adimlari()
    asamalar = {}
    for adim in adimlar:
        for parcalar in _check_sizes_satirlari(adim["run"]):
            assert parcalar[0] == "python"
            asamalar[parcalar[parcalar.index("--stage") + 1]] = (adim, parcalar)
    assert set(asamalar) == {"persist-memory:son-denetim", "source-intake:editorial-queue-sonrasi"}
    for asama, (adim, parcalar) in asamalar.items():
        guvenli_bayrak = parcalar[1:4] == ["-P", "-m", "app.consistency"]
        kokten = adim.get("working-directory") in (None, ".")
        assert guvenli_bayrak or kokten, (asama, adim.get("working-directory"), parcalar)
        if adim.get("working-directory") == "memory-data":
            assert guvenli_bayrak, asama
            assert adim.get("env", {}).get("PYTHONPATH") == "../queue-code"
    ed_adim, ed = asamalar["source-intake:editorial-queue-sonrasi"]
    assert ed_adim.get("name") == "Commit successful queue history"
    assert ed[1:5] == ["-P", "-m", "app.consistency", "check-sizes"]
    assert ed[ed.index("--dir") + 1] == "archive"
    assert "--no-enforce" in ed and "--limit" not in ed  # PR-1: sınır aynı adımda data-kapisi ile uygulanır
    for bayrak, dosya in (("--required", "research.duckdb"), ("--optional", "consistency.duckdb"),
                          ("--optional", "tuik.duckdb")):
        assert any(ed[i] == bayrak and ed[i + 1] == dosya for i in range(len(ed) - 1)), (bayrak, dosya)


def _data_dali_golgeleme_duzeni(tmp_path):
    """persist-memory düzenini taklit eder: kök altında queue-code (main kodu) ve data dalından gelen,
    consistency.py içermeyen memory-data/app paketi ile memory-data/archive."""
    kok = tmp_path / "runner"
    (kok / "memory-data" / "archive").mkdir(parents=True)
    (kok / "queue-code").symlink_to(KOK, target_is_directory=True)
    golge = kok / "memory-data" / "app"
    golge.mkdir()
    (golge / "__init__.py").write_text("", encoding="utf-8")
    (golge / "core.py").write_text("# data dalı eski app paketi\n", encoding="utf-8")
    assert not (golge / "consistency.py").exists()
    for ad in UC_DOSYA:
        (kok / "memory-data" / "archive" / ad).write_bytes(b"x" * 4096)
    return kok


def _calistir(argv, cwd, pythonpath):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONSAFEPATH")}
    env["PYTHONPATH"] = pythonpath
    return subprocess.run([sys.executable, *argv], cwd=str(cwd), env=env, capture_output=True, text=True, timeout=120)


def _adim_check_sizes_argv(asama):
    for adim in _source_intake_check_sizes_adimlari():
        for parcalar in _check_sizes_satirlari(adim["run"]):
            if parcalar[parcalar.index("--stage") + 1] == asama:
                return adim, parcalar
    raise AssertionError(asama)


def test_memory_data_app_golgelemesi_eski_cagriyi_dusurur_duzeltilmis_cagrilar_gecer(tmp_path):
    kok = _data_dali_golgeleme_duzeni(tmp_path)
    memory = kok / "memory-data"
    uc = ["--required", "research.duckdb", "--optional", "consistency.duckdb", "--optional", "tuik.duckdb"]

    # 1) Canlı hatanın yeniden üretimi: memory-data içinden, -P olmadan -> memory-data/app gölgeler.
    for asama in ("persist-memory:son-denetim", "source-intake:editorial-queue-sonrasi"):
        eski = _calistir(["-m", "app.consistency", "check-sizes", "--dir", "archive", "--stage", asama, *uc],
                         memory, "../queue-code")
        assert eski.returncode != 0
        assert "No module named app.consistency" in eski.stderr

    # 2) Düzeltilmiş son denetim: depo kökünden, iş akışındaki gerçek argv ile.
    son_adim, son_argv = _adim_check_sizes_argv("persist-memory:son-denetim")
    assert son_adim.get("working-directory") in (None, ".")
    assert son_adim["env"]["PYTHONPATH"] == "queue-code"
    assert son_argv[son_argv.index("--dir") + 1] == "memory-data/archive"
    r = _calistir(son_argv[1:], kok, son_adim["env"]["PYTHONPATH"])
    assert r.returncode == 0, r.stderr
    assert {d["status"] for d in _durumlar(r.stdout).values()} == {"OK"}
    assert set(_durumlar(r.stdout)) == set(UC_DOSYA)

    # 3) Düzeltilmiş editorial-queue denetimi: memory-data içinden, iş akışındaki gerçek argv ile.
    ed_adim, ed_argv = _adim_check_sizes_argv("source-intake:editorial-queue-sonrasi")
    assert ed_adim.get("working-directory") == "memory-data"
    assert ed_adim["env"]["PYTHONPATH"] == "../queue-code"
    r = _calistir(ed_argv[1:], memory, ed_adim["env"]["PYTHONPATH"])
    assert r.returncode == 0, r.stderr
    assert set(_durumlar(r.stdout)) == set(UC_DOSYA)
    yer = _calistir(["-P", "-c", "import app.consistency as c; print(c.__file__)"], memory, "../queue-code")
    assert Path(yer.stdout.strip()).resolve() == (KOK / "app" / "consistency.py").resolve()

    # 4) PR-1: check-sizes çağrıları tanısaldır (90 MB üstü raporlanır, durdurmaz); zorunlu sınır data-kapisi'nda.
    _seyrek_dosya(memory / "archive" / "research.duckdb", c.HARD_SIZE_LIMIT + 1)
    for argv, cwd, pp in ((son_argv, kok, "queue-code"), (ed_argv, memory, "../queue-code")):
        r = _calistir(argv[1:], cwd, pp)
        assert r.returncode == 0, argv
        assert "SINIR_USTU" in r.stdout
    r = _calistir(["-P", "-m", "app.hazine_store", "data-kapisi", "memory-data/archive"], kok, "queue-code")
    assert r.returncode != 0
    assert "file=research.duckdb" in r.stderr and "SINIR_USTU" in r.stderr


# 6 — Takip düzeltmeleri: dolu gerçek WAL, 2. denemede başarı, gerçek deneme sayısı, WAL temizleme hatası, uyarı ----
import subprocess
import sys
import textwrap


def _dolu_wal_arsiv(path, n=20000):
    """Gerçek DuckDB işlemiyle checkpoint edilmemiş, BOŞ OLMAYAN .wal bırakır (yalnız tmp_path içindeki dosya).

    Ayrı süreçte disable_checkpoint_on_shutdown + büyük checkpoint eşiği ile yazılır ve süreç kapanırken
    checkpoint yapılmadan çıkar; böylece son yazımlar yalnız .wal içindedir.
    """
    path = Path(path)
    kod = textwrap.dedent(f"""
        import duckdb
        db = duckdb.connect({str(path)!r})
        db.execute("PRAGMA disable_checkpoint_on_shutdown")
        db.execute("SET checkpoint_threshold='1GB'")
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload VARCHAR, "
                   "PRIMARY KEY (kind, key, digest))")
        for j in range(0, {n}, 1000):
            db.execute("INSERT INTO knowledge_entries SELECT 'research', 'k' || (i + ?), 'd' || (i + ?), "
                       "md5(i::VARCHAR) || md5((i + 1)::VARCHAR) FROM range(?) t(i)", [j, j, 1000])
            db.execute("CHECKPOINT")
        db.execute("DELETE FROM knowledge_entries WHERE hash(key) % 2 = 0")
        db.execute("CHECKPOINT")
        db.execute("INSERT INTO knowledge_entries VALUES ('research', 'walrow', 'dw', 'yalniz-walda')")
        db.close()
    """)
    r = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    wal = Path(str(path) + ".wal")
    assert wal.exists() and wal.stat().st_size > 0, "boş olmayan gerçek .wal oluşturulamadı"
    return wal


def _satirlar(path):
    with duckdb.connect(str(path), read_only=True) as db:
        return sorted(db.execute("SELECT * FROM knowledge_entries").fetchall())


def test_dolu_gercek_wal_probe_ve_fingerprint_ozgun_dosyalari_degistirmez(tmp_path):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    with duckdb.connect(str(a), read_only=True) as probe:  # shrink_if_large içindeki probe ile aynı
        assert probe.execute("SELECT 1").fetchone() == (1,)
    assert _sha(a) == db_sha and wal.exists() and _sha(wal) == wal_sha
    fp = c._fingerprint(a)
    assert fp[0]["knowledge_entries"][0] == 9926  # WAL içindeki satır dahil
    assert _sha(a) == db_sha and wal.exists() and _sha(wal) == wal_sha
    # Parmak izi, WAL satırlarını içeren mantıksal içerikle eşleşir: yedeğin çalışma kopyası üzerinden
    yedek = tmp_path / "kopya.duckdb"
    import shutil
    shutil.copyfile(a, yedek)
    shutil.copyfile(wal, Path(str(yedek) + ".wal"))
    with duckdb.connect(str(yedek)) as db:
        db.execute("CHECKPOINT")
    assert c._fingerprint(yedek) == fp


def test_dolu_gercek_wal_basarisiz_denemede_db_ve_wal_bayt_bayt_korunur(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    monkeypatch.setattr(c.os, "replace", _replace_hatasi(a))
    with pytest.raises(OSError, match="nihai replace hatasi"):
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def _replace_hatasi(a):
    gercek = os.replace

    def bozuk(src, dst):
        if Path(dst) == a:
            raise OSError("deneme: nihai replace hatasi")
        return gercek(src, dst)
    return bozuk


def test_dolu_gercek_wal_basarida_wal_satirlari_korunur_ve_wal_replace_sonrasi_silinir(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    once = _satirlar(a)
    assert ("research", "walrow", "dw", "yalniz-walda") in once
    gercek = os.replace
    wal_replace_aninda = []

    def izle(src, dst):
        if Path(dst) == a:
            wal_replace_aninda.append(wal.exists() and wal.stat().st_size > 0)
        return gercek(src, dst)

    monkeypatch.setattr(c.os, "replace", izle)
    r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is True and r["after"] < r["before"]
    assert wal_replace_aninda == [True]  # os.replace anında dolu özgün WAL hâlâ yerinde
    assert not wal.exists()  # yalnız doğrulanmış yer değişiminden sonra silindi
    assert _satirlar(a) == once  # WAL içindeki satır dahil tüm satırlar korunur
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_ikinci_denemede_basari_ucuncu_deneme_calismaz(tmp_path, monkeypatch, capsys):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    gercek_dogrula = c._verify_compact_db
    gercek_stat = Path.stat
    cagri = {"n": 0}

    def dogrula(dest):
        cagri["n"] += 1
        return gercek_dogrula(dest)

    def sahte_stat(self, *args, **kwargs):
        st = gercek_stat(self, *args, **kwargs)
        if ".shrink-out-" in self.name and self.name.endswith("-a1") and cagri["n"] == 0:
            # Yalnız 1. denemenin boyut ölçümü: sınır üstünde kalmış gibi gösterilir (dosya değişmez)
            alanlar = list(st)
            alanlar[6] = 100_000_000
            return os.stat_result(alanlar)
        return st

    monkeypatch.setattr(c, "_verify_compact_db", dogrula)
    monkeypatch.setattr(Path, "stat", sahte_stat)
    r = c.shrink_if_large(a, limit=0, hard_limit=90_000_000, max_extra_retries=2)
    monkeypatch.undo()
    assert r["replaced"] is True and r["after"] <= 90_000_000
    logs = _attempt_loglari(capsys.readouterr().out)
    assert [x["attempt"] for x in logs] == [1, 2]
    assert logs[0]["within_hard_limit"] is False and logs[1]["within_hard_limit"] is True
    assert a.stat().st_size == r["after"]
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_ilk_denemede_parmak_izi_uyusmazligi_gercek_deneme_sayisini_bildirir(tmp_path, monkeypatch, capsys):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    boyut, sha = a.stat().st_size, _sha(a)
    sayac = iter([({"t": (1, 1)}, []), ({"t": (1, 2)}, [])])
    monkeypatch.setattr(c, "_fingerprint", lambda p: next(sayac))
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0, hard_limit=boyut - 1, max_extra_retries=2)
    monkeypatch.undo()
    assert "attempts=1" in str(exc.value)
    ozet = [json.loads(s.split(" ", 1)[1]) for s in capsys.readouterr().out.splitlines()
            if s.startswith("ARCHIVE_SHRINK ")]
    assert len(ozet) == 1 and ozet[0]["attempts"] == 1
    assert _sha(a) == sha
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_uc_deneme_sonunda_gercek_deneme_sayisi_uc(tmp_path):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0, hard_limit=100, max_extra_retries=2)
    assert "attempts=3" in str(exc.value)


def _wal_silme_hatasi(a, monkeypatch):
    wal = Path(str(a) + ".wal")
    gercek = Path.unlink

    kalan = {"hata": 1}

    def bozuk(self, *args, **kwargs):
        if self == wal and kalan["hata"]:
            kalan["hata"] -= 1  # yalnız yer değişimi sonrası ilk silme denemesi başarısız olur
            raise OSError("deneme: wal silinemedi")
        return gercek(self, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", bozuk)


def test_os_replace_sonrasi_wal_silinemezse_yedekten_geri_yuklenir_ve_hata_verilir(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    _wal_silme_hatasi(a, monkeypatch)
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    msg = str(exc.value)
    assert "wal-temizleme" in msg and "geri yüklendi" in msg and "research.duckdb" in msg
    assert _sha(a) == db_sha  # yeni DB yerine özgün DB geri geldi
    assert wal.exists() and _sha(wal) == wal_sha  # özgün WAL ile birlikte tutarlı
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_wal_silme_ve_geri_yukleme_birlikte_basarisizsa_acik_hata_ve_yedek_korunur(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    _wal_silme_hatasi(a, monkeypatch)
    monkeypatch.setattr(c, "_restore_from_backup",
                        lambda *x, **k: (_ for _ in ()).throw(OSError("deneme: geri yukleme")))
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    msg = str(exc.value)
    assert "geri yükleme de başarısız" in msg and "geri yukleme" in msg
    yedekler = sorted(p.name for p in tmp_path.iterdir() if ".shrink-bak-" in p.name)
    assert len(yedekler) == 2  # DB + WAL yedeği elle kurtarma için korunur
    db_bak = tmp_path / [n for n in yedekler if not n.endswith(".wal")][0]
    assert _sha(db_bak) == db_sha and _sha(tmp_path / (db_bak.name + ".wal")) == wal_sha


def test_source_intake_uyarisi_teshis_alanlarini_kesmez():
    wf = (KOK / ".github/workflows/source-intake.yml").read_text(encoding="utf-8")
    satir = [s for s in wf.splitlines() if "::warning::Hazine sıkıştırılamadı:" in s]
    assert len(satir) == 1
    assert "[:200]" not in satir[0] and "[:160]" not in satir[0]


# 7 — Y1: Geri yükleme güvenliği (gerçek dosya sistemi üzerinde hata enjeksiyonu; _restore_from_backup mock'lanmaz) ----
def _yedekler(tmp_path):
    adlar = sorted(p.name for p in tmp_path.iterdir() if ".shrink-bak-" in p.name)
    db_bak = [tmp_path / n for n in adlar if not n.endswith(".wal")]
    wal_bak = [tmp_path / n for n in adlar if n.endswith(".wal")]
    return db_bak, wal_bak


def _restore_tmp_artiklari(tmp_path):
    return sorted(p.name for p in tmp_path.iterdir() if ".restore-tmp-" in p.name)


def _hazirlik_kopya_hatasi(monkeypatch, wal_asamasi):
    """Yalnız geri yükleme hazırlık kopyasında (*.restore-tmp-*) gerçek OSError üretir; diğer kopyalar gerçek kalır."""
    gercek = c.shutil.copyfileobj

    def bozuk(fin, fout, *args, **kwargs):
        ad = Path(getattr(fout, "name", "")).name
        if ".restore-tmp-" in ad and (".wal." in ad) == wal_asamasi:
            fout.write(b"yarim")  # kısmi yazım sonrası hata: eksik hazırlık dosyası kalmamalı
            raise OSError("deneme: geri yukleme hazirlik kopyasi")
        return gercek(fin, fout, *args, **kwargs)

    monkeypatch.setattr(c.shutil, "copyfileobj", bozuk)


@pytest.mark.parametrize("wal_asamasi", [False, True], ids=["db-hazirlik", "wal-hazirlik"])
def test_geri_yukleme_hazirligi_basarisizsa_canli_dosyalar_silinmez_ve_yedekler_bildirilir(
        tmp_path, monkeypatch, wal_asamasi):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    _wal_silme_hatasi(a, monkeypatch)  # yer değişimi sonrası WAL silinemez -> gerçek geri yükleme yolu çalışır
    _hazirlik_kopya_hatasi(monkeypatch, wal_asamasi)
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    msg = str(exc.value)
    assert "geri yükleme de başarısız" in msg and "geri-yukleme-hazirlik" in msg
    assert "hazirlik kopyasi" in msg

    # Canlı dosyalar silinmedi: yer değişimi sonrası durum (yeni DB + özgün WAL) olduğu gibi duruyor
    assert a.exists() and a.stat().st_size > 0
    assert wal.exists() and _sha(wal) == wal_sha
    # Yedekler elle kurtarma için bayt-bayt korunuyor ve tam yolları hata mesajında
    db_bak, wal_bak = _yedekler(tmp_path)
    assert len(db_bak) == 1 and len(wal_bak) == 1
    assert _sha(db_bak[0]) == db_sha and _sha(wal_bak[0]) == wal_sha
    assert str(db_bak[0]) in msg and str(wal_bak[0]) in msg
    # Yedekten elle kurtarma mümkün: özgün satır sayısı (WAL satırı dahil) geri gelir
    assert len(_yedekten_satirlar(db_bak[0], wal_bak[0])) == 9926
    assert _restore_tmp_artiklari(tmp_path) == []
    assert _beklenmeyen_dosyalar(
        tmp_path, {"research.duckdb", "research.duckdb.wal", db_bak[0].name, wal_bak[0].name}) == []


def _yedekten_satirlar(db_bak, wal_bak):
    import shutil
    kopya = db_bak.with_name("kurtarma-kopyasi.duckdb")
    shutil.copyfile(db_bak, kopya)
    shutil.copyfile(wal_bak, Path(str(kopya) + ".wal"))
    try:
        return _satirlar(kopya)
    finally:
        kopya.unlink(missing_ok=True)
        Path(str(kopya) + ".wal").unlink(missing_ok=True)


def test_geri_yukleme_hazirlik_dogrulamasi_tutmazsa_canli_dosyalara_dokunulmaz(tmp_path, monkeypatch):
    """Hazırlık kopyasının boyut/SHA-256 doğrulaması tutmazsa canlı dosyalar değişmez, yedek yolları bildirilir."""
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    _wal_silme_hatasi(a, monkeypatch)
    gercek = c._sha256_and_size

    def bozuk_dogrulama(p):
        sig = gercek(p)
        if ".restore-tmp-" in Path(p).name:
            return sig[0], "0" * 64
        return sig

    monkeypatch.setattr(c, "_sha256_and_size", bozuk_dogrulama)
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    msg = str(exc.value)
    assert "geri-yukleme-hazirlik" in msg and "eşleşmiyor" in msg
    assert a.exists() and wal.exists() and _sha(wal) == wal_sha
    db_bak, wal_bak = _yedekler(tmp_path)
    assert _sha(db_bak[0]) == db_sha and _sha(wal_bak[0]) == wal_sha
    assert str(db_bak[0]) in msg and str(wal_bak[0]) in msg
    assert _restore_tmp_artiklari(tmp_path) == []


def test_wal_silme_hatasi_sonrasi_basarili_geri_yukleme_bayt_bayt_ve_satirlar_korunur(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha, wal_sha = _sha(a), _sha(wal)
    once = _satirlar(a)
    assert len(once) == 9926
    _wal_silme_hatasi(a, monkeypatch)
    with pytest.raises(RuntimeError) as exc:
        c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    assert "geri yüklendi" in str(exc.value)
    assert _sha(a) == db_sha
    assert wal.exists() and _sha(wal) == wal_sha
    assert _satirlar(a) == once  # WAL içindeki satır dahil özgün satır sayısı
    assert _restore_tmp_artiklari(tmp_path) == []
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_kopya_hatasi_onceden_var_olan_hedefi_silmez(tmp_path, monkeypatch):
    """_copy_file_atomic_verified kopya başlamadan düşerse önceden var olan hedef dosya silinmez."""
    src = tmp_path / "kaynak.bin"
    dst = tmp_path / "hedef.bin"
    src.write_bytes(b"kaynak")
    dst.write_bytes(b"onceden-var-olan")
    monkeypatch.setattr(c.shutil, "copyfileobj", lambda *x, **k: (_ for _ in ()).throw(OSError("disk dolu")))
    with pytest.raises(OSError):
        c._copy_file_atomic_verified(src, dst)
    monkeypatch.undo()
    assert dst.read_bytes() == b"onceden-var-olan"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["hedef.bin", "kaynak.bin"]


# 8 — O1: Parmak izi ile os.replace arasındaki eşzamanlı yazım ------------------------------------------------------
def _dogrulama_sonrasi_yaz(a, monkeypatch, yaz):
    """Son parmak izi (_verify_compact_db) bittikten, os.replace'ten ÖNCE eşzamanlı yazım yapar."""
    gercek = c._verify_compact_db
    yazildi = []

    def sonra(dest):
        fp = gercek(dest)
        if not yazildi:
            yazildi.append(True)
            yaz()
        return fp

    monkeypatch.setattr(c, "_verify_compact_db", sonra)
    return yazildi


def test_parmak_izi_ile_os_replace_arasinda_yazilan_db_satiri_ezilmez(tmp_path, monkeypatch, capsys):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    once = _satirlar(a)
    yeni = ("research", "arada-yazilan", "dx", "parmak-izi-sonrasi")

    def yaz():
        with duckdb.connect(str(a)) as db:
            db.execute("INSERT INTO knowledge_entries VALUES (?, ?, ?, ?)", list(yeni))
            db.execute("CHECKPOINT")

    _dogrulama_sonrasi_yaz(a, monkeypatch, yaz)
    gercek_replace = os.replace
    canliya_replace = []

    def izle(src, dst):
        if Path(dst) == a:
            canliya_replace.append(Path(src).name)
        return gercek_replace(src, dst)

    monkeypatch.setattr(c.os, "replace", izle)
    r = c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    assert r["replaced"] is False and r["same_content"] is False
    assert r["concurrent_change"] == "canli_db_degisti"
    assert canliya_replace == []  # os.replace(dest, path) hiç çağrılmadı
    sonra = _satirlar(a)
    assert yeni in sonra  # aradaki yazım korunuyor
    assert set(once) <= set(sonra)
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"} | {
        p.name for p in tmp_path.iterdir() if p.name == "research.duckdb.wal"}) == []


def test_parmak_izi_ile_os_replace_arasinda_degisen_wal_ezilmez(tmp_path, monkeypatch):
    """Yalnız WAL'a yazılan (DB baytları aynı kalan) eşzamanlı satır da yer değiştirmeyi iptal eder."""
    a = tmp_path / "research.duckdb"
    wal = _dolu_wal_arsiv(a)
    db_sha = _sha(a)
    once = _satirlar(a)
    kod = textwrap.dedent(f"""
        import duckdb
        db = duckdb.connect({str(a)!r})
        db.execute("PRAGMA disable_checkpoint_on_shutdown")
        db.execute("SET checkpoint_threshold='1GB'")
        db.execute("INSERT INTO knowledge_entries VALUES ('research', 'wal-arada', 'dw2', 'yalniz-walda-arada')")
        db.close()
    """)

    def yaz():
        rr = subprocess.run([sys.executable, "-c", kod], capture_output=True, text=True, timeout=120)
        assert rr.returncode == 0, rr.stderr

    _dogrulama_sonrasi_yaz(a, monkeypatch, yaz)
    r = c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    sonra = _satirlar(a)
    assert ("research", "wal-arada", "dw2", "yalniz-walda-arada") in sonra
    assert set(once) <= set(sonra)
    assert r["replaced"] is False and r["same_content"] is False
    assert r["concurrent_change"] in ("canli_wal_degisti", "canli_db_degisti")
    if r["concurrent_change"] == "canli_wal_degisti":
        assert _sha(a) == db_sha and wal.exists()
    assert not any(".shrink-" in p.name or ".restore-tmp-" in p.name for p in tmp_path.iterdir())


def test_yedekte_wal_yokken_sonradan_beliren_wal_yer_degistirmeyi_iptal_eder(tmp_path, monkeypatch):
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a)
    wal = Path(str(a) + ".wal")
    assert not wal.exists()
    db_sha = _sha(a)
    _dogrulama_sonrasi_yaz(a, monkeypatch, lambda: wal.write_bytes(b"sonradan-beliren-wal"))
    r = c.shrink_if_large(a, limit=0)
    monkeypatch.undo()
    assert r["replaced"] is False and r["concurrent_change"] == "canli_wal_sonradan_belirdi"
    assert _sha(a) == db_sha and wal.read_bytes() == b"sonradan-beliren-wal"


# 9 — O2: check-sizes CLI çıkış kodları ve iş akışındaki gerçek argümanlarla uçtan uca çalıştırma -------------------
import shlex

UC_DOSYA = ("research.duckdb", "consistency.duckdb", "tuik.duckdb")


def _cli_check_sizes(args, cwd=KOK):
    return subprocess.run([sys.executable, "-m", "app.consistency", "check-sizes", *args],
                          cwd=str(cwd), capture_output=True, text=True, timeout=120)


def _seyrek_dosya(path, boyut):
    with open(path, "wb") as f:
        f.truncate(boyut)


def _durumlar(stdout):
    kayitlar = [json.loads(s.split(" ", 1)[1]) for s in stdout.splitlines() if s.startswith("ARCHIVE_SIZE_CHECK ")]
    return {k["file"]: k for k in kayitlar}


def test_cli_check_sizes_sinir_altinda_0_sinir_ustunde_sifirdan_farkli(tmp_path):
    for ad in UC_DOSYA:
        (tmp_path / ad).write_bytes(b"x" * 1000)
    args = ["--dir", str(tmp_path), "--stage", "cli:sinir", "--required", "research.duckdb",
            "--required", "consistency.duckdb", "--optional", "tuik.duckdb"]
    ok = _cli_check_sizes(args)
    assert ok.returncode == 0, ok.stderr
    assert {d["status"] for d in _durumlar(ok.stdout).values()} == {"OK"}

    _seyrek_dosya(tmp_path / "tuik.duckdb", c.HARD_SIZE_LIMIT + 1)
    kotu = _cli_check_sizes(args)
    assert kotu.returncode != 0
    assert "file=tuik.duckdb" in kotu.stderr and ("bytes=" + str(c.HARD_SIZE_LIMIT + 1)) in kotu.stderr
    assert _durumlar(kotu.stdout)["tuik.duckdb"]["status"] == "SINIR_USTU"

    _seyrek_dosya(tmp_path / "tuik.duckdb", c.HARD_SIZE_LIMIT)  # tam sınır: geçer
    assert _cli_check_sizes(args).returncode == 0


def test_cli_check_sizes_eksik_zorunlu_dosya_sifirdan_farkli_ve_eksigi_bildirir(tmp_path):
    (tmp_path / "research.duckdb").write_bytes(b"x" * 1000)
    (tmp_path / "tuik.duckdb").write_bytes(b"x" * 1000)
    r = _cli_check_sizes(["--dir", str(tmp_path), "--stage", "cli:eksik", "--required", "research.duckdb",
                          "--required", "consistency.duckdb", "--optional", "tuik.duckdb"])
    assert r.returncode != 0
    assert "EKSIK_ZORUNLU" in r.stderr and "file=consistency.duckdb" in r.stderr
    assert _durumlar(r.stdout)["consistency.duckdb"]["status"] == "EKSIK_ZORUNLU"


def test_cli_check_sizes_no_enforce_sinir_ustunde_de_0_doner_ve_durumu_yazar(tmp_path):
    (tmp_path / "research.duckdb").write_bytes(b"x" * 1000)
    _seyrek_dosya(tmp_path / "consistency.duckdb", c.HARD_SIZE_LIMIT + 5)
    args = ["--dir", str(tmp_path), "--stage", "cli:olcum", "--required", "research.duckdb",
            "--required", "consistency.duckdb", "--optional", "tuik.duckdb"]
    assert _cli_check_sizes(args).returncode != 0
    r = _cli_check_sizes([*args, "--no-enforce"])
    assert r.returncode == 0, r.stderr
    d = _durumlar(r.stdout)
    assert d["consistency.duckdb"]["status"] == "SINIR_USTU"
    assert d["consistency.duckdb"]["bytes"] == c.HARD_SIZE_LIMIT + 5
    assert d["tuik.duckdb"]["status"] == "YOK_ISTEGE_BAGLI"


def _is_akisi_check_sizes_cagrilari():
    """server-sync.yml içindeki gerçek check-sizes çağrılarını argüman listesine çevirir."""
    satirlar = (KOK / ".github/workflows/server-sync.yml").read_text(encoding="utf-8").splitlines()
    cagrilar = []
    for i, s in enumerate(satirlar):
        if "python -m app.consistency check-sizes" not in s:
            continue
        metin = s.strip()
        j = i
        while metin.endswith(chr(92)):
            j += 1
            metin = metin[:-1].strip() + " " + satirlar[j].strip()
        parcalar = shlex.split(metin)
        assert parcalar[:4] == ["python", "-m", "app.consistency", "check-sizes"]
        cagrilar.append(parcalar[4:])
    return cagrilar


def _dizin_degistir(args, tmp_path):
    args = list(args)
    k = args.index("--dir")
    assert args[k + 1] == "memory-data/archive"
    args[k + 1] = str(tmp_path)
    return args


def test_is_akisi_gercek_check_sizes_argumanlari_uctan_uca_gecer_ve_basarisiz_olur(tmp_path):
    cagrilar = _is_akisi_check_sizes_cagrilari()
    assert len(cagrilar) == 6
    asamalar = [a[a.index("--stage") + 1] for a in cagrilar]
    assert asamalar == [
        "server-sync:ingest-sonrasi", "server-sync:consistency-sonrasi", "server-sync:target-progress-oncesi",
        "server-sync:target-progress-sonrasi-sikistirma-oncesi", "server-sync:target-progress-sonrasi",
        "server-sync:livestock-sonrasi",
    ]
    for a in cagrilar:
        assert "--limit" not in a  # 90.000.000 bayt sınırı iş akışında değiştirilmez

    for ad in UC_DOSYA:
        (tmp_path / ad).write_bytes(b"x" * 4096)
    for a in cagrilar:
        r = _cli_check_sizes(_dizin_degistir(a, tmp_path))
        assert r.returncode == 0, (a, r.stderr)
        assert set(_durumlar(r.stdout)) == set(UC_DOSYA)

    # research.duckdb 90 MB üstünde -> --no-enforce ölçümleri 0, zorunlu denetimler != 0
    _seyrek_dosya(tmp_path / "research.duckdb", c.HARD_SIZE_LIMIT + 1)
    for a in cagrilar:
        r = _cli_check_sizes(_dizin_degistir(a, tmp_path))
        if "--no-enforce" in a:
            assert r.returncode == 0, (a, r.stderr)
        else:
            assert r.returncode != 0, a
            assert "file=research.duckdb" in r.stderr and "SINIR_USTU" in r.stderr
        assert _durumlar(r.stdout)["research.duckdb"]["status"] == "SINIR_USTU"
    (tmp_path / "research.duckdb").write_bytes(b"x" * 4096)

    # consistency.duckdb eksik -> onu zorunlu sayan aşamalar EKSIK_ZORUNLU ile != 0
    (tmp_path / "consistency.duckdb").unlink()
    for a in cagrilar:
        zorunlu = [a[i + 1] for i, x in enumerate(a) if x == "--required"]
        r = _cli_check_sizes(_dizin_degistir(a, tmp_path))
        if "consistency.duckdb" in zorunlu and "--no-enforce" not in a:
            assert r.returncode != 0, a
            assert "file=consistency.duckdb" in r.stderr and "EKSIK_ZORUNLU" in r.stderr
        else:
            assert r.returncode == 0, (a, r.stderr)
            beklenen = "EKSIK_ZORUNLU" if "consistency.duckdb" in zorunlu else "YOK_ISTEGE_BAGLI"
            assert _durumlar(r.stdout)["consistency.duckdb"]["status"] == beklenen  # --no-enforce eksigi yine raporlar


# 9 — Revizyon 1 (O1 + Y1): Yazıcı eşgüdüm kilidi, TOCTOU kapanışı ve DB-WAL yedek çifti tutarlılığı ---------------
def test_archive_write_lock_ic_ice_ayni_surecte_kilitlenmez(tmp_path):
    """Aynı iş parçacığında iç içe archive_write_lock (ör. ingest -> shrink_if_large) kilitlenmez."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 1000)
    with c.archive_write_lock(a):
        with c.archive_write_lock(a):
            r = c.shrink_if_large(a, limit=0)
    assert r["replaced"] is True
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_archive_write_lock_baska_surec_tutarken_nonblocking_reddeder_ve_shrink_siraya_girer(tmp_path):
    """Başka süreç archive_write_lock tutarken non-blocking reddedilir; shrink sıraya girip yeni satırı korur."""
    import subprocess
    import sys
    import textwrap

    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 2000)
    cocuk_kod = textwrap.dedent(f"""
        import sys, duckdb
        from app import consistency as c
        a = {str(a)!r}
        with c.archive_write_lock(a):
            print("KILIT_ALINDI", flush=True)
            sys.stdin.readline()
            with duckdb.connect(a) as db:
                db.execute("INSERT INTO knowledge_entries VALUES ('research', 'cocuk-k1', 'd-cocuk', 'veri')")
                db.execute("CHECKPOINT")
            print("YAZILDI", flush=True)
    """)
    env = {**os.environ, "PYTHONPATH": str(KOK)}
    cocuk = subprocess.Popen(
        [sys.executable, "-c", cocuk_kod],
        cwd=str(KOK), env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    try:
        assert cocuk.stdout.readline().strip() == "KILIT_ALINDI"
        with pytest.raises(BlockingIOError):
            with c.archive_write_lock(a, blocking=False):
                pass

        # Çocuk kilidi bırakırken ana süreçteki shrink_if_large sıraya girip bekler ve çocuğun satırını ezmez
        import threading
        sonuc = {}

        def _calistir():
            sonuc["r"] = c.shrink_if_large(a, limit=0)

        t = threading.Thread(target=_calistir)
        t.start()
        cocuk.stdin.write("devam\n")
        cocuk.stdin.flush()
        assert cocuk.stdout.readline().strip() == "YAZILDI"
        cocuk.wait(timeout=30)
        t.join(timeout=60)
    finally:
        if cocuk.poll() is None:
            cocuk.kill()
            cocuk.wait(timeout=10)

    assert cocuk.returncode == 0, cocuk.stderr.read()
    assert sonuc["r"]["replaced"] is True
    with duckdb.connect(str(a), read_only=True) as db:
        var = db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'cocuk-k1'").fetchone()[0]
    assert var == 1
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_toctou_penceresinde_esgudumlu_yazici_os_replace_sonrasini_bekler_satir_kaybolmaz(tmp_path, monkeypatch):
    """Son kontrol ile os.replace arasındaki pencerede gelen eşgüdümlü yazıcı kilitte bekler; tek satır kaybolmaz."""
    import subprocess
    import sys
    import textwrap
    import time

    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 2000)
    env = {**os.environ, "PYTHONPATH": str(KOK)}
    cocuk_kod = textwrap.dedent(f"""
        import time, duckdb
        from app import consistency as c
        a = {str(a)!r}
        print("BASLADI", flush=True)
        with c.archive_write_lock(a):
            print(f"KILIT_ALDI:{{time.monotonic()}}", flush=True)
            with duckdb.connect(a) as db:
                db.execute("INSERT INTO knowledge_entries VALUES ('research', 'toctou-yeni', 'd-toctou', 'korundu')")
                db.execute("CHECKPOINT")
    """)
    cocuk_ref = []
    replace_zamani = []
    gercek_replace = c.os.replace

    def izle_replace(src, dst):
        if Path(dst) == a and not cocuk_ref:
            # Tam son kontrol sonrası, os.replace öncesi: eşgüdümlü yazıcı süreç şimdi yazmayı deniyor.
            proc = subprocess.Popen(
                [sys.executable, "-c", cocuk_kod],
                cwd=str(KOK), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            )
            cocuk_ref.append(proc)
            assert proc.stdout.readline().strip() == "BASLADI"
            time.sleep(0.15)  # Çocuk kesinlikle archive_write_lock'ta bekliyor; henüz bitmemeli
            assert proc.poll() is None
            replace_zamani.append(time.monotonic())
        return gercek_replace(src, dst)

    monkeypatch.setattr(c.os, "replace", izle_replace)
    try:
        r = c.shrink_if_large(a, limit=0)
        assert r["replaced"] is True
        assert len(cocuk_ref) == 1
        out, err = cocuk_ref[0].communicate(timeout=30)
        assert cocuk_ref[0].returncode == 0, err
    finally:
        for p in cocuk_ref:
            if p.poll() is None:
                p.kill()
                p.wait(timeout=10)

    kilit_satir = [s for s in out.splitlines() if s.startswith("KILIT_ALDI:")]
    assert kilit_satir, out
    kilit_zamani = float(kilit_satir[0].split(":", 1)[1])
    assert kilit_zamani >= replace_zamani[0]  # Eşgüdümlü yazıcı os.replace tamamlanmadan kilidi alamadı
    with duckdb.connect(str(a), read_only=True) as db:
        var = db.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'toctou-yeni'").fetchone()[0]
    assert var == 1
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb"}) == []


def test_yedekleme_sirasinda_db_wal_cifti_degisirse_tutarsiz_yedek_reddedilir(tmp_path, monkeypatch):
    """DB yedeği ile WAL yedeği arasında canlı WAL değişirse tutarsız çift reddedilir, DuckDB hiç açılmaz."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 1000)
    wal = Path(str(a) + ".wal")
    wal.write_bytes(b"ilk-wal-icerik")
    db_sha = _sha(a)

    duckdb_acildi = []
    monkeypatch.setattr(duckdb, "connect", lambda *x, **k: duckdb_acildi.append(x))
    gercek_kopya = c._copy_file_atomic_verified
    cagri = {"n": 0}

    def araya_wal_boz(src, dst, **kw):
        res = gercek_kopya(src, dst, **kw)
        cagri["n"] += 1
        if cagri["n"] == 1:  # DB yedeği bitti, WAL yedeği henüz başlamadı -> canlı WAL değişiyor
            wal.write_bytes(b"degismis-wal-icerik-tutarsiz")
        return res

    monkeypatch.setattr(c, "_copy_file_atomic_verified", araya_wal_boz)
    with pytest.raises(RuntimeError, match="yedek-tutarlilik"):
        c.shrink_if_large(a, limit=0)

    assert duckdb_acildi == []
    assert _sha(a) == db_sha
    assert wal.read_bytes() == b"degismis-wal-icerik-tutarsiz"
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


def test_yedekleme_sirasinda_wal_sonradan_belirirse_tutarsiz_yedek_reddedilir(tmp_path, monkeypatch):
    """Yedekleme başında WAL yokken DB kopyası sırasında canlı WAL belirirse tutarsız yedek reddedilir."""
    a = tmp_path / "research.duckdb"
    _kuculebilen_arsiv(a, 1000)
    wal = Path(str(a) + ".wal")
    assert not wal.exists()
    db_sha = _sha(a)

    duckdb_acildi = []
    monkeypatch.setattr(duckdb, "connect", lambda *x, **k: duckdb_acildi.append(x))
    gercek_kopya = c._copy_file_atomic_verified

    def araya_wal_ekle(src, dst, **kw):
        res = gercek_kopya(src, dst, **kw)
        wal.write_bytes(b"sonradan-beliren-wal")
        return res

    monkeypatch.setattr(c, "_copy_file_atomic_verified", araya_wal_ekle)
    with pytest.raises(RuntimeError, match="yedek-tutarlilik"):
        c.shrink_if_large(a, limit=0)

    assert duckdb_acildi == []
    assert _sha(a) == db_sha
    assert wal.read_bytes() == b"sonradan-beliren-wal"
    assert _beklenmeyen_dosyalar(tmp_path, {"research.duckdb", "research.duckdb.wal"}) == []


# 10 — Revizyon 2: _copy_file_atomic_verified mevcut hedefi koruma sözleşmesi ----------------------------------------
def test_copy_file_atomic_verified_mevcut_hedefi_varsayilan_olarak_reddeder_ve_korur(tmp_path):
    """allow_overwrite=False (varsayılan) iken mevcut dst'ye dokunulmadan FileExistsError fırlatılır."""
    src = tmp_path / "kaynak.bin"
    dst = tmp_path / "hedef.bin"
    src.write_bytes(b"yeni-icerik-12345")
    dst.write_bytes(b"eski-degerli-hedef")
    eski_sha = _sha(dst)

    with pytest.raises(FileExistsError):
        c._copy_file_atomic_verified(src, dst)

    assert dst.exists() and _sha(dst) == eski_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"kaynak.bin", "hedef.bin"}) == []


def test_copy_file_atomic_verified_dogrulama_hatasinda_mevcut_hedef_ezilmez_ve_silinmez(tmp_path, monkeypatch):
    """allow_overwrite=True iken geçici dosya SHA doğrulaması düşerse mevcut dst ne ezilir ne silinir."""
    src = tmp_path / "kaynak.bin"
    dst = tmp_path / "hedef.bin"
    src.write_bytes(b"yeni-icerik-99999")
    dst.write_bytes(b"eski-canli-dosya-korunmali")
    eski_sha = _sha(dst)

    gercek_sha = c._sha256_and_size

    def bozuk_tmp(p):
        boyut, ozet = gercek_sha(p)
        if Path(p).name.endswith(".tmp"):
            return boyut, "f" * 64
        return boyut, ozet

    monkeypatch.setattr(c, "_sha256_and_size", bozuk_tmp)
    with pytest.raises(RuntimeError, match="Yedek bayt karşılaştırması başarısız"):
        c._copy_file_atomic_verified(src, dst, allow_overwrite=True)

    assert dst.exists() and _sha(dst) == eski_sha
    assert _beklenmeyen_dosyalar(tmp_path, {"kaynak.bin", "hedef.bin"}) == []


# 11 — Revizyon 3: consistency.duckdb ve tuik.duckdb > 90 MB operasyonel hata açıklaması -----------------------------
@pytest.mark.parametrize("dosya_adi", ["consistency.duckdb", "tuik.duckdb"])
def test_check_archive_sizes_consistency_ve_tuik_icin_otomatik_sikistirma_notunu_bildirir(tmp_path, dosya_adi):
    """consistency.duckdb veya tuik.duckdb 90 MB'ı aşarsa hata mesajı otomatik shrink'in yalnız research için olduğunu söyler."""
    for ad in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
        (tmp_path / ad).write_bytes(b"x" * 1024)
    _seyrek_dosya(tmp_path / dosya_adi, c.HARD_SIZE_LIMIT + 512)

    with pytest.raises(RuntimeError) as exc:
        c.check_archive_sizes(
            tmp_path, stage="test-operasyonel-not",
            required=("research.duckdb", "consistency.duckdb"), optional=("tuik.duckdb",),
        )
    msg = str(exc.value)
    assert f"file={dosya_adi}" in msg and "SINIR_USTU" in msg
    assert "otomatik sıkıştırma (shrink) yalnızca research.duckdb için çalıştırılır" in msg
    assert dosya_adi in msg


# 12 — Bulgu 1: check-sizes CLI --no-enforce tanısal çıkış ve zorunlu modda 90 MB aşımı -----------------------------
def test_check_sizes_cli_no_enforce_90mb_ustu_dosyada_sifir_doner_ve_zorunlu_modda_reddeder(tmp_path):
    """--no-enforce ile >90 MB dosya tanısal olarak çıkış kodu 0 verir; --no-enforce olmadan çıkış kodu != 0 olur."""
    import subprocess
    import sys

    for ad in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
        (tmp_path / ad).write_bytes(b"x" * 1024)
    _seyrek_dosya(tmp_path / "research.duckdb", c.HARD_SIZE_LIMIT + 189_824)

    base_args = [
        "check-sizes", "--dir", str(tmp_path),
        "--stage", "server-sync:consistency-sonrasi",
        "--required", "research.duckdb",
        "--required", "consistency.duckdb",
        "--optional", "tuik.duckdb",
    ]
    # Tanısal mod (--no-enforce): c.main hata vermez, CLI çıkış kodu 0
    c.main([*base_args, "--no-enforce"])
    p_diag = subprocess.run(
        [sys.executable, "-m", "app.consistency", *base_args, "--no-enforce"],
        capture_output=True, text=True, check=False,
    )
    assert p_diag.returncode == 0, p_diag.stderr
    assert "SINIR_USTU" in p_diag.stdout

    # Zorunlu mod (--no-enforce yok): 3 veritabanından herhangi biri >90 MB iken çıkış kodu != 0
    for asan in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
        for ad in ("research.duckdb", "consistency.duckdb", "tuik.duckdb"):
            (tmp_path / ad).write_bytes(b"x" * 1024)
        _seyrek_dosya(tmp_path / asan, c.HARD_SIZE_LIMIT + 1024)
        p_enf = subprocess.run(
            [sys.executable, "-m", "app.consistency", *base_args],
            capture_output=True, text=True, check=False,
        )
        assert p_enf.returncode != 0, (asan, p_enf.stdout)
        assert f"file={asan}" in p_enf.stderr


# 13 — Bulgu 2: _restore_from_backup ikinci os.replace (WAL) hatasında canlı DB geri alma ---------------------------
def test_restore_from_backup_ikinci_os_replace_wal_hatasinda_canli_cift_karismaz_ve_yedekler_korunur(
    tmp_path, monkeypatch
):
    """DB os.replace başarılı olup WAL os.replace OSError verirse canlı DB geri alınır; DB–WAL karışmaz, yedekler korunur."""
    db_path = tmp_path / "research.duckdb"
    wal_path = Path(str(db_path) + ".wal")

    # 1. Başlangıç (yedeklenen) özgün DB + WAL çifti
    db_path.write_bytes(b"ozgun-yedeklenen-db-icerik-0001")
    wal_path.write_bytes(b"ozgun-yedeklenen-wal-icerik-0001")
    backup = c._create_verified_backup(db_path, "testbak01")
    bak_db_sha = _sha(backup["db_bak"])
    bak_wal_sha = _sha(backup["wal_bak"])

    # 2. Geri yükleme öncesi canlı DB + WAL çifti (ör. yarım kalan yer değişimi sonrası mevcut canlı çift)
    db_path.write_bytes(b"restore-oncesi-canli-db-icerik-9999")
    wal_path.write_bytes(b"restore-oncesi-canli-wal-icerik-9999")
    pre_live_db_sha = _sha(db_path)
    pre_live_wal_sha = _sha(wal_path)

    gercek_replace = os.replace
    canli_replace_hedefleri = []

    def ikinci_canli_replace_boz(src, dst):
        dst_p = Path(dst)
        if dst_p in (db_path, wal_path):
            canli_replace_hedefleri.append(dst_p.name)
            if len(canli_replace_hedefleri) == 2 and dst_p == wal_path:
                raise OSError("simulated wal replace failure")
        return gercek_replace(src, dst)

    monkeypatch.setattr(os, "replace", ikinci_canli_replace_boz)

    with pytest.raises(RuntimeError) as exc:
        c._restore_from_backup(db_path, backup)

    msg = str(exc.value)
    assert "geri-yukleme-yerine-koyma" in msg
    assert "simulated wal replace failure" in msg
    assert "canli_db_geri_alma=basarili" in msg
    assert "doğrulanmış yedekler korundu" in msg
    # Sıra: 1) DB replace, 2) WAL replace (hata), 3) canlı DB geri alma replace
    assert canli_replace_hedefleri == ["research.duckdb", "research.duckdb.wal", "research.duckdb"]

    # Canlı DB ve canlı WAL karışık durumda kalmamış: ikisi de restore-öncesi tutarlı çiftle birebir aynı
    assert _sha(db_path) == pre_live_db_sha
    assert _sha(wal_path) == pre_live_wal_sha

    # Doğrulanmış yedek DB ve yedek WAL bayt-bayt korunmuş
    assert backup["db_bak"].exists() and _sha(backup["db_bak"]) == bak_db_sha
    assert backup["wal_bak"].exists() and _sha(backup["wal_bak"]) == bak_wal_sha

    # Geçici .restore-tmp / .pre-restore / .tmp artığı kalmamış
    izinli = {
        "research.duckdb",
        "research.duckdb.wal",
        backup["db_bak"].name,
        backup["wal_bak"].name,
    }
    assert _beklenmeyen_dosyalar(tmp_path, izinli) == []


# 14 — Bulgu (restore): WAL yerleştikten/silindikten sonra doğrulama hatası -> DB ve WAL birlikte geri alınır ----------
def _yedek_cifti_hazirla(db_path, token="testbak02"):
    """Gerçek _create_verified_backup ile DB + WAL çiftinin doğrulanmış yedeğini alır ve yedek yol/özetlerini döner."""
    backup = c._create_verified_backup(db_path, token)
    return backup, _sha(backup["db_bak"]), _sha(backup["wal_bak"])


def _dogrulama_hatasi_enjekte(monkeypatch, db_path, wal_path, backup):
    """Restore sonrası doğrulama okumasında canlı DB'yi diskte bozar (gerçek doğrulama karşılaştırması başarısız olur).

    Bozma anında canlı DB ve WAL'ın diskteki içerikleri kaydedilir; test böylece DB ve WAL'ın doğrulama
    başarısız olmadan ÖNCE gerçekten yedekten diske yerleştirildiğini/silindiğini doğrulayabilir.
    """
    gercek = c._sha256_and_size
    db_bak_sig = (backup["db_size"], backup["db_sha"])
    durum = {"bozuldu": 0, "db_diskte": None, "wal_vardi": None, "wal_diskte": None}

    def bozuk(path):
        if durum["bozuldu"] == 0 and Path(path) == db_path and gercek(db_path) == db_bak_sig:
            durum["bozuldu"] = 1
            durum["db_diskte"] = db_path.read_bytes()
            durum["wal_vardi"] = wal_path.exists()
            durum["wal_diskte"] = wal_path.read_bytes() if wal_path.exists() else None
            db_path.write_bytes(b"X" * db_path.stat().st_size)
        return gercek(path)

    monkeypatch.setattr(c, "_sha256_and_size", bozuk)
    return durum


def test_restore_wal_yerlestikten_sonra_dogrulama_hatasi_db_ve_wal_birlikte_geri_alinir(tmp_path, monkeypatch):
    """Canlı WAL restore öncesi vardı: DB ve WAL yerleştikten sonra doğrulama hatası -> ikisi de restore öncesi çifte döner."""
    db_path = tmp_path / "research.duckdb"
    wal_path = Path(str(db_path) + ".wal")

    # Yedek çifti B
    db_path.write_bytes(b"yedek-cifti-B-db-icerik-" + b"B" * 64)
    wal_path.write_bytes(b"yedek-cifti-B-wal-icerik-" + b"b" * 32)
    backup, bak_db_sha, bak_wal_sha = _yedek_cifti_hazirla(db_path)

    # Restore öncesi canlı çift A (B'den farklı içerik ve boyut)
    db_path.write_bytes(b"restore-oncesi-canli-A-db-" + b"A" * 16)
    wal_path.write_bytes(b"restore-oncesi-canli-A-wal-" + b"a" * 8)
    a_db_sha, a_wal_sha = _sha(db_path), _sha(wal_path)
    assert a_db_sha != bak_db_sha and a_wal_sha != bak_wal_sha

    durum = _dogrulama_hatasi_enjekte(monkeypatch, db_path, wal_path, backup)
    with pytest.raises(RuntimeError) as exc:
        c._restore_from_backup(db_path, backup)
    monkeypatch.undo()

    msg = str(exc.value)
    assert durum["bozuldu"] == 1  # doğrulama gerçekten çalıştı ve bozuldu
    # Doğrulama başarısız olmadan önce DB ve WAL gerçekten yedek çifti B olarak diske yerleşmişti
    assert durum["db_diskte"] == backup["db_bak"].read_bytes()
    assert durum["wal_vardi"] is True and durum["wal_diskte"] == backup["wal_bak"].read_bytes()
    assert "geri-yukleme-yerine-koyma" in msg
    assert "geri yüklenen DB yedekle eşleşmiyor" in msg
    assert "canli_db_geri_alma=basarili" in msg
    assert "canli_wal_geri_alma=basarili" in msg

    # Canlı çift restore öncesi A çiftine döndü (B'nin WAL'ı değil)
    assert _sha(db_path) == a_db_sha
    assert wal_path.exists() and _sha(wal_path) == a_wal_sha

    # Doğrulanmış yedek çifti B bayt-bayt korunmuş
    assert _sha(backup["db_bak"]) == bak_db_sha
    assert _sha(backup["wal_bak"]) == bak_wal_sha

    # Geçici .restore-tmp / .pre-restore artığı kalmamış
    izinli = {"research.duckdb", "research.duckdb.wal", backup["db_bak"].name, backup["wal_bak"].name}
    assert {p.name for p in tmp_path.iterdir()} == izinli


def test_restore_canli_wal_yokken_wal_yerlestikten_sonra_dogrulama_hatasi_wal_kaldirilir(tmp_path, monkeypatch):
    """Canlı WAL restore öncesi yoktu, yedekte WAL vardı: WAL yerleştikten sonra doğrulama hatası -> WAL kaldırılır."""
    db_path = tmp_path / "research.duckdb"
    wal_path = Path(str(db_path) + ".wal")

    # Yedek çifti B (DB + WAL)
    db_path.write_bytes(b"yedek-cifti-B-db-icerik-" + b"B" * 64)
    wal_path.write_bytes(b"yedek-cifti-B-wal-icerik-" + b"b" * 32)
    backup, bak_db_sha, bak_wal_sha = _yedek_cifti_hazirla(db_path, "testbak03")

    # Restore öncesi canlı A: yalnızca DB, WAL yok
    db_path.write_bytes(b"restore-oncesi-canli-A-db-" + b"A" * 16)
    wal_path.unlink()
    a_db_sha = _sha(db_path)
    assert a_db_sha != bak_db_sha

    durum = _dogrulama_hatasi_enjekte(monkeypatch, db_path, wal_path, backup)
    with pytest.raises(RuntimeError) as exc:
        c._restore_from_backup(db_path, backup)
    monkeypatch.undo()

    msg = str(exc.value)
    assert durum["bozuldu"] == 1
    # Doğrulama başarısız olmadan önce DB ve WAL gerçekten yedek çifti B olarak diske yerleşmişti
    assert durum["db_diskte"] == backup["db_bak"].read_bytes()
    assert durum["wal_vardi"] is True and durum["wal_diskte"] == backup["wal_bak"].read_bytes()
    assert "geri-yukleme-yerine-koyma" in msg
    assert "canli_db_geri_alma=basarili" in msg
    assert "canli_wal_geri_alma=basarili_silindi" in msg

    assert _sha(db_path) == a_db_sha
    assert not wal_path.exists()

    assert _sha(backup["db_bak"]) == bak_db_sha
    assert _sha(backup["wal_bak"]) == bak_wal_sha

    izinli = {"research.duckdb", backup["db_bak"].name, backup["wal_bak"].name}
    assert {p.name for p in tmp_path.iterdir()} == izinli


def test_restore_wal_silindikten_sonra_dogrulama_hatasi_silinen_wal_geri_getirilir(tmp_path, monkeypatch):
    """Yedekte WAL yok, canlıda WAL vardı: canlı WAL silindikten sonra doğrulama hatası -> silinen WAL geri getirilir."""
    db_path = tmp_path / "research.duckdb"
    wal_path = Path(str(db_path) + ".wal")

    db_path.write_bytes(b"yedek-cifti-B-db-icerik-" + b"B" * 64)
    backup = c._create_verified_backup(db_path, "testbak04")
    assert backup["wal_bak"] is None
    bak_db_sha = _sha(backup["db_bak"])

    db_path.write_bytes(b"restore-oncesi-canli-A-db-" + b"A" * 16)
    wal_path.write_bytes(b"restore-oncesi-canli-A-wal-" + b"a" * 8)
    a_db_sha, a_wal_sha = _sha(db_path), _sha(wal_path)

    durum = _dogrulama_hatasi_enjekte(monkeypatch, db_path, wal_path, backup)
    with pytest.raises(RuntimeError) as exc:
        c._restore_from_backup(db_path, backup)
    monkeypatch.undo()

    msg = str(exc.value)
    assert durum["bozuldu"] == 1
    # Doğrulama başarısız olmadan önce DB yedek B olarak yerleşmiş ve canlı WAL gerçekten silinmişti
    assert durum["db_diskte"] == backup["db_bak"].read_bytes()
    assert durum["wal_vardi"] is False
    assert "canli_db_geri_alma=basarili" in msg
    assert "canli_wal_geri_alma=basarili" in msg
    assert _sha(db_path) == a_db_sha
    assert wal_path.exists() and _sha(wal_path) == a_wal_sha
    assert _sha(backup["db_bak"]) == bak_db_sha
    izinli = {"research.duckdb", "research.duckdb.wal", backup["db_bak"].name}
    assert {p.name for p in tmp_path.iterdir()} == izinli


def test_restore_basarili_ise_yedek_cifti_canliya_gecer(tmp_path):
    """Hata yokken restore davranışı değişmedi: canlı DB + WAL yedek çiftiyle birebir aynı olur."""
    db_path = tmp_path / "research.duckdb"
    wal_path = Path(str(db_path) + ".wal")
    db_path.write_bytes(b"yedek-cifti-B-db-icerik-" + b"B" * 64)
    wal_path.write_bytes(b"yedek-cifti-B-wal-icerik-" + b"b" * 32)
    backup, bak_db_sha, bak_wal_sha = _yedek_cifti_hazirla(db_path, "testbak05")
    db_path.write_bytes(b"restore-oncesi-canli-A-db-" + b"A" * 16)
    wal_path.write_bytes(b"restore-oncesi-canli-A-wal-" + b"a" * 8)
    c._restore_from_backup(db_path, backup)
    assert _sha(db_path) == bak_db_sha and _sha(wal_path) == bak_wal_sha
    izinli = {"research.duckdb", "research.duckdb.wal", backup["db_bak"].name, backup["wal_bak"].name}
    assert {p.name for p in tmp_path.iterdir()} == izinli
