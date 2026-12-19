"""Kayıt kimliği, sürüm 2: üç olayın ayrı kimlik ve ilişki kuralları (issue #511).

Bu modül ortak_sinif._kararli_anahtar'ı DEĞİŞTİRMEZ. Mevcut üretim davranışı aynen kalır; yeni tasarım yalnız
ortak_sinif.calistir(..., kimlik=KimlikKatmani()) ile açıkça istendiğinde, ayrı test veritabanında devreye girer.

Üç olay:
  haber_gorulmesi  — aynı haberin farklı tarihlerde görülmesi (intake_sightings). Haber kimliği (identity+digest)
                     korunur; her görülme tarihi gorulme_gecmisi tablosunda ayrı olay olarak saklanır. Yeni bilgi
                     kaydı ya da sürüm açılmaz.
  farkli_aday      — aynı boşluğa bağlı farklı adaylar (turkey_candidates, world_candidates). Kimlik gap_id + url:
                     her aday kendi kaydıdır; aynı boşluğun adayları birleşmez.
  birebir_tekrar   — aynı kaydın birebir aynı içerikle yeniden gelmesi (her tablo). Yeni kayıt/sürüm açılmaz;
                     geliş sayısı ve geliş geçmişi gelis_gecmisi tablosunda izlenir.

Eski→yeni anahtar eşlemesi anahtar_eslesme tablosunda kalıcıdır. Bir eski anahtar birden çok yeni anahtara
karşılık geliyorsa (eski tasarımda birleşmiş adaylar) otomatik karar verilmez: eslesme_inceleme'ye yazılır.

Geçiş ve uyumluluk (güncel main üzerine taşınan tasarım):
  - Tablo kuralları config/sinif_sozlugu.json içindeki isteğe bağlı "kayit_kimligi" sözleşmesinden okunur
    (sozluk_kurallari); KURAL yerleşik varsayılandır ve sözlükle farkı testte yakalanır.
  - Yeni anahtar bileşenlerinde "%" → "%25", "|" → "%7C" kaçışı yapılır (tersinir: kacis_coz).
  - "anahtar" alanı olmayan ham kayıtta kayit_hazirla ile aynı yedek kural uygulanır (kimlik_yedek_anahtar sayacı).
  - inceleme_eslesme: eski ve yeni inceleme kuyruğu satırlarını yalnız ilişkilendirir; karar aktarmaz.
  - gelis_ozeti: koşu sayısıyla büyümeyen kalıcı geliş özeti; gelis_gecmisi bakim_gelis_gecmisi ile son "tut"
    koşuya indirilebilir (yalnız türetilmiş ayrıntı; özet ve diğer tablolar korunur).
"""
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from app import ortak_sinif as o

V2_KATMAN = "Ortak orchestrator"  # ortak sınıflandırma hizmetinin parçası (ortak_sinif ile aynı katman)
KIMLIK_SURUMU = 2

KURAL = {
    "intake_sightings": {"olay": "haber_gorulmesi", "kimlik": ("identity", "digest"), "gorulme": "observed"},
    "turkey_candidates": {"olay": "farkli_aday", "kimlik": ("gap_id", "url")},
    "world_candidates": {"olay": "farkli_aday", "kimlik": ("gap_id", "url")},
}
SOZLUK_YOLU = o.ROOT / "config" / "sinif_sozlugu.json"


def sozluk_kurallari(yol=None):
    """config/sinif_sozlugu.json → tablo başına kayit_kimligi sözleşmesi (KURAL ile aynı biçimde).
    Sözleşme yoksa boş sözlük döner; dosya okunamazsa hata yükselir (sessiz varsayılan yok)."""
    veri = json.loads(Path(yol or SOZLUK_YOLU).read_text(encoding="utf-8"))
    kurallar = {}
    for tablo, t in (veri.get("tablolar") or {}).items():
        kk = t.get("kayit_kimligi")
        if not kk:
            continue
        kural = {"olay": kk["olay"], "kimlik": tuple(kk.get("alanlar") or ())}
        if kk.get("gorulme"):
            kural["gorulme"] = kk["gorulme"]
        kurallar[tablo] = kural
    return kurallar


