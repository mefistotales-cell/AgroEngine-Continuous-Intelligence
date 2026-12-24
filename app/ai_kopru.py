"""Motorlarla yapay zekâ arasındaki tek kapı: kim ne kadar sordu, cevabın kaçı işe yaradı, hangi hatadan ders çıktı.

Neden (editör isteği, 22 Aralık 2026: "motor ve yapay zekâ ilişkisi kusursuza yakın, hibrit ve otonom olsun"). Eski düzende
motorlar model yönlendiriciyi doğrudan çağırıyordu: günlük sınırı günün ilk döngüleri bitiriyor, hangi motorun kaç cevabının
çöpe gittiği bilinmiyor, aynı hata her gün yeniden yapılıyordu.

İş bölümü: motor hesaplar, seçer ve denetler; yapay zekâ yazar, yorumlar ve fikir verir. Kanıt her zaman motordan gelir.
  1 pay  : günlük ücretli çağrı motorlara paylaştırılır (config/ai_paylari.json) ve güne yayılarak açılır. Motor yeni işe
           başlamadan `yeter` diye sorar; payı açılmamışsa iş hata almadan sıradaki döngüyü bekler. Akşam kullanılmayan pay
           bütün motorlara açılır. Ücretli sağlayıcı yoksa ya da günlük sınırı dolduysa beklenmez, ücretsiz modeller denenir.
  2 kayıt: her çağrı motoruyla yazılır; kod süzgeci ya da denetçi cevabı geri çevirdiyse nedeniyle işaretlenir (`ai_cagri`).
  3 ders : süzgecin aynı motorda en az üç kez yakaladığı hata, o motorun yönergesine kendiliğinden eklenir. Son 14 günün hataları öne
           geçer; hata kesilince ders unutulmaz, eskilerin arasında durur (editör, 24 Aralık 2026: hafıza birike birike gitsin). Yalnız süzgecin sabit cümlesi eklenir; denetçinin ve kaynağın serbest metni yönergeye girmez.
  4 ayar : cevaplarının çoğu geri çevrilen motorun payı kendiliğinden yarıya iner, düzelince geri gelir.
  5 ölçü : `ozet` motor başına çağrı, kabul oranı ve en sık hatayı verir; motor bekçisi (app/motor_bekcisi.py) denetler.

Yönlendirici (app/model_router.py) aynen çalışır: sağlayıcı sırası, günlük sınır, bakiye tabanı ve bekleme onundur. Yayın yok.
"""
from __future__ import annotations

from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from contextlib import closing
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import time

from app import model_router
from app.model_draft import LAST_MODEL

V2_KATMAN = "Yapay zekâ analiz katmanı"
PAYLAR = Path(__file__).resolve().parents[1] / "config" / "ai_paylari.json"
DDL = ("CREATE TABLE IF NOT EXISTS ai_cagri (kimlik VARCHAR PRIMARY KEY, ts TIMESTAMP, motor VARCHAR, saglayici VARCHAR, model VARCHAR, "
       "sure_sn DOUBLE, durum VARCHAR, sonuc VARCHAR, kaynak VARCHAR, nedenler JSON)")
DERS_GUN, DERS_EN_AZ, DERS_EN_COK = 14, 3, 3  # son günlerden en çok üç, daha eskilerden de en çok üç ders
KESINTI = 5  # art arda bu kadar iş sağlayıcı hatası alırsa kesinti vardır: sıradaki işlere dokunulmaz, bekletme cezası almazlar
VERIM_GUN, VERIM_EN_AZ, DUSUK_KABUL = 7, 20, 30  # son 7 günde en az 20 sonuç varsa ve yüzde 30'dan azı kabul edildiyse verim düşüktür
SUZGEC, DENETCI = "süzgeç", "denetçi"
DENETIM = "denetim"
DERS_BASLIGI = "\nBu işte en sık yapılan hatalar; bunları yapma:\n"


def _simdi():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def paylar(yol=PAYLAR) -> dict:
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def acilan(pay: float, saat: float, acilis: int) -> int:
    """Günün bu saatine kadar açılan çağrı: gün başında bir bölümü, sonra saat geçtikçe tamamı."""
    return int(pay * min(1.0, (saat + acilis) / 24))


def hata_turu(neden: str) -> str:
    """Süzgeç cümlesinin sabit bölümü: alıntı ve ayraç içi çıkar, iki noktadan sonrası atılır."""
    return re.sub(r"\s+", " ", re.sub(r"\"[^\"]*\"|\([^)]*\)", " ", str(neden)).split(":")[0]).strip(" ;,.")[:120]


def _verim(db, motor, simdi, gun=VERIM_GUN) -> tuple[int, int]:
    """(kabul, ret) son günlerde."""
    return db.execute("SELECT count(*) FILTER (sonuc = 'kabul'), count(*) FILTER (sonuc = 'ret') FROM ai_cagri WHERE motor = ? AND ts >= ?",
                      [motor, simdi - timedelta(days=gun)]).fetchone()


