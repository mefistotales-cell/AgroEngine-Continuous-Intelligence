from datetime import datetime, timedelta

from app import analysis_queue
from app.analysis_queue import MAX_QUALITY_FAILURES, NOT_CONFIGURED, Queue, key, problems


class Clock:
    def __init__(self):
        self.t = datetime(2026, 12, 7, 12, 0)

    def __call__(self):
        return self.t


def test_fail_then_complete_from_queue_and_reuse():
    clock = Clock()
    q = Queue(clock=clock)
    k = key({"brief": 1})
    q.fail("draft", "g1", k, "Tüm sağlayıcılar başarısız — groq: HTTP 429")
    assert q.pending_subjects("draft") == {"g1"} and q.stored("draft", "g1", k) is None
    q.done("draft", "g1", k, {"draft": "metin"})
    assert q.stored("draft", "g1", k) == {"draft": "metin"}
    assert q.pending_subjects("draft") == set()
    assert q.summary()["this_run"]["completed_from_queue"] == 1
    # Girdi değişince saklanan sonuç kullanılmaz: model yeniden çağrılmalı.
    assert q.stored("draft", "g1", key({"brief": 2})) is None


def test_not_configured_is_not_an_outage():
    q = Queue()
    assert q.fail("draft", "g1", "k", "RuntimeError: " + NOT_CONFIGURED) is None
    assert q.tasks == {} and q.summary()["pending"] == 0


def test_pending_first_oldest_first():
    clock = Clock()
    q = Queue(clock=clock)
    q.fail("science", "b", "k", "x")
    clock.t += timedelta(hours=1)
    q.fail("science", "a", "k", "x")
    assert q.order("science", ["c", "a", "d", "b"], lambda s: s) == ["b", "a", "c", "d"]


def test_quality_failures_escalate_but_outages_do_not():
    q = Queue()
    for _ in range(MAX_QUALITY_FAILURES + 3):
        q.fail("draft", "kota", "k", "HTTP 429", error_kind="ai")
    assert q.get("draft", "kota")["status"] == "pending"
    for _ in range(MAX_QUALITY_FAILURES):
        q.fail("draft", "kalite", "k", "kaynaksız sayı", error_kind="quality")
    assert q.get("draft", "kalite")["status"] == "needs_editor" and q.blocked("draft", "kalite", "k")
    # Editör girdiyi düzeltince (yeni anahtar) görev sıfırdan başlar.
    assert not q.blocked("draft", "kalite", "k2")
    assert q.fail("draft", "kalite", "k2", "x", error_kind="quality")["quality_failures"] == 1


def test_obsolete_keeps_history_and_done_untouched():
    q = Queue()
    q.fail("event_pair", "p1", "k", "x")
    q.done("event_pair", "p2", "k", {"same": True})
    assert q.obsolete("event_pair", present={"p3"}) == ["event_pair|p1"]
    assert q.get("event_pair", "p1")["status"] == "obsolete"
    assert q.get("event_pair", "p2")["status"] == "done"


def test_stale_and_editor_problems_for_health_issue():
    clock = Clock()
    q = Queue(clock=clock)
    q.fail("draft", "g1", "k", "HTTP 429")
    for _ in range(MAX_QUALITY_FAILURES):
        q.fail("draft", "g2", "k", "denetim", error_kind="quality")
    clock.t += timedelta(hours=49)
    report = q.summary()
    assert (report["pending"], report["needs_editor"], report["stale_pending"]) == (1, 1, 1)
    text = " ".join(problems(report))
    assert "yapay zekâ bekliyor" in text and "draft|g2" in text
    assert problems(Queue().summary()) == []


def test_partial_result_kept_while_pending():
    q = Queue()
    q.fail("draft", "g1", "k", "denetim yapılamadı", partial={"draft": "yazıldı"})
    q.fail("draft", "g1", "k", "yine yapılamadı")
    assert q.get("draft", "g1")["result"] == {"draft": "yazıldı"}


def test_persistence_roundtrip(tmp_path):
    db = tmp_path / "research.duckdb"
    q = Queue.load(db)
    q.fail("draft", "g1", "k", "HTTP 429")
    q.done("science", "g2", "k", {"papers": [{"doi": "10.1/x"}]})
    assert q.save() == 2
    again = Queue.load(db)
    assert again.pending_subjects("draft") == {"g1"}
    assert again.stored("science", "g2", "k") == {"papers": [{"doi": "10.1/x"}]}
    again.done("draft", "g1", "k", {"draft": "ok"})
    again.save()
    assert Queue.load(db).get("draft", "g1")["status"] == "done"
    report = again.write_report(tmp_path)
    assert (tmp_path / "analysis-queue.json").exists() and report["pending"] == 0


def test_order_gives_starved_tasks_a_turn():
    """Süre bütçesi yüzünden hiç denenemeyen görev, her çalışmada başarısız olan eski görevlerin önüne geçer."""
    from app.analysis_queue import Queue
    q = Queue()
    q.tasks = {
        "a": {"kind": "draft", "subject": "a", "status": "pending", "attempts": 11, "error_kind": "ai", "created_at": "2026-12-07T01"},
        "b": {"kind": "draft", "subject": "b", "status": "pending", "attempts": 10, "error_kind": "time", "created_at": "2026-12-07T02"},
        "c": {"kind": "draft", "subject": "c", "status": "pending", "attempts": 2, "error_kind": "quality", "created_at": "2026-12-07T03"},
    }
    assert q.order("draft", ["a", "b", "c", "new"], lambda i: i) == ["b", "c", "a", "new"]


