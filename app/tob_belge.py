"""TOB/TAGEM belge işleme (aşama 2): keşfedilen PDF'ler Docling ile okunur, Türkçe kural tabanlı alan çıkarımı yapılır.

Yeni motor değildir. Kullanılan mevcut parçalar:
  - `app.source_files.fetch`  koşullu indirme (ETag / Last-Modified) ve SHA-256; değişmeyen belge yeniden işlenmez.
  - `app.comparison.science_fulltext`  Docling dönüştürme (`convert`), blok/tablo yapısı (`blocks_from_docling`),
    bölümleme (`sectioned`), cümle ve alıntı (`sentences`, `quote`), sayı ve tablo eşleşmesi (`numbers`, `table_matches`).
  - `app.pdf_tables.number`  Türkçe/İngilizce sayı biçimi; belirsizse değer alınmaz.
  - `app.robots_gate`  her belge adresi için robots.txt.

Girdi: `app.tob_envanter` erişim hafızasındaki `belge` tablosu (PDF bağlantıları; kaynak kimliği ve il ile).
Her belge için (§5) yalnız belgede yazanı alıntı + sayfa olarak çıkarır:
  başlık, kurum, tarih (belgede yazan yıl), bölge (il/ilçe), ürün, amaç, yöntem/deneme deseni, kullanılan girdiler,
  kontrol grubu, tablolar, verim sonuçları, ekonomik sonuçlar, istatistiksel anlamlılık, sınırlılıklar,
  uygulanabilirlik/öneri, kaynak bağlantısı, sayfa numarası, lisans.
Bulunmayan alan boş kalır; tahmin yapılmaz. Lisans belgede yazmıyorsa "belgede belirtilmemiş" yazılır (kamu belgesi
olması yeniden yayın izni sayılmaz; yayın editör kararıdır).

Sayısal kayıt: tablolardaki etiketli sayısal hücreler (satır etiketi + sütun başlığı + ham hücre + sayı + birim).
Birim sütun başlığında ya da satır etiketinde açıkça yazmıyorsa birim boş kalır ve kayıt `dogrulama` kuyruğuna gider.
Okunamayan tablo (tek satır, boş hücreler, sayısal hücresi olmayan) ve Docling hatası da doğrulama kuyruğundadır.

Tekillik: belge içerik özetiyle (SHA-256) tekildir; farklı adreslerden gelen aynı dosya tek belgedir, adresleri
`kopyalar` olarak tutulur. Aynı kökenden (aynı belge ya da aynı kurumun aynı çalışmasının yayınları) gelen kayıtlar
bağımsız doğrulama sayılmaz: her kayıt `koken` (belge özeti) taşır; `corroboration` bağımsızlığı bu alanla ayırır.

Sunucu sınırları (4 GB / 4 CPU): parti küçüktür (varsayılan 3 belge), belgeler sıralı işlenir, sayfa ve bayt sınırı,
toplam süre bütçesi; geçici dosyalar `TemporaryDirectory` ile silinir, ham PDF saklanmaz. Docling kurulu değilse adım
istek göndermeden "docling kurulu değil" der ve damga yazmaz.

    python -m app.tob_belge CIKTI --durum DURUM/tob-erisim.sqlite3 [--son DAMGA]
"""
import argparse
import hashlib
import json
import re
import time
import urllib.parse
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import tob_envanter as te

V2_KATMAN = "Kaynak keşfi"
ARALIK_SAAT = 6
ODALAR = te.ROOT / "config" / "ziraat_odalari.json"
YONTEM = "Docling + Türkçe kural tabanlı ayrıştırma (yapay zekâ yok)"

