"""24 saatlik sunucu testi yürütücüsü (V7, 14 Aralık 2026). Yayın yok, hazineye yazmaz.

Mevcut motorların komutlarını (scripts/server/cycle.sh ile aynı çağrılar) sunucunun anlık yüküne göre eşzamanlı
çalıştırır ve ölçer. Kurallar:

- Test verisi ayrı veritabanındadır: <state>/stres/calisma/research.duckdb (başta sunucudaki hazine kopyasından).
  data dalına, sunucunun kendi hazinesine (<state>/research.duckdb) ve sunucu paketine yazılmaz.
- Görevler kilit adlarıyla ayrılır: aynı kilidi isteyen iki görev aynı anda çalışmaz (DuckDB tek yazar, sqlite
  kuyrukları, yapay zekâ kullanım sayacı). Docling kilidi `agir_max` kadar ağır görev taşır; dolu kilit beklemeye yazılır.
- Yük, /proc ve cgroup ölçümüne göre ayarlanır: bellek baskısında yeni görev başlatılmaz, kritik baskıda en yeni
  hafif görev durdurulur ve yeniden sıraya alınır. Yapay yük üretilmez; boşta kapasite raporda olduğu gibi yazılır.
- Başarısız görev neden sınıfıyla kaydedilir, artan beklemeyle en çok deneme_max kez yeniden denenir, sonra o
  aşama boyunca askıya alınır (sonsuz deneme yok).
- Saatlik ve nihai raporlar, görev ve olay günlükleri <state>/stres/reports altına yazılır; GitHub'a stres-rapor
  iş akışı bu klasörü taşır. Yeni koşu eski rapor dosyalarını siler ve her dosyayı koşu başlangıcıyla damgalar.

Komutlar:
  python -m app.stres_yurutucu kos --config config/stres_testi.json --state /var/lib/agroengine
  python -m app.stres_yurutucu motor <ad> --out DIZIN [--db DB] [--state STATE]
  python -m app.stres_yurutucu rapor --config ... --state ...       (raporları yeniden üretir)
  python -m app.stres_yurutucu sinav --out DIZIN                     (sınav görevleri 41-60, eski çekme betiği)
"""
from __future__ import annotations
from app.consistency import open_archive_db

import argparse
import csv
import hashlib
import json
import os
import random
import re
import shutil
import signal
import statistics
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import stres_olcu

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


_ATLA_SATIR = re.compile(r"^(skip\b|DERIN_ARASTIRMA atland|V7_DOGRULAMA atland|PATENT_KANALLARI atland)", re.I)
_POZITIF_ANAHTAR = ("yeni", "islenen", "processed", "eklenen", "olculen", "yeni_belge")


def _json_yukle(metin):
    s = (metin or "").strip()
    if not s or s[0] not in "{[":
        return None
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return None


def _json_yorum(d, durum):
    """Çıktı sözlüğünden atlandı / gerçek çıktı. `durum` yerinde güncellenir."""
    if isinstance(d, list):
        if d:
            durum["pozitif"] = True
            durum["sayi"] = len(d)
        else:
            durum["atlandi"] = True
            if durum["sayi"] is None:
                durum["sayi"] = 0
        return
    if not isinstance(d, dict):
        return
    for k in ("dogrulanan", "dogrulama"):
        v = d.get(k)
        if isinstance(v, int) and v >= 0:
            durum["dogrulama"] = v
    if d.get("devam") is True:
        durum["devam"] = True
    sinif = d.get("hata_sinifi")
    if isinstance(sinif, str) and sinif.strip() and sinif.strip() not in ("yok", "olculemedi"):
        durum["sinif"] = sinif.strip()
    if "atlandi" in d or d.get("durum") in ("girdi_yok", "atlandi") or d.get("calisti") is False:
        durum["atlandi"] = True
        if durum["sayi"] is None:
            durum["sayi"] = 0
    if d.get("selected") == 0 and d.get("processed") == 0:
        durum["atlandi"] = True
        durum["sayi"] = 0
    for k in _POZITIF_ANAHTAR:
        v = d.get(k)
        if isinstance(v, int) and v > 0:
            durum["pozitif"] = True
            durum["sayi"] = v
    if isinstance(d.get("talep_artti"), int) and d["talep_artti"] > 0:
        durum["pozitif"] = True
        durum["sayi"] = d["talep_artti"]
    if isinstance(d.get("yeni_kosu"), int) and d["yeni_kosu"] > 0:
        durum["pozitif"] = True
        durum["sayi"] = d["yeni_kosu"]
    if "yeni" in d and "talep_artti" in d and not durum["pozitif"]:
        durum["atlandi"] = True
        durum["sayi"] = 0
    alt = [v for v in d.values() if isinstance(v, dict) and "durum" in v]
    if alt and all(v.get("durum") == "atlandi" for v in alt) and not any(
            isinstance(v.get("kayit"), int) and v["kayit"] > 0 for v in alt):
        durum["atlandi"] = True
        if not durum["pozitif"] and durum["sayi"] is None:
            durum["sayi"] = 0
    elif alt:
        kayit = sum(v["kayit"] for v in alt if isinstance(v.get("kayit"), int) and v["kayit"] > 0)
        if kayit:
            durum["pozitif"] = True
            durum["sayi"] = kayit
    cal = d.get("calisma")
    if isinstance(cal, dict):
        for k in ("islenen", "olculen", "yeni_belge"):
            v = cal.get(k)
            if isinstance(v, int) and v > 0:
                durum["pozitif"] = True
                durum["sayi"] = v
        if not durum["pozitif"] and cal.get("secilen") == 0 and cal.get("islenen", 0) == 0 and cal.get("olculen", 0) == 0:
            durum["atlandi"] = True
            durum["sayi"] = 0


def _coz(kuyruk):
    """Görev çıktısının çözümü. sayi/dogrulama None ise ölçülemedi."""
    metin = kuyruk or ""
    durum = {"atlandi": False, "pozitif": False, "sayi": None, "dogrulama": None, "devam": False, "sinif": ""}
    butun = _json_yukle(metin)
    if butun is not None:
        _json_yorum(butun, durum)
    else:
        for satir in metin.splitlines():
            s = satir.strip()
            if not s:
                continue
            if _ATLA_SATIR.search(s):
                durum["atlandi"] = True
                if durum["sayi"] is None:
                    durum["sayi"] = 0
            i = min((n for n in (s.find("{"), s.find("[")) if n >= 0), default=-1)
            parca = _json_yukle(s[i:]) if i >= 0 else None
            if parca is not None:
                _json_yorum(parca, durum)
    return durum


