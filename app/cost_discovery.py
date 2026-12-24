"""Üretim maliyeti keşfi (yapay zekâ kullanmaz, yayın yok).

config/cost_sources.json'daki kurum arşiv sayfalarından rapor bağlantıları bulunur (izinli alan adları, robots.txt),
dosyalar indirilir ve doğrulanır (PDF imzası, boyut), tablolardan ürün bazında maliyet kalemleri çıkarılır:
gübre, mazot/akaryakıt, tohum, sulama, işçilik, enerji, yem, verim, satış fiyatı, kârlılık, toplam maliyet; ayrıca
destek tutarları ve girdi pariteleri ayrı türde (maliyet sayılmaz).

Kurallar: birim satırda, başlıkta ya da tabloda açıkça yazmıyorsa değer alınmaz; sayı dönüştürülmez (ham hücre
saklanır); dönem tablodan okunur. Bütün değerler "aday"dır; editör onaylayıp knowledge_entries.json'a
production_cost kaydı olarak eklemeden ekonomik hesaba girmez. Erişilemeyen kaynak raporda görünür.
"""
from app.consistency import open_archive_db
import argparse
import csv
import io
import json
import os
import re
import sys
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import birlestir, kayitlar

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
MAX_BYTES = 40_000_000
SOURCES = Path(__file__).resolve().parents[1] / "config/cost_sources.json"

# Maliyet kalemleri (Türkçe/İngilizce satır etiketi sözcükleri). Sıra önemlidir: ilk eşleşen kalem alınır.
ITEMS = [
    ("support", ("destek", "desteğ", "support", "fark ödeme", "deficiency payment")),
    ("parity", ("parite", "parity", "/gübre", "/mazot", "/tohum", "/fertilizer", "/fuel", "/seed")),
    ("net_return", ("net getiri", " kâr ", "net kâr", "net return", "less total costs", "less operating costs", "gross margin",
                    "net margin", "brüt kâr")),
    ("total_cost", ("toplam maliyet", "üretim maliyeti", "birim maliyet", "total cost", "total, costs listed", "costs listed",
                    "cost of production", "production cost", "üretim masraf")),
    ("operating_cost", ("total, operating costs", "operating costs", "değişken masraf", "işletme masraf")),
    ("fertilizer", ("gübre", "fertilizer", "fertiliser")),
    ("fuel", ("mazot", "akaryakıt", "motorin", "fuel")),
    ("seed", ("tohum", "seed")),
    ("irrigation", ("sulama", "irrigation")),
    ("labor", ("işçilik", "labor", "labour")),
    ("energy", ("elektrik", "enerji", "electricity", "energy")),
    ("feed", ("yem", "feed")),
    ("yield", ("verim", "yield")),
    ("price", ("satış fiyatı", "üretici fiyatı", "price", "fiyat")),
    ("total_cost", ("maliyet", "cost")),  # genel "maliyet": kalem belirtilmemişse toplam/birim maliyet sayılır
]
UNIT = re.compile(r"(TL\s*/\s*(da|dekar|kg|ton|lt|litre|l|ha|baş)|kr\s*/\s*kg|\$\s*/\s*(acre|bu|bushel|ton|cwt)|"
                  r"dollars per [a-z ]+|€\s*/\s*(ha|t)|EUR\s*/\s*(ha|t)|kg\s*/\s*da|ton\s*/\s*ha|bushels per [a-z ]+|"
                  r"cwt)", re.I)


def low(text):
    # "İ" önce çevrilir: Python'da "İ".lower() birleşik nokta (U+0307) bırakır ve "MALİYET" hiçbir kalemle eşleşmez.
    return str(text or "").replace("İ", "i").replace("I", "ı").lower().replace("ı", "i").replace("â", "a").replace("\u0307", "")


INPUTS = ("fertilizer", "fuel", "seed", "irrigation", "labor", "energy", "feed")


def item_of(label):
    """Kalem. Etiket birden çok girdiyi birlikte sayıyorsa (ör. 'Toprak hazırlığı (tohum, işçilik, yakıt)') tek bir girdiye
    yazılmaz: 'composite_cost' olur."""
    t = " " + low(label) + " "
    hits = [item for item, words in ITEMS if any(low(w) in t for w in words)]
    if not hits:
        return None
    if hits[0] in INPUTS and len({h for h in hits if h in INPUTS}) > 1:
        return "composite_cost"
    return hits[0]


def unit_of(*texts):
    for t in texts:
        m = UNIT.search(str(t or ""))
        if m:
            return re.sub(r"\s+", " ", m.group(0)).strip()
    return None


