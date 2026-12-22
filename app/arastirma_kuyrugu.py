"""Araştırma görev kuyruğu (V7 CLC Aşama 2): bilgi eksikliği → tekil, öncelikli, kilitli araştırma görevi.

Yeni bir eksik motoru değildir. Görevler iki mevcut kaynaktan üretilir:
  - `knowledge.queue()`: merkezi bilgi hazinesi eksik envanteri (`config/bilgi_hazinesi_eksikleri.json`, P0–P3);
  - `arastirma_yurutucu` kayıtlarının 4. adımı (soru × ürün × il eksikleri).

Kurallar:
  - Görev kimliği kaynaktan türetilir (eksik kimliği ya da konu/ürün/il/neden özeti); aynı eksik ikinci görev açmaz.
    Aynı eksiği bildiren her yeni araştırma görevin `talep` sayısını artırır (öncelik bileşeni).
  - Öncelik puanı açık bileşenlerle hesaplanır ve görevde saklanır (tahmin yok).
  - `al` bir görevi süreli kilitle (kira) tek sahibe verir. Kira süresi dolan görev, sahibi düşmüş sayılır ve yeniden
    alınabilir: yeniden başlatmada yarım görev kaldığı yerden sürer.
  - Başarısız görev, `retry` durumunda 2^(deneme-1) saat (en çok BEKLEME_UST_H) beklemeden yeniden verilmez;
    EN_COK_DENEME başarısızlıktan sonra `blocked` olur (editör kararı bekler).
  - Her durum değişikliği ekleme-yalnız `gorev_gecmisi` tablosuna yazılır; görev silinmez (`archived`).
  - Deneyim belleği (Aşama 3): yürütücü koşuları `kosular`a, kaynak başına sonuç (`veri_yok`, `basarisiz`, `hata`,
    `basarili`) `deneyim`e yazılır. `al` görevi bir planla verir: aynı eksik ailesinde tekrar tekrar sonuç vermemiş
    kaynaklar `kacinilacak` olur; başarısız yöntem körlemesine tekrarlanmaz.

Depolama: ayrı SQLite dosyası (işletim durumu). Ortak hazineye (research.duckdb) yazmaz; tek yazar kuralı korunur.
Ağ, yapay zekâ ya da yayın yoktur.

    python -m app.arastirma_kuyrugu uret --db KUYRUK.sqlite [--kayit ARASTIRMA_CIKTI/kayit.json ...]
    python -m app.arastirma_kuyrugu durum --db KUYRUK.sqlite
    python -m app.arastirma_kuyrugu plan --db KUYRUK.sqlite --gorev eks-eko-02
"""
import argparse
import hashlib
import json
import os
import sqlite3
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import arastirma_gundemi as gundem

V2_KATMAN = "Ortak orchestrator"  # motor envanteri (V2 §12) katmanı

# V7 §16 görev durumları
DURUMLAR = ("pending", "researching", "processing", "verifying", "conflict", "blocked", "validated", "completed",
            "retry", "archived")
ALINABILIR = ("pending", "retry")
CALISIYOR = ("researching", "processing", "verifying")
SON = ("completed", "archived")
# İzin verilen geçişler (kaynak → hedefler). `al` pending/retry → researching yapar.
GECIS = {
    "pending": {"researching", "blocked", "archived"},
    "retry": {"researching", "blocked", "archived"},
    "researching": {"processing", "verifying", "conflict", "blocked", "retry", "completed"},
    "processing": {"verifying", "conflict", "blocked", "retry", "completed"},
    "verifying": {"validated", "conflict", "retry", "blocked"},
    "conflict": {"verifying", "blocked", "archived"},
    "blocked": {"pending", "archived"},
    "validated": {"completed", "archived"},
    "completed": {"archived"},
    "archived": set(),
}
EN_COK_DENEME = 5
BEKLEME_UST_H = 168
COZUM_BEKLEME_GUN = 30  # çözüm adayı bulunan görev bu süre yeniden araştırılmaz
KIRA_DK = 60
# Öncelik bileşenleri (V7 §5): envanter önceliği, veri eksikliği, talep (kaç araştırma bildirdi), sorun odağı
ONCELIK_TEMEL = {"P0": 40, "P1": 30, "P2": 20, "P3": 10}
EKSIKLIK = {"baslanmadi": 10, "kismi": 5, "devam_ediyor": 0}
TALEP_PUAN, TALEP_UST = 5, 20
# Editör yönü (22 Aralık 2026): iş, sorunların nedeni ve çözümüdür. Çiftçi sorunu (config/sorunlar.json) öne geçer;
# maliyet ve fiyat rakamı arayan görev silinmez ama geriye düşer (önceden +10 alıyordu).
SORUN_PUAN, MALIYET_VERISI_PUAN = 40, -20
MALIYET_VERISI_KONU = ("ekonomi", "maliyet", "fiyat")
ARAMA_ONEKI = "arama:"  # çözüm üreticinin sorduğu görevde İngilizce arama metni (onerilen_kaynaklar)
SORUN_DOSYASI = Path(__file__).resolve().parents[1] / "config" / "sorunlar.json"
# Araştırma yürütücüsü eksiklerinin P düzeyi (envanterde karşılığı olmayanlar için; konu adına göre)
YURUTUCU_ONCELIK = {"ekonomi": "P2", "uretim": "P1", "hayvancilik": "P1", "yem": "P1", "bilim": "P1", "su": "P2",
                    "iklim": "P2", "don": "P2", "toprak": "P2", "thi": "P2", "teknoloji": "P2", "pazar": "P3"}

