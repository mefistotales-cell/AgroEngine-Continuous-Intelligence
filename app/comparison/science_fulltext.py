"""Bilimsel tam metin kanıt katmanı: Docling ile yöntem, koşul, sonuç ve sınırlılık çıkarımı (yapay zekâ yok, yayın yok).

Çalışma sırası (her adım bir öncekinin çıktısını kullanır; yeni veritabanı ya da paralel hazine yoktur):
  1. OpenAlex ve Crossref  `science.py` künyeyi (DOI, yazar, geri çekme) ve lisansı doğrular; burada yalnız en son sürümünde
                           `fulltext.processable` olan (CC lisanslı), geri çekilmemiş ve henüz `evidence` alanı olmayan
                           bilim kayıtları seçilir.
  2. Tam metin erişimi     Önce resmî bilimsel veri kanalı: Europe PMC açık erişim alt kümesindeki (CC lisanslı) yayının
                           JATS XML tam metni (REST API; robots.txt ve Crawl-Delay'e uyulur). Yoksa izinli alan adındaki
                           yayıncı PDF'i (HTTPS, robots.txt, boyut sınırı, `%PDF` imzası, SHA-256; `source_files.fetch`).
                           İkisi de yoksa "resmî açık tam metin kanalı yok" diye sürümlenir. Ham PDF/XML yalnız yerel
                           önbellekte ya da bellekte kalır; depoya ve data dalına girmez. Yayıncı reddederse ya da PDF
                           yerine HTML (engel/giriş sayfası) döndürürse erişim engeli olarak kaydedilir; aşılmaz.
  3. Yapı                  JATS: bölüm (`sec`, `sec-type`), özet (`abstract`), tablo (`table-wrap`) etiketlerinden; konum
                           bölüm/tablo kimliğidir. PDF: Docling ile metin, başlık, tablo ve sayfa (`pdf_tables.converter`).
  4. Bilimsel ayrıştırma   Kural tabanlı: bölümler (özet, yöntem, sonuç, tartışma, sonuç, sınırlılık), deney tasarımı,
                           örneklem, kontrol grubu, deney koşulları, istatistik yöntemi, sayısal sonuç cümleleri,
                           sınırlılıklar. Her öğe özgün dilde kısa alıntı + sayfa + bölümdür; çeviri ya da yorum eklenmez.
  5. Kanıt doğrulama       Sonuç cümlesindeki her anlamlı sayı belgenin tablolarında aranır; bulunursa tablo, sayfa, satır
                           ve sütun yazılır ("tabloyla eşleşti"), bulunmazsa "yalnız metinde" kalır. Eşleşme otomatik
                           denetimdir; editör onayı değildir.
  6. Ortak bilgi hazinesi  `science-fulltext.json` → `knowledge` aynı anahtarın yeni sürümü (eski sürüm silinmez).
  7. Araştırma motorları   `bulgular()` hazineden incelenmiş kanıtı konu etiketiyle verir (teknoloji, ekonomi, iklim,
                           hayvancılık katmanlarının okuma noktası).

Bilimsel düzey (V3, B0-B6) yalnız inceleme gerçekten yapıldıysa yükselir:
  B2  özet bölümü tam metinde bulundu ve okundu;
  B3  yöntem bölümü bulundu ve tasarım ile örneklem ya da kontrol grubu alıntıyla çıkarıldı;
  B4  otomatik verilmez: sayısal sonuç tabloyla eşleşti ve istatistik yöntemi bulunduysa `b4_candidate` (editör onaylar);
  B5, B6 bu katmanda üretilmez (bağımsız karşılaştırma ve Türkiye saha kanıtı gerekir).
"""
from app.consistency import open_archive_db
import argparse
import hashlib
import json
import re
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

from app import arastirma_dersleri as ad
from app import robots_gate
from app.knowledge import revision
from app.yanit import kayitlar

AGENT = "AgroEngine research (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
CONFIG = "config/bilim_tam_metin.json"
LEVELS = ["B0", "B1", "B2", "B3", "B4", "B5", "B6"]
METHOD = "Docling + kural tabanlı ayrıştırma (yapay zekâ yok)"
SKIP_LABELS = {"page_header", "page_footer", "picture", "chart", "formula", "marker", "document_index"}
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*(%?)")
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\"'])")
WORDNUM = r"(?:\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty)"
SAMPLE = re.compile(r"\b[nN]\s*=\s*\d+|\b" + WORDNUM + r"\s+(?:independent\s+|biological\s+|field\s+)?(?:replicat\w*|blocks|plots|farms|"
                    r"farmers|households|respondents|animals|cows|heifers|ewes|lambs|goats|broilers|hens|pigs|samples|plants|"
                    r"genotypes|cultivars|varieties|sites|locations|growing seasons|seasons)\b", re.I)
CONTROL = re.compile(r"\b(control (group|treatment|plots?|diet|animals)|untreated (control|plots?)|non[- ]treated|"
                     r"unfertili[sz]ed control|check (plots?|treatment)|(served|used) as (the )?control)\b", re.I)
CONDITION = re.compile(r"\b(conducted (in|at|during|on)|located (in|at)|(19|20)\d{2}\s*[-–/]\s*(19|20)?\d{2}\s+(growing\s+)?seasons?|"
                       r"growing seasons? of|annual (rainfall|precipitation)|mean (annual )?temperature|°C|soil (type|texture|ph)|"
                       r"\bpH\b|altitude|latitude|clay loam|sandy loam|silt loam)", re.I)
STATS = re.compile(r"\b(ANOVA|analysis of variance|Tukey|Duncan|LSD|least significant difference|t-test|chi-square|"
                   r"mixed[- ]effects? model|linear mixed|regression|principal component|SAS|R software|SPSS|"
                   r"p\s*[<≤=]\s*0?\.\d+)(?![\w])", re.I)