def dusuk_verim(kabul: int, ret: int) -> bool:
    return kabul + ret >= VERIM_EN_AZ and 100 * kabul < DUSUK_KABUL * (kabul + ret)


class SureBitti(RuntimeError):
    """Adımın süresi doldu: yeni çağrı yapılmaz. Sağlayıcı hatası değildir."""


class Kopru:
    """`model_router.route` yerine geçer: kopru(yük, system=…, validate=…) → metin. Sonucu motor `sonuc` ile bildirir."""

    def __init__(self, motor: str, rota=None, saat=_simdi, ayar: dict | None = None):
        self.motor, self.rota, self.saat, self.ayar = motor, rota or model_router.route, saat, ayar or paylar()
        self.son, self._dersler = None, None
        self.son_an: float | None = None  # time.monotonic; bu andan sonra yeni çağrı başlamaz

    def sure_doldu(self) -> bool:
        return self.son_an is not None and time.monotonic() >= self.son_an

    def yeter(self, gereken: int = 1) -> bool:
        """Yeni işe başlanabilir mi? gereken: işin olağan çağrı sayısı. Başlamış iş yarıda kesilmez."""
        simdi, sinir = self.saat(), model_router.limits()
        ucretli = [s for s in model_router.order() if s in model_router.PAID]
        # Pay, günlük sınırı motorlara böler; sınırı olmayan sağlayıcı varsa bölünecek bir şey yoktur (editör, 22 Aralık 2026: "sınır koyma").
        if not ucretli or any(s not in sinir for s in ucretli) or simdi.hour >= self.ayar["ortak_saat"]:
            return True
        if all(s in sinir and model_router.used_today(s, simdi.date().isoformat()) >= sinir[s] for s in ucretli):
            return True  # günlük sınır doldu: pay beklemek anlamsız, ücretsiz modeller denenir
        db = model_router._db()
        if db is None:
            return True
        with closing(db):
            db.execute(DDL)
            n = db.execute("SELECT count(*) FROM ai_cagri WHERE motor = ? AND ts >= ? AND saglayici IN (SELECT unnest(?))",
                           [self.motor, datetime(simdi.year, simdi.month, simdi.day), sorted(model_router.PAID)]).fetchone()[0]
            pay = self.ayar["gunluk_pay"].get(self.motor, self.ayar["tanimsiz_pay"]) * (0.5 if dusuk_verim(*_verim(db, self.motor, simdi)) else 1)
        return acilan(pay, simdi.hour + simdi.minute / 60, self.ayar["acilis_saat"]) - n >= gereken

    def __call__(self, yuk, system=None, validate=None, **ek):
        if self.sure_doldu():
            raise SureBitti("adımın süresi doldu")
        dersler = self.dersler()
        if system and dersler:
            system += DERS_BASLIGI + "".join(f"- {d}\n" for d in dersler)
        basla = time.monotonic()
        try:
            metin = self.rota(yuk, system=system, validate=validate, **ek)
        except RuntimeError as h:
            self._yaz(None, time.monotonic() - basla, "hata", [str(h)[:300]])
            raise
        self._yaz(model_router.last_provider(), time.monotonic() - basla, "cevap")
        return metin

    def _yaz(self, saglayici, sure, durum, nedenler=()):
        self.son = None
        db = model_router._db()
        if db is None:
            return
        kimlik = f"{_simdi():%Y%m%dT%H%M%S.%f}|{self.motor}"
        with closing(db):
            db.execute(DDL)
            db.execute("INSERT OR IGNORE INTO ai_cagri VALUES (?, ?, ?, ?, ?, ?, ?, NULL, NULL, ?)",
                       [kimlik, self.saat(), self.motor, saglayici, LAST_MODEL.get(saglayici), round(sure, 1), durum,
                        json.dumps(list(nedenler), ensure_ascii=False)])
        self.son = kimlik if durum == "cevap" else None

    def sonuc(self, kabul: bool, nedenler=(), kaynak: str = SUZGEC) -> None:
        """Son cevabın akıbeti: işe yaradı mı, yaramadıysa kim neden geri çevirdi. Sonraki bildirim öncekinin yerine geçer."""
        db = model_router._db() if self.son else None
        if db is None:
            return
        with closing(db):
            db.execute("UPDATE ai_cagri SET sonuc = ?, kaynak = ?, nedenler = ? WHERE kimlik = ?",
                       ["kabul" if kabul else "ret", kaynak, json.dumps([str(n)[:300] for n in nedenler][:10], ensure_ascii=False), self.son])

    def dersler(self) -> list[str]:
        if self._dersler is None:
            db = model_router._db()
            if db is None:
                self._dersler = []
            else:
                with closing(db):
                    yeni = sik_hatalar(db, self.motor, self.saat())
                    self._dersler = yeni + [x for x in sik_hatalar(db, self.motor, gun=None, en_cok=2 * DERS_EN_COK) if x not in yeni][:DERS_EN_COK]
        return self._dersler

    def kopya(self) -> "Kopru":
        """Aynı anda çalışan işler için: son cevabın akıbeti (`son`) işler arasında karışmaz."""
        k = Kopru(self.motor, self.rota, self.saat, self.ayar)
        k.son_an, k._dersler = self.son_an, self.dersler()
        return k

    def denetci(self) -> "Kopru":
        """Aynı işin bağımsız denetçisi; çağrıları ayrı sayılır."""
        k = Kopru(DENETIM, self.rota, self.saat, self.ayar)
        k.son_an = self.son_an
        return k


