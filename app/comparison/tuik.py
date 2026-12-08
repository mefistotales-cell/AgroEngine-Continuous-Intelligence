"""TÜİK bitkisel üretim toplayıcısı (salt okur): Türkiye × ürün × yıl için alan, üretim ve verim.

İkinci yayıncı olarak FAOSTAT verim gözlemlerinin çapraz doğrulanmasına girer (app/cross_verify.py). FAO, Türkiye
verisini TÜİK'ten aldığı için iki kaynağın uyuşması **aktarım tutarlılığıdır**, bağımsız ölçüm değildir.

Kurallar:
- Yalnız izinli alan adı (config/cross_verify.json → tuik.hosts; varsayılan data.tuik.gov.tr), yalnız HTTPS.
- robots.txt okunamazsa ya da izin vermezse istek gönderilmez (maliyet keşfinden daha sıkı: "okunamadı = izin yok").
- Her kayıtta kaynak sayfa, tablo yeri (tablo sırası, başlık, satır, sütun), birim ve dönem zorunludur; biri yoksa
  değer ALINMAZ. Sayı uydurulmaz, birim tahmin edilmez.
- Verim tablosu varsa değer doğrudan alınır. Yoksa yalnız aynı belgede "hasat edilen alan" ve "üretim" birlikte
  varsa verim hesaplanır ve yöntemde "hesaplanan" yazılır (ekilen alan kullanılmaz: FAO hasat alanını kullanır).
- Kullanım koşulu ve atıf her kayda yazılır; yalnız sayı + atıf saklanır.

Kullanım: python -m app.comparison.tuik pilot-output   → pilot-output/tuik-observations.json
"""
import json
import re
import sys
import urllib.parse
import urllib.robotparser
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[2] / "config/cross_verify.json"


def config(enabled=None):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))["tuik"]
    if enabled is not None:
        cfg["enabled"] = enabled
    return cfg