TR_BOLUMLER = {
    "abstract": ["özet", "abstract", "yönetici özeti"],
    "introduction": ["giriş", "önsöz", "sunuş"],
    "aim": ["amaç", "projenin amacı", "çalışmanın amacı", "amaç ve kapsam"],
    "methods": ["materyal ve yöntem", "materyal ve metot", "yöntem", "metot", "materyal", "deneme deseni", "araştırma yöntemi"],
    "results": ["bulgular", "bulgular ve tartışma", "araştırma bulguları", "sonuçlar ve tartışma"],
    "discussion": ["tartışma"],
    "conclusion": ["sonuç", "sonuçlar", "sonuç ve öneriler", "öneriler", "değerlendirme"],
    "limitations": ["sınırlılıklar", "kısıtlar"],
    "references": ["kaynaklar", "kaynakça", "yararlanılan kaynaklar", "ekler"],
}
DESEN = {
    "tesadüf blokları": r"tesadüf(i|ü)? blokl?ar(ı|i)?|tesadüf parselleri",
    "bölünmüş parseller": r"bölünmüş parsel",
    "faktöriyel deneme": r"faktöriyel",
    "tam şansa bağlı": r"tam şansa bağlı|tesadüfi? parseller",
    "tarla denemesi": r"tarla denemes|tarla koşullarında|üretici tarlasında|demonstrasyon",
    "sera denemesi": r"sera koşullarında|sera denemes|saksı denemes",
    "laboratuvar": r"laboratuvar koşullarında|in vitro",
    "hayvan denemesi": r"besleme denemes|hayvanlar .{0,40}gruplara ayrıl|rasyon(lar)? ile beslen",
    "anket / görüşme": r"anket|yüz yüze görüşme|işletme(ler)?den .{0,20}veri",
    "maliyet analizi": r"maliyet analizi|kısmi bütçe|fayda[- /]masraf|brüt kâr|brüt kar|net kâr|net kar|başabaş",
}
AMAC = re.compile(r"\b(amac(ı|ıyla|ıdır)|amaçlanm(ış|aktadır)|hedeflenm(iş|ektedir))\b", re.I)
KONTROL = re.compile(r"\b(kontrol (grubu|parseli|uygulaması|konusu)|tanık( parsel| uygulama)?|kontrol olarak|uygulama yapılmayan)\b", re.I)
GIRDI = re.compile(r"\b(gübre|azot|fosfor|potasyum|N\s*/\s*da|kg\s*/\s*da\s+(N|P2O5|K2O)|sulama suyu|ilaç|pestisit|tohum(luk)?|fide|yem|rasyon|mazot|işçilik)\b", re.I)
VERIM = re.compile(r"\b(verim|dane verimi|meyve verimi|süt verimi|canlı ağırlık|günlük canlı ağırlık artışı|yem dönüşüm)\w*", re.I)
VERIM_BIRIM = re.compile(r"(kg\s*/\s*da|ton\s*/\s*ha|kg\s*/\s*ha|kg\s*/\s*dekar|kg\s*/\s*gün|kg\s*/\s*baş|litre\s*/\s*gün|lt\s*/\s*gün|g\s*/\s*gün|%)", re.I)
EKONOMI = re.compile(r"\b(maliyet|TL\s*/\s*(da|dekar|ha|kg|baş|ton)|gelir|kâr|kar\b|fayda|masraf|getiri|karlılık|kârlılık|başabaş|ekonomik)\w*", re.I)
ANLAM = re.compile(r"(p\s*[<≤=]\s*0?[.,]\d+|istatistik(i|sel) (olarak )?(önemli|anlamlı)|önemli (bulunmuş|bulunmamış|farklılık)|"
                   r"varyans analizi|Duncan|LSD|Tukey|t[- ]testi|ki[- ]kare)", re.I)
SINIR = re.compile(r"\b(sınırlı(dır|lık)?|dikkatle (değerlendirilmeli|yorumlanmalı)|daha fazla (araştırma|çalışma)|"
                   r"tek (yıl|yer|lokasyon)|genellenemez|yeterli (veri|örnek) (yok|bulunmamaktadır))\b", re.I)
ONERI = re.compile(r"\b(önerilmektedir|önerilir|tavsiye edil(ir|mektedir)|uygulanabilir|kullanılabilir|yaygınlaştırıl)\w*", re.I)
LISANS = re.compile(r"(CC[- ]BY(?:[- ](?:NC|SA|ND))*(?:[- ]\d\.\d)?|Creative Commons[^.\n]{0,60}|"
                    r"(her hakkı|tüm hakları) saklıdır|izin alınmadan .{0,40}(çoğaltılamaz|kullanılamaz)|kaynak gösterilerek)", re.I)
YAZAR = re.compile(r"^\s*(proje yürütücüsü|yürütücü|hazırlayan(lar)?|yazar(lar)?|araştırmacı(lar)?|proje ekibi|editör(ler)?)\s*[:：]\s*(.{3,200})", re.I | re.M)
SURE = re.compile(r"((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2})\s+yıl(lar)?ı|(\d+|iki|üç|dört|beş)\s+yıl\s+(süreyle|boyunca)|"
                  r"((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2})\s+(üretim|yetiştirme)\s+sezon", re.I)
YIL = re.compile(r"(?<!\d)(19[5-9]\d|20[0-2]\d)(?!\d)")
BIRIM_BASLIK = re.compile(r"\(([^()]{1,20})\)|\b(kg\s*/\s*da|ton\s*/\s*ha|kg\s*/\s*ha|TL\s*/\s*\w+|TL|ton|kg|da|ha|%|adet|baş|litre|lt)\b", re.I)