# ---------------------------------------------------------------- keşif
class Anchors(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self._href, self._text = [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href, self._text = dict(attrs).get("href"), []

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href:
            self.links.append((self._href, " ".join("".join(self._text).split())))
            self._href = None


RETRY_WAIT_S = 20


def transient(e):
    """Geçici ağ hatası mı (bağlantı koptu, zaman aşımı, el sıkışma zaman aşımı, 429/5xx)? Sertifika, 404, robots,
    izinli olmayan adres kalıcıdır: yeniden denenmez."""
    import ssl
    import urllib.error
    if isinstance(e, urllib.error.HTTPError):
        return e.code == 429 or e.code >= 500
    if isinstance(e, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(e):
        return False
    if isinstance(e, (TimeoutError, ConnectionError)):
        return True
    if isinstance(e, urllib.error.URLError):
        r = e.reason
        return isinstance(r, (TimeoutError, ConnectionError, OSError)) and "CERTIFICATE" not in str(r) or "timed out" in str(r)
    return False


def get(url, hosts, opener=None, retries=1, sleep=None):
    """İzinli alandan okuma. Geçici hata bir kez, RETRY_WAIT_S bekledikten sonra yeniden denenir (kontrollü:
    en çok 1 ek istek); kalıcı hata hemen bildirilir."""
    import time
    sleep = time.sleep if sleep is None else sleep
    for attempt in range(retries + 1):
        try:
            return _get_once(url, hosts, opener)
        except Exception as e:
            if attempt >= retries or not transient(e):
                raise
            sleep(RETRY_WAIT_S)


def _get_once(url, hosts, opener=None):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in hosts or u.username or u.password:
        raise ValueError("İzinli olmayan adres")
    if opener:
        return opener(url)
    req = urllib.request.Request(openalex_url(url), headers={"User-Agent": AGENT})
    from app import tls
    from app.robots_gate import hosts_with_aliases
    with tls.urlopen(req, timeout=60) as r:
        # Kurumun kendi eş adına yönlendirme izinli (data.tuik.gov.tr → veriportali.tuik.gov.tr); başka alan reddedilir
        if urllib.parse.urlsplit(r.url).hostname not in set(hosts) | set(hosts_with_aliases(hosts)):
            raise ValueError("İzinli alan dışına yönlendirme")
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Dosya çok büyük")
    return data


def robots_ok(url, hosts, opener=None):
    """RFC 9309 kapısı (app/robots_gate.py): 4xx serbest, 5xx/erişilemez/HTML sayfası yasak."""
    from app import robots_gate
    return robots_gate.allowed(url, AGENT, lambda u: _get_once(u, robots_gate.hosts_with_aliases(hosts), opener))


SUBPAGE = re.compile(r"(faaliyet|rapor|yay[ıi]n|maliyet|brifing|belge|istatistik|dok[uü]man|fizibilite|kütüphane|kutuphane)", re.I)


def links_of(page_url, spec, opener=None):
    html = get(page_url, spec["hosts"], opener).decode("utf-8", errors="replace")
    p = Anchors()
    p.feed(html)
    out = []
    for href, text in p.links:
        url = birlestir(page_url, (href or "").strip())
        if url.startswith("http://") and urllib.parse.urlsplit(url).hostname in spec["hosts"]:
            url = "https://" + url[len("http://"):]  # izinli alanda güvenli bağlantı
        out.append((urllib.parse.quote(url, safe=":/?&=%#+,;@~"), text))
    return out


def discover(spec, opener=None):
    """Kurum sayfasından desene uyan belge bağlantıları (en çok max_documents). depth=2 ise rapor/yayın/faaliyet
    adlı alt sayfalara (en çok 6, aynı alan) da bakılır."""
    pattern = re.compile(spec["link_pattern"], re.I)
    pages = [(spec["seed"], links_of(spec["seed"], spec, opener))]
    if spec.get("depth", 1) >= 2:
        subs = []
        for url, text in pages[0][1]:
            if (urllib.parse.urlsplit(url).hostname in spec["hosts"] and fmt_of(url) == "html" and url not in subs
                    and url.rstrip("/") != spec["seed"].rstrip("/") and SUBPAGE.search(urllib.parse.unquote(url) + " " + text)):
                subs.append(url)
        for url in subs[:6]:
            try:
                pages.append((url, links_of(url, spec, opener)))
            except Exception:
                continue  # alt sayfa okunamazsa ana sayfa sonuçları geçerli
    out, seen = [], set()
    for _, links in pages:
        for url, text in links:
            url = urllib.parse.urldefrag(url)[0]  # "…/sayfa/#language" aynı belgedir
            if _accept(url, text, spec, pattern, seen):
                seen.add(url)
                out.append({"url": url, "text": text[:200], "format": fmt_of(url)})
                if len(out) >= spec["max_documents"]:
                    return out
    return out


def _accept(url, text, spec, pattern, seen):
    host = urllib.parse.urlsplit(url).hostname
    if host not in spec["hosts"] or url in seen:
        return False
    fmt = fmt_of(url)
    return fmt in spec["formats"] and bool(pattern.search(urllib.parse.unquote(url)) or pattern.search(text))


def fmt_of(url):
    path = urllib.parse.urlsplit(url).path.lower()
    for ext in ("pdf", "csv", "xlsx"):
        if path.endswith("." + ext):
            return ext
    return "html"


# ---------------------------------------------------------------- çıkarım
def from_ers_csv(raw, doc):
    """USDA ERS Commodity Costs and Returns (uzun biçim). Yalnızca ABD toplamı ve boyut ayrımı olmayan satırlar."""
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    need = {"Commodity", "Item", "Units", "Region", "Year", "Value"}
    if not need <= set(rows.fieldnames or []):
        raise ValueError("Beklenen ERS sütunları yok: " + ", ".join(sorted(need - set(rows.fieldnames or []))))
    out = []
    for r in rows:
        region = (r.get("Region") or "").strip()
        if region not in ("U.S. total", "United States") or (r.get("Size") or "No specific size").strip() != "No specific size":
            continue
        label = (r.get("Item") or "").strip()
        item, unit = item_of(label), (r.get("Units") or "").strip()
        value = (r.get("Value") or "").strip()
        if not item or not unit or not re.fullmatch(r"-?\d+(\.\d+)?", value):
            continue
        out.append({"product_hint": r.get("Commodity"), "item": item, "label": label, "period": (r.get("Year") or "").strip(),
                    "value": value, "unit": unit, "region": "ABD",
                    "record": f"{r.get('Category', '').strip()} / {label} / {region} / {r.get('Year')}"})
    return out


def from_tables(tables, doc):
    """Genel tablo: dönemler üst satırda (yıl ya da 2023/24), kalem satırlarda. Birim yoksa değer alınmaz."""
    from app.pdf_tables import number, period
    out = []
    for t in tables:
        rows = [[str(c or "").strip() for c in r] for r in t["rows"] if r]
        if len(rows) < 2:
            continue
        h_at = next((i for i, r in enumerate(rows[:3]) if any(j and (period(c) or product_of(c)) for j, c in enumerate(r))), 0)
        header, body = rows[h_at], rows[h_at + 1:]
        unit_cols = [j for j, c in enumerate(header) if low(c).strip() in ("birim", "unit", "units")]
        periods = {j: period(h) for j, h in enumerate(header) if j and period(h)}
        columns = {}
        if periods:
            columns = {j: (p, None) for j, p in periods.items()}
        else:
            # ürün sütunlu tablo (makalelerde yaygın): dönem tablo başlığındaki yıldan, yoksa 'belirtilmedi'
            year = re.search(r"\b((?:19|20)\d\d)\b", str(t.get("caption") or ""))
            prods = {j: h for j, h in enumerate(header) if j and product_of(h)}
            columns = {j: ((year.group(1) if year else "belirtilmedi", False), h) for j, h in prods.items()}
        if not columns:
            found = _transposed(header, body, t)
            out += found or _label_value(rows, t, doc)
            continue
        for r in body:
            label = r[0]
            item = item_of(label)
            if not item:
                continue
            # Birim yalnızca satırın kendi etiketinden, ilk sütun başlığından ya da tablo başlığından alınır;
            # başka satırın birimi bu satıra taşınmaz.
            own = [r[j] for j in range(1, len(r)) if j not in columns and number(r[j]) is None]  # aynı satırın birim hücresi
            unit = unit_of(label, *own, *[r[j] for j in unit_cols if j < len(r)], header[0], t.get("caption"))
            if not unit:
                continue  # birim yazmıyor: değer alınmaz
            for j, (p, hint) in columns.items():
                if j < len(r) and number(r[j]) is not None:
                    out.append({"product_hint": hint, "item": item, "label": label, "period": p[0], "estimate": p[1],
                                "value": number(r[j]), "raw": r[j], "unit": unit,
                                "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{label}', sütun '{header[j]}'"})
    return out


MONTHS = {"ocak": 1, "subat": 2, "şubat": 2, "mart": 3, "nisan": 4, "mayis": 5, "mayıs": 5, "haziran": 6, "temmuz": 7,
          "agustos": 8, "ağustos": 8, "eylul": 9, "eylül": 9, "ekim": 10, "kasim": 11, "kasım": 11, "aralik": 12, "aralık": 12}
REGION = re.compile(r"((?:marmara|ege|akdeniz|karadeniz|iç anadolu|ic anadolu|doğu anadolu|dogu anadolu|güneydoğu anadolu|"
                    r"guneydogu anadolu)\s+bölgesi|türkiye\s+ortalamas[ıi])", re.I)


def period_of_text(*texts):
    """'OCAK-2026' → '2026-01'; yalnızca yıl varsa yıl; yoksa 'belirtilmedi'."""
    for t in texts:
        t = urllib.parse.unquote(str(t or "")).lower()
        m = re.search(r"(" + "|".join(MONTHS) + r")[\s_\-]*((?:19|20)\d\d)", t)
        if m:
            return f"{m.group(2)}-{MONTHS[m.group(1)]:02d}"
    for t in texts:
        m = re.search(r"\b((?:19|20)\d\d)\b", urllib.parse.unquote(str(t or "")))
        if m:
            return m.group(1)
    return "belirtilmedi"


# Gider/gelir tablosu satırları ("1- YEM … GİDERİ", "TOPLAM", "GELİR TOPLAM", "FARK", "MALİYET"): belgede birimi yalnız "TL".
ACCOUNT_ROW = re.compile(r"^(?:\d+\s*[-–.)]|toplam\b|gider|gelir|fark\b|maliyet\b|buza[gğ][ıi]|g[uü]bre gelir|di[gğ]er gider)")


def row_region_of(header, r):
    return "bolge" in low(header[0]).replace("ö", "o")


def _account_row(r, rows, t, head_text, region, period, doc):
    """Gider/gelir satırı: değer satırın son sayı hücresidir (öncesi % payıdır). Birim belgeden türetilir:
    "MALİYET" satırı litre başınadır (TL/lt; tabloda/başlıkta litre geçmiyorsa alınmaz); diğer satırlar günlük hesaptır
    (TL/gün; tabloda 'TL/gün' yazan rasyon sütunu yoksa alınmaz). Kalem 'daily_account' (maliyet özetine girmez)."""
    from app.pdf_tables import number
    nums = [c for c in r[1:] if number(c) is not None]
    if not nums:
        return []
    table_text = low(" ".join([head_text, str(doc.get("text") or "")] + [c for row in rows for c in row]))
    label = " ".join(r[0].split())
    if low(label).startswith("maliyet"):
        if not re.search(r"litre|/\s*lt\b|\blt\b", table_text):
            return []
        item, unit = "total_cost", "TL/lt"
    else:
        if "tl/gün" not in table_text.replace(" ", ""):
            return []
        item, unit = "daily_account", "TL/gün"
    return [{"product_hint": f"{doc.get('text') or ''} {head_text}", "item": item,
             "label": f"{label} ({region or 'bölge belirtilmedi'})", "period": period, "estimate": False,
             "value": number(nums[-1]), "raw": nums[-1], "unit": unit, "region": region or "belirtilmedi",
             "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{label[:60]}' (belgede birim yalnız TL; {unit} tablodan türetildi)"}]


def _label_value(rows, t, doc):
    """Etiket–değer tabloları (ör. Ulusal Süt Konseyi aylık çiğ süt maliyeti): dönem ve ürün sütunu yok.
    Birim satır etiketinde ("Maliyet (TL/lt)") ya da değerin sütun başlığında ("BİRİM FİYAT (TL/kg)") yazmalıdır;
    "TL", "TL/gün" gibi neye göre olduğu belirsiz birimler alınmaz. Bölge tablonun kendi başlığından okunur;
    okunamazsa 'belirtilmedi' yazılır (başka tablodan taşınmaz). Dönem belge adresi ya da başlığından (ay-yıl)."""
    from app.pdf_tables import number
    head_text = " ".join([str(t.get("caption") or "")] + [c for r in rows[:2] for c in r])
    regions = {low(m.group(1)) for m in REGION.finditer(head_text)}
    region = next(iter(regions)).title() if len(regions) == 1 else None
    period = period_of_text(doc.get("url"), t.get("caption"), doc.get("text"))
    header = rows[0]
    col_units = {j: unit_of(h) for j, h in enumerate(header) if j and unit_of(h)}
    out = []
    for r in rows[1:]:
        cells = [c for c in r if c]
        if not cells or number(cells[0]) is not None:
            continue
        label = cells[0]
        unit, item = unit_of(label), item_of(label)
        found = []
        if unit and item:
            nums = [c for c in r[1:] if number(c) is not None]
            if nums:
                found.append((item, unit, label, nums[-1]))
        row_region = None
        if "bolge" in low(header[0]).replace("ö", "o"):  # "BÖLGELER | MALİYET(TL/LT)": satır etiketi bölgedir
            row_region = _tr_title(re.sub(r"\s*B[ÖO]LGES[İI]$", "", r[0].strip(), flags=re.I)) or None
        if ACCOUNT_ROW.match(low(r[0])) and not unit and not row_region_of(header, r):
            out += _account_row(r, rows, t, head_text, region, period, doc)
            continue  # gider/gelir tablosu satırı: sütun başlığının (TL/kg) birimi bu satıra taşınmaz
        for j, u in col_units.items():
            if row_region:
                if j < len(r) and number(r[j]) is not None and item_of(header[j]):
                    out.append({"product_hint": f"{doc.get('text') or ''} {head_text}", "item": item_of(header[j]),
                                "label": f"{header[j]} ({row_region})", "period": period, "estimate": False,
                                "value": number(r[j]), "raw": r[j], "unit": u, "region": row_region,
                                "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{r[0][:60]}'"})
                continue
            it = "feed" if "yem" in low(header[0]) else (item_of(r[0]) or item_of(header[j]))  # rasyon tablosu: girdi yemdir
            if j < len(r) and number(r[j]) is not None and it and r[0]:
                found.append((it, u, f"{r[0]} — {header[j]}", r[j]))
        for it, u, lab, raw in found:
            out.append({"product_hint": f"{doc.get('text') or ''} {head_text}", "item": it, "label": f"{lab} ({region or 'bölge belirtilmedi'})",
                        "period": period, "estimate": False, "value": number(raw), "raw": raw, "unit": u,
                        "region": region or "belirtilmedi",
                        "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{lab[:60]}'"})
    return out


# Ürün adı geçse de ürünün kendisi olmayan satırlar (yan ürün, yem, tohumluk): ürüne yazılmaz.
BYPRODUCT = ("silaj", "saman", " sap", "küspe", "kepek", "posa", "tohumluk", "fide", " yemi")


def _transposed(header, body, t):
    """Ürünler satırda, kalemler sütunda (makalelerde yaygın; ör. Yozgat 2023 Çizelge 3–4). Birim yalnızca sütun
    başlığından; dönem tablo başlığındaki yıldan, yoksa 'belirtilmedi'. Ürün sözlüğünde olmayan satır alınmaz."""
    from app.pdf_tables import number
    year = re.search(r"\b((?:19|20)\d\d)\b", str(t.get("caption") or ""))
    cols = {}
    for j, h in enumerate(header):
        if j and item_of(h) and unit_of(h):
            cols[j] = (item_of(h), unit_of(h), re.sub(r"\s+\d+$", "", h).strip())
    out = []
    if not cols:
        return out
    if "yem" in low(header[0]):
        return []  # rasyon tablosu: satırlar yem girdisidir, ürün değil (ör. "MISIR SİLAJI" mısır fiyatı değildir)
    for r in body:
        if not r or not product_of(r[0]) or any(w in low(r[0]) for w in BYPRODUCT):
            continue
        for j, (item, unit, label) in cols.items():
            if j < len(r) and number(r[j]) is not None:
                out.append({"product_hint": r[0], "item": item, "label": label, "period": year.group(1) if year else "belirtilmedi",
                            "estimate": False, "value": number(r[j]), "raw": r[j], "unit": unit,
                            "record": f"sayfa {t.get('page')}, tablo {t.get('index')}, satır '{r[0]}', sütun '{label}'"})
    return out


def product_of(*texts):
    from app.comparison.match import products
    found = set()
    for t in texts:
        found |= products({"title": urllib.parse.unquote(str(t or "")).replace("-", " ").replace("_", " ")})
    return sorted(found)


_LAST_TABLES = []
_LAST_META = {}
# Ön eleme (Docling'den önce, metin katmanından): maliyet sözcüğü geçmeyen PDF Docling'e verilmez. low() ile karşılaştırılır.
COST_WORDS = re.compile(r"maliyet|masraf|tl\s*/\s*(da|dekar|kg|lt|litre)\b|\bcosts?\b")


class Prefiltered(Exception):
    """Belge ön elemede ayrıldı (hata değil): maliyet sözcüğü yok ya da metin katmanı yok."""


class DocTimeout(Exception):
    """Belge süre sınırını aştı; çalışan süreç sonlandırıldı."""


def pdf_pages_text(raw):
    """Sayfa metinleri (Docling'in bağımlılığı pypdfium2, yoksa pypdf). Okuyucu yoksa ya da dosya okunamazsa None:
    ön eleme yapılmaz, belge eskisi gibi Docling'e gider."""
    try:
        import pypdfium2 as pdfium
    except ImportError:
        pdfium = None
    try:
        if pdfium is not None:
            pdf = pdfium.PdfDocument(raw)
            try:
                out = []
                for i in range(len(pdf)):
                    page = pdf[i]
                    tp = page.get_textpage()
                    out.append(tp.get_text_range() or "")
                    tp.close()
                    page.close()
                return out
            finally:
                pdf.close()
        import pypdf
        return [pg.extract_text() or "" for pg in pypdf.PdfReader(io.BytesIO(raw)).pages]
    except ImportError:
        return None
    except Exception:  # noqa: BLE001 — bozuk ya da şifreli: kararı Docling versin
        return None


def _worker_loop(conn):
    """Kalıcı çalışan süreç: Docling modelleri bir kez yüklenir; yalnız süre aşımında süreç yeniden başlar."""
    while True:
        try:
            msg = conn.recv()
        except EOFError:
            return
        if msg is None:
            return
        if msg == "warm":  # Docling modellerini ilk belgeden önce yükle (ilk kullanımda indirme olabilir)
            try:
                from app.pdf_tables import converter
                converter()
                conn.send(("ok", None, [], {}))
            except Exception as e:  # noqa: BLE001
                conn.send(("error", f"{type(e).__name__}: {str(e)[:160]}", [], {}))
            continue
        doc, raw, tables_of = msg
        try:
            values = extract(doc, raw, tables_of)
            conn.send(("ok", values, list(_LAST_TABLES), dict(_LAST_META)))
        except Prefiltered as e:
            conn.send(("skip", str(e), [], dict(_LAST_META)))
        except Exception as e:  # noqa: BLE001
            conn.send(("error", f"{type(e).__name__}: {str(e)[:160]}", list(_LAST_TABLES), dict(_LAST_META)))


class DocWorker:
    """Ağır belgeyi (PDF, XLSX) ayrı süreçte, süre sınırıyla çıkarır. Sınır aşılırsa süreç öldürülür, sıradaki belge
    yeni bir süreçte devam eder; ana süreç etkilenmez."""

    def __init__(self):
        self.proc = self.conn = None

    def _start(self):
        import multiprocessing
        ctx = multiprocessing.get_context("spawn")
        self.conn, child = ctx.Pipe()
        self.proc = ctx.Process(target=_worker_loop, args=(child,), daemon=True)
        self.proc.start()
        child.close()

    def extract(self, doc, raw, tables_of, limit):
        if self.proc is None or not self.proc.is_alive():
            self._start()
        self.conn.send((doc, raw, tables_of))
        if not self.conn.poll(max(0.0, limit)):
            self.kill()
            raise DocTimeout(f"belge süre sınırı aşıldı ({round(limit)} sn)")
        kind, payload, tables, meta = self.conn.recv()
        _LAST_TABLES[:] = tables
        _LAST_META.clear()
        _LAST_META.update(meta)
        if kind == "skip":
            raise Prefiltered(payload)
        if kind == "error":
            raise RuntimeError(payload)
        return payload

    def warm(self, limit):
        """Isınma: model yükleme süresi ilk belgenin süre sınırından düşmesin. Başarısızsa belge yine denenir."""
        if self.proc is None or not self.proc.is_alive():
            self._start()
        self.conn.send("warm")
        if not self.conn.poll(max(0.0, limit)):
            self.kill()
            return f"ısınma süre sınırı aşıldı ({round(limit)} sn)"
        kind, payload, _t, _m = self.conn.recv()
        return None if kind == "ok" else payload

    def kill(self):
        if self.proc is not None:
            self.proc.kill()
            self.proc.join(5)
        self.proc = self.conn = None

    def close(self):
        if self.proc is not None and self.proc.is_alive():
            try:
                self.conn.send(None)
                self.proc.join(5)
            except (OSError, EOFError):
                pass
        self.kill()


def _picklable(fn):
    """Süreç sınırı yalnız modül düzeyindeki işlevlerle çalışır (spawn); lambda verilirse çıkarım aynı süreçte kalır."""
    if fn is None:
        return True
    import pickle
    try:
        pickle.dumps(fn)
        return True
    except Exception:  # noqa: BLE001
        return False


def _tr_title(text):
    """Türkçe başlık biçimi: 'AKDENİZ' → 'Akdeniz', 'İÇ ANADOLU' → 'İç Anadolu' (str.title() İ/ı'yı bozar)."""
    words = []
    for w in str(text or "").strip().split():
        w = w.replace("I", "ı").replace("İ", "i").lower()
        words.append((w[0].replace("i", "İ").replace("ı", "I").upper() + w[1:]) if w else w)
    return " ".join(words)


# Yem adı → ürün (yalnız açık adlar). low() sonrası metinle eşleşir.
FEED_TYPE = re.compile(r"(etlik pili[cç]|yumurta tavu[gğ]u|yumurta|s[uü]t|besi)\s+yemi")
FEED_PRODUCT = {"etlik pilic": "poultry", "etlik piliç": "poultry", "yumurta": "poultry", "yumurta tavugu": "poultry",
                "yumurta tavuğu": "poultry", "sut": "dairy", "süt": "dairy"}


def _takes_page_range(fn):
    """tables_of(path, page_range) biçimindeyse True (test ve alternatif çıkarıcılar için)."""
    import inspect
    try:
        params = [q for q in inspect.signature(fn).parameters.values() if q.kind in (q.POSITIONAL_ONLY, q.POSITIONAL_OR_KEYWORD)]
    except (TypeError, ValueError):
        return False
    return len(params) >= 2


def extract(doc, raw, tables_of=None):
    if doc["format"] == "csv":
        values = from_ers_csv(raw, doc)
    elif doc["format"] == "html":
        values = from_text(raw, doc)
    else:
        if doc["format"] == "pdf" and not raw.startswith(b"%PDF"):
            raise ValueError("PDF imzası yok (geçersiz dosya)")
        page_range = None
        _LAST_META.clear()
        if doc["format"] == "pdf":
            pages = pdf_pages_text(raw)
            if pages is not None:
                _LAST_META["pages"] = len(pages)
                if not any(p.strip() for p in pages):
                    raise Prefiltered("metin katmanı yok (taranmış olabilir; OCR açılmaz)")
                hits = [i for i, p in enumerate(pages) if COST_WORDS.search(low(p))]
                if not hits:
                    raise Prefiltered("maliyet sözcüğü yok")
                # Docling'e yalnız maliyet geçen sayfalar ve komşuları (1 tabanlı, kapsayıcı aralık)
                page_range = (max(1, min(hits)), min(len(pages), max(hits) + 2))
                _LAST_META["page_range"] = list(page_range)
                # Devam: doc["_from"] bir önceki çalışmada biten sayfadan sonraki sayfa; doc["_chunk"] tek seferde okunan
                # en çok sayfa. Tamamı okunamasa bile biten parçalar kaybolmaz, kalan sayfadan devam edilir.
                lo, hi = page_range
                start = min(max(lo, int(doc.get("_from") or lo)), hi)
                end = min(hi, start + int(doc["_chunk"]) - 1) if doc.get("_chunk") else hi
                page_range = (start, end)
                _LAST_META["chunk"] = [start, end]
        if tables_of is None:
            from app.pdf_tables import docling_tables

            def tables_of(path):
                return docling_tables(path, page_range=page_range)
        elif page_range and _takes_page_range(tables_of):
            _fn = tables_of

            def tables_of(path):
                return _fn(path, page_range)
        with tempfile.NamedTemporaryFile(suffix="." + doc["format"], delete=False) as f:
            f.write(raw)
            path = f.name
        try:
            tables = tables_of(path)
            if page_range and "chunk" in _LAST_META:  # sürüm sayfa aralığını yok sayıp bütün belgeyi döndürdüyse parça dışını at
                tables = [t for t in tables if not isinstance(t.get("page"), int) or page_range[0] <= t["page"] <= page_range[1]]
            _LAST_TABLES[:] = [{"page": t.get("page"), "caption": str(t.get("caption") or "")[:80],
                                "head": [r[:6] for r in t["rows"][:2]]} for t in tables]
            values = from_tables(tables, doc)
        finally:
            os.unlink(path)
    # Belge adı ve metni ürün söylemiyorsa kaynağın yapılandırmadaki tek konusu (default_products) kullanılır
    products = product_of(doc["url"], doc.get("text"), doc.get("article")) or list(doc.get("default_products") or [])
    for v in values:
        hint = product_of(v.pop("product_hint", None)) if v.get("product_hint") else []
        hint = hint or (product_of(v.pop("product_hint_text")) if v.get("product_hint_text") else [])
        v.pop("product_hint_text", None)
        v["products"] = hint or products or ["belirlenmedi"]
        feed = FEED_TYPE.search(low(v.get("label") or ""))
        if v.get("item") == "feed" and feed:
            v["feed_type"] = feed.group(0)  # "etlik piliç yemi" gibi: yem türü ayrı alanda
            if v["products"] == ["belirlenmedi"] and feed.group(1) in FEED_PRODUCT:
                v["products"] = [FEED_PRODUCT[feed.group(1)]]  # yalnız açık yem adları; emin olunamayan eşleme yok
    return values


# ---------------------------------------------------------------- metin adaptörü (basın açıklamaları, HTML)
class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.skip, self.title, self.in_title, self.date = [], 0, [], False, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "nav", "footer"):
            self.skip += 1
        if tag == "title":
            self.in_title = True
        if tag == "meta" and a.get("property") in ("article:published_time", "og:updated_time") and a.get("content"):
            self.date = self.date or a["content"]
        if tag == "time" and a.get("datetime"):
            self.date = self.date or a["datetime"]
        if tag in ("p", "br", "li", "div", "td", "tr", "h1", "h2", "h3"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer") and self.skip:
            self.skip -= 1
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)
        elif not self.skip:
            self.parts.append(data)


# Tutar yazılışları: "6.140 TL", "6 bin 140 lira" (= 6.140), "15 bin lira", "2 milyon 500 bin lira", "10 lira 87 kuruş".
MONEY = re.compile(r"(?:(?P<mil>\d{1,3}(?:,\d+)?)\s+milyon(?:\s+(?P<mbin>\d{1,3})\s+bin)?(?:\s+(?P<mrest>\d{1,3}))?|"
                   r"(?P<bin>\d{1,3}(?:,\d+)?)\s+bin(?:\s+(?P<brest>\d{1,3}))?|"
                   r"(?P<plain>\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?))\s*(?:TL|lira)(?:\s*(?P<kr>\d{1,2})\s*kuruş)?", re.I)


def money_value(m):
    """MONEY eşleşmesinin TL değeri (float). 'X bin Y' ve 'X milyon Y bin Z' biçimleri genel olarak çözülür."""
    g = m.groupdict()
    if g.get("mil") is not None:
        total = float(g["mil"].replace(",", ".")) * 1_000_000 + (int(g["mbin"]) * 1000 if g.get("mbin") else 0) + (int(g["mrest"]) if g.get("mrest") else 0)
    elif g.get("bin") is not None:
        total = float(g["bin"].replace(",", ".")) * 1000 + (int(g["brest"]) if g.get("brest") else 0)
    else:
        total = float(g["plain"].replace(".", "").replace(",", "."))
    return total + (int(g["kr"]) / 100 if g.get("kr") else 0)


PROFIT_NEAR = re.compile(r"\bkar(?:i|in|ina|inin|ini|lilik|marji|payi|orani|a)?\b")
BASIS = (("TL/kg", ("kilogram", " kg")), ("TL/da", ("dekar", " da ")), ("TL/lt", ("litre",)), ("TL/ton", (" ton",)))


def from_text(raw, doc):
    """Basın açıklaması / HTML metni: 'maliyet' geçen cümlelerdeki TL tutarları. Birim (kg, dekar, litre, ton) cümlede
    yazmıyorsa alınmaz. Yıl: sayfa tarihi ya da cümledeki '20xx yılı'; yoksa 'belirtilmedi'."""
    p = _Text()
    p.feed(raw.decode("utf-8", errors="replace"))
    text = re.sub(r"[ \t\r\f\v]+", " ", "".join(p.parts))
    title = " ".join("".join(p.title).split())
    page_year = (re.search(r"(20\d\d)", p.date or "") or [None, None])[1] if p.date else None
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        s = sentence.strip()
        if "maliyet" not in low(s) or len(s) < 20:
            continue
        unit = next((u for u, words in BASIS if any(w in " " + low(s) + " " for w in words)), None)
        if not unit:
            continue
        year = (re.search(r"(20\d\d)\s*yıl", s) or re.search(r"(20\d\d)", s) or [None, page_year])[1]
        for m in MONEY.finditer(s):
            # Kalem tutarın bulunduğu cümle parçasından (virgül/noktalı virgül arası) okunur; bulunamazsa cümleden
            clause = re.split(r"[,;]", s[:m.start()])[-1] + s[m.start():].split(",")[0]
            item = item_of(clause) or item_of(s.replace("maliyet", "")) or "total_cost"
            # "…fiyatlarındaki artışlarla mısır maliyeti … 6 bin 140 lira": tutardan önce en son geçen sözcük "maliyet" ise
            # (yalnızca bir "fiyat" sözcüğü daha önce geçtiği için) kalem fiyat değil maliyettir.
            before = low(s[:m.start()])
            if item == "price" and "maliyet" in before and before.rfind("maliyet") > max(before.rfind("fiyat"), before.rfind("price")):
                item = "total_cost"
            # Tutarın hemen yanında "kâr/kârı/kârına" geçiyorsa bu bir kâr payıdır, maliyet değil
            if PROFIT_NEAR.search(low(s[max(0, m.start() - 60):m.start()])) or PROFIT_NEAR.search(low(s[m.end():m.end() + 25])):
                item = "net_return"
            value = f"{money_value(m):.2f}".rstrip("0").rstrip(".")
            out.append({"product_hint_text": f"{title} {s}", "product_hint": None, "item": item,
                        "label": s[:200], "period": year or "belirtilmedi", "value": value, "unit": unit,
                        "record": f"metin: \"{s[:120]}\"", "method": doc.get("method") or "basın açıklaması (yöntem belirtilmemiş)"})
    return out


# ---------------------------------------------------------------- kaynak genişletme
def day_index(today=None):
    today = today or datetime.now(timezone.utc).date()
    return today.toordinal()


def rotate(items, n, today=None):
    """Her çalışmada sıradaki n öğe (3 günde bir çalışan iş: zamanla hepsi kapsanır)."""
    if not items or n >= len(items):
        return list(items)
    k = (day_index(today) // 3 * n) % len(items)
    return (list(items) + list(items))[k:k + n]


def expand(specs, today=None):
    """İl şablonu → il başına kaynak (sırayla); diğerleri olduğu gibi."""
    out = []
    for spec in specs:
        if spec.get("kind") == "provinces":
            # Öncelikli iller (Çukurova: Adana, Mersin, Hatay) her çalışmada; kalanlar sırayla
            first = [p for p in spec.get("priority", []) if p in spec["provinces"]]
            rest = [p for p in spec["provinces"] if p not in first]
            for slug in first + rotate(rest, spec["provinces_per_run"], today):
                host = spec["host_template"].format(slug=slug)
                out.append({**{k: v for k, v in spec.items() if k not in ("provinces", "provinces_per_run", "host_template", "seed_template",
                                                                          "priority")},
                            "id": f"{spec['id']}:{slug}", "seed": spec["seed_template"].format(slug=slug), "hosts": [host],
                            "region": f"{slug} (il)"})
        else:
            out.append(spec)
    return out


def openalex_documents(spec, opener=None):
    """Mevcut bilimsel motorun OpenAlex erişimiyle (science.get_json) DergiPark makaleleri; makale sayfasından PDF."""
    from app.comparison.science import get_json
    found = []
    for q in spec.get("queries", []):
        params = urllib.parse.urlencode({"search": q, "filter": "from_publication_date:2018-01-01", "per_page": "10",
                                         "select": "id,doi,title,publication_year,primary_location"})
        data = get_json("https://api.openalex.org/works?" + params, (lambda u: json.loads(opener(u))) if opener else None)
        for w in kayitlar(data, "results"):
            page = ((w.get("primary_location") or {}).get("landing_page_url") or "")
            if urllib.parse.urlsplit(page).hostname in spec["hosts"] and page not in found:
                found.append(page)
    return found


def article_pdf(page_url, spec, opener=None):
    html = get(page_url, spec["hosts"], opener).decode("utf-8", errors="replace")
    a = Anchors()
    a.feed(html)
    for href, _ in a.links:
        if re.search(r"/download/article-file/\d+", href or ""):
            return urllib.parse.urljoin(page_url, href)
    return None


def documents_for(spec, opener=None):
    """Erişim aşaması: kaynağın belgeleri. Giriş gerektiren sistemlere istek gönderilmez."""
    if spec.get("access") == "giriş-gerektirir":
        raise PermissionError("giriş gerektiriyor; yetkisiz erişim yapılmaz")
    retired = {r["url"] for r in spec.get("retired_documents", [])}  # kaldırılmış (404): yeniden denenmez
    docs = [{"url": u, "text": "", "format": fmt_of(u)} for u in spec.get("known_documents", []) if u not in retired]
    if spec.get("kind") == "openalex":
        known = spec.get("known_articles", [])
        try:
            found = openalex_documents(spec, opener)
        except Exception as e:
            if not known:
                raise
            spec.setdefault("_seed_error", f"OpenAlex: {type(e).__name__}: {str(e)[:120]}")
            found = []
        # bilinen makaleler her çalışmada; keşfedilenler sırayla
        pages = known + rotate([u for u in found if u not in known], spec["max_documents"])
        for page in pages:
            try:
                pdf = article_pdf(page, spec, opener)
            except Exception as e:
                spec.setdefault("_page_errors", []).append(f"makale sayfası {page[-60:]}: {type(e).__name__}")
                continue
            if pdf:
                docs.append({"url": pdf, "text": page, "format": "pdf", "article": page})
        return docs
    try:
        if not robots_ok(spec["seed"], spec["hosts"], opener):
            raise PermissionError("robots.txt izin vermiyor")
        found = discover({**spec, "max_documents": 50 if spec.get("rotate") else spec["max_documents"]}, opener)
        found = rotate(found, spec["max_documents"]) if spec.get("rotate") else found  # rotate: her çalışmada sıradakiler
    except Exception as e:
        if not docs:
            raise
        spec.setdefault("_seed_error", f"keşif sayfası: {type(e).__name__}: {str(e)[:120]}")
        found = []
    seen = {d["url"] for d in docs} | retired
    return docs + [d for d in found if d["url"] not in seen]


def vintage(period, today=None):
    year = re.match(r"(19|20)\d\d", str(period or ""))
    if not year:
        return "belirsiz", None
    y = int(year.group(0))
    current = (today or datetime.now(timezone.utc).date()).year
    return ("güncel" if y >= current - 1 else "tarihsel"), y


TIME_BUDGET_S = int(os.environ.get("COST_TIME_BUDGET_S", "3000"))
# Keşif en çok bu kadar sürer (toplam bütçenin içinde); belge başına çıkarım sınırı (ayrı süreç)
DISCOVERY_BUDGET_S = int(os.environ.get("COST_DISCOVERY_BUDGET_S", "600"))
DOC_TIME_LIMIT_S = int(os.environ.get("COST_DOC_TIME_LIMIT_S", "300"))
WARMUP_LIMIT_S = int(os.environ.get("COST_WARMUP_LIMIT_S", "600"))
# Maliyet sayılmayan kalemler: fiyat, verim, destek, parite, girdi fiyat endeksi (maliyet güncelleme çarpanı), net getiri
NOT_COST = ("price", "yield", "support", "parity", "input_price_index", "net_return", "daily_account")
INDEX_ITEM = "input_price_index"


def _turkish_spec(spec):
    return _turkish({"region": spec.get("region"), "source_id": spec.get("id")})


def run(output, sources_path=SOURCES, opener=None, tables_of=None, budget=None, today=None, discovery_budget=None,
        doc_limit=None, clock=None, progress=None, archive=None, asama=None, max_docs=None):
    """1) Erişim: her kaynağın belgeleri bulunur (keşif en çok discovery_budget sn). 2) Çıkarım: Türkiye kaynakları önce,
    kaynaklar arasında sırayla; ağır belge (PDF, XLSX) ayrı süreçte belge başına doc_limit sn. Toplam bütçe (budget) işin
    başından ölçülür: iş akışının 45 dakikalık sınırı aşılmasın. Bütçe dolduğunda kalanlar raporda.

    asama 'kesif': yalnız belge kuyruğu, çıkarım yok (sonraki çağrı kaldığı kaynaktan sürer).
    asama 'belge': kayıtlı kuyruktan en çok max_docs belge. İkisi de verilmezse eski tek koşu.
    """
    import time
    clock = clock or time.monotonic
    started, budget = clock(), TIME_BUDGET_S if budget is None else budget
    discovery_budget = DISCOVERY_BUDGET_S if discovery_budget is None else discovery_budget
    # doc_limit verilmezse (kütüphane kullanımı, testler) çıkarım aynı süreçte kalır; komut satırı sınırı açar.
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    # Önceki çalışmaların belge ilerleme kayıtları (arşivdeki cost_doc_progress tablosu); yoksa her şey ilk kez okunur.
    progress = dict(progress) if progress is not None else load_progress(archive)
    kuyruk_yol = p / "kesif-kuyruk.json"
    if asama == "belge":
        if not kuyruk_yol.is_file():
            bos = {"atlandi": "kesif kuyruğu yok", "durum": "girdi_yok", "asama": "belge", "publish_enabled": False}
            print("COST_DISCOVERY " + json.dumps(bos, ensure_ascii=False))
            return bos
        specs = expand(json.loads(Path(sources_path).read_text(encoding="utf-8"))["sources"], today)
        eski = json.loads(kuyruk_yol.read_text(encoding="utf-8"))
        by_id = {s["id"]: s for s in specs}
        order = []
        for item in eski.get("kayit") or []:
            spec = by_id.get(item.get("source_id"))
            doc = item.get("doc")
            if spec and isinstance(doc, dict) and doc.get("url"):
                order.append((spec, doc))
        status = {s["id"]: {"source_id": s["id"], "institution": s.get("institution"), "seed": s.get("seed"),
                            "access": {"attempted": 0, "ok": 1, "skipped": "keşif önceki çalışmada"},
                            "extraction": {"read": 0, "with_values": 0, "values": 0}, "errors": []} for s in specs}
        discovery_s = 0
        results = []
        return _cikar(p, order, status, results, tables_of, opener, started, budget, doc_limit, clock, today,
                      progress, discovery_s, max_docs, asama="belge")
    onceki = json.loads(kuyruk_yol.read_text(encoding="utf-8")) if (asama == "kesif" and kuyruk_yol.is_file()) else {}
    gorulen = set(onceki.get("gorulen") or [])
    specs = expand(json.loads(Path(sources_path).read_text(encoding="utf-8"))["sources"], today)
    status, queues = {}, {}
    for spec in specs:
        entry = {"source_id": spec["id"], "institution": spec["institution"], "seed": spec.get("seed"),
                 "access": {"attempted": 1, "ok": 0}, "extraction": {"read": 0, "with_values": 0, "values": 0}, "errors": []}
        if spec["id"] in gorulen:
            entry["access"] = {"attempted": 0, "ok": 1, "skipped": "önceki keşifte görüldü"}
            status[spec["id"]] = entry
            continue
        if spec.get("access") == "giriş-gerektirir":  # bilinçli atlama: erişim hatası sayılmaz
            entry["access"] = {"attempted": 0, "ok": 0, "skipped": "giriş gerektiriyor; yetkisiz erişim yapılmaz"}
            status[spec["id"]] = entry
            continue
        if clock() - started > discovery_budget:  # keşif çıkarımın süresini yemesin; kalan kaynak sonraki çalışmada
            entry["access"] = {"attempted": 0, "ok": 0, "skipped": f"keşif süresi doldu ({discovery_budget} sn); sonraki çalışmada"}
            status[spec["id"]] = entry
            continue
        try:
            docs = documents_for(spec, opener)
            entry["errors"] += spec.get("_page_errors", [])
            entry["access"]["ok"] = 0 if spec.get("_seed_error") else 1
            if spec.get("_seed_error"):
                entry["errors"].append("erişim: " + spec["_seed_error"])
            entry["documents_found"] = len(docs)
            queues[spec["id"]] = [(spec, d) for d in docs]
            gorulen.add(spec["id"])
        except Exception as e:  # erişilemeyen kaynak: raporda; tahmin yapılmaz
            entry["errors"].append(f"erişim: {type(e).__name__}: {str(e)[:160]}")
            gorulen.add(spec["id"])
        status[spec["id"]] = entry
    discovery_s = round(clock() - started, 1)
    print(json.dumps({"discovery_s": discovery_s}, ensure_ascii=False), flush=True)
    order = []
    while any(queues.values()):  # kaynaklar arasında sırayla: bir kaynak bütçeyi tek başına tüketmez
        for sid in list(queues):
            if queues[sid]:
                order.append(queues[sid].pop(0))
    # Türkiye kaynakları önce (yurt dışı CSV'ler hızlı ama binlerce tarihsel satır üretiyor); her grupta ucuz belge
    # (CSV, HTML) önce: ağır PDF'ler süre bütçesini tüketse de onlar kaybolmaz. Sıralama kararlıdır.
    # Önceki çalışmada yarım kalan ya da bütçe yüzünden atlanan belgeler her şeyden önce gelir (kaldığı yerden devam).
    order.sort(key=lambda sd: (progress.get(sd[1]["url"], {}).get("status") not in UNFINISHED,
                               not _turkish_spec(sd[0]), sd[1]["format"] in ("pdf", "xlsx")))
    eski_kayit = onceki.get("kayit") or []
    yeni_kayit = [{"source_id": spec["id"], "doc": doc} for spec, doc in order]
    birlesik = eski_kayit + yeni_kayit
    kuyruk_yol.write_text(json.dumps({"gorulen": sorted(gorulen), "kayit": birlesik, "publish_enabled": False},
                                     ensure_ascii=False), encoding="utf-8")
    if asama == "kesif":
        ozet = {"asama": "kesif", "yeni": len(yeni_kayit), "kuyruk": len(birlesik), "devam": len(gorulen) < len(specs),
                "publish_enabled": False}
        if not yeni_kayit and not birlesik:
            ozet["selected"] = 0
            ozet["processed"] = 0
        print("COST_DISCOVERY " + json.dumps(ozet, ensure_ascii=False))
        return ozet
    results = []
    return _cikar(p, order, status, results, tables_of, opener, started, budget, doc_limit, clock, today,
                  progress, discovery_s, max_docs, asama=asama)


def _cikar(p, order, status, results, tables_of, opener, started, budget, doc_limit, clock, today,
           progress, discovery_s, max_docs, asama=None):
    worker = DocWorker() if doc_limit and _picklable(tables_of) else None
    warmup = None
    if worker and tables_of is None and any(d["format"] in ("pdf", "xlsx") for _, d in order):
        t0 = clock()
        problem = worker.warm(min(WARMUP_LIMIT_S, max(0.0, budget - (clock() - started))))
        warmup = {"seconds": round(clock() - t0, 1), "problem": problem}
        print(json.dumps({"docling_warmup": warmup}, ensure_ascii=False), flush=True)
    try:
        touched = _extract_all(p, order, status, results, worker, tables_of, opener, started, budget, doc_limit, clock, today,
                               progress, max_docs=max_docs)
    finally:
        if worker:
            worker.close()
    report = _build(status, results, discovery_s, touched)
    report["totals"]["docling_warmup"] = warmup
    if asama:
        report["asama"] = asama
    kalan = max_docs is not None and len(order) > max_docs and len(results) >= max_docs
    report["devam"] = bool(kalan)
    _write(p, report)
    rows, totals, counts = report["sources"], report["totals"], report["by_item"]
    print("COST_DISCOVERY " + json.dumps({"values": len(results), "totals": totals, "by_item": counts, "by_vintage": report["by_vintage"],
                                           "table_presence": [(t["products"], t["cost_table"]) for t in report["table_presence"]],
                                           "sources": {r["source_id"]: {"access": r["access"], "extraction": r["extraction"],
                                                                        "errors": r["errors"][:2]} for r in rows},
                                           "devam": report["devam"], "asama": asama or "tam",
                                           "yeni": len(results)}, ensure_ascii=False))
    return report


# Belge ilerleme kaydı: durum "tamamlandı" (aynı sha256 ise yeniden okunmaz), "yarım" (süre sınırı; kaldığı sayfadan devam),
# "atlandı" (süre bütçesi ya da erişim; sonraki çalışmada önce), "engelli" (robots.txt; baypas edilmez), "hata".
DONE, PART, SKIPPED, BLOCKED, FAILED = "tamamlandı", "yarım", "atlandı", "engelli", "hata"
# Aynı belge baştan sona yeniden okunduğunda artık üretilmeyen eski aday satır silinmez; bu durumla sürümlenir ve
# hiçbir sayıma, özete ve denetim örneklemine girmez (ayrıştırıcı düzeltmesinden önce yazılmış satırlar).
SUPERSEDED = "eski ayrıştırma"
UNFINISHED = (PART, SKIPPED)
CHUNK_PAGES = int(os.environ.get("COST_CHUNK_PAGES", "10"))


def _extract_all(p, order, status, results, worker, tables_of, opener, started, budget, doc_limit, clock, today, progress=None,
                 max_docs=None):
    """Belgeleri sırayla çıkarır; ilerleme kayıtlarını (url → kayıt) günceller ve bu çalışmada değişenleri döndürür."""
    import hashlib
    progress = {} if progress is None else progress
    touched = {}
    yeni = 0

    def mark(spec, doc, state, reason=None, sha=None, pages_done=0, page_range=None, full_read=False):
        prior = progress.get(doc["url"]) or {}
        if prior.get("status") == PART and state in (SKIPPED, BLOCKED):
            return  # yarım kalan belge, erişilemediği için ilerlemesini kaybetmez
        rec = {"url": doc["url"], "source_id": spec["id"], "sha256": sha or prior.get("sha256"), "status": state,
               "reason": reason, "pages_done": pages_done, "page_range": page_range, "format": doc["format"],
               "updated": datetime.now(timezone.utc).isoformat(timespec="minutes")}
        if full_read:
            rec["full_read"] = True  # bu çalışmada baştan sona okundu (devam değil): eski satırları sürümlemek için
        progress[doc["url"]] = touched[doc["url"]] = rec

    for done, (spec, doc) in enumerate(order):
        if done and done % 5 == 0:
            _write(p, _build(status, results, None, touched))  # ara kayıt: iş zaman aşımına uğrarsa kısmi sonuç kalır
        entry = status[spec["id"]]
        prior = progress.get(doc["url"]) or {}
        if clock() - started > budget:
            entry["errors"].append(f"süre bütçesi doldu ({budget} sn): {doc['url'][-80:]} sonraki çalışmada")
            if prior.get("status") != DONE:
                mark(spec, doc, SKIPPED, "süre bütçesi doldu")
            continue
        entry["access"]["attempted"] += 1
        try:
            if not robots_ok(doc["url"], spec["hosts"], opener):
                raise PermissionError("robots.txt izin vermiyor")
            raw = get(doc["url"], spec["hosts"], opener)
            entry["access"]["ok"] += 1
        except Exception as e:
            entry["errors"].append(f"erişim {doc['url'][-80:]}: {type(e).__name__}: {str(e)[:120]}")
            mark(spec, doc, BLOCKED if isinstance(e, PermissionError) else SKIPPED, f"erişim: {type(e).__name__}")
            continue
        sha = hashlib.sha256(raw).hexdigest()
        if prior.get("status") == DONE and prior.get("sha256") == sha:
            # Tamamlanmış ve değişmemiş belge yeniden okunmaz (değerleri arşivde zaten var)
            entry["skipped_unchanged"] = entry.get("skipped_unchanged", 0) + 1
            entry.setdefault("document_times", []).append({"document": doc["url"], "doc_seconds": 0,
                                                            "status": "önceki çalışmada tamamlandı (aynı sha256), yeniden okunmadı"})
            print(json.dumps({"document": doc["url"][-90:], "atlandı": "önceki çalışmada tamamlandı (aynı sha256)"}, ensure_ascii=False), flush=True)
            continue
        if max_docs is not None and yeni >= max_docs:
            break
        yeni += 1
        resume_from = None
        if prior.get("status") == PART and prior.get("sha256") == sha and prior.get("pages_done"):
            resume_from = int(prior["pages_done"]) + 1  # kaldığı sayfadan devam
            entry["resumed"] = entry.get("resumed", 0) + 1
        if spec.get("method") and spec["method"] != "belirtilmedi":
            doc.setdefault("method", spec["method"])  # basın açıklaması adaptörü kaynağın yöntem notunu kullanır
        if spec.get("default_products"):
            doc.setdefault("default_products", spec["default_products"])  # kaynağın tek konusu (ör. USK: çiğ süt)
        chunkable = doc["format"] == "pdf" and (tables_of is None or _takes_page_range(tables_of))
        t0 = clock()
        values, state, reason, pages_done, rng, nxt = [], DONE, None, (resume_from - 1 if resume_from else 0), None, resume_from
        while True:
            d = {**doc, **({"_chunk": CHUNK_PAGES} if chunkable else {}), **({"_from": nxt} if nxt else {})}
            try:
                if worker and doc["format"] in ("pdf", "xlsx"):
                    # belge sınırı (parçalar toplamı) kalan bütçeyi de aşmaz
                    left = min(doc_limit - (clock() - t0), budget - (clock() - started))
                    got = worker.extract(d, raw, tables_of, left)
                else:
                    got = extract(d, raw, tables_of)
            except Prefiltered as e:  # hata değil: ağır Docling çalışmadan ayrıldı
                entry.setdefault("prefiltered", []).append({"document": doc["url"], "result": str(e), **_LAST_META})
                got = []
            except DocTimeout as e:
                entry["errors"].append(f"çıkarım {doc['url'][-80:]}: {e}")
                entry.setdefault("document_times", []).append({"document": doc["url"], "doc_seconds": round(clock() - t0, 1),
                                                                "status": "belge süre sınırı aşıldı"})
                state, reason = PART, str(e)
                break
            except Exception as e:
                entry["errors"].append(f"çıkarım {doc['url'][-80:]}: {type(e).__name__}: {str(e)[:120]}")
                state, reason, got = FAILED, f"{type(e).__name__}: {str(e)[:80]}", []
            values += got
            chunk, whole = _LAST_META.get("chunk"), _LAST_META.get("page_range")
            rng = whole or rng
            if chunk:
                pages_done = chunk[1]
            if state == DONE and chunkable and chunk and whole and chunk[1] < whole[1]:
                nxt = chunk[1] + 1
                if clock() - started > budget or (doc_limit and clock() - t0 >= doc_limit):
                    state, reason = PART, "süre doldu; kalan sayfalar sonraki çalışmada"
                    entry["errors"].append(f"çıkarım {doc['url'][-80:]}: sayfa {pages_done}/{whole[1]} okundu, {reason}")
                    break
                continue
            break
        mark(spec, doc, state, reason, sha, pages_done, rng, full_read=state == DONE and not resume_from)
        if state == PART:
            _emit(results, values, spec, doc, today)  # biten parçaların değerleri kaybolmaz
            continue
        doc_seconds = round(clock() - t0, 1)
        entry.setdefault("document_times", []).append({"document": doc["url"], "doc_seconds": doc_seconds,
                                                        **{k: _LAST_META[k] for k in ("pages", "page_range") if k in _LAST_META}})
        if not values and doc["format"] in ("pdf", "xlsx"):  # tanı: değer çıkmayan belgenin tablo başlıkları loga
            print(json.dumps({"diagnose": doc["url"][-80:], "tables": len(_LAST_TABLES), "head": _LAST_TABLES[:6]},
                             ensure_ascii=False), flush=True)
        if spec.get("series") == "index":
            # Girdi fiyat endeksi: yalnız endeks serisi (TL tutarı değil); maliyet sayılmaz, güncelleme çarpanıdır
            values = [{**v, "item": INDEX_ITEM, "unit": "endeks"} for v in values if "TL" not in str(v.get("unit")) and "₺" not in str(v.get("unit"))]
        if spec.get("record_table_presence") and not resume_from:  # devam edilen belgede önceki sayfalar görülmediği için iddia edilmez
            # Ürün bazında maliyet tablosu var mı: "maliyet tablosu yok" geçerli sonuçtur, hata sayılmaz, değer uydurulmaz
            costs = [v for v in values if v.get("item") not in NOT_COST]
            entry.setdefault("table_presence", []).append({
                "document": doc["url"], "products": product_of(doc["url"], doc.get("text")) or ["belirlenmedi"],
                "cost_table": "var" if costs else "maliyet tablosu yok", "cost_values": len(costs)})
        entry["extraction"]["read"] += 1
        entry["extraction"]["with_values"] += 1 if values else 0
        entry["extraction"]["values"] += len(values)
        print(json.dumps({"document": doc["url"][-90:], "values": len(values), "doc_seconds": doc_seconds,
                          "pages": _LAST_META.get("pages"), "elapsed_s": round(clock() - started)}, ensure_ascii=False), flush=True)
        _emit(results, values, spec, doc, today)
    return touched


# Önbellek kırıcı sorgu parametreleri: aynı belge her yayında yeni bir sayı alır (USDA ERS "…/corn.csv?v=22759").
# Kaynak kimliğine girerse aynı satırlar her çalışmada yeni kaynakla yeniden eklenir (mükerrer). Yalnız bu alanlarda.
VOLATILE_QUERY = {"ers.usda.gov": ("v",)}


def canonical_source(url):
    """Kaynak kimliği: önbellek kırıcı parametresi atılmış adres (başka hiçbir parametre ve alan adı değişmez)."""
    parts = urllib.parse.urlsplit(str(url or ""))
    host = (parts.hostname or "").lower()
    drop = next((keys for dom, keys in VOLATILE_QUERY.items() if host == dom or host.endswith("." + dom)), ())
    if not drop or not parts.query:
        return url
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if k not in drop]
    return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))