EFFECT = re.compile(r"\b(increas\w*|decreas\w*|reduc\w*|improv\w*|higher|lower|greater|enhanc\w*|significant\w*|"
                    r"yield\w*|gain\w*|loss\w*)\b", re.I)
# Başka çalışmalara atıf yapan cümle ([12], [50-53], "Smith et al., 2019") makalenin kendi yöntemi sayılmaz.
CITED = re.compile(r"\[\d+(?:\s*[-–,]\s*\d+)*\]|\bet al\.?,?\s*\(?(19|20)\d{2}|\([^()]*[A-Z][\w-]+[^()]*,\s*(19|20)\d{2}[a-z]?[;)]")
LIMIT = re.compile(r"\b(limitation\w*|limited (by|to)|caution|further (research|studies|investigation)|"
                   r"did not (account|consider|measure|include)|only (one|a single|two) (site|season|year|location)|"
                   r"should be (interpreted|validated)|beyond the scope)\b", re.I)


def config(path=CONFIG):
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    cfg["_designs"] = {k: re.compile(r"\b(" + v + r")\b", re.I) for k, v in cfg["designs"].items()}
    return cfg


RETRY_DAYS = 30


def _days_since(day, today):
    from datetime import date
    try:
        return (date.fromisoformat(today) - date.fromisoformat(str(day))).days
    except ValueError:
        return RETRY_DAYS


# --- 1. Aday seçimi (künye ve lisans science.py'de doğrulanmıştır) -------------------------------------------------

