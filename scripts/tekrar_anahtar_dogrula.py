"""Tekrar anahtarı T1–T6 doğrulama altyapısı (issue #511). Yalnız test; üretim koduna ve kimlik fonksiyonuna dokunmaz.

Akış (kok süreç):
  1. Kaynak arşiv `korunan/` altına kopyalanır, salt okunur yapılır; SHA-256 ve tablo envanteri kaydedilir.
  2. Testler YETKİSİZ süreçte koşar (root ise setpriv ile nobody + tüm Linux yetenekleri kaldırılmış). Süreç
     kimliği, yetenekler ve korunan kaynağa yazma denemelerinin sonuçları rapora yazılır; yazma kabul edilirse
     ya da süreç yetkiliyse hiçbir senaryo başlamaz.
  3. T1–T5 her biri KENDİ çalışma kopyasında ve kendi test veritabanında koşar; birbirini etkilemez.
  4. Korunan kaynağın SHA-256'sı test sonrası yeniden ölçülür (T6). Çalışma kopyalarının özeti değişebilir; bu
     karşılaştırmaya girmez. Mantıksal eşitlik ayrıca kayıt kimliği bazında denetlenir.

Kimlik: mevcut `ortak_sinif._kararli_anahtar` aynen kullanılır ("eski anahtar"). Yeni anahtar tasarımı henüz
kodlanmadı (ayrı onay); `--yeni-anahtar modul:fonksiyon` ile verilene kadar T4 "yeni_anahtar_yok" olur ve
başarı sayılmaz. Senaryodaki ilk tutarsızlıkta o senaryo durur, ilgili kayıt kimliklerinin TAMAMI dosyaya yazılır.
Herhangi bir senaryo başarısız ya da ölçülemediyse genel sonuç başarısızdır; kısmi sonuç başarı sayılmaz.
"""
import argparse
import csv
import hashlib
import importlib
import json
import os
import shutil
import stat
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Onaylı plandaki üç olay (issue #511). Bilgi kimliği = kayıt kimliği; görülme alanı kimliğe girmez.
OLAY = {
    "intake_sightings": {"olay": "haber_gorulmesi", "bilgi_kimligi": ("identity", "digest"), "gorulme": "observed"},
    "turkey_candidates": {"olay": "farkli_aday", "bilgi_kimligi": ("gap_id", "url")},
    "world_candidates": {"olay": "farkli_aday", "bilgi_kimligi": ("gap_id", "url")},
}
SENARYO_TABLO = {"T1": ("intake_sightings",), "T2": ("turkey_candidates", "world_candidates"), "T3": ("intake_versions",)}
UID_YETKISIZ = 65534
ZORUNLU = ("T1", "T2", "T3", "T4", "T5")  # T6 ayrıca (kök süreçte) zorunludur


class Atlandi(Exception):
    """Senaryo sınanacak kayıt bulamadı ya da ön koşulu yok: 'geçti' DEĞİLDİR, ayrıca raporlanır."""

    def __init__(self, neden):
        super().__init__(neden)
        self.neden = neden


def _bos_degil(kaynak, senaryo):
    if not kaynak:
        raise Atlandi(f"{senaryo}: kaynakta sınanacak kayıt yok ({', '.join(SENARYO_TABLO[senaryo])})")
    return kaynak


class Tutarsizlik(Exception):
    def __init__(self, kontrol, kimlikler, ayrinti="", ek=None):
        super().__init__(kontrol)
        self.kontrol, self.kimlikler, self.ayrinti, self.ek = kontrol, sorted(map(str, kimlikler)), ayrinti, ek or {}


def sha256(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def envanter(db_yol):
    """Tablo → satır sayısı, birincil anahtar sütunları, anahtar özeti ve sıradan bağımsız içerik özeti."""
    import duckdb
    out = {}
    with duckdb.connect(str(db_yol), read_only=True) as db:
        for (t,) in db.execute("SELECT table_name FROM duckdb_tables() ORDER BY 1").fetchall():
            pk = db.execute("SELECT constraint_column_names FROM duckdb_constraints() WHERE table_name=? "
                            "AND constraint_type='PRIMARY KEY'", [t]).fetchall()
            pk = list(pk[0][0]) if pk else []
            n, icerik = db.execute(f'SELECT count(*), coalesce(sum(hash(x)::HUGEINT), 0) FROM "{t}" x').fetchone()
            pk_oz = db.execute(f'SELECT coalesce(sum(hash({",".join(chr(34) + c + chr(34) for c in pk)})::HUGEINT), 0) '
                               f'FROM "{t}"').fetchone()[0] if pk else None
            out[t] = {"satir": n, "birincil_anahtar": pk, "anahtar_ozeti": str(pk_oz), "icerik_ozeti": str(icerik)}
    return out


def koru(kaynak, hedef_dizin):
    """Korunan kopya: dosya 0444, dizin 0555. Kök süreç (root) bu izinleri aşabilir; koruma yetkisiz süreçle sağlanır."""
    hedef_dizin = Path(hedef_dizin)
    hedef_dizin.mkdir(parents=True)
    hedef = hedef_dizin / "research.duckdb"
    shutil.copyfile(kaynak, hedef)
    hedef.chmod(0o444)
    hedef_dizin.chmod(0o555)
    return hedef


# ---------------------------------------------------------------- yetki

def surec_kimligi():
    d = {"uid": os.getuid(), "gid": os.getgid(), "gruplar": sorted(os.getgroups())}
    for satir in open("/proc/self/status", encoding="utf-8"):
        if satir.startswith(("CapEff", "CapPrm", "CapBnd", "CapInh", "CapAmb")):
            a, v = satir.split(":")
            d[a] = v.strip()
    d["yetkisiz"] = d["uid"] != 0 and all(int(d.get(k, "0"), 16) == 0 for k in ("CapEff", "CapPrm", "CapAmb"))
    return d


def yazma_denemeleri(korunan):
    """Korunan kaynağa dört yazma denemesi; her biri REDDEDİLMELİ. Kabul edilen olursa geri alınamaz sayılır."""
    korunan = Path(korunan)
    sonuc = []

    def dene(islem, hedef, fn):
        try:
            fn()
            sonuc.append({"islem": islem, "hedef": str(hedef), "sonuc": "KABUL_EDILDI"})
        except OSError as e:
            sonuc.append({"islem": islem, "hedef": str(hedef), "sonuc": "reddedildi", "hata": f"{type(e).__name__}: {e.strerror}"})

    dene("ekleme", korunan, lambda: open(korunan, "ab").close())
    dene("uzerine_yazma", korunan, lambda: open(korunan, "r+b").close())
    dene("yeniden_adlandirma", korunan, lambda: os.rename(korunan, str(korunan) + ".x"))
    dene("yeni_dosya", korunan.parent / "yeni", lambda: open(korunan.parent / "yeni", "xb").close())
    return sonuc


# ---------------------------------------------------------------- kayıt akışı

def _yukle(belirtec):
    modul, ad = belirtec.split(":")
    return getattr(importlib.import_module(modul), ad)


class YeniKimlik:
    """Denenen yeni anahtar fonksiyonu ve (varsa) servisin geçiş katmanı. Katman her calistir çağrısı için yeniden
    kurulur: senaryolar ve koşular arasında durum taşımaz."""

    def __init__(self, fn, katman=None):
        self.fn, self.katman = fn, katman

    def __call__(self, depo, ham):
        return self.fn(depo, ham)


def yeni_anahtar_fn(belirtec, katman_belirtec=""):
    if not belirtec:
        return None
    return YeniKimlik(_yukle(belirtec), _yukle(katman_belirtec) if katman_belirtec else None)


def _katman(yeni):
    k = getattr(yeni, "katman", None)
    return k() if k else None


def kayitlar(db_yol, tablolar=None, yeni=None):
    """Mevcut okuma yolu (ortak_sinif.hazine_kayitlari) — kimlik fonksiyonu değiştirilmeden. `yeni` verilirse
    anahtar yalnız bu akışın kopyasında yeni fonksiyonla değiştirilir; eski anahtar `_eski_anahtar` olarak kalır."""
    from app import ortak_sinif as o
    for ham in o.hazine_kayitlari(str(db_yol)):
        depo = str(ham.get("depo")).split(":")[0]
        if tablolar and depo not in tablolar:
            continue
        ham = dict(ham, _eski_anahtar=ham["anahtar"])
        if yeni is not None:
            ham["anahtar"] = yeni(depo, ham)
        yield ham


def bilgi_kimligi(ham):
    depo = str(ham.get("depo")).split(":")[0]
    kural = OLAY.get(depo)
    if kural:
        return depo + "|" + json.dumps([ham.get(a) for a in kural["bilgi_kimligi"]], default=str)
    return depo + "|" + ham["_eski_anahtar"]


def cikti_kayitlari(sqlite_yol):
    """Test veritabanından anahtar → sürüm sayısı, kayıtlı görülme tarihleri ve (varsa) anahtar → geliş sayısı.
    Geliş sayacı yoksa üçüncü değer None: ölçülemedi."""
    import sqlite3
    con = sqlite3.connect(sqlite_yol)
    try:
        surum, gorulme = defaultdict(int), defaultdict(set)
        for anahtar, gerekce in con.execute("SELECT anahtar, gerekce FROM sinif_gecmisi"):
            surum[anahtar] += 1
            g = (json.loads(gerekce or "{}").get("surum") or {}).get("gorulme")
            if g:
                gorulme[anahtar].add(str(g))
        tablolar = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")}
        if "gorulme_gecmisi" in tablolar:  # yeni tasarım görülmeleri ayrı tabloda tutarsa o da sayılır
            for anahtar, g in con.execute("SELECT anahtar, gorulme FROM gorulme_gecmisi"):
                gorulme[anahtar].add(str(g))
        gelis = None
        if "gelis_sayaci" in tablolar:
            gelis = defaultdict(int)
            for anahtar, n in con.execute("SELECT anahtar, gelis FROM gelis_sayaci"):
                gelis[anahtar] += n
        return surum, gorulme, gelis
    finally:
        con.close()


def _ortak_kontroller(kaynak, surum):
    """kaynak: liste (ham). Kayıp kayıt ve yanlış birleştirme (aynı anahtara farklı bilgi kimliği)."""
    kayip = {bilgi_kimligi(h) for h in kaynak if h["anahtar"] not in surum}
    if kayip:
        raise Tutarsizlik("kayip_kayit", kayip)
    anahtar_bk = defaultdict(set)
    for h in kaynak:
        anahtar_bk[h["anahtar"]].add(bilgi_kimligi(h))
    yanlis = {a for a, b in anahtar_bk.items() if len(b) > 1}
    if yanlis:
        raise Tutarsizlik("yanlis_birlestirme", yanlis, f"{sum(len(anahtar_bk[a]) for a in yanlis)} bilgi kimliği "
                          f"{len(yanlis)} anahtarda birleşmiş")


def _kosu(calisma, kaynak, adi, sozluk, yeni=None):
    from app import ortak_sinif as o
    katman = _katman(yeni)
    return o.calistir(iter(kaynak), calisma / f"{adi}.sqlite", sozluk=sozluk, kosu=adi,
                      **({"kimlik": katman} if katman is not None else {}))


# ---------------------------------------------------------------- senaryolar

def t1_haber_gorulmesi(db, calisma, yeni, sozluk):
    kaynak = _bos_degil(list(kayitlar(db, SENARYO_TABLO["T1"], yeni)), "T1")
    _kosu(calisma, kaynak, "t1", sozluk, yeni)
    surum, gorulme, _ = cikti_kayitlari(calisma / "t1.sqlite")
    _ortak_kontroller(kaynak, surum)
    bk_anahtar = defaultdict(set)
    for h in kaynak:
        bk_anahtar[bilgi_kimligi(h)].add(h["anahtar"])
    fazla = {b for b, a in bk_anahtar.items() if len(a) > 1}
    if fazla:
        raise Tutarsizlik("gorulme_yeni_bilgi_kaydi_olusturdu", fazla)
    beklenen = defaultdict(set)
    for h in kaynak:
        beklenen[h["anahtar"]].add(str(h.get("observed")))
    kayip = {f"{a}@{g}" for a, gs in beklenen.items() for g in gs - gorulme.get(a, set())}
    if kayip:
        raise Tutarsizlik("gorulme_gecmisi_kaybi", kayip, f"{len(kayip)} görülme kaydı test veritabanında yok")
    return {"kaynak_gorulme": len(kaynak), "bilgi_kaydi": len(bk_anahtar)}


def t2_farkli_aday(db, calisma, yeni, sozluk):
    kaynak = _bos_degil(list(kayitlar(db, SENARYO_TABLO["T2"], yeni)), "T2")
    _kosu(calisma, kaynak, "t2", sozluk, yeni)
    surum, _, _ = cikti_kayitlari(calisma / "t2.sqlite")
    _ortak_kontroller(kaynak, surum)
    aday = {bilgi_kimligi(h) for h in kaynak}
    if len({h["anahtar"] for h in kaynak}) != len(aday):
        raise Tutarsizlik("aday_sayisi_tutmuyor", aday)
    return {"aday": len(aday)}


def t3_birebir_tekrar(db, calisma, yeni, sozluk):
    kaynak = _bos_degil(list(kayitlar(db, SENARYO_TABLO["T3"], yeni)), "T3")
    iki_kez = [h for h in kaynak for _ in (0, 1)]  # her kayıt birebir aynı ikinci kez gelir
    _kosu(calisma, iki_kez, "t3", sozluk, yeni)
    surum, _, gelis = cikti_kayitlari(calisma / "t3.sqlite")
    _ortak_kontroller(kaynak, surum)
    fazla = {a for a, n in surum.items() if n > 1}
    if fazla:
        raise Tutarsizlik("tekrar_yeni_surum_olusturdu", fazla)
    if gelis is None:
        raise Tutarsizlik("gelis_sayisi_izlenmiyor", [], "test veritabanında geliş sayacı yok (ölçülemedi; başarı sayılmaz)")
    beklenen = defaultdict(int)
    for h in iki_kez:
        beklenen[h["anahtar"]] += 1
    yanlis = {f"{a}:beklenen={n}:kayitli={gelis.get(a, 0)}" for a, n in beklenen.items() if gelis.get(a, 0) != n}
    yanlis |= {f"{a}:beklenen=0:kayitli={n}" for a, n in gelis.items() if a not in beklenen}
    if yanlis:
        raise Tutarsizlik("gelis_sayisi_yanlis", yanlis, f"{len(yanlis)} anahtarda geliş sayısı tutmuyor")
    return {"kayit": len(kaynak), "gelis": len(iki_kez), "gelis_sayisi_dogru_anahtar": len(beklenen),
            "yeni_surum_tekrar_nedeniyle": 0}


def t4_eslesme(db, calisma, yeni, sozluk, rapor_dizin):
    """Kayıt bazında eski→yeni anahtar eşlemesi (kalıcı CSV). Birden çok eşleşme otomatik karara bağlanmaz."""
    from app import ortak_sinif as o
    yol = Path(rapor_dizin) / "eslesme.csv"
    if yol.exists():
        raise Tutarsizlik("eslesme_raporu_zaten_var", [str(yol)], "kalıcı rapor üzerine yazılmaz")
    coklu, satir, bos = defaultdict(set), 0, []
    tablo = defaultdict(lambda: {"kayit": 0, "eski": set(), "yeni": set(), "degisen_kayit": 0})
    degisen_yol = Path(rapor_dizin) / "anahtar_degisen.csv"
    with yol.open("x", encoding="utf-8", newline="") as fh, degisen_yol.open("x", encoding="utf-8", newline="") as dh:
        w, dw = csv.writer(fh), csv.writer(dh)
        w.writerow(["tablo", "olay", "bilgi_kimligi", "eski_anahtar", "yeni_anahtar", "yontem", "degisti"])
        dw.writerow(["tablo", "olay", "bilgi_kimligi", "eski_anahtar", "yeni_anahtar"])
        for h in kayitlar(db, None, yeni):
            depo = str(h.get("depo")).split(":")[0]
            yeni_a = h["anahtar"] if yeni is not None else ""
            olay = OLAY.get(depo, {}).get("olay", "kayit")
            degisti = bool(yeni_a) and yeni_a != h["_eski_anahtar"]
            w.writerow([depo, olay, bilgi_kimligi(h), h["_eski_anahtar"], yeni_a,
                        "yeni_fonksiyon" if yeni is not None else "yeni_anahtar_yok", int(degisti)])
            if degisti:
                dw.writerow([depo, olay, bilgi_kimligi(h), h["_eski_anahtar"], yeni_a])
            if yeni is not None and not yeni_a:
                bos.append(bilgi_kimligi(h))
            coklu[h["_eski_anahtar"]].add(yeni_a)
            tt = tablo[depo]
            tt["kayit"] += 1
            tt["eski"].add(h["_eski_anahtar"])
            tt["yeni"].add(yeni_a)
            tt["degisen_kayit"] += degisti
            satir += 1
    karsilastirma = {t: {"kayit": v["kayit"], "eski_farkli_anahtar": len(v["eski"]),
                         "yeni_farkli_anahtar": len(v["yeni"]) if yeni is not None else None,
                         "degisen_kayit": v["degisen_kayit"]} for t, v in sorted(tablo.items())}
    inceleme = {a for a, y in coklu.items() if len(y) > 1}
    if inceleme:
        with (Path(rapor_dizin) / "eslesme_inceleme.csv").open("x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["eski_anahtar", "yeni_anahtarlar", "durum"])
            for a in sorted(inceleme):
                w.writerow([a, ";".join(sorted(coklu[a])), "inceleme_otomatik_karar_yok"])
    # Eski test geçmişi: eski anahtarla yazılan sınıflandırma geçmişi eşleme sonrasında değişmemeli.
    kaynak = list(kayitlar(db, SENARYO_TABLO["T2"], None))
    o.calistir(iter(kaynak), calisma / "t4_eski.sqlite", sozluk=sozluk, kosu="t4")
    once = _tablo_ozeti(calisma / "t4_eski.sqlite")
    _eslesme_tablosu_yaz(calisma / "t4_eski.sqlite", yol)
    if _tablo_ozeti(calisma / "t4_eski.sqlite") != once:
        raise Tutarsizlik("eski_gecmis_degisti", ["sinif_gecmisi"])
    if yeni is None:
        raise Tutarsizlik("yeni_anahtar_yok", [], "yeni anahtar tasarımı kodlanmadı (ayrı onay); eşleme yalnız eski "
                          f"anahtarla kaydedildi ({satir} satır)")
    if bos:
        raise Tutarsizlik("eslesme_eksik", bos, f"{len(bos)} kayıt yeni anahtarsız")
    beklenen = sum(1 for _ in kayitlar(db, None, None))
    if satir != beklenen:
        raise Tutarsizlik("eslesme_eksik", [f"eslesme={satir}", f"kaynak={beklenen}"], "eşleme satırı kaynak kayıt sayısını tutmuyor")
    servis = None
    katman = _katman(yeni)
    if katman is not None:  # servisin kalıcı eşleme tablosu bağımsız CSV ile çift çift aynı olmalı
        import sqlite3
        for _ in katman.uygula(kayitlar(db, None, None)):
            pass
        servis_yol = calisma / "t4_eslesme.sqlite"
        katman.kaydet(o.Depo(servis_yol), "t4", "t4")
        con = sqlite3.connect(servis_yol)
        try:
            db_cift = set(con.execute("SELECT eski_anahtar, yeni_anahtar FROM anahtar_eslesme").fetchall())
            db_inceleme = {r[0] for r in con.execute("SELECT eski_anahtar FROM eslesme_inceleme")}
        finally:
            con.close()
        csv_cift = {(e, y) for e, ys in coklu.items() for y in ys}
        fark = {f"{e}->{y}" for e, y in db_cift ^ csv_cift}
        if fark or db_inceleme != inceleme:
            raise Tutarsizlik("servis_eslemesi_tutmuyor", fark | {f"inceleme:{a}" for a in db_inceleme ^ inceleme})
        servis = {"cift": len(db_cift), "inceleme": len(db_inceleme)}
    return {"servis_eslesme_tablosu": servis,"eslesme_satiri": satir, "kaynak_kayit": beklenen, "kayip_kayit": 0, "inceleme": len(inceleme),
            "degisen_kayit": sum(v["degisen_kayit"] for v in karsilastirma.values()), "tablo_karsilastirma": karsilastirma,
            "degisen_dosyasi": degisen_yol.name, "inceleme_dosyasi": "eslesme_inceleme.csv" if inceleme else None}


def _tablo_ozeti(sqlite_yol):
    import sqlite3
    con = sqlite3.connect(sqlite_yol)
    try:
        return hashlib.sha256(repr(sorted(con.execute("SELECT * FROM sinif_gecmisi").fetchall(), key=repr)).encode()).hexdigest()
    finally:
        con.close()


def _eslesme_tablosu_yaz(sqlite_yol, csv_yol):
    import sqlite3
    con = sqlite3.connect(sqlite_yol)
    try:
        con.execute("CREATE TABLE IF NOT EXISTS anahtar_eslesme (tablo TEXT, olay TEXT, bilgi_kimligi TEXT, eski_anahtar TEXT, "
                    "yeni_anahtar TEXT, yontem TEXT, degisti INTEGER)")
        with open(csv_yol, encoding="utf-8") as fh:
            r = csv.reader(fh)
            next(r)
            con.executemany("INSERT INTO anahtar_eslesme VALUES (?,?,?,?,?,?,?)", r)
        con.commit()
    finally:
        con.close()


_ENVANTER_PARCA_BOYUTU = 10000


def _envanter_parca_yaz(dizin, no, dizeler):
    import struct
    dizeler.sort()
    yol = Path(dizin) / f"parca_{no:06d}.bin"
    with yol.open("wb") as fh:
        for d in dizeler:
            b = d.encode("utf-8", "surrogatepass")
            fh.write(struct.pack(">Q", len(b)))
            fh.write(b)
    return yol


def _envanter_parca_oku(yol):
    import struct
    with open(yol, "rb") as fh:
        while True:
            bas = fh.read(8)
            if not bas:
                return
            (n,) = struct.unpack(">Q", bas)
            yield fh.read(n).decode("utf-8", "surrogatepass")


def _envanter_ozetine_besle(h, dizeler, durum):
    for d in dizeler:
        if durum[0]:
            h.update(b", ")
        h.update(repr(d).encode())
        durum[0] = True
        durum[1] += 1


def _akis_ozeti(imlec, parca=_ENVANTER_PARCA_BOYUTU):
    """(satır sayısı, icerik_ozeti) — sıralı satır repr listesinin SHA-256 özeti, parça parça dış sıralamayla."""
    import heapq
    import tempfile
    h = hashlib.sha256()
    h.update(b"[")
    durum = [False, 0]
    tampon = []
    yollar = []
    gecici = None
    try:
        while True:
            satirlar = imlec.fetchmany(parca)
            if not satirlar:
                break
            tampon.extend(map(repr, satirlar))
            del satirlar
            if len(tampon) > parca or (yollar and tampon):
                if gecici is None:
                    gecici = tempfile.mkdtemp(prefix="sqlite_envanter_")
                yollar.append(_envanter_parca_yaz(gecici, len(yollar), tampon))
                tampon = []
        if not yollar:
            tampon.sort()
            _envanter_ozetine_besle(h, tampon, durum)
        else:
            if tampon:
                yollar.append(_envanter_parca_yaz(gecici, len(yollar), tampon))
                tampon = []
            _envanter_ozetine_besle(h, heapq.merge(*(_envanter_parca_oku(y) for y in yollar)), durum)
    finally:
        if gecici is not None:
            shutil.rmtree(gecici)
    h.update(b"]")
    return durum[1], h.hexdigest()


def sqlite_envanteri(yol):
    """Test veritabanı envanteri: tablo → satır sayısı ve sıradan bağımsız içerik özeti; sinif_gecmisi için koşu ve
    depo kırılımı. Dosya yoksa boş envanter (ilk koşu başlangıcı)."""
    import sqlite3
    if not Path(yol).exists():
        return {"dosya_var": False, "tablo": {}, "sinif_gecmisi_kosu_depo": {}}
    con = sqlite3.connect(yol)
    try:
        tablo = {}
        for (ad,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY 1"):
            n, ozet = _akis_ozeti(con.execute(f'SELECT * FROM "{ad}"'))
            tablo[ad] = {"satir": n, "icerik_ozeti": ozet}
        kirilim = defaultdict(dict)
        if "sinif_gecmisi" in tablo:
            for kosu, depo, n in con.execute("SELECT kosu, depo, COUNT(*) FROM sinif_gecmisi GROUP BY 1, 2 ORDER BY 1, 2"):
                kirilim[kosu][depo] = n
        return {"dosya_var": True, "tablo": tablo, "sinif_gecmisi_kosu_depo": dict(kirilim)}
    finally:
        con.close()


def _kosu_gecmisi_ozeti(yol, kosu):
    import sqlite3
    con = sqlite3.connect(yol)
    try:
        return _akis_ozeti(con.execute("SELECT * FROM sinif_gecmisi WHERE kosu=?", (kosu,)))
    finally:
        con.close()


T5_KARAR_ALANI = ("durum", "sinif", "motor", "neden", "guven", "yontem", "birincil_konu")
T5_ARTISI_BEKLENEN = {
    "gelis_gecmisi": "ikinci koşu bir geliş olayıdır: her (anahtar, kayıt özeti) için koşu başına tek satır; artış katmanın "
                     "bildirdiği geliş çifti sayısına birebir eşit olmalı (yeni kayıt/sürüm değildir)",
    "gelis_kosulari": "koşu günlüğü: her yeni koşu etiketi tek satır ekler (saklama bakımının koşu sırası; sınıflandırma "
                      "sürümü değildir); kimlik katmanı etkinken artış tam +1 olmalı (+0, +2 ve negatif başarısız)",
}
# kosu tablosu: uygulama kodunda bu tabloya yazan (INSERT/UPDATE/DELETE) hiçbir yol yoktur; gerçek veri T5 koşusunda
# ikinci koşu öncesi ve sonrası 0 satırdır. Bu yüzden beklenen değişim tam 0'dır; "herhangi bir artış" kabul edilmez.
T5_KOSU_BEKLENEN_ARTIS = 0
T5_GELIS_KOSULARI_BEKLENEN_ARTIS = 1
# İkinci koşuda mevcut satırları meşru olarak güncellenen tablolar ve izin verilen değişim:
# - ai_is: aynı içerikli iş yeniden görülünce yalnız guncelleme (zaman damgası) yazılır; diğer sütunlar aynı kalmalı.
# - gelis_ozeti: kalıcı sayaç; ikinci koşuda her çift için gelis += o çiftin t5_2 adedi, kosu_sayisi +1,
#   son_kosu = t5_2 olur; anahtar, kayit_ozeti ve ilk_kosu değişmez, satır eklenmez/silinmez.
# - sqlite_sequence: SQLite'ın AUTOINCREMENT sayacı; gelis_kosulari'na eklenen satırla ilerler, içerik denetimi dışı.


def _t5_tablolar(con, sema):
    return {r[0] for r in con.execute(f"SELECT name FROM {sema}.sqlite_master WHERE type='table'")}


def _t5_sutunlar(con, sema, tablo):
    return [r[1] for r in con.execute(f'PRAGMA {sema}.table_info("{tablo}")')]


def _t5_kume_farki(con, a, b, tablo, sutunlar):
    """a\b çoklu küme farkının satır sayısı (yinelenen satırlar da sayılır)."""
    k = ", ".join(f'"{c}"' for c in sutunlar)
    grup = ", ".join(str(i + 1) for i in range(len(sutunlar)))
    return con.execute(f'SELECT COALESCE(SUM(f), 0) FROM (SELECT MAX(na - nb, 0) AS f FROM ('
                       f'SELECT {k}, SUM(a_) AS na, SUM(b_) AS nb FROM ('
                       f'SELECT {k}, COUNT(*) AS a_, 0 AS b_ FROM {a}."{tablo}" GROUP BY {k} UNION ALL '
                       f'SELECT {k}, 0, COUNT(*) FROM {b}."{tablo}" GROUP BY {k}) GROUP BY {grup}))').fetchone()[0]


def _kararlar_anahtara_gore(r):
    d = defaultdict(list)
    for k in r["kararlar"]:
        d[k["anahtar"]].append(tuple(k.get(a) for a in T5_KARAR_ALANI))
    return {a: sorted(v, key=repr) for a, v in d.items()}


def t5_icerik_butunlugu(once_yol, sonra_yol, ikinci_kosu="t5_2"):
    """İkinci koşu öncesi anlık kopya ile sonrası karşılaştırılır. Dönen sözlük: sorunlar listesi ve ölçümler.
    Yakalananlar: tablo silinmesi, yeni tablo, şema değişimi, mevcut satırın silinmesi/değişmesi (UPDATE), beklenmeyen
    satır ekleme. gelis_gecmisi ve gelis_kosulari'nda yalnız yeni satırlar muaftır; mevcut satırlar değişmemeli."""
    import sqlite3
    con = sqlite3.connect(f"file:{sonra_yol}?mode=ro", uri=True)
    sorunlar, olcum = [], {}
    try:
        con.execute("ATTACH DATABASE ? AS o", (f"file:{once_yol}?mode=ro",))
        once, sonra = _t5_tablolar(con, "o"), _t5_tablolar(con, "main")
        for t in sorted(once - sonra):
            sorunlar.append({"tablo": t, "sorun": "tablo_silindi"})
        for t in sorted(sonra - once):
            sorunlar.append({"tablo": t, "sorun": "yeni_tablo"})
        for t in sorted(once & sonra):
            so, ss = _t5_sutunlar(con, "o", t), _t5_sutunlar(con, "main", t)
            if so != ss:
                sorunlar.append({"tablo": t, "sorun": "sema_degisti", "once": so, "sonra": ss})
                continue
            if t == "sqlite_sequence":
                continue
            if t == "ai_is" and "guncelleme" in so:
                kol = [c for c in so if c != "guncelleme"]
                kayip, yeni_ = _t5_kume_farki(con, "o", "main", t, kol), _t5_kume_farki(con, "main", "o", t, kol)
                olcum[t] = {"guncelleme_haric_kaybolan": kayip, "guncelleme_haric_yeni": yeni_}
                if kayip or yeni_:
                    sorunlar.append({"tablo": t, "sorun": "mevcut_satir_degisti_veya_eklendi", "kaybolan": kayip,
                                     "yeni": yeni_})
                continue
            if t == "gelis_ozeti" and {"gelis", "kosu_sayisi", "ilk_kosu", "son_kosu"} <= set(so):
                kotu = con.execute(
                    'SELECT COUNT(*) FROM o.gelis_ozeti a LEFT JOIN main.gelis_ozeti m '
                    'ON m.anahtar = a.anahtar AND m.kayit_ozeti = a.kayit_ozeti '
                    'LEFT JOIN (SELECT anahtar, kayit_ozeti, SUM(adet) AS adet FROM main.gelis_gecmisi WHERE kosu = ? '
                    'GROUP BY 1, 2) g ON g.anahtar = a.anahtar AND g.kayit_ozeti = a.kayit_ozeti '
                    'WHERE m.anahtar IS NULL OR m.ilk_kosu IS NOT a.ilk_kosu '
                    'OR (g.adet IS NULL AND (m.gelis IS NOT a.gelis OR m.kosu_sayisi IS NOT a.kosu_sayisi '
                    'OR m.son_kosu IS NOT a.son_kosu)) '
                    'OR (g.adet IS NOT NULL AND (m.gelis IS NOT a.gelis + g.adet OR m.kosu_sayisi IS NOT a.kosu_sayisi + 1 '
                    'OR m.son_kosu IS NOT ?))', (ikinci_kosu, ikinci_kosu)).fetchone()[0]
                eklenen = con.execute('SELECT COUNT(*) FROM main.gelis_ozeti m WHERE NOT EXISTS (SELECT 1 FROM o.gelis_ozeti a '
                                      'WHERE a.anahtar = m.anahtar AND a.kayit_ozeti = m.kayit_ozeti)').fetchone()[0]
                olcum[t] = {"beklenen_guncelleme_disi": kotu, "eklenen_cift": eklenen}
                if kotu or eklenen:
                    sorunlar.append({"tablo": t, "sorun": "ozet_beklenmeyen_degisim", "beklenen_guncelleme_disi": kotu,
                                     "eklenen_cift": eklenen})
                continue
            kayip = _t5_kume_farki(con, "o", "main", t, so)
            yeni_ = _t5_kume_farki(con, "main", "o", t, so)
            olcum[t] = {"kaybolan_mevcut_satir": kayip, "yeni_satir": yeni_}
            if kayip:
                sorunlar.append({"tablo": t, "sorun": "mevcut_satir_silindi_veya_degisti", "kaybolan": kayip})
            if yeni_ and t not in ("gelis_gecmisi", "gelis_kosulari"):
                sorunlar.append({"tablo": t, "sorun": "beklenmeyen_satir_eklendi", "yeni": yeni_})
            if t == "gelis_gecmisi" and yeni_ and "kosu" in so:
                yabanci = con.execute(
                    'SELECT COUNT(*) FROM (SELECT * FROM main.gelis_gecmisi EXCEPT SELECT * FROM o.gelis_gecmisi) '
                    'WHERE kosu IS NOT ?', (ikinci_kosu,)).fetchone()[0]
                if yabanci:
                    sorunlar.append({"tablo": t, "sorun": "ikinci_kosu_disinda_yeni_satir", "yeni": yabanci})
        return {"sorunlar": sorunlar, "olcum": olcum, "tablo_once": sorted(once), "tablo_sonra": sorted(sonra)}
    finally:
        con.close()


def t5_ikinci_kosu(db, calisma, yeni, sozluk, rapor_dizin):
    """Aynı veriyle iki sınıflandırma, aynı test veritabanında, ayrı koşu etiketleriyle (t5_1, t5_2).
    Her koşunun başlangıç/bitiş envanteri ayrı kaydedilir. Kabul: ikinci koşu yeni sürüm yazmaz, iki koşunun kararları
    anahtar bazında aynıdır, ilk koşunun geçmişi ikinci koşudan sonra değişmez, koşu günlüğü dışında hiçbir tablo
    büyümez. Fark varsa değişen kayıtlar kimlikleriyle T5_karar_farklari.csv'ye yazılır."""
    from app import ortak_sinif as o
    yol = calisma / "t5.sqlite"
    env = {"kosu_1_baslangic": sqlite_envanteri(yol)}
    def kim():
        k = _katman(yeni)
        return {"kimlik": k} if k is not None else {}
    import gc
    r1 = o.calistir(kayitlar(db, None, yeni), yol, sozluk=sozluk, kosu="t5_1", **kim())
    k1 = _kararlar_anahtara_gore(r1)
    r1_kimlik = r1.get("kimlik")
    r1_ozet_alan = {"girdi_kayit": len(r1["kararlar"]) + len(r1["atlanan"]), "karar": len(r1["kararlar"]),
                    "atlanan": len(r1["atlanan"]), "farkli_anahtar": len({k["anahtar"] for k in r1["kararlar"]}),
                    "yazim_kural": r1["yazim"]["kural"], "yazim_son": r1["yazim"]["son"]}
    del r1
    gc.collect()
    env["kosu_1_bitis"] = sqlite_envanteri(yol)
    gecmis1_once = _kosu_gecmisi_ozeti(yol, "t5_1")
    env["kosu_2_baslangic"] = sqlite_envanteri(yol)
    once_yol = calisma / "t5_kosu2_oncesi.sqlite"  # içerik bütünlüğü için ikinci koşu öncesi anlık kopya
    shutil.copy2(yol, once_yol)
    r2 = o.calistir(kayitlar(db, None, yeni), yol, sozluk=sozluk, kosu="t5_2", **kim())
    k2 = _kararlar_anahtara_gore(r2)
    r2_kimlik = r2.get("kimlik")
    r2_ozet_alan = {"girdi_kayit": len(r2["kararlar"]) + len(r2["atlanan"]), "karar": len(r2["kararlar"]),
                    "atlanan": len(r2["atlanan"]), "farkli_anahtar": len({k["anahtar"] for k in r2["kararlar"]}),
                    "yazim_kural": r2["yazim"]["kural"], "yazim_son": r2["yazim"]["son"]}
    del r2
    gc.collect()
    env["kosu_2_bitis"] = sqlite_envanteri(yol)
    gecmis1_sonra = _kosu_gecmisi_ozeti(yol, "t5_1")
    with (Path(rapor_dizin) / "T5_envanter.json").open("x", encoding="utf-8") as fh:
        json.dump(env, fh, ensure_ascii=False, indent=1)

    def ozet(alan, bas, bit, kosu):
        return {"kosu": kosu, **alan,
                "sinif_gecmisi_bu_kosu_depo": bit["sinif_gecmisi_kosu_depo"].get(kosu, {}),
                "tablo_baslangic": {t: v["satir"] for t, v in bas["tablo"].items()},
                "tablo_bitis": {t: v["satir"] for t, v in bit["tablo"].items()}}

    o1 = ozet(r1_ozet_alan, env["kosu_1_baslangic"], env["kosu_1_bitis"], "t5_1")
    o2 = ozet(r2_ozet_alan, env["kosu_2_baslangic"], env["kosu_2_bitis"], "t5_2")
    b2, s2 = env["kosu_2_baslangic"]["tablo"], env["kosu_2_bitis"]["tablo"]
    artis = {t: s2[t]["satir"] - b2.get(t, {}).get("satir", 0) for t in s2 if s2[t]["satir"] != b2.get(t, {}).get("satir", 0)}
    katman_etkin = r2_kimlik is not None
    beklenen_n = {"gelis_gecmisi": (r2_kimlik or {}).get("gelis_cifti"), "kosu": T5_KOSU_BEKLENEN_ARTIS}
    if katman_etkin or "gelis_kosulari" in b2 or "gelis_kosulari" in s2:
        beklenen_n["gelis_kosulari"] = T5_GELIS_KOSULARI_BEKLENEN_ARTIS
    # artış sözlüğü değişmeyen tabloları içermez; tam sayı zorunluluğu için fark doğrudan hesaplanır
    zorunlu_fark = {t: s2.get(t, {}).get("satir", 0) - b2.get(t, {}).get("satir", 0) for t in beklenen_n
                    if beklenen_n[t] is not None or t == "kosu"}
    beklenmeyen_artis = {t: n for t, n in artis.items() if t not in T5_ARTISI_BEKLENEN}
    for t, n in zorunlu_fark.items():
        if n != (beklenen_n[t] or 0):
            beklenmeyen_artis[t] = n
    yeni_surum_tablo = sum(env["kosu_2_bitis"]["sinif_gecmisi_kosu_depo"].get("t5_2", {}).values())
    yeni_surum_yazim = o2["yazim_kural"]["yeni_surum"] + o2["yazim_son"]["yeni_surum"]
    farkli = sorted(a for a in set(k1) | set(k2) if k1.get(a) != k2.get(a))
    if farkli:
        with (Path(rapor_dizin) / "T5_karar_farklari.csv").open("x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["anahtar", "alanlar", "kosu_1", "kosu_2"])
            for a in farkli:
                w.writerow([a, "|".join(T5_KARAR_ALANI), json.dumps(k1.get(a), default=str, ensure_ascii=False),
                            json.dumps(k2.get(a), default=str, ensure_ascii=False)])
    ek = {"kosu_1": o1, "kosu_2": o2,
          "ikinci_kosu_yeni_surum": {"sinif_gecmisi_tablosuna_gore": yeni_surum_tablo, "yazim_sayacina_gore": yeni_surum_yazim},
          "ikinci_kosu_tablo_artisi": artis, "beklenen_artis_gerekcesi": {t: T5_ARTISI_BEKLENEN[t] for t in artis
                                                                          if t in T5_ARTISI_BEKLENEN},
          "beklenen_artis_sayisi": dict(beklenen_n), "zorunlu_artis_olculen": zorunlu_fark,
          "kimlik_katmani": {"kosu_1": r1_kimlik, "kosu_2": r2_kimlik},
          "karar_karsilastirma": {"alanlar": list(T5_KARAR_ALANI), "kosu_1_anahtar": len(k1), "kosu_2_anahtar": len(k2),
                                  "farkli_anahtar": len(farkli), "ornek": farkli[:20],
                                  "dosya": "T5_karar_farklari.csv" if farkli else None},
          "ilk_kosu_gecmisi": {"once": gecmis1_once, "sonra": gecmis1_sonra, "degismedi": gecmis1_once == gecmis1_sonra},
          "envanter_dosyasi": "T5_envanter.json"}
    hatalar = []
    if farkli:
        hatalar.append(("iki_kosunun_kararlari_farkli", farkli, f"{len(farkli)} anahtarda karar farklı"))
    if yeni_surum_tablo or yeni_surum_yazim:
        import sqlite3
        con = sqlite3.connect(yol)
        try:
            anahtar = [r[0] for r in con.execute("SELECT DISTINCT anahtar FROM sinif_gecmisi WHERE kosu='t5_2'")]
        finally:
            con.close()
        hatalar.append(("ikinci_kosuda_yeni_surum", anahtar, f"ikinci koşu {yeni_surum_tablo} yeni sürüm satırı yazdı "
                        f"(yazım sayacı {yeni_surum_yazim}; {len(anahtar)} anahtar)"))
    if gecmis1_once != gecmis1_sonra:
        hatalar.append(("ilk_kosu_gecmisi_degisti", ["kosu=t5_1"], "ilk koşunun sürüm geçmişi ikinci koşuda değişti"))
    if beklenmeyen_artis:
        hatalar.append(("ikinci_kosuda_beklenmeyen_artis", list(beklenmeyen_artis), json.dumps(beklenmeyen_artis)))
    butunluk = t5_icerik_butunlugu(once_yol, yol)
    ek["icerik_butunlugu"] = butunluk
    if butunluk["sorunlar"]:
        hatalar.append(("ikinci_kosuda_icerik_butunlugu_bozuldu", [x["tablo"] for x in butunluk["sorunlar"]],
                        json.dumps(butunluk["sorunlar"], ensure_ascii=False)))
    if hatalar:
        ek["tum_hatalar"] = [{"kontrol": k, "kimlik_sayisi": len(i), "ayrinti": a} for k, i, a in hatalar]
        k, ids, a = hatalar[0]
        raise Tutarsizlik(k, ids, a, ek)
    return ek


SENARYOLAR = {"T1": t1_haber_gorulmesi, "T2": t2_farkli_aday, "T3": t3_birebir_tekrar, "T4": t4_eslesme, "T5": t5_ikinci_kosu}


def senaryo_kos(ad, korunan, calisma_kok, rapor_dizin, yeni, sozluk):
    """Her senaryo kendi çalışma kopyasında: korunan kaynaktan kopya, kendi test veritabanı."""
    calisma = Path(calisma_kok) / ad
    calisma.mkdir(parents=True)
    kopya = calisma / "research.duckdb"
    shutil.copyfile(korunan, kopya)
    kopya.chmod(stat.S_IRUSR | stat.S_IWUSR)
    try:
        arg = (kopya, calisma, yeni, sozluk) + ((rapor_dizin,) if ad in ("T4", "T5") else ())
        return {"durum": "gecti", **SENARYOLAR[ad](*arg)}
    except Atlandi as at:
        return {"durum": "atlandi", "neden": at.neden}
    except Tutarsizlik as t:
        dosya = Path(rapor_dizin) / f"{ad}_{t.kontrol}_kimlikler.txt"
        with dosya.open("x", encoding="utf-8") as fh:
            fh.write("\n".join(t.kimlikler) + ("\n" if t.kimlikler else ""))
        return {"durum": "basarisiz", "durdu": t.kontrol, "ayrinti": t.ayrinti, "kimlik_sayisi": len(t.kimlikler),
                "kimlik_ornek": t.kimlikler[:20], "kimlik_dosyasi": dosya.name, **({"ek": t.ek} if t.ek else {})}


def isci(korunan, calisma_kok, rapor_dizin, yeni_belirtec, senaryolar, katman_belirtec=""):
    """Yetkisiz süreç. Yetki ya da yazma denemesi başarısızsa hiçbir senaryo başlamaz."""
    from app import ortak_sinif as o
    kimlik = surec_kimligi()
    denemeler = yazma_denemeleri(korunan)
    sonuc = {"surec": kimlik, "yazma_denemeleri": denemeler}
    if not kimlik["yetkisiz"]:
        return dict(sonuc, durum="durduruldu", neden="surec_yetkili (uid 0 ya da Linux yeteneği var)")
    if any(d["sonuc"] != "reddedildi" for d in denemeler):
        return dict(sonuc, durum="durduruldu", neden="korunan_kaynaga_yazma_kabul_edildi")
    yeni, sozluk = yeni_anahtar_fn(yeni_belirtec, katman_belirtec), o.Sozluk.yukle()
    sonuc["senaryolar"] = {ad: senaryo_kos(ad, korunan, calisma_kok, rapor_dizin, yeni, sozluk) for ad in senaryolar}
    return sonuc


OKUMA_DISI_TABLO = {
    "hazine_indeks": "hazine_duzen._tablo_satirlari bu tabloyu okumaz: sınıflandırma dizini (türetilmiş, bilgi kaydı değil)",
    "hazine_karantina": "hazine_duzen._tablo_satirlari bu tabloyu okumaz: karantina defteri (türetilmiş, bilgi kaydı değil)",
}


def _icerik_ozeti(d):
    return hashlib.sha256(json.dumps(d, default=str, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def mantiksal_esitlik(korunan, env, rapor_dizin=None, kok=None):
    """T6 mantıksal eşitlik — depo bazında, kayıt kimliğiyle hesap.

    Bağımsız yürüyüş: korunan arşivin her tablo satırı ve yapılandırmadaki her dosya listesi öğesi tek tek ele
    alınır, birincil anahtar kimliği ve içerik özetiyle şu durumlardan BİRİNE yazılır:
      normal       — okuma akışına girmesi gereken kayıt (beklenen anahtarıyla)
      karantina    — mevcut kurala göre akış dışı (gerekçe: hazine_duzen._karantina_mi nedeni)
      ayrismayan   — satır kayda dönüştürülemedi (gerekçe ile)
      okuma_disi   — tablo okuma yolunun bilinçli dışında (gerekçe: OKUMA_DISI_TABLO)
      aciklanamayan— yukarıdakilerin hiçbiri; T6'yı başarısız kılar
    Ardından gerçek okuma akışı (ortak_sinif.hazine_kayitlari) depo bazında sırasıyla karşılaştırılır: akıştaki her
    kayıt, normal kaydın beklenen anahtarıyla eşleşmeli; eksik/fazla/uyuşmayan her kayıt açıklanamayan sayılır.
    Dosya kayıtları kendi deposuyla (dosya:<yol>) eşlenir; hiçbir kayıt filtreyle sessizce düşmez."""
    import duckdb
    from app import hazine_duzen as hd
    from app import ortak_sinif as o
    cfg, geri = hd.yukle(), hd._geri_cekilen()
    kok = Path(kok or ROOT)
    hesap = defaultdict(lambda: defaultdict(int))
    beklenen = defaultdict(list)         # depo → [(kimlik, beklenen_anahtar)] (normal kayıtlar, akış sırası)
    disari = []                          # karşılaştırma dışı her kayıt: depo, kimlik, durum, gerekçe
    kayit_satirlari = []

    def isle(depo, tur, kimlik, icerik, kayit, ayrismama_nedeni=""):
        hesap[depo]["kaynak"] += 1
        if kayit is None:
            durum, neden, anahtar = "ayrismayan", ayrismama_nedeni or "_kayit_from_tablo kayıt üretmedi", ""
        else:
            n, ayr = hd._karantina_mi(kayit, geri)
            if n:
                durum, neden, anahtar = "karantina", f"{n}:{ayr}", ""
            else:
                durum, neden, anahtar = "normal", "", o._kararli_anahtar(kayit)
                beklenen[depo].append((kimlik, anahtar))
        hesap[depo][durum] += 1
        if durum != "normal":
            disari.append({"depo": depo, "kaynak_turu": tur, "kimlik": kimlik, "durum": durum, "gerekce": neden})
        kayit_satirlari.append([depo, tur, kimlik, icerik, durum, neden, anahtar])

    gorulen_tablo = set()
    with duckdb.connect(str(korunan), read_only=True) as db:
        for ham in hd._tablo_satirlari(db):
            t = ham["_depo"]
            gorulen_tablo.add(t)
            if ham.get("_hata"):
                hesap[t]["tablo_okunamadi"] += 1
                continue
            pk = (env.get(t) or {}).get("birincil_anahtar") or []
            kimlik = json.dumps([ham["_kolon"].get(c) for c in pk], default=str, ensure_ascii=False) if pk \
                else f"_sira:{ham['_sira']}"
            isle(t, "tablo", kimlik, _icerik_ozeti(ham["_kolon"]), hd._kayit_from_tablo(ham, cfg))
        for t in env:
            if t in gorulen_tablo:
                continue
            pk = env[t]["birincil_anahtar"]
            kol = ", ".join(f'"{c}"' for c in pk) if pk else "rowid"
            for row in db.execute(f'SELECT {kol} FROM "{t}"').fetchall():
                kimlik = json.dumps(list(row), default=str, ensure_ascii=False)
                hesap[t]["kaynak"] += 1
                if t in OKUMA_DISI_TABLO:
                    hesap[t]["okuma_disi"] += 1
                    disari.append({"depo": t, "kaynak_turu": "tablo", "kimlik": kimlik, "durum": "okuma_disi",
                                   "gerekce": OKUMA_DISI_TABLO[t]})
                    kayit_satirlari.append([t, "tablo", kimlik, "", "okuma_disi", OKUMA_DISI_TABLO[t], ""])
                else:
                    hesap[t]["aciklanamayan"] += 1
                    kayit_satirlari.append([t, "tablo", kimlik, "", "aciklanamayan", "tablo okuma yoluna girmedi", ""])

    # Dosya kaynakları: her dosya ve listesi açık depo eşlemesiyle, öğe öğe.
    dosya_eslemesi = []
    for dosya in cfg.get("dosyalar") or []:
        yol = Path(dosya["yol"]) if Path(dosya["yol"]).is_file() else kok / dosya["yol"]
        depo = f"dosya:{dosya['yol']}"
        giris = {"dosya": dosya["yol"], "depo": depo, "sinif": dosya.get("sinif"), "motor": dosya.get("motor"),
                 "listeler": {}, "var": yol.is_file(), "sha256": sha256(yol) if yol.is_file() else None}
        if not yol.is_file():
            hesap[depo]["aciklanamayan"] += 1
            kayit_satirlari.append([depo, "dosya", dosya["yol"], "", "aciklanamayan", "dosya_yok", ""])
            dosya_eslemesi.append(giris)
            continue
        veri = json.loads(yol.read_text(encoding="utf-8"))
        for liste in dosya.get("listeler") or []:
            ogeler = veri.get(liste)
            giris["listeler"][liste] = len(ogeler) if isinstance(ogeler, list) else None
            if not isinstance(ogeler, list):
                hesap[depo]["aciklanamayan"] += 1
                kayit_satirlari.append([depo, "dosya", f"{liste}", "", "aciklanamayan", "liste_yok", ""])
                continue
            for i, oge in enumerate(ogeler):
                payload = oge if isinstance(oge, dict) else {"ham": str(oge)}
                kayit = {"depo": depo, "key": f"{liste}:{i}:{payload.get('il') or ''}:{payload.get('urun') or payload.get('id') or ''}",
                         "kind": dosya["sinif"], "payload": payload, "sources": [str(payload.get("url") or dosya["yol"])]}
                isle(depo, "dosya", f"{liste}:{i}", _icerik_ozeti(payload), kayit)
        dosya_eslemesi.append(giris)

    # Gerçek okuma akışı: depo bazında, sırasıyla beklenen anahtarlarla karşılaştırılır.
    akis = defaultdict(list)
    for h in o.hazine_kayitlari(str(korunan), kok=kok):
        akis[str(h.get("depo"))].append(h["anahtar"])
    okuma = getattr(o.hazine_kayitlari, "sayac", {}) or {}
    uyusmayan_kimlik = defaultdict(list)
    for depo in set(akis) | set(beklenen):
        b, a = beklenen.get(depo, []), akis.get(depo, [])
        hesap[depo]["akis_okunan"] = len(a)
        for i in range(max(len(a), len(b))):
            if i >= len(b):
                uyusmayan_kimlik[depo].append(f"akista_fazla#{i}:{a[i]}")
            elif i >= len(a) or a[i] != b[i][1]:
                uyusmayan_kimlik[depo].append(b[i][0])
    tablo, tutmayan = {}, {}
    for depo in sorted(set(hesap) | set(env)):
        h = hesap[depo]
        aciklanamayan = (h["aciklanamayan"] + h["tablo_okunamadi"] + len(uyusmayan_kimlik.get(depo, []))
                         + (h["kaynak"] - h["normal"] - h["karantina"] - h["ayrismayan"] - h["okuma_disi"]
                            - h["aciklanamayan"]))
        env_satir = (env.get(depo) or {}).get("satir")
        satir = {"kaynak_turu": "dosya" if depo.startswith("dosya:") else "tablo", "kaynak": h["kaynak"],
                 "envanter_satir": env_satir, "normal": h["normal"], "karantina": h["karantina"],
                 "ayrismayan": h["ayrismayan"], "okuma_disi": h["okuma_disi"], "akis_okunan": h["akis_okunan"],
                 "akis_anahtar_uyusmayan": len(uyusmayan_kimlik.get(depo, [])), "tablo_okunamadi": h["tablo_okunamadi"]}
        if env_satir is not None and env_satir != h["kaynak"]:
            aciklanamayan += abs(env_satir - h["kaynak"])
        satir["aciklanamayan"] = aciklanamayan
        satir["tutuyor"] = aciklanamayan == 0 and h["akis_okunan"] == h["normal"]
        tablo[depo] = satir
        if not satir["tutuyor"]:
            tutmayan[depo] = dict(satir, kimlik_ornek=uyusmayan_kimlik.get(depo, [])[:20])
    karantina_kirilim = defaultdict(lambda: defaultdict(int))
    for d in disari:
        karantina_kirilim[d["depo"]][f"{d['durum']}:{d['gerekce']}"] += 1
    # Okuma akışının kendi sayacı ile bağımsız karantina sayımı da tutmalı.
    akis_karantina = {k.split(":", 1)[1]: v for k, v in okuma.items() if k.startswith("karantina:")}
    bagimsiz_karantina = defaultdict(int)
    for d in disari:
        if d["durum"] == "karantina":
            bagimsiz_karantina[d["gerekce"].split(":")[0]] += 1
    sayac_tutuyor = akis_karantina == dict(bagimsiz_karantina)
    if rapor_dizin:
        with (Path(rapor_dizin) / "T6_kayit_hesabi.csv").open("x", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["depo", "kaynak_turu", "kimlik", "icerik_ozeti", "durum", "gerekce", "beklenen_anahtar"])
            w.writerows(kayit_satirlari)
    return {"depo": tablo, "tutmayan_depo": tutmayan, "dosya_depo_eslemesi": dosya_eslemesi,
            "karsilastirma_disi": {"sayi": len(disari), "kirilim": {k: dict(v) for k, v in karantina_kirilim.items()},
                                   "kayitlar": disari},
            "karantina_sayaci": {"okuma_akisi": akis_karantina, "bagimsiz": dict(bagimsiz_karantina),
                                 "tutuyor": sayac_tutuyor},
            "okuma_sayaci": okuma, "kayit_hesabi_dosyasi": "T6_kayit_hesabi.csv" if rapor_dizin else None}


def kopya_karsilastir(korunan, kopya, env):
    """Korunan kaynak ile bir çalışma kopyası: her tabloda birincil anahtar kimliğiyle eksik, fazla ve içeriği farklı
    kayıtlar. Fark kimlikleriyle döner; boş fark = kayıt kayıt eşit."""
    import duckdb
    sonuc = {}
    with duckdb.connect() as db:
        db.execute(f"ATTACH '{korunan}' AS a (READ_ONLY)")
        db.execute(f"ATTACH '{kopya}' AS b (READ_ONLY)")
        b_tablo = {r[0] for r in db.execute("SELECT table_name FROM duckdb_tables() WHERE database_name='b'").fetchall()}
        for t, v in env.items():
            if t not in b_tablo:
                sonuc[t] = {"tablo_yok": True}
                continue
            pk = ", ".join(f'"{c}"' for c in v["birincil_anahtar"])
            q = (f'WITH A AS (SELECT {pk}, hash(x) h FROM a."{t}" x), B AS (SELECT {pk}, hash(x) h FROM b."{t}" x) ')
            eksik = db.execute(q + f"SELECT {pk} FROM A ANTI JOIN B USING ({pk})").fetchall()
            fazla = db.execute(q + f"SELECT {pk} FROM B ANTI JOIN A USING ({pk})").fetchall()
            farkli = db.execute(q + f"SELECT {', '.join('A.' + c for c in pk.split(', '))} FROM A JOIN B USING ({pk}) "
                                "WHERE A.h <> B.h").fetchall()
            if eksik or fazla or farkli:
                sonuc[t] = {"eksik": len(eksik), "fazla": len(fazla), "icerik_farkli": len(farkli),
                            "kimlik_ornek": [json.dumps(list(r), default=str) for r in (eksik + fazla + farkli)[:20]]}
        for t in sorted(b_tablo - set(env)):
            sonuc[t] = {"kopyada_fazla_tablo": True}
    return sonuc


KURAL = ("FAIL: herhangi bir zorunlu kontrol başarısız, işçi çalışmadı/durdu ya da T6 başarısız (FAIL her zaman önce gelir). "
         "EKSIK: başarısızlık yok ama zorunlu T1–T6'dan biri atlandı ya da koşulmadı; atlananlar ayrıca listelenir, PASS "
         "sayılmaz. PASS: yalnız T1–T6'nın tamamı koştu ve hepsi geçti.")


def genel_sonuc(isci_durumu, senaryolar, t6):
    """(genel, basarisiz_listesi, atlanan_listesi). Saf fonksiyon: önceki koşulardan durum taşımaz."""
    basarisiz, atlanan = [], []
    if isci_durumu != "senaryolar_kostu":
        basarisiz.append(f"isci:{isci_durumu}")
    for ad in ZORUNLU:
        s = senaryolar.get(ad)
        if s is None:
            atlanan.append({"senaryo": ad, "neden": "kosulmadi"})
        elif s["durum"] == "basarisiz":
            basarisiz.append(f"{ad}:{s.get('durdu')}")
        elif s["durum"] == "atlandi":
            atlanan.append({"senaryo": ad, "neden": s.get("neden")})
        elif s["durum"] != "gecti":
            basarisiz.append(f"{ad}:bilinmeyen_durum:{s['durum']}")
    if t6.get("durum") != "gecti":
        basarisiz.append("T6")
    genel = "FAIL" if basarisiz else ("EKSIK" if atlanan else "PASS")
    return genel, basarisiz, atlanan


def ana(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--kaynak", required=True, help="data arşivinin KOPYASI (research.duckdb); okunur, değişmez")
    p.add_argument("--cikti", required=True, help="yeni, boş dizin (rapor, korunan kopya, çalışma kopyaları)")
    p.add_argument("--yeni-anahtar", default="", help="modul:fonksiyon (fonksiyon(tablo, ham) -> anahtar)")
    p.add_argument("--kimlik-katmani", default="", help="modul:sinif — servisin geçiş katmanı (calistir(kimlik=...))")
    p.add_argument("--senaryo", nargs="*", default=list(SENARYOLAR))
    p.add_argument("--isci", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    cikti = Path(a.cikti)
    if a.isci:
        r = isci(cikti / "korunan" / "research.duckdb", cikti / "calisma", cikti / "rapor", a.yeni_anahtar, a.senaryo,
                 a.kimlik_katmani)
        (cikti / "rapor" / "isci.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
        return 0
    cikti.mkdir(parents=True)  # var olan dizin kabul edilmez: eski raporlarla karışmaz
    kaynak_sha_once = sha256(a.kaynak)
    korunan = koru(a.kaynak, cikti / "korunan")
    korunan_sha_once = sha256(korunan)
    env = envanter(korunan)
    for d in ("calisma", "rapor"):
        (cikti / d).mkdir()
    komut = [sys.executable, "-I", str(Path(__file__).resolve()), "--kaynak", str(a.kaynak), "--cikti", str(cikti),
             "--isci", "--senaryo", *a.senaryo] + (["--yeni-anahtar", a.yeni_anahtar] if a.yeni_anahtar else []) \
        + (["--kimlik-katmani", a.kimlik_katmani] if a.kimlik_katmani else [])
    if os.getuid() == 0:
        for d in ("calisma", "rapor"):
            os.chown(cikti / d, UID_YETKISIZ, UID_YETKISIZ)
        komut = ["setpriv", f"--reuid={UID_YETKISIZ}", f"--regid={UID_YETKISIZ}", "--clear-groups",
                 "--inh-caps=-all", "--bounding-set=-all"] + komut
    ortam = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(cikti / "calisma"), "PYTHONHASHSEED": "0",
             "PYTHONPATH": str(ROOT)}
    if os.environ.get("TMPDIR"):
        ortam["TMPDIR"] = os.environ["TMPDIR"]
    k = subprocess.run(komut, env=ortam, capture_output=True, text=True)
    isci_yol = cikti / "rapor" / "isci.json"
    isci_r = json.loads(isci_yol.read_text(encoding="utf-8")) if isci_yol.exists() else {
        "durum": "durduruldu", "neden": "isci_sonuc_yazmadi", "cikis": k.returncode, "stderr": k.stderr[-4000:]}
    korunan_sha_sonra, kaynak_sha_sonra = sha256(korunan), sha256(a.kaynak)
    t6 = {"korunan_sha256_once": korunan_sha_once, "korunan_sha256_sonra": korunan_sha_sonra,
          "kaynak_sha256_once": kaynak_sha_once, "kaynak_sha256_sonra": kaynak_sha_sonra,
          "korunan_kaynak_degismedi": korunan_sha_once == korunan_sha_sonra == kaynak_sha_once,
          "kaynak_degismedi": kaynak_sha_once == kaynak_sha_sonra,
          "envanter": env, "mantiksal": mantiksal_esitlik(korunan, env, cikti / "rapor")}
    kopyalar = {}
    for kd in sorted((cikti / "calisma").glob("T*/research.duckdb")):
        kopyalar[kd.parent.name] = {"fark": kopya_karsilastir(korunan, kd, env)}
    t6["calisma_kopyalari"] = kopyalar
    t6["kontroller"] = {
        "korunan_sha_degismedi": t6["korunan_kaynak_degismedi"], "kaynak_sha_degismedi": t6["kaynak_degismedi"],
        "depo_hesabi_tutuyor": not t6["mantiksal"]["tutmayan_depo"],
        "karantina_sayaci_tutuyor": t6["mantiksal"]["karantina_sayaci"]["tutuyor"],
        "calisma_kopyalari_kayit_kayit_esit": all(not v["fark"] for v in kopyalar.values()),
    }
    t6["durum"] = "gecti" if all(t6["kontroller"].values()) else "basarisiz"
    sen = isci_r.get("senaryolar") or {}
    # Üç ayrı işçi durumu; birbirine karıştırılmaz ve hiçbiri tek başına başarı değildir.
    if not isci_yol.exists():
        isci_durumu = "isci_calismadi"      # süreç başlayamadı / sonuç yazamadı (erişim, yorumlayıcı, çökme)
    elif "senaryolar" not in isci_r:
        isci_durumu = "isci_durdurdu"       # çalıştı ama güvenlik koşulu sağlanmadı; senaryo başlatılmadı
    else:
        isci_durumu = "senaryolar_kostu"    # senaryolar koştu; sonuçları ayrıca değerlendirilir
    genel, basarisiz, atlanan = genel_sonuc(isci_durumu, sen, t6)
    rapor = {"genel_sonuc": genel, "isci_durumu": isci_durumu, "basarisiz": basarisiz, "atlanan": atlanan,
             "kural": KURAL, "yeni_anahtar": a.yeni_anahtar or None,
             "kimlik_katmani": a.kimlik_katmani or None, "isci": isci_r, "T6": t6, "isci_cikis": k.returncode}
    (cikti / "rapor" / "rapor.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps({"genel_sonuc": genel, "basarisiz": basarisiz, "atlanan": atlanan, "T6": t6["durum"],
                      "senaryolar": {s: (v["durum"], v.get("durdu")) for s, v in sen.items()},
                      "isci_durumu": isci_durumu}, ensure_ascii=False))
    return {"PASS": 0, "FAIL": 1, "EKSIK": 3}[genel]


if __name__ == "__main__":
    raise SystemExit(ana())