def sik_hatalar(db, motor: str, simdi=None, en_az: int = DERS_EN_AZ, gun: int | None = DERS_GUN, en_cok: int = DERS_EN_COK) -> list[str]:
    """Süzgecin son günlerde (gun=None: bütün kayıtta) bu motorda en sık yakaladığı hata türleri."""
    db.execute(DDL)
    satir = db.execute("SELECT nedenler FROM ai_cagri WHERE motor = ? AND sonuc = 'ret' AND kaynak = ? AND ts >= ?",
                       [motor, SUZGEC, (simdi or _simdi()) - timedelta(days=gun) if gun else datetime.min.replace(year=1970)]).fetchall()
    sayac = Counter(t for (n,) in satir for t in {hata_turu(x) for x in json.loads(n or "[]")} if t)
    return [t for t, n in sorted(sayac.items(), key=lambda x: (-x[1], x[0])) if n >= en_az][:en_cok]


def es_zamanli(isler, yap, isci: int = 1):
    """`isler` üreticisinden iş alır, en çok `isci` tanesini aynı anda yapar, bitenleri (iş, sonuç, hata) olarak verir.

    Sıradaki iş ancak yer açılınca üreticiden istenir: süre ve adet sınırına, bitmiş yazılara o an bakılır. Üretici ve sonucu işleyen
    kod tek iş parçacığında çalışır; kuyruğu ve raporu yalnız o değiştirir."""
    def dene(i):
        try:
            return i, yap(i), None
        except Exception as h:  # hata çağırana verilir; öteki işler sürer
            return i, None, h
    if isci <= 1:
        yield from map(dene, isler)
        return
    isler = iter(isler)
    with ThreadPoolExecutor(max_workers=isci) as havuz:
        suren = set()
        while True:
            while len(suren) < isci and (yeni := next(isler, None)) is not None:
                suren.add(havuz.submit(dene, yeni))
            if not suren:
                return
            biten, suren = wait(suren, return_when=FIRST_COMPLETED)
            for b in biten:
                yield b.result()


def ac(motor: str, rota=None) -> Kopru:
    return rota if isinstance(rota, Kopru) else Kopru(motor, rota)


def bildir(rota, kabul: bool, nedenler=(), kaynak: str = SUZGEC) -> None:
    """Düz işlevle (köprüsüz) çalışan çağıran da aynı satırı kullanabilir."""
    if isinstance(rota, Kopru):
        rota.sonuc(kabul, nedenler, kaynak)


def ozet(db, simdi=None, gun: int = VERIM_GUN) -> dict:
    """Motor başına son günlerin çağrısı, kabul oranı, en sık hata ve sağlayıcı dağılımı."""
    db.execute(DDL)
    simdi = simdi or _simdi()
    out = {}
    for motor, cagri, cevapsiz, sure in db.execute(
            "SELECT motor, count(*), count(*) FILTER (durum = 'hata'), avg(sure_sn) FILTER (durum = 'cevap') FROM ai_cagri WHERE ts >= ? "
            "GROUP BY motor ORDER BY motor", [simdi - timedelta(days=gun)]).fetchall():
        kabul, ret = _verim(db, motor, simdi, gun)
        out[motor] = {"cagri": cagri, "cevapsiz": cevapsiz, "kabul": kabul, "ret": ret, "ortalama_sn": round(sure, 1) if sure else None,
                      "kabul_yuzde": round(100 * kabul / (kabul + ret)) if kabul + ret else None, "sik_hata": sik_hatalar(db, motor, simdi, 1),
                      "saglayici": dict(db.execute("SELECT coalesce(saglayici, 'yok'), count(*) FROM ai_cagri WHERE motor = ? AND ts >= ? "
                                                   "GROUP BY 1 ORDER BY 2 DESC, 1", [motor, simdi - timedelta(days=gun)]).fetchall())}
    return {"gun": gun, "motorlar": out}
