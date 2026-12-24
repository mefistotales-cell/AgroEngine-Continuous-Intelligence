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
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import kayitlar

V2_KATMAN = "Kaynak keşfi"
ARALIK_SAAT = 1  # sürekli döngü (#425): saatte bir küçük parti; kurum başına bekleme süreleri ayrıca geçerli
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


def _desenler():
    """Türkçe deneme desenleri + bilimsel tam metin yapılandırmasındaki İngilizce desenler (aynı adla birleşir)."""
    try:
        en = json.loads((te.ROOT / "config" / "bilim_tam_metin.json").read_text(encoding="utf-8"))["designs"]
    except (OSError, ValueError, KeyError):
        en = {}
    out = dict(DESEN)
    for ad, d in en.items():
        out[ad] = f"(?:{out[ad]})|(?:{d})" if ad in out else d
    return out


DESEN = _desenler()
AMAC = re.compile(r"\b(amac(ı|ıyla|ıdır)|amaçlanm(ış|aktadır)|hedeflenm(iş|ektedir)|aim(ed|s)?\b|objectives?\b|purpose of (this|the) (study|research)|this study (was conducted|investigated|evaluated|aimed))", re.I)
KONTROL = re.compile(r"\b(kontrol (grubu|parseli|uygulaması|konusu)|tanık( parsel| uygulama)?|kontrol olarak|uygulama yapılmayan|control (group|plots?|treatment)|untreated (control|plots?)|as (a|the) control)\b", re.I)
GIRDI = re.compile(r"\b(gübre|azot|fosfor|potasyum|N\s*/\s*da|kg\s*/\s*da\s+(N|P2O5|K2O)|sulama suyu|ilaç|pestisit|tohum(luk)?|fide|yem|rasyon|mazot|işçilik|fertili[sz]er|nitrogen|phosphorus|potassium|irrigation water|pesticides?|seeds?|seedlings?|feed|diets?|ration|fuel|labou?r)\b", re.I)
VERIM = re.compile(r"\b(verim|dane verimi|meyve verimi|süt verimi|canlı ağırlık|günlük canlı ağırlık artışı|yem dönüşüm|yield|grain yield|milk yield|body weight|live ?weight|weight gain|daily gain|feed conversion|production)\w*", re.I)
VERIM_BIRIM = re.compile(r"(kg\s*/\s*da|ton\s*/\s*ha|kg\s*/\s*ha|kg\s*/\s*dekar|kg\s*/\s*gün|kg\s*/\s*baş|litre\s*/\s*gün|lt\s*/\s*gün|g\s*/\s*gün|%|t\s*ha\s*[-−–]?\s*1|kg\s*ha\s*[-−–]?\s*1|t\s*/\s*ha|g\s*/\s*day|g\s*day\s*[-−–]?\s*1|kg\s*/\s*day|kg\s*day\s*[-−–]?\s*1|L\s*/\s*day|kg\s*/\s*head)", re.I)
EKONOMI = re.compile(r"\b(maliyet|TL\s*/\s*(da|dekar|ha|kg|baş|ton)|gelir|kâr|kar\b|fayda|masraf|getiri|karlılık|kârlılık|başabaş|ekonomik|costs?\b|profit|income|revenue|net return|gross margin|benefit[- ]cost|economic|USD|US\$|€)\w*", re.I)
ANLAM = re.compile(r"(p\s*[<≤=]\s*0?[.,]\d+|istatistik(i|sel) (olarak )?(önemli|anlamlı)|önemli (bulunmuş|bulunmamış|farklılık)|"
                   r"varyans analizi|Duncan|LSD|Tukey|t[- ]testi|ki[- ]kare)", re.I)
SINIR = re.compile(r"\b(sınırlı(dır|lık)?|dikkatle (değerlendirilmeli|yorumlanmalı)|daha fazla (araştırma|çalışma)|"
                   r"tek (yıl|yer|lokasyon)|genellenemez|yeterli (veri|örnek) (yok|bulunmamaktadır)|limitations?|further (research|studies) (is|are)? ?needed|"
                   r"single (year|site|location)|should be interpreted with caution)\b", re.I)
ONERI = re.compile(r"\b(önerilmektedir|önerilir|tavsiye edil(ir|mektedir)|uygulanabilir|kullanılabilir|yaygınlaştırıl|recommended|can be used|could be used|suggest(ed|s)? that|is advised)\w*", re.I)
LISANS = re.compile(r"(CC[- ]BY(?:[- ](?:NC|SA|ND))*(?:[- ]\d\.\d)?|Creative Commons[^.\n]{0,60}|"
                    r"(her hakkı|tüm hakları) saklıdır|izin alınmadan .{0,40}(çoğaltılamaz|kullanılamaz)|kaynak gösterilerek)", re.I)
YAZAR = re.compile(r"^\s*(proje yürütücüsü|yürütücü|hazırlayan(lar)?|yazar(lar)?|araştırmacı(lar)?|proje ekibi|editör(ler)?)\s*[:：]\s*(.{3,200})", re.I | re.M)
SURE = re.compile(r"((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2})\s+yıl(lar)?ı|(\d+|iki|üç|dört|beş)\s+yıl\s+(süreyle|boyunca)|"
                  r"((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2})\s+(üretim|yetiştirme)\s+sezon", re.I)
YIL = re.compile(r"(?<!\d)(19[5-9]\d|20[0-2]\d)(?!\d)")


AJAN = "AgroEngineResearch"  # source_intake.AGENT ile aynı ajan adı (robots denetimi)
TR_CUMLE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9(\"'])")


def cumleler(metin):
    return [s.strip() for s in TR_CUMLE.split(metin) if len(s.strip()) > 20]


def _kucuk(s):
    return (s or "").replace("İ", "i").replace("I", "ı").lower()


def _bolumler():
    """Türkçe bölüm adları + bilimsel tam metin yapılandırmasındaki (İngilizce, Portekizce, İspanyolca) adlar: OpenAlex'ten
    gelen yabancı dildeki yayınlar da bölümlenir."""
    try:
        ek = json.loads((te.ROOT / "config" / "bilim_tam_metin.json").read_text(encoding="utf-8"))["sections"]
    except (OSError, ValueError, KeyError):
        ek = {}
    out = {k: list(v) for k, v in TR_BOLUMLER.items()}
    for k, v in ek.items():
        out.setdefault(k, [])
        out[k] += [x for x in v if x not in out[k]]
    return out


BOLUMLER = _bolumler()