AJAN = "AgroEngineResearch"  # source_intake.AGENT ile aynı ajan adı (robots denetimi)
TR_CUMLE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9(\"'])")


def cumleler(metin):
    return [s.strip() for s in TR_CUMLE.split(metin) if len(s.strip()) > 20]


def _kucuk(s):
    return (s or "").replace("İ", "i").replace("I", "ı").lower()


def _cfg(c):
    b = c["belge_isleme"]
    return {"sections": TR_BOLUMLER, "quote_chars": b["alinti_karakter"], "per_category": b["kategori_basina"],
            "max_pages": b["en_cok_sayfa"]}


def ilceler(yol=ODALAR):
    """{il: [ilçe]} — ziraat odaları listesinden (kaynağı dosyada)."""
    try:
        out = {}
        for o in json.loads(Path(yol).read_text(encoding="utf-8"))["odalar"]:
            if o.get("ilce"):
                out.setdefault(o["il"], []).append(o["ilce"])
        return out
    except (OSError, ValueError, KeyError):
        return {}


def _kelime(metin, sozcuk):
    return re.search(r"(?<![\wçğıöşü])" + re.escape(_kucuk(sozcuk)) + r"(?![a-zçğıöşü])", metin) is not None


# ---------- alan çıkarımı (§5) ----------

def _isabetler(birimler, desen, cfg, etiket=None):
    from app.comparison import science_fulltext as sf
    out, gor = [], set()
    for s, b in birimler:
        if desen.search(s) and s not in gor:
            gor.add(s)
            out.append({"metin": sf.quote(s, cfg["quote_chars"]), "sayfa": b.get("page"), "bolum": b["section"],
                        **({"etiket": etiket} if etiket else {})})
            if len(out) >= cfg["per_category"]:
                break
    return out


def alanlar(bloklar, tablolar, cfg, kayit, sozluk, iller, ilce_listesi, konular=None):
    """Bloklar ve tablolardan §5 alanları. Döner sözlük; bulunmayan alan None ya da boş liste."""
    konular = konular or {}
    from app.comparison import science_fulltext as sf
    # Türkçe büyük İ: str.lower() birleşik nokta üretir ("GİRİŞ" → "gi̇ri̇ş"); bölüm başlığı eşleşmesi için düzeltilir.
    sb = sf.sectioned([{**b, "text": b["text"].replace("İ", "i")} if b["kind"] == "heading" else b for b in bloklar], cfg)
    asil = {id(x): b["text"] for x, b in zip(sb, bloklar)}
    govde = [b for b in sb if b["kind"] == "text" and b["section"] != "references"]
    birim = lambda bolumler=None: [(s, b) for b in govde if bolumler is None or b["section"] in bolumler for s in cumleler(b["text"])]  # noqa: E731
    tum = birim()
    yontem_b = birim({"methods"}) or tum
    sonuc_b = birim({"results", "conclusion", "abstract", "discussion"}) or tum
    metin = _kucuk(" ".join(b["text"] for b in govde))
    baslik = next((asil[id(b)] for b in sb if b["kind"] == "heading" and len(b["text"]) > 10), None)
    # Yıl yalnız ön kısım ve gövdeden (kaynakçadaki atıf yılları sayılmaz); belgede yazan yıl, tahmin değil.
    yillar = Counter(int(y) for y in YIL.findall(" ".join(b["text"] for b in sb[:40] if b["section"] != "references")))
    urunler = sorted(k for k, ad in sozluk.items() if any(_kelime(metin, a) for a in ad))
    il_bulunan = sorted(il for il in iller if _kelime(metin, il))
    ilce_bulunan = sorted({f"{il}/{ilce}" for il in (il_bulunan or ([kayit["il"]] if kayit.get("il") else []))
                           for ilce in ilce_listesi.get(il, []) if _kelime(metin, ilce)})
    desen = []
    for ad, d in DESEN.items():
        desen += _isabetler(yontem_b, re.compile(d, re.I), cfg, ad)
    def sayili(desen_, birimler):  # noqa: E306
        out = []
        for s, b in birimler:
            if desen_.search(s) and sf.numbers(s):
                tm = sf.table_matches(sf.numbers(s), tablolar)
                out.append({"metin": sf.quote(s, cfg["quote_chars"]), "sayfa": b.get("page"), "bolum": b["section"],
                            "sayilar": sf.numbers(s)[:6], "tablo_eslesmesi": tm,
                            "eslesme": "tabloyla eşleşti" if tm else "yalnız metinde"})
            if len(out) >= cfg["per_category"]:
                break
        return out
    lis = LISANS.search(" ".join(b["text"] for b in sb))
    on = "\n".join(asil[id(b)] for b in sb[:40] if b["section"] in ("front", "abstract"))
    yazarlar = [{"rol": m.group(1), "metin": m.group(6).strip()[:200]} for m in YAZAR.finditer(on)][:cfg["per_category"]]
    return {
        "baslik": sf.quote(baslik, 200) if baslik else None,
        "kurum": kayit.get("kurum"),
        "tarih": {"yil": yillar.most_common(1)[0][0], "dayanak": "belgenin ilk sayfalarında en sık geçen yıl"} if yillar else None,
        "bolge": {"kesif_ili": kayit.get("il"), "metindeki_iller": il_bulunan, "metindeki_ilceler": ilce_bulunan},
        "urunler": urunler,
        "amac": _isabetler(birim({"aim", "abstract", "introduction"}) or tum, AMAC, cfg),
        "yontem": {"bolum_bulundu": bool(birim({"methods"})), "desen": desen[:cfg["per_category"]]},
        "girdiler": _isabetler(yontem_b, GIRDI, cfg),
        "arastirmacilar": yazarlar,
        "deneme_suresi": _isabetler(yontem_b, SURE, cfg),
        "konular": sorted(k for k, ad in konular.items() if any(_kucuk(a) in metin for a in ad)),
        "kontrol_grubu": _isabetler(yontem_b, KONTROL, cfg),
        "tablolar": [{"no": t["index"], "sayfa": t["page"], "satir": len(t["rows"]), "baslik": [str(x)[:40] for x in t["rows"][0][:8]]}
                     for t in tablolar][:30],
        "verim": [r for r in sayili(VERIM, sonuc_b) if VERIM_BIRIM.search(r["metin"])],
        "ekonomik": sayili(EKONOMI, sonuc_b),
        "anlamlilik": _isabetler(tum, ANLAM, cfg),
        "sinirliliklar": _isabetler(birim({"limitations", "conclusion", "discussion"}) or tum, SINIR, cfg),
        "uygulanabilirlik": _isabetler(birim({"conclusion"}) or tum, ONERI, cfg),
        "kaynak": kayit["url"],
        "lisans": lis.group(0)[:80] if lis else "belgede belirtilmemiş",
        "bolumler": sorted({b["section"] for b in sb} - {"front"}),
    }