def _dedup_key(source, product, label, period, unit):
    """Mükerrer eşleme anahtarı: kanonik kaynak; etiket ve birim harf/boşluk farkından bağımsız (değer ve kalem dahil değil)."""
    def norm(x):
        return " ".join(low(str(x or "")).split())
    return (canonical_source(source), product, norm(label), str(period or ""), norm(unit).replace(" ", ""))


def _emit(results, values, spec, doc, today):
    for v in values:
        kind, year = vintage(v.get("period"), today)
        row = {"source": doc["url"], "institution": spec["institution"], "source_id": spec["id"], "status": "aday",
               "region": v.get("region") or spec["region"], "method": v.get("method") or spec.get("method", "belirtilmedi"),
               "vintage": kind, "data_year": year, "article": doc.get("article"),
               **{k: v[k] for k in v if k not in ("region", "method")}}
        row["source"] = canonical_source(row["source"])
        results.append(row)


def _write(p, report):
    tmp = p / "cost-discovery.json.tmp"
    tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    tmp.replace(p / "cost-discovery.json")


def _build(status, results, discovery_s=None, progress=None):
    counts = {}
    for r in results:
        counts[r["item"]] = counts.get(r["item"], 0) + 1
    rows = list(status.values())
    totals = {"access_ok": sum(r["access"]["ok"] for r in rows), "access_attempted": sum(r["access"]["attempted"] for r in rows),
              "documents_read": sum(r["extraction"]["read"] for r in rows),
              "documents_with_values": sum(r["extraction"]["with_values"] for r in rows)}
    totals["discovery_s"] = discovery_s
    totals["prefiltered"] = sum(len(r.get("prefiltered", [])) for r in rows)
    totals["resumed"] = sum(r.get("resumed", 0) for r in rows)
    totals["skipped_unchanged"] = sum(r.get("skipped_unchanged", 0) for r in rows)
    totals["unfinished"] = sum(1 for r in (progress or {}).values() if r["status"] in UNFINISHED)
    totals["access_rate"] = round(totals["access_ok"] / totals["access_attempted"], 3) if totals["access_attempted"] else None
    totals["extraction_rate"] = round(totals["documents_with_values"] / totals["documents_read"], 3) if totals["documents_read"] else None
    presence = [dict(p, source_id=r["source_id"]) for r in rows for p in r.get("table_presence", [])]
    report = {"retrieved": datetime.now(timezone.utc).isoformat(timespec="minutes"), "sources": rows, "totals": totals,
              "table_presence": presence,
              "by_item": counts, "by_vintage": {k: sum(r["vintage"] == k for r in results) for k in ("güncel", "tarihsel", "belirsiz")},
              "document_progress": sorted((progress or {}).values(), key=lambda r: r["url"]),
              "values": results, "note": "Adaylar; editör onayı olmadan ekonomik hesaba girmez.", "publish_enabled": False}
    return report