def candidates(archive, cfg, limit=None, today=None):
    """Hazinede en son sürümü işlenebilir (CC lisanslı ya da lisansı belirtilmemiş açık erişim: yalnız bilgi) tam metinli, geri çekilmemiş, DOI'li ve henüz incelenmemiş bilim
    kayıtları → ([(anahtar, yük, kaynaklar)], PDF'i izinli alan adı dışında olanların sayısı). Kanal (Europe PMC ya da PDF)
    çalışma sırasında seçilir."""
    if not archive or not Path(archive).exists():
        return [], 0
    import duckdb
    from contextlib import closing
    with open_archive_db(str(archive), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return [], 0
        rows = db.execute("SELECT key, payload, sources FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded "
                          "DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries WHERE kind = 'research' AND origin = 'science') WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true' "
                          "ORDER BY key").fetchall()
    out, other_host = [], 0
    today = today or time.strftime("%Y-%m-%d", time.gmtime())
    for key, payload, sources in rows:
        p = json.loads(payload) if isinstance(payload, str) else payload
        ft = p.get("fulltext") or {}
        ev = p.get("evidence") or {}
        if ev and not (ev.get("status") == "erişilemedi" and _days_since(ev.get("checked"), today) >= RETRY_DAYS):
            continue  # incelenmiş ya da yakın zamanda erişilemeyen kayıt; engel 30 gün sonra bir kez daha denenir
        if not ft.get("processable") or ft.get("retracted") or not p.get("doi"):
            continue
        if not pdf_allowed(ft.get("pdf_url"), cfg):
            other_host += 1
        out.append((key, p, json.loads(sources) if isinstance(sources, str) else sources))
    # Lisans kuralı (bilim_tam_metin.json → lisans_kurali): CC lisanslılar önce, lisansı belirtilmemiş ("yalnız bilgi") sonra.
    out.sort(key=lambda r: ((r[1].get("fulltext") or {}).get("usage") == "yalniz_bilgi"))
    return (out[:limit] if limit else out), other_host


def pdf_allowed(url, cfg):
    return bool(url) and str(url).startswith("https://") and (urlsplit(url).hostname or "") in cfg["allowed_hosts"]


# --- 2a. Resmî kanal: Europe PMC açık erişim tam metni (JATS XML) -----------------------------------------------------

class Polite:
    """Aynı sunucuya ardışık istekler arasında en az `delay` saniye (robots.txt Crawl-Delay)."""

    def __init__(self, get, delay, sleep=None, clock=time.monotonic):
        self.get, self.delay, self.sleep, self.clock, self.last = get, delay, sleep, clock, None

    def __call__(self, url):
        if self.last is not None:
            wait = self.delay - (self.clock() - self.last)
            if wait > 0:
                (self.sleep or time.sleep)(wait)
        try:
            return self.get(url)
        finally:
            self.last = self.clock()


def epmc_lookup(dois, cfg, get):
    """DOI → Europe PMC kaydı (core). Toplu sorgu; bulunamayan DOI dönüşte yoktur."""
    e, out = cfg["europe_pmc"], {}
    for i in range(0, len(dois), e["batch"]):
        q = " OR ".join(f'DOI:"{d}"' for d in dois[i:i + e["batch"]])
        url = e["base"] + "/search?" + urllib.parse.urlencode({"query": q, "resultType": "core", "format": "json",
                                                               "pageSize": "100"})
        for x in kayitlar(json.loads(get(url)), "resultList", "result"):
            if x.get("doi"):
                out[x["doi"].lower()] = x
    return out


def epmc_open(rec):
    """Europe PMC açık erişim alt kümesinde, CC lisanslı ve PMC tam metni olan kayıt mı?"""
    lic = str((rec or {}).get("license") or "").lower()
    return bool(rec) and rec.get("isOpenAccess") == "Y" and rec.get("inPMC") == "Y" and bool(rec.get("pmcid")) \
        and lic.startswith("cc")


def is_jats(data):
    """JATS makale XML'i mi? (`<?xml`, `<!DOCTYPE article` ya da doğrudan `<article` ile başlar; HTML hata sayfası değil.)"""
    head = (data or b"")[:2048].lstrip().lower()
    return not head.startswith((b"<!doctype html", b"<html")) and b"<article" in head


def jats_fetch(pmcid, cfg, get, tries=2):
    """→ (adres, XML baytı). Sunucu hatası (5xx, zaman aşımı) ya da XML yerine sayfa dönerse bir kez daha denenir
    (istekler arası bekleme `Polite` ile); yine olmazsa hata yükselir: geçici sayılır, kayıt sürümlenmez."""
    url = f"{cfg['europe_pmc']['base']}/{pmcid}/fullTextXML"
    for attempt in range(tries):
        try:
            data = get(url)
        except (OSError, urllib.error.HTTPError):
            if attempt + 1 == tries:
                raise
            continue
        if is_jats(data):
            return url, data
        if attempt + 1 == tries:
            raise ValueError("Europe PMC XML yerine sayfa döndürdü")
    raise ValueError("Europe PMC yanıt vermedi")


JATS_SKIP = {"ref-list", "ack", "fn-group", "glossary", "app-group", "app", "associated-data", "notes", "supplementary-material"}
NOT_TEXT = {"table-wrap", "fig", "disp-formula", "table", "supplementary-material"}


def _jtext(el):
    """Öğenin metni (tablo, şekil ve formül içerikleri hariç), boşluklar sadeleştirilmiş."""
    parts = [el.text or ""]

    def walk(e):
        if e.tag not in NOT_TEXT:
            parts.append(e.text or "")
            for c in e:
                walk(c)
        parts.append(e.tail or "")
    for c in el:
        walk(c)
    return " ".join("".join(parts).split())


def _sec_heading(stype, title):
    t = stype.lower()
    if "method" in t or "material" in t:
        return "Methods"
    for key, name in (("result", "Results"), ("discussion", "Discussion"), ("conclusion", "Conclusions"),
                      ("intro", "Introduction")):
        if t.startswith(key):
            return name
    return title


def blocks_from_jats(xml_bytes):
    """JATS XML → (bloklar, tablolar); bloklarla aynı yapı. Konum: sayfa yerine bölüm ya da tablo kimliği (`anchor`).
    Güvenli ayrıştırıcı (defusedxml): dış varlık ve varlık genişletme saldırıları reddedilir."""
    from defusedxml import ElementTree as ET
    root = ET.fromstring(xml_bytes)
    blocks, tables = [], []
    for ab in root.iter("abstract"):
        if ab.get("abstract-type") in ("graphical", "teaser", "toc"):
            continue
        blocks.append({"kind": "heading", "text": "Abstract", "page": None, "anchor": "abstract"})
        for para in ab.iter("p"):
            text = _jtext(para)
            if text:
                blocks.append({"kind": "text", "text": text, "page": None, "anchor": "abstract"})
        break

    def sec(e):
        stype = e.get("sec-type") or ""
        title = " ".join((e.findtext("title") or "").split())
        if stype in JATS_SKIP:
            return
        anchor = e.get("id") or title
        heading = _sec_heading(stype, title)
        if heading:
            blocks.append({"kind": "heading", "text": heading, "page": None, "anchor": anchor})
        for c in e:
            if c.tag == "sec":
                sec(c)
            elif c.tag in ("p", "list"):
                for para in ([c] if c.tag == "p" else c.iter("p")):
                    text = _jtext(para)
                    if text:
                        blocks.append({"kind": "text", "text": text, "page": None, "anchor": anchor})
    body = root.find("body")
    for c in (body if body is not None else []):
        if c.tag == "sec":
            sec(c)
        elif c.tag == "p":
            text = _jtext(c)
            if text:
                blocks.append({"kind": "text", "text": text, "page": None, "anchor": "body"})
    for tw in root.iter("table-wrap"):
        rows = [[" ".join("".join(cell.itertext()).split()) for cell in tr if cell.tag in ("td", "th")] for tr in tw.iter("tr")]
        if rows:
            tables.append({"index": len(tables) + 1, "page": None, "label": " ".join((tw.findtext("label") or "").split()),
                           "anchor": tw.get("id") or "", "rows": rows})
    return blocks, tables


# --- 2b. Yedek kanal: yayıncı PDF'i ----------------------------------------------------------------------------------

def _http_get(url, timeout=60, max_bytes=None):
    from app import tls
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with tls.urlopen(req, timeout=timeout) as r:
        return r.read((max_bytes + 1) if max_bytes else -1)


def download(url, cfg, fetch=None, opener=None, cache_dir=None):
    """→ {"ok", "reason", "data", "sha256", "bytes"}. Engel aşılmaz: robots izin vermezse, PDF yerine sayfa gelirse ya da
    sunucu reddederse neden yazılır ve belge işlenmez."""
    from app import source_files
    fail = lambda reason: {"ok": False, "reason": reason, "data": None, "sha256": "", "bytes": 0}
    if not str(url).startswith("https://"):
        return fail("HTTPS değil")
    if (urlsplit(url).hostname or "") not in cfg["allowed_hosts"]:
        return fail("izinli alan adı değil")
    fetch = fetch or (lambda u: _http_get(u, timeout=30, max_bytes=500_000))
    if not robots_gate.allowed(url, AGENT, fetch):
        return fail("robots.txt izin vermiyor")
    try:
        got = source_files.fetch(url, opener=opener, cache_dir=cache_dir, agent=AGENT, max_bytes=cfg["max_pdf_bytes"], timeout=90)
    except urllib.error.HTTPError as e:
        return fail(f"yayıncı reddetti (HTTP {e.code}); erişim engeli aşılmaz")
    except ValueError as e:
        return fail(str(e))
    except OSError as e:
        return fail(f"erişilemedi ({type(e).__name__})")
    data = got["data"] or b""
    if not data.startswith(b"%PDF"):
        return fail("PDF yerine sayfa döndü (engel/giriş sayfası); erişim engeli aşılmaz")
    return {"ok": True, "reason": "", "data": data, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


# --- 3. Docling yapısı ----------------------------------------------------------------------------------------------

def convert(pdf_bytes, cfg):
    """PDF → Docling belgesi (yerel geçici dosya; iş bitince silinir)."""
    from app.pdf_tables import converter
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "makale.pdf"
        path.write_bytes(pdf_bytes)
        try:
            return converter().convert(str(path), max_num_pages=cfg["max_pages"]).document
        except TypeError:  # sayfa sınırını desteklemeyen sürüm
            return converter().convert(str(path)).document


def _docling_child(pdf_bytes, cfg):
    """Alt süreç: PDF → (bloklar, tablolar, alt sürecin tepe belleği MB)."""
    import resource
    blocks, tables = blocks_from_docling(convert(pdf_bytes, cfg))
    return blocks, tables, round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)


def docling_isolated(pdf_bytes, cfg, timeout_s):
    """Docling'i ayrı süreçte çalıştırır: modeller ve sayfa görüntüleri her belgeden sonra bırakılır (sunucu 4 GB, servis
    sınırı 2 GB). Süre dolarsa alt süreç sonlandırılır ve TimeoutError fırlar. → (bloklar, tablolar, tepe MB)."""
    import multiprocessing
    from app.comparison import science_fulltext as modul  # -m ile çalışınca da işlev adıyla taşınabilir olsun
    pool = multiprocessing.get_context("spawn").Pool(1, maxtasksperchild=1)
    try:
        return pool.apply_async(modul._docling_child, (pdf_bytes, cfg)).get(timeout=max(1, timeout_s))
    except multiprocessing.TimeoutError:
        raise TimeoutError(f"Docling tek belge süre sınırı ({int(timeout_s)} sn)") from None
    finally:
        pool.terminate()
        pool.join()


def blocks_from_docling(doc):
    """Docling belgesi → (bloklar, tablolar). Blok: {"kind": "heading"|"text", "text", "page"}.
    Tablo: {"index", "page", "rows", "caption"} (hücre metni; hazineye yazılmaz, yalnız eşleştirmede kullanılır)."""
    blocks, tables = [], []
    for item, _level in doc.iterate_items():
        label = getattr(getattr(item, "label", None), "value", str(getattr(item, "label", "")))
        prov = getattr(item, "prov", None) or []
        page = prov[0].page_no if prov else None
        if label == "table":
            try:
                df = item.export_to_dataframe(doc=doc)
            except TypeError:
                df = item.export_to_dataframe()
            rows = [[str(c) for c in df.columns]] + [[str(c) for c in r] for r in df.astype(str).values.tolist()]
            try:
                caption = " ".join(str(item.caption_text(doc) or "").split())
            except Exception:  # noqa: BLE001 — eski Docling sürümü ya da başlıksız tablo
                caption = ""
            tables.append({"index": len(tables) + 1, "page": page, "rows": rows, "caption": caption})
            continue
        if label in SKIP_LABELS:
            continue
        text = " ".join(str(getattr(item, "text", "") or "").split())
        if text:
            blocks.append({"kind": "heading" if label in ("section_header", "title") else "text", "text": text, "page": page})
    return blocks, tables


# --- 4. Bilimsel ayrıştırma -----------------------------------------------------------------------------------------

def heading_section(text, cfg):
    """Başlık → standart bölüm adı ya da None (alt başlık: önceki bölüm sürer). '2.1. Materials and Methods' → methods."""
    # Numara ancak ardından nokta ya da boşluk gelirse silinir: "2.1. Methods", "IV Results"; "Introduction"un "I"sı kalır.
    t = re.sub(r"^(?:\d+(?:\.\d+)*|[ivx]+)(?:\.\s*|\s+)", "", text.strip().lower()).strip(" :.")
    for name, words in cfg["sections"].items():
        for w in words:
            if t == w or (t.startswith(w + " ") and len(t) <= len(w) + 25) or (name == "methods" and t.startswith(w) and len(t) < 40):
                return name
    return None


def sectioned(blocks, cfg):
    """Bloklara bölüm adı ekler. Kaynakçadan sonra bilinen yeni bir bölüm gelmedikçe metin `references` sayılır."""
    current, out = "front", []
    for b in blocks:
        if b["kind"] == "heading":
            s = heading_section(b["text"], cfg)
            if s:
                current = s
            out.append({**b, "section": current})
        else:
            out.append({**b, "section": current})
    return out


def sentences(text):
    return [s.strip() for s in SENT.split(text) if len(s.strip()) > 20]


def quote(text, n):
    text = ad.kisisel_temizle(" ".join(text.split()))  # yazar e-postası alıntıya girmez
    return text if len(text) <= n else text[:n - 1].rstrip() + "…"


def where(b):
    """Kaynaktaki yer: PDF'te sayfa, JATS'te bölüm kimliği."""
    out = {"page": b.get("page"), "section": b["section"]}
    if b.get("anchor"):
        out["anchor"] = b["anchor"]
    return out


def _hits(units, pattern, cfg, label=None, own=True):
    """own=True: atıflı cümleler atlanır (başka çalışmanın tasarımı, örneklemi ya da kontrolü bu makaleninki değildir)."""
    out, seen = [], set()
    for s, b in units:
        if own and CITED.search(s):
            continue
        m = pattern.search(s)
        if m and s not in seen:
            seen.add(s)
            item = {"text": quote(s, cfg["quote_chars"]), **where(b)}
            if label:
                item["label"] = label
            out.append(item)
            if len(out) >= cfg["per_category"]:
                break
    return out


def numbers(text):
    """Anlamlı sayılar: ondalıklı, yüzde ya da ≥2 basamaklı; yıl (1900-2100) ve kaynak numarası benzerleri hariç."""
    out = []
    for raw, pct in NUM.findall(text):
        v = raw.replace(",", "")
        if "." not in v and not pct and (len(v) < 2 or (len(v) == 4 and 1900 <= int(v) <= 2100)):
            continue
        out.append(raw + pct)
    return out


def significant(n):
    """Anlamlı basamak sayısı (baştaki sıfırlar, nokta, virgül ve % hariç): 0.6187 → 4, 18.4% → 3, 5% → 1."""
    return len(re.sub(r"[^\d]", "", n.rstrip("%")).lstrip("0"))


def table_matches(nums, tables, most=3):
    """Sayıları tablo hücrelerinde arar (tam belirteç eşleşmesi). → [{"value", "table", "page", "row", "col"}].
    Yalnız en az 3 anlamlı basamaklı sayılar aranır: "5%", "11" gibi kısa değerler tabloda rastlantıyla bulunur, kanıt sayılmaz."""
    found = []
    for n in nums:
        if significant(n) < 3:
            continue
        bare = n.rstrip("%")
        pat = re.compile(r"(?<![\d.])" + re.escape(bare) + r"(?![\d])")
        for t in tables:
            hit = next(((r, c) for r, row in enumerate(t["rows"]) for c, cell in enumerate(row) if pat.search(str(cell))), None)
            if hit:
                loc = {"value": n, "table": t["index"], "page": t["page"], "row": hit[0], "col": hit[1]}
                if t.get("label") or t.get("anchor"):
                    loc.update(label=t.get("label", ""), anchor=t.get("anchor", ""))
                found.append(loc)
                break
        if len(found) >= most:
            break
    return found


def analyse(blocks, tables, cfg):
    """Bölümlenmiş bloklardan kanıt yapısı. Yalnız belgede yazanı alıntılar; bulunmayan alan boş liste kalır."""
    sb = sectioned(blocks, cfg)
    found = sorted({b["section"] for b in sb if b["section"] not in ("front",)})
    body = [b for b in sb if b["kind"] == "text" and b["section"] != "references"]
    units = lambda secs: [(s, b) for b in body if b["section"] in secs for s in sentences(b["text"])]
    methods_units = units({"methods"})
    has_methods = bool(methods_units)
    # Yöntem bölümü yoksa tasarım yine aranır (özet ve giriş dahil) ama B3 verilmez.
    m_src = methods_units or units({"front", "abstract", "introduction", "results", "discussion", "conclusion"})
    design = []
    for label, pat in cfg["_designs"].items():
        design += _hits(m_src, pat, cfg, label)
    design = design[:cfg["per_category"]]
    abstract = [b for b in body if b["section"] == "abstract"]
    res_units = units({"results", "conclusion", "abstract"})
    results = []
    for s, b in res_units:
        nums = numbers(s)
        if not nums or not EFFECT.search(s):
            continue
        tm = table_matches(nums, tables)
        results.append({"text": quote(s, cfg["quote_chars"]), **where(b), "numbers": nums[:6],
                        "table_match": tm, "match": "tabloyla eşleşti" if tm else "yalnız metinde"})
    results.sort(key=lambda r: (not r["table_match"], r["section"] != "results"))
    results = results[:cfg["per_category"] * 2]
    lim = units({"limitations"})
    limitations = ([{"text": quote(s, cfg["quote_chars"]), **where(b)} for s, b in lim]
                   [:cfg["per_category"]] or _hits(units({"discussion", "conclusion"}), LIMIT, cfg, own=False))
    ev = {
        "sections_found": found,
        "abstract": ({"text": quote(abstract[0]["text"], cfg["quote_chars"]), **where(abstract[0])} if abstract else None),
        "methods": {"section_found": has_methods, "design": design, "sample": _hits(m_src, SAMPLE, cfg),
                    "control": _hits(m_src, CONTROL, cfg), "conditions": _hits(m_src, CONDITION, cfg),
                    "statistics": _hits(m_src, STATS, cfg)},
        "results": results,
        "limitations": limitations,
        "tables": len(tables),
    }
    ev["level"], ev["level_reason"], ev["b4_candidate"] = level(ev)
    return ev


def level(ev):
    """İncelemenin vardığı düzey (B2/B3) ve gerekçesi; B4 yalnız aday olarak işaretlenir."""
    m = ev["methods"]
    if m["section_found"] and m["design"] and (m["sample"] or m["control"]):
        lvl, why = "B3", "yöntem bölümü okundu; tasarım ve " + ("örneklem" if m["sample"] else "kontrol grubu") + " alıntıyla çıkarıldı"
    elif ev["abstract"]:
        lvl, why = "B2", "özet okundu" + ("; yöntem bölümü bulunamadı" if not m["section_found"] else
                                          "; yöntemde tasarım ya da örneklem/kontrol açıkça bulunamadı")
    elif m["section_found"]:
        lvl, why = "", "yöntem bölümü bulundu ama tasarım ile örneklem/kontrol açıkça çıkarılamadı; özet ayırt edilemedi; düzey yükseltilmedi"
    else:
        lvl, why = "", "özet ve yöntem bölümü ayırt edilemedi; düzey yükseltilmedi"
    cand = lvl == "B3" and any(r["table_match"] for r in ev["results"]) and bool(m["statistics"])
    return lvl, why, cand


def raise_level(old, new):
    if not new:
        return old or "B0"
    return new if LEVELS.index(new) > LEVELS.index(old if old in LEVELS else "B0") else old


# --- 6. Hazineye yeni sürüm -----------------------------------------------------------------------------------------

JATS_METHOD = "Europe PMC JATS XML + kural tabanlı ayrıştırma (yapay zekâ yok)"
CHANNEL_JATS, CHANNEL_PDF = "Europe PMC açık erişim (JATS XML)", "yayıncı PDF'i (Docling)"
NO_CHANNEL = ("resmî açık tam metin kanalı yok: Europe PMC açık erişim alt kümesinde değil, PDF adresi izinli yayıncılarda değil")


def _pdf_method():
    import importlib.metadata as md
    try:
        return f"Docling {md.version('docling')} + kural tabanlı ayrıştırma (yapay zekâ yok)"
    except md.PackageNotFoundError:
        return METHOD


def run(output, archive, cfg_path=CONFIG, limit=None, cache_dir=None, fetch=None, opener=None, extract=None, pause=2.0,
        today=None, epmc_get=None, budget_s=None, clock=None):
    """Seçilen kayıtları işler ve `science-fulltext.json` yazar (knowledge aynı anahtarın yeni sürümü olarak saklar).

    Kanal sırası: Europe PMC açık erişim JATS XML → izinli yayıncı PDF'i → yok. fetch: robots.txt okuyucu; opener: PDF
    indirici (source_files); epmc_get(url) → bayt: Europe PMC isteği; extract(pdf_bytes, cfg) → (bloklar, tablolar):
    PDF ayrıştırıcı. Hepsi testler içindir; verilmezse gerçek ağ ve Docling kullanılır."""
    cfg = config(cfg_path)
    today = today or time.strftime("%Y-%m-%d", time.gmtime())
    clock = clock or time.monotonic
    started = clock()
    todo, other_host = candidates(archive, cfg, today=today)
    limit = limit or cfg["per_run"]
    chosen = todo[:limit]
    out = {"entries": [], "selected": len(chosen), "waiting": max(0, len(todo) - limit), "pdf_other_host": other_host,
           "channels": {}, "processed": 0, "blocked": 0, "failed": 0, "levels": {}, "b4_candidates": 0,
           "table_matched_results": 0, "epmc_error": "", "errors": [], "butce_doldu": False, "devam": False,
           "publish_enabled": False}

    def _yaz():
        """Her belgeden sonra dosya iner. Kabuk zaman aşımı önceki belgeleri silmesin."""
        Path(output).mkdir(parents=True, exist_ok=True)
        (Path(output) / "science-fulltext.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))

    _yaz()
    robots = fetch or (lambda u: _http_get(u, timeout=30, max_bytes=500_000))
    epmc = Polite(epmc_get or (lambda u: _http_get(u, timeout=150, max_bytes=cfg["max_pdf_bytes"])),
                  cfg["europe_pmc"]["delay_seconds"])
    records = {}
    if chosen:
        try:
            if not robots_gate.allowed(cfg["europe_pmc"]["base"] + "/search", AGENT, robots):
                raise PermissionError("Europe PMC robots.txt izin vermiyor")
            records = epmc_lookup(sorted({p["doi"].lower() for _, p, _ in chosen}), cfg, epmc)
        except Exception as e:  # kanal sorulamadı: PDF'i olmayan kayıt bu çalışmada sürümlenmez (yanlış "kanal yok" yazılmaz)
            records = None
            out["epmc_error"] = f"{type(e).__name__}: {str(e)[:160]}"
    # PDF kanalı Docling'i ayrı süreçte çalıştırır (bellek her belgeden sonra bırakılır; tek belge en çok 300 sn).
    pdf_extract = extract or (lambda data, c: docling_isolated(data, c, c.get("pdf_timeout_s", 300))[:2])
    pdf_seen = 0
    for key, p, sources in chosen:
        if budget_s is not None and clock() - started >= budget_s:
            out["butce_doldu"] = True
            out["devam"] = True
            out["errors"].append(f"süre bütçesi doldu ({budget_s} sn); kalan belge sonraki çalışmada")
            break
        ft = p["fulltext"]
        rec = (records or {}).get(p["doi"].lower())
        base = {"pdf_url": ft.get("pdf_url", ""), "license": ft.get("license", ""), "reuse": ft.get("reuse", ""),
                "checked": today, "quotes": "özgün dilde, değiştirilmeden; çeviri ve yorum ayrı tutulur"}
        got, channel, extra = None, None, {}
        if epmc_open(rec):
            try:
                url, data = jats_fetch(rec["pmcid"], cfg, epmc)
                got = {"data": data, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
                channel, parse = CHANNEL_JATS, (lambda data, c: blocks_from_jats(data))
                extra = {"pmcid": rec["pmcid"], "source_url": url, "channel_license": rec.get("license", ""),
                         "method": JATS_METHOD}
            except Exception as e:  # geçici: PDF kanalı varsa denenir, yoksa sonraki çalışmaya kalır
                out["errors"].append(f"{p['doi']}: Europe PMC tam metni alınamadı ({type(e).__name__})")
        if got is None and pdf_allowed(ft.get("pdf_url"), cfg):
            if pdf_seen and pause:
                time.sleep(pause)
            pdf_seen += 1
            dl = download(ft["pdf_url"], cfg, fetch=robots, opener=opener, cache_dir=cache_dir)
            if dl["ok"]:
                got, channel, parse = dl, CHANNEL_PDF, pdf_extract
                extra = {"source_url": ft["pdf_url"], "method": _pdf_method() if extract is None else METHOD}
            elif epmc_open(rec):
                continue  # resmî kanal var ama bu çalışmada geçici hata verdi: PDF engeli kaydı kilitlemez, yeniden denenir
            else:
                out["blocked"] += 1
                out["errors"].append(f"{p['doi']}: {dl['reason']}")
                evidence = {**base, "status": "erişilemedi", "reason": dl["reason"], "channel": CHANNEL_PDF}
                out["entries"].append(_entry(key, p, sources, evidence, p.get("science_level", "B0")))
                continue
        if got is None:
            if records is None or epmc_open(rec):
                continue  # kanal sorulamadı ya da Europe PMC geçici hata: sürümlenmez
            out["blocked"] += 1
            evidence = {**base, "status": "erişilemedi", "reason": NO_CHANNEL, "channel": ""}
            out["entries"].append(_entry(key, p, sources, evidence, p.get("science_level", "B0")))
            continue
        try:
            blocks, tables = parse(got["data"], cfg)
            ev = analyse(blocks, tables, cfg)
        except Exception as e:  # tek bozuk belge ötekileri durdurmaz; kayıt sürümlenmez, sonraki çalışmada yeniden denenir
            out["failed"] += 1
            out["errors"].append(f"{p['doi']}: ayrıştırılamadı ({type(e).__name__}: {str(e)[:120]})")
            continue
        out["processed"] += 1
        out["channels"][channel] = out["channels"].get(channel, 0) + 1
        pages = max([b["page"] or 0 for b in blocks] + [t["page"] or 0 for t in tables] + [0]) or None
        evidence = {**base, **extra, "status": "incelendi", "channel": channel, "sha256": got["sha256"], "bytes": got["bytes"],
                    "pages": pages, **ev}
        lvl = raise_level(p.get("science_level", "B0"), ev["level"])
        out["levels"][ev["level"] or "yükselmedi"] = out["levels"].get(ev["level"] or "yükselmedi", 0) + 1
        out["b4_candidates"] += ev["b4_candidate"]
        out["table_matched_results"] += sum(bool(r["table_match"]) for r in ev["results"])
        out["entries"].append(_entry(key, p, sources, evidence, lvl))
        _yaz()
    if out["waiting"] or out["butce_doldu"] or (out["selected"] > out["processed"] + out["blocked"] + out["failed"]):
        if out["selected"] or out["waiting"]:
            out["devam"] = True
    if not chosen:
        out["devam"] = False
    _yaz()
    print("SCIENCE_EVIDENCE " + json.dumps({k: v for k, v in out.items() if k != "entries"}, ensure_ascii=False))
    return out


def _entry(key, p, sources, evidence, lvl):
    return {"kind": "research", "key": key, "sources": sources, "origin": "science",
            "payload": {**p, "evidence": evidence, "science_level": lvl, "revision": revision(p)}}


# --- 7. Araştırma motorlarının okuma noktası ------------------------------------------------------------------------

def bulgular(archive, subject=None, min_level="B2"):
    """Hazinede incelenmiş bilimsel kanıt (en son sürüm). subject: konu etiketi (ör. 'soy', 'wheat'); verilmezse tümü.
    Döner: [{"key","title","doi","year","subjects","science_level","b4_candidate","design","sample","control",
    "results","limitations","license","sources"}]. Tabloyla eşleşen sonuçlar önce gelir. Yorum eklenmez."""
    if not archive or not Path(archive).exists():
        return []
    import duckdb
    from contextlib import closing
    with open_archive_db(str(archive), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        rows = db.execute("SELECT key, payload, sources FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded "
                          "DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries WHERE kind = 'research' AND origin = 'science') WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true' "
                          "ORDER BY key").fetchall()
    floor = LEVELS.index(min_level)
    out = []
    for key, payload, sources in rows:
        p = json.loads(payload) if isinstance(payload, str) else payload
        ev = p.get("evidence") or {}
        lvl = p.get("science_level", "B0")
        if ev.get("status") != "incelendi" or LEVELS.index(lvl if lvl in LEVELS else "B0") < floor:
            continue
        if subject and subject not in (p.get("subjects") or []):
            continue
        # Lisansı türev esere kapalı (ND) kayıtta alıntılar saklanmaz: alanlar boş metin olarak yazılmıştır; kayıt yine
        # incelenmiştir (düzey ve gerekçe geçerli), bulgu kaynağında okunur.
        m = ev.get("methods") if isinstance(ev.get("methods"), dict) else {}
        liste = lambda v: v if isinstance(v, list) else []  # noqa: E731
        out.append({"key": key, "title": p.get("title"), "doi": p.get("doi"), "year": p.get("year"),
                    "subjects": p.get("subjects", []), "science_level": lvl, "b4_candidate": ev.get("b4_candidate", False),
                    "design": liste(m.get("design")), "sample": liste(m.get("sample")), "control": liste(m.get("control")),
                    "results": liste(ev.get("results")), "limitations": liste(ev.get("limitations")),
                    "level_reason": ev.get("level_reason", ""), "quotes_withheld": ev.get("alinti_cikarildi"),
                    "source_url": ev.get("source_url") or ev.get("pdf_url") or "",
                    "license": ev.get("license", ""), "sources": json.loads(sources) if isinstance(sources, str) else sources})
    return out


# --- 8. Hazineyi büyütme: kanıt talepleri → Europe PMC açık erişim künyeleri ------------------------------------------

EPMC_LICENSES = ('LICENSE:"cc by" OR LICENSE:"cc0" OR LICENSE:"cc by-sa" OR LICENSE:"cc by-nc" OR LICENSE:"cc by-nc-sa" '
                 'OR LICENSE:"cc by-nd" OR LICENSE:"cc by-nc-nd"')


def epmc_search(query, cfg, get, n, from_year=2016, affiliation=None):
    """Europe PMC açık erişim alt kümesinde (CC lisanslı, PMC tam metinli) başlık/özet araması → en çok n kayıt.
    affiliation: yazar kurumu ülke adları (ör. ["Turkey", "Türkiye"]); verilirse en az biri aranır."""
    aff = (" AND (" + " OR ".join(f'AFF:"{a}"' for a in affiliation) + ")") if affiliation else ""
    q = f'(TITLE_ABS:({query})){aff} AND OPEN_ACCESS:y AND IN_PMC:y AND PUB_YEAR:[{from_year} TO 2100] AND ({EPMC_LICENSES})'
    url = cfg["europe_pmc"]["base"] + "/search?" + urllib.parse.urlencode(
        {"query": q, "resultType": "core", "format": "json", "pageSize": str(max(n * 2, 10))})
    return [r for r in kayitlar(json.loads(get(url)), "resultList", "result") if epmc_open(r) and r.get("doi")][:n]


def seed(requests, cfg_path=CONFIG, get=None, robots=None, per_request=5, today=None, known=()):
    """Kanıt talepleri ([{"gap_id","query","subjects","why"}]) → hazine için 'research' künye kayıtları (B1; bulgu okunmadı).
    Anahtar biçimi künye kayıtlarıyla aynıdır (`doi:<doi>|<gap_id>`); `fulltext.processable` Europe PMC CC lisansından gelir,
    böylece tam metin katmanı (`run`) sonraki çalışmada kaydı JATS kanalından inceler. Hazinede bulunan anahtar (known)
    yeniden yazılmaz. Ücretli ya da kapalı içerik alınmaz; robots.txt ve Crawl-Delay uyulur."""
    cfg = config(cfg_path)
    today = today or time.strftime("%Y-%m-%d", time.gmtime())
    robots = robots or (lambda u: _http_get(u, timeout=30, max_bytes=500_000))
    get = Polite(get or (lambda u: _http_get(u, timeout=150, max_bytes=5_000_000)), cfg["europe_pmc"]["delay_seconds"])
    out = {"entries": [], "requests": len(requests), "found": {}, "errors": [], "publish_enabled": False}
    if not robots_gate.allowed(cfg["europe_pmc"]["base"] + "/search", AGENT, robots):
        out["errors"].append("Europe PMC robots.txt izin vermiyor")
        return out
    known, seen = set(known), set()
    for r in requests:
        try:
            recs = epmc_search(r["query"], cfg, get, per_request, from_year=r.get("from_year", 2016),
                               affiliation=r.get("affiliation"))
        except Exception as e:  # bir talep düşerse öteki talepler sürer; hata raporda görünür
            out["errors"].append(f"{r['gap_id']}: {type(e).__name__}")
            continue
        out["found"][r["gap_id"]] = len(recs)
        for x in recs:
            doi = x["doi"].lower()
            key = f"doi:{doi}|{r['gap_id']}"
            if key in known or key in seen:
                continue
            seen.add(key)
            journal = ((x.get("journalInfo") or {}).get("journal") or {}).get("title")
            payload = {"title": x.get("title"), "subjects": list(r.get("subjects") or ["genel"]),
                       "finding": "künye: bulgu metni okunmadı; tam metin incelemesi bekliyor",
                       "location": "belirtilmedi", "design": "hakemli makale (Europe PMC açık erişim alt kümesi)",
                       "doi": doi, "venue": journal, "year": int(x["pubYear"]) if str(x.get("pubYear", "")).isdigit() else None,
                       "gap_id": r["gap_id"], "authors": [a.strip() for a in str(x.get("authorString") or "").split(",") if a.strip()][:20],
                       "agrovoc": [], "verification": "künye", "science_level": "B1",  # kaynak fulltext.source içinde (K-013)
                       "request": {"query": r["query"], "why": r.get("why", "")},
                       "fulltext": {"is_oa": True, "oa_status": "Europe PMC açık erişim", "license": str(x.get("license") or ""),
                                    "version": "", "pdf_url": "", "landing_url": f"https://europepmc.org/article/PMC/{x['pmcid']}",
                                    "pmcid": x["pmcid"], "language": x.get("language") or "",
                                    "reuse": "işlenebilir; atıfla (CC lisansı, Europe PMC)", "processable": True,
                                    "retracted": False, "source": "Europe PMC", "checked": today},
                       "revision": 1}
            out["entries"].append({"kind": "research", "key": key, "payload": payload,
                                   "sources": [f"https://doi.org/{doi}"], "origin": "science"})
    print("SCIENCE_SEED " + json.dumps({k: v for k, v in out.items() if k != "entries"} | {"entries": len(out["entries"])},
                                       ensure_ascii=False))
    return out


def known_keys(archive):
    if not archive or not Path(archive).exists():
        return set()
    import duckdb
    from contextlib import closing
    with open_archive_db(str(archive), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return set()
        return {k for (k,) in db.execute("SELECT DISTINCT key FROM knowledge_entries WHERE kind = 'research'").fetchall()}


def main(argv=None):
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["seed"]:
        s = argparse.ArgumentParser(description="Kanıt taleplerinden Europe PMC açık erişim künyeleri (science-seed.json)")
        s.add_argument("output")
        s.add_argument("--requests", required=True, help="kanit-talepleri.json")
        s.add_argument("--archive", help="research.duckdb (salt okur): hazinede olan anahtar yeniden yazılmaz")
        s.add_argument("--per-request", type=int, default=5)
        args = s.parse_args(argv[1:])
        res = seed(json.loads(Path(args.requests).read_text(encoding="utf-8"))["requests"], per_request=args.per_request,
                   known=known_keys(args.archive))
        Path(args.output).mkdir(parents=True, exist_ok=True)
        (Path(args.output) / "science-seed.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
        return res
    a = argparse.ArgumentParser(description="Bilimsel tam metin kanıt katmanı (Docling; CC lisanslı açık erişim; yayın yok)")
    a.add_argument("output", nargs="?", default="pilot-output")
    a.add_argument("--archive", required=True, help="research.duckdb (yalnız okunur)")
    a.add_argument("--config", default=CONFIG)
    a.add_argument("--limit", type=int, help="çalışma başına en çok belge (varsayılan: yapılandırmadaki per_run)")
    a.add_argument("--cache", help="ham PDF için yerel önbellek klasörü (depoya girmez)")
    a.add_argument("--butce-sn", type=float, help="bu kadar saniye dolunca kalan belge sonraki çalışmaya kalır")
    args = a.parse_args(argv)
    return run(args.output, args.archive, args.config, args.limit, args.cache, budget_s=args.butce_sn)


if __name__ == "__main__":
    main()