def _override_sayi(durum):
    if durum["atlandi"] and not durum["pozitif"]:
        return "atlandi", 0 if durum["sayi"] is None else durum["sayi"]
    # Sınıflı hata, ölçülen sıfırdan önce gelir: hata atlanmış gibi görünmez.
    if durum.get("sinif") and not durum["pozitif"]:
        return None, durum["sayi"]
    if durum["sayi"] == 0 and not durum["pozitif"]:
        return "atlandi", 0
    return None, durum["sayi"]


def gorev_sonucu(kuyruk):
    """(durum, cikti_sayisi). Durum 'atlandi' ya da None. Sayı ölçülemediyse None.

    Açık atlama, boş kuyruk ya da ölçülen sıfır çıktı başarılı sayılmaz. Çıktı sayısı
    okunamayan ve atlama demeyen çıkış 0 koşu burada 'ok' adayıdır (None)."""
    return _override_sayi(_coz(kuyruk))


def gorev_olcum(kuyruk):
    """Çıktı, doğrulama, devam ve JSON hata sınıfı. Doğrulama anahtarı yoksa None."""
    durum = _coz(kuyruk)
    override, sayi = _override_sayi(durum)
    return {"override": override, "cikti": sayi, "dogrulama": durum.get("dogrulama"),
            "devam": bool(durum.get("devam")), "sinif": durum.get("sinif") or ""}


def kilit_sayaci(calisan):
    say = {}
    for k in calisan.values():
        for ad in k["g"].get("kilitler", []):
            say[ad] = say.get(ad, 0) + 1
    return say


def dolu_kilitler(sayac, agir_max):
    """Yeni görev alamayacak kilitler.

    Docling `agir_max` kadar görev taşır. `db` yazıcı tektir ve `db_oku` okuyucularını da keser.
    Okuyucular birbirini kesmez; bir okuyucu varken yeni yazıcı başlamaz. `db_oku` kendisi dolmaz.
    """
    dolu = set()
    for ad, n in sayac.items():
        if ad == "db_oku" or n <= 0:
            continue
        if ad == "docling":
            if n >= agir_max:
                dolu.add(ad)
        else:
            dolu.add(ad)
    if sayac.get("db", 0) > 0:
        dolu.add("db_oku")
    if sayac.get("db_oku", 0) > 0:
        dolu.add("db")
    return dolu


def kilit_bekleyen(gorevler, durum, sayac, an, agir_max):
    """Zamanı gelmiş ama dolu kilit yüzünden başlamayan görevler."""
    dolu = dolu_kilitler(sayac, agir_max)
    out = []
    for g in gorevler:
        d = durum[g["ad"]]
        if d["calisiyor"] or d["askida"] or d["sonraki"] > an:
            continue
        ortusen = set(g.get("kilitler", [])) & dolu
        if ortusen:
            out.append({"gorev": g["ad"], "kilit": sorted(ortusen)[0]})
    return out


def _jitter(saniye):
    """Aynı anda dönen işler birbirinin üstüne binmesin. Bekleme en çok %20 uzar."""
    if saniye <= 0:
        return 0
    return saniye * (1 + random.random() * 0.2)


