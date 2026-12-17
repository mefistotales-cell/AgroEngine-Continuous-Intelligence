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
"""
import hashlib
import json
from collections import Counter

V2_KATMAN = "Ortak orchestrator"  # ortak sınıflandırma hizmetinin parçası (ortak_sinif ile aynı katman)
KIMLIK_SURUMU = 2

KURAL = {
    "intake_sightings": {"olay": "haber_gorulmesi", "kimlik": ("identity", "digest"), "gorulme": "observed"},
    "turkey_candidates": {"olay": "farkli_aday", "kimlik": ("gap_id", "url")},
    "world_candidates": {"olay": "farkli_aday", "kimlik": ("gap_id", "url")},
}

SEMA_KIMLIK = """
CREATE TABLE IF NOT EXISTS anahtar_eslesme (eski_anahtar TEXT, yeni_anahtar TEXT, depo TEXT, olay TEXT,
  kimlik_surumu INTEGER, ilk_kosu TEXT, PRIMARY KEY (eski_anahtar, yeni_anahtar));
CREATE TABLE IF NOT EXISTS eslesme_inceleme (eski_anahtar TEXT PRIMARY KEY, yeni_anahtar_sayisi INTEGER,
  yeni_anahtarlar TEXT, durum TEXT, kosu TEXT);
CREATE TABLE IF NOT EXISTS gorulme_gecmisi (anahtar TEXT, gorulme TEXT, olay TEXT, ilk_kosu TEXT,
  PRIMARY KEY (anahtar, gorulme));
CREATE TABLE IF NOT EXISTS gelis_gecmisi (anahtar TEXT, kayit_ozeti TEXT, kosu TEXT, adet INTEGER, tarih TEXT,
  PRIMARY KEY (anahtar, kayit_ozeti, kosu));
CREATE VIEW IF NOT EXISTS gelis_sayaci AS
  SELECT anahtar, kayit_ozeti, SUM(adet) AS gelis, COUNT(*) AS kosu_sayisi, MIN(kosu) AS ilk_kosu,
         MAX(kosu) AS son_kosu FROM gelis_gecmisi GROUP BY anahtar, kayit_ozeti;
"""


def _depo(ham):
    return str(ham.get("depo")).split(":")[0]


def _eski(ham):
    return str(ham.get("_eski_anahtar") or ham["anahtar"])


def yeni_anahtar(depo, ham):
    """(tablo, ham) → yeni anahtar. Kuralı olmayan tabloda eski anahtar aynen kalır. Aynı girdiye her zaman aynı
    sonuç; zaten yeni anahtar taşıyan kayda yeniden uygulanması sonucu değiştirmez (_eski_anahtar esas alınır)."""
    kural = KURAL.get(depo)
    if not kural or kural["olay"] == "haber_gorulmesi":
        return _eski(ham)  # haber kimliği (identity:digest) mevcut anahtarda zaten korunuyor; görülme ayrı olay
    alanlar = [ham.get(a) for a in kural["kimlik"]]
    if any(v in (None, "") for v in alanlar):
        return _eski(ham)  # kimlik alanı eksikse tahmin edilmez; mevcut anahtar korunur
    return f"{depo}|" + "|".join(str(v) for v in alanlar)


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

    def uygula(self, kayitlar):
        for ham in kayitlar:
            depo = _depo(ham)
            eski = _eski(ham)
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
        tek satır, üzerine yazılır); eşleme ve görülme yalnız eklenir, silinmez."""
        def yaz(con):
            for komut in SEMA_KIMLIK.split(";"):
                if komut.strip():
                    con.execute(komut)  # executescript açık işlemi örtük COMMIT eder; kullanılmaz
            once = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                    for t in ("anahtar_eslesme", "gorulme_gecmisi", "gelis_gecmisi")}
            con.executemany("INSERT OR IGNORE INTO anahtar_eslesme VALUES (?,?,?,?,?,?)",
                            [(e, y, d, o, self.surum, kosu) for (e, y), (d, o) in self.eslesme.items()])
            con.executemany("INSERT OR IGNORE INTO gorulme_gecmisi VALUES (?,?,?,?)",
                            [(a, g, o, kosu) for (a, g), o in self.gorulme.items()])
            con.executemany("INSERT INTO gelis_gecmisi VALUES (?,?,?,?,?) ON CONFLICT(anahtar, kayit_ozeti, kosu) "
                            "DO UPDATE SET adet=excluded.adet, tarih=excluded.tarih",
                            [(a, oz, kosu, n, zaman) for (a, oz), n in self.gelis.items()])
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
                    "inceleme_eski_anahtar": len(coklu), "tablo_artisi": {t: sonra[t] - once[t] for t in once}}
        return depo.islem(yaz)
