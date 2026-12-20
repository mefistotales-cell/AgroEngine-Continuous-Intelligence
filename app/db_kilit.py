"""Veritabanı kilit ölçümü ve tek yazıcı.

Orchestrator belleği SQLite'tır. Beş motor aynı dosyaya ayrı bağlantıyla yazınca
`database is locked` oluşur: WAL yok, meşgul zaman aşımı kısa, yazma işlemi uzun.

Üretim yolu: WAL, busy_timeout, kısa işlem, tek yazıcı kuyruğu. Kayıt kaybı yok.
Bekleme sayısı, toplam, p95, en uzun bekleme ve zaman aşımı motor ve işlem başına yazılır.
Ölçülemeyen alan `olculemedi` kalır.
"""
from __future__ import annotations

import sqlite3
import threading
import time
from collections import defaultdict
from queue import Queue

V2_KATMAN = "Ortak orchestrator"


def _yuzde(sirali, yuzde):
    if not sirali:
        return "olculemedi"
    if len(sirali) == 1:
        return round(sirali[0], 3)
    i = min(len(sirali) - 1, max(0, int(round((yuzde / 100) * (len(sirali) - 1)))))
    return round(sirali[i], 3)


class Olcu:
    def __init__(self):
        self._kilit = threading.Lock()
        self._bekleme = defaultdict(list)
        self.erisim = defaultdict(int)
        self.kilit_hata = defaultdict(int)
        self.zaman_asimi = defaultdict(int)

    def ekle(self, motor, islem, bekleme_ms, *, kilit_hata=0, zaman_asimi=0):
        anahtar = (motor or "motor_yok", islem or "islem_yok")
        with self._kilit:
            self.erisim[anahtar] += 1
            self._bekleme[anahtar].append(float(bekleme_ms))
            self.kilit_hata[anahtar] += int(kilit_hata)
            self.zaman_asimi[anahtar] += int(zaman_asimi)

    def ozet(self):
        satirlar = []
        with self._kilit:
            anahtarlar = set(self.erisim) | set(self._bekleme) | set(self.kilit_hata)
            for motor, islem in sorted(anahtarlar):
                bek = sorted(self._bekleme.get((motor, islem), []))
                pozitif = [x for x in bek if x > 0]
                satirlar.append({
                    "motor": motor,
                    "islem": islem,
                    "erisim": self.erisim.get((motor, islem), 0),
                    "bekleme_sayisi": len(pozitif),
                    "toplam_ms": round(sum(bek), 3) if bek else 0,
                    "p95_ms": _yuzde(bek, 95) if bek else "olculemedi",
                    "max_ms": round(bek[-1], 3) if bek else "olculemedi",
                    "zaman_asimi": self.zaman_asimi.get((motor, islem), 0),
                    "kilit_hata": self.kilit_hata.get((motor, islem), 0),
                })
        return {
            "satirlar": satirlar,
            "kilit_hata": sum(s["kilit_hata"] for s in satirlar),
            "zaman_asimi": sum(s["zaman_asimi"] for s in satirlar),
            "bekleme_sayisi": sum(s["bekleme_sayisi"] for s in satirlar),
            "toplam_ms": round(sum(s["toplam_ms"] for s in satirlar), 3),
        }


def sqlite_baglan(yol, *, timeout_sn=5.0, wal=True):
    con = sqlite3.connect(str(yol), timeout=timeout_sn, check_same_thread=False)
    if wal:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute(f"PRAGMA busy_timeout={int(timeout_sn * 1000)}")
        con.execute("PRAGMA synchronous=NORMAL")
    con.execute(
        "CREATE TABLE IF NOT EXISTS ortak_bellek ("
        "motor TEXT, anahtar TEXT, alan TEXT, deger TEXT, kaynak TEXT, kosu TEXT, "
        "PRIMARY KEY(motor, anahtar, alan))"
    )
    return con