def sozluk_farklari(yol=None):
    """Yerleşik KURAL ile sözlük sözleşmesi arasındaki farklar (boş liste = uyumlu)."""
    sozluk = sozluk_kurallari(yol)
    fark = []
    for tablo in sorted(set(KURAL) | set(sozluk)):
        if KURAL.get(tablo) != sozluk.get(tablo):
            fark.append({"tablo": tablo, "kod": KURAL.get(tablo), "sozluk": sozluk.get(tablo)})
    return fark


def kacis(deger):
    """Ayraç belirsizliğini önler: % → %25, | → %7C. | ve % içermeyen değer aynen kalır."""
    return str(deger).replace("%", "%25").replace("|", "%7C")


def kacis_coz(deger):
    """kacis'in tersi."""
    return str(deger).replace("%7C", "|").replace("%25", "%")

SEMA_KIMLIK = """
CREATE TABLE IF NOT EXISTS anahtar_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT, depo TEXT, olay TEXT,
  kimlik_surumu INTEGER, ilk_kosu TEXT, PRIMARY KEY (eski_anahtar, yeni_anahtar));
CREATE TABLE IF NOT EXISTS eslesme_inceleme (eski_anahtar TEXT PRIMARY KEY, yeni_anahtar_sayisi INTEGER,
  yeni_anahtarlar TEXT, durum TEXT, kosu TEXT);
CREATE TABLE IF NOT EXISTS gorulme_gecmisi (anahtar TEXT, gorulme TEXT, olay TEXT, ilk_kosu TEXT,
  PRIMARY KEY (anahtar, gorulme));
CREATE TABLE IF NOT EXISTS gelis_gecmisi (anahtar TEXT, kayit_ozeti TEXT, kosu TEXT, adet INTEGER, tarih TEXT,
  PRIMARY KEY (anahtar, kayit_ozeti, kosu));
CREATE TABLE IF NOT EXISTS gelis_ozeti (anahtar TEXT, kayit_ozeti TEXT, gelis INTEGER, kosu_sayisi INTEGER,
  ilk_kosu TEXT, son_kosu TEXT, PRIMARY KEY (anahtar, kayit_ozeti));
CREATE TABLE IF NOT EXISTS gelis_kosulari (sira INTEGER PRIMARY KEY AUTOINCREMENT, kosu TEXT UNIQUE, tarih TEXT,
  budandi INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS gelis_budanan (anahtar TEXT, kayit_ozeti TEXT, gelis INTEGER, kosu_sayisi INTEGER,
  PRIMARY KEY (anahtar, kayit_ozeti));
CREATE TABLE IF NOT EXISTS inceleme_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT, eski_durum TEXT, yeni_durum TEXT,
  karar_aktarildi INTEGER NOT NULL DEFAULT 0, ilk_kosu TEXT, PRIMARY KEY (eski_anahtar, yeni_anahtar));
"""

# Geliş sayacı kalıcı özetten okunur: gelis_gecmisi bakımla budansa da sayaç değişmez. Özet öncesi yazılmış
# veritabanında özette bulunmayan çiftler gelis_gecmisi'nden okunur.
GELIS_SAYACI = """
CREATE VIEW gelis_sayaci AS
  SELECT anahtar, kayit_ozeti, gelis, kosu_sayisi, ilk_kosu, son_kosu FROM gelis_ozeti
  UNION ALL
  SELECT anahtar, kayit_ozeti, SUM(adet), COUNT(*), MIN(kosu), MAX(kosu) FROM gelis_gecmisi g
   WHERE NOT EXISTS (SELECT 1 FROM gelis_ozeti z WHERE z.anahtar = g.anahtar AND z.kayit_ozeti = g.kayit_ozeti)
   GROUP BY anahtar, kayit_ozeti;
"""


def sema_kur(con):
    """Kimlik tablolarını kurar (açık işlem içinde; executescript kullanılmaz)."""
    for komut in SEMA_KIMLIK.split(";"):
        if komut.strip():
            con.execute(komut)
    con.execute("DROP VIEW IF EXISTS gelis_sayaci")
    con.execute(GELIS_SAYACI)
    # Özet öncesi yazılmış gelis_gecmisi varsa özet ve koşu listesi ondan bir kez türetilir.
    if con.execute("SELECT COUNT(*) FROM gelis_ozeti").fetchone()[0] == 0:
        con.execute("INSERT INTO gelis_ozeti SELECT anahtar, kayit_ozeti, SUM(adet), COUNT(*), MIN(kosu), MAX(kosu) "
                    "FROM gelis_gecmisi GROUP BY anahtar, kayit_ozeti")
    con.execute("INSERT OR IGNORE INTO gelis_kosulari (kosu, tarih) SELECT kosu, MIN(tarih) FROM gelis_gecmisi "
                "GROUP BY kosu ORDER BY MIN(tarih), kosu")


