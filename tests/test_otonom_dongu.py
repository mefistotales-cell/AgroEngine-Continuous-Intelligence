"""Otonom AI (DeepSeek -> Claude), öğren -> üret ve öz-onarım sunucu döngüsü testleri."""
import json
import subprocess
from pathlib import Path

import pytest

from app import knowledge, model_router as mr, oz_onarim as oz, server_sync

ROOT = Path(__file__).resolve().parents[1]
CYCLE = ROOT / "scripts" / "server" / "cycle.sh"


def test_cycle_sh_syntax_and_autonomous_step_order():
    """cycle.sh sözdizimi geçerli ve 3 otonom halka doğru sırada, publish_enabled=false korunuyor."""
    proc = subprocess.run(["bash", "-n", str(CYCLE)], capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    text = CYCLE.read_text(encoding="utf-8")
    i_kesif = text.index("step kuyruk_kesfi ")
    i_ogren = text.index("step ogren_uret ")
    i_draft = text.index("step ai_draft ")
    i_queue = text.index("step analysis_queue ")
    i_oz = text.index("step oz_onarim ")
    i_sync = text.index("app.server_sync export")
    assert i_kesif < i_ogren < i_draft < i_queue < i_oz < i_sync
    assert "MODEL_ORDER=\"${MODEL_ORDER:-deepseek}\"" in text
    assert "DRAFT_TIME_BUDGET_S=\"${DRAFT_TIME_BUDGET_S:-180}\"" in text
    assert "timeout 300" in text
    assert '"publish_enabled":false' in text


def test_autonomous_model_order_deepseek_first_without_gemini_and_safe_without_keys():
    """Editör kararı: otonom sırada DeepSeek ilk, Gemini hiç yok (23 Aralık 2026); anahtar yoksa boş liste (çökmez)."""
    assert mr.AUTONOMOUS_ORDER[0] == "deepseek" and "gemini" not in mr.AUTONOMOUS_ORDER
    env_full = {
        "DEEPSEEK_API_KEY": "d",
        "ANTHROPIC_API_KEY": "c",
        "GEMINI_API_KEY": "g",
        "GROQ_API_KEY": "g",
        "OPENROUTER_API_KEY": "o",
        "ZERO_SPEND": "0",
    }
    assert mr.autonomous_order(env_full) == ["deepseek", "claude", "groq", "openrouter"]
    assert mr.autonomous_order({"DEEPSEEK_API_KEY": "d", "PAID_PROVIDERS": "deepseek"}) == ["deepseek"]
    assert mr.autonomous_order({}) == []
    # Açık MODEL_ORDER varsa ona saygı gösterir
    assert mr.autonomous_order({**env_full, "MODEL_ORDER": "claude,deepseek"}) == ["claude", "deepseek"]


def test_oz_onarim_sunucu_dongusu_trips_cooldown_recovers_and_never_deletes(tmp_path):
    """Üst üste hata veren adım ve motor soğuma penceresine girer, başarıda devre kapanır, veri silme=False."""
    out = tmp_path / "pilot-output"
    out.mkdir()
    durum = tmp_path / "oz-onarim-durum.json"
    steps = tmp_path / "steps.txt"
    log = tmp_path / "log.txt"

    steps.write_text("ok source_intake\nFAIL tob_erisim\nskip tuik_sdmx\n", encoding="utf-8")
    log.write_text("HTTP Error 503 Service Unavailable\n", encoding="utf-8")
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 2, "sorgu_yaniti": 0, "cevapsiz": 2, "nedenler": {"captcha": 2}},
                                "brave": {"sorgu": 2, "sorgu_yaniti": 2, "cevapsiz": 0, "nedenler": {}}}}),
        encoding="utf-8",
    )

    # 3 ardışık başarısızlıkla tob_erisim devresi açılır; bing CAPTCHA ile ilk hatada açılır
    for i in range(3):
        rapor = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, log_yol=log, simdi=1000.0 + i * 10)
    assert "tob_erisim" in rapor["devre_kesik_adimlar"]
    assert "bing" in rapor["devre_kesik_motorlar"]
    assert "brave" not in rapor["devre_kesik_motorlar"]
    assert rapor["teshisler"] and rapor["teshisler"][0]["imza"] == "ag_gecici"
    assert rapor["veri_silme"] is False
    assert rapor["publish_enabled"] is False
    assert (out / "oz-onarim.json").exists()
    assert durum.exists()

    # İyileşme koşusu: her ikisi başarılı olunca devre otomatik kapanır ve duzelen listesine girer
    steps.write_text("ok source_intake\nok tob_erisim\n", encoding="utf-8")
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 2, "sorgu_yaniti": 2, "cevapsiz": 0, "nedenler": {}}}}),
        encoding="utf-8",
    )
    rapor2 = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, log_yol=log, simdi=1050.0)
    assert rapor2["devre_kesik_adimlar"] == {}
    assert rapor2["devre_kesik_motorlar"] == {}
    assert "tob_erisim" in rapor2["duzelen_adimlar"]
    assert "bing" in rapor2["duzelen_motorlar"]

    # CLI duman testi
    rc = oz.main([str(out), "--durum", str(durum), "--adimlar", str(steps), "--log", str(log)])
    assert rc == 0