def sayisal_kayitlar(tablolar, koken, sinir):
    """Tablolardan etiketli sayısal hücreler + okunamayan tablolar. → (kayıtlar, doğrulama)."""
    from app.pdf_tables import number
    kayitlar, dogrulama = [], []
    for t in tablolar:
        rows = [[str(c).strip() for c in r] for r in t["rows"]]
        dolu = sum(1 for r in rows for c in r if c and c.lower() not in ("nan", "none", ""))
        if len(rows) < 2 or dolu < 4:
            dogrulama.append({"neden": "tablo okunamadı (satır ya da hücre yok)", "tablo": t["index"], "sayfa": t["page"]})
            continue
        baslik, adet = rows[0], 0
        for i, r in enumerate(rows[1:], start=1):
            etiket = r[0] if r and r[0] and number(r[0]) is None else None
            for j, hucre in enumerate(r[1:], start=1):
                deger = number(hucre)
                if deger is None:
                    continue
                sutun = baslik[j] if j < len(baslik) else ""
                b = BIRIM_BASLIK.search(sutun) or BIRIM_BASLIK.search(etiket or "")
                birim = (b.group(1) or b.group(2)).strip() if b else None
                k = {"anahtar": hashlib.sha256(f"{koken}|{t['index']}|{i}|{j}".encode()).hexdigest()[:24], "koken": koken,
                     "tablo": t["index"], "sayfa": t["page"], "satir": i, "sutun": j, "etiket": (etiket or "")[:120] or None,
                     "sutun_basligi": sutun[:120], "ham": hucre[:60], "deger": deger, "birim": birim}
                kayitlar.append(k)
                adet += 1
                if not etiket or not birim:
                    dogrulama.append({"neden": "birim yok" if etiket else "satır etiketi yok", "tablo": t["index"],
                                      "sayfa": t["page"], "anahtar": k["anahtar"]})
                if len(kayitlar) >= sinir:
                    return kayitlar, dogrulama
        if not adet:
            dogrulama.append({"neden": "tabloda sayısal hücre yok", "tablo": t["index"], "sayfa": t["page"]})
    return kayitlar, dogrulama