# ---------------------------------------------------------------- HTML tabloları
class Tables(HTMLParser):
    """Sayfadaki tablolar: [{"caption": str, "rows": [[hücre metni]]}]; başlık <caption> ya da tablodan önceki metin."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self._row, self._cell, self._caption, self._last_text = [], None, None, None, ""
        self._in_caption = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append({"caption": self._last_text.strip()[-200:], "rows": []})
        elif tag == "caption" and self.tables:
            self._in_caption, self._caption = True, []
        elif tag == "tr" and self.tables:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag == "caption" and self._in_caption:
            self.tables[-1]["caption"] = " ".join("".join(self._caption).split())
            self._in_caption = False
        elif tag in ("td", "th") and self._cell is not None:
            self._row.append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif tag == "tr" and self._row is not None:
            if any(self._row):
                self.tables[-1]["rows"].append(self._row)
            self._row = None
        elif tag == "table":
            self._last_text = ""

    def handle_data(self, data):
        if self._in_caption:
            self._caption.append(data)
        elif self._cell is not None:
            self._cell.append(data)
        elif data.strip():
            self._last_text = (self._last_text + " " + data.strip())[-300:]


def tables_of(html):
    p = Tables()
    p.feed(html)
    return p.tables


# ---------------------------------------------------------------- sayı, birim, ölçü
def number(raw):
    """TÜİK biçimi: binlik nokta, ondalık virgül. Boş, '-', '..' ya da harf içeren hücre değer değildir."""
    s = str(raw or "").strip().replace(" ", "").replace(" ", "")
    if not s or not re.fullmatch(r"\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?", s):
        return None
    return s.replace(".", "").replace(",", ".")


def low(text):
    return str(text or "").replace("İ", "i").replace("I", "ı").lower()


MEASURES = (("yield", ("verim",)), ("harvested_area", ("hasat edilen alan", "hasat alanı")), ("sown_area", ("ekilen alan",)),
            ("production", ("üretim",)))
UNITS = (("kg/da", ("kg/da", "kg/dekar")), ("bin ton", ("bin ton",)), ("ton", ("ton",)), ("bin dekar", ("bin dekar",)),
         ("dekar", ("dekar", " da)", "(da)")), ("hektar", ("hektar", "(ha)")))


def measure_of(text):
    t = low(text)
    return next((m for m, words in MEASURES if any(w in t for w in words)), None)


def unit_of(text):
    t = " " + low(text) + " "
    return next((u for u, words in UNITS if any(w in t for w in words)), None)


def product_of(label, products):
    """Satır etiketi yapılandırmadaki adla TAM eşleşmeli (dipnot işareti hariç): 'Mısır silajı' mısır sayılmaz."""
    t = re.sub(r"\s*(\(\d+\)|\*+|\d+\))\s*$", "", low(label).strip())
    return next((key for name, key in products.items() if t == low(name)), None)


def parse(html, url, cfg, years):
    """Tablolardan (ürün, ölçü, yıl, değer, birim, yer). Ölçü ve birim tablo başlığından ya da sütun başlığından okunur;
    okunamazsa tablo atlanır."""
    out = []
    for ti, table in enumerate(tables_of(html), 1):
        rows = table["rows"]
        if len(rows) < 2:
            continue
        header_i = next((i for i, r in enumerate(rows[:4]) if any(re.fullmatch(r"(19|20)\d\d", c.strip()) for c in r)), None)
        if header_i is None:
            continue
        header = rows[header_i]
        cols = {j: c.strip() for j, c in enumerate(header) if re.fullmatch(r"(19|20)\d\d", c.strip()) and int(c) in years}
        cap = table["caption"] + " " + " ".join(" ".join(r) for r in rows[:header_i])
        measure, unit = measure_of(cap), unit_of(cap)
        if not measure or not unit or not cols:
            continue  # ölçü ya da birim belirsiz: alınmaz
        for ri, row in enumerate(rows[header_i + 1:], header_i + 2):
            if not row:
                continue
            key = product_of(row[0], cfg["products"])
            if not key:
                continue
            for j, year in cols.items():
                if j >= len(row):
                    continue
                v = number(row[j])
                if v is None:
                    continue
                out.append({"product": key, "measure": measure, "year": year, "value": v, "unit": unit, "source": url,
                            "location": f"tablo {ti} ({table['caption'][:80]}), satır {ri} \"{row[0]}\", sütun \"{header[j]}\""})
    return out


def yields(facts):
    """crop_yield gözlemleri: doğrudan verim tablosu; yoksa aynı belgede hasat alanı + üretimden hesaplanan."""
    from decimal import Decimal
    out, direct = [], set()
    for f in facts:
        if f["measure"] == "yield" and f["unit"] == "kg/da":
            direct.add((f["product"], f["year"]))
            out.append({**f, "derived": False})
    scale_t = {"ton": Decimal(1000), "bin ton": Decimal(1000000)}
    scale_a = {"dekar": Decimal(1), "bin dekar": Decimal(1000), "hektar": Decimal(10)}
    prod = {(f["product"], f["year"], f["source"]): f for f in facts if f["measure"] == "production" and f["unit"] in scale_t}
    for f in facts:
        if f["measure"] != "harvested_area" or f["unit"] not in scale_a or (f["product"], f["year"]) in direct:
            continue
        p = prod.get((f["product"], f["year"], f["source"]))
        area = Decimal(f["value"]) * scale_a[f["unit"]]
        if not p or not area:
            continue
        kg = Decimal(p["value"]) * scale_t[p["unit"]]
        out.append({"product": f["product"], "measure": "yield", "year": f["year"], "unit": "kg/da",
                    "value": str((kg / area).quantize(Decimal("0.1"))), "source": f["source"], "derived": True,
                    "location": f"üretim: {p['location']}; hasat alanı: {f['location']}"})
    return out


def observation(y, cfg, accessed):
    method = ("TÜİK bitkisel üretim: verim (kg/da) tablosundan" if not y["derived"]
              else "TÜİK bitkisel üretim: üretim / hasat edilen alan (hesaplanan, kg/da)")
    return {"metric": "crop_yield", "subject": y["product"], "region": "Türkiye", "period": y["year"], "unit": "kg/da",
            "value": y["value"], "method": method, "source": y["source"], "source_record": y["location"],
            "status": "aday", "publisher": "TÜİK",
            "citation": cfg["citation"].format(year=y["year"], url=y["source"], date=accessed),
            "terms": cfg["terms"]}


# ---------------------------------------------------------------- ağ (izinli alan, robots zorunlu)
def _allowed(url, hosts):
    u = urllib.parse.urlsplit(url)
    return u.scheme == "https" and u.hostname in hosts and not u.username and not u.password


def robots_allows(url, hosts, fetch):
    """robots.txt okunamazsa izin YOK sayılır (istek gönderilmez)."""
    u = urllib.parse.urlsplit(url)
    try:
        raw = fetch(f"https://{u.hostname}/robots.txt")
    except Exception:
        return False
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(raw.decode("utf-8", errors="replace").splitlines())
    from app.cost_discovery import AGENT
    return rp.can_fetch(AGENT, url)


def _fetch(hosts, opener=None):
    from app.cost_discovery import get

    def fetch(url):
        if not _allowed(url, hosts):
            raise PermissionError("izinli olmayan adres: " + url)
        return get(url, hosts, opener)
    return fetch


def documents(cfg, fetch):
    """Bülten sayfaları: yapılandırmadaki bilinen bültenler + keşif sayfasındaki desene uyan bağlantılar."""
    from app.cost_discovery import Anchors
    docs = list(cfg.get("known_documents", []))
    if cfg.get("seed"):
        a = Anchors()
        a.feed(fetch(cfg["seed"]).decode("utf-8", errors="replace"))
        pattern = re.compile(cfg["link_pattern"], re.I)
        for href, text in a.links:
            url = urllib.parse.urljoin(cfg["seed"], href or "")
            if _allowed(url, cfg["hosts"]) and (pattern.search(urllib.parse.unquote(url)) or pattern.search(text or "")) and url not in docs:
                docs.append(url)
    return docs[:cfg.get("max_documents", 8)]


def run(output, opener=None, accessed=None, cfg=None):
    cfg = cfg or config()
    accessed = accessed or date.today().isoformat()
    years = set(range(cfg["years"][0], cfg["years"][1] + 1))
    fetch = _fetch(cfg["hosts"], opener)
    report = {"source": "TÜİK", "status": "unavailable", "documents": [], "errors": [], "facts": [], "observations": [],
              "terms": cfg["terms"], "alternatives": cfg.get("alternatives", []), "publish_enabled": False}
    if cfg.get("enabled") is False:
        # Kapalı: istek gönderilmez; çapraz doğrulama izinli resmî alternatiflerle sürer (TEPGE raporları, FAOSTAT)
        report.update(status="kapalı", reason=cfg.get("status"))
        p = Path(output)
        p.mkdir(parents=True, exist_ok=True)
        (p / "tuik-observations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print("TUIK " + json.dumps({"status": "kapalı", "alternatives": report["alternatives"]}, ensure_ascii=False))
        return report
    try:
        if not robots_allows(cfg.get("seed") or cfg["known_documents"][0], cfg["hosts"], fetch):
            raise PermissionError("robots.txt okunamadı ya da izin vermiyor; istek gönderilmedi")
        docs = documents(cfg, fetch)
    except Exception as e:
        report["errors"].append(f"erişim: {type(e).__name__}: {str(e)[:160]}")
        docs = []
    facts = []
    for url in docs:
        try:
            if not robots_allows(url, cfg["hosts"], fetch):
                raise PermissionError("robots.txt izin vermiyor")
            found = parse(fetch(url).decode("utf-8", errors="replace"), url, cfg, years)
            report["documents"].append({"url": url, "values": len(found)})
            facts += found
        except Exception as e:
            report["errors"].append(f"{url[-80:]}: {type(e).__name__}: {str(e)[:120]}")
    report["facts"] = facts
    report["observations"] = [observation(y, cfg, accessed) for y in yields(facts)]
    report["status"] = "ok" if report["observations"] else ("empty" if docs else "unavailable")
    p = Path(output)
    p.mkdir(parents=True, exist_ok=True)
    (p / "tuik-observations.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("TUIK " + json.dumps({"status": report["status"], "documents": len(report["documents"]), "facts": len(facts),
                                "observations": len(report["observations"]), "errors": report["errors"][:3]}, ensure_ascii=False))
    return report


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "pilot-output")