# ---------------------------------------------------------------- hazine
DDL = ("CREATE TABLE IF NOT EXISTS cost_observations (source VARCHAR, institution VARCHAR, region VARCHAR, product VARCHAR, "
       "item VARCHAR, label VARCHAR, period VARCHAR, value VARCHAR, unit VARCHAR, record VARCHAR, status VARCHAR, "
       "method VARCHAR, vintage VARCHAR, data_year INTEGER, first_seen VARCHAR, last_seen VARCHAR, "
       "PRIMARY KEY (source, product, label, period, unit))")


COLS = ("source", "institution", "region", "product", "item", "label", "period", "value", "unit", "record", "status", "method",
        "vintage", "data_year", "first_seen", "last_seen")
MIGRATE = (("method", "VARCHAR"), ("vintage", "VARCHAR"), ("data_year", "INTEGER"))


PROGRESS_DDL = ("CREATE TABLE IF NOT EXISTS cost_doc_progress (url VARCHAR PRIMARY KEY, source_id VARCHAR, sha256 VARCHAR, "
                "status VARCHAR, reason VARCHAR, pages_done INTEGER, page_lo INTEGER, page_hi INTEGER, format VARCHAR, updated VARCHAR)")


def load_progress(archive=None):
    """Arşivdeki belge ilerleme kayıtları (url → kayıt). Arşiv verilmediyse COST_ARCHIVE ya da iş akışındaki
    memory-data/archive/research.duckdb denenir; dosya, DuckDB ya da tablo yoksa boş sözlük (her şey ilk kez okunur)."""
    path = archive or os.environ.get("COST_ARCHIVE") or "memory-data/archive/research.duckdb"
    if not Path(path).is_file():
        return {}
    try:
        import duckdb
        from contextlib import closing
        with open_archive_db(str(path), read_only=True) as db:
            if not db.execute("SELECT count(*) FROM information_schema.tables WHERE table_name='cost_doc_progress'").fetchone()[0]:
                return {}
            rows = db.execute("SELECT url, source_id, sha256, status, reason, pages_done, page_lo, page_hi, format, updated "
                              "FROM cost_doc_progress").fetchall()
    except Exception as e:  # noqa: BLE001 — okunamayan arşiv işi durdurmaz: eski davranış (her şey ilk kez)
        print(json.dumps({"ilerleme_kaydı_okunamadı": f"{type(e).__name__}: {str(e)[:100]}"}, ensure_ascii=False), flush=True)
        return {}
    return {r[0]: {"url": r[0], "source_id": r[1], "sha256": r[2], "status": r[3], "reason": r[4], "pages_done": r[5] or 0,
                   "page_range": [r[6], r[7]] if r[6] else None, "format": r[8], "updated": r[9]} for r in rows}