# ---------- durum ----------
DDL = """
CREATE TABLE IF NOT EXISTS dosya(url TEXT PRIMARY KEY, etag TEXT, last_modified TEXT, sha256 TEXT, size INTEGER,
  first_seen TEXT, last_seen TEXT, last_changed TEXT, status TEXT, durum TEXT, hata TEXT, sonraki_deneme TEXT);
CREATE TABLE IF NOT EXISTS islenen(sha256 TEXT PRIMARY KEY, url TEXT, kaynak_id TEXT, il TEXT, kopyalar TEXT, sayfa_sayisi INTEGER,
  tablo INTEGER, sayisal INTEGER, dogrulama INTEGER, sn REAL, ts TEXT, alanlar TEXT);
CREATE TABLE IF NOT EXISTS sayisal(anahtar TEXT PRIMARY KEY, koken TEXT, kaynak_id TEXT, il TEXT, urunler TEXT, yil INTEGER,
  tablo INTEGER, sayfa INTEGER, satir INTEGER, sutun INTEGER, etiket TEXT, sutun_basligi TEXT, ham TEXT, deger TEXT, birim TEXT,
  url TEXT);
CREATE TABLE IF NOT EXISTS dogrulama(koken TEXT, url TEXT, neden TEXT, tablo INTEGER, sayfa INTEGER, anahtar TEXT, ts TEXT);
"""


def baglan(yol):
    db = te.baglan(yol)
    db.executescript(DDL)
    return db


def bekleyenler(db, simdi, parti):
    """Henüz işlenmemiş ya da yeniden deneme zamanı gelmiş PDF bağlantıları (ilk görülme sırasıyla)."""
    return db.execute(
        "SELECT b.url, b.kaynak_id, b.il, b.metin FROM belge b LEFT JOIN dosya d ON d.url = b.url "
        "WHERE b.uzanti = 'pdf' AND (d.url IS NULL OR (d.durum <> 'islendi' AND d.durum <> 'degismedi' AND d.sonraki_deneme <= ?)) "
        # §4: 2010-2026 dönemi önce (adreste ya da bağlantı metninde yıl), sonra ilk görülme sırası; eski arşiv de işlenir
        "ORDER BY CASE WHEN (b.url || ' ' || coalesce(b.metin, '')) GLOB '*20[12][0-9]*' THEN 0 ELSE 1 END, b.ilk_gorulme, b.url LIMIT ?", (simdi.isoformat(timespec="seconds"), parti)).fetchall()


def _dosya_yaz(db, url, meta, durum, hata, simdi, gun=None):
    sonraki = (simdi + timedelta(days=gun)).isoformat(timespec="seconds") if gun else None
    m = meta or {}
    db.execute("INSERT OR REPLACE INTO dosya VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               (url, m.get("etag"), m.get("last_modified"), m.get("sha256"), m.get("size"), m.get("first_seen"),
                m.get("last_seen"), m.get("last_changed"), m.get("status"), durum, (hata or "")[:200] or None, sonraki))