# Yürütücü eksiği → envanterdeki genel eksik (konu, nedende geçen ifade, envanter kimliği). Sıra önemlidir: ilk eşleşen.
# Eşleşen her araştırma, envanter görevinin talebini de artırır (envanter eksikleri gerçek talebe göre sıralanır).
ENVANTER_BAGI = (
    ("ekonomi", "maliyet kataloğunda yok", "eko-01"),
    ("ekonomi", "kullanım miktarı", "eko-02"),
    ("ekonomi", "Kira:", "eko-03"),
    ("ekonomi", "İşçilik:", "eko-03"),
    ("ekonomi", "kaynaklı fiyat", "eko-09"),
    ("ekonomi", "yılı farklı", "eko-09"),
    ("su", "sulama ücreti", "su-06"),
    ("su", "ETc yok", "su-09"),
    ("yem", "enerji değeri", "yem-01"),
    ("thi", "THI", "ikl-11"),
    ("don", "don–ekim", "ikl-07"),
    ("teknoloji", "pilot/proje", "tek-07"),
    ("hayvancilik", "hayvan sayısı", "hay-11"),
)


def envanter_bagi(konu, neden):
    return next((g for k, ifade, g in ENVANTER_BAGI if k == konu and ifade in (neden or "")), None)


DDL = """
CREATE TABLE IF NOT EXISTS gorevler(
  gorev_id TEXT PRIMARY KEY, kaynak TEXT NOT NULL, kaynak_kimligi TEXT NOT NULL, konu TEXT NOT NULL, urun TEXT,
  kapsam TEXT NOT NULL, eksik TEXT NOT NULL, gerekce TEXT NOT NULL, oncelik TEXT NOT NULL, puan INTEGER NOT NULL,
  puan_bilesenleri TEXT NOT NULL, onerilen_kaynaklar TEXT NOT NULL DEFAULT '[]', denenen_kaynaklar TEXT NOT NULL DEFAULT '[]',
  basari_olcutu TEXT NOT NULL, envanter_bagi TEXT, talep INTEGER NOT NULL DEFAULT 1, talep_edenler TEXT NOT NULL DEFAULT '[]',
  durum TEXT NOT NULL DEFAULT 'pending', deneme INTEGER NOT NULL DEFAULT 0, sonraki_deneme TEXT, kilit_sahibi TEXT,
  kira_bitis TEXT, sonuc TEXT, dogrulama TEXT, olusturma TEXT NOT NULL, guncelleme TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS gorev_gecmisi(
  sira INTEGER PRIMARY KEY, gorev_id TEXT NOT NULL REFERENCES gorevler(gorev_id), onceki TEXT, sonraki TEXT NOT NULL,
  aktor TEXT NOT NULL, not_ TEXT, zaman TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS gorev_durum ON gorevler(durum, puan);
CREATE TABLE IF NOT EXISTS kosular(
  kosu_id TEXT PRIMARY KEY, soru_id TEXT NOT NULL, baslangic TEXT, sure_ms INTEGER, motorlar TEXT NOT NULL,
  eksik_sayisi INTEGER NOT NULL, kaydedilme TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS deneyim(
  sira INTEGER PRIMARY KEY, olay TEXT NOT NULL, gorev_id TEXT NOT NULL DEFAULT '', konu TEXT NOT NULL,
  kaynak TEXT NOT NULL, sonuc TEXT NOT NULL, neden TEXT, zaman TEXT NOT NULL, UNIQUE(olay, gorev_id, kaynak));
CREATE INDEX IF NOT EXISTS deneyim_gorev ON deneyim(gorev_id);
CREATE TABLE IF NOT EXISTS kesif(
  sira INTEGER PRIMARY KEY, gorev_id TEXT NOT NULL, saglayici TEXT NOT NULL, dil TEXT NOT NULL, sorgu TEXT NOT NULL,
  durum TEXT NOT NULL, sonuc_sayisi INTEGER NOT NULL, ilgili INTEGER NOT NULL, neden TEXT, zaman TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS kesif_adaylari(
  gorev_id TEXT NOT NULL, anahtar TEXT NOT NULL, baslik TEXT NOT NULL, yil INTEGER, dil TEXT, url TEXT,
  acik_erisim INTEGER, ulkeler TEXT NOT NULL, bulan TEXT NOT NULL, cozumler TEXT NOT NULL, zaman TEXT NOT NULL,
  PRIMARY KEY(gorev_id, anahtar));
"""

# Deneyim belleği (V7 CLC Aşama 3): hangi kaynak hangi eksik için denendi, sonuç ne oldu.
#   veri_yok  : yürütücü motoru kaynağa baktı, eksik bilgi orada yok (koşu kaydından)
#   basarisiz : görev denemesi bu kaynakla sonuç vermedi (`ilerlet(..., "retry", denenen_kaynaklar=...)`)
#   hata      : motor çalışırken hata verdi
#   basarili  : görev bu kaynakla doğrulandı ya da tamamlandı
#   aday      : çok dilli keşif ilgili yayın buldu (kanıt değil, inceleme bekler; ne başarı ne başarısızlık sayılır)
SONUCLAR = ("veri_yok", "basarisiz", "hata", "basarili", "aday")
BASARISIZ_SONUC = ("veri_yok", "basarisiz")
# Bir kaynak, aynı eksik ailesinde (görev + aynı envanter eksiğine bağlı görevler) en az bu kadar AYRI olayda
# sonuç vermemiş ve hiç başarılı olmamışsa planda "kaçınılacak" olur. Tek olay tesadüf sayılır.
KACIN_ESIK = 2
MOTOR_YOK = "(uzman motor yok)"


