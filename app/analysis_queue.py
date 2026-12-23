"""Bekleyen analiz kuyruğu (hibrit sistem): yapay zekâ olmadan veri toplama sürer, model isteyen işler bekler.

Model gerektiren her analiz (olay eşleştirme, bilimsel sorgu ve ilgi denetimi, taslak ve bağımsız denetim) bir
görev olarak tutulur. Görev kimliği tür + konudur (ör. draft|<eksik-id>); girdi anahtarı (input_key) analizi
belirleyen girdilerin özetidir.

Durumlar:
  pending       Tamamlanamadı (kota, sağlayıcı hatası, ağ, denetimden geçmeyen model çıktısı). Her çalışmada önce bu
                görevler denenir.
  done          Tamamlandı; sonuç saklanır. Girdi değişmedikçe model yeniden çağrılmaz, saklanan sonuç kullanılır.
  needs_editor  Model çıktısı üst üste MAX_QUALITY_FAILURES kez denetimden geçmedi. Kota/kesinti bu sayıya girmez.
                Sistem sağlığı issue'sunda görünür; editör girdiyi düzeltince (yeni input_key) görev yeniden başlar.
  obsolete      Konu artık geçerli değil (eksik kapandı, haber akıştan düştü). Silinmez, iz kalır.

Aşama (editör isteği, 23 Aralık 2026) bu durumlardan okunur, ayrıca saklanmaz; saklanan durum adları değişmez:
  pending (bekliyor) · retry_wait (servis kesildi, sonraki denemeyi bekliyor) · verification (taslağı var, kanıt denetiminden geçmedi,
  düzeltiliyor) · approved (kontrolleri geçti; yayın değildir, editör onayı bekler) · rejected (üst üste geçemedi ya da sonucu elendi) ·
  closed (konu artık yok). Yerel model kurulu olmadığı için local_processing aşaması yoktur; hangi sağlayıcının işlediği ai_cagri tablosundadır.

Sağlayıcı hiç tanımlı değilse (ör. anahtarsız sunucu döngüsü, PR kontrolü) bu kesinti sayılmaz: görev açılmaz,
var olan bekleyen görevlere dokunulmaz. Böylece kuyruk anahtarlı ana çalışmalarda tamamlanır.
Tablo research.duckdb içindedir ve data dalında kalıcıdır. Anahtar ya da model metni dışında gizli bilgi yazılmaz.
"""
from app.consistency import open_archive_db
import argparse
import hashlib
import json
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DDL = ("CREATE TABLE IF NOT EXISTS analysis_queue (task_id VARCHAR PRIMARY KEY, kind VARCHAR, subject VARCHAR, "
       "input_key VARCHAR, status VARCHAR, attempts INTEGER, quality_failures INTEGER, created_at TIMESTAMP, "
       "updated_at TIMESTAMP, last_error VARCHAR, error_kind VARCHAR, result JSON)")
COLUMNS = ("task_id", "kind", "subject", "input_key", "status", "attempts", "quality_failures", "created_at",
           "updated_at", "last_error", "error_kind", "result")
MAX_QUALITY_FAILURES = 6
STALE_PENDING_H = 48
# Kota/sağlayıcı ya da ağ hatası alan bekleyen görev, bekleme süresi dolmadan yeniden denenmez (V3 §13: aynı başarısız
# isteği kontrolsüz tekrarlama). 11 Aralık 2026: beş taslak 7–23 kez denenmişti; her çalışmada aynı sağlayıcı zinciri
# yeniden harcanıyordu. Süre: 2^(deneme-1) saat, en çok BACKOFF_MAX_H. Kalite hatası (denetim) bu sınıra girmez,
# MAX_QUALITY_FAILURES ile editöre gider; süre bütçesi (time) model çağrısı değildir, beklemeye sokmaz.
BACKOFF_KINDS = ("ai", "network")
BACKOFF_MAX_H = 24
NOT_CONFIGURED = "Model credentials or model ID not configured"