def isle(db, satir, c, simdi, indir, donustur, robots_for, sozluk, iller, ilce_listesi, kurum_adi):
    """Tek belge. Döner: {"durum", ...}. İstisna fırlatmaz."""
    from app.comparison import science_fulltext as sf
    url, kaynak_id, il, metin = satir
    b = c["belge_isleme"]
    cfg = _cfg(c)
    t0 = time.monotonic()
    host = urllib.parse.urlsplit(url).hostname or ""
    if not url.startswith("https://") or not host.endswith(b["izinli_alan_soneki"]):
        _dosya_yaz(db, url, None, "kapsam_disi", "yalnız https ve resmî .gov.tr alan adı", simdi, 365)
        return {"url": url, "durum": "kapsam_disi"}
    try:
        rp = robots_for(f"https://{host}/robots.txt")
        if not rp.can_fetch(AJAN, url):
            _dosya_yaz(db, url, None, "robots_yasagi", str(getattr(rp, "reason", ""))[:160], simdi, 30)
            return {"url": url, "durum": "robots_yasagi"}
    except Exception as e:  # noqa: BLE001
        _dosya_yaz(db, url, None, "hata", f"robots: {e}", simdi, 3)
        return {"url": url, "durum": "hata", "neden": te.neden(e)}
    eski = db.execute("SELECT etag, last_modified, sha256, size, first_seen, last_seen, last_changed, status FROM dosya WHERE url=?",
                      (url,)).fetchone()
    meta = dict(zip(("etag", "last_modified", "sha256", "size", "first_seen", "last_seen", "last_changed", "status"), eski)) if eski else None
    try:
        got = indir(url, meta)
    except Exception as e:  # noqa: BLE001
        _dosya_yaz(db, url, meta, "hata", f"{type(e).__name__}: {e}", simdi, 7)
        return {"url": url, "durum": "hata", "neden": te.neden(e)}
    if got["status"] == "değişmedi":
        _dosya_yaz(db, url, got["meta"], "degismedi", None, simdi)
        return {"url": url, "durum": "degismedi"}
    data = got["data"] or b""
    if not data.startswith(b"%PDF"):
        _dosya_yaz(db, url, got["meta"], "pdf_degil", "PDF yerine başka içerik (engel/giriş sayfası olabilir); aşılmaz", simdi, 30)
        return {"url": url, "durum": "pdf_degil"}
    ozet = hashlib.sha256(data).hexdigest()
    var = db.execute("SELECT kopyalar FROM islenen WHERE sha256=?", (ozet,)).fetchone()
    if var:  # aynı içerik başka adresten: tek belge
        kop = sorted(set(json.loads(var[0] or "[]")) | {url})
        db.execute("UPDATE islenen SET kopyalar=? WHERE sha256=?", (json.dumps(kop), ozet))
        _dosya_yaz(db, url, got["meta"], "islendi", None, simdi)
        return {"url": url, "durum": "mukerrer", "koken": ozet}
    try:
        bloklar, tablolar = sf.blocks_from_docling(donustur(data, cfg))
    except Exception as e:  # noqa: BLE001 — Docling hatası doğrulama kuyruğuna
        _dosya_yaz(db, url, got["meta"], "hata", f"docling: {type(e).__name__}: {e}", simdi, 14)
        db.execute("INSERT INTO dogrulama VALUES (?,?,?,?,?,?,?)", (ozet, url, f"Docling okuyamadı: {type(e).__name__}", None, None, None,
                                                                    simdi.isoformat(timespec="seconds")))
        return {"url": url, "durum": "docling_hatasi", "hata": str(e)[:160]}
    kayit = {"url": url, "il": il, "kurum": kurum_adi.get(kaynak_id, kaynak_id), "baglanti_metni": metin}
    al = alanlar(bloklar, tablolar, cfg, kayit, sozluk, iller, ilce_listesi, c.get("konu_sozlugu"))
    sayi, dog = sayisal_kayitlar(tablolar, ozet, b["sayisal_kayit_siniri"])
    yil = (al["tarih"] or {}).get("yil")
    for k in sayi:
        db.execute("INSERT OR IGNORE INTO sayisal VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (k["anahtar"], ozet, kaynak_id, il, json.dumps(al["urunler"]), yil, k["tablo"], k["sayfa"], k["satir"],
                    k["sutun"], k["etiket"], k["sutun_basligi"], k["ham"], k["deger"], k["birim"], url))
    ts = simdi.isoformat(timespec="seconds")
    for d in dog:
        db.execute("INSERT INTO dogrulama VALUES (?,?,?,?,?,?,?)", (ozet, url, d["neden"], d.get("tablo"), d.get("sayfa"), d.get("anahtar"), ts))
    sayfa = max([x.get("page") or 0 for x in bloklar] + [0]) or None
    sn = round(time.monotonic() - t0, 2)
    db.execute("INSERT INTO islenen VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               (ozet, url, kaynak_id, il, json.dumps([url]), sayfa, len(tablolar), len(sayi), len(dog), sn, ts,
                json.dumps(al, ensure_ascii=False)))
    _dosya_yaz(db, url, got["meta"], "islendi", None, simdi)
    return {"url": url, "durum": "islendi", "koken": ozet, "tablo": len(tablolar), "sayisal": len(sayi), "dogrulama": len(dog), "sn": sn}


def pilot_kanit(db, pilotlar, sinir=5):
    """Pilot başına işlenmiş belgelerden kaynak, yöntem, bulgu (alıntı + sayfa). Ekonomik etki ve uygulanabilirlik yalnız
    belgede yazıyorsa; yoksa 'kanıt gerekli'."""
    rows = [(u, k, i, json.loads(a)) for u, k, i, a in db.execute("SELECT url, kaynak_id, il, alanlar FROM islenen")]
    out = []
    for p in pilotlar:
        kel = [_kucuk(x) for x in p["anahtar_sozcukler"]]
        es = [r for r in rows if any(k in _kucuk(" ".join([r[3].get("baslik") or ""] + [x["metin"] for x in r[3]["amac"]])) for k in kel)]
        ornek = []
        for u, k, i, a in es[:sinir]:
            ornek.append({"kaynak": u, "kurum": a["kurum"], "il": i, "baslik": a["baslik"], "yil": (a["tarih"] or {}).get("yil"),
                          "yontem": [d["etiket"] for d in a["yontem"]["desen"]] or "kanıt gerekli",
                          "bulgu": a["verim"][:2] or "kanıt gerekli", "ekonomik_etki": a["ekonomik"][:2] or "kanıt gerekli",
                          "uygulanabilirlik": a["uygulanabilirlik"][:2] or "kanıt gerekli"})
        out.append({"id": p["id"], "ad": p["ad"], "arastirma_sorusu": p["arastirma_sorusu"], "islenen_belge": len(es),
                    "bagimsiz_koken": len({u for u, *_ in es}), "kanitlar": ornek or "kanıt gerekli (işlenmiş belge yok)"})
    return out