def tekrar_anahtari(g):
    """Görev kimliği komutla birlikte. Komut değişince eski kayıt yeni işi tutmaz."""
    govde = json.dumps({"ad": g["ad"], "komut": g.get("komut"), "komutlar": g.get("komutlar")},
                       ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(govde.encode("utf-8")).hexdigest()[:16]


def _iso_an(metin):
    if not metin:
        return None
    try:
        return datetime.strptime(metin, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None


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


def adaylar(gorevler, durum, kilitli, an, oncelik, kosul_var=None):
    """Zamanı gelmiş, kilidi boş, askıda olmayan görevler; aşama önceliği önce, sonra en çok geciken."""
    out = []
    for g in gorevler:
        d = durum[g["ad"]]
        if d["calisiyor"] or d["askida"] or d["sonraki"] > an:
            continue
        if set(g.get("kilitler", [])) & kilitli:
            continue
        if g.get("kosul_dosya"):
            var = kosul_var(g) if kosul_var else Path(g["kosul_dosya"]).exists()
            if not var:
                continue
        on = 0 if set(g["motorlar"]) & set(oncelik) else 1
        out.append((on, d["sonraki"], g["ad"]))
    out.sort()
    return _motor_sirasi([x[2] for x in out], gorevler)


def _motor_sirasi(adlar, gorevler):
    """Aynı öncelikte motorlar sırayla başlar. Bir motor kuyruğu tek başına doldurmaz."""
    motor = {g["ad"]: (g.get("motorlar") or ["yok"])[0] for g in gorevler}
    kova, sira = {}, []
    for ad in adlar:
        m = motor.get(ad, "yok")
        if m not in kova:
            kova[m] = []
            sira.append(m)
        kova[m].append(ad)
    sonuc = []
    while any(kova.values()):
        for m in sira:
            if kova[m]:
                sonuc.append(kova[m].pop(0))
    return sonuc


def kapasite_ayarla(sinir, b, cpu_bos, esz, hazir=1):
    """(yeni sınır, neden). Bellek baskısı sınırı bir düşürür. İş yoksa tabana iner.

    İş ve boş işlemci varken adım `artir_adim` (yoksa 1) kadardır, hazır iş sayısını geçmez.
    """
    if b >= 1:
        return max(esz["hafif_min"], sinir - 1), "baski"
    taban = esz.get("hafif_bas", esz["hafif_min"])
    if not hazir and sinir > taban:
        return sinir - 1, "is_yok"
    if sinir >= esz["hafif_max"]:
        return sinir, "tavanda"
    if hazir and cpu_bos > esz["cpu_bos_artir_pct"]:
        adim = max(1, int(esz.get("artir_adim") or 1))
        yeni = min(esz["hafif_max"], sinir + min(adim, int(hazir)))
        if yeni != sinir:
            return yeni, "is_bekliyor"
    return sinir, "yerinde"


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
        self.gorevler = [g for g in cfg["gorevler"] if g.get("etkin", True)]
        self.durum = {g["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0, "hata_ard": 0} for g in self.gorevler}
        self.calisan = {}  # pid -> kayıt
        self.sinir = cfg["eszamanlilik"]["hafif_bas"]
        self.olaylar = []
        self.kosu = ""
        self.kilit_bekleyen = []
        self.hazir = 0
        self.esz_neden = "baslangic"
        self.son_bellek_durdur = 0.0
        self.cpu_bos = 100.0
        self._ez = []
        self.durumu_geri_yukle()

    def durumu_geri_yukle(self):
        """Aynı oturumun görev satırları süreci yeniden başlatınca durur. Başarılı görev aralığı dolmadan tekrar koşmaz."""
        anahtar = {g["ad"]: tekrar_anahtari(g) for g in self.gorevler}
        for r in gorev_satirlari(self):
            ad = r.get("gorev")
            if ad not in self.durum:
                continue
            if r.get("tekrar") and r["tekrar"] != anahtar[ad]:
                continue
            d = self.durum[ad]
            if r.get("durum") == "ok":
                d["hata_ard"] = 0
                d["askida"] = False
            elif r.get("durum") == "hata":
                d["hata_ard"] += 1
                if d["hata_ard"] >= self.cfg["deneme_max"]:
                    d["askida"] = True
            ts = _iso_an(r.get("sonraki"))
            if ts is not None:
                d["sonraki"] = ts

    # -- oturum
    def oturum(self):
        yol = self.dur / "oturum.json"
        if yol.exists():
            o = json.loads(yol.read_text())
            self.kosu = o["baslangic"]
            return o
        bas = simdi()
        o = {"baslangic": iso(bas), "bitis": iso(bas + timedelta(hours=self.cfg["sure_saat"])),
             "code_version": kod_surumu(), "publish_enabled": False}
        self.kosu = o["baslangic"]
        self.rapor_temizle()
        self.hazirla()
        self.rapor_isaretle(o)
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
        olcum = gorev_olcum(kuyruk)
        override, sayi = olcum["override"], olcum["cikti"]
        metin_sinif = hata_sinifi(kuyruk, cikis) if cikis not in (0, None) else ""
        pozitif = isinstance(sayi, int) and sayi > 0 and override != "atlandi"
        json_sinif = metin_sinif if cikis not in (0, None) else (olcum["sinif"] or "")
        durum_ad, sinif_aday = stres_olcu.sonuc_durumu(0 if cikis is None else cikis, neden, override, json_sinif, pozitif)
        if durum_ad == "hata" and not sinif_aday:
            sinif_aday = metin_sinif or olcum["sinif"] or "diger"
        sinif = stres_olcu.hata_yazisi(durum_ad, sinif_aday)
        sure = round(time.time() - k["bas"], 1)
        an = time.time()
        if durum_ad in ("ok", "atlandi"):
            d["hata_ard"] = 0
            if durum_ad == "ok" and olcum["devam"]:
                dk = g.get("kismi_dk") or min(g["aralik_dk"], 15)
            else:
                dk = (g.get("atlandi_dk") or g["aralik_dk"]) if durum_ad == "atlandi" else g["aralik_dk"]
            d["sonraki"] = an + _jitter(dk * 60)
        elif neden == "bellek":
            d["sonraki"] = an + _jitter(900)  # baskı düşünce yeniden; 15 dk, öldürme döngüsü yok
        else:
            d["hata_ard"] += 1
            bekle = min(g["aralik_dk"] * 60, 300 * 2 ** (d["hata_ard"] - 1))
            if sinif == "429":
                bekle = max(bekle, 900)
            bekle = _jitter(bekle)
            d["sonraki"] = an + bekle
            if d["hata_ard"] >= self.cfg["deneme_max"]:
                d["askida"] = True
                self.olay(f"{g['ad']} {d['hata_ard']} kez üst üste başarısız ({sinif}); bu aşama boyunca askıda")
        cikti_yazi, cikti_olcum = stres_olcu.olcum_hucre(sayi)
        dogr_yazi, dogr_olcum = stres_olcu.olcum_hucre(olcum["dogrulama"])
        kim = stres_olcu.kimlik(g, gundem_etiketi(g))
        deger = {"bitis": iso(simdi()), "gorev": g["ad"], "motorlar": "|".join(g["motorlar"]), "tur": g.get("tur", "ag"),
                 "sure_sn": sure, "cikis": cikis, "durum": durum_ad, "durum_sinifi": stres_olcu.durum_sinifi(durum_ad, neden),
                 "hata_sinifi": sinif, "tepe_rss_mb": round(ru.ru_maxrss / 1024, 1),
                 "cpu_sn": round(ru.ru_utime + ru.ru_stime, 1), **kim,
                 "tekrar": tekrar_anahtari(g), "sonraki": iso(datetime.fromtimestamp(d["sonraki"], timezone.utc)),
                 "cikti_sayisi": cikti_yazi, "cikti_olcum": cikti_olcum,
                 "dogrulama": dogr_yazi, "dogrulama_olcum": dogr_olcum,
                 "kosu": self.kosu or "kosu_yok"}
        eksik = stres_olcu.bos_alanlar(deger)
        if eksik:
            raise RuntimeError("görev satırında boş alan: " + ",".join(eksik))
        csv_ekle(self.rap / "gorevler.csv", {k: deger[k] for k in GOREV_ALANLAR})

    def topla(self):
        for pid in list(self.calisan):
            try:
                rpid, status, ru = os.wait4(pid, os.WNOHANG)
            except ChildProcessError:
                continue
            if rpid:
                self.calisan[pid]["p"].returncode = os.waitstatus_to_exitcode(status)
                self.bitir(pid, status, ru, self.calisan[pid].get("neden"))

    def durdur_baski(self):
        """Baskıda en yüksek RSS'li görev durur. Aynı dakikada ikinci kurban seçilmez.

        14 Aralık koşusunda her 5 saniyede en yeni hafif görev öldürülüyordu (123 durdurma);
        Docling baskısı yerinde kalıyor, tuik_sdmx / kuyruk_kesfi / tob_belge sırayla düşüyordu.
        """
        if not stres_olcu.bellek_durdur_gerekli(self.son_bellek_durdur, time.time()):
            return

        def rss(pid):
            try:
                for satir in Path(f"/proc/{pid}/status").read_text().splitlines():
                    if satir.startswith("VmRSS:"):
                        return int(satir.split()[1]) / 1024
            except (OSError, ValueError, IndexError):
                return 0
            return 0

        k = stres_olcu.kurban_sec(list(self.calisan.values()), rss)
        if not k:
            return
        k["neden"] = "bellek"
        self.son_bellek_durdur = time.time()
        try:
            os.killpg(k["p"].pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        self.olay(f"bellek baskısı: {k['g']['ad']} durduruldu (en yüksek bellek), 15 dk sonra yeniden denenecek")

    def olay(self, metin):
        satir = {"zaman": iso(simdi()), "olay": metin, "kosu": self.kosu or ""}
        self.olaylar.append(satir)
        csv_ekle(self.rap / "olaylar.csv", {k: satir[k] for k in OLAY_ALANLAR})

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
        son_asama = o.get("asama")
        while not dur_isareti["dur"] and simdi() < bit:
            self.topla()
            saat = (simdi() - bas).total_seconds() / 3600
            a = asama(self.cfg, saat)
            if a["ad"] != son_asama:
                for d in self.durum.values():
                    d["askida"], d["hata_ard"] = False, 0
                self.olay(f"aşama: {a['ad']}")
                son_asama = a["ad"]
                o["asama"] = a["ad"]
                (self.dur / "oturum.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
            yeni_cpu = cpu_ornek()
            olcum = {**bellek(), "disk_pct": disk_pct(str(self.state)), "psi": psi(), "cgroup": cgroup_bellek()}
            b = baski(olcum, esik)
            if b == 3:
                self.durdur_baski()
            sayac = kilit_sayaci(self.calisan)
            self.kilit_bekleyen = kilit_bekleyen(self.gorevler, self.durum, sayac, time.time(), esz["agir_max"])
            hazir_n = len(adaylar(
                self.gorevler, self.durum, dolu_kilitler(sayac, esz["agir_max"]), time.time(), a.get("oncelik", []),
                lambda g: Path(yer_tut(g["kosul_dosya"], self.y)).exists()))
            self.hazir = hazir_n
            if b <= 1:
                self.sinir, self.esz_neden = kapasite_ayarla(self.sinir, b, self.cpu_bos, esz, hazir_n)
            else:
                self.sinir, self.esz_neden = kapasite_ayarla(self.sinir, b, self.cpu_bos, esz, hazir_n)
            self._ez.append((time.time(), len(self.calisan), self.sinir, len(self.kilit_bekleyen)))
            if time.time() - son_dakika >= 60:
                dk = cpu_yuzde(dakika_cpu, yeni_cpu)
                dakika_cpu, son_dakika = yeni_cpu, time.time()
                self.cpu_bos = 100 - dk.get("cpu", 0)
                metrik_yaz(self, dk, olcum, b, a["ad"])
                imza = tuple((x["gorev"], x["kilit"]) for x in self.kilit_bekleyen)
                if imza != getattr(self, "_kilit_imza", ()):
                    self._kilit_imza = imza
                    if imza:
                        self.olay("kilit bekliyor: " + ", ".join(f"{g} ({k})" for g, k in imza[:8]))
            if b <= 1:
                kilitli = dolu_kilitler(sayac, esz["agir_max"])
                agir = sum(k["g"].get("tur") == "agir" for k in self.calisan.values())

                def kosul_var(g):
                    return Path(yer_tut(g["kosul_dosya"], self.y)).exists()

                tavan = esz.get("motor_tavan") or esz["hafif_max"]
                motor_say = {}
                for k in self.calisan.values():
                    m0 = (k["g"].get("motorlar") or ["yok"])[0]
                    motor_say[m0] = motor_say.get(m0, 0) + 1
                for ad in adaylar(self.gorevler, self.durum, kilitli, time.time(), a.get("oncelik", []), kosul_var):
                    g = next(x for x in self.gorevler if x["ad"] == ad)
                    if len(self.calisan) >= self.sinir:
                        break
                    m0 = (g.get("motorlar") or ["yok"])[0]
                    if motor_say.get(m0, 0) >= tavan:
                        continue
                    if g.get("tur") == "agir" and (agir >= esz["agir_max"] or b >= 1):
                        continue
                    if set(g.get("kilitler", [])) & kilitli:
                        continue
                    if g.get("bas_saat", 0) > saat:
                        continue
                    self.baslat(g)
                    motor_say[m0] = motor_say.get(m0, 0) + 1
                    sayac = kilit_sayaci(self.calisan)
                    kilitli = dolu_kilitler(sayac, esz["agir_max"])
                    agir += g.get("tur") == "agir"
            tam = int(saat)
            for h in range(1, tam + 1):
                if h not in raporlanan:
                    saatlik_rapor(self, bas, h)
                    raporlanan.add(h)
                    (self.dur / "raporlanan.json").write_text(json.dumps(sorted(raporlanan)))
            canli_durum(self, o, saat, a["ad"], olcum, b)
            bek = self.cfg["ornekleme_sn"]
            if b <= 1 and self.hazir > len(self.calisan):
                bek = min(bek, 0.5)
            time.sleep(bek)
        # Nihai rapor, süreç öldürülmeden önce diske iner. Durdurma (SIGTERM) bunu sonraki çekimin alacağı yere yazar.
        erken = bool(dur_isareti["dur"]) or simdi() < bit
        try:
            self.nihai_yaz(o, erken)
        except Exception:  # noqa: BLE001 — kapanış yine de ikinci yazımı dener
            pass
        son = time.time() + 45
        while self.calisan and time.time() < son:
            self.topla()
            time.sleep(2)
        for k in list(self.calisan.values()):
            k["neden"] = "test_bitti"
            try:
                os.killpg(k["p"].pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        time.sleep(2)
        self.topla()
        self.nihai_yaz(o, erken or simdi() < bit)
        return 0

    def nihai_yaz(self, o, erken):
        nihai_rapor(self, o, erken=erken)
        bu_kosu_yaz(self, o)

    def rapor_temizle(self):
        """Yeni koşu: bu klasördeki eski raporlar sonraki çekimde önceki koşu diye görünmesin."""
        if not self.rap.exists():
            return
        for p in sorted(self.rap.rglob("*"), reverse=True):
            if p.is_file():
                p.unlink()
            elif p.is_dir() and p != self.rap:
                try:
                    p.rmdir()
                except OSError:
                    pass
        for ad in ("gorevler.csv", "olaylar.csv"):
            eski = self.s / ad
            if eski.exists():
                eski.unlink()

    def rapor_isaretle(self, o):
        """Her bilinen rapor adı bu koşuya aittir. Henüz dolmayan saat ve bitiş dosyası da damgalıdır."""
        (self.rap / "HOURLY_REPORTS").mkdir(parents=True, exist_ok=True)
        (self.rap / "KOSU.json").write_text(json.dumps({
            "baslangic": o["baslangic"], "bitis": o["bitis"], "code_version": o.get("code_version") or "",
            "publish_enabled": False,
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        not_ = (f"Bu dosya {o['baslangic']} koşusuna aittir. İçerik henüz yazılmadı; "
                "önceki koşunun metni burada durmaz.\n")
        for h in range(1, 25):
            (self.rap / "HOURLY_REPORTS" / f"saat-{h:02d}.md").write_text(
                f"# Saat {h:02d}\n\nKoşu başlangıcı: {o['baslangic']}\n\nBu saat henüz dolmadı.\n{not_}", encoding="utf-8")
        for ad in ("FINAL_REPORT.md", "IMPROVEMENT_PLAN.md", "EXAM_100.md", "ERROR_REPORT.md",
                   "SCIENCE_REPORT.md", "PATENT_REPORT.md", "LIVESTOCK_REPORT.md", "COST_REPORT.md",
                   "TECHNOLOGY_REPORT.md", "LEARNING_REPORT.md", "MOTOR_PERFORMANCE.csv"):
            (self.rap / ad).write_text(f"# {ad}\n\nKoşu başlangıcı: {o['baslangic']}\n\n{not_}", encoding="utf-8")
        csv_baslik(self.rap / "gorevler.csv", GOREV_ALANLAR)
        csv_baslik(self.rap / "olaylar.csv", OLAY_ALANLAR)
        csv_baslik(self.rap / "SOURCE_REPORT.csv", (
            "saat", "gorev", "durum", "durum_sinifi", "hata_sinifi", "sure_sn", "cikti_sayisi", "cikti_olcum",
            "dogrulama", "dogrulama_olcum", "motorlar", "gundem_alani", "gundem_neden", "kaynak", "kapsam",
            "il_kapsami", "kosu"))
        csv_baslik(self.rap / "AI_PROVIDER_REPORT.csv", ("saat", "saglayici", "model", "cagri", "basarili"))
        csv_baslik(self.rap / "KNOWLEDGE_GROWTH.csv", ("saat", "zaman", "toplam_satir", "artis", "tablo_sayisi"))
        csv_baslik(self.rap / "GUNDEM_ALANI.csv", ("saat", "olcu", "alan", "sayi", "sure_sn", "pay_yuzde", "hedef_yuzde"))
        baslik_olcum = metrik_satir(self, {}, {"kullanim_pct": 0, "bos_mb": 0, "swap_mb": 0, "disk_pct": 0}, 0, "baslangic")
        csv_baslik(self.rap / "SERVER_METRICS.csv", list(baslik_olcum))
        (self.rap / "LIVE_STATUS.json").write_text(json.dumps({
            "guncelleme": o["baslangic"], "baslangic": o["baslangic"], "bitis": o["bitis"],
            "not": "koşu başladı; ilk ölçüm henüz yazılmadı", "publish_enabled": False,
        }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        bu_kosu_yaz(self, o)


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


GOREV_ALANLAR = ("bitis", "gorev", "motorlar", "tur", "sure_sn", "cikis", "durum", "durum_sinifi",
                 "hata_sinifi", "tepe_rss_mb", "cpu_sn", "gundem_alani", "gundem_neden", "kaynak", "kapsam",
                 "il_kapsami", "tekrar", "sonraki", "cikti_sayisi", "cikti_olcum", "dogrulama", "dogrulama_olcum", "kosu")
OLAY_ALANLAR = ("zaman", "olay", "kosu")
STUB_SAAT = "henüz dolmadı"


def csv_baslik(yol, alanlar):
    yol = Path(yol)
    if yol.exists():
        return
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(list(alanlar))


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
        if r.get("durum") == "atlandi":
            continue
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
            satirlar.append({"olcu": olcu, "alan": e, "sayi": sy_[e],
                             "sure_sn": round(sr[e], 1) if sr else "olculemedi",
                             "pay_yuzde": round(100 * sy_[e] / toplam, 1) if toplam else "olculemedi",
                             "hedef_yuzde": hedef[e] if e in hedef else "hedef_yok"})
    return satirlar


def gundem_metni(satirlar):
    """Saatlik rapor için okunur bölüm (Markdown)."""
    md = ["", "## Gündem alanı dağılımı", "",
          "Ölçü 'gorev': sunucu görev çalışmaları (görev adına bağlı etiket; atlanan koşu girmez); 'kuyruk': araştırma kuyruğundan o saat alınan görevler. "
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


def _birlestir(eski_yol, yeni_yol):
    """Eski sürüm günlükleri reports dışında duruyordu. İkisi de okunur; yeni satırlar reports'a yazılır."""
    eski, yeni = csv_oku(eski_yol), csv_oku(yeni_yol)
    return (eski + yeni) if eski and yeni else (yeni or eski)


def gorev_satirlari(y):
    return _birlestir(y.s / "gorevler.csv", y.rap / "gorevler.csv")


def olay_satirlari(y):
    return _birlestir(y.s / "olaylar.csv", y.rap / "olaylar.csv")


def bu_kosu_yaz(y, o):
    yazilan = []
    d = y.rap / "HOURLY_REPORTS"
    if d.is_dir():
        for p in sorted(d.glob("saat-*.md")):
            if STUB_SAAT not in p.read_text(encoding="utf-8"):
                yazilan.append(p.stem.replace("saat-", ""))
    md = [
        "# Bu koşunun raporları", "",
        f"- Test başlangıcı: {o['baslangic']}",
        f"- Planlanan bitiş: {o['bitis']}",
        f"- Kod: {o.get('code_version') or 'okunamadı'}",
        "- Bu klasördeki her dosya bu başlangıca aittir (`KOSU.json`). Görev satırındaki `kosu` sütunu aynı damgadır.",
        "- `gorevler.csv` görev günlüğüdür, `olaylar.csv` olay günlüğüdür. İkisi de bu klasördedir.",
        "- Saatlik dosya, saati dolunca yazılır. Dolmayan saat dosyası bu koşuya aittir ve saatin henüz dolmadığını söyler.",
        "- Nihai rapor koşu bitince ya da durdurulunca yazılır. Durdurmadan sonraki rapor çekimi bu klasörü alır.",
        f"- Yazılmış saatler: {', '.join(yazilan) if yazilan else 'henüz yok'}",
        "- publish_enabled: false",
    ]
    (y.rap / "BU_KOSU.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def _ez_alan(y):
    from app.eszaman_olcu import agirlikli
    ornek = list(getattr(y, "_ez", []) or [])
    y._ez = []
    ozet = agirlikli(ornek)
    return {
        "calisan_ort": ozet["calisan_ort"],
        "calisan_tepe": ozet["calisan_tepe"],
        "bos_slot_yuzde": ozet["bos_slot_yuzde"],
        "kuyruk_bekleme_sn": ozet["kuyruk_bekleme_sn"],
    }


def metrik_satir(y, cpu, olcum, b, asama_ad):
    cg = olcum.get("cgroup") or {}
    return {"zaman": iso(simdi()), "asama": asama_ad, "cpu_pct": cpu.get("cpu", 0),
            **{f"cpu{i}_pct": cpu.get(f"cpu{i}", "olculemedi") for i in range(4)},
            "ram_pct": olcum["kullanim_pct"], "ram_bos_mb": olcum["bos_mb"], "swap_mb": olcum["swap_mb"],
            "disk_pct": olcum["disk_pct"], "psi_avg10": olcum.get("psi") if olcum.get("psi") is not None else "olculemedi",
            "cgroup_mb": cg.get("kullanim_mb", "olculemedi"), "yuk1": round(os.getloadavg()[0], 2),
            "calisan_gorev": len(y.calisan), "agir_gorev": sum(k["g"].get("tur") == "agir" for k in y.calisan.values()),
            "eszamanlilik_siniri": y.sinir, "eszaman_neden": getattr(y, "esz_neden", ""),
            "baski": b,
            "bekleyen_gorev": sum(1 for d in y.durum.values() if not d["calisiyor"] and not d["askida"] and d["sonraki"] <= time.time()),
            "hazir_gorev": getattr(y, "hazir", 0),
            "kilit_bekleyen": len(getattr(y, "kilit_bekleyen", []) or []),
            **_ez_alan(y)}


def metrik_yaz(y, cpu, olcum, b, asama_ad):
    csv_ekle(y.rap / "SERVER_METRICS.csv", metrik_satir(y, cpu, olcum, b, asama_ad))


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
        with open_archive_db(str(db), read_only=True) as c:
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
        with open_archive_db(yol, read_only=True) as c:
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
    gor = pencere(gorev_satirlari(y), p_bas, p_bit, "bitis")
    ola = pencere(olay_satirlari(y), p_bas, p_bit, "zaman")
    cpu, ram = ozet_istatistik([r["cpu_pct"] for r in met]), ozet_istatistik([r["ram_pct"] for r in met])
    ok = [r for r in gor if r["durum"] == "ok"]
    hata = [r for r in gor if r["durum"] == "hata"]
    zaman = [r for r in gor if r["durum"] == "zaman_asimi"]
    at = [r for r in gor if r["durum"] == "atlandi"]
    durd = [r for r in gor if r["durum"] == "durduruldu"]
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
        csv_ekle(y.rap / "SOURCE_REPORT.csv", {
            "saat": h, "gorev": r["gorev"], "durum": r["durum"],
            "durum_sinifi": r.get("durum_sinifi") or stres_olcu.durum_sinifi(r["durum"], r.get("hata_sinifi")),
            "hata_sinifi": r.get("hata_sinifi") or "yok", "sure_sn": r["sure_sn"],
            "cikti_sayisi": r.get("cikti_sayisi") or "olculemedi", "cikti_olcum": r.get("cikti_olcum") or "olculemedi",
            "dogrulama": r.get("dogrulama") or "olculemedi", "dogrulama_olcum": r.get("dogrulama_olcum") or "olculemedi",
            "motorlar": r.get("motorlar") or "motor_yok", "gundem_alani": r.get("gundem_alani") or "belirsiz",
            "gundem_neden": r.get("gundem_neden") or "satirdan_okunamadi", "kaynak": r.get("kaynak") or "satirdan_okunamadi",
            "kapsam": r.get("kapsam") or "satirdan_okunamadi", "il_kapsami": r.get("il_kapsami") or "satirdan_okunamadi",
            "kosu": r.get("kosu") or "kosu_yok"})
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
          f"2b. **Motor sayımı (bu saat, görev birden çok motora yazılıysa aynı ölçüm her motorda görünür; toplamlar eklenmez):** {motor_saat_metni(gor)}",
          f"3. **Tamamlanan görev:** {len(ok)} başarılı (çıktısı olan ya da çıktısı ölçülemeden biten), {len(at)} atlandı, {len(hata)} hatalı, {len(zaman)} zaman aşımı, {len(durd)} durdurulan.",
          f"4. **Yeni doğrulanmış bilgi:** ölçülmedi. Test veritabanı satır artışı (doğrulama durumu ayrı): {sum(artis.values()) if artis else ('ölçülemedi' if say is None else 0)}.",
          f"5. **Hata:** {len(hata)}; zaman aşımı: {len(zaman)}; sınıflar: {sayim([r['hata_sinifi'] for r in hata + zaman]) or 'yok'}",
          f"6. **Başarısız kaynak/görev:** {', '.join(sorted({r['gorev'] for r in hata})) or 'yok'}",
          f"7. **Yapay zekâ:** {yz_metin}",
          f"8. **Bilgi hazinesi büyümesi (test veritabanı):** {json.dumps(artis, ensure_ascii=False) if artis else ('ölçülemedi (veritabanı görevde)' if say is None else 'değişim yok')}",
          f"9. **Öğrenme:** {ogrenme_ozet(gor)}",
          f"10. **Darboğaz:** {darbogaz}",
          f"11. **Sonraki saat:** aşama '{sonraki}'; askıdaki görevler: {', '.join(sorted(a for a, d in y.durum.items() if d['askida'])) or 'yok'}",
          ] + gundem_metni(gd) + ["", "## Olaylar", ""] + [f"- {o['zaman']} {o['olay']}" for o in ola] + ["", "## Görevler", "",
          "| Görev | Durum | Süre (sn) | Tepe RSS (MB) | Hata |", "|---|---|---|---|---|"] + [
          f"| {r['gorev']} | {r['durum']} | {r['sure_sn']} | {r['tepe_rss_mb']} | {r['hata_sinifi']} |" for r in gor]
    md.insert(1, f"Koşu başlangıcı: {iso(bas)}")
    (y.rap / "HOURLY_REPORTS" / f"saat-{h:02d}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    kosu_yol = y.rap / "KOSU.json"
    if kosu_yol.exists():
        bu_kosu_yaz(y, json.loads(kosu_yol.read_text(encoding="utf-8")))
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


def motor_saat_metni(gor):
    satirlar = stres_olcu.motor_olculeri(gor, MOTORLAR, ozet_istatistik)
    dolu = [m for m in satirlar if m["kosu"] or m["atlandi"]]
    if not dolu:
        return "bu saatte motor görevi bitmedi"
    return "; ".join(
        f"{m['motor']}: koşu {m['kosu']}, çıktı {m['cikti']} ({m['cikti_olcum']}), hata {m['hatali']}, "
        f"zaman aşımı {m['zaman_asimi']}, doğrulama {m['dogrulama']} ({m['dogrulama_olcum']})"
        for m in dolu)


def motor_performansi(y):
    satirlar = stres_olcu.motor_olculeri(gorev_satirlari(y), MOTORLAR, ozet_istatistik)
    yol = y.rap / "MOTOR_PERFORMANCE.csv"
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(stres_olcu.MOTOR_ALANLARI))
        w.writeheader()
        for s in satirlar:
            if stres_olcu.bos_alanlar(s, stres_olcu.MOTOR_ALANLARI):
                raise RuntimeError("motor satırında boş alan: " + s["motor"])
            w.writerow({k: s[k] for k in stres_olcu.MOTOR_ALANLARI})
    return satirlar


def hata_raporu(y):
    gor = [r for r in gorev_satirlari(y) if r["durum"] in ("hata", "durduruldu", "zaman_asimi")]
    md = ["# Hata raporu", "", f"Toplam başarısız/durdurulan görev: {len(gor)}", "",
          "Atlanan koşu hata değildir ve bu sayının dışındadır.", "", "## Sınıfa göre", "",
          sayim([r["hata_sinifi"] for r in gor]) or "yok", "", "## Göreve göre", "",
          sayim([r["gorev"] for r in gor]) or "yok", "", "## Olaylar", ""]
    md += [f"- {o['zaman']} {o['olay']}" for o in olay_satirlari(y)]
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
    gor = gorev_satirlari(y)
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
            return ", ".join(f"{k}: {len(v) if isinstance(v, (list, dict)) else v}" for k, v in list(d.items())[:8]
                             if isinstance(v, (list, dict, int, float, str)) and len(str(v)) < 80 or isinstance(v, (list, dict)))
        if isinstance(d, list):
            return f"{len(d)} kayıt"
    return f"{p.stat().st_size} bayt"


def nihai_rapor(y, o, erken=False):
    met = csv_oku(y.rap / "SERVER_METRICS.csv")
    gor = [r for r in gorev_satirlari(y) if not r.get("kosu") or r.get("kosu") == o.get("baslangic")]
    alan_raporlari(y)
    mp = motor_performansi(y)
    hata_raporu(y)
    ok = [r for r in gor if r["durum"] == "ok"]
    at = [r for r in gor if r["durum"] == "atlandi"]
    hata = [r for r in gor if r["durum"] == "hata"]
    zaman = [r for r in gor if r["durum"] == "zaman_asimi"]
    denenen = len(gor) - len(at)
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
          f"- Toplam görev: {len(gor)}; başarılı {len(ok)}; atlandı {len(at)}; hata {len(hata)}; zaman aşımı {len(zaman)}; hata oranı %{round(100 * (len(hata) + len(zaman)) / denenen, 1) if denenen else 0} (payda atlanan hariç; pay hata ve zaman aşımı)",
          f"- Saat başına başarılı görev: {round(len(ok) / sure_saat, 1)}; çekirdek başına: {round(len(ok) / sure_saat / (os.cpu_count() or 4), 2)}",
          f"- Ortalama görev süresi: {ozet_istatistik([r['sure_sn'] for r in ok])['ort']} sn",
          f"- CPU: ort %{st['cpu_pct']['ort']}, en çok %{st['cpu_pct']['max']}, en az %{st['cpu_pct']['min']}, p95 %{st['cpu_pct']['p95']}",
          f"- RAM: ort %{st['ram_pct']['ort']}, en çok %{st['ram_pct']['max']}, p95 %{st['ram_pct']['p95']}; takas en çok {st['swap_mb']['max']} MB; disk en çok %{st['disk_pct']['max']}",
          f"- Eşzamanlı görev: ort {st['calisan_gorev']['ort']}, en çok {st['calisan_gorev']['max']}",
          f"- Zaman ağırlıklı çalışan: {ozet_istatistik([r.get('calisan_ort') for r in met])['ort'] if any(r.get('calisan_ort') not in (None, '', 'olculemedi') for r in met) else 'olculemedi'}",
          f"- Hazır iş (başlayabilecek görev, dakikalık): ort {ozet_istatistik([r['hazir_gorev'] for r in met if r.get('hazir_gorev') not in (None, '')])['ort'] if any(r.get('hazir_gorev') not in (None, '') for r in met) else 'olculemedi'}; sınır nedeni: {getattr(y, 'esz_neden', 'olculemedi')}",
          f"- Gerçek görev bitiren motor: {len(gercek)}/23; görev almayan: {', '.join(m['motor'] for m in mp if m['durum'] == 'gorev_yok') or 'yok'}",
          f"- Test veritabanı büyümesi (satır): {buyume if buyume is not None else 'ölçülemedi'}; doğrulanmış bilimsel bilgi: ölçülmedi (doğrulama editör işidir)",
          f"- Yapay zekâ çağrıları: {json.dumps(yz, ensure_ascii=False) if yz else 'kayıt yok ya da okunamadı'}",
          "- Gerçek API maliyeti: DeepSeek bakiyesi bu raporda okunmaz; çağrı sayısı yukarıda (günlük 60 sınırı ve 2 USD tabanı değişmedi).",
          f"- Bellek nedeniyle durdurulan görev: {sum(r['durum'] == 'durduruldu' for r in gor)}; veri kaybı: test veritabanı {'var' if y.db.exists() else 'yok'}, saatlik arşiv kopyaları s/arsiv",
          f"- 100 görev sınavı: {'EXAM_100.md' if sinav else 'koşulmadı'}",
          "", "## Motorlar", "",
          "Çıktı ve doğrulama `olculemedi` ise sayı uydurulmadı. Paylaşılan görev her motorunda ayrı sayılır; sütunlar toplanıp tekil görev yapılmaz.",
          "", "| Motor | Koşu | Başarılı | Hata | Zaman aşımı | Çıktı | Doğrulama | Durum |",
          "|---|---|---|---|---|---|---|---|"] + [
          f"| {m['motor']} | {m['kosu']} | {m['basarili']} | {m['hatali']} | {m['zaman_asimi']} | {m['cikti']} ({m['cikti_olcum']}) | {m['dogrulama']} ({m['dogrulama_olcum']}) | {m['durum']} |"
          for m in mp] + [
          "", "Bu rapor ölçümden otomatik üretilir. Başarısız ve ölçülemeyen hiçbir şey başarılı sayılmadı."]
    kdb = y.dur / "arastirma-kuyrugu.sqlite3"
    kuyruk_say = None
    if kdb.exists():
        from app import arastirma_kuyrugu
        kuyruk_say = arastirma_kuyrugu.alan_dagilimi(kdb, o["baslangic"], o["bitis"])
    md += gundem_metni(gundem_dagilimi(gor, kuyruk_say))
    from app.motor_hatti import bes_sayim
    bes = bes_sayim(gor)
    md += ["", "## Beş motor", "",
           "Koşu, çıktı, hata ve doğrulama motor başına ayrıdır. Eşlenmeyen görev ortak muhakemeye yazılır, atlanmaz.", ""]
    for ad, hucre in bes["motorlar"].items():
        md.append(f"- {ad}: koşu {hucre['kosu']}, çıktı {hucre['cikti']}, hata {hucre['hata']}, "
                  f"zaman aşımı {hucre['zaman_asimi']}, doğrulama {hucre['dogrulama']}, atlandı {hucre['atlandi']}")
    grup = {}
    for r in at:
        grup[r["gorev"]] = grup.get(r["gorev"], 0) + 1
    md += ["", "## Atlananlar", ""]
    if not grup and not bes["eslesmeyen"]:
        md.append("yok, 0")
    else:
        for ad, n in sorted(grup.items()):
            md.append(f"- {ad}: cikti_yok_veya_girdi_yok ({n})")
        for e in bes["eslesmeyen"]:
            md.append(f"- {e['gorev']}: {e['neden']} ({e['sayi']})")
    md.append(f"- Tutar: giren {len(gor)} = işlenen {len(gor) - len(at)} + atlanan {len(at)}")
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
    """Görev 41–60 eski çekme betiği. 100 satır app.sinav_100 ile yazılır.
    Çekme çıktısı yoksa görev ölçülemedi kalır; puan üretilmez."""
    import importlib.util
    from app.sinav_100 import kos
    from app.sinav_kabul import kos as kabul_kos
    spec = importlib.util.spec_from_file_location("global_cozumler20", ROOT / "scripts" / "global_cozumler20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.GOREV, m.CIKTI = ROOT / "config" / "agroengine_benchmark100.json", Path(out)
    m.main(["tara", "--paralel", str(paralel), "--butce-sn", str(butce_sn)])
    kos(out, cekme=True)
    kabul = kabul_kos(out, butce_sn=min(400.0, float(butce_sn)))
    print(json.dumps({"asama": "sinav", "devam": bool((kabul or {}).get("devam")), "publish_enabled": False},
                     ensure_ascii=False))
    return sinav_raporu(out)


def _gorev_olcusu(r):
    ad = r.get("adaylar") or []
    return {"ham": r.get("ham_sonuc"), "tekil": r.get("tekil_aday"), "ilgili": sum(x.get("karar") == "ilgili" for x in ad),
            "bulgu": sum(c.get("sinif") == "bulgu" for x in ad for c in x.get("cumleler") or []),
            "tam_metin": sum(x.get("durum") == "okundu" for x in r.get("tam_metin") or []), "hata": r.get("hata")}


def _kabul_metni(out):
    yol = Path(out) / "sinav-kabul.json"
    if not yol.exists():
        return ["## Kabul koşusu", "", "sinav-kabul.json yok. Ölçülemedi; başarılı sayılmadı. Puan yok.", ""]
    try:
        paket = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["## Kabul koşusu", "", "sinav-kabul.json okunamadı. Ölçülemedi; başarılı sayılmadı.", ""]
    say = paket.get("sayim") or {}
    satir = ["## Kabul koşusu", "",
             "Bu 100 çağrı, katalogdaki görev numaralarının puanı değildir. Puan üretilmedi.",
             "basarili bir çağrı, 100 üzerinden sınav puanı sayılmaz.", ""]
    for d in ("basarili", "basarisiz", "atlandi", "engel"):
        satir.append(f"- {d}: {say.get(d, 'ölçülemedi')}")
    satir += ["", "Ayrıntı: sinav-kabul.json (rapor klasörüne kopyalanır).", ""]
    return satir


def _katalog_metni(out):
    yol = Path(out) / "sinav-100.json"
    if not yol.exists():
        return ["## Katalog", "",
                "Katalog koşusu yok. 41–60 dışında çekmesi olmayan görevler ölçülemedi.",
                "Puan editör incelemesi gerekir. Başarılı sayılmadı.", ""]
    try:
        paket = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ["## Katalog", "", "sinav-100.json okunamadı. Ölçülemedi; başarılı sayılmadı.", ""]
    puan = paket.get("puan")
    satir = ["## Katalog", "",
             f"Ölçülen: {paket.get('olculdu')}. Ölçülemedi: {paket.get('olculemedi')}. Puan: {'yok' if puan is None else puan}.",
             "Ölçülen satır puan değildir. Ölçülemeyen satır editör incelemesi bekler ve başarılı sayılmaz.",
             "", "| No | Koşucu | Durum | Not |", "|---|---|---|---|"]
    for s in paket.get("satirlar") or []:
        if s.get("durum") == "olculdu":
            notu = json.dumps(s.get("olcum"), ensure_ascii=False)
            if s.get("neden"):
                notu = s["neden"] + " " + notu
        else:
            notu = s.get("neden") or "ölçülemedi"
        satir.append(f"| {s.get('no')} | {s.get('kosucu')} | {s.get('durum')} | {notu} |")
    satir.append("")
    return satir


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
             "Görev 41–60 aynı betikle ölçülür. Yerel kanıtı olan görevler yeniden ölçülür; bu ölçüm puan değildir.",
             "Ölçülemeyen görev 'ölçülemedi' kalır ve puan editör incelemesi ister. Bu dosya puan uydurmaz.", "",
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
              f"tam metin {top['eski']['tam_metin']} / {top['yeni']['tam_metin']}. Yeni ölçülen görev: {yeni_say}/20.", ""]
    satir += _kabul_metni(out)
    satir += _katalog_metni(out)
    satir += ["", "## Puan", "", "Eski yöntemle puan: kanıt incelemesi bekliyor. Hedef 80/100. Başarısız ya da ölçülemeyen görev başarılı sayılmaz.",
              "Kabul koşusunun ve yerel kanıtın sayıları bu puanın yerine geçmez."]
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
    r.add_argument("--nihai", action="store_true", help="nihai raporu da yazar (durdurma sonrası)")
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
        if a.nihai:
            bitis = datetime.strptime(o["bitis"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            y.nihai_yaz(o, erken=simdi() < bitis)
        return 0
    if a.komut == "motor":
        r = SARMALAYICILAR[a.ad](a.out, a.db, a.state)
        ozet = {"motor": a.ad, "anahtarlar": sorted(r) if isinstance(r, dict) else None}
        if isinstance(r, dict):
            if r.get("durum"):
                ozet["durum"] = r["durum"]
            if isinstance(r.get("islenen"), list):
                ozet["islenen"] = len(r["islenen"])
        print(json.dumps(ozet, ensure_ascii=False))
        return 0
    if a.komut == "sinav":
        metin = sinav(a.out, a.butce_sn, a.paralel)
        if a.rapor:
            rp = Path(a.rapor)
            rp.parent.mkdir(parents=True, exist_ok=True)
            rp.write_text(metin, encoding="utf-8")
            for ad in ("sinav-kabul.json", "sinav-100.json"):
                src = Path(a.out) / ad
                if src.exists():
                    shutil.copyfile(src, rp.parent / ad)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