def test_ogren_uret_from_cozum_kesfi_validates_https_and_passes_contract(tmp_path):
    """kuyruk_kesfi çıktısı yalnız geçerli https:// kaynaklarla knowledge_entries'e girer ve sözleşmeden geçer."""
    duckdb = pytest.importorskip("duckdb")
    from app import engine_registry as er

    out = tmp_path / "pilot-output"
    gorev = out / "kuyruk-kesfi" / "G-001"
    gorev.mkdir(parents=True)
    (gorev / "cozum-kesfi.json").write_text(
        json.dumps({
            "sorun": "sulama verimliliği",
            "konu": "damla sulama",
            "urun": "pamuk",
            "il": "Adana",
            "adaylar": [
                {
                    "anahtar": "a1",
                    "baslik": "Drip irrigation improves cotton water use efficiency",
                    "doi": "10.1000/test-drip",
                    "url": "https://example.org/drip",
                    "acik_kopyalar": ["http://insecure.example/skip", "https://pmc.example.org/1"],
                    "cozumler": [{"tur": "olculmus_etki", "cumle": "Water use dropped by 28% with subsurface drip."}],
                },
                {
                    "anahtar": "a2",
                    "baslik": "No https source candidate",
                    "doi": "",
                    "url": "http://only-http.example/x",
                    "acik_kopyalar": [],
                    "cozumler": [{"tur": "yontem", "cumle": "Should be rejected due to non-https source."}],
                },
            ],
        }),
        encoding="utf-8",
    )

    entries = knowledge.from_cozum_kesfi(out)
    assert len(entries) == 1
    assert entries[0]["origin"] == "science"
    assert entries[0]["payload"]["verification"] == "künye"
    assert all(u.startswith("https://") for u in entries[0]["sources"])
    assert "http://insecure.example/skip" not in entries[0]["sources"]

    db_path = out / "research.duckdb"
    knowledge.run(out, db_path=db_path, kesif_besle=True)
    ogren = json.loads((out / "ogren-uret.json").read_text(encoding="utf-8"))
    assert ogren["publish_enabled"] is False
    assert ogren["kesif_aday_sayisi"] == 1
    assert len(ogren["proje_taslak_adaylari"]) == 1

    con = duckdb.connect(str(db_path))
    c = er.contract(con)
    con.close()
    assert c["tables"]["knowledge_entries"]["violations"] == []