def _cfg(c):
    b = c["belge_isleme"]
    return {"sections": BOLUMLER, "quote_chars": b["alinti_karakter"], "per_category": b["kategori_basina"],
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
        # Tablo yeri (no, sayfa, satır/sütun sayısı); tablo ve şekil kopyalanmaz.
        "tablolar": [{"no": t["index"], "sayfa": t["page"], "satir": len(t["rows"]), "sutun": max((len(r) for r in t["rows"]), default=0)}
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


# Ayrıştırıcı sürümü: tablo çıkarma kuralı değişince artar; eski sürümle işlenmiş belgeler isteğe bağlı yeniden işlenir
# (`belge_isleme.yeniden_isleme_parti`, varsayılan 0 = kapalı; açmak editör onayı ister).
#   1: ilk satır sütun başlığı, sayısal ilk sütun etiket sayılmaz.
#   3: ortalama ± hata hücresi (değer ortalama, hata `sapma`) ve önemlilik harfi/yıldızı (`onem`) okunur.
#   2: tanımlayıcı ilk sütun (GN 15), çok satırlı başlık ve birim mirası, Docling 0,1,2 sütun adları, istatistik satırı.
AYRISTIRICI_SURUMU = 3
# İlk sütun başlığı bu sözcüklerden biriyse o sütundaki sayısal/alfasayısal kodlar satır etiketidir ("GN 15").
TANIMLAYICI = re.compile(r"^(?:gn|genotypes?|genotip(?:ler)?|lines?|hat(?:lar)?|cultivars?|çeşit(?:ler)?|cesit(?:ler)?|"
                         r"varieties|variety|no|nr|number|sıra no|code|kod|accessions?|isolates?|izolat(?:lar)?|id|"
                         r"parsel(?:ler)?|plots?|treatments?|uygulama(?:lar)?|samples?|örnek(?:ler)?|ornek(?:ler)?)$", re.I)
# Bulgu değil istatistik satırı (silinmez, `tur: "istatistik"` ile işaretlenir).
ISTATISTIK = re.compile(r"^(?:lsd|cv|sd|se|sem|s\.e\.?m?|s\.d\.|std\.?|standard (?:error|deviation)|p|p[- ]?value|"
                        r"f|f[- ]?value|df|mean|means|average|ortalama|ort\.?|grand mean|genel ortalama|sig\.?|"
                        r"significance|önem(?:lilik)?|önem düzeyi|hsd|dmrt|r2|r²|cv ?\(%\))(?=$|[\s(:%*,.]|\d)", re.I)
# Tanımlayıcı sütundaki kod: sayı ya da kısa harf öneki + rakam ("15", "1105-W", "G3", "T-12", "BK 2").
KOD = re.compile(r"^[A-Za-zÇĞİÖŞÜçğıöşü]{0,4}[\s.-]?\d[\w./-]{0,15}$")
SIRA_BASLIK = re.compile(r"^(?:n|#|s\.? ?no|sıra|sira|sn)$", re.I)
BIRLESIK = re.compile(r"\S*\d\S*(?:\s+\S*\d\S*)+")  # "12.4 105.3 10.1": birleşmiş hücreler (± ile yazılan değer hariç)
BIRLESIK_ORAN = 0.05
YIL_BASLIK = re.compile(r"^(?:19|20)\d\d(?:\s*[-/]\s*(?:19|20)?\d\d)?$")
BOS = ("", "nan", "none", "null", "-")


def _bos(h):
    return (h or "").strip().lower() in BOS


# Birim kabı: parantez ya da köşeli parantez; içerik ancak bütün sözcükleri birim sözcüğüyse birimdir ("(large fish)",
# "(n=3)", "(2023)" birim değildir). Yanlış birim atamaktansa birimsiz bırakıp doğrulamaya göndermek yeğlenir.
KAP = re.compile(r"\(([^()]{1,30})\)|\[([^\[\]]{1,30})\]")
BIRIM_SOZCUK = {s.lower() for s in (
    "% ‰ °c ℃ °f ° c f o g kg mg µg μg ug ng t ton tonne tonnes da dekar dönüm ha m cm mm km µm μm m2 m² m3 m³ cm2 cm³ cm3 l lt "
    "litre liter ml µl μl tl usd $ € eur euro kcal cal kj mj j kwh wh kw w ppm ppb mmol µmol μmol mol meq cmol dsm ds ms "
    "cfu adet baş bas gün gun day days d h hr hour hours min s sn yıl yil year years ay month months hafta week weeks "
    "brix psu lux fw dw dm kuru yaş plant plants bitki tree trees ağaç fruit fruits meyve animal animals hayvan head cow "
    "inek feed yem fish balık per mt q kental").split()}
CIPLAK = re.compile(r"(?<![\w'’])(kg\s*/\s*da|ton\s*/\s*ha|kg\s*/\s*ha|TL\s*/\s*\w+|TL|ton|kg|da|ha|%|adet|baş|litre|lt)(?![\w/'’-])", re.I)
US = re.compile(r"-\s?1\b|⁻|\^\s?-")


def _birim_gibi(icerik):
    if re.match(r"\s*[\d+-]", icerik):  # "(2 m)", "(0-20 cm)": ölçü yüksekliği/derinliği, birim değil
        return False
    sozcukler = re.findall(r"[^\W\d_]+|[%‰°℃$€]", icerik.replace("µ", "µ"))
    return bool(sozcukler) and all(w.lower() in BIRIM_SOZCUK for w in sozcukler)


def _birimler(metin):
    """Metindeki açık birimler (sırayla): birim kabındaki birim gibi içerik; kap yoksa yalnız başına birim sözcüğü.
    Üs gösterimi (kg ha-1, g·kg⁻¹) kabın dışındaysa çıplak sözcük alınmaz: "kg" tek başına yanlış birim olur."""
    metin = metin or ""
    kaplar = [" ".join((m.group(1) or m.group(2)).split()) for m in KAP.finditer(metin)]
    bulunan = [k for k in kaplar if _birim_gibi(k)]
    if bulunan:
        return bulunan
    disari = KAP.sub(" ", metin)
    if US.search(disari):
        return []
    return [" ".join(m.group(1).split()) for m in CIPLAK.finditer(disari)]


def _birim(metin):
    b = _birimler(metin)
    return b[0] if b else None


def _kucuk_tr(s):
    return (s or "").replace("İ", "i").replace("I", "ı").lower().strip(" .:#")


def ara_baslik(r):
    """Bütün veri sütunlarına yayılmış tek metin (birleştirilmiş hücre): ara başlık satırı ("Proximate composition [%]").
    İlk sütun boş ya da aynı metin olmalı; en az iki hücre."""
    from app.pdf_tables import number
    degerler = [h for h in r[1:] if not _bos(h)]
    if len(degerler) < 2 or len(set(degerler)) != 1 or hucre_ayristir(degerler[0]) is not None:
        return None
    return degerler[0] if _bos(r[0]) or r[0] == degerler[0] else None


def tablo_baslik(rows):
    """Tablo satırları → (başlık satırı sayısı, sütun başlıkları [her sütun için üstten alta parçalar]).
    Docling başlığı tanımazsa sütun adları 0,1,2... olur: o satır başlık sayılmaz, altındaki başlık satırları kullanılır.
    Başlık satırı: üstte kalan ve ilk sütun dışında sayısal değer içermeyen satır (ilk satır her zaman başlıktır;
    yıl başlıkları 2023, 2024 sayı gibi görünür). Başlığın en altındaki yayılmış satır ara başlık olarak ayrıca döner.
    Üst başlık satırlarında boş hücre birleştirilmiş hücre sayılır ve soldan
    doldurulur; en alt başlık satırı ve veri satırları doldurulmaz."""
    from app.pdf_tables import number
    bas = 0
    if rows and [c.strip() for c in rows[0]] == [str(i) for i in range(len(rows[0]))]:
        bas = 1
    if len(rows) <= bas:
        return bas, [], None
    ust = [rows[bas]]
    i = bas + 1
    while i < len(rows) - 1 and len(ust) < 4:
        r = rows[i]
        if any(hucre_ayristir(h) is not None for h in r[1:]) or all(_bos(h) for h in r):
            break
        ust.append(r)
        i += 1
    genislik = max(len(r) for r in rows)
    ara = None
    if len(ust) > 1 and ara_baslik(ust[-1]):  # başlığın altındaki yayılmış satır sütun parçası değil, ara başlıktır
        ara = ara_baslik(ust.pop())
    doldurulmus = []
    for k, r in enumerate(ust):
        r = list(r) + [""] * (genislik - len(r))
        if k < len(ust) - 1:  # üst satır: birleştirilmiş hücre → soldan doldur (ilk sütun hariç)
            for j in range(2, genislik):
                if _bos(r[j]) and not _bos(r[j - 1]):
                    r[j] = r[j - 1]
        doldurulmus.append(r)
    sutunlar = []
    for j in range(genislik):
        parcalar = []
        for r in doldurulmus:
            h = " ".join(str(r[j]).split())
            if not _bos(h) and h not in parcalar:
                parcalar.append(h)
        sutunlar.append(parcalar)
    return bas + len(ust) + (1 if ara else 0), sutunlar, ara


BINLIK = re.compile(r"\d{1,3}(?:[\s\u00a0]\d{3})+(?:[.,]\d+)?")


_SAYI = r"\d[\d.,]*"
# "30.20 ± 0.48", "5.12±0.11 a", "13.91 ± 0.01 de", "1.2 +/- 0.3": ortalama ± hata (SD/SE; hangisi olduğu başlıkta yazar).
_HARF = r"(?:[a-h](?:,?[a-h]){0,3}|[A-H](?:,?[A-H]){0,3})"
ORT_HATA = re.compile(rf"({_SAYI})\s*(?:±|\+/-|\+-)\s*({_SAYI})\s*({_HARF}\*{{0,3}}|\*{{1,3}})?")
# "12.5a", "612,5 bc", "7.1*": önemlilik harfi ya da yıldızı (Duncan/LSD/Tukey grupları). Yalnız a-h; birim sözcüğü değildir.
HARFLI = re.compile(rf"({_SAYI})\s*({_HARF})?(\*{{1,3}})?")


def hucre_ayristir(hucre, supheli=False):
    """Hücre → {"deger", "sapma", "onem"} ya da None. Ortalama ± hata hücresinde değer ortalamadır, hata `sapma` olarak
    ayrı tutulur; önemlilik harfi/yıldızı `onem` olur. Harf yalnız a-h (tek tür harf) ve sayıdan sonra; "5 kg" sayı değildir."""
    from app.pdf_tables import number
    h = " ".join((hucre or "").split())
    m = ORT_HATA.fullmatch(h)
    if m:
        ort, hata = number(m.group(1)), number(m.group(2))
        return {"deger": ort, "sapma": hata, "onem": m.group(3)} if ort is not None and hata is not None else None
    m = HARFLI.fullmatch(h)
    if m and (m.group(2) or m.group(3)):
        deger = number(m.group(1))
        return {"deger": deger, "sapma": None, "onem": (m.group(2) or "") + (m.group(3) or "")} if deger is not None else None
    deger = hucre_sayisi(h, supheli)
    return {"deger": deger, "sapma": None, "onem": None} if deger is not None else None


def hucre_sayisi(hucre, supheli=False):
    """`pdf_tables.number` boşlukları siler: "1 2 3 4 5" → 12345, birleşik "812 356" → 812356 olur. Boşluklu sayı yalnız katı
    binlik biçimindeyse ("1 234") ve tablo yapısı şüpheli değilse okunur; değilse değer alınmaz (tahmin yok)."""
    from app.pdf_tables import number
    h = (hucre or "").strip()
    if re.search(r"\d[\s\u00a0]+\d", h) and (supheli or not BINLIK.fullmatch(h)):
        return None
    return number(h)


def sayisal_kayitlar(tablolar, koken, sinir, baslik_birimi=False):
    """Tablolardan etiketli sayısal hücreler + okunamayan tablolar. → (kayıtlar, doğrulama).
    Birim yalnız belgede açıkça yazandan alınır: sütun başlığı (çok katlı başlıkta en alttan üste ilk açık birim) ya da
    satır etiketi. Yıl başlıklı sütunda birim yazmıyorsa birim boş kalır. `baslik_birimi` (ders D21, aday; varsayılan
    kapalı) açıksa ve tablo başlığında (caption) tek bir açık birim yazıyorsa o birim `birim_kaynagi: "tablo_basligi"` ile
    alınır."""
    from app.pdf_tables import number
    kayitlar, dogrulama = [], []
    for t in tablolar:
        rows = [[str(c).strip() for c in r] for r in t["rows"]]
        dolu = sum(1 for r in rows for c in r if not _bos(c))
        if len(rows) < 2 or dolu < 4:
            dogrulama.append({"neden": "tablo okunamadı (satır ya da hücre yok)", "tablo": t["index"], "sayfa": t["page"]})
            continue
        ilk_veri, sutunlar, ara = tablo_baslik(rows)
        ara_birimi = _birim(ara)
        # Etiket sütunu: ilk sütun; ilk sütun sıra numarası ("N") ve ikinci sütun tanımlayıcıysa ("GN") ikinci sütun.
        e = 1 if (len(sutunlar) > 2 and SIRA_BASLIK.match(_kucuk_tr(" ".join(sutunlar[0])))
                  and TANIMLAYICI.match(_kucuk_tr(" ".join(sutunlar[1])))) else 0
        bas0 = " ".join(sutunlar[e]) if sutunlar else ""
        tanimlayici = bool(TANIMLAYICI.match(_kucuk_tr(bas0)))
        # Yapı denetimi: veri hücrelerinin %5'inden çoğu birleşik çoklu sayıysa sütun hizası güvenilmez; birim atanmaz.
        veri = [h for r in rows[ilk_veri:] for h in r[e + 1:] if not _bos(h)]
        birlesik = sum(1 for h in veri if "±" not in h and BIRLESIK.fullmatch(h))
        supheli = birlesik >= 3 and birlesik > BIRLESIK_ORAN * len(veri)
        tablo_birimi = None
        if baslik_birimi:
            bulunan = set(_birimler(t.get("caption")))
            tablo_birimi = bulunan.pop() if len(bulunan) == 1 else None
        adet = 0
        for i, r in enumerate(rows[ilk_veri:], start=ilk_veri):
            yeni_ara = ara_baslik(r[e:]) if not any(hucre_ayristir(h) is not None for h in r[e + 1:]) else None
            if yeni_ara:  # ara başlık: birimi sonraki ara başlığa kadar geçerlidir (birimsizse önceki birim düşer)
                ara, ara_birimi = yeni_ara, _birim(yeni_ara)
                continue
            ilk = r[e] if len(r) > e else ""
            if _bos(ilk):
                etiket = None
            elif tanimlayici and KOD.match(ilk):
                etiket = f"{bas0} {ilk}"
            else:
                etiket = ilk if number(ilk) is None else None
            kodlu = bool(etiket) and tanimlayici and etiket != ilk
            istatistik = bool(etiket and ISTATISTIK.match(_kucuk_tr(ilk)))
            for j, hucre in enumerate(r[e + 1:], start=e + 1):
                ayr = hucre_ayristir(hucre, supheli)
                if ayr is None:
                    continue
                deger = ayr["deger"]
                parcalar = sutunlar[j] if j < len(sutunlar) else []
                sutun = " / ".join(parcalar)
                birim, kaynak, celiski = None, None, False
                for parca in reversed(parcalar):
                    birim = _birim(parca)
                    if birim:
                        kaynak = "sutun_basligi"
                        break
                if ara_birimi and birim and ara_birimi != birim:
                    birim, kaynak, celiski = None, None, True
                elif ara_birimi:
                    birim, kaynak = ara_birimi, "ara_baslik"
                satir_birimi = _birim(etiket) if etiket and not kodlu else None
                if celiski:
                    pass
                elif satir_birimi and birim and satir_birimi != birim:  # iki açık birim çelişiyor: seçilmez
                    birim, kaynak, celiski = None, None, True
                elif satir_birimi and not birim:
                    birim, kaynak = satir_birimi, "satir_etiketi"
                if not birim and tablo_birimi and not celiski:
                    birim, kaynak = tablo_birimi, "tablo_basligi"
                if supheli:
                    birim, kaynak = None, None
                k = {"anahtar": hashlib.sha256(f"{koken}|{t['index']}|{i}|{j}".encode()).hexdigest()[:24], "koken": koken,
                     "tablo": t["index"], "sayfa": t["page"], "satir": i, "sutun": j, "etiket": (etiket or "")[:120] or None,
                     "sutun_basligi": sutun[:120], "ham": hucre[:60], "deger": deger, "birim": birim,
                     "birim_kaynagi": kaynak, "tur": "istatistik" if istatistik else "bulgu",
                     "sapma": ayr["sapma"], "onem": ayr["onem"]}
                kayitlar.append(k)
                adet += 1
                if not etiket or not birim:
                    neden = ("tablo yapısı şüpheli (birleşik hücre)" if supheli else "satır etiketi yok" if not etiket
                             else "birim çelişkili (başlık ve satır)" if celiski else "birim yok")
                    dogrulama.append({"neden": neden, "tablo": t["index"],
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
CREATE TABLE IF NOT EXISTS kunye(url TEXT PRIMARY KEY, openalex TEXT, doi TEXT, baslik TEXT, yil INTEGER, dergi TEXT, lisans TEXT,
  kullanim TEXT, kurumlar TEXT, gruplar TEXT);
CREATE TABLE IF NOT EXISTS ozet_bilgi(openalex TEXT PRIMARY KEY, doi TEXT, url TEXT, yil INTEGER, kullanim TEXT, kurumlar TEXT,
  ts TEXT, alanlar TEXT);
"""


def baglan(yol):
    db = te.baglan(yol)
    db.executescript(DDL)
    return db


def _karistir_alan(satirlar):
    """Aynı öncelik grubunda alan adlarını sırayla karıştırır (tek alan adına yığılma olmaz)."""
    from urllib.parse import urlsplit
    sayac, sirali = {}, []
    for i, r in enumerate(satirlar):
        anahtar = (r[4], r[5], urlsplit(r[0]).netloc)
        sayac[anahtar] = sayac.get(anahtar, 0) + 1
        sirali.append(((r[4], r[5], sayac[anahtar], i), r[:4]))
    return [r for _, r in sorted(sirali)]


def bekleyenler(db, simdi, parti):
    """Henüz işlenmemiş ya da yeniden deneme zamanı gelmiş PDF bağlantıları (ilk görülme sırasıyla). Aynı öncelik
    grubunda alan adları sırayla karıştırılır; parti tek yayıncıya yığılmaz (her alana ayrı hız sınırı uygulanır).
    Kurumsal resmî belgeler (DSİ, TİGEM vb.; k.kullanim IS NULL) binlerce OpenAlex CC yayınının arkasında açlık
    çekmesin diye parti >= 2 olduğunda her partide en az max(1, parti // 4) kurumsal belge kotası ayrılır."""
    ts = simdi.isoformat(timespec="seconds")
    limit = max(parti * 50, 50)
    where = ("WHERE b.uzanti = 'pdf' AND (d.url IS NULL OR "
             "(d.durum <> 'islendi' AND d.durum <> 'degismedi' AND d.sonraki_deneme <= ?)) ")
    sel = ("SELECT b.url, b.kaynak_id, b.il, b.metin, "
           "CASE k.kullanim WHEN 'cc' THEN 0 WHEN 'yalniz_bilgi' THEN 2 ELSE 1 END, "
           "CASE WHEN k.yil BETWEEN 2010 AND 2029 OR (b.url || ' ' || coalesce(b.metin, '')) GLOB '*20[12][0-9]*' "
           "THEN 0 ELSE 1 END "
           "FROM belge b LEFT JOIN dosya d ON d.url = b.url LEFT JOIN kunye k ON k.url = b.url ")
    order = ("ORDER BY CASE k.kullanim WHEN 'cc' THEN 0 WHEN 'yalniz_bilgi' THEN 2 ELSE 1 END, "
             "CASE WHEN k.yil BETWEEN 2010 AND 2029 OR (b.url || ' ' || coalesce(b.metin, '')) GLOB '*20[12][0-9]*' "
             "THEN 0 ELSE 1 END, b.ilk_gorulme, b.url LIMIT ?")
    satirlar = db.execute(sel + where + order, (ts, limit)).fetchall()
    kurum_satir = db.execute(
        sel + where + "AND k.kullanim IS NULL " + order,
        (ts, max(parti * 10, 40)),
    ).fetchall()
    cc_list = _karistir_alan([r for r in satirlar if r[4] == 0])
    kurum_list = _karistir_alan(kurum_satir)
    yalniz_list = _karistir_alan([r for r in satirlar if r[4] == 2])
    if parti >= 2 and cc_list and kurum_list:
        kurum_kota = min(len(kurum_list), max(1, parti // 4))
        cc_kota = min(len(cc_list), parti - kurum_kota)
        secilen = [cc_list[0]] + kurum_list[:kurum_kota] + cc_list[1:cc_kota]
        kalan = parti - len(secilen)
        if kalan > 0:
            secilen += kurum_list[kurum_kota:kurum_kota + kalan]
        kalan = parti - len(secilen)
        if kalan > 0:
            secilen += cc_list[cc_kota:cc_kota + kalan]
        kalan = parti - len(secilen)
        if kalan > 0:
            secilen += yalniz_list[:kalan]
        return secilen[:parti]
    return (cc_list + kurum_list + yalniz_list)[:parti]


KUNYE = te.ROOT / "datasets" / "bilim" / "tob_kunyeler.jsonl.gz"


def kunye_yukle(db, simdi, yol=KUNYE, kural=None):
    """OpenAlex künye listesindeki (scripts/tob_openalex.py) açık erişimli PDF'leri belge kuyruğuna ekler. Kapalı erişim
    eklenmez (giriş ya da ücret aşılmaz); onlardan yalnız künye ve OpenAlex özeti kullanılır (`ozet_bilgileri`).
    Kullanım: CC lisansı → 'cc'; lisansı belirtilmemiş ya da CC dışı → 'yalniz_bilgi' (lisans_kurali). Döner: eklenen sayısı."""
    import gzip
    from app.comparison import science as sc
    if not Path(yol).exists():
        return 0
    kural = kural if kural is not None else sc.lisans_kurali()
    ts, eklenen = simdi.isoformat(timespec="seconds"), 0
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        for satir in f:
            k = json.loads(satir)
            ft = sc.fulltext_status({"open_access": {"is_oa": k["acik_erisim"]}, "best_oa_location": {"license": k["lisans"]}}, kural=kural)
            if not (k.get("pdf") and str(k["pdf"]).startswith("https://") and ft["processable"]) or k.get("geri_cekildi"):
                continue
            kaynak = "openalex:" + (k["kurumlar"][0] if k["kurumlar"] else (k.get("adres_eslesmesi") or ["adres"])[0])
            n = db.execute("INSERT OR IGNORE INTO belge VALUES (?,?,?,?,?,?,?)",
                           (k["pdf"], kaynak, None, "pdf", (k["baslik"] or "")[:200], ts, None)).rowcount
            db.execute("INSERT OR REPLACE INTO kunye VALUES (?,?,?,?,?,?,?,?,?,?)",
                       (k["pdf"], k["openalex"], k.get("doi"), k["baslik"], k.get("yil"), k.get("dergi"), k.get("lisans"),
                        ft["usage"], json.dumps(k["kurumlar"]), json.dumps(k.get("adres_eslesmesi", []))))
            eklenen += n
    db.commit()
    return eklenen


def _dosya_yaz(db, url, meta, durum, hata, simdi, gun=None):
    sonraki = (simdi + timedelta(days=gun)).isoformat(timespec="seconds") if gun else None
    m = meta or {}
    db.execute("INSERT OR REPLACE INTO dosya VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               (url, m.get("etag"), m.get("last_modified"), m.get("sha256"), m.get("size"), m.get("first_seen"),
                m.get("last_seen"), m.get("last_changed"), m.get("status"), durum, (hata or "")[:200] or None, sonraki))


class Hiz:
    """Yayıncı (alan adı) başına en az `aralik` sn; 429/503 Retry-After gelen alan adı bu çalışmada bir daha denenmez."""

    def __init__(self, aralik, uyku=time.sleep, saat=time.monotonic):
        self.aralik, self.uyku, self.saat, self.son, self.kapali = aralik, uyku, saat, {}, {}

    def bekle(self, host):
        gecen = self.saat() - self.son.get(host, -1e9)
        if gecen < self.aralik:
            self.uyku(self.aralik - gecen)
        self.son[host] = self.saat()


def retry_after(e):
    """HTTPError'dan Retry-After saniyesi (sayı ya da HTTP tarihi); yoksa None."""
    from email.utils import parsedate_to_datetime
    deger = ((getattr(e, "headers", None) or {}).get("Retry-After") or "").strip()
    if deger.isdigit():
        return int(deger)
    try:
        return max(0, int((parsedate_to_datetime(deger) - datetime.now(timezone.utc)).total_seconds()))
    except (TypeError, ValueError):
        return None


ORTAM = re.compile(r"huggingface|hf_hub|snapshot_download|LocalEntryNotFound|model(s)? (dosya|file|download)|"
                   r"download(ing)? model|artifacts_path|No such file or directory: .*(model|\.safetensors|\.onnx)|"
                   r"(Connection|Name resolution|Max retries).*(huggingface|hf\.co)", re.I)


def ortam_hatasi_mi(e):
    """Docling model dosyası indirilemedi/bulunamadı gibi ortam sorunları belge hatası sayılmaz."""
    return bool(ORTAM.search(f"{type(e).__name__}: {e}"))


def pdfplumber_var():
    try:
        import pdfplumber  # noqa: F401
        return True
    except ImportError:
        return False


def pdfplumber_cozumle(data, cfg):
    """Docling yokken metin tabanlı PDF için yedek: sayfa metni (paragraf bloğu; bölüm başlığı satırı ayrı blok) ve
    `extract_tables` tabloları. Taranmış (metinsiz) PDF boş döner ve doğrulama kuyruğuna gider."""
    import io
    import pdfplumber
    bloklar, tablolar = [], []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for no, sayfa in enumerate(pdf.pages[:cfg["max_pages"]], start=1):
            for t in sayfa.extract_tables() or []:
                rows = [[str(h or "").strip() for h in r] for r in t if r]
                if rows:
                    tablolar.append({"index": len(tablolar) + 1, "page": no, "rows": rows})
            paragraf = []
            for satir in _sayfa_metni(sayfa).splitlines():
                s_ = " ".join(satir.split())
                if not s_:
                    continue
                if len(s_) < 60 and _baslik_mi(s_, cfg):
                    if paragraf:
                        bloklar.append({"kind": "text", "text": " ".join(paragraf), "page": no})
                        paragraf = []
                    bloklar.append({"kind": "heading", "text": s_, "page": no})
                else:
                    paragraf.append(s_)
            if paragraf:
                bloklar.append({"kind": "text", "text": " ".join(paragraf), "page": no})
    return bloklar, tablolar


def _sayfa_metni(sayfa, tolerans=1.5):
    """Sayfa metni; iki sütunlu sayfada (orta çizgiyi kesen kelime %3'ten azsa) önce sol, sonra sağ sütun okunur.
    Dar kelime aralığı (`x_tolerance`) bitişik yazılmış kelimeleri ayırır."""
    try:
        kelimeler = sayfa.extract_words(x_tolerance=tolerans) or []
    except Exception:  # noqa: BLE001
        kelimeler = []
    orta = sayfa.width / 2
    kesen = sum(1 for w in kelimeler if w["x0"] < orta - 2 and w["x1"] > orta + 2)
    sol = sum(1 for w in kelimeler if w["x1"] <= orta)
    sag = sum(1 for w in kelimeler if w["x0"] >= orta)
    if kelimeler and kesen / len(kelimeler) < 0.03 and min(sol, sag) > 0.2 * len(kelimeler):
        return "\n".join((sayfa.crop(k).extract_text(x_tolerance=tolerans) or "")
                         for k in ((0, 0, orta, sayfa.height), (orta, 0, sayfa.width, sayfa.height)))
    return sayfa.extract_text(x_tolerance=tolerans) or ""


def _baslik_mi(satir, cfg):
    from app.comparison import science_fulltext as sf
    return sf.heading_section(satir.replace("İ", "i"), cfg) is not None


def docling_alt_surecte(data, cfg, sure_sn):
    """Docling'i ayrı süreçte çalıştırır (`science_fulltext.docling_isolated`): bellek her belgeden sonra bırakılır,
    `sure_sn` dolarsa alt süreç sonlandırılır ve TimeoutError fırlar (belge hatası değildir)."""
    from app.comparison import science_fulltext as sf
    return sf.docling_isolated(data, cfg, sure_sn)


def cozumle(data, cfg, donustur=None, sure_sn=None):
    """PDF → (bloklar, tablolar, yöntem). Docling önce (sunucuda alt süreçte, süre sınırlı); Docling kurulu değilse
    pdfplumber (metin tabanlı PDF). `donustur` (testler) verilirse aynı süreçte çalışır."""
    from app.comparison import science_fulltext as sf
    if donustur is not None:
        bloklar, tablolar = sf.blocks_from_docling(donustur(data, cfg))
        return bloklar, tablolar, "docling"
    if docling_var():
        bloklar, tablolar, mb = docling_alt_surecte(data, cfg, sure_sn or 600)
        cfg["_alt_surec_mb"] = mb
        return bloklar, tablolar, "docling"
    bloklar, tablolar = pdfplumber_cozumle(data, cfg)
    return bloklar, tablolar, "pdfplumber"


def isle(db, satir, c, simdi, indir, donustur, robots_for, sozluk, iller, ilce_listesi, kurum_adi, hiz=None, yeniden=False,
         sure_sn=None):
    """Tek belge. Döner: {"durum", ...}. İstisna fırlatmaz.
    `yeniden`: eski ayrıştırıcı sürümüyle işlenmiş belge koşulsuz yeniden indirilir (ham PDF saklanmaz) ve kayıtları
    yeni sürümle değiştirilir; eski sayısal ve doğrulama satırları ancak yeni çözümleme başarılı olursa silinir."""
    import urllib.error
    url, kaynak_id, il, metin = satir
    b = c["belge_isleme"]
    cfg = _cfg(c)
    t0 = time.monotonic()
    host = urllib.parse.urlsplit(url).hostname or ""
    kn = db.execute("SELECT openalex, doi, baslik, yil, dergi, lisans, kullanim, kurumlar, gruplar FROM kunye WHERE url=?", (url,)).fetchone()
    # Kapsam: resmî .gov.tr alan adı ya da OpenAlex künye listesindeki açık erişimli yayın (yayıncı alan adı); yalnız https.
    if not url.startswith("https://") or not (host.endswith(b["izinli_alan_soneki"]) or kn):
        _dosya_yaz(db, url, None, "kapsam_disi", "yalnız https; resmî .gov.tr alan adı ya da künye listesindeki açık erişim", simdi, 365)
        return {"url": url, "durum": "kapsam_disi"}
    hiz = hiz or Hiz(0)
    if host in hiz.kapali:
        return {"url": url, "durum": "ertelendi", "neden": "alan adı bu çalışmada Retry-After istedi"}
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
    if yeniden and meta:
        meta = {**meta, "etag": None, "last_modified": None}
    hiz.bekle(host)
    try:
        got = indir(url, meta)
    except urllib.error.HTTPError as e:
        if e.code in (429, 503):
            ra = retry_after(e)
            hiz.kapali[host] = ra
            gun = max(1, -(-(ra or 86400) // 86400))
            _dosya_yaz(db, url, meta, "hata", f"HTTP {e.code}; Retry-After {ra}", simdi, gun)
            return {"url": url, "durum": "hata", "neden": te.neden(e), "retry_after": ra}
        _dosya_yaz(db, url, meta, "hata", f"{type(e).__name__}: {e}", simdi, 7)
        return {"url": url, "durum": "hata", "neden": te.neden(e)}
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
    if var and not yeniden:  # aynı içerik başka adresten: tek belge
        kop = sorted(set(json.loads(var[0] or "[]")) | {url})
        db.execute("UPDATE islenen SET kopyalar=? WHERE sha256=?", (json.dumps(kop), ozet))
        _dosya_yaz(db, url, got["meta"], "islendi", None, simdi)
        return {"url": url, "durum": "mukerrer", "koken": ozet}
    try:
        bloklar, tablolar, cozumleyici = cozumle(data, cfg, donustur, sure_sn)
    except Exception as e:  # noqa: BLE001 — Docling hatası doğrulama kuyruğuna; ortam hatası belge hatası sayılmaz
        if isinstance(e, TimeoutError):  # süre bütçesi doldu: belge hatası değil, ertesi gün yeniden denenir
            _dosya_yaz(db, url, got["meta"], "hata", f"süre sınırı: {e}", simdi, 1)
            return {"url": url, "durum": "sure_asimi", "hata": str(e)[:160]}
        if ortam_hatasi_mi(e):
            _dosya_yaz(db, url, got["meta"], "ortam_hatasi", f"ortam: {type(e).__name__}: {e}", simdi, 1)
            return {"url": url, "durum": "ortam_hatasi", "hata": str(e)[:160]}
        _dosya_yaz(db, url, got["meta"], "hata", f"docling: {type(e).__name__}: {e}", simdi, 14)
        db.execute("INSERT INTO dogrulama VALUES (?,?,?,?,?,?,?)", (ozet, url, f"Docling okuyamadı: {type(e).__name__}", None, None, None,
                                                                    simdi.isoformat(timespec="seconds")))
        return {"url": url, "durum": "docling_hatasi", "hata": str(e)[:160]}
    kayit = {"url": url, "il": il, "kurum": kurum_adi.get(kaynak_id, kaynak_id), "baglanti_metni": metin}
    al = alanlar(bloklar, tablolar, cfg, kayit, sozluk, iller, ilce_listesi, c.get("konu_sozlugu"))
    al["cozumleyici"] = cozumleyici
    if yeniden:  # yeni çözümleme başarılı: bu adresin ve bu içeriğin eski kayıtları yeni sürümle değişir
        eskiler = {r[0] for r in db.execute("SELECT sha256 FROM islenen WHERE url=? OR sha256=?", (url, ozet))}
        kop = {url}
        for e in eskiler:
            kop |= set(json.loads((db.execute("SELECT kopyalar FROM islenen WHERE sha256=?", (e,)).fetchone() or ["[]"])[0] or "[]"))
            for tablo in ("sayisal", "dogrulama"):
                db.execute(f"DELETE FROM {tablo} WHERE koken=?", (e,))
            db.execute("DELETE FROM islenen WHERE sha256=?", (e,))
    al["ayristirici_surumu"] = AYRISTIRICI_SURUMU
    if kn:
        al.update(kunye_alanlari(kn))
    sayi, dog = sayisal_kayitlar(tablolar, ozet, b["sayisal_kayit_siniri"], b.get("tablo_basligi_birimi", False))
    al["sayisal_ozet"] = {"bulgu": sum(1 for k in sayi if k["tur"] == "bulgu"),
                          "istatistik": sum(1 for k in sayi if k["tur"] == "istatistik"),
                          "birim_kaynagi": dict(Counter(k["birim_kaynagi"] or "yok" for k in sayi))}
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
               (ozet, url, kaynak_id, il, json.dumps(sorted(kop) if yeniden else [url]), sayfa, len(tablolar), len(sayi), len(dog), sn, ts,
                json.dumps(al, ensure_ascii=False)))
    _dosya_yaz(db, url, got["meta"], "islendi", None, simdi)
    return {"url": url, "durum": "yeniden_islendi" if yeniden else "islendi", "koken": ozet, "tablo": len(tablolar), "sayisal": len(sayi), "dogrulama": len(dog), "sn": sn,
            **({"bellek_mb": cfg["_alt_surec_mb"]} if cfg.get("_alt_surec_mb") else {})}


def yeniden_islenecekler(db, simdi, parti):
    """Eski ayrıştırıcı sürümüyle işlenmiş belgeler (düşük öncelik; en çok doğrulama satırı olan önce). Varsayılan
    `yeniden_isleme_parti` 0'dır: sunucuda açmak editör onayı ister. Hata alan adres `sonraki_deneme` gelmeden seçilmez."""
    if parti <= 0:
        return []
    return [tuple(r) for r in db.execute(
        "SELECT i.url, i.kaynak_id, i.il, b.metin FROM islenen i LEFT JOIN belge b ON b.url = i.url "
        "LEFT JOIN dosya d ON d.url = i.url "
        "WHERE coalesce(json_extract(i.alanlar, '$.ayristirici_surumu'), 1) < ? "
        "AND (d.sonraki_deneme IS NULL OR d.sonraki_deneme <= ?) ORDER BY i.dogrulama DESC, i.url LIMIT ?",
        (AYRISTIRICI_SURUMU, simdi.isoformat(timespec="seconds"), parti))]


def kunye_alanlari(kn):
    """Künye ve kullanım notu. Lisans künyeden (OpenAlex); CC dışı/belirtilmemiş → 'yalnız bilgi'."""
    from app.comparison import science as sc
    openalex, doi, baslik, yil, dergi, lisans, kullanim, kurumlar, gruplar = kn
    return {"kunye": {"openalex": openalex, "doi": doi, "baslik": baslik, "yil": yil, "dergi": dergi,
                      "kurumlar": json.loads(kurumlar or "[]"), "adres_eslesmesi": json.loads(gruplar or "[]"),
                      "baglanti": f"https://doi.org/{doi}" if doi else f"https://openalex.org/{openalex}"},
            "lisans": lisans or "belirtilmemiş",
            "kullanim": "cc" if kullanim == "cc" else (sc.BELIRTILMEMIS if not lisans else f"lisans: {lisans}; kullanım: yalnız bilgi")}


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


def kunye_raporu(db):
    """OpenAlex künye listesinden gelen belgeler ve özet bilgileri: kullanım türü, işlenen, kaynaklı sayısal kayıt."""
    say = lambda q: db.execute(q).fetchone()[0]  # noqa: E731
    islenen = [json.loads(a) for (a,) in db.execute("SELECT i.alanlar FROM islenen i JOIN kunye k ON k.url = i.url")]
    ozet = [json.loads(a) for (a,) in db.execute("SELECT alanlar FROM ozet_bilgi")]
    return {
        "kuyrukta": say("SELECT count(*) FROM kunye"),
        "kullanim": dict(db.execute("SELECT kullanim, count(*) FROM kunye GROUP BY 1").fetchall()),
        "islenen_pdf": len(islenen),
        "sayisal_veri_cikan_belge": say("SELECT count(DISTINCT s.koken) FROM sayisal s JOIN islenen i ON i.sha256 = s.koken "
                                        "JOIN kunye k ON k.url = i.url"),
        "ozet_bilgisi": {"yayin": len(ozet), "ozetli": sum(1 for a in ozet if a["ozet_var"]),
                         "sayili_bulgu": sum(1 for a in ozet if a["bilgi"] and (a["bilgi"]["verim"] or a["bilgi"]["ekonomik"])),
                         "kullanim": dict(db.execute("SELECT kullanim, count(*) FROM ozet_bilgi GROUP BY 1").fetchall())},
        "not": "Yalnız bilgi çıkarımı (bulgu, sayı, yöntem, künye); yayın, yeniden dağıtım ve ticari kullanım yok; ham PDF ve özet "
               "metni saklanmaz; yayında kaynak bağlantısı (DOI) verilir; editör onayı şarttır.",
    }


ON_TARAMA_NOTU = "Ön tarama doğrulama değildir; hiçbir kayıt doğrulanmış sayılmaz ve ana hazineye yazılmaz."
ON_TARAMA_SINIFLARI = ("tablo_okunamadi", "istatistik_satiri", "etiket_yok_tanimlayici_olabilir", "birim_ust_baslikta_olabilir",
                       "birim_belgede_yok", "insan_incelemesi")


def on_tarama(db, en_buyuk=10):
    """Doğrulama kuyruğunun ön taraması (triyaj): `dogrulama` ile `sayisal` birleştirilerek hesaplanır; yeni tablo yok,
    kuyruk tanımı değişmez. Editörün gerçek iş birimi hücre değil tablodur: `incelenecek_tablo` (köken, tablo) çiftidir.
    Sınıflar (ilk uyan):
      tablo_okunamadi                  tablo okunamadı, yapısı şüpheli (birleşik hücre) ya da Docling belgeyi okuyamadı
      istatistik_satiri                satır etiketi LSD, CV, SD, SE, P, F, ortalama... (bulgu değil, silinmez)
      etiket_yok_tanimlayici_olabilir  aynı tabloda en az 3 satırın etiketi yok (ilk sütun genotip/hat/parsel kodu olabilir)
      birim_ust_baslikta_olabilir      birim yok; sütun başlığı boş ya da Docling sıra numarası, ya da aynı tablonun başka
                                       sütununda birim yazıyor (birim üst başlıkta ya da birleştirilmiş hücrede olabilir)
      birim_belgede_yok                birim yok; sütun başlığı yıl ya da birimsiz metin ve tablonun hiçbir sütununda birim yok
      insan_incelemesi                 diğerleri (ör. tabloda sayısal hücre yok)
    Eski kayıtlarda ilk sütunun ham değeri saklanmadığı için sınıflar "olabilir" der; kesin karar editöründür."""
    satirlar = db.execute(
        "SELECT d.koken, d.url, d.neden, d.tablo, d.sayfa, s.etiket, s.sutun_basligi, s.satir FROM dogrulama d "
        "LEFT JOIN sayisal s ON s.anahtar = d.anahtar").fetchall()
    birimli_tablo = {tuple(r) for r in db.execute("SELECT DISTINCT koken, tablo FROM sayisal WHERE birim IS NOT NULL")}
    etiketsiz = Counter()
    for koken, _u, neden, tablo, _p, _e, _b, satir in satirlar:
        if neden == "satır etiketi yok":
            etiketsiz[(koken, tablo, satir)] = 1
    etiketsiz_satir = Counter((k, t) for (k, t, _s) in etiketsiz)
    siniflar, tablolar = Counter({k: 0 for k in ON_TARAMA_SINIFLARI}), {}
    for koken, url, neden, tablo, sayfa, etiket, baslik, _satir in satirlar:
        anahtar = (koken, tablo)
        t = tablolar.setdefault(anahtar, {"url": url, "tablo": tablo, "sayfa": sayfa, "satir": 0})
        t["satir"] += 1
        son = (baslik or "").split(" / ")[-1].strip()
        if neden.startswith(("tablo okunamadı", "Docling okuyamadı", "tablo yapısı şüpheli")):
            sinif = "tablo_okunamadi"
        elif etiket and ISTATISTIK.match(_kucuk_tr(etiket)):
            sinif = "istatistik_satiri"
        elif neden == "satır etiketi yok" and etiketsiz_satir[anahtar] >= 3:
            sinif = "etiket_yok_tanimlayici_olabilir"
        elif neden == "birim yok" and (not son or re.fullmatch(r"\d{1,2}", son) or anahtar in birimli_tablo):
            sinif = "birim_ust_baslikta_olabilir"
        elif neden == "birim yok":
            sinif = "birim_belgede_yok"
        else:
            sinif = "insan_incelemesi"
        siniflar[sinif] += 1
    buyuk = sorted(tablolar.values(), key=lambda x: (-x["satir"], x["url"] or "", x["tablo"] or 0))[:en_buyuk]
    return {"kuyruk_satiri": len(satirlar), "incelenecek_tablo": len(tablolar), "siniflar": dict(siniflar),
            "en_buyuk_tablolar": buyuk, "not": ON_TARAMA_NOTU}


ONCELIKLI_KURUMLAR = ("dsi", "tigem", "tmo", "tagem", "tepge", "ogm", "esk", "bugem", "haygem")


def kurum_ozeti(db, kurumlar=ONCELIKLI_KURUMLAR):
    """Öncelikli resmî kurumların belge işleme sağlık özeti: kuyrukta/işlenen/hatalı/sayısal sayıları.
    Sessiz 0-satır düşüşlerini görünür kılar."""
    out = {}
    for kid in kurumlar:
        kuyruk = db.execute("SELECT count(*) FROM belge WHERE kaynak_id=? AND uzanti='pdf'", (kid,)).fetchone()[0]
        islendi = db.execute("SELECT count(*) FROM islenen WHERE kaynak_id=?", (kid,)).fetchone()[0]
        hata = db.execute(
            "SELECT count(*) FROM belge b JOIN dosya d ON d.url=b.url "
            "WHERE b.kaynak_id=? AND b.uzanti='pdf' AND d.durum NOT IN ('islendi', 'degismedi')",
            (kid,),
        ).fetchone()[0]
        sayisal = db.execute("SELECT count(*) FROM sayisal WHERE kaynak_id=?", (kid,)).fetchone()[0]
        if kuyruk or islendi or hata or sayisal or kid in ("dsi", "tigem"):
            durum = "ok" if islendi > 0 else ("hatali" if hata > 0 else ("kuyrukta" if kuyruk > 0 else "belge_yok"))
            out[kid] = {"durum": durum, "kuyrukta_pdf": kuyruk, "islenen": islendi, "hatali": hata, "sayisal": sayisal}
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
        "dogrulama_on_tarama": on_tarama(db),
        "ayristirici": {"surum": AYRISTIRICI_SURUMU,
                        "eski_surumlu_belge": say("SELECT count(*) FROM islenen WHERE "
                                                  f"coalesce(json_extract(alanlar, '$.ayristirici_surumu'), 1) < {AYRISTIRICI_SURUMU}"),
                        "yeniden_isleme_parti": c["belge_isleme"].get("yeniden_isleme_parti", 0),
                        "tablo_basligi_birimi": c["belge_isleme"].get("tablo_basligi_birimi", False)},
        "kurum_ozet": kurum_ozeti(db),
        "pilotlar": pilot_kanit(db, c["pilotlar"]),
        "kunye": kunye_raporu(db),
        "kaynak_tuketimi": {"cpu_sn": round(ru.ru_utime + ru.ru_stime, 1), "tepe_bellek_mb": round(ru.ru_maxrss / 1024, 1),
                            "alt_surec_tepe_mb": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024, 1),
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


MODEL_DURUMU = "docling-modeller.json"  # DURUM klasöründe; bootstrap model indirmesinin sonucu


def modelleri_indir(hedef, indir=None):
    """Docling model dosyalarını kurulumda bir kez indirir (bootstrap). Yalnız bu hattın kullandığı modeller: sayfa
    düzeni, tablo yapısı, form alanı sınıflandırıcısı; OCR ve görüntü/dil modelleri indirilmez (OCR kapalı).
    Sonuç `<hedef>/../docling-modeller.json`: {"durum": "tamam" | "ortam_hatasi", "hata", "ts"}. Model indirilemezse
    bu bir ortam hatasıdır, belge hatası değildir. Döner: 0 (tamam) ya da 1."""
    hedef = Path(hedef)
    durum = hedef.parent / MODEL_DURUMU
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        if indir is None:
            from docling.utils.model_downloader import download_models as indir
        import inspect
        hedef.mkdir(parents=True, exist_ok=True)
        istek = {"with_layout": True, "with_tableformer": True, "with_form_field_classifier": True, "with_code_formula": False,
                 "with_picture_classifier": False, "with_rapidocr": False, "with_easyocr": False}
        params = inspect.signature(indir).parameters
        # Docling sürümleri arasında seçenek adları değişebilir: yalnız bu sürümün tanıdıkları gönderilir.
        indir(output_dir=hedef, **{k: v for k, v in istek.items() if k in params})
        sonuc = {"durum": "tamam", "hata": None, "ts": ts, "klasor": str(hedef)}
    except Exception as e:  # noqa: BLE001 — ağ, disk ya da sürüm: ortam hatası
        sonuc = {"durum": "ortam_hatasi", "hata": f"{type(e).__name__}: {str(e)[:200]}", "ts": ts, "klasor": str(hedef)}
    durum.write_text(json.dumps(sonuc, ensure_ascii=False))
    print(json.dumps(sonuc, ensure_ascii=False))
    return 0 if sonuc["durum"] == "tamam" else 1


def model_durumu(durum_yolu):
    """Bootstrap'ın yazdığı model indirme sonucu (yoksa None)."""
    try:
        return json.loads((Path(durum_yolu).parent / MODEL_DURUMU).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def docling_var():
    try:
        import docling  # noqa: F401
        return True
    except ImportError:
        return False


def ters_dizin_metni(ters):
    """OpenAlex abstract_inverted_index → düz metin."""
    yer = sorted((i, k) for k, sira in (ters or {}).items() for i in sira)
    return " ".join(k for _, k in yer)


def openalex_ozetleri(kimlikler, getir=None, uyku=time.sleep, durum=None):
    """OpenAlex'ten özetler (50'lik toplu sorgu, saniyede en çok 1 istek, kişisel bilgi yok). Döner: {W…: metin}.
    `durum` (sözlük) verilirse: `sorulan` (yanıtı alınan kimlikler) ve `hata` yazılır; 429/503'te Retry-After en çok 60 sn
    ise bir kez beklenip yeniden denenir, daha uzunsa durulur ve alınan partiler korunur (sonraki çalışma kalanı ister)."""
    import urllib.error
    import urllib.request
    durum = durum if durum is not None else {}
    durum.setdefault("sorulan", [])
    if getir is None:
        def getir(url):
            req = urllib.request.Request(openalex_url(url), headers={"User-Agent": AJAN, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
    out = {}
    for i in range(0, len(kimlikler), 50):
        if i:
            uyku(1)
        parti = kimlikler[i:i + 50]
        q = urllib.parse.urlencode({"filter": "openalex_id:" + "|".join(parti), "per_page": 50,
                                    "select": "id,abstract_inverted_index"}, safe=":|,")
        yanit = None
        for deneme in range(2):
            try:
                yanit = getir("https://api.openalex.org/works?" + q)
                break
            except urllib.error.HTTPError as e:
                ra = retry_after(e) if e.code in (429, 503) else None
                if deneme == 0 and ra is not None and ra <= 60:
                    uyku(ra)
                    continue
                durum["hata"] = f"{te.neden(e)}: HTTP {e.code}" + (f"; Retry-After {ra}" if ra is not None else "")
                return out
        for w in kayitlar(yanit, "results"):
            metin = ters_dizin_metni(w.get("abstract_inverted_index"))
            if metin:
                out[str(w.get("id")).rsplit("/", 1)[-1]] = metin
        durum["sorulan"] += parti
    return out


def ozet_bilgileri(db, c, simdi, sinir, getir=None, yol=KUNYE, uyku=time.sleep):
    """Künye listesindeki her yayından OpenAlex özetiyle bilgi kaydı (kapalı erişim dahil; tam metin olmadan).
    Özet metni saklanmaz; yalnız §5 alanlarının kısa alıntıları (en çok `alinti_karakter`), künye ve kaynak bağlantısı.
    Önce kapalı erişim (tam metni işlenemeyen), sonra yeni yıllar. Döner: {"secilen", "ozetli", "hata"}."""
    import gzip
    from app.comparison import science as sc
    if not Path(yol).exists() or sinir <= 0:
        return {"secilen": 0, "ozetli": 0, "hata": None}
    gor = {r[0] for r in db.execute("SELECT openalex FROM ozet_bilgi")}
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        aday = [k for k in map(json.loads, f) if k["openalex"] not in gor and not k.get("geri_cekildi")]
    aday.sort(key=lambda k: (k["acik_erisim"], -(k.get("yil") or 0), k["openalex"]))
    aday = aday[:sinir]
    durum = {}
    try:
        ozetler = openalex_ozetleri([k["openalex"] for k in aday], getir, uyku, durum)
    except Exception as e:  # noqa: BLE001 — erişim hatası: alınan partiler korunur, kalanı sonraki çalışmada
        ozetler, durum["hata"] = {}, f"{te.neden(e)}: {str(e)[:120]}"
    sorulan = set(durum.get("sorulan") or [])
    cfg, ts, n = _cfg(c), simdi.isoformat(timespec="seconds"), 0
    for k in [k for k in aday if k["openalex"] in sorulan]:  # yalnız yanıtı alınan kayıtlar "görüldü" sayılır
        metin = ozetler.get(k["openalex"])
        baglanti = f"https://doi.org/{k['doi']}" if k.get("doi") else f"https://openalex.org/{k['openalex']}"
        ft = sc.fulltext_status({"open_access": {"is_oa": k["acik_erisim"]}, "best_oa_location": {"license": k["lisans"]}})
        kullanim = "kapalı erişim: yalnız künye ve özet bilgisi" if not k["acik_erisim"] else ft["reuse"]
        al = None
        if metin:
            bloklar = [{"kind": "heading", "text": k["baslik"] or "", "page": None}, {"kind": "heading", "text": "Özet", "page": None},
                       {"kind": "text", "text": metin, "page": None}]
            kayit = {"url": baglanti, "il": None, "kurum": None}
            al = alanlar(bloklar, [], cfg, kayit, c["urun_sozlugu"], [], {}, c.get("konu_sozlugu"))
            al = {x: al[x] for x in ("urunler", "konular", "amac", "yontem", "girdiler", "verim", "ekonomik", "anlamlilik",
                                     "uygulanabilirlik", "kaynak")}
            n += 1
        db.execute("INSERT OR REPLACE INTO ozet_bilgi VALUES (?,?,?,?,?,?,?,?)",
                   (k["openalex"], k.get("doi"), baglanti, k.get("yil"), kullanim, json.dumps(k["kurumlar"] + k.get("adres_eslesmesi", [])),
                    ts, json.dumps({"baslik": k["baslik"], "dergi": k.get("dergi"), "ozet_var": bool(metin), "bilgi": al}, ensure_ascii=False)))
    db.commit()
    return {"secilen": len(aday), "sorulan": len(sorulan), "ozetli": n, "hata": durum.get("hata")}


def calistir(cikti, durum, simdi=None, c=None, indir=None, donustur=None, robots_for=None, iller=None, ozet_getir=None,
             uyku=time.sleep, kunye_yolu=None):
    from app import robots_gate, source_files
    from app import source_intake as si
    simdi = simdi or datetime.now(timezone.utc)
    c = c or te.yapilandirma()
    b = c["belge_isleme"]
    indir = indir or (lambda url, meta: source_files.fetch(url, meta, agent=si.AGENT, max_bytes=b["en_buyuk_bayt"]))
    robots_for = robots_for or (lambda u: robots_gate.rules_for(u, si.fetch_robots))
    iller = iller if iller is not None else [x["ad"] for x in json.loads(te.ILLER.read_text(encoding="utf-8"))["iller"]]
    kurum_adi = {k["id"]: k["ad"] for k in te.envanter(c)}
    db = baglan(durum)
    # Künye listesi (OpenAlex) yalnız verilirse: main() sunucuda KUNYE ile çağırır.
    eklenen = kunye_yukle(db, simdi, kunye_yolu) if kunye_yolu else 0
    ozet = (ozet_bilgileri(db, c, simdi, b.get("ozet_parti", 0), ozet_getir, kunye_yolu, uyku) if kunye_yolu
            else {"secilen": 0, "ozetli": 0, "hata": None})
    cozumleyici_var = donustur is not None or docling_var() or pdfplumber_var()
    secilen = bekleyenler(db, simdi, b["parti"]) if cozumleyici_var else []
    t0, sonuclar = time.monotonic(), []
    il_ilce = ilceler()
    hiz = Hiz(b.get("alan_araligi_sn", 0), uyku)
    def kalan():  # bütçenin kalanı; tek belge `tek_belge_sn` ile de sınırlı (alt süreç süre dolunca sonlandırılır)
        return min(b.get("tek_belge_sn", b["butce_sn"]), b["butce_sn"] - (time.monotonic() - t0))

    for satir in secilen:  # sıralı: Docling ayrı süreçte, bir belge
        if kalan() < b.get("en_az_kalan_sn", 0):
            break
        r = isle(db, satir, c, simdi, indir, donustur, robots_for, c["urun_sozlugu"], iller, il_ilce, kurum_adi, hiz,
                 sure_sn=kalan())
        sonuclar.append(r)
        db.commit()
        if r["durum"] == "ortam_hatasi":  # model dosyası yok: kalan belgeler de aynı hatayı verir
            break
    yeniden = yeniden_islenecekler(db, simdi, b.get("yeniden_isleme_parti", 0)) if cozumleyici_var else []
    for satir in yeniden:  # düşük öncelik: yeni belgelerden sonra, kalan bütçeyle
        if kalan() < b.get("en_az_kalan_sn", 0) or (sonuclar and sonuclar[-1]["durum"] == "ortam_hatasi"):
            break
        r = isle(db, satir, c, simdi, indir, donustur, robots_for, c["urun_sozlugu"], iller, il_ilce, kurum_adi, hiz, yeniden=True,
                 sure_sn=kalan())
        sonuclar.append(r)
        db.commit()
    calisma = {"ts": simdi.isoformat(timespec="seconds"), "kunye_kuyruga_eklenen": eklenen, "ozet_bilgisi": ozet,
               "docling_modelleri": model_durumu(durum),
               "cozumleyici": ("docling" if (donustur is not None or docling_var()) else ("pdfplumber" if pdfplumber_var() else "yok")),
               "secilen": len(secilen), "yeniden_isleme_secilen": len(yeniden), "islenen": len(sonuclar),
               "yarida_kalan": len(secilen) + len(yeniden) - len(sonuclar), "sure_sn": round(time.monotonic() - t0, 1),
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
    if not (docling_var() or pdfplumber_var() or KUNYE.exists()):
        print(json.dumps({"atlandi": "çözümleyici yok (docling/pdfplumber kurulu değil) ve künye listesi yok"}, ensure_ascii=False))
        return None
    if x.son:
        try:
            son = datetime.fromisoformat(json.loads(Path(x.son).read_text())["ts"])
            if (simdi or datetime.now(timezone.utc)) - son < timedelta(hours=ARALIK_SAAT):
                print(json.dumps({"atlandi": f"son çalışma {ARALIK_SAAT} saatten yeni"}, ensure_ascii=False))
                return None
        except (OSError, ValueError, KeyError, TypeError):
            pass
    out = calistir(x.cikti, x.durum, simdi, kunye_yolu=KUNYE)
    if x.son:
        kk.damgala(x.son, simdi)
    return out


if __name__ == "__main__":
    main()