def _depo(ham):
    return str(ham.get("depo")).split(":")[0]


def _eski(ham, sayac=None):
    """Eski (v1) anahtar. Kayıtta anahtar yoksa kayit_hazirla ile aynı yedek kural: payload içindeki
    anahtar/key/id/kimlik, hiçbiri yoksa içerik özeti. Böyle ham JSONL kaydı KeyError ile düşmez."""
    if ham.get("_eski_anahtar"):
        return str(ham["_eski_anahtar"])
    if ham.get("anahtar") not in (None, ""):
        return str(ham["anahtar"])
    if sayac is not None:
        sayac["kimlik_yedek_anahtar"] += 1
    return o.kayit_hazirla(ham)["anahtar"]


def yeni_anahtar(depo, ham):
    """(tablo, ham) → yeni anahtar. Kuralı olmayan tabloda eski anahtar aynen kalır. Aynı girdiye her zaman aynı
    sonuç; zaten yeni anahtar taşıyan kayda yeniden uygulanması sonucu değiştirmez (_eski_anahtar esas alınır)."""
    kural = KURAL.get(depo)
    if not kural or kural["olay"] == "haber_gorulmesi":
        return _eski(ham)  # haber kimliği (identity:digest) mevcut anahtarda zaten korunuyor; görülme ayrı olay
    alanlar = [ham.get(a) for a in kural["kimlik"]]
    if any(v in (None, "") for v in alanlar):
        return _eski(ham)  # kimlik alanı eksikse tahmin edilmez; mevcut anahtar korunur
    return f"{depo}|" + "|".join(kacis(v) for v in alanlar)


def kayit_ozeti(ham):
    """Birebir tekrar tespiti: iç alanlar (alt çizgiyle başlayan, anahtar, eski karar) dışındaki tüm içerik."""
    d = {k: v for k, v in ham.items() if not str(k).startswith("_") and k not in ("anahtar", "eski")}
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str, ensure_ascii=False).encode()).hexdigest()[:24]