def test_server_sync_carries_autonomous_reports(tmp_path):
    """server_sync export ve ingest yeni otonom raporları (oz_onarim, ai_drafts, analysis_queue, ogren_uret) taşır."""
    pytest.importorskip("duckdb")
    state = tmp_path / "state"
    ts = "20261221T160000Z"
    out = state / "runs" / ts / "pilot-output"
    out.mkdir(parents=True)
    (state / "uptime.log").write_text(
        json.dumps({"ts": ts, "status": "ok", "failed": "", "news_items": 3, "run": str(state / "runs" / ts)}) + "\n",
        encoding="utf-8",
    )
    (out / "oz-onarim.json").write_text(json.dumps({"devre_kesik_adimlar": {}, "publish_enabled": False}), encoding="utf-8")
    (out / "drafts-report.json").write_text(json.dumps({"items": [], "publish_enabled": False}), encoding="utf-8")
    (out / "analysis-queue.json").write_text(json.dumps({"pending": 0, "publish_enabled": False}), encoding="utf-8")
    (out / "ogren-uret.json").write_text(json.dumps({"kesif_aday_sayisi": 2, "publish_enabled": False}), encoding="utf-8")

    bundle_path = tmp_path / "latest.json"
    bundle = server_sync.export(state, bundle_path, code_version="abc1234")
    assert bundle["oz_onarim"]["publish_enabled"] is False
    assert bundle["ai_drafts"]["publish_enabled"] is False
    assert bundle["analysis_queue"]["pending"] == 0
    assert bundle["ogren_uret"]["kesif_aday_sayisi"] == 2

    archive = tmp_path / "archive.duckdb"
    status_path = tmp_path / "server-status.json"
    server_sync.ingest(bundle, archive, status_path=status_path)
    status = json.loads(status_path.read_text(encoding="utf-8"))
    assert status["oz_onarim"]["publish_enabled"] is False
    assert status["ai_drafts"]["publish_enabled"] is False
    assert status["analysis_queue"]["pending"] == 0
    assert status["ogren_uret"]["kesif_aday_sayisi"] == 2

def test_oz_onarim_zero_query_engine_does_not_false_positive_recover(tmp_path):
    """Hiç sorgu çalıştırmayan motor (sorgu=0, sorgu_yaniti=0, cevapsiz=0) hatalı pozitif ile iyileşmiş sayılmaz."""
    out = tmp_path / "pilot-output"
    out.mkdir()
    durum = tmp_path / "oz-onarim-durum.json"
    steps = tmp_path / "steps.txt"
    steps.write_text("ok turkey_search\n", encoding="utf-8")

    # Önce bing CAPTCHA ile devre kesiciye girer
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 2, "sorgu_yaniti": 0, "cevapsiz": 2, "nedenler": {"captcha": 2}}}}),
        encoding="utf-8",
    )
    r1 = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, simdi=2000.0)
    assert "bing" in r1["devre_kesik_motorlar"]

    # Sonraki döngüde bing hiç sorgu çalıştırmadı (sorgu=0, cevapsiz=0): devre açık kalmalı, duzelen olmamalı
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 0, "sorgu_yaniti": 0, "cevapsiz": 0, "nedenler": {}}}}),
        encoding="utf-8",
    )
    r2 = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, simdi=2100.0)
    assert "bing" in r2["devre_kesik_motorlar"]
    assert "bing" not in r2["duzelen_motorlar"]

    # Sorgu çalıştı ama yanıt 0 geldiyse (sorgu=2, sorgu_yaniti=0, cevapsiz=0) yine iyileşmiş sayılmaz
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 2, "sorgu_yaniti": 0, "cevapsiz": 0, "nedenler": {}}}}),
        encoding="utf-8",
    )
    r3 = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, simdi=2150.0)
    assert "bing" in r3["devre_kesik_motorlar"]
    assert "bing" not in r3["duzelen_motorlar"]

    # Gerçek sorgu yanıt verdiğinde (sorgu=2, sorgu_yaniti=2, cevapsiz=0) devre kapanır ve iyileşme kaydedilir
    (out / "turkey-search.json").write_text(
        json.dumps({"engines": {"bing": {"sorgu": 2, "sorgu_yaniti": 2, "cevapsiz": 0, "nedenler": {}}}}),
        encoding="utf-8",
    )
    r4 = oz.sunucu_dongusu(out, durum, adimlar_yol=steps, simdi=2200.0)
    assert "bing" not in r4["devre_kesik_motorlar"]
    assert "bing" in r4["duzelen_motorlar"]