def persist(report, archive):
    import duckdb
    from contextlib import closing
    stamp = report.get("retrieved") or datetime.now(timezone.utc).isoformat(timespec="minutes")
    new = matched = superseded = 0
    produced = {}  # kaynak belge -> bu çalışmada üretilen (ürün, etiket, dönem, birim) anahtarları
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        db.execute(PROGRESS_DDL)
        for col, typ in MIGRATE:
            db.execute(f"ALTER TABLE cost_observations ADD COLUMN IF NOT EXISTS {col} {typ}")
        db.execute("BEGIN")
        try:
            # Mükerrer önleme (yalnız yeni gelen değerler; mevcut satırların kimliği değiştirilmez):
            # gelen değer, kaynak adresi önbellek kırıcı parametresiz, etiket ve birim büyük/küçük harf ve boşluktan
            # bağımsız aynı olan mevcut satırla eşleşir; eşleşen satır güncellenir, yeni satır eklenmez.
            index = {}
            for raw in db.execute("SELECT source, product, label, period, unit FROM cost_observations "
                                  "ORDER BY first_seen NULLS LAST, source, label").fetchall():
                index.setdefault(_dedup_key(*raw), list(raw))
            where = "source=? AND product=? AND label=? AND period=? AND unit=?"
            for r in report.get("values", []):
                r = {**r, "source": canonical_source(r["source"])}
                for product in r["products"]:
                    nk = _dedup_key(r["source"], product, r["label"], r["period"], r["unit"])
                    key = index.get(nk)
                    if key:
                        # Değer ya da kalem türü değiştiyse editör onayı eski hâl içindir: kayıt yeniden aday olur.
                        # Eski ayrıştırma sayılmış satır yeniden üretildiyse yeniden adaydır.
                        db.execute(f"UPDATE cost_observations SET status = CASE WHEN value <> ? OR item <> ? OR status = ? "
                                   f"THEN 'aday' ELSE status END, value=?, item=?, last_seen=? WHERE {where}",
                                   [r["value"], r["item"], SUPERSEDED, r["value"], r["item"], stamp, *key])
                        produced.setdefault(key[0], set()).add(tuple(key[1:]))
                        matched += 1
                    else:
                        db.execute(f"INSERT INTO cost_observations ({', '.join(COLS)}) VALUES ({', '.join('?' * len(COLS))})",
                                   [r["source"], r["institution"], r.get("region"), product, r["item"], r["label"], r["period"],
                                    r["value"], r["unit"], r.get("record"), "aday", r.get("method"), r.get("vintage"),
                                    r.get("data_year"), stamp, stamp])
                        index[nk] = [r["source"], product, r["label"], r["period"], r["unit"]]
                        produced.setdefault(r["source"], set()).add(tuple(index[nk][1:]))
                        new += 1
            # Baştan sona yeniden okunup değer veren belgede artık üretilmeyen eski aday satırlar silinmez, sürümlenir.
            # Yarım/devam edilen ya da değer vermeyen belgeye dokunulmaz; onaylı ve reddedilmiş satırlar değişmez.
            full = {canonical_source(d["url"]) for d in report.get("document_progress", []) if d.get("status") == DONE and d.get("full_read")}
            for src in sorted(full & produced.keys()):
                for key in db.execute("SELECT product, label, period, unit FROM cost_observations "
                                      "WHERE source=? AND coalesce(status, 'aday')='aday'", [src]).fetchall():
                    if tuple(key) not in produced[src]:
                        db.execute("UPDATE cost_observations SET status=? WHERE source=? AND product=? AND label=? "
                                   "AND period=? AND unit=?", [SUPERSEDED, src, *key])
                        superseded += 1
            for r in report.get("document_progress", []):
                rg = r.get("page_range") or [None, None]
                db.execute("DELETE FROM cost_doc_progress WHERE url=?", [r["url"]])
                db.execute("INSERT INTO cost_doc_progress VALUES (?,?,?,?,?,?,?,?,?,?)",
                           [r["url"], r.get("source_id"), r.get("sha256"), r["status"], r.get("reason"), r.get("pages_done") or 0,
                            rg[0], rg[1], r.get("format"), r.get("updated")])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        total = db.execute("SELECT count(*) FROM cost_observations").fetchone()[0]
        docs = db.execute("SELECT count(*) FROM cost_doc_progress").fetchone()[0]
    out = {"new": new, "matched": matched, "superseded": superseded, "total": total, "progress_docs": docs}
    print("COST_PERSIST " + json.dumps(out))
    return out