def key(value):
    """Girdi anahtarı: JSON olarak sıralanmış girdinin kısa özeti."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]


def not_configured(error):
    return NOT_CONFIGURED in str(error)


def asama(t: dict) -> str:
    """Görevin aşaması; saklanan durumdan, hatanın türünden ve sonuçtan okunur."""
    if t["status"] == "done":
        r = t.get("result") if isinstance(t.get("result"), dict) else {}
        return "rejected" if r.get("status") in ("red", "rejected") or r.get("yenilik") is False or r.get("sonuc") == "az yayın" else "approved"
    if t["status"] == "pending":
        return "retry_wait" if t.get("error_kind") in BACKOFF_KINDS else "verification" if t.get("error_kind") == "quality" else "pending"
    return {"needs_editor": "rejected", "obsolete": "closed"}.get(t["status"], t["status"])


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


class Queue:
    """Bellekte çalışır; load/save ile DuckDB'ye bağlanır. path verilmezse kalıcı değildir (davranış yine aynı)."""

    def __init__(self, path=None, clock=now):
        self.path, self.clock, self.tasks, self.touched = (str(path) if path else None), clock, {}, set()
        self.events = []

    # --- kalıcılık -------------------------------------------------------------------------------
    @classmethod
    def load(cls, path=None, clock=now):
        q = cls(path, clock)
        if q.path and Path(q.path).exists():
            import duckdb
            with open_archive_db(q.path) as db:
                db.execute(DDL)
                for row in db.execute(f"SELECT {', '.join(COLUMNS)} FROM analysis_queue").fetchall():
                    t = dict(zip(COLUMNS, row))
                    t["result"] = json.loads(t["result"]) if t["result"] else None
                    q.tasks[t["task_id"]] = t
        return q

    def save(self):
        if not self.path or not self.touched:
            return 0
        import duckdb
        with open_archive_db(self.path) as db:
            db.execute(DDL)
            db.execute("BEGIN")
            try:
                for tid in sorted(self.touched):
                    t = self.tasks[tid]
                    values = [t[c] if c != "result" else (json.dumps(t[c], ensure_ascii=False) if t[c] is not None else None)
                              for c in COLUMNS]
                    db.execute(f"INSERT OR REPLACE INTO analysis_queue ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})", values)
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise
        return len(self.touched)

    # --- sorgu -----------------------------------------------------------------------------------
    @staticmethod
    def tid(kind, subject):
        return f"{kind}|{subject}"

    def get(self, kind, subject):
        return self.tasks.get(self.tid(kind, subject))

    def stored(self, kind, subject, input_key):
        """Aynı girdiyle tamamlanmış görevin sonucu; yoksa None (model çağrılmalı)."""
        t = self.get(kind, subject)
        if t and t["status"] == "done" and t["input_key"] == input_key:
            return t["result"]
        return None

    def blocked(self, kind, subject, input_key):
        """Aynı girdiyle editör bekleyen görev: model yeniden çağrılmaz (kota boşa gitmez)."""
        t = self.get(kind, subject)
        return bool(t and t["status"] == "needs_editor" and t["input_key"] == input_key)

    def backoff_h(self, task):
        """Görevin yeniden denenebilmesi için son hatadan sonra geçmesi gereken saat (0: hemen)."""
        if task["status"] != "pending" or task.get("error_kind") not in BACKOFF_KINDS:
            return 0
        n = max(int(task.get("attempts") or 0), 1)
        return min(2 ** (n - 1), BACKOFF_MAX_H) if n > 1 else 0

    def cooling(self, kind, subject, input_key):
        """Aynı girdiyle kota/ağ hatası almış ve bekleme süresi dolmamış görev: model çağrılmaz, görev değişmez.
        Dönüş: kalan saat (yuvarlanmış) ya da None. Girdi değiştiyse bekleme yoktur (yeni görev)."""
        t = self.get(kind, subject)
        if not t or t.get("input_key") != input_key:
            return None
        return self._left(t)

    def _left(self, t):
        wait = self.backoff_h(t)
        if not wait or not isinstance(t.get("updated_at"), datetime):
            return None
        left = wait - (self.clock() - t["updated_at"]).total_seconds() / 3600
        return round(left, 1) if left > 0 else None

    def pending_subjects(self, kind):
        return {t["subject"] for t in self.tasks.values() if t["kind"] == kind and t["status"] == "pending"}

    def order(self, kind, items, subject_of):
        """Bekleyen görevler önce, sonra yeniler. Bekleyenler arasında: süre bütçesi yüzünden hiç denenemeyen (time)
        önce, sonra daha az denenen, sonra en eski. Böylece her çalışmada başarısız olan görevler bütçeyi tüketip
        sıradakileri aç bırakmaz (8 Aralık: iki taslak 10 çalışma boyunca 'süre bütçesi doldu')."""
        pend = {t["subject"]: (0 if t.get("error_kind") == "time" else 1, t.get("attempts", 0), t["created_at"])
                for t in self.tasks.values() if t["kind"] == kind and t["status"] == "pending"
                and not self._left(t)}
        first = sorted((i for i in items if subject_of(i) in pend), key=lambda i: pend[subject_of(i)])
        return first + [i for i in items if subject_of(i) not in pend]

    # --- güncelleme ------------------------------------------------------------------------------
    def _task(self, kind, subject, input_key):
        tid, stamp = self.tid(kind, subject), self.clock()
        t = self.tasks.get(tid)
        if t is None or t["input_key"] != input_key:
            # Yeni görev ya da girdi değişti: sayaçlar sıfırlanır (editör düzeltmesi görevi yeniden başlatır).
            t = {"task_id": tid, "kind": kind, "subject": subject, "input_key": input_key, "status": "pending",
                 "attempts": 0, "quality_failures": 0, "created_at": stamp, "updated_at": stamp, "last_error": None,
                 "error_kind": None, "result": None}
            self.tasks[tid] = t
        self.touched.add(tid)
        return t

    def done(self, kind, subject, input_key, result=None):
        t = self._task(kind, subject, input_key)
        was = t["status"]
        t.update(status="done", attempts=t["attempts"] + 1, updated_at=self.clock(), last_error=None, error_kind=None,
                 result=result)
        self.events.append(("completed_from_queue" if was == "pending" and t["attempts"] > 1 else "completed", t["task_id"]))
        return t

    def fail(self, kind, subject, input_key, error, error_kind="ai", partial=None):
        """Tamamlanamayan analiz kuyruğa alınır. error_kind: ai (kota/sağlayıcı), network, quality (denetim), time.
        Sağlayıcı hiç tanımlı değilse kesinti sayılmaz: görev açılmaz (None döner)."""
        if error_kind == "ai" and not_configured(error):
            return None
        t = self._task(kind, subject, input_key)
        quality = t["quality_failures"] + (1 if error_kind == "quality" else 0)
        status = "needs_editor" if quality >= MAX_QUALITY_FAILURES else "pending"
        t.update(status=status, attempts=t["attempts"] + 1, quality_failures=quality, updated_at=self.clock(),
                 last_error=str(error)[:300], error_kind=error_kind,
                 result=partial if partial is not None else t["result"])
        self.events.append(("queued" if status == "pending" else "needs_editor", t["task_id"]))
        return t

    def obsolete(self, kind, present):
        """Bu çalışmada artık bulunmayan konuların bekleyen görevleri kapanır (silinmez)."""
        closed = []
        for t in self.tasks.values():
            if t["kind"] == kind and t["status"] in ("pending", "needs_editor") and t["subject"] not in present:
                t.update(status="obsolete", updated_at=self.clock(), last_error="Konu bu çalışmada artık yok")
                self.touched.add(t["task_id"])
                closed.append(t["task_id"])
        self.events += [("obsolete", c) for c in closed]
        return closed

    # --- rapor -----------------------------------------------------------------------------------
    def summary(self, at=None):
        at = at or self.clock()
        counts = {}
        for t in self.tasks.values():
            counts.setdefault(t["kind"], {}).setdefault(t["status"], 0)
            counts[t["kind"]][t["status"]] += 1
        asamalar = {}
        for t in self.tasks.values():
            asamalar[asama(t)] = asamalar.get(asama(t), 0) + 1
        waiting = [t for t in self.tasks.values() if t["status"] in ("pending", "needs_editor")]
        age = lambda t: (at - t["created_at"]).total_seconds() / 3600
        stale = [t for t in waiting if t["status"] == "pending" and age(t) > STALE_PENDING_H]
        return {
            "counts": counts,
            "asama": asamalar,
            "pending": sum(t["status"] == "pending" for t in waiting),
            "needs_editor": sum(t["status"] == "needs_editor" for t in waiting),
            "stale_pending": len(stale),
            "oldest_pending_hours": round(max((age(t) for t in waiting if t["status"] == "pending"), default=0), 1),
            "waiting": [{"task": t["task_id"], "status": t["status"], "asama": asama(t), "attempts": t["attempts"], "error_kind": t["error_kind"],
                         "last_error": t["last_error"], "hours": round(age(t), 1)}
                        for t in sorted(waiting, key=lambda t: t["created_at"])][:50],
            "this_run": {e: sum(1 for x, _ in self.events if x == e)
                         for e in ("queued", "completed", "completed_from_queue", "needs_editor", "obsolete")},
            "publish_enabled": False,
        }

    def write_report(self, output):
        """Adımlar sırayla aynı rapora eklenir: analysis-queue.json en son durumu gösterir."""
        report = self.summary()
        Path(output).mkdir(parents=True, exist_ok=True)
        (Path(output) / "analysis-queue.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str))
        return report


def problems(report, stale_h=STALE_PENDING_H):
    """Sistem sağlığı için: uzun süredir bekleyen ya da editör bekleyen analizler."""
    out = []
    if report.get("stale_pending"):
        out.append(f"{report['stale_pending']} analiz {stale_h} saatten uzun süredir yapay zekâ bekliyor "
                   f"(en eskisi {report.get('oldest_pending_hours')} saat). Sağlayıcı kotalarını ve anahtarları denetleyin.")
    if report.get("needs_editor"):
        tasks = [w["task"] for w in report.get("waiting", []) if w["status"] == "needs_editor"][:5]
        out.append(f"{report['needs_editor']} analiz model çıktısı üst üste denetimden geçmediği için editör bekliyor: "
                   + ", ".join(tasks))
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description="Bekleyen analiz kuyruğunun özeti (yayın yok)")
    a.add_argument("archive", help="research.duckdb")
    a.add_argument("--out", required=True, help="Özet JSON dosyası")
    args = a.parse_args(argv)
    report = Queue.load(args.archive).summary()
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    print("ANALYSIS_QUEUE " + json.dumps({k: report[k] for k in ("pending", "needs_editor", "stale_pending", "counts")},
                                         ensure_ascii=False))
    return report


if __name__ == "__main__":
    main()