def rapor(db, c, calisma, durum_kb=None):
    import resource
    say = lambda q: db.execute(q).fetchone()[0]  # noqa: E731
    sayisal = say("SELECT count(*) FROM sayisal")
    birimli = say("SELECT count(*) FROM sayisal WHERE birim IS NOT NULL AND etiket IS NOT NULL")
    adres = say("SELECT count(*) FROM dosya WHERE durum='islendi'")
    belge = say("SELECT count(*) FROM islenen")
    ru = resource.getrusage(resource.RUSAGE_SELF)
    al = [json.loads(a) for (a,) in db.execute("SELECT alanlar FROM islenen")]
    konu = Counter(k for a in al for k in a.get("konular", []))
    bilimsel = sum(1 for a in al if a["yontem"]["bolum_bulundu"] or a["yontem"]["desen"])
    ilce = {x for a in al for x in a["bolge"]["metindeki_ilceler"]}
    il = {x for a in al for x in a["bolge"]["metindeki_iller"]} | {a["bolge"]["kesif_ili"] for a in al if a["bolge"]["kesif_ili"]}
    return {
        "calisma": calisma,
        "yontem": YONTEM,
        "belge": {"kesfedilen_pdf": say("SELECT count(*) FROM belge WHERE uzanti='pdf'"), "islenen_benzersiz": belge,
                  "islenen_adres": adres, "mukerrer_adres": max(0, adres - belge),
                  "mukerrer_orani_yuzde": round(100 * max(0, adres - belge) / adres, 2) if adres else None,
                  "durum": dict(db.execute("SELECT durum, count(*) FROM dosya GROUP BY 1").fetchall())},
        "kayit": {"sayisal": sayisal, "etiket_ve_birimli": birimli, "dogrulama_kuyrugu": say("SELECT count(*) FROM dogrulama"),
                  "kaynak_baglantili_yuzde": 100.0 if sayisal else None,
                  "il_kapsami": say("SELECT count(DISTINCT il) FROM sayisal WHERE il IS NOT NULL"),
                  "urunlu": say("SELECT count(*) FROM sayisal WHERE urunler <> '[]'"),
                  "bilimsel_arastirma": bilimsel,
                  "not": "etiket_ve_birimli yapısal denetimdir (satır etiketi ve birim yazılı), editör doğrulaması değildir"},
        "kapsam": {"il": len(il), "ilce": len(ilce), "konular": dict(konu.most_common())},
        "dogrulama_nedenleri": dict(db.execute("SELECT neden, count(*) FROM dogrulama GROUP BY 1 ORDER BY 2 DESC").fetchall()),
        "pilotlar": pilot_kanit(db, c["pilotlar"]),
        "kaynak_tuketimi": {"cpu_sn": round(ru.ru_utime + ru.ru_stime, 1), "tepe_bellek_mb": round(ru.ru_maxrss / 1024, 1),
                            "durum_dosyasi_kb": durum_kb},
        "publish_enabled": False,
    }