def summary_for(archive, subjects):
    """Ekonomik motor için: ürünler başına aday maliyet kalemleri (kurum, bölge, dönem, birim). Kanıt değil, aday."""
    if not archive or not Path(archive).exists():
        return []
    import duckdb
    from contextlib import closing
    with open_archive_db(str(archive), read_only=True) as db:
        if "cost_observations" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        cols_now = {r[0] for r in db.execute("DESCRIBE cost_observations").fetchall()}
        method = "method" if "method" in cols_now else "NULL"
        q = (f"SELECT institution, region, product, item, label, period, value, unit, source, {method}, status FROM cost_observations "
             "WHERE product IN (SELECT unnest(?)) AND item NOT IN ('support','parity','input_price_index') "
             "AND coalesce(status, 'aday') NOT IN ('reddedildi', 'eski ayrıştırma') "
             "ORDER BY product, item, period DESC")
        rows = db.execute(q, [list(subjects)]).fetchall()
    cols = ("institution", "region", "product", "item", "label", "period", "value", "unit", "source", "method", "status")
    out = []
    for r in rows:
        d = dict(zip(cols, r))
        d["status"] = d["status"] or "aday"
        d["method"] = d["method"] or "belirtilmedi"
        d["vintage"] = vintage(d["period"])[0]
        out.append(d)
    return out


