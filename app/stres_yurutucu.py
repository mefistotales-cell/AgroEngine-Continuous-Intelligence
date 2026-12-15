"""24 saatlik sunucu testi yürütücüsü (V7, 14 Aralık 2026). Yayın yok, hazineye yazmaz.

Mevcut motorların komutlarını (scripts/server/cycle.sh ile aynı çağrılar) sunucunun anlık yüküne göre eşzamanlı
çalıştırır ve ölçer. Kurallar:

- Test verisi ayrı veritabanındadır: <state>/stres/calisma/research.duckdb (başta sunucudaki hazine kopyasından).
  data dalına, sunucunun kendi hazinesine (<state>/research.duckdb) ve sunucu paketine yazılmaz.
- Görevler kilit adlarıyla ayrılır: aynı kilidi isteyen iki görev aynı anda çalışmaz (DuckDB tek yazar, sqlite
  kuyrukları, yapay zekâ kullanım sayacı). Ağır (Docling) görev aynı anda en çok bir tane.
- Yük, /proc ve cgroup ölçümüne göre ayarlanır: bellek baskısında yeni görev başlatılmaz, kritik baskıda en yeni
  hafif görev durdurulur ve yeniden sıraya alınır. Yapay yük üretilmez; boşta kapasite raporda olduğu gibi yazılır.
- Başarısız görev neden sınıfıyla kaydedilir, artan beklemeyle en çok deneme_max kez yeniden denenir, sonra o
  aşama boyunca askıya alınır (sonsuz deneme yok).
- Saatlik ve nihai raporlar <state>/stres/reports altına yazılır; GitHub'a stres-rapor iş akışı taşır.

Komutlar:
  python -m app.stres_yurutucu kos --config config/stres_testi.json --state /var/lib/agroengine
  python -m app.stres_yurutucu motor <ad> --out DIZIN [--db DB] [--state STATE]
  python -m app.stres_yurutucu rapor --config ... --state ...       (raporları yeniden üretir)
  python -m app.stres_yurutucu sinav --out DIZIN                     (sınav görevleri 41-60, eski çekme betiği)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "stres_testi.json"
PY = sys.executable

MOTORLAR = [
    "turkiye_kaynak", "dunya_kaynak", "cok_dilli", "bilimsel", "patent", "tarim_teknoloji", "hayvancilik",
    "yem_besleme", "uretim_maliyeti", "iklim", "toprak_sulama", "tarim_istatistik", "pdf_belge", "bilim_tablo",
    "grafik_veri", "ekonomik_hesap", "turkiye_uyarlama", "arge_proje", "ortak_ogrenme", "kalici_hafiza",
    "bilgi_dogrulama", "arsivleme", "gorev_yonetimi",
]

HATA_SINIFLARI = [
    ("429", re.compile(r"\b429\b|too many requests|rate.?limit", re.I)),
    ("robots", re.compile(r"robots", re.I)),
    ("bellek", re.compile(r"MemoryError|out of memory|oom", re.I)),
    ("zaman_asimi", re.compile(r"timed? ?out|zaman aşımı|TimeoutExpired", re.I)),
    ("ag", re.compile(r"ConnectionError|URLError|Name or service|getaddrinfo|ConnectTimeout|SSL|HTTP 5\d\d|\b50[234]\b", re.I)),
    ("erisim", re.compile(r"HTTP 40[13]|\b40[13]\b|Forbidden|Unauthorized", re.I)),
    ("veritabani", re.compile(r"duckdb|IOException|Could not set lock|database is locked", re.I)),
]


def simdi():
    return datetime.now(timezone.utc)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- ölçüm

def cpu_ornek(yol="/proc/stat"):
    """{"cpu": (toplam, boşta), "cpu0": ...}"""
    out = {}
    for satir in Path(yol).read_text().splitlines():
        if not satir.startswith("cpu"):
            continue
        p = satir.split()
        v = [int(x) for x in p[1:]]
        bos = v[3] + (v[4] if len(v) > 4 else 0)
        out[p[0]] = (sum(v[:8]), bos)
    return out


def cpu_yuzde(onceki, sonraki):
    out = {}
    for k, (t2, b2) in sonraki.items():
        t1, b1 = onceki.get(k, (t2, b2))
        dt = t2 - t1
        out[k] = round(100.0 * (dt - (b2 - b1)) / dt, 1) if dt > 0 else 0.0
    return out


def bellek(yol="/proc/meminfo"):
    m = {}
    for satir in Path(yol).read_text().splitlines():
        ad, _, deger = satir.partition(":")
        m[ad] = int(deger.split()[0]) // 1024  # MB
    toplam = m.get("MemTotal", 1)
    bos = m.get("MemAvailable", 0)
    swap = m.get("SwapTotal", 0) - m.get("SwapFree", 0)
    return {"toplam_mb": toplam, "bos_mb": bos, "kullanim_pct": round(100.0 * (toplam - bos) / toplam, 1),
            "swap_mb": swap, "swap_toplam_mb": m.get("SwapTotal", 0)}


def psi(yol="/proc/pressure/memory"):
    try:
        for satir in Path(yol).read_text().splitlines():
            if satir.startswith("some"):
                return float(dict(x.split("=") for x in satir.split()[1:])["avg10"])
    except (OSError, KeyError, ValueError):
        pass
    return None


def cgroup_bellek():
    """Kendi cgroup'umuzun kullanımı ve sınırı (MB); okunamazsa None."""
    try:
        yol = Path("/proc/self/cgroup").read_text().strip().split("::", 1)[1]
        d = Path("/sys/fs/cgroup") / yol.lstrip("/")
        cur = int((d / "memory.current").read_text()) // 2**20
        mx = (d / "memory.max").read_text().strip()
        return {"kullanim_mb": cur, "sinir_mb": None if mx == "max" else int(mx) // 2**20}
    except (OSError, IndexError, ValueError):
        return None


def disk_pct(yol):
    s = os.statvfs(yol)
    return round(100.0 * (1 - s.f_bavail / s.f_blocks), 1) if s.f_blocks else 0.0


def baski(olcum, esik):
    """0: serbest, 1: yeni ağır görev yok + hafif sınır düşer, 2: yeni görev yok, 3: kritik (en yeni görev durur)."""
    bos_pct = 100.0 * olcum["bos_mb"] / max(olcum["toplam_mb"], 1)
    if olcum["disk_pct"] > esik["disk_max_pct"]:
        return 2
    if bos_pct < esik["bellek_kritik_pct"]:
        return 3
    cg = olcum.get("cgroup") or {}
    if cg.get("sinir_mb") and cg["sinir_mb"] - cg["kullanim_mb"] < esik["cgroup_kritik_mb"]:
        return 3
    if olcum.get("swap_mb", 0) > esik["swap_max_mb"]:
        return 2
    if bos_pct < esik["bellek_bos_min_pct"] or (olcum.get("psi") or 0) > esik["psi_avg10_max"]:
        return 1
    if cg.get("sinir_mb") and cg["sinir_mb"] - cg["kullanim_mb"] < esik["cgroup_bos_min_mb"]:
        return 1
    return 0


def hata_sinifi(metin, cikis):
    for ad, desen in HATA_SINIFLARI:
        if desen.search(metin or ""):
            return ad
    return "zaman_asimi" if cikis == 124 else ("sinyal" if cikis is not None and cikis < 0 else "diger")


def hata_ozeti(metin, sinir=180):
    """Günlüğün son satırı, anahtar değeri silinmiş. Rapor bu satırı saklar; ham günlük GitHub'a gitmez."""
    from app.dis_kaynak_erisim import anahtar, gizle
    satirlar = [s.strip() for s in (metin or "").splitlines() if s.strip() and not s.startswith("===")]
    if not satirlar:
        return ""
    gizli = [anahtar(ad) for ad in ("OPENALEX_API_KEY", "OPENALEX_MAILTO")]
    t = " ".join(gizle(satirlar[-1], [g for g in gizli if g]).split())
    return t if len(t) <= sinir else t[: sinir - 1] + "…"


# ---------------------------------------------------------------- yapılandırma

def yer_tut(deger, y):
    if isinstance(deger, list):
        return [yer_tut(x, y) for x in deger]
    return deger.format(**y) if isinstance(deger, str) else deger


def asama(cfg, saat):
    for a in cfg["asamalar"]:
        if a["bas_saat"] <= saat < a["bit_saat"]:
            return a
    return cfg["asamalar"][-1]


def adaylar(gorevler, durum, kilitli, an, oncelik):
    """Zamanı gelmiş, kilidi boş, askıda olmayan görevler; aşama önceliği önce, sonra en çok geciken."""
    out = []
    for g in gorevler:
        d = durum[g["ad"]]
        if d["calisiyor"] or d["askida"] or d["sonraki"] > an:
            continue
        if set(g.get("kilitler", [])) & kilitli:
            continue
        if g.get("kosul_dosya") and not Path(g["kosul_dosya"]).exists():
            continue
        on = 0 if set(g["motorlar"]) & set(oncelik) else 1
        out.append((on, d["sonraki"], g["ad"]))
    out.sort()
    return [x[2] for x in out]


def kapasite_ayarla(sinir, b, cpu_bos, esz):
    if b >= 1:
        return max(esz["hafif_min"], sinir - 1)
    if cpu_bos > esz["cpu_bos_artir_pct"] and sinir < esz["hafif_max"]:
        return sinir + 1
    return sinir


# ---------------------------------------------------------------- yürütücü

class Yurutucu:
    def __init__(self, cfg, state):
        self.cfg, self.state = cfg, Path(state)
        self.s = self.state / "stres"
        self.cal, self.dur, self.rap, self.log = (self.s / "calisma", self.s / "durum", self.s / "reports", self.s / "log")
        for d in (self.cal, self.dur, self.rap / "HOURLY_REPORTS", self.log, self.s / "arsiv"):
            d.mkdir(parents=True, exist_ok=True)
        self.db = self.cal / "research.duckdb"
        self.y = {"PY": PY, "OUT": str(self.cal), "S": str(self.s), "STATE": str(self.state), "DUR": str(self.dur),
                  "DB": str(self.db), "APP": str(ROOT)}
        self.gorevler = []
        for g in cfg["gorevler"]:
            if not g.get("etkin", True):
                continue
            g = dict(g)
            if g.get("kosul_dosya"):
                g["kosul_dosya"] = yer_tut(g["kosul_dosya"], self.y)
            self.gorevler.append(g)
        self.durum = {g["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0, "hata_ard": 0} for g in self.gorevler}
        self.calisan = {}  # pid -> kayıt
        self.sinir = cfg["eszamanlilik"]["hafif_bas"]
        self.olaylar = []

    # -- oturum
    def oturum(self):
        yol = self.dur / "oturum.json"
        if yol.exists():
            return json.loads(yol.read_text())
        bas = simdi()
        o = {"baslangic": iso(bas), "bitis": iso(bas + timedelta(hours=self.cfg["sure_saat"])),
             "code_version": kod_surumu(), "publish_enabled": False}
        self.hazirla()
        yol.write_text(json.dumps(o, ensure_ascii=False, indent=1))
        return o

    def hazirla(self):
        """Test veritabanı ve kuyruk kopyaları (sunucunun kendi dosyalarına dokunulmaz)."""
        kaynak = self.state / "research.duckdb"
        if kaynak.exists() and not self.db.exists():
            shutil.copy2(kaynak, self.db)
        for ad in self.cfg.get("kopyalanacak_durum", []):
            k = self.state / ad
            if k.exists() and not (self.dur / ad).exists():
                shutil.copy2(k, self.dur / ad)
        Path(self.rap / "BASELINE.md").write_text(baslangic_raporu(self), encoding="utf-8")

    # -- görev başlat / bitir
    def baslat(self, g):
        komutlar = g["komutlar"] if "komutlar" in g else [g["komut"]]
        komutlar = [yer_tut(k, self.y) for k in komutlar]
        log = self.log / f"{g['ad']}.log"
        # Zincir: her adım çalışır (cycle.sh gibi); biri başarısızsa zincir başarısız sayılır.
        betik = ("f=0; " + " ; ".join(" ".join(_q(x) for x in k) + " || f=1" for k in komutlar) + " ; exit $f") if len(komutlar) > 1 else None
        argv = ["bash", "-c", betik] if betik else komutlar[0]
        argv = ["timeout", "-k", "30", str(g["zaman_asimi_sn"])] + argv
        env = dict(os.environ)
        env.update({k: yer_tut(v, self.y) for k, v in self.cfg.get("ortam", {}).items()})
        if g.get("tur") == "agir":
            env.update({k: yer_tut(v, self.y) for k, v in self.cfg.get("agir_ortam", {}).items()
                        if Path(yer_tut(v, self.y)).exists() or not v.startswith("{")})
        f = open(log, "ab")
        f.write(f"\n=== {iso(simdi())} {g['ad']}\n".encode())
        f.flush()
        p = subprocess.Popen(argv, cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        self.calisan[p.pid] = {"g": g, "p": p, "bas": time.time(), "log": log, "f": f, "konum": f.tell()}
        self.durum[g["ad"]]["calisiyor"] = True

    def bitir(self, pid, status, ru, neden=None):
        k = self.calisan.pop(pid)
        k["f"].close()
        g, d = k["g"], self.durum[k["g"]["ad"]]
        d["calisiyor"] = False
        cikis = os.waitstatus_to_exitcode(status)
        try:
            with open(k["log"], "rb") as f:
                f.seek(k["konum"])
                kuyruk = f.read()[-4000:].decode("utf-8", "replace")
        except OSError:
            kuyruk = ""
        ok = cikis == 0 and neden is None
        sinif = "" if ok else (neden or hata_sinifi(kuyruk, cikis))
        ozet = "" if ok else hata_ozeti(kuyruk)
        sure = round(time.time() - k["bas"], 1)
        an = time.time()
        if ok:
            d["hata_ard"] = 0
            d["sonraki"] = an + g["aralik_dk"] * 60
        elif neden == "bellek":
            d["sonraki"] = an + 300  # bellek baskısıyla durduruldu: hata sayılmaz, 5 dk sonra yeniden
        else:
            d["hata_ard"] += 1
            bekle = min(g["aralik_dk"] * 60, 300 * 2 ** (d["hata_ard"] - 1))
            if sinif == "429":
                bekle = max(bekle, 900)
            d["sonraki"] = an + bekle
            if d["hata_ard"] >= self.cfg["deneme_max"]:
                d["askida"] = True
                self.olay(f"{g['ad']} {d['hata_ard']} kez üst üste başarısız ({sinif}); bu aşama boyunca askıda")
        satir = {"bitis": iso(simdi()), "gorev": g["ad"], "motorlar": "|".join(g["motorlar"]), "tur": g.get("tur", "ag"),
                 "sure_sn": sure, "cikis": cikis, "durum": "ok" if ok else ("durduruldu" if neden else "hata"),
                 "hata_sinifi": sinif, "hata_ozeti": ozet, "tepe_rss_mb": round(ru.ru_maxrss / 1024, 1),
                 "cpu_sn": round(ru.ru_utime + ru.ru_stime, 1), "gundem_alani": gundem_etiketi(g)}
        csv_ekle(self.s / "gorevler.csv", satir)

    def topla(self):
        for pid in list(self.calisan):
            try:
                rpid, status, ru = os.wait4(pid, os.WNOHANG)
            except ChildProcessError:
                continue
            if rpid:
                self.calisan[pid]["p"].returncode = os.waitstatus_to_exitcode(status)
                self.bitir(pid, status, ru, self.calisan[pid].get("neden"))

    def durdur_en_yeni(self):
        hafif = [k for k in self.calisan.values() if k["g"].get("tur") != "agir"] or list(self.calisan.values())
        if not hafif:
            return
        k = max(hafif, key=lambda x: x["bas"])
        k["neden"] = "bellek"
        try:
            os.killpg(k["p"].pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        self.olay(f"bellek baskısı: {k['g']['ad']} durduruldu, 5 dk sonra yeniden denenecek")

    def olay(self, metin):
        self.olaylar.append({"zaman": iso(simdi()), "olay": metin})
        csv_ekle(self.s / "olaylar.csv", self.olaylar[-1])

    # -- ana döngü
    def kos(self):
        o = self.oturum()
        bas = datetime.strptime(o["baslangic"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        bit = datetime.strptime(o["bitis"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        esik, esz = self.cfg["esikler"], self.cfg["eszamanlilik"]
        dur_isareti = {"dur": False}
        signal.signal(signal.SIGTERM, lambda *_: dur_isareti.update(dur=True))
        dakika_cpu, son_dakika = cpu_ornek(), time.time()
        raporlanan = set(json.loads((self.dur / "raporlanan.json").read_text())) if (self.dur / "raporlanan.json").exists() else set()
        son_asama = None
        while not dur_isareti["dur"] and simdi() < bit:
            self.topla()
            saat = (simdi() - bas).total_seconds() / 3600
            a = asama(self.cfg, saat)
            if a["ad"] != son_asama:
                for d in self.durum.values():
                    d["askida"], d["hata_ard"] = False, 0
                self.olay(f"aşama: {a['ad']}")
                son_asama = a["ad"]
            yeni_cpu = cpu_ornek()
            olcum = {**bellek(), "disk_pct": disk_pct(str(self.state)), "psi": psi(), "cgroup": cgroup_bellek()}
            b = baski(olcum, esik)
            if b == 3:
                self.durdur_en_yeni()
            if time.time() - son_dakika >= 60:
                dk = cpu_yuzde(dakika_cpu, yeni_cpu)
                dakika_cpu, son_dakika = yeni_cpu, time.time()
                self.sinir = kapasite_ayarla(self.sinir, b, 100 - dk.get("cpu", 0), esz)
                metrik_yaz(self, dk, olcum, b, a["ad"])
            if b <= 1:
                kilitli = {x for k in self.calisan.values() for x in k["g"].get("kilitler", [])}
                agir = sum(k["g"].get("tur") == "agir" for k in self.calisan.values())
                for ad in adaylar(self.gorevler, self.durum, kilitli, time.time(), a.get("oncelik", [])):
                    g = next(x for x in self.gorevler if x["ad"] == ad)
                    if len(self.calisan) >= self.sinir:
                        break
                    if g.get("tur") == "agir" and (agir >= esz["agir_max"] or b >= 1):
                        continue
                    if set(g.get("kilitler", [])) & kilitli:
                        continue
                    if g.get("bas_saat", 0) > saat:
                        continue
                    self.baslat(g)
                    kilitli |= set(g.get("kilitler", []))
                    agir += g.get("tur") == "agir"
            tam = int(saat)
            for h in range(1, tam + 1):
                if h not in raporlanan:
                    saatlik_rapor(self, bas, h)
                    raporlanan.add(h)
                    (self.dur / "raporlanan.json").write_text(json.dumps(sorted(raporlanan)))
            canli_durum(self, o, saat, a["ad"], olcum, b)
            time.sleep(self.cfg["ornekleme_sn"])
        # bitiş: çalışanlara süre tanı, sonra durdur
        son = time.time() + 120
        while self.calisan and time.time() < son:
            self.topla()
            time.sleep(2)
        for k in list(self.calisan.values()):
            k["neden"] = "test_bitti"
            try:
                os.killpg(k["p"].pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        time.sleep(5)
        self.topla()
        self.saatleri_kapat(bas, raporlanan)
        nihai_rapor(self, o, erken=simdi() < bit)
        return 0

    def saatleri_kapat(self, bas, raporlanan):
        """Döngü tam saatte çıktığı için yazılmayan son saati de yazar (24 saatlik testte 24. saat kalmıştı)."""
        gecen = max(0.0, (simdi() - bas).total_seconds() / 3600)
        tam = int(self.cfg["sure_saat"])
        if self.cfg["sure_saat"] > tam:
            tam += 1
        son_saat = int(gecen) if gecen == int(gecen) and gecen > 0 else int(gecen) + 1
        for h in range(1, min(tam, son_saat) + 1):
            if h not in raporlanan:
                saatlik_rapor(self, bas, h)
                raporlanan.add(h)
        (self.dur / "raporlanan.json").write_text(json.dumps(sorted(raporlanan)))


def _q(x):
    return "'" + str(x).replace("'", "'\"'\"'") + "'"


def kod_surumu():
    for yol in (Path("/opt/agroengine/CODE_VERSION"), ROOT / "CODE_VERSION"):
        try:
            return yol.read_text().strip()
        except OSError:
            continue
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def csv_ekle(yol, satir):
    yeni = not Path(yol).exists()
    if not yeni:
        with open(yol, encoding="utf-8", newline="") as f:
            baslik = next(csv.reader(f), [])
        if baslik != list(satir):
            # Sütun listesi değişti (ör. gundem_alani eklendi): eski satırlar boş sütunla yeniden yazılır, kayıt kaybolmaz.
            eski = csv_oku(yol)
            alanlar = baslik + [k for k in satir if k not in baslik]
            with open(yol, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=alanlar, restval="")
                w.writeheader()
                w.writerows(eski)
            satir = {k: satir.get(k, "") for k in alanlar}
    with open(yol, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satir))
        if yeni:
            w.writeheader()
        w.writerow(satir)


def gundem_etiketi(g):
    """Görevin yapılandırmadaki gündem alanı; yoksa ya da listede değilse 'belirsiz' (asla boş ya da serbest metin)."""
    from app import arastirma_gundemi
    e = g.get("gundem_alani")
    return e if arastirma_gundemi.etiket_gecerli(e) else arastirma_gundemi.ETIKET_BELIRSIZ


def gundem_dagilimi(gor, kuyruk_say=None):
    """Gündem alanı dağılımı satırları. Ölçü 'gorev': görev çalışması (sayı ve süre); ölçü 'kuyruk': kuyruktan alınan
    görev (varsa). Her etiket daima yer alır; 'belirsiz' ayrı satırdır. Pay %, aynı ölçünün toplamı içindedir."""
    from app import arastirma_gundemi as ag
    hedef = ag.hedef_yuzdeleri()
    satirlar = []
    say = dict.fromkeys(ag.etiketler(), 0)
    sure = dict.fromkeys(ag.etiketler(), 0.0)
    for r in gor:
        e = r.get("gundem_alani") or ag.ETIKET_BELIRSIZ
        e = e if e in say else ag.ETIKET_BELIRSIZ
        say[e] += 1
        sure[e] += _f(r.get("sure_sn")) or 0
    olcular = [("gorev", say, sure)]
    if kuyruk_say is not None:
        olcular.append(("kuyruk", kuyruk_say, None))
    for olcu, sy_, sr in olcular:
        toplam = sum(sy_.values())
        for e in ag.etiketler():
            satirlar.append({"olcu": olcu, "alan": e, "sayi": sy_[e], "sure_sn": round(sr[e], 1) if sr else "",
                             "pay_yuzde": round(100 * sy_[e] / toplam, 1) if toplam else "",
                             "hedef_yuzde": hedef.get(e, "")})
    return satirlar


def gundem_metni(satirlar):
    """Saatlik rapor için okunur bölüm (Markdown)."""
    md = ["", "## Gündem alanı dağılımı", "",
          "Ölçü 'gorev': sunucu görev çalışmaları (görev adına bağlı etiket); 'kuyruk': araştırma kuyruğundan o saat alınan görevler. "
          "'belirsiz': alan belirlenemedi (ayrı sayılır); 'diger': konusu gündemde ağırlıksız olarak bildirilmiş.", "",
          "| Ölçü | Alan | Sayı | Süre (sn) | Pay % | Hedef % |", "|---|---|---|---|---|---|"]
    md += [f"| {r['olcu']} | {r['alan']} | {r['sayi']} | {r['sure_sn']} | {r['pay_yuzde']} | {r['hedef_yuzde']} |" for r in satirlar]
    if not any(r["olcu"] == "kuyruk" for r in satirlar):
        md += ["", "Kuyruk ölçüsü: kuyruk veritabanı okunamadı ya da bu saatte kayıt yok; ölçülemedi."]
    return md


def csv_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def metrik_yaz(y, cpu, olcum, b, asama_ad):
    cg = olcum.get("cgroup") or {}
    satir = {"zaman": iso(simdi()), "asama": asama_ad, "cpu_pct": cpu.get("cpu", 0),
             **{f"cpu{i}_pct": cpu.get(f"cpu{i}", "") for i in range(4)},
             "ram_pct": olcum["kullanim_pct"], "ram_bos_mb": olcum["bos_mb"], "swap_mb": olcum["swap_mb"],
             "disk_pct": olcum["disk_pct"], "psi_avg10": olcum.get("psi") if olcum.get("psi") is not None else "",
             "cgroup_mb": cg.get("kullanim_mb", ""), "yuk1": round(os.getloadavg()[0], 2),
             "calisan_gorev": len(y.calisan), "agir_gorev": sum(k["g"].get("tur") == "agir" for k in y.calisan.values()),
             "eszamanlilik_siniri": y.sinir, "baski": b,
             "bekleyen_gorev": sum(1 for d in y.durum.values() if not d["calisiyor"] and not d["askida"] and d["sonraki"] <= time.time())}
    csv_ekle(y.rap / "SERVER_METRICS.csv", satir)


def canli_durum(y, o, saat, asama_ad, olcum, b):
    veri = {"guncelleme": iso(simdi()), "baslangic": o["baslangic"], "bitis": o["bitis"], "gecen_saat": round(saat, 2),
            "asama": asama_ad, "code_version": o.get("code_version"), "calisan": sorted(k["g"]["ad"] for k in y.calisan.values()),
            "eszamanlilik_siniri": y.sinir, "baski": b, "ram_pct": olcum["kullanim_pct"], "swap_mb": olcum["swap_mb"],
            "disk_pct": olcum["disk_pct"], "askida": sorted(a for a, d in y.durum.items() if d["askida"]),
            "publish_enabled": False}
    tmp = y.rap / "LIVE_STATUS.json.tmp"
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=1))
    tmp.replace(y.rap / "LIVE_STATUS.json")


# ---------------------------------------------------------------- raporlar

def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def ozet_istatistik(degerler):
    v = sorted(x for x in (_f(d) for d in degerler) if x is not None)
    if not v:
        return {"ort": None, "min": None, "max": None, "p95": None, "n": 0}
    p95 = v[min(len(v) - 1, int(round(0.95 * (len(v) - 1))))]
    return {"ort": round(statistics.fmean(v), 1), "min": v[0], "max": v[-1], "p95": p95, "n": len(v)}


def pencere(satirlar, bas, bit, alan):
    return [r for r in satirlar if bas <= r.get(alan, "") < bit]


def tablo_sayimlari(db, kilit_bos=True):
    """Test veritabanındaki tabloların satır sayıları. Bir görev veritabanını tutuyorsa None (ölçülemedi)."""
    if not kilit_bos or not Path(db).exists():
        return None
    try:
        import duckdb
        with duckdb.connect(str(db), read_only=True) as c:
            return {t: c.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0] for (t,) in c.execute("SHOW TABLES").fetchall()}
    except Exception:  # noqa: BLE001 — kilitli ya da bozuk: ölçülemedi
        return None


YZ_SIRASI = ("deepseek", "groq", "openrouter")  # sunucu sırası (editör, 14 Aralık 2026)


def yz_saglayici_toplam(satirlar):
    """Sağlayıcı başına çağrı ve başarılı çağrı; sıradaki sağlayıcılar çağrısızsa 0 ile yazılır."""
    top = {ad: [0, 0] for ad in YZ_SIRASI}
    for r in satirlar or []:
        t = top.setdefault(r["saglayici"], [0, 0])
        t[0] += int(r["cagri"] or 0)
        t[1] += int(r["basarili"] or 0)
    return top


def deepseek_bakiye():
    """DeepSeek bakiyesi (USD), yalnız okuma; anahtar yoksa ya da okunamazsa None. Anahtar yazılmaz."""
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        return None
    try:
        from app import model_draft
        model_draft.DEEPSEEK_BALANCE.pop("usd", None)
        return model_draft.deepseek_balance(key)
    except Exception:  # noqa: BLE001
        return None


def yz_kullanim(bas, bit):
    yol = os.environ.get("MODEL_USAGE_DB")
    if not yol or not Path(yol).exists():
        return None
    try:
        import duckdb
        with duckdb.connect(yol, read_only=True) as c:
            return [dict(zip(("saglayici", "model", "cagri", "basarili"), r)) for r in c.execute(
                "SELECT provider, model, count(*), sum(CASE WHEN ok THEN 1 ELSE 0 END) FROM model_usage "
                "WHERE ts >= ? AND ts < ? GROUP BY 1, 2 ORDER BY 3 DESC", [bas.replace(tzinfo=None), bit.replace(tzinfo=None)]).fetchall()]
    except Exception:  # noqa: BLE001
        return None


def db_kilit_bos(y):
    return not any("db" in k["g"].get("kilitler", []) for k in y.calisan.values())


def baslangic_raporu(y):
    m = bellek()
    say = tablo_sayimlari(y.db)
    satir = [
        "# 24 saatlik sunucu testi: başlangıç", "",
        f"- Zaman (UTC): {iso(simdi())}",
        f"- Kod sürümü: {kod_surumu() or 'okunamadı'}",
        f"- Bellek: {m['toplam_mb']} MB, boş {m['bos_mb']} MB; takas {m['swap_mb']}/{m['swap_toplam_mb']} MB",
        f"- Disk doluluğu: %{disk_pct(str(y.state))}; işlemci sayısı: {os.cpu_count()}",
        f"- Görev sayısı: {len(y.gorevler)}; motor sayısı: {len({m for g in y.gorevler for m in g['motorlar']})}/23",
        f"- Test veritabanı: ayrı kopya ({'var' if y.db.exists() else 'yok'}), {round(y.db.stat().st_size / 1e6, 1) if y.db.exists() else 0} MB",
        f"- Yapay zekâ anahtarı tanımlı sağlayıcılar (yalnız ad): {', '.join(saglayici_adlari()) or 'yok'}",
        "- publish_enabled: false", "", "## Test veritabanı tablo satırları (başlangıç)", "",
    ]
    if say is None:
        satir.append("ölçülemedi")
    else:
        satir += ["| Tablo | Satır |", "|---|---|"] + [f"| {t} | {n} |" for t, n in sorted(say.items())]
        (y.dur / "baslangic_sayim.json").write_text(json.dumps(say))
    return "\n".join(satir) + "\n"


def saglayici_adlari():
    adlar = {"GROQ_API_KEY": "groq", "OPENROUTER_API_KEY": "openrouter", "DEEPSEEK_API_KEY": "deepseek", "GEMINI_API_KEY": "gemini"}
    return [ad for k, ad in adlar.items() if os.environ.get(k)]


def saatlik_rapor(y, bas, h):
    p_bas, p_bit = iso(bas + timedelta(hours=h - 1)), iso(bas + timedelta(hours=h))
    met = pencere(csv_oku(y.rap / "SERVER_METRICS.csv"), p_bas, p_bit, "zaman")
    gor = pencere(csv_oku(y.s / "gorevler.csv"), p_bas, p_bit, "bitis")
    ola = pencere(csv_oku(y.s / "olaylar.csv"), p_bas, p_bit, "zaman")
    cpu, ram = ozet_istatistik([r["cpu_pct"] for r in met]), ozet_istatistik([r["ram_pct"] for r in met])
    ok = [r for r in gor if r["durum"] == "ok"]
    hata = [r for r in gor if r["durum"] == "hata"]
    motor_ok = sorted({m for r in ok for m in r["motorlar"].split("|")})
    say = tablo_sayimlari(y.db, db_kilit_bos(y))
    onceki = json.loads((y.dur / "son_sayim.json").read_text()) if (y.dur / "son_sayim.json").exists() else (
        json.loads((y.dur / "baslangic_sayim.json").read_text()) if (y.dur / "baslangic_sayim.json").exists() else None)
    artis = None
    if say is not None:
        (y.dur / "son_sayim.json").write_text(json.dumps(say))
        if onceki is not None:
            artis = {t: n - onceki.get(t, 0) for t, n in say.items() if n != onceki.get(t, 0)}
        csv_ekle(y.rap / "KNOWLEDGE_GROWTH.csv", {"saat": h, "zaman": p_bit, "toplam_satir": sum(say.values()),
                                                  "artis": sum(artis.values()) if artis else 0, "tablo_sayisi": len(say)})
    yz = yz_kullanim(datetime.strptime(p_bas, "%Y-%m-%dT%H:%M:%SZ"), datetime.strptime(p_bit, "%Y-%m-%dT%H:%M:%SZ"))
    for r in yz or []:
        csv_ekle(y.rap / "AI_PROVIDER_REPORT.csv", {"saat": h, **r})
    for r in gor:
        csv_ekle(y.rap / "SOURCE_REPORT.csv", {"saat": h, "gorev": r["gorev"], "durum": r["durum"], "hata_sinifi": r["hata_sinifi"], "sure_sn": r["sure_sn"]})
    darbogaz = darbogaz_tespit(met, gor)
    if yz is None:
        yz_metin = "kullanım kaydı okunamadı (anahtar yoksa model adımları yedek yola düşer)"
    else:
        yz_metin = "sıra deepseek → groq → openrouter; " + ", ".join(
            "{} {} çağrı ({} başarılı)".format(ad, t[0], t[1]) for ad, t in yz_saglayici_toplam(yz).items())
        bakiye = deepseek_bakiye()
        yz_metin += "; DeepSeek bakiyesi: " + (f"{bakiye} USD" if bakiye is not None else "okunamadı")
        yz_metin += "; test biriminde DeepSeek günlük sınır ve 2 USD tabanı kaldırıldı (editör 16.03), otomatik yükleme yok"
    sonraki = asama(y.cfg, h)["ad"]
    kuyruk_say = None
    kdb = y.dur / "arastirma-kuyrugu.sqlite3"
    if kdb.exists():
        from app import arastirma_kuyrugu
        kuyruk_say = arastirma_kuyrugu.alan_dagilimi(kdb, p_bas, p_bit)
    gd = gundem_dagilimi(gor, kuyruk_say)
    for r in gd:
        csv_ekle(y.rap / "GUNDEM_ALANI.csv", {"saat": h, **r})
    md = [f"# Saat {h:02d} ({p_bas} – {p_bit} UTC)", "",
          f"1. **Kapasite:** CPU ort. %{cpu['ort']} (en çok %{cpu['max']}, p95 %{cpu['p95']}); RAM ort. %{ram['ort']} (en çok %{ram['max']}); ölçüm {cpu['n']} dakika.",
          f"2. **Çalışan motorlar ({len(motor_ok)}/23, en az bir görevi başarıyla bitiren):** {', '.join(motor_ok) or 'yok'}",
          f"3. **Tamamlanan görev:** {len(ok)} başarılı, {len(hata)} hatalı, {len(gor) - len(ok) - len(hata)} durdurulan.",
          f"4. **Yeni doğrulanmış bilgi:** ölçülmedi. Test veritabanı satır artışı (doğrulama durumu ayrı): {sum(artis.values()) if artis else ('ölçülemedi' if say is None else 0)}.",
          f"5. **Hata:** {len(hata)}; sınıflar: {sayim([r['hata_sinifi'] for r in hata]) or 'yok'}",
          f"6. **Başarısız kaynak/görev:** {', '.join(sorted({r['gorev'] for r in hata})) or 'yok'}",
          f"7. **Yapay zekâ:** {yz_metin}",
          f"8. **Bilgi hazinesi büyümesi (test veritabanı):** {json.dumps(artis, ensure_ascii=False) if artis else ('ölçülemedi (veritabanı görevde)' if say is None else 'değişim yok')}",
          f"9. **Öğrenme:** {ogrenme_ozet(gor)}",
          f"10. **Darboğaz:** {darbogaz}",
          f"11. **Sonraki saat:** aşama '{sonraki}'; askıdaki görevler: {', '.join(sorted(a for a, d in y.durum.items() if d['askida'])) or 'yok'}",
          ] + gundem_metni(gd) + ["", "## Olaylar", ""] + [f"- {o['zaman']} {o['olay']}" for o in ola] + ["", "## Görevler", "",
          "| Görev | Durum | Süre (sn) | Tepe RSS (MB) | Hata |", "|---|---|---|---|---|"] + [
          f"| {r['gorev']} | {r['durum']} | {r['sure_sn']} | {r['tepe_rss_mb']} | {r['hata_sinifi']} |" for r in gor]
    (y.rap / "HOURLY_REPORTS" / f"saat-{h:02d}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    motor_performansi(y)
    hata_raporu(y)


def sayim(liste):
    out = {}
    for x in liste:
        out[x] = out.get(x, 0) + 1
    return ", ".join(f"{k} {v}" for k, v in sorted(out.items(), key=lambda kv: -kv[1]))


def ogrenme_ozet(gor):
    ogr = [r for r in gor if "ortak_ogrenme" in r["motorlar"].split("|")]
    if not ogr:
        return "öğrenme motoru bu saatte görev bitirmedi"
    return f"öğrenme motoruna bağlı {len(ogr)} görev ({sum(r['durum'] == 'ok' for r in ogr)} başarılı); deneyim belleği kuyrukta (görev günlüğü)."


def darbogaz_tespit(met, gor):
    if not met:
        return "ölçüm yok"
    cpu = ozet_istatistik([r["cpu_pct"] for r in met])["ort"] or 0
    bas = sum(int(r["baski"]) >= 1 for r in met)
    bekl = ozet_istatistik([r["bekleyen_gorev"] for r in met])["ort"] or 0
    uzun = sorted(gor, key=lambda r: -(_f(r["sure_sn"]) or 0))[:3]
    parca = []
    if bas:
        parca.append(f"bellek baskısı {bas} dakika")
    if cpu < 50 and bekl < 1:
        parca.append("görevler ağ ya da kaynak hız sınırını bekliyor (iş kuyruğu boş, CPU boşta)")
    elif bekl >= 1:
        parca.append(f"ortalama {bekl} görev kilit/kapasite bekledi")
    if uzun:
        parca.append("en uzun görevler: " + ", ".join(f"{r['gorev']} {r['sure_sn']} sn" for r in uzun))
    return "; ".join(parca) or "belirgin darboğaz yok"


def motor_performansi(y):
    gor = csv_oku(y.s / "gorevler.csv")
    satirlar = []
    for m in MOTORLAR:
        r = [x for x in gor if m in x["motorlar"].split("|")]
        ok = [x for x in r if x["durum"] == "ok"]
        satirlar.append({"motor": m, "gorev": len(r), "basarili": len(ok), "hatali": sum(x["durum"] == "hata" for x in r),
                         "ort_sure_sn": ozet_istatistik([x["sure_sn"] for x in ok])["ort"] or "",
                         "tepe_rss_mb": ozet_istatistik([x["tepe_rss_mb"] for x in r])["max"] or "",
                         "cpu_sn": round(sum(_f(x["cpu_sn"]) or 0 for x in r), 1),
                         "durum": "gercek_gorev" if ok else ("baslatildi_basarisiz" if r else "gorev_yok")})
    yol = y.rap / "MOTOR_PERFORMANCE.csv"
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)
    return satirlar


def hata_raporu(y):
    gor = [r for r in csv_oku(y.s / "gorevler.csv") if r["durum"] != "ok"]
    md = ["# Hata raporu", "", f"Toplam başarısız/durdurulan görev: {len(gor)}", "", "## Sınıfa göre", "",
          sayim([r["hata_sinifi"] for r in gor]) or "yok", "", "## Göreve göre", "",
          sayim([r["gorev"] for r in gor]) or "yok", "", "## Hata özeti", ""]
    ozetler = [r for r in gor if r["durum"] == "hata" and r.get("hata_ozeti")]
    md += [f"- {r['gorev']} ({r['hata_sinifi']}): {r['hata_ozeti']}" for r in ozetler] or ["yok"]
    md += ["", "## Olaylar", ""]
    md += [f"- {o['zaman']} {o['olay']}" for o in csv_oku(y.s / "olaylar.csv")]
    (y.rap / "ERROR_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")


ALAN_RAPORLARI = {
    "SCIENCE_REPORT.md": ("Bilimsel araştırma", ["bilimsel", "bilim_tablo", "pdf_belge"]),
    "PATENT_REPORT.md": ("Patent", ["patent"]),
    "LIVESTOCK_REPORT.md": ("Hayvancılık ve yem", ["hayvancilik", "yem_besleme"]),
    "COST_REPORT.md": ("Üretim maliyeti ve ekonomik hesap (iç analiz; sitede gösterilmez)", ["uretim_maliyeti", "ekonomik_hesap"]),
    "TECHNOLOGY_REPORT.md": ("Tarım teknolojisi ve Ar-Ge", ["tarim_teknoloji", "arge_proje"]),
    "LEARNING_REPORT.md": ("Öğrenme ve kalıcı hafıza", ["ortak_ogrenme", "kalici_hafiza"]),
}


def alan_raporlari(y):
    gor = csv_oku(y.s / "gorevler.csv")
    for dosya, (baslik, motorlar) in ALAN_RAPORLARI.items():
        r = [x for x in gor if set(x["motorlar"].split("|")) & set(motorlar)]
        md = [f"# {baslik}", "", f"Görev: {len(r)}; başarılı {sum(x['durum'] == 'ok' for x in r)}; hatalı {sum(x['durum'] == 'hata' for x in r)}.", "",
              "| Görev | Çalışma | Başarılı | Ort. süre (sn) |", "|---|---|---|---|"]
        for ad in sorted({x["gorev"] for x in r}):
            xs = [x for x in r if x["gorev"] == ad]
            md.append(f"| {ad} | {len(xs)} | {sum(x['durum'] == 'ok' for x in xs)} | {ozet_istatistik([x['sure_sn'] for x in xs])['ort']} |")
        md += ["", "## Çıktı dosyaları (sunucuda, test çalışma klasörü)", ""]
        for g in y.gorevler:
            if set(g["motorlar"]) & set(motorlar):
                for c in g.get("ciktilar", []):
                    p = Path(yer_tut(c, y.y))
                    md.append(f"- {g['ad']}: {p.name} — {cikti_ozeti(p)}")
        md += ["", "Not: Bu sayılar görev çıktılarından otomatik okunur. Bulgular doğrulanmamıştır; kalıcı hazineye yazılmadı."]
        (y.rap / dosya).write_text("\n".join(md) + "\n", encoding="utf-8")


def cikti_ozeti(p):
    if not p.exists():
        return "yok"
    if p.suffix == ".json":
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return f"{p.stat().st_size} bayt (okunamadı)"
        if isinstance(d, dict):
            parca = []
            for k, v in list(d.items())[:8]:
                if isinstance(v, list):
                    ek = ""
                    if k == "errors" and v:
                        ek = " (" + hata_ozeti(v[0][-1] if isinstance(v[0], (list, tuple)) and v[0] else v[0], 120) + ")"
                    parca.append(f"{k}: {len(v)}{ek}")
                elif isinstance(v, dict):
                    parca.append(f"{k}: {len(v)}")
                elif isinstance(v, (int, float, str)) and len(str(v)) < 80:
                    parca.append(f"{k}: {v}")
            return ", ".join(parca)
        if isinstance(d, list):
            return f"{len(d)} kayıt"
    return f"{p.stat().st_size} bayt"


def nihai_rapor(y, o, erken=False):
    met = csv_oku(y.rap / "SERVER_METRICS.csv")
    gor = csv_oku(y.s / "gorevler.csv")
    alan_raporlari(y)
    mp = motor_performansi(y)
    hata_raporu(y)
    ok = [r for r in gor if r["durum"] == "ok"]
    sure_saat = max(1e-9, (datetime.strptime(o["bitis"], "%Y-%m-%dT%H:%M:%SZ") - datetime.strptime(o["baslangic"], "%Y-%m-%dT%H:%M:%SZ")).total_seconds() / 3600)
    st = {k: ozet_istatistik([r[k] for r in met]) for k in ("cpu_pct", "ram_pct", "swap_mb", "disk_pct", "calisan_gorev")}
    say_bas = json.loads((y.dur / "baslangic_sayim.json").read_text()) if (y.dur / "baslangic_sayim.json").exists() else None
    say_son = tablo_sayimlari(y.db)
    buyume = (sum(say_son.values()) - sum(say_bas.values())) if (say_son and say_bas) else None
    yz = yz_kullanim(datetime.strptime(o["baslangic"], "%Y-%m-%dT%H:%M:%SZ"), datetime.strptime(o["bitis"], "%Y-%m-%dT%H:%M:%SZ"))
    gercek = [m for m in mp if m["durum"] == "gercek_gorev"]
    sinav = (y.rap / "EXAM_100.md").exists()
    md = ["# 24 saatlik sunucu testi: nihai rapor", "",
          f"- Pencere (UTC): {o['baslangic']} – {o['bitis']}; kod {o.get('code_version')}" + (f"; test erken durduruldu ({iso(simdi())})" if erken else ""),
          f"- Toplam görev: {len(gor)}; başarılı {len(ok)}; hata oranı %{round(100 * (len(gor) - len(ok)) / len(gor), 1) if gor else 0}",
          f"- Saat başına başarılı görev: {round(len(ok) / sure_saat, 1)}; çekirdek başına: {round(len(ok) / sure_saat / (os.cpu_count() or 4), 2)}",
          f"- Ortalama görev süresi: {ozet_istatistik([r['sure_sn'] for r in ok])['ort']} sn",
          f"- CPU: ort %{st['cpu_pct']['ort']}, en çok %{st['cpu_pct']['max']}, en az %{st['cpu_pct']['min']}, p95 %{st['cpu_pct']['p95']}",
          f"- RAM: ort %{st['ram_pct']['ort']}, en çok %{st['ram_pct']['max']}, p95 %{st['ram_pct']['p95']}; takas en çok {st['swap_mb']['max']} MB; disk en çok %{st['disk_pct']['max']}",
          f"- Eşzamanlı görev: ort {st['calisan_gorev']['ort']}, en çok {st['calisan_gorev']['max']}",
          f"- Gerçek görev bitiren motor: {len(gercek)}/23; görev almayan: {', '.join(m['motor'] for m in mp if m['durum'] == 'gorev_yok') or 'yok'}",
          f"- Test veritabanı büyümesi (satır): {buyume if buyume is not None else 'ölçülemedi'}; doğrulanmış bilimsel bilgi: ölçülmedi (doğrulama editör işidir)",
          f"- Yapay zekâ çağrıları: {json.dumps(yz, ensure_ascii=False) if yz else 'kayıt yok ya da okunamadı'}",
          "- Gerçek API maliyeti: DeepSeek bakiyesi bu raporda okunmaz; çağrı sayısı yukarıda (günlük 60 sınırı ve 2 USD tabanı değişmedi).",
          f"- Bellek nedeniyle durdurulan görev: {sum(r['durum'] == 'durduruldu' for r in gor)}; veri kaybı: test veritabanı {'var' if y.db.exists() else 'yok'}, saatlik arşiv kopyaları s/arsiv",
          f"- 100 görev sınavı: {'EXAM_100.md' if sinav else 'koşulmadı'}",
          "", "## Motorlar", "", "| Motor | Görev | Başarılı | Durum |", "|---|---|---|---|"] + [
          f"| {m['motor']} | {m['gorev']} | {m['basarili']} | {m['durum']} |" for m in mp] + [
          "", "Bu rapor ölçümden otomatik üretilir. Başarısız ve ölçülemeyen hiçbir şey başarılı sayılmadı."]
    kdb = y.dur / "arastirma-kuyrugu.sqlite3"
    kuyruk_say = None
    if kdb.exists():
        from app import arastirma_kuyrugu
        kuyruk_say = arastirma_kuyrugu.alan_dagilimi(kdb, o["baslangic"], o["bitis"])
    md += gundem_metni(gundem_dagilimi(gor, kuyruk_say))
    (y.rap / "FINAL_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    plan = ["# Geliştirme planı (ölçümden)", ""]
    for m in mp:
        if m["durum"] != "gercek_gorev":
            plan.append(f"- {m['motor']}: {'görev almadı; çalıştırıcıya bağlanmalı' if m['durum'] == 'gorev_yok' else 'görev aldı ama başarılı bitiremedi; ERROR_REPORT.md'}")
    if (st["cpu_pct"]["ort"] or 0) < 60:
        plan.append(f"- CPU ortalaması %{st['cpu_pct']['ort']}: iş ağ/hız sınırı ağırlıklı; CPU'yu dolduracak yerel iş (ayrıştırma, hesap) kuyruğu büyütülmeli.")
    (y.rap / "IMPROVEMENT_PLAN.md").write_text("\n".join(plan) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- motor sarmalayıcıları (7 bağlı olmayan motor)

def _yaz(out, ad, veri):
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / ad).write_text(json.dumps(veri, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return veri


def motor_hayvancilik(out, db=None, state=None):
    from app import hayvancilik
    kayitlar = hayvancilik.yukle()
    r = {"kayit": len(kayitlar), "rapor": hayvancilik.raporlar(kayitlar), "publish_enabled": False}
    if db and Path(db).exists():
        from app import hayvancilik_hazine
        r["hazine"] = hayvancilik_hazine.persist(db)
    return _yaz(out, "hayvancilik.json", r)


def motor_yem(out, db=None, state=None):
    from app import yem_eksik
    Path(out).mkdir(parents=True, exist_ok=True)
    usda_rows, usda_ref = yem_eksik.usda_kiyas(csv_yol=Path(out) / "yem_usda_kiyas.csv", md_yol=Path(out) / "yem_usda_kiyas.md")
    usda = {k: v for k, v in yem_eksik.ozet(usda_rows, usda_ref, yem_eksik.ESLESME_USDA).items() if k != "sinif"}
    dis, durum = yem_eksik.dis_tablolar(None)
    if not dis:
        return _yaz(out, "yem.json", {"usda_kiyas": usda, "usda_satir": len(usda_rows), "lisans": "CC0 1.0 (USDA FDC)",
                                      "dis_tablo": durum, "not": "INRAE/Feedipedia dış tablosu yok; o kıyas yapılmadı"})
    rows = yem_eksik.eksikler(dis)
    md = yem_eksik.rapor(rows, dis, durum)
    yem_eksik.yaz(rows, md, csv_yol=Path(out) / "yem_eksik.csv", md_yol=Path(out) / "yem_eksik.md")
    oz = {k: v for k, v in yem_eksik.ozet(rows, dis).items() if k != "sinif"}
    return _yaz(out, "yem.json", {"usda_kiyas": usda, "durum": durum.get("durum") if isinstance(durum, dict) else durum, "ozet": oz, "satir": len(rows)})


def motor_iklim(out, db=None, state=None):
    """SPI/SPEI kuraklık arşivini depodaki CHIRPS ve AgERA5 il serilerinden yeniden üretir ve depodakiyle karşılaştırır
    (yeniden üretilebilirlik denetimi; ağ yok)."""
    from app import iklim_gostergeler
    hedef = Path(out) / "iklim" / "kuraklik_spi_spei_il_aylik.csv.gz"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    depo = ROOT / "datasets" / "iklim" / "kuraklik_spi_spei_il_aylik_manifest.json"
    depo_sha = json.loads(depo.read_text()).get("sha256") if depo.exists() else None
    m = iklim_gostergeler.kuraklik_arsivi(str(hedef), onceki=depo_sha)
    return _yaz(out, "iklim.json", {"iller": m.get("iller"), "donem": m.get("donem"), "sha256": m.get("sha256"),
                                     "depodaki_sha256": depo_sha, "dosya_sha_ayni": bool(depo_sha) and m.get("sha256") == depo_sha})


def motor_toprak_sulama(out, db=None, state=None):
    from app import su_toprak
    return _yaz(out, "toprak_sulama.json", su_toprak.denetle())


def motor_grafik(out, db=None, state=None, en_cok=5):
    """Sunucunun indirdiği PDF'lerde vektörel grafik okuma; işlenen dosyalar kaydedilir, tekrar işlenmez."""
    from app import sekil_verisi
    kayit_yol = Path(out) / "grafik_islenen.json"
    islenen = json.loads(kayit_yol.read_text()) if kayit_yol.exists() else {}
    kok = Path(state or "/var/lib/agroengine")
    adaylar_ = []
    for i, p in enumerate(kok.rglob("*.pdf")):
        if i > 5000:
            break
        if str(p) not in islenen:
            adaylar_.append(p)
    sonuc = []
    for p in adaylar_[:en_cok]:
        try:
            s = sekil_verisi.pdf_sekilleri(str(p))
            islenen[str(p)] = len(s)
            sonuc.append({"dosya": p.name, "sekil": len(s)})
        except Exception as e:  # noqa: BLE001 — bozuk PDF kayda geçer
            islenen[str(p)] = f"hata: {type(e).__name__}"
            sonuc.append({"dosya": p.name, "hata": type(e).__name__})
    kayit_yol.parent.mkdir(parents=True, exist_ok=True)
    kayit_yol.write_text(json.dumps(islenen, ensure_ascii=False))
    return _yaz(out, "grafik.json", {"islenen": sonuc, "toplam_islenen": len(islenen),
                                      "durum": "girdi_yok" if not adaylar_ and not islenen else "ok"})


def motor_ekonomi(out, db=None, state=None):
    from app import feasibility
    varsayim = json.loads((ROOT / "config" / "scenario_assumptions.json").read_text(encoding="utf-8"))
    if not db or not Path(db).exists():
        return _yaz(out, "ekonomi.json", {"durum": "hazine yok"})
    r = feasibility.run(varsayim, str(db))
    return _yaz(out, "ekonomi.json", {"durum": "ok", "sonuc": r})


SARMALAYICILAR = {
    "hayvancilik": motor_hayvancilik, "yem": motor_yem, "iklim": motor_iklim,
    "toprak_sulama": motor_toprak_sulama, "grafik": motor_grafik, "ekonomi": motor_ekonomi,
}


# ---------------------------------------------------------------- sınav

def sinav(out, butce_sn=5400, paralel=2):
    """100 görev sınavının otomatik koşulabilen bölümü (41-60): eski çekme betiği, çıktı test klasörüne.
    Diğer 80 görevin eski değerlendirmesi kanıt incelemesiyle yapılmıştı; otomatik koşucusu yok, 'ölçülemedi' yazılır."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("global_cozumler20", ROOT / "scripts" / "global_cozumler20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.GOREV, m.CIKTI = ROOT / "config" / "agroengine_benchmark100.json", Path(out)
    m.main(["tara", "--paralel", str(paralel), "--butce-sn", str(butce_sn)])
    return sinav_raporu(out)


def _gorev_olcusu(r):
    ad = r.get("adaylar") or []
    return {"ham": r.get("ham_sonuc"), "tekil": r.get("tekil_aday"), "ilgili": sum(x.get("karar") == "ilgili" for x in ad),
            "bulgu": sum(c.get("sinif") == "bulgu" for x in ad for c in x.get("cumleler") or []),
            "tam_metin": sum(x.get("durum") == "okundu" for x in r.get("tam_metin") or []), "hata": r.get("hata")}


def sinav_raporu(out, rapor_yol=None):
    eski_dir = ROOT / "reports" / "agroengine-benchmark-100" / "ham"
    eski_durum = {}
    try:
        for g in json.loads((ROOT / "reports" / "agroengine-benchmark-100" / "GOREV_SONUCLARI.json").read_text(encoding="utf-8"))["gorevler"]:
            eski_durum[int(g.get("no", g.get("gorev", 0)))] = g.get("durum")
    except (OSError, ValueError, KeyError, TypeError):
        pass
    satir = ["# 100 görev sınavı (24 saatlik test, 22–24. saat)", "",
             "Eski sınav: 52/100 (48 tamamlandı, 44 kısmi, 4 başarısız, 4 ölçülemedi). Eski puan on alanda kanıt incelemesiyle verilmişti.",
             "Bu testte otomatik koşabilen bölüm görev 41–60'tır (aynı betik, aynı görev yapılandırması). Diğer 80 görevin otomatik",
             "koşucusu yok: 'ölçülemedi' sayılır, başarılı sayılmaz. Eski yöntemle 100 üzerinden puan, aşağıdaki ölçümlerin",
             "kanıt incelemesinden sonra verilir; bu dosya puan uydurmaz.", "",
             "## Görev 41–60: eski ve yeni ölçüm", "",
             "| No | Eski durum | Eski ilgili | Yeni ilgili | Eski bulgu | Yeni bulgu | Eski tam metin | Yeni tam metin | Yeni hata |",
             "|---|---|---|---|---|---|---|---|---|"]
    top = {"eski": {"ilgili": 0, "bulgu": 0, "tam_metin": 0}, "yeni": {"ilgili": 0, "bulgu": 0, "tam_metin": 0}}
    yeni_say = 0
    for e in sorted(eski_dir.glob("*.json")) if eski_dir.exists() else []:
        no = int(e.name.split("-")[0])
        eo = _gorev_olcusu(json.loads(e.read_text(encoding="utf-8")))
        yp = Path(out) / "ham" / e.name
        yo = _gorev_olcusu(json.loads(yp.read_text(encoding="utf-8"))) if yp.exists() else None
        yeni_say += yo is not None
        for k in top["eski"]:
            top["eski"][k] += eo[k] or 0
            if yo:
                top["yeni"][k] += yo[k] or 0
        satir.append(f"| {no} | {eski_durum.get(no, '—')} | {eo['ilgili']} | {yo['ilgili'] if yo else 'ölçülemedi'} | {eo['bulgu']} | "
                     f"{yo['bulgu'] if yo else 'ölçülemedi'} | {eo['tam_metin']} | {yo['tam_metin'] if yo else 'ölçülemedi'} | {(yo or {}).get('hata') or ''} |")
    satir += ["", f"Toplam (eski / yeni): ilgili {top['eski']['ilgili']} / {top['yeni']['ilgili']}, bulgu {top['eski']['bulgu']} / {top['yeni']['bulgu']}, "
              f"tam metin {top['eski']['tam_metin']} / {top['yeni']['tam_metin']}. Yeni ölçülen görev: {yeni_say}/20.",
              "", "## Diğer 80 görev", "", "Ölçülemedi (otomatik koşucu yok). Başarılı sayılmadı.",
              "", "## Puan", "", "Eski yöntemle puan: kanıt incelemesi bekliyor. Hedef 80/100. Başarısız ya da ölçülemeyen görev başarılı sayılmaz."]
    if rapor_yol:
        Path(rapor_yol).write_text("\n".join(satir) + "\n", encoding="utf-8")
    return "\n".join(satir) + "\n"


# ---------------------------------------------------------------- giriş

def yukle(yol=CONFIG):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    alt = p.add_subparsers(dest="komut", required=True)
    k = alt.add_parser("kos")
    k.add_argument("--config", default=str(CONFIG))
    k.add_argument("--state", default="/var/lib/agroengine")
    r = alt.add_parser("rapor")
    r.add_argument("--config", default=str(CONFIG))
    r.add_argument("--state", default="/var/lib/agroengine")
    m = alt.add_parser("motor")
    m.add_argument("ad", choices=sorted(SARMALAYICILAR))
    m.add_argument("--out", required=True)
    m.add_argument("--db")
    m.add_argument("--state")
    s = alt.add_parser("sinav")
    s.add_argument("--out", required=True)
    s.add_argument("--rapor")
    s.add_argument("--butce-sn", type=float, default=5400)
    s.add_argument("--paralel", type=int, default=2)
    a = p.parse_args(argv)
    if a.komut == "kos":
        return Yurutucu(yukle(a.config), a.state).kos()
    if a.komut == "rapor":
        y = Yurutucu(yukle(a.config), a.state)
        o = json.loads((y.dur / "oturum.json").read_text())
        bas = datetime.strptime(o["baslangic"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        saat = int((min(simdi(), bas + timedelta(hours=y.cfg["sure_saat"])) - bas).total_seconds() // 3600)
        for h in range(1, saat + 1):
            saatlik_rapor(y, bas, h)
        alan_raporlari(y)
        return 0
    if a.komut == "motor":
        r = SARMALAYICILAR[a.ad](a.out, a.db, a.state)
        print(json.dumps({"motor": a.ad, "anahtarlar": sorted(r) if isinstance(r, dict) else None}, ensure_ascii=False))
        return 0
    if a.komut == "sinav":
        metin = sinav(a.out, a.butce_sn, a.paralel)
        if a.rapor:
            Path(a.rapor).write_text(metin, encoding="utf-8")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