def kanitlar(durum, urunler=(), sinir=20):
    """Motorların okuma noktası (§7): ürün anahtarıyla eşleşen işlenmiş TOB/TAGEM belgeleri. Salt okur; dosya yoksa boş.
    Aynı köken: aynı içerik özeti zaten tekildir; ayrıca aynı başlık (küçük harf, yalnız harf/rakam) bir köken grubu
    sayılır ve `bagimsiz_koken` yalnız farklı grupları sayar (aynı çalışmanın farklı kurumlarca yayını bağımsız değildir)."""
    import sqlite3
    if not durum or not Path(durum).exists():
        return {"belgeler": [], "bagimsiz_koken": 0}
    db = sqlite3.connect(f"file:{durum}?mode=ro", uri=True)
    try:
        rows = db.execute("SELECT sha256, url, kaynak_id, il, alanlar FROM islenen ORDER BY ts DESC").fetchall()
    except sqlite3.OperationalError:
        return {"belgeler": [], "bagimsiz_koken": 0}
    finally:
        db.close()
    out, gruplar = [], set()
    for ozet, url, kid, il, a in rows:
        a = json.loads(a)
        if urunler and not set(urunler) & set(a.get("urunler", [])):
            continue
        grup = re.sub(r"[^0-9a-zçğıöşü]", "", _kucuk(a.get("baslik") or "")) or ozet
        gruplar.add(grup)
        out.append({"koken": ozet, "koken_grubu": hashlib.sha256(grup.encode()).hexdigest()[:16], "kaynak": url, "kurum": a.get("kurum"),
                    "il": il, "baslik": a.get("baslik"), "yil": (a.get("tarih") or {}).get("yil"), "urunler": a.get("urunler"),
                    "konular": a.get("konular", []), "yontem": [d["etiket"] for d in a["yontem"]["desen"]],
                    "verim": a["verim"][:2], "ekonomik": a["ekonomik"][:2], "anlamlilik": bool(a["anlamlilik"]),
                    "lisans": a.get("lisans")})
        if len(out) >= sinir:
            break
    return {"belgeler": out, "bagimsiz_koken": len(gruplar)}


def docling_var():
    try:
        import docling  # noqa: F401
        return True
    except ImportError:
        return False


def calistir(cikti, durum, simdi=None, c=None, indir=None, donustur=None, robots_for=None, iller=None):
    from app import robots_gate, source_files
    from app import source_intake as si
    from app.comparison import science_fulltext as sf
    simdi = simdi or datetime.now(timezone.utc)
    c = c or te.yapilandirma()
    b = c["belge_isleme"]
    indir = indir or (lambda url, meta: source_files.fetch(url, meta, agent=si.AGENT, max_bytes=b["en_buyuk_bayt"]))
    donustur = donustur or sf.convert
    robots_for = robots_for or (lambda u: robots_gate.rules_for(u, si.fetch_robots))
    iller = iller if iller is not None else [x["ad"] for x in json.loads(te.ILLER.read_text(encoding="utf-8"))["iller"]]
    kurum_adi = {k["id"]: k["ad"] for k in te.envanter(c)}
    db = baglan(durum)
    secilen = bekleyenler(db, simdi, b["parti"])
    t0, sonuclar = time.monotonic(), []
    il_ilce = ilceler()
    for satir in secilen:  # sıralı: Docling bellekte bir belge
        if time.monotonic() - t0 > b["butce_sn"]:
            break
        sonuclar.append(isle(db, satir, c, simdi, indir, donustur, robots_for, c["urun_sozlugu"], iller, il_ilce, kurum_adi))
        db.commit()
    calisma = {"ts": simdi.isoformat(timespec="seconds"), "secilen": len(secilen), "islenen": len(sonuclar),
               "yarida_kalan": len(secilen) - len(sonuclar), "sure_sn": round(time.monotonic() - t0, 1),
               "sonuclar": sonuclar}
    out = rapor(db, c, calisma, round(Path(durum).stat().st_size / 1024, 1))
    db.close()
    Path(cikti).mkdir(parents=True, exist_ok=True)
    (Path(cikti) / "tob-belge.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({"calisma": {k: v for k, v in calisma.items() if k != "sonuclar"}, "belge": out["belge"], "kayit": out["kayit"]},
                     ensure_ascii=False))
    return out


def main(argv=None, simdi=None):
    from app import kaynak_kesfi as kk
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cikti")
    ap.add_argument("--durum", required=True, help="erişim hafızası (app.tob_envanter ile aynı sqlite)")
    ap.add_argument("--son", help="damga; verilirse en çok ARALIK_SAAT saatte bir çalışır")
    x = ap.parse_args(argv)
    if not docling_var():
        print(json.dumps({"atlandi": "docling kurulu değil (requirements-pdf.txt; sunucuda isteğe bağlı kurulum)"}, ensure_ascii=False))
        return None
    if x.son:
        try:
            son = datetime.fromisoformat(json.loads(Path(x.son).read_text())["ts"])
            if (simdi or datetime.now(timezone.utc)) - son < timedelta(hours=ARALIK_SAAT):
                print(json.dumps({"atlandi": f"son çalışma {ARALIK_SAAT} saatten yeni"}, ensure_ascii=False))
                return None
        except (OSError, ValueError, KeyError, TypeError):
            pass
    out = calistir(x.cikti, x.durum, simdi)
    if x.son:
        kk.damgala(x.son, simdi)
    return out


if __name__ == "__main__":
    main()