def attach(output, archive):
    """Öneri kartlarına ekonomik kanıt: aday maliyetler (Türkiye önce), editör onaylı production_cost kayıtları ve aynı
    ürünlerdeki bilimsel yayın künyeleri. Adaylar ekonomik hesaba girmez; yalnızca onaylı kayıtlar 'kaynaklı' sayılır."""
    p = Path(output)
    rec, gaps = p / "recommendations.json", p / "gaps-report.json"
    if not rec.exists() or not gaps.exists():
        return 0
    subjects = {g["id"]: g.get("subjects") or [] for g in json.loads(gaps.read_text()).get("gaps", [])}
    known = []
    if archive and Path(archive).exists():
        from app import knowledge
        known = knowledge.latest(archive, kinds=("production_cost", "research"))
    report = json.loads(rec.read_text())
    n = 0
    for c in report.get("cards", []):
        subj = subjects.get(c["gap_id"]) or []
        if not subj:
            continue
        rows = summary_for(archive, subj)
        audited = [r for r in rows if r["status"] == "onaylı"]  # örneklem denetiminde editörün 'Doğru' dediği maliyet
        cands = [r for r in rows if r["status"] != "onaylı"]
        cands.sort(key=lambda r: (r["vintage"] != "güncel", not str(r["region"]).startswith(("Türkiye",)) and "(il)" not in str(r["region"]),
                                  r["product"], r["item"]))
        approved = [{"subject": e["payload"].get("subject"), "region": e["payload"].get("region"), "period": e["payload"].get("period"),
                     "value": e["payload"].get("value"), "unit": e["payload"].get("unit"), "currency": e["payload"].get("currency"),
                     "sources": e["sources"]} for e in known if e["kind"] == "production_cost" and e["payload"].get("subject") in subj]
        approved += [{"subject": r["product"], "region": r["region"], "period": r["period"], "value": r["value"], "unit": r["unit"],
                      "item": r["item"], "sources": [r["source"]], "approval": "örneklem denetimi (editör)"} for r in audited]
        research = [{"title": e["payload"].get("title"), "doi": e["payload"].get("doi"), "verification": e["payload"].get("verification", "kayıt")}
                    for e in known if e["kind"] == "research" and set(e["payload"].get("subjects") or []) & set(subj)]
        if cands or approved or research:
            current = [x for x in cands if x["vintage"] == "güncel"]
            historical = [x for x in cands if x["vintage"] != "güncel"]
            c["economics_evidence"] = {"approved_costs": approved, "cost_candidates": current[:12], "cost_candidates_total": len(current),
                                       "historical_candidates": historical[:6], "historical_total": len(historical),
                                       "research": research[:5], "research_total": len(research),
                                       "rule": "Senaryo hesabında yalnızca editör onaylı, kaynaklı maliyet kullanılır; adaylar doğrulanmamıştır. "
                                               "Tarihsel değerler güncel maliyet yerine kullanılmaz."}
            n += 1
    rec.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps({"cards_with_economics_evidence": n}, ensure_ascii=False))
    return n