class KimlikKatmani:
    """Geçiş katmanı: kayıt akışına yeni anahtarı uygular, olayları toplar, tek işlemde test veritabanına yazar.
    Akış değiştirilmez; her kayıt bir kez geçer. Kayıt düşürmez, kayıt üretmez."""

    surum = KIMLIK_SURUMU

    def __init__(self, anahtar_fn=yeni_anahtar):
        self.anahtar_fn = anahtar_fn
        self.eslesme = {}            # (eski, yeni) → (depo, olay)
        self.gorulme = {}            # (anahtar, gorulme) → olay
        self.gelis = Counter()       # (anahtar, kayit_ozeti) → bu koşudaki geliş
        self.kayit = 0
        self.yedek = Counter()

    def uygula(self, kayitlar):
        for ham in kayitlar:
            depo = _depo(ham)
            eski = _eski(ham, self.yedek)
            if ham.get("anahtar") in (None, "") and "_eski_anahtar" not in ham:
                ham = dict(ham, anahtar=eski)  # sonraki aşamalar anahtarı aynı yedek kuraldan görür
            yeni = self.anahtar_fn(depo, ham)
            kural = KURAL.get(depo) or {}
            olay = kural.get("olay", "kayit")
            ham = dict(ham, _eski_anahtar=eski, anahtar=yeni, _kimlik_surumu=self.surum)
            self.eslesme.setdefault((eski, yeni), (depo, olay))
            if kural.get("gorulme") and ham.get(kural["gorulme"]) not in (None, ""):
                self.gorulme.setdefault((yeni, str(ham[kural["gorulme"]])), olay)
            self.gelis[(yeni, kayit_ozeti(ham))] += 1
            self.kayit += 1
            yield ham

    def kaydet(self, depo, kosu, zaman):
        """Olaylar tek işlemde. Aynı koşu etiketiyle yeniden çalıştırma geliş sayısını ikiye katlamaz (koşu başına
        tek satır, üzerine yazılır); eşleme ve görülme yalnız eklenir, silinmez. gelis_ozeti her koşuda aynı işlemde
        güncellenir: satır sayısı (anahtar, kayıt özeti) çifti sayısıdır, koşu sayısıyla büyümez."""
        def yaz(con):
            sema_kur(con)
            once = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("anahtar_eslesme", "gorulme_gecmisi", "gelis_gecmisi", "gelis_ozeti")}
            con.executemany("INSERT OR IGNORE INTO anahtar_eslesme VALUES (?,?,?,?,?,?)",
                            [(e, y, d, ol, self.surum, kosu) for (e, y), (d, ol) in self.eslesme.items()])
            con.executemany("INSERT OR IGNORE INTO gorulme_gecmisi VALUES (?,?,?,?)",
                            [(a, g, ol, kosu) for (a, g), ol in self.gorulme.items()])
            _gelis_yaz(con, kosu, zaman, self.gelis)
            coklu = con.execute("SELECT eski_anahtar, COUNT(*), group_concat(yeni_anahtar, ' ; ') FROM anahtar_eslesme "
                                "GROUP BY eski_anahtar HAVING COUNT(*) > 1").fetchall()
            con.executemany("INSERT INTO eslesme_inceleme VALUES (?,?,?,'inceleme_otomatik_birlestirme_yok',?) "
                            "ON CONFLICT(eski_anahtar) DO UPDATE SET yeni_anahtar_sayisi=excluded.yeni_anahtar_sayisi, "
                            "yeni_anahtarlar=excluded.yeni_anahtarlar",
                            [(e, n, y, kosu) for e, n, y in coklu])
            sonra = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in once}
            return {"kimlik_surumu": self.surum, "kayit": self.kayit, "eslesme_cifti": len(self.eslesme),
                    "degisen_anahtarli_kayit_cifti": sum(1 for e, y in self.eslesme if e != y),
                    "gorulme": len(self.gorulme), "gelis_cifti": len(self.gelis),
                    "birebir_tekrar_bu_kosuda": sum(n - 1 for n in self.gelis.values() if n > 1),
                    "inceleme_eski_anahtar": len(coklu), "kimlik_yedek_anahtar": self.yedek["kimlik_yedek_anahtar"],
                    "gelis_mutabakati": gelis_mutabakati(con),
                    "tablo_artisi": {t: sonra[t] - once[t] for t in once}}
        return depo.islem(yaz)


def _gelis_yaz(con, kosu, zaman, gelis):
    """gelis_gecmisi (koşu başına satır) ve gelis_ozeti (kalıcı toplam) aynı işlemde yazılır.

    - Koşu bu etiketle daha önce yazılmışsa ve ayrıntısı duruyorsa: özet fark kadar düzeltilir (ikiye katlanmaz).
    - Koşu yeni ise: özete eklenir, koşu sayısı +1.
    - Ayrıntısı bakımla budanmış bir koşu aynı etiketle yeniden gelirse özete yeniden eklenmez; budanan pay
      gelis_budanan'dan düşülür ve yeni ayrıntı yazılır (sayaç korunur)."""
    kayitli = con.execute("SELECT budandi FROM gelis_kosulari WHERE kosu=?", (kosu,)).fetchone()
    if kayitli is None:
        con.execute("INSERT INTO gelis_kosulari (kosu, tarih, budandi) VALUES (?,?,0)", (kosu, zaman))
        budanmis = False
    else:
        budanmis = bool(kayitli[0])
        con.execute("UPDATE gelis_kosulari SET budandi=0 WHERE kosu=?", (kosu,))
    mevcut = {(a, oz): n for a, oz, n in con.execute(
        "SELECT anahtar, kayit_ozeti, adet FROM gelis_gecmisi WHERE kosu=?", (kosu,))}
    budanan = {(a, oz): (g, k) for a, oz, g, k in con.execute(
        "SELECT anahtar, kayit_ozeti, gelis, kosu_sayisi FROM gelis_budanan")} if budanmis else {}
    ozet_guncelle, budanan_guncelle = [], []
    for (a, oz), n in gelis.items():
        if (a, oz) in mevcut:
            fark = n - mevcut[(a, oz)]
            if fark:
                con.execute("UPDATE gelis_ozeti SET gelis=gelis+? WHERE anahtar=? AND kayit_ozeti=?", (fark, a, oz))
            continue
        if budanmis:
            g, k = budanan.get((a, oz), (0, 0))
            if k > 0:  # bu çift budanan koşuda vardı: toplam özette zaten sayılı
                budanan_guncelle.append((a, oz, g - min(g, n), k - 1))
                continue
        ozet_guncelle.append((a, oz, n, kosu))
    for a, oz, n, k in ozet_guncelle:
        con.execute("INSERT INTO gelis_ozeti VALUES (?,?,?,1,?,?) ON CONFLICT(anahtar, kayit_ozeti) DO UPDATE SET "
                    "gelis=gelis+excluded.gelis, kosu_sayisi=kosu_sayisi+1, son_kosu=excluded.son_kosu", (a, oz, n, k, k))
    for a, oz, g, k in budanan_guncelle:
        if k <= 0:
            con.execute("DELETE FROM gelis_budanan WHERE anahtar=? AND kayit_ozeti=?", (a, oz))
        else:
            con.execute("UPDATE gelis_budanan SET gelis=?, kosu_sayisi=? WHERE anahtar=? AND kayit_ozeti=?", (g, k, a, oz))
    con.executemany("INSERT INTO gelis_gecmisi VALUES (?,?,?,?,?) ON CONFLICT(anahtar, kayit_ozeti, kosu) "
                    "DO UPDATE SET adet=excluded.adet, tarih=excluded.tarih",
                    [(a, oz, kosu, n, zaman) for (a, oz), n in gelis.items()])