class Yazici:
    """Tek yazıcı. Motorlar kuyruğa bırakır; işlem kısa tutulur."""

    def __init__(self, yol, olcu=None):
        self.yol = str(yol)
        self.olcu = olcu or Olcu()
        self._kuyruk = Queue()
        self._hata = None
        con = sqlite_baglan(self.yol)
        con.close()
        self._isci = threading.Thread(target=self._dongu, name="ortak-bellek-yazici", daemon=True)
        self._isci.start()

    def _dongu(self):
        con = sqlite_baglan(self.yol)
        try:
            while True:
                paket = self._kuyruk.get()
                if paket is None:
                    break
                bas = time.perf_counter()
                hata = None
                for deneme in range(3):
                    try:
                        con.execute("BEGIN")
                        con.executemany(
                            "INSERT OR REPLACE INTO ortak_bellek VALUES (?,?,?,?,?,?)",
                            paket["satirlar"],
                        )
                        con.commit()
                        hata = None
                        break
                    except sqlite3.OperationalError as e:
                        con.rollback()
                        hata = e
                        time.sleep(0.02 * (deneme + 1))
                if hata is not None:
                    kilit = kilit_hata_mi(str(hata))
                    self.olcu.ekle(paket["motor"], "yaz", (time.perf_counter() - bas) * 1000,
                                   kilit_hata=1 if kilit else 0)
                    paket["hata"] = hata
                else:
                    self.olcu.ekle(paket["motor"], "yaz", (time.perf_counter() - bas) * 1000)
                paket["bitti"].set()
        finally:
            con.close()

    def yaz(self, motor, satirlar, *, bekle_sn=30):
        if not satirlar:
            return
        paket = {"motor": motor, "satirlar": list(satirlar), "bitti": threading.Event(), "hata": None}
        bas = time.perf_counter()
        self._kuyruk.put(paket)
        if not paket["bitti"].wait(bekle_sn):
            self.olcu.ekle(motor, "yaz", bekle_sn * 1000, zaman_asimi=1, kilit_hata=0)
            raise TimeoutError("ortak bellek yazıcısı zaman aşımı")
        self.olcu.ekle(motor, "kuyruk", (time.perf_counter() - bas) * 1000)
        if paket["hata"] is not None:
            raise paket["hata"]

    def kapat(self):
        self._kuyruk.put(None)
        self._isci.join(timeout=10)

    def satirlar(self):
        con = sqlite_baglan(self.yol)
        try:
            return [
                dict(zip(("motor", "anahtar", "alan", "deger", "kaynak", "kosu"), r))
                for r in con.execute(
                    "SELECT motor, anahtar, alan, deger, kaynak, kosu FROM ortak_bellek ORDER BY 1, 2, 3"
                )
            ]
        finally:
            con.close()


def duckdb_ac(yol, *, read_only=False, motor="hazine_duzen", islem="oku", olcu=None):
    """DuckDB açılış süresi ve kilit hatası. Tek yazıcı kuralı çağıranda kalır."""
    import duckdb
    olcu = olcu or Olcu()
    bas = time.perf_counter()
    from app.consistency import connect_archive_db
    try:
        con = connect_archive_db(yol, read_only=read_only)
    except Exception as e:
        olcu.ekle(motor, islem, (time.perf_counter() - bas) * 1000,
                  kilit_hata=1 if kilit_hata_mi(str(e)) else 0)
        raise
    olcu.ekle(motor, islem, (time.perf_counter() - bas) * 1000)
    return con, olcu


def kilit_hata_mi(metin):
    m = (metin or "").lower()
    return "locked" in m or "busy" in m or "could not set lock" in m


def onceki_yol(yol, *, motorler=5, beklet_sn=0.12):
    """WAL ve kısa meşgul süresi olmadan beş yazıcı. Üretim yolu değil; önceki ölçüm."""
    yol = str(yol)
    con = sqlite3.connect(yol, timeout=0.01)
    con.execute("CREATE TABLE IF NOT EXISTS t (n INTEGER)")
    con.commit()
    con.close()
    olcu = Olcu()
    hatalar = []

    def bir(i):
        bas = time.perf_counter()
        bag = sqlite3.connect(yol, timeout=0.02, isolation_level=None)
        try:
            bag.execute("BEGIN IMMEDIATE")
            bag.execute("INSERT INTO t VALUES (?)", (i,))
            time.sleep(beklet_sn)
            bag.execute("COMMIT")
        except sqlite3.OperationalError as e:
            olcu.ekle(f"motor_{i}", "yaz_kilitli", (time.perf_counter() - bas) * 1000,
                      kilit_hata=1 if kilit_hata_mi(str(e)) else 0, zaman_asimi=1)
            hatalar.append(str(e))
        else:
            olcu.ekle(f"motor_{i}", "yaz_kilitli", (time.perf_counter() - bas) * 1000)
        finally:
            bag.close()

    parca = [threading.Thread(target=bir, args=(i,)) for i in range(motorler)]
    for t in parca:
        t.start()
    for t in parca:
        t.join()
    ozet = olcu.ozet()
    ozet["yol"] = "wal_yok_kisa_timeout"
    return ozet


def sonraki_yol(yol, *, motorler=5, adet=20):
    """Tek yazıcı kuyruğu. Her satır durur."""
    yazici = Yazici(yol)
    beklenen = motorler * adet

    def bir(i):
        motor = f"motor_{i}"
        satirlar = [(motor, f"k{i}:{n}", "n", str(n), "olcum", "k") for n in range(adet)]
        yazici.yaz(motor, satirlar)

    parca = [threading.Thread(target=bir, args=(i,)) for i in range(motorler)]
    for t in parca:
        t.start()
    for t in parca:
        t.join()
    duran = len(yazici.satirlar())
    ozet = yazici.olcu.ozet()
    yazici.kapat()
    ozet["yol"] = "wal_tek_yazici"
    ozet["duran_satir"] = duran
    ozet["beklenen_satir"] = beklenen
    ozet["kayip"] = beklenen - duran
    return ozet
