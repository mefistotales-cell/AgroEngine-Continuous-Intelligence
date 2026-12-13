"""FAO AGRIS izinli kanalı (V7 CLC Aşama 4.1): arama yerine site haritası + kayıt sayfası.

Durum (13 Aralık 2026, ölçüldü):
  - AGRIS araması (`/search/<dil>?query=`) robots.txt'de izinli, ancak sunucu Cloudflare bot doğrulaması döndürüyor
    (HTTP 403, "Just a moment"). Doğrulama AŞILMAZ; bu yüzden arama kanalı çalışmaz.
  - Kayıt sayfaları (`/search/<dil>/providers/<sağlayıcı>/records/<kimlik>`) robots.txt'de izinli
    (`Allow: /search/*/records/`) ve doğrulamasız 200 döner. Sayfada künye (`citation_*` meta), özet, AGROVOC
    anahtar kelimeleri, DOI, dil, tür, sağlayıcı kurum ve "In AGRIS since" tarihi vardır.
  - Site haritaları (`/sitemap.xml`, `/sitemaps/`) izinlidir: 1.727 sağlayıcı, 3.121 harita dosyası; her kayıt
    `lastmod` taşır. Sağlayıcı başına ARTIMLI hasat buradan yapılır (yalnız `lastmod` > son hasat).

robots.txt'nin iki `User-agent: *` grubu RFC 9309'a göre birleştirilir (`robots_gate.Rfc9309`); Python standart robots ayrıştırıcısı
yalnız ilk grubu (`Disallow: /`) okuyup her şeyi yasak sayıyordu.

Kurallar: yalnız https; her istek robots kapısından; alan başına en az ARALIK sn; 429/5xx için en çok 2 yeniden deneme;
bot doğrulaması görülürse dur (aşma yok); yanıt boyutu sınırlı; yayın yok, hazineye yazma yok (aday kayıt üretir).
Lisans: AGRIS meta verisi için kaynak sayfaları CC BY 3.0 IGO / CC BY 4.0 diyor (source_inventory.json notu);
kayıtlar künye ve özet olarak, kaynak adresiyle tutulur. "Acceptable use policy" geçerlidir.

    python -m app.agris_kanali saglayicilar --cikti agris_saglayicilar.json [--sinir 200]
    python -m app.agris_kanali hasat --saglayici 122535 --sonra 2026-01-01 --sinir 50 --cikti agris_kayitlar.jsonl
    python -m app.agris_kanali kayit --url https://agris.fao.org/search/en/providers/122535/records/<kimlik>
"""

V2_KATMAN = "Veri toplama"  # motor envanteri (V2 §12)
import argparse
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from app import robots_gate, tls

KOK = "https://agris.fao.org"
AJAN = "AgroEngineResearch"
ARALIK = 1.0          # sn, alan başına
YENIDEN = 2
SITEMAP_SINIR = 60_000_000
KAYIT_SINIR = 1_500_000
ENGEL = (b"just a moment", b"cf-chl", b"challenge-platform")
KAYIT_YOLU = re.compile(r"^https://agris\.fao\.org/search/[a-z]{2}/providers/(\d+)/records/([0-9a-f]{24})$")


class Engellendi(Exception):
    """Sunucu bot doğrulaması ya da robots reddi: aşılmaz, kayda geçer."""


class Istemci:
    def __init__(self, ag=None, uyku=time.sleep, saat=time.monotonic):
        self.ag, self.uyku, self.saat = ag or self._ag, uyku, saat
        self._son = 0.0
        self.istek = 0

    @staticmethod
    def _ag(url, max_bytes, ilk_bayt=False):
        opener = urllib.request.build_opener(tls.handler())
        req = urllib.request.Request(url, headers={"User-Agent": AJAN, "Accept": "text/html,application/xml;q=0.9,*/*;q=0.5"})
        with opener.open(req, timeout=60) as r:
            if ilk_bayt:
                return r.read(max_bytes)  # akışın başı yeter; bağlantı kapanır, dosyanın tamamı indirilmez
            govde = r.read(max_bytes + 1)
            if len(govde) > max_bytes:
                raise ValueError("yanıt sınırı aşıldı")
            return govde

    def getir(self, url, max_bytes, ilk_bayt=False):
        if not url.startswith(KOK + "/"):
            raise ValueError("yalnız https://agris.fao.org")
        from app.source_intake import fetch_robots
        if not robots_gate.rules_for(url, fetch_robots).can_fetch(AJAN, url):
            raise Engellendi("robots.txt izin vermiyor: " + url)
        for deneme in range(YENIDEN + 1):
            bekle = ARALIK - (self.saat() - self._son)
            if bekle > 0:
                self.uyku(bekle)
            self._son = self.saat()
            self.istek += 1
            try:
                govde = self.ag(url, max_bytes, ilk_bayt)
            except urllib.error.HTTPError as e:
                if e.code == 403:
                    raise Engellendi(f"HTTP 403 (bot doğrulaması olası): {url}") from e
                if (e.code == 429 or e.code >= 500) and deneme < YENIDEN:
                    self.uyku(5 * (deneme + 1))
                    continue
                raise
            if any(m in govde[:4096].lower() for m in ENGEL):
                raise Engellendi("bot doğrulama sayfası: " + url)
            return govde
        raise RuntimeError("ulaşılamadı: " + url)