def gelis_mutabakati(con):
    """gelis_ozeti = kalan gelis_gecmisi + budanan ayrıntı (geliş ve koşu sayısı bazında). True/False."""
    ozet = {(a, oz): (g, k) for a, oz, g, k in con.execute(
        "SELECT anahtar, kayit_ozeti, gelis, kosu_sayisi FROM gelis_ozeti")}
    toplam = defaultdict(lambda: [0, 0])
    for a, oz, g, k in con.execute("SELECT anahtar, kayit_ozeti, SUM(adet), COUNT(*) FROM gelis_gecmisi "
                                   "GROUP BY anahtar, kayit_ozeti"):
        toplam[(a, oz)][0] += g
        toplam[(a, oz)][1] += k
    for a, oz, g, k in con.execute("SELECT anahtar, kayit_ozeti, gelis, kosu_sayisi FROM gelis_budanan"):
        toplam[(a, oz)][0] += g
        toplam[(a, oz)][1] += k
    return set(ozet) == set(toplam) and all(tuple(toplam[x]) == ozet[x] for x in ozet)


def bakim_gelis_gecmisi(depo_yolu, tut=3, kuru=True):
    """gelis_gecmisi saklama bakımı: en yeni tut koşu dışındaki türetilmiş ayrıntı satırları silinir.

    kuru=True (varsayılan): yalnız silinecek koşu ve satır raporu; yazmaz.
    kuru=False: silinen ayrıntı gelis_budanan'a eklenir, böylece gelis_ozeti ile sayaç mutabakatı korunur.
    sinif_gecmisi, inceleme_kuyrugu, anahtar_eslesme, eslesme_inceleme, inceleme_eslesme ve gelis_ozeti'ne dokunmaz."""
    if tut < 1:
        raise ValueError("tut en az 1 olmalı")
    yol = Path(depo_yolu)
    if not yol.is_file():
        raise FileNotFoundError(str(yol))
    con = sqlite3.connect(yol, timeout=30, isolation_level=None)
    try:
        con.execute("BEGIN IMMEDIATE" if not kuru else "BEGIN")
        tablolar = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "gelis_gecmisi" not in tablolar:
            con.execute("ROLLBACK")
            return {"kuru": kuru, "tut": tut, "kosu": [], "silinecek_kosu": [], "silinecek_satir": 0,
                    "not": "gelis_gecmisi yok"}
        if not kuru:
            sema_kur(con)
        if "gelis_kosulari" in tablolar:
            kosular = [r[0] for r in con.execute("SELECT kosu FROM gelis_kosulari WHERE budandi=0 ORDER BY sira")]
        else:
            kosular = [r[0] for r in con.execute(
                "SELECT kosu FROM gelis_gecmisi GROUP BY kosu ORDER BY MIN(tarih), kosu")]
        silinecek = kosular[:-tut] if len(kosular) > tut else []
        satir = {k: con.execute("SELECT COUNT(*) FROM gelis_gecmisi WHERE kosu=?", (k,)).fetchone()[0] for k in silinecek}
        korunan = ("sinif_gecmisi", "inceleme_kuyrugu", "anahtar_eslesme", "gelis_ozeti")
        once = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in korunan if t in tablolar}
        if not kuru and silinecek:
            for k in silinecek:
                con.execute("INSERT INTO gelis_budanan SELECT anahtar, kayit_ozeti, SUM(adet), COUNT(*) FROM gelis_gecmisi "
                            "WHERE kosu=? GROUP BY anahtar, kayit_ozeti ON CONFLICT(anahtar, kayit_ozeti) DO UPDATE SET "
                            "gelis=gelis+excluded.gelis, kosu_sayisi=kosu_sayisi+excluded.kosu_sayisi", (k,))
                con.execute("DELETE FROM gelis_gecmisi WHERE kosu=?", (k,))
                con.execute("UPDATE gelis_kosulari SET budandi=1 WHERE kosu=?", (k,))
        sonra = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in once}
        var = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        mutabakat = gelis_mutabakati(con) if "gelis_ozeti" in var and "gelis_budanan" in var else None
        kalan = [r[0] for r in con.execute("SELECT kosu FROM gelis_gecmisi GROUP BY kosu ORDER BY MIN(tarih), kosu")]
        rapor = {"kuru": kuru, "tut": tut, "kosu": kosular, "silinecek_kosu": silinecek,
                 "silinecek_satir": sum(satir.values()), "silinecek_kosu_satir": satir,
                 "kalan_kosu": kalan,
                 "gelis_gecmisi_satir": con.execute("SELECT COUNT(*) FROM gelis_gecmisi").fetchone()[0],
                 "korunan_tablo_once": once, "korunan_tablo_sonra": sonra, "korunan_degismedi": once == sonra,
                 "gelis_mutabakati": mutabakat}
        con.execute("COMMIT" if not kuru else "ROLLBACK")
        return rapor
    except BaseException:
        if con.in_transaction:
            con.execute("ROLLBACK")
        raise
    finally:
        con.close()