def _simdi(simdi=None):
    return (simdi or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _zaman(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


GUNDEM_SUTUNLARI = (("gundem_alani", "TEXT"), ("gundem_puani", "INTEGER NOT NULL DEFAULT 0"), ("program", "TEXT"))


def _goc(c):
    """Gündem sütunları (arastirma_gundemi): eski veritabanına bir kez eklenir; mevcut satırlar ve puanlar değişmez."""
    var = {r["name"] for r in c.execute("PRAGMA table_info(gorevler)")}
    for ad, tur in GUNDEM_SUTUNLARI:
        if ad not in var:
            try:
                c.execute(f"ALTER TABLE gorevler ADD COLUMN {ad} {tur}")
            except sqlite3.OperationalError:  # başka süreç aynı anda ekledi
                pass


@contextmanager
def baglan(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(path, timeout=20, isolation_level=None)
    c.row_factory = sqlite3.Row
    try:
        c.execute("PRAGMA foreign_keys=ON")
        c.executescript(DDL)
        _goc(c)
        c.execute("BEGIN IMMEDIATE")  # yazar kilidi: aynı görevi iki sahip alamaz
        yield c
        c.execute("COMMIT")
    except BaseException:
        if c.in_transaction:
            c.execute("ROLLBACK")
        raise
    finally:
        c.close()


def _kimlik(*parca):
    return hashlib.sha256(json.dumps(parca, ensure_ascii=False).encode()).hexdigest()[:16]


def puanla(oncelik, eksiklik, talep, konu, kaynak=None):
    """Öncelik puanı ve bileşenleri. Her bileşen kaynaktan gelir; ağırlıklar bu modülde sabittir."""
    b = {"envanter_onceligi": ONCELIK_TEMEL.get(oncelik, 0), "veri_eksikligi": EKSIKLIK.get(eksiklik, 0),
         "talep": min(TALEP_PUAN * max(talep - 1, 0), TALEP_UST),
         "sorun_odagi": SORUN_PUAN if kaynak == "sorun" else
         MALIYET_VERISI_PUAN if any(k in (konu or "").lower() for k in MALIYET_VERISI_KONU) else 0}
    return sum(b.values()), b


def envanter_gorevleri(kuyruk):
    """`knowledge.queue()` çıktısı → görev tanımları."""
    out = []
    for g in kuyruk:
        out.append({"gorev_id": "eks-" + g["id"], "kaynak": "envanter", "kaynak_kimligi": g["id"], "konu": g["hazine"],
                    "urun": None, "kapsam": "Türkiye", "eksik": g["konu"],
                    "gerekce": f"Bilgi hazinesi eksik envanteri ({g['hazine']}, {g['oncelik']}); sonraki adım: {g['sonraki_adim']}"
                               + (f"; tanım: {g['tanim']}; beklenen veri: {g['beklenen_veri']}" if g.get("tanim") else ""),
                    "oncelik": g["oncelik"], "eksiklik": g["durum"], "onerilen_kaynaklar": g.get("aday_kaynaklar") or [],
                    "basari_olcutu": g.get("kapanis_olcutu") or
                                     f"Kanıt sınıfı '{g['gereken_kanit_sinifi']}' olan kaynaklı kayıt ve eksik kapanışı "
                                     "(knowledge gap_closure)", "talep_eden": "envanter"})
    return out


def _arg_kimligi(e):
    return "arg-" + _kimlik(e.get("konu"), e.get("urun"), e.get("il"), e.get("neden") or "")


def _kaynak_adi(k):
    return k.get("ad") or k.get("dosya") or k.get("url") or "(adsız kaynak)"


def _surum(k):
    """Kaynağın içerik sürümü: dosya SHA-256'sı; yoksa kaynak kaydının (ad, adres, dönem, değer…) özeti."""
    return (k.get("sha256") or "")[:16] or _kimlik(json.dumps(k, ensure_ascii=False, sort_keys=True))


def kosu_kaydet(db, kayit, simdi=None):
    """Yürütücü koşusunu kalıcı deneyime yazar: koşu özeti ve her eksik için bakılan kaynaklar (`veri_yok`), hata veren
    motorlar (`hata`). Aynı koşu (yürütücü `gorev_id`) ikinci kez yazılmaz. Olay kaynağın içerik sürümüdür
    (`_surum`): değişmemiş veriyle tekrarlanan koşu, aynı gözlemi yeniden saymaz. Koşu kaydının yalnız sayımları ve
    kaynak adları saklanır; bulgu değerleri hazinede ve çıktı klasöründedir."""
    kid = kayit.get("gorev_id")
    if not kid:
        raise ValueError("kayıtta gorev_id yok")
    t = _simdi(simdi)
    sonuc = kayit.get("sonuc") or {}
    motorlar = sonuc.get("motorlar") or {}
    eks = (sonuc.get("eksikler") or {}).get("eksikler") or []
    gunluk = kayit.get("motor_gunlugu") or {}
    say = {"yeni_kosu": False, "veri_yok": 0, "hata": 0}
    with baglan(db) as c:
        if c.execute("SELECT 1 FROM kosular WHERE kosu_id=?", (kid,)).fetchone():
            return say
        c.execute("INSERT INTO kosular VALUES(?,?,?,?,?,?,?)",
                  (kid, (kayit.get("soru") or {}).get("id") or "", kayit.get("baslangic"), kayit.get("sure_ms"),
                   json.dumps(gunluk, ensure_ascii=False, sort_keys=True), len(eks), t))
        say["yeni_kosu"] = True
        for e in eks:
            konu = e.get("konu") or ""
            kaynaklar = {_kaynak_adi(k): _surum(k) for k in (motorlar.get(konu) or {}).get("kaynaklar") or []}
            for k, surum in (kaynaklar or {MOTOR_YOK: None}).items():
                # Olay = kaynağın içerik sürümü: aynı veriyle tekrarlanan koşu yeni kanıt değildir.
                olay = "veri:" + surum if surum else "kosu:" + kid
                n = c.execute("INSERT OR IGNORE INTO deneyim(olay,gorev_id,konu,kaynak,sonuc,neden,zaman) VALUES(?,?,?,?,?,?,?)",
                              (olay, _arg_kimligi(e), konu, k, "veri_yok", e.get("neden"), t)).rowcount
                say["veri_yok"] += n
        for m, g in sorted(gunluk.items()):
            if g.get("durum") != "tamam":
                c.execute("INSERT OR IGNORE INTO deneyim(olay,gorev_id,konu,kaynak,sonuc,neden,zaman) VALUES(?,?,?,?,?,?,?)",
                          ("kosu:" + kid, "", m, "motor:" + m, "hata", g.get("hata") or g.get("durum"), t))
                say["hata"] += 1
    return say


def _aile(c, r):
    """Görevin eksik ailesi: kendisi, bağlı olduğu envanter görevi ve aynı envanter eksiğine bağlı diğer görevler."""
    bag = r["envanter_bagi"] or (r["kaynak_kimligi"] if r["kaynak"] == "envanter" else None)
    if not bag:
        return [r["gorev_id"]]
    ids = [x[0] for x in c.execute("SELECT gorev_id FROM gorevler WHERE envanter_bagi=?", (bag,))]
    return sorted({r["gorev_id"], "eks-" + bag, *ids})


def _plan(c, r):
    aile = _aile(c, r)
    q = ",".join("?" * len(aile))
    kay = {}
    for kaynak, sonuc, olay in c.execute(f"SELECT kaynak, sonuc, olay FROM deneyim WHERE gorev_id IN ({q})", aile):
        d = kay.setdefault(kaynak, {"basarisiz_olay": set(), "basarili": 0, "hata": 0})
        if sonuc in BASARISIZ_SONUC:
            d["basarisiz_olay"].add(olay)
        elif sonuc == "basarili":
            d["basarili"] += 1
        else:
            d["hata"] += 1
    kacin = sorted(k for k, d in kay.items()
                   if not k.startswith("(") and d["basarili"] == 0 and len(d["basarisiz_olay"]) >= KACIN_ESIK)
    onerilen = [k for k in json.loads(r["onerilen_kaynaklar"]) if k not in kacin]
    return {"aile": aile, "kacinilacak": kacin, "onerilen": onerilen,
            "motor_yok": MOTOR_YOK in kay,
            "deneyim": {k: {"basarisiz": len(d["basarisiz_olay"]), "basarili": d["basarili"], "hata": d["hata"]}
                        for k, d in sorted(kay.items())},
            "kural": f"Aynı eksik ailesinde ≥{KACIN_ESIK} ayrı olayda sonuç vermeyen ve hiç başarılı olmayan kaynak "
                     "yeniden denenmez; yeni kaynak ya da yöntem gerekir."}


def eksik_deneyimi(db, eksikler):
    """Yürütücünün bu koşudaki eksikleri için ÖNCEKİ koşuların deneyimi (koşu yazılmadan önce okunur): eksik başına
    kaçınılacak kaynaklar ve kaynak başına geçmiş. Görev kuyruktaysa eksik ailesi planı (`_plan`), değilse yalnız o
    eksiğin (`arg-…`) deneyimi. Deneyimi olmayan eksik listede yer almaz."""
    out = {}
    with baglan(db) as c:
        for e in eksikler:
            gid = _arg_kimligi(e)
            r = c.execute("SELECT * FROM gorevler WHERE gorev_id=?", (gid,)).fetchone()
            if r:
                p = _plan(c, r)
            else:
                kay = {}
                for kaynak, sonuc, olay in c.execute("SELECT kaynak, sonuc, olay FROM deneyim WHERE gorev_id=?", (gid,)):
                    d = kay.setdefault(kaynak, {"basarisiz_olay": set(), "basarili": 0, "hata": 0})
                    if sonuc in BASARISIZ_SONUC:
                        d["basarisiz_olay"].add(olay)
                    elif sonuc == "basarili":
                        d["basarili"] += 1
                    else:
                        d["hata"] += 1
                p = {"kacinilacak": sorted(k for k, d in kay.items() if not k.startswith("(") and d["basarili"] == 0
                                           and len(d["basarisiz_olay"]) >= KACIN_ESIK),
                     "deneyim": {k: {"basarisiz": len(d["basarisiz_olay"]), "basarili": d["basarili"], "hata": d["hata"]}
                                 for k, d in sorted(kay.items())}}
            if p.get("deneyim"):
                out[gid] = {"konu": e.get("konu"), "urun": e.get("urun"), "il": e.get("il"),
                            "kacinilacak": p["kacinilacak"], "deneyim": p["deneyim"]}
    return out


def plan(db, gorev_id):
    """Görev için deneyime dayalı plan: kaçınılacak kaynaklar, kalan önerilen kaynaklar, kaynak başına geçmiş."""
    with baglan(db) as c:
        r = c.execute("SELECT * FROM gorevler WHERE gorev_id=?", (gorev_id,)).fetchone()
        if not r:
            raise ValueError(f"görev yok: {gorev_id}")
        return _plan(c, r)


KESIF_ADAY_UST = 30


def kesif_kaydet(db, gorev_id, sahip, sonuc, simdi=None):
    """Çok dilli keşif sonucunu (cozum_kesfi.kesfet) göreve yazar: her kaynak × dil denemesi (`kesif`), ilgili adaylar,
    deneyim (`aday` / `veri_yok` / `hata`) ve görevin denenen kaynakları. Görev: aday çözüm cümlesi varsa
    `processing` (inceleme bekler), yoksa `retry` (bekleme süresiyle yeniden denenir). Görev `sahip`te olmalıdır."""
    t = _simdi(simdi)
    ay = t[:7]
    with baglan(db) as c:
        r = c.execute("SELECT * FROM gorevler WHERE gorev_id=?", (gorev_id,)).fetchone()
        if not r:
            raise ValueError(f"görev yok: {gorev_id}")
        if r["durum"] not in CALISIYOR or r["kilit_sahibi"] != sahip:
            raise ValueError(f"görev {sahip} tarafından alınmış değil")
        for d in sonuc["denemeler"]:
            c.execute("INSERT INTO kesif(gorev_id,saglayici,dil,sorgu,durum,sonuc_sayisi,ilgili,neden,zaman) VALUES(?,?,?,?,?,?,?,?,?)",
                      (gorev_id, d["saglayici"], d["dil"], d["sorgu"], d["durum"], d["sayi"], d.get("ilgili", 0), d["neden"], t))
            sonuc_turu = "aday" if d.get("ilgili") else "veri_yok" if d["durum"] in ("sonuc_var", "sonuc_yok") else "hata"
            # Olay = sorgu × ay: aynı ay içinde tekrarlanan aynı arama yeni kanıt değildir.
            c.execute("INSERT OR IGNORE INTO deneyim(olay,gorev_id,konu,kaynak,sonuc,neden,zaman) VALUES(?,?,?,?,?,?,?)",
                      (f"kesif:{ay}:{_kimlik(d['sorgu'])}", gorev_id, r["konu"], f"{d['saglayici']}:{d['dil']}", sonuc_turu,
                       d["neden"] or d["durum"], t))
        for a in sonuc["adaylar"][:KESIF_ADAY_UST]:
            c.execute("INSERT OR REPLACE INTO kesif_adaylari VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                      (gorev_id, a["anahtar"], a["baslik"], a["yil"], a["dil"], a["url"], int(bool(a["acik_erisim"])),
                       json.dumps(a["ulkeler"]), json.dumps(a["bulan"]), json.dumps(a["cozumler"], ensure_ascii=False), t))
        denenen = json.loads(r["denenen_kaynaklar"])
        denenen += [k for k in dict.fromkeys(f"{d['saglayici']}:{d['dil']}" for d in sonuc["denemeler"]) if k not in denenen]
        c.execute("UPDATE gorevler SET denenen_kaynaklar=? WHERE gorev_id=?", (json.dumps(denenen, ensure_ascii=False), gorev_id))
    o = sonuc["ozet"]
    hedef = "processing" if o["cozum_cumlesi_olan"] else "retry"
    not_ = (f"çok dilli keşif: {o['deneme']} arama, {o['ilgili_yayin']} ilgili yayın, {o['cozum_cumlesi_olan']} aday çözümlü, "
            f"{o['erisilemedi']} erişilemedi")
    # Deneyim yukarıda kaynak × dil olarak yazıldı; ilerlet'e kaynak verilmez (çift sayım olmasın).
    durum_ = ilerlet(db, gorev_id, sahip, hedef, not_=not_, simdi=simdi)
    return {"durum": durum_, "deneme": o["deneme"], "aday": min(len(sonuc["adaylar"]), KESIF_ADAY_UST)}


def tum_sorunlar(dosya=SORUN_DOSYASI) -> list[dict]:
    """Editörün 31 sorunu ve sistemin haberlerden bulduğu yeni sorunlar (app/sorun_avcisi.py; BULUNAN_SORUNLAR ortam değişkeni)."""
    liste = json.loads(Path(dosya).read_text(encoding="utf-8"))["sorunlar"]
    ek = os.environ.get("BULUNAN_SORUNLAR")
    if ek and Path(ek).exists():
        var = {s["id"] for s in liste}
        liste += [s for s in json.loads(Path(ek).read_text(encoding="utf-8"))["sorunlar"] if s["id"] not in var]
    return liste


def sorun_gorevleri(simdi=None, dosya=SORUN_DOSYASI):
    """Çiftçi sorunları → "neden ve çözüm" görevleri. Ayda bir yeniden açılır ki yeni çözümler izlensin."""
    ay = (simdi or datetime.now(timezone.utc)).strftime("%Y%m")
    return [{"gorev_id": f"sor-{s['id']}-{ay}", "kaynak": "sorun", "kaynak_kimligi": s["id"], "konu": s["konu"],
             "urun": s["urun"], "kapsam": "Çukurova", "eksik": s["sorun"],
             "gerekce": "Nedenler: " + " ".join(s["neden_sorulari"]) + " Çözüm yönleri: " + "; ".join(s["cozum_yonleri"]),
             "oncelik": "P0", "eksiklik": "baslanmadi", "onerilen_kaynaklar": [], "talep_eden": "editor",
             "basari_olcutu": "Sorunun nedenini açıklayan ve denenmiş çözüm gösteren kaynaklı kayıt"}
            for s in tum_sorunlar(dosya)]


def yurutucu_gorevleri(kayit):
    """Araştırma yürütücüsü kaydının eksikleri → görev tanımları. Aynı (konu, ürün, il, neden) tek görevdir."""
    soru = kayit.get("soru") or {}
    sid = soru.get("id") or kayit.get("gorev_id", "soru")
    eks = ((kayit.get("sonuc") or {}).get("eksikler") or {}).get("eksikler") or []
    out = []
    for e in eks:
        konu, urun, il, neden = e.get("konu"), e.get("urun"), e.get("il"), e.get("neden") or ""
        motor = konu if konu in YURUTUCU_ONCELIK else None
        out.append({"gorev_id": _arg_kimligi(e), "kaynak": "arastirma",
                    "kaynak_kimligi": f"{konu}|{urun}|{il}", "konu": konu or "", "urun": urun, "kapsam": il or "Türkiye",
                    "eksik": neden, "gerekce": f"Araştırma sorusu '{sid}' bu bilgi olmadan tamamlanamadı ({konu})",
                    "oncelik": YURUTUCU_ONCELIK.get(motor, "P2") if motor else "P2", "eksiklik": "baslanmadi",
                    "onerilen_kaynaklar": [], "talep_eden": sid, "envanter_bagi": envanter_bagi(konu, neden),
                    "basari_olcutu": "Kaynaklı, doğrulanmış kayıt; aynı soru yeniden çalıştırıldığında bu eksik çıkmaz"})
    return out


def _yeniden_puanla(c):
    """Eski formülle (ekonomik_onem +10) puanlanmış açık görevleri yeni yöne göre bir kez yeniden puanlar."""
    for r in c.execute("SELECT gorev_id, oncelik, konu, eksik, kaynak, talep, puan_bilesenleri FROM gorevler "
                       "WHERE durum NOT IN ('completed','archived')").fetchall():
        eski = json.loads(r["puan_bilesenleri"] or "{}")
        if "ekonomik_onem" not in eski:
            continue
        eksiklik = next((k for k, v in EKSIKLIK.items() if v == eski.get("veri_eksikligi")), "kismi")
        oncelik = "P2" if r["kaynak"] == "arastirma" and r["konu"] == "ekonomi" else r["oncelik"]
        puan, b = puanla(oncelik, eksiklik, r["talep"], r["konu"] + " " + r["eksik"], r["kaynak"])
        c.execute("UPDATE gorevler SET oncelik=?, puan=?, puan_bilesenleri=? WHERE gorev_id=?",
                  (oncelik, puan, json.dumps(b), r["gorev_id"]))


def uret(db, tanimlar, simdi=None):
    """Görev tanımlarını kuyruğa ekler. Var olan görev yeniden açılmaz: yeni talep eden varsa talep artar ve puan
    yenilenir. Dönüş: {'yeni': n, 'talep_artti': n, 'ayni': n}."""
    t = _simdi(simdi)
    say = {"yeni": 0, "talep_artti": 0, "ayni": 0, "envanter_talebi": 0}

    def talep_ekle(c, gid, eden, eksiklik):
        r = c.execute("SELECT talep_edenler, oncelik, konu, eksik, kaynak FROM gorevler WHERE gorev_id=?", (gid,)).fetchone()
        if not r:
            return None
        edenler = json.loads(r["talep_edenler"])
        if eden in edenler:
            return False
        edenler.append(eden)
        puan, b = puanla(r["oncelik"], eksiklik, len(edenler), r["konu"] + " " + r["eksik"], r["kaynak"])
        c.execute("UPDATE gorevler SET talep=?, talep_edenler=?, puan=?, puan_bilesenleri=?, guncelleme=? WHERE gorev_id=?",
                  (len(edenler), json.dumps(edenler, ensure_ascii=False), puan, json.dumps(b), t, gid))
        return True

    with baglan(db) as c:
        gundem_doldur(c)
        _yeniden_puanla(c)
        # envanter görevleri önce: yürütücü eksikleri onlara bağlanır
        for d in sorted(tanimlar, key=lambda d: d["kaynak"] != "envanter"):
            bag = d.get("envanter_bagi")
            if bag:
                env = c.execute("SELECT puan_bilesenleri FROM gorevler WHERE gorev_id=?", ("eks-" + bag,)).fetchone()
                if env:
                    eksiklik = next((k for k, v in EKSIKLIK.items()
                                     if v == json.loads(env["puan_bilesenleri"])["veri_eksikligi"]), "kismi")
                    if talep_ekle(c, "eks-" + bag, d["talep_eden"], eksiklik):
                        say["envanter_talebi"] += 1
            r = c.execute("SELECT 1 FROM gorevler WHERE gorev_id=?", (d["gorev_id"],)).fetchone()
            if r:
                say["talep_artti" if talep_ekle(c, d["gorev_id"], d["talep_eden"], d["eksiklik"]) else "ayni"] += 1
                continue
            puan, b = puanla(d["oncelik"], d["eksiklik"], 1, d["konu"] + " " + d["eksik"], d["kaynak"])
            c.execute("INSERT INTO gorevler(gorev_id,kaynak,kaynak_kimligi,konu,urun,kapsam,eksik,gerekce,oncelik,puan,"
                      "puan_bilesenleri,onerilen_kaynaklar,basari_olcutu,envanter_bagi,talep_edenler,olusturma,guncelleme,"
                      "gundem_alani,gundem_puani,program) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (d["gorev_id"], d["kaynak"], d["kaynak_kimligi"], d["konu"], d["urun"], d["kapsam"], d["eksik"],
                       d["gerekce"], d["oncelik"], puan, json.dumps(b), json.dumps(d["onerilen_kaynaklar"], ensure_ascii=False),
                       d["basari_olcutu"], d.get("envanter_bagi"), json.dumps([d["talep_eden"]], ensure_ascii=False), t, t,
                       *_gundem(d)))
            c.execute("INSERT INTO gorev_gecmisi(gorev_id,onceki,sonraki,aktor,not_,zaman) VALUES(?,?,?,?,?,?)",
                      (d["gorev_id"], None, "pending", "uret", d["kaynak"], t))
            say["yeni"] += 1
    return say


def _gundem(d):
    """(alan etiketi, gündem puanı, program). Etiket daima sabit listeden: alan kimliği, 'diger' ya da 'belirsiz' (asla boş)."""
    g = gundem.siniflandir(d["konu"], d["eksik"])
    return (gundem.alan_etiketi(d["konu"], d["eksik"]), g["gundem_puani"], g["program"])


def gundem_doldur(c):
    """Gündem sütunu boş (NULL) eski görevleri bir kez sınıflandırır; puan ve puan_bilesenleri'ne dokunmaz."""
    for r in c.execute("SELECT gorev_id, konu, eksik FROM gorevler WHERE gundem_alani IS NULL OR gundem_alani = ''").fetchall():
        c.execute("UPDATE gorevler SET gundem_alani=?, gundem_puani=?, program=? WHERE gorev_id=?",
                  (*_gundem(r), r["gorev_id"]))


def al(db, sahip, simdi=None, kira_dk=KIRA_DK, konu=None, program=None):
    """En yüksek puanlı alınabilir görevi `sahip`e kiralar (researching). Kirası dolmuş çalışan görev de alınabilir
    (sahibi düşmüş sayılır). Alınacak görev yoksa None.

    Keşfi bitmiş, çözüm adayı kaydedilmiş görev (kesif_adaylari) yarım kalmış iş değildir: COZUM_BEKLEME_GUN boyunca yeniden verilmez.
    22 Aralık 2026: 60 dakika sonra yine en yüksek puanla başa geçiyor, her döngü aynı birkaç görev araştırılıyordu."""
    if not sahip.strip():
        raise ValueError("sahip gerekli")
    now = simdi or datetime.now(timezone.utc)
    t = _simdi(now)
    with baglan(db) as c:
        q = ("SELECT * FROM gorevler WHERE ((durum IN ('pending','retry') AND (sonraki_deneme IS NULL OR sonraki_deneme<=?)) "
             "OR (durum IN ('researching','processing','verifying') AND kira_bitis<=? AND NOT (durum='processing' AND EXISTS("
             "SELECT 1 FROM kesif_adaylari a WHERE a.gorev_id=gorevler.gorev_id AND a.cozumler<>'[]' AND a.zaman>?))))")
        p = [t, t, _simdi(now - timedelta(days=COZUM_BEKLEME_GUN))]
        if konu:
            q += " AND konu=?"
            p.append(konu)
        if program:
            q += " AND program=?"
            p.append(program)
        # Sıra: önce öncelik puanı (değişmedi); eşit puanda gündem alan ağırlığı; sonra eski ölçütler.
        r = c.execute(q + " ORDER BY puan DESC, COALESCE(gundem_puani,0) DESC, olusturma, gorev_id LIMIT 1", p).fetchone()
        if not r:
            return None
        devralma = r["durum"] in CALISIYOR
        bitis = _simdi(now + timedelta(minutes=kira_dk))
        c.execute("UPDATE gorevler SET durum='researching', kilit_sahibi=?, kira_bitis=?, guncelleme=? WHERE gorev_id=?",
                  (sahip, bitis, t, r["gorev_id"]))
        c.execute("INSERT INTO gorev_gecmisi(gorev_id,onceki,sonraki,aktor,not_,zaman) VALUES(?,?,?,?,?,?)",
                  (r["gorev_id"], r["durum"], "researching", sahip,
                   f"kira süresi dolmuş görev devralındı (önceki sahip {r['kilit_sahibi']})" if devralma else "alındı", t))
        g = c.execute("SELECT * FROM gorevler WHERE gorev_id=?", (r["gorev_id"],)).fetchone()
        return {**dict(g), "plan": _plan(c, g)}


def ilerlet(db, gorev_id, sahip, durum, not_="", denenen_kaynaklar=(), sonuc=None, dogrulama=None, simdi=None):
    """Durum geçişi. Çalışan görevi yalnız kira sahibi ilerletebilir. `retry` deneme sayısını artırır ve bekleme süresi
    koyar; EN_COK_DENEME'ye ulaşan görev `blocked` olur. Denenen kaynaklar göreve eklenir (tekrarsız)."""
    if durum not in DURUMLAR:
        raise ValueError(f"bilinmeyen durum: {durum}")
    now = simdi or datetime.now(timezone.utc)
    t = _simdi(now)
    with baglan(db) as c:
        r = c.execute("SELECT * FROM gorevler WHERE gorev_id=?", (gorev_id,)).fetchone()
        if not r:
            raise ValueError(f"görev yok: {gorev_id}")
        if r["durum"] in CALISIYOR and r["kilit_sahibi"] != sahip:
            raise ValueError(f"görev başka sahipte: {r['kilit_sahibi']}")
        if durum not in GECIS[r["durum"]]:
            raise ValueError(f"geçersiz geçiş: {r['durum']} → {durum}")
        if durum in ("validated", "completed") and not (dogrulama or r["dogrulama"]):
            raise ValueError("doğrulanmış/tamamlanmış görev doğrulama kanıtı ister")
        deneme, sonraki = r["deneme"], r["sonraki_deneme"]
        hedef = durum
        if durum == "retry":
            deneme += 1
            if deneme >= EN_COK_DENEME:
                hedef = "blocked"
                not_ = f"{not_} — {deneme} başarısız deneme; editör kararı bekliyor".strip(" —")
            else:
                sonraki = _simdi(now + timedelta(hours=min(2 ** (deneme - 1), BEKLEME_UST_H)))
        denenen = json.loads(r["denenen_kaynaklar"])
        denenen += [k for k in denenen_kaynaklar if k not in denenen]
        tut = hedef in CALISIYOR
        c.execute("UPDATE gorevler SET durum=?, deneme=?, sonraki_deneme=?, denenen_kaynaklar=?, sonuc=COALESCE(?,sonuc), "
                  "dogrulama=COALESCE(?,dogrulama), kilit_sahibi=?, kira_bitis=?, guncelleme=? WHERE gorev_id=?",
                  (hedef, deneme, sonraki, json.dumps(denenen, ensure_ascii=False),
                   json.dumps(sonuc, ensure_ascii=False) if sonuc is not None else None,
                   json.dumps(dogrulama, ensure_ascii=False) if dogrulama is not None else None,
                   r["kilit_sahibi"] if tut else None, r["kira_bitis"] if tut else None, t, gorev_id))
        c.execute("INSERT INTO gorev_gecmisi(gorev_id,onceki,sonraki,aktor,not_,zaman) VALUES(?,?,?,?,?,?)",
                  (gorev_id, r["durum"], hedef, sahip, not_, t))
        sonuc_turu = "basarisiz" if durum == "retry" else "basarili" if hedef in ("validated", "completed") else None
        if sonuc_turu:
            olay = f"deneme:{deneme}" if sonuc_turu == "basarisiz" else f"dogrulama:{hedef}"
            for k in dict.fromkeys(denenen_kaynaklar):
                c.execute("INSERT OR IGNORE INTO deneyim(olay,gorev_id,konu,kaynak,sonuc,neden,zaman) VALUES(?,?,?,?,?,?,?)",
                          (olay, gorev_id, r["konu"], k, sonuc_turu, not_, t))
        return hedef


def durum(db):
    """Kuyruk özeti: durum, öncelik ve kaynak başına sayım; en yüksek puanlı 10 açık görev."""
    with baglan(db) as c:
        say = {r[0]: r[1] for r in c.execute("SELECT durum, count(*) FROM gorevler GROUP BY 1")}
        onc = {r[0]: r[1] for r in c.execute("SELECT oncelik, count(*) FROM gorevler WHERE durum NOT IN ('completed','archived') "
                                             "GROUP BY 1")}
        kay = {r[0]: r[1] for r in c.execute("SELECT kaynak, count(*) FROM gorevler GROUP BY 1")}
        ust = [dict(r) for r in c.execute(
            "SELECT gorev_id, puan, oncelik, konu, urun, kapsam, talep, substr(eksik,1,120) AS eksik FROM gorevler "
            "WHERE durum IN ('pending','retry') ORDER BY puan DESC, olusturma, gorev_id LIMIT 10")]
        kosu = c.execute("SELECT count(*), count(DISTINCT soru_id) FROM kosular").fetchone()
        den = {r[0]: r[1] for r in c.execute("SELECT sonuc, count(*) FROM deneyim GROUP BY 1")}
        tekrar = [dict(r) for r in c.execute(
            "SELECT konu, kaynak, count(DISTINCT olay) AS olay, count(DISTINCT gorev_id) AS gorev FROM deneyim "
            "WHERE sonuc IN ('veri_yok','basarisiz') AND kaynak NOT LIKE '(%' GROUP BY 1, 2 HAVING count(DISTINCT olay)>=? "
            "ORDER BY olay DESC, gorev DESC, konu, kaynak LIMIT 10", (KACIN_ESIK,))]
    return {"durum": say, "acik_oncelik": onc, "kaynak": kay, "gundem_alani": alan_dagilimi(db), "en_oncelikli": ust,
            "deneyim": {"kosu": kosu[0], "soru": kosu[1], "sonuc": den, "tekrar_eden_basarisizlik": tekrar}}


def alan_dagilimi(db, bas=None, bit=None):
    """Gündem alanı sayımı (yalnız okuma). bas ve bit (UTC, '%Y-%m-%dT%H:%M:%SZ') verilirse o penceredeki alınan görevler
    (gorev_gecmisi sonraki='researching'), verilmezse bütün görevler. Her etiket (beş alan, diger, belirsiz) daima yer
    alır; 'belirsiz' ayrı sayılır. Alan sütunu olmayan eski veritabanında satırlar 'belirsiz' sayılır."""
    say = dict.fromkeys(gundem.etiketler(), 0)
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        sutun = {r[1] for r in c.execute("PRAGMA table_info(gorevler)")}
        et = "g.gundem_alani" if "gundem_alani" in sutun else "NULL"
        if bas and bit:
            sorgu = (f"SELECT {et}, count(DISTINCT h.gorev_id) FROM gorev_gecmisi h JOIN gorevler g ON g.gorev_id=h.gorev_id "
                     "WHERE h.sonraki='researching' AND h.zaman>=? AND h.zaman<? GROUP BY 1")
            satirlar = c.execute(sorgu, (bas, bit)).fetchall()
        else:
            satirlar = c.execute(f"SELECT {et}, count(*) FROM gorevler g GROUP BY 1").fetchall()
        c.close()
    except sqlite3.Error:
        return None
    for alan, n in satirlar:
        say[alan if alan in say else gundem.ETIKET_BELIRSIZ] += n
    return say


def gecmis(db, gorev_id):
    with baglan(db) as c:
        return [dict(r) for r in c.execute("SELECT onceki, sonraki, aktor, not_, zaman FROM gorev_gecmisi WHERE gorev_id=? "
                                           "ORDER BY sira", (gorev_id,))]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    alt = p.add_subparsers(dest="komut", required=True)
    u = alt.add_parser("uret")
    u.add_argument("--db", required=True)
    u.add_argument("--kayit", nargs="*", default=[], help="arastirma_yurutucu kayit.json dosyaları")
    u.add_argument("--envanter-yok", action="store_true", help="bilgi hazinesi eksik envanterini katma")
    d = alt.add_parser("durum")
    d.add_argument("--db", required=True)
    pl = alt.add_parser("plan")
    pl.add_argument("--db", required=True)
    pl.add_argument("--gorev", required=True)
    a = p.parse_args(argv)
    if a.komut == "uret":
        tanim = sorun_gorevleri()
        if not a.envanter_yok:
            from app import knowledge
            tanim += envanter_gorevleri(knowledge.queue())
        kayitlar = [json.loads(Path(k).read_text(encoding="utf-8")) for k in a.kayit]
        for k in kayitlar:
            tanim += yurutucu_gorevleri(k)
        print("KUYRUK", json.dumps(uret(a.db, tanim), ensure_ascii=False))
        kos = [kosu_kaydet(a.db, k) for k in kayitlar]
        print("DENEYIM", json.dumps({"yeni_kosu": sum(k["yeni_kosu"] for k in kos), "veri_yok": sum(k["veri_yok"] for k in kos),
                                     "hata": sum(k["hata"] for k in kos)}, ensure_ascii=False))
    elif a.komut == "plan":
        print(json.dumps(plan(a.db, a.gorev), ensure_ascii=False, indent=1))
        return 0
    print(json.dumps(durum(a.db), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