def test_cycle_sh_step_actually_skips_in_cooldown_and_retries_after_expiry(tmp_path):
    """cycle.sh içindeki step() soğuma süresindeki adımı gerçekten atlar, soğuma bitince yeniden çalıştırır."""
    import sys

    out = tmp_path / "pilot-output"
    out.mkdir()
    durum = tmp_path / "oz-onarim-durum.json"
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    steps_in = tmp_path / "prev-steps.txt"
    steps_in.write_text("FAIL tob_erisim\n", encoding="utf-8")

    # 3 ardışık hatayla tob_erisim devresini aç (soğuma: simdi + 900 sn)
    now_ts = 1_800_000_000.0
    for i in range(3):
        oz.sunucu_dongusu(out, durum, adimlar_yol=steps_in, simdi=now_ts + i)

    # CLI --adim-kontrol soğuma sırasında 42, kritik adımda 0, soğuma bitince 0 döner
    assert oz.main(["--durum", str(durum), "--adim-kontrol", "tob_erisim", "--simdi", str(now_ts + 100)]) == oz.DEVRE_ATLA_CIKIS
    assert oz.main(["--durum", str(durum), "--adim-kontrol", "baseline", "--simdi", str(now_ts + 100)]) == 0
    assert oz.main(["--durum", str(durum), "--adim-kontrol", "tob_erisim", "--simdi", str(now_ts + 2000)]) == 0

    # Gerçek cycle.sh step() gövdesini bash ile çalıştır:
    # 1) Şu an gelecekte biten soğuma (time.time() + 600) → komut ÇALIŞMAMALI
    import time
    real_now = time.time()
    for i in range(3):
        oz.sunucu_dongusu(out, durum, adimlar_yol=steps_in, simdi=real_now - 10 + i)

    cycle_text = CYCLE.read_text(encoding="utf-8")
    m_start = cycle_text.index("step() {")
    m_end = cycle_text.index("\n# periyot ", m_start)
    step_fn = cycle_text[m_start:m_end]

    marker = tmp_path / "ran.flag"
    script_skip = f"""set -uo pipefail
PY={sys.executable!r}
RUN={str(run_dir)!r}
OZ_DURUM={str(durum)!r}
failed=()
cd {str(ROOT)!r}
{step_fn}
step tob_erisim touch {str(marker)!r}
"""
    p1 = subprocess.run(["bash", "-c", script_skip], capture_output=True, text=True, check=False)
    assert p1.returncode == 0, p1.stderr
    assert not marker.exists(), "Soğuma süresindeki adım gerçekten çalıştırıldı!"
    steps_out = (run_dir / "steps.txt").read_text(encoding="utf-8")
    assert "skip tob_erisim (oz_onarim: devre_kesik" in steps_out

    # 2) Soğuma süresini geçmişe çek → step() komutu yeniden çalıştırmalı
    durum_data = json.loads(durum.read_text(encoding="utf-8"))
    durum_data["adimlar"]["tob_erisim"]["devre_acik_kadar"] = real_now - 10.0
    durum.write_text(json.dumps(durum_data), encoding="utf-8")

    p2 = subprocess.run(["bash", "-c", script_skip], capture_output=True, text=True, check=False)
    assert p2.returncode == 0, p2.stderr
    assert marker.exists(), "Soğuma bittikten sonra adım yeniden çalışmadı!"
    steps_out2 = (run_dir / "steps.txt").read_text(encoding="utf-8")
    assert "ok tob_erisim" in steps_out2


def test_eski_taslak_motoru_kapaliyken_yapay_zeka_cagrilmaz_bekleyen_kapanir(tmp_path, monkeypatch):
    """23 Aralık 2026: 7 günde 18 cevabın hiçbiri geçmedi; konular çözüm üreticiye taşındı. Biten taslaklara dokunulmaz."""
    from app.analysis_queue import Queue
    from app.comparison import draft
    monkeypatch.setattr(draft, "run", lambda *a, **k: pytest.fail("yapay zekâ yolu çalıştı"))
    db = tmp_path / "research.duckdb"
    q = Queue.load(db)
    q.done("draft", "biten", "k1", {"text": "taslak"})
    q.fail("draft", "bekleyen", "k2", "denetimden geçmedi")
    q.save()
    r = draft.main([str(tmp_path), "--queue", str(db), "--kapali"])
    assert r["items"] == [] and r["kapanan"] == 1 and r["publish_enabled"] is False
    assert json.loads((tmp_path / "drafts-report.json").read_text(encoding="utf-8"))["durum"].startswith("kapalı")
    assert r["queue"].get("done") == 1


def test_dongude_eski_taslak_varsayilan_kapali():
    dongu = CYCLE.read_text(encoding="utf-8")
    assert 'TASLAK_BAYRAK=--kapali' in dongu and '--queue "$OUT/research.duckdb" $TASLAK_BAYRAK' in dongu