def inceleme_eslesmelerini_yaz(depo, kosu):
    """Salt-eklemeli inceleme_eslesme: anahtarı değişen kayıtlarda eski ve yeni inceleme_kuyrugu satırlarını
    (eski_anahtar, yeni_anahtar) ile ilişkilendirir. En az bir tarafı inceleme kuyruğunda olan çiftler yazılır.
    inceleme_kuyrugu satırları okunur, asla silinmez/güncellenmez; karar_aktarildi her zaman 0'dır (karar aktarımı yok,
    eslesme_inceleme kayıtları insan incelemesinde kalır)."""
    def yaz(con):
        sema_kur(con)
        once = con.execute("SELECT COUNT(*) FROM inceleme_eslesme").fetchone()[0]
        sorgu = ("SELECT COUNT(*), COALESCE(group_concat(anahtar || ':' || durum), '') FROM "
                 "(SELECT anahtar, durum FROM inceleme_kuyrugu ORDER BY anahtar)")
        kuyruk_once = con.execute(sorgu).fetchone()
        con.execute("""
            INSERT OR IGNORE INTO inceleme_eslesme
                (eski_anahtar, yeni_anahtar, eski_durum, yeni_durum, karar_aktarildi, ilk_kosu)
            SELECT e.eski_anahtar, e.yeni_anahtar, eski.durum, yeni.durum, 0, ?
              FROM anahtar_eslesme e
              LEFT JOIN inceleme_kuyrugu eski ON eski.anahtar = e.eski_anahtar
              LEFT JOIN inceleme_kuyrugu yeni ON yeni.anahtar = e.yeni_anahtar
             WHERE e.eski_anahtar <> e.yeni_anahtar AND (eski.anahtar IS NOT NULL OR yeni.anahtar IS NOT NULL)
        """, (kosu,))
        kuyruk_sonra = con.execute(sorgu).fetchone()
        return {"inceleme_eslesme_eklenen": con.execute("SELECT COUNT(*) FROM inceleme_eslesme").fetchone()[0] - once,
                "inceleme_eslesme": con.execute("SELECT COUNT(*) FROM inceleme_eslesme").fetchone()[0],
                "karar_aktarilan": con.execute(
                    "SELECT COUNT(*) FROM inceleme_eslesme WHERE karar_aktarildi<>0").fetchone()[0],
                "inceleme_kuyrugu_degismedi": kuyruk_once == kuyruk_sonra}
    return depo.islem(yaz)