def test_ai_failures_back_off_and_do_not_repeat_every_run():
    """V3 §13: aynı başarısız istek her çalışmada tekrarlanmaz. 2. hatadan sonra 2, 4, 8, 16 ve en çok 24 saat beklenir."""
    from app.analysis_queue import BACKOFF_MAX_H
    clock = Clock()
    q = Queue(clock=clock)
    k = key({"brief": 1})
    q.fail("draft", "g1", k, "Tüm sağlayıcılar başarısız — groq: HTTP 429")
    assert q.cooling("draft", "g1", k) is None  # ilk hatadan sonra bir sonraki çalışma dener
    beklemeler = []
    for _ in range(7):
        q.fail("draft", "g1", k, "Tüm sağlayıcılar başarısız — groq: HTTP 429")
        beklemeler.append(q.cooling("draft", "g1", k))
    assert beklemeler == [2, 4, 8, 16, BACKOFF_MAX_H, BACKOFF_MAX_H, BACKOFF_MAX_H]
    clock.t += timedelta(hours=23)
    assert q.cooling("draft", "g1", k) == 1.0
    clock.t += timedelta(hours=1)
    assert q.cooling("draft", "g1", k) is None
    # Bekleme görevi değiştirmez; girdi değişirse (editör düzeltmesi) bekleme yoktur.
    assert q.get("draft", "g1")["status"] == "pending"
    assert q.cooling("draft", "g1", key({"brief": 2})) is None


def test_time_and_quality_failures_do_not_back_off():
    clock = Clock()
    q = Queue(clock=clock)
    for _ in range(5):
        q.fail("draft", "t", "k", "Süre bütçesi doldu", error_kind="time")
        q.fail("draft", "q", "k", "denetim", error_kind="quality")
    assert q.cooling("draft", "t", "k") is None and q.cooling("draft", "q", "k") is None


def test_cooling_tasks_do_not_take_the_front_of_the_queue():
    clock = Clock()
    q = Queue(clock=clock)
    for _ in range(3):
        q.fail("draft", "soguyan", "k1", "HTTP 429")
    q.fail("draft", "sirada", "k2", "Süre bütçesi doldu", error_kind="time")
    assert q.order("draft", ["yeni", "soguyan", "sirada"], lambda s: s) == ["sirada", "yeni", "soguyan"]


def test_kesintide_bin_gorev_kaybolmaz_ve_servis_donunce_tamamlanir(tmp_path):
    """Editör isteği, 23 Aralık 2026: servis kesildiğinde 1.000 araştırma görevi durumuyla kalır, dönünce hepsi biter."""
    clock, yol = Clock(), tmp_path / "a.duckdb"
    q = Queue(yol, clock=clock)
    for i in range(1000):
        q.fail("yazi", f"konu-{i}", f"girdi-{i}", "deepseek: HTTP 503", error_kind="ai")
    q.save()
    for _ in range(2):  # kesinti sürüyor: her döngü yeni süreçtir, dosyadan okur
        clock.t += timedelta(hours=2)
        q = Queue.load(yol, clock=clock)
        assert q.summary()["asama"] == {"retry_wait": 1000}
        for i in range(0, 1000, 50):
            if q.cooling("yazi", f"konu-{i}", f"girdi-{i}") is None:
                q.fail("yazi", f"konu-{i}", f"girdi-{i}", "deepseek: HTTP 503", error_kind="ai")
        q.save()
    clock.t += timedelta(hours=24)
    q = Queue.load(yol, clock=clock)
    sira = q.order("yazi", [f"konu-{i}" for i in range(1000)], lambda s: s)
    assert len(sira) == len(set(sira)) == 1000 and not any(q.cooling("yazi", s, s.replace("konu", "girdi")) for s in sira)
    for s in sira:
        q.done("yazi", s, s.replace("konu", "girdi"), {"status": "editor_review"})
    q.save()
    son = Queue.load(yol, clock=clock).summary()
    assert son["asama"] == {"approved": 1000} and son["pending"] == 0 and son["this_run"]["queued"] == 0


def test_asama_saklanan_durumdan_okunur():
    q = Queue(clock=Clock())
    q.fail("yazi", "a", "k", "süre doldu", error_kind="time")
    q.fail("yazi", "b", "k", "bağlantı koptu", error_kind="network")
    q.fail("yazi", "c", "k", "kaynaksız sayı", error_kind="quality", partial={"kalan": {}})
    for _ in range(6):
        q.fail("yazi", "d", "k", "kaynaksız sayı", error_kind="quality")
    q.done("yazi", "e", "k", {"status": "editor_review"})
    q.done("yenilik", "f", "k", {"yenilik": False, "neden": "özet yok"})
    q.done("havuz", "g", "k", {"sonuc": "az yayın"})
    q.done("havuz", "h", "k", {"sonuc": "tutarlı"})
    q.fail("eski", "i", "k", "HTTP 503")
    q.obsolete("eski", set())
    assert {t["subject"]: analysis_queue.asama(t) for t in q.tasks.values()} == {
        "a": "pending", "b": "retry_wait", "c": "verification", "d": "rejected", "e": "approved", "f": "rejected", "g": "rejected", "h": "approved", "i": "closed"}
    assert {t["status"] for t in q.tasks.values()} <= {"pending", "done", "needs_editor", "obsolete"}, "saklanan durum adları değişmez"