def site_haritalari(ist):
    """{sağlayıcı kimliği: [harita adresi, ...]} (site haritası dizininden)."""
    govde = ist.getir(KOK + "/sitemap.xml", SITEMAP_SINIR).decode("utf-8", "replace")
    out = {}
    for loc in re.findall(r"<loc>([^<]+)</loc>", govde):
        m = re.search(r"agris_sitemap_(\d+)_(\d+)\.xml$", loc)
        if m:
            out.setdefault(m.group(1), []).append(loc)
    for v in out.values():
        v.sort(key=lambda u: int(re.search(r"_(\d+)\.xml$", u).group(1)))
    return out


def harita_kayitlari(govde):
    """[(kayıt adresi, lastmod)] (bozuk/eksik son öğe atılır)."""
    metin = govde.decode("utf-8", "replace") if isinstance(govde, bytes) else govde
    return [(m.group(1), m.group(2)) for m in re.finditer(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod></url>", metin)]


def _meta(sayfa, ad):
    return [html.unescape(x) for x in re.findall(r'<meta name="%s" content="([^"]*)"' % re.escape(ad), sayfa)]


def _metin(sayfa):
    b = re.sub(r"<script.*?</script>|<style.*?</style>", "", sayfa, flags=re.S)
    return [x.strip() for x in html.unescape(re.sub(r"<[^>]+>", "\n", b)).splitlines() if x.strip()]


def _sonraki(satirlar, baslik, kac=1):
    try:
        i = satirlar.index(baslik)
    except ValueError:
        return None
    return satirlar[i + 1:i + 1 + kac] if kac > 1 else (satirlar[i + 1] if i + 1 < len(satirlar) else None)


def kayit_ayristir(url, govde):
    """Kayıt sayfasından künye. Sayfada olmayan alan boş kalır (uydurma yok)."""
    sayfa = govde.decode("utf-8", "replace") if isinstance(govde, bytes) else govde
    s = _metin(sayfa)
    baslik = (_meta(sayfa, "citation_title") or [None])[0]
    ozet = None
    if baslik and "Advanced Search" in s:
        # Başlık, yıl, yazarlar satırlarından sonraki ilk uzun paragraf özettir ("Show more [+]" öncesi).
        i = s.index("Advanced Search")
        for x in s[i + 1:i + 8]:
            if len(x) > 200 and x != baslik:
                ozet = x
                break
    anahtar = []
    if "AGROVOC Keywords" in s:
        i = s.index("AGROVOC Keywords") + 1
        while i < len(s) and s[i] not in ("Bibliographic information", "Other Subjects", "Language"):
            anahtar.append(s[i])
            i += 1
    doi = re.search(r"https?://(?:dx\.)?doi\.org/(10\.[^\s\"<]+)", sayfa)
    saglayici = None
    if "This bibliographic record has been provided by" in s:
        saglayici = _sonraki(s, "This bibliographic record has been provided by")
    m = KAYIT_YOLU.match(url)
    return {
        "kaynak": "agris", "url": url, "saglayici_kimligi": m.group(1) if m else None,
        "kayit_kimligi": m.group(2) if m else None, "baslik": baslik,
        "yazarlar": _meta(sayfa, "citation_author"), "yil": (_meta(sayfa, "citation_publication_date") or [None])[0],
        "dergi": (_meta(sayfa, "citation_journal_title") or [None])[0], "issn": (_meta(sayfa, "citation_issn") or [None])[0],
        "doi": doi.group(1).rstrip(".") if doi else None, "ozet": ozet, "agrovoc": anahtar,
        "dil": _sonraki(s, "Language"), "tur": _sonraki(s, "Type"), "agris_tarihi": _sonraki(s, "In AGRIS since:"),
        "saglayici": saglayici, "durum": "aday", "kanit_degil": True,
        "alindi": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def kayit_oku(ist, url):
    if not KAYIT_YOLU.match(url):
        raise ValueError("AGRIS kayıt adresi değil: " + url)
    return kayit_ayristir(url, ist.getir(url, KAYIT_SINIR))


def saglayici_katalogu(ist, haritalar, sinir=None, onceki=None):
    """Her sağlayıcının ilk haritasının BAŞINDAN (ilk ~16 KB) bir kayıt okunur, kurum adı alınır. Önceki katalogda
    olan sağlayıcı yeniden sorulmaz (artımlı)."""
    katalog = dict(onceki or {})
    for i, (pid, liste) in enumerate(sorted(haritalar.items(), key=lambda kv: -len(kv[1]))):
        if sinir is not None and i >= sinir:
            break
        if pid in katalog and katalog[pid].get("ad"):
            katalog[pid]["harita"] = len(liste)
            continue
        try:
            ilk = harita_kayitlari(ist.getir(liste[0], 16_384, ilk_bayt=True))
            if not ilk:
                katalog[pid] = {"ad": None, "harita": len(liste), "hata": "haritada kayıt yok"}
                continue
            k = kayit_oku(ist, ilk[0][0])
            katalog[pid] = {"ad": k["saglayici"], "harita": len(liste), "ornek": ilk[0][0], "dil": k["dil"]}
        except Engellendi as e:
            katalog[pid] = {"ad": None, "harita": len(liste), "hata": str(e)[:120]}
        except Exception as e:  # noqa: BLE001 — tek sağlayıcının hatası kataloğu düşürmez
            katalog[pid] = {"ad": None, "harita": len(liste), "hata": f"{type(e).__name__}: {str(e)[:100]}"}
    return katalog


def hasat(ist, haritalar, saglayici, sonra=None, sinir=50):
    """Sağlayıcının `lastmod` > sonra kayıtları (yeniden eskiye değil, harita sırasıyla); en çok `sinir` kayıt okunur."""
    out, hatalar = [], []
    for harita in haritalar.get(str(saglayici), []):
        for url, lastmod in harita_kayitlari(ist.getir(harita, SITEMAP_SINIR)):
            if sonra and lastmod[:10] <= sonra:
                continue
            if len(out) >= sinir:
                return out, hatalar
            try:
                k = kayit_oku(ist, url)
                k["lastmod"] = lastmod
                out.append(k)
            except Engellendi as e:
                hatalar.append({"url": url, "hata": str(e)[:120]})
                return out, hatalar  # engel görüldü: dur, aşma yok
            except Exception as e:  # noqa: BLE001
                hatalar.append({"url": url, "hata": f"{type(e).__name__}: {str(e)[:100]}"})
    return out, hatalar


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    alt = ap.add_subparsers(dest="komut", required=True)
    a = alt.add_parser("saglayicilar")
    a.add_argument("--cikti", required=True)
    a.add_argument("--sinir", type=int)
    b = alt.add_parser("hasat")
    b.add_argument("--saglayici", required=True)
    b.add_argument("--sonra")
    b.add_argument("--sinir", type=int, default=50)
    b.add_argument("--cikti", required=True)
    c = alt.add_parser("kayit")
    c.add_argument("--url", required=True)
    x = ap.parse_args(argv)
    ist = Istemci()
    if x.komut == "kayit":
        print(json.dumps(kayit_oku(ist, x.url), ensure_ascii=False, indent=1))
        return
    haritalar = site_haritalari(ist)
    if x.komut == "saglayicilar":
        p = Path(x.cikti)
        onceki = json.loads(p.read_text()).get("saglayicilar") if p.exists() else None
        kat = saglayici_katalogu(ist, haritalar, x.sinir, onceki)
        p.write_text(json.dumps({"tarih": datetime.now(timezone.utc).date().isoformat(), "saglayici_sayisi": len(haritalar),
                                 "harita_sayisi": sum(map(len, haritalar.values())), "saglayicilar": kat},
                                ensure_ascii=False, indent=1))
        print(json.dumps({"saglayici": len(haritalar), "katalogda": len(kat), "istek": ist.istek}))
    else:
        kayitlar, hatalar = hasat(ist, haritalar, x.saglayici, x.sonra, x.sinir)
        with open(x.cikti, "w", encoding="utf-8") as f:
            for k in kayitlar:
                f.write(json.dumps(k, ensure_ascii=False) + "\n")
        print(json.dumps({"kayit": len(kayitlar), "hata": hatalar[:5], "istek": ist.istek}, ensure_ascii=False))


if __name__ == "__main__":
    main()