CURRENCY = (("TRY", ("TL", "₺", "lira")), ("USD", ("$", "USD", "dollar")), ("EUR", ("€", "EUR", "euro")))


def currency_of(unit):
    u = str(unit or "")
    return next((c for c, marks in CURRENCY if any(m.lower() in u.lower() for m in marks)), None)


def knowledge_line(v, product):
    """Editörün onaylarsa config/knowledge_entries.json'a yapıştıracağı production_cost satırı. Para birimi birimden
    çıkarılamıyorsa ya da kayıt doğrulamadan geçmiyorsa None (satır üretilmez; sayı uydurulmaz)."""
    from app.knowledge import entry
    cur = currency_of(v.get("unit"))
    if not cur or v.get("item") in NOT_COST:
        return None
    key = re.sub(r"[^a-z0-9]+", "-", low(f"{v.get('source_id', 'kaynak')}-{product}-{v['item']}-{v['period']}")).strip("-")
    payload = {"subject": product, "region": v.get("region"), "period": str(v["period"]), "value": str(v["value"]),
               "unit": v["unit"], "currency": cur, "item": v["item"], "label": str(v.get("label", ""))[:200],
               "method": v.get("method") or "belirtilmedi", "record": str(v.get("record", ""))[:200]}
    try:
        entry("production_cost", key, payload, [v["source"]], origin="editor")
    except (ValueError, TypeError):
        return None
    return json.dumps({"kind": "production_cost", "key": key, "sources": [v["source"]], "payload": payload}, ensure_ascii=False)


def _turkish(v):
    return str(v.get("region") or "") not in ("ABD", "AB") and "usda" not in str(v.get("source_id", "")) and "eu-" not in str(v.get("source_id", ""))


LABEL = "maliyet-adaylari"
TITLE = "Maliyet verisi adayları: editör onayı bekliyor"


def render(report, limit=40):
    lines = ["Kurum raporlarından yapay zekâsız çıkarılan maliyet değerleri. **Adaydır**: onaylanan değer "
             "`config/knowledge_entries.json`'a `production_cost` kaydı olarak (kaynak ve birimle) PR ile eklenir. Yayın yoktur.", ""]
    t = report.get("totals") or {}
    lines += [f"Erişim başarısı: {t.get('access_ok', 0)}/{t.get('access_attempted', 0)} · çıkarım başarısı (değer bulunan belge / okunan): "
              f"{t.get('documents_with_values', 0)}/{t.get('documents_read', 0)} · güncel/tarihsel/belirsiz: "
              f"{'/'.join(str((report.get('by_vintage') or {}).get(k, 0)) for k in ('güncel', 'tarihsel', 'belirsiz'))}", ""]
    if t.get("discovery_s") is not None or t.get("prefiltered"):
        lines += [f"Keşif süresi: {t.get('discovery_s')} sn · ön elemede ayrılan belge (maliyet sözcüğü ya da metin katmanı yok; "
                  f"hata değil): {t.get('prefiltered', 0)}", ""]
    lines += ["| Kurum | Erişim | Okunan / değerli belge | Değer | Hata |", "|---|---|---|---|---|"]
    for s in report["sources"]:
        a, x = s["access"], s["extraction"]
        access = a.get("skipped") or f"{a['ok']}/{a['attempted']}"
        lines.append(f"| {s['institution']} ({s['source_id']}) | {access} | {x['read']} / {x['with_values']} | {x['values']} | "
                     f"{'; '.join(s['errors'])[:200].replace('|', '/') or '—'} |")
    shown_vals = [v for v in report["values"] if v["item"] not in ("support", "parity")]
    # Türkiye güncel → Türkiye tarihsel → yurt dışı güncel. Yurt dışı tarihsel satırlar (USDA ERS binlerce) tabloda yok,
    # yalnız sayısı yazılır; hazinede kalır.
    foreign_old = [v for v in shown_vals if not _turkish(v) and v.get("vintage") != "güncel"]
    shown_vals = [v for v in shown_vals if _turkish(v) or v.get("vintage") == "güncel"]
    vals = sorted(shown_vals, key=lambda v: (not _turkish(v), v.get("vintage") != "güncel"))[:limit]
    if foreign_old:
        lines += ["", f"Yurt dışı tarihsel değer: {len(foreign_old)} (tabloda gösterilmez; hazinede aday olarak durur)."]
    if vals:
        lines += ["", "| Ürün | Kalem | Dönem (tür) | Değer | Birim | Bölge | Yöntem | Kaynaktaki yer |", "|---|---|---|---|---|---|---|---|"]
        for v in vals:
            lines.append(f"| {', '.join(v['products'])} | {v['item']} | {v['period']} ({v.get('vintage', '?')}) | {v['value']} | {v['unit']} | "
                         f"{v.get('region')} | {str(v.get('method', 'belirtilmedi'))[:60].replace('|', '/')} | "
                         f"[{v.get('record', 'kaynak')[:80].replace('|', '/')}]({v['source']}) |")
    presence = report.get("table_presence") or []
    if presence:
        lines += ["", "**Ürün raporlarında maliyet tablosu** (\"maliyet tablosu yok\" geçerli sonuçtur, hata değildir):", "",
                  "| Ürün | Belge | Maliyet tablosu |", "|---|---|---|"]
        for t in presence:
            lines.append(f"| {', '.join(t['products'])} | [{urllib.parse.unquote(t['document'])[-70:].replace('|', '/')}]({t['document']}) | "
                         f"{t['cost_table']} |")
    ready = [v for v in report["values"] if v["item"] not in NOT_COST and _turkish(v) and v.get("vintage") == "güncel"]
    ready += [v for v in report["values"] if v["item"] not in NOT_COST and _turkish(v) and v.get("vintage") != "güncel"]
    shown = 0
    for v in ready:
        if shown >= 15:
            break
        product = v["products"][0]
        line = knowledge_line(v, product)
        if shown == 0:
            lines += ["", "### Onay için hazır satırlar (Türkiye; önce güncel)", "",
                      "Onaylamadan eklemeyin. Kaynağı açıp belgedeki satırı kontrol edin; doğruysa JSON satırını "
                      "`config/knowledge_entries.json` içindeki `entries` listesine PR ile ekleyin.", ""]
        lines += [f"<details><summary>{product} · {v['item']} · {v['period']} · {v['value']} {v['unit']} · {v.get('region')}</summary>", "",
                  f"- Kaynak: {v['source']}", f"- Belgedeki satır: {str(v.get('record', ''))[:200]}",
                  f"- Yöntem: {v.get('method', 'belirtilmedi')}", ""]
        lines += (["```json", line, "```"] if line else ["Para birimi birimden çıkarılamadı ya da kayıt doğrulamadan geçmedi; JSON üretilmedi."])
        lines += ["", "</details>"]
        shown += 1
    return "\n".join(lines) + "\n", bool(vals) or any(s["errors"] for s in report["sources"])


def sync(report, api):
    """Tek issue: aday ya da erişim hatası varsa aç/güncelle, yoksa kapat."""
    body, needed = render(report)
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=20") if "pull_request" not in i]
    current = next((i for i in issues if i["title"] == TITLE), None)
    if needed:
        if current:
            return api.request("PATCH", f"/issues/{current['number']}", {"body": body})["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "c2e0c6", "description": "Maliyet verisi adayları (editör onayı)"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    if current:
        api.request("PATCH", f"/issues/{current['number']}", {"state": "closed", "body": body})
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["persist"]:
        a = argparse.ArgumentParser()
        a.add_argument("cmd")
        a.add_argument("report")
        a.add_argument("--archive", required=True)
        x = a.parse_args(argv)
        return persist(json.loads(Path(x.report).read_text()), x.archive)
    if argv[:1] == ["attach"]:
        a = argparse.ArgumentParser()
        a.add_argument("cmd")
        a.add_argument("output")
        a.add_argument("--archive", required=True)
        x = a.parse_args(argv)
        return attach(x.output, x.archive)
    a = argparse.ArgumentParser(description="Üretim maliyeti keşfi (yayın yok)")
    a.add_argument("output", nargs="?", default="cost-output")
    a.add_argument("--sources", default=str(SOURCES))
    a.add_argument("--apply", action="store_true", help="Aday issue'sunu aç/güncelle (yalnızca main)")
    a.add_argument("--archive", help="Önceki çalışmaların ilerleme kaydını okuyacağı DuckDB (yoksa COST_ARCHIVE / memory-data/archive/research.duckdb)")
    a.add_argument("--asama", choices=["kesif", "belge"], help="kesif: yalnız kuyruk; belge: kayıtlı kuyruktan sınırlı çıkarım")
    a.add_argument("--butce-sn", type=float, help="bu çağrının süre bütçesi (saniye)")
    a.add_argument("--belge-ust", type=int, help="belge aşamasında en çok bu kadar yeni belge")
    x = a.parse_args(argv)
    butce = x.butce_sn if x.butce_sn is not None else (300 if x.asama == "kesif" else (480 if x.asama == "belge" else None))
    report = run(x.output, x.sources, doc_limit=DOC_TIME_LIMIT_S if x.asama != "kesif" else None, archive=x.archive,
                 asama=x.asama, budget=butce, discovery_budget=butce if x.asama == "kesif" else None,
                 max_docs=x.belge_ust if x.asama == "belge" else None)
    if x.apply:
        if os.environ.get("GITHUB_REF") != "refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("schedule", "workflow_dispatch", "push"):
            raise RuntimeError("Issue yazımı yalnızca main çalışmalarında")
        from app.pdf_tables import GitHub
        print(json.dumps({"issue": sync(report, GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]))}))
    return report


if __name__ == "__main__":
    main()
