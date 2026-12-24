"""Bounded multilingual scholarly discovery via Crossref; not a general web crawler."""
import json
import re
from pathlib import Path
from app.discovery_pilot import fetch_json
QUERIES={
"tr":"tarımsal üretim gübre maliyeti sulama verimliliği",
"pt":"pecuária leite eficiência alimentar custos produção",
"es":"agricultura eficiencia riego fertilización producción",
"de":"Landwirtschaft Präzisionslandwirtschaft Düngung Ertrag",
"fr":"agriculture élevage alimentation efficacité production",
"en":"precision agriculture crop yield farm economics",
}
def discover(language,query):
    data=fetch_json("https://api.crossref.org/works",{"query.bibliographic":query,"rows":5,"filter":"from-pub-date:2024-01-01,type:journal-article"})
    rows=[]
    for r in data["message"]["items"]:
        if not r.get("DOI") or not r.get("title"):continue
        actual=r.get("language")
        rows.append({"id":r["DOI"].lower(),"title":r["title"][0],"source":"https://doi.org/"+r["DOI"],"query_language":language,"reported_language":actual,"language_match":actual==language if actual else None,"published":r.get("published",{}).get("date-parts"),"status":"metadata_review_required","publishable":False})
    return rows
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);report={"sources":{},"publish_enabled":False}
    for lang,q in QUERIES.items():
        try:
            rows=discover(lang,q)
            report["sources"]["crossref_"+lang]={"status":"ok","count":len(rows),"confirmed_language_matches":sum(r["language_match"] is True for r in rows),"candidates":rows}
        except Exception as e:report["sources"]["crossref_"+lang]={"status":"failed","count":0,"error":str(e)[:200]}
    (p/"multilingual-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:{a:b for a,b in v.items() if a!="candidates"} for k,v in report["sources"].items()},ensure_ascii=False))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")


# --- V7 CLC Aşama 4: çözüm odaklı çok dilli keşif sağlayıcıları ---------------------------------------------------
# Her istek önce robots_gate'ten geçer; robots ya da sunucu reddi aşılmaz, "erisilemedi" olarak kaydedilir.
# 429/5xx: Retry-After (en çok BEKLE_UST sn) kadar beklenip en çok YENIDEN kez tekrar denenir. Ücretli/anahtarlı servis yok.
import time as _time
import urllib.error as _uerr
import urllib.parse as _up
import urllib.request as _ureq
from app.dis_kaynak_erisim import AYRILAN_USD, openalex_ayrildi, openalex_kalan_yaz, openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import kayitlar, sozluk

AGENT = "AgroEngine research (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
ARALIK = {"api.openalex.org": 0.2, "api.crossref.org": 1.0, "www.ebi.ac.uk": 2.0, "doaj.org": 1.0,
          "api.semanticscholar.org": 3.0}
YENIDEN, BEKLE_UST = 2, 30
# Devre kesici (14 Aralık 2026, benchmark-100 görev 7/82): bir host aynı çalıştırmada KESICI_ESIK kez 429'u yeniden
# denemelere rağmen sürdürürse, KESICI_SN boyunca o hosta istek gönderilmez (kaynak dinlenir; tekrar eden boş istek yok).
KESICI_ESIK, KESICI_SN = 2, 900
# Otomatik aramayı reddeden kaynaklar (ad → neden): yayınlarına izinli dizinlerden (OpenAlex) ulaşılır.
# AGRIS (13 Aralık 2026): robots.txt'nin ikinci `*` grubu /search/*?query=* adresine izin veriyor (RFC 9309 grup
# birleştirme), fakat sunucu aramada bot doğrulaması (Cloudflare "Just a moment", HTTP 403) döndürüyor; tarayıcıyla
# geçilmez. Kayıt sayfaları ve site haritası açık, ama ~31 milyon başlıksız adres konuya göre aranamaz; kayıtlar DOI
# taşıdığından aynı yayınlara OpenAlex/Crossref üzerinden ulaşılır.
ROBOTS_RET = {"SciELO arama": "search.scielo.org: robots.txt yasaklıyor",
              "HAL arama": "api.archives-ouvertes.fr/search: robots.txt yasaklıyor",
              "Zenodo API": "zenodo.org/api: robots.txt yasaklıyor (OAI yalnız toplu hasat)",
              "DergiPark arama": "dergipark.org.tr/search: robots.txt yasaklıyor",
              "AGRIS arama": "agris.fao.org/search: robots izinli, sunucu bot doğrulaması istiyor (HTTP 403)"}


class Erisilemedi(Exception):
    """Kaynak isteği reddetti (robots, 4xx) ya da kota/hata sürdü. `neden` kayda geçer."""

    def __init__(self, neden):
        super().__init__(neden)
        self.neden = neden


# Kabul başlığı: arama API'leri JSON, Europe PMC tam metni XML (yalnız JSON kabulünde HTTP 406), açık kopyalar PDF/HTML
# döndürür. 13 Aralık 2026 ölçümü: PMC6332916 fullTextXML, "application/json" ile 406, bu başlıkla 200 (~25–32 sn).
KABUL = "application/json, application/xml;q=0.9, text/xml;q=0.9, application/pdf;q=0.8, text/html;q=0.7, */*;q=0.5"


# Host başına okuma zaman aşımı (sn). Europe PMC REST ilk bayta 13 Aralık 2026'da 18–45 sn yanıt verdi.
ZAMAN_ASIMI = {"www.ebi.ac.uk": 90}


def _ham_get(url, timeout=None, max_bytes=4_000_000):
    timeout = timeout or ZAMAN_ASIMI.get(_up.urlsplit(url).hostname, 45)
    req = _ureq.Request(openalex_url(url), headers={"User-Agent": AGENT, "Accept": KABUL})
    with _ureq.urlopen(req, timeout=timeout) as r:
        openalex_kalan_yaz(url, getattr(r, "headers", None))
        raw = r.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("yanıt çok büyük")
    return raw


def retry_after_sn(deger, varsayilan):
    """Retry-After: saniye ya da HTTP tarihi (RFC 9110). Okunamazsa varsayılan."""
    s = str(deger or "").strip()
    if s.isdigit():
        return int(s)
    if s:
        from email.utils import parsedate_to_datetime
        from datetime import datetime, timezone
        try:
            return max(0, int((parsedate_to_datetime(s) - datetime.now(timezone.utc)).total_seconds()))
        except (TypeError, ValueError):
            pass
    return varsayilan


class Istemci:
    """Robots kapısı + sunucu başına aralık + 429/5xx için sınırlı yeniden deneme. `get(url)` bayt döndürür."""

    def __init__(self, get=None, robots_get=None, sleep=_time.sleep, clock=_time.monotonic, ayrilan=AYRILAN_USD, sabir=None):
        self.ayrilan = ayrilan  # OpenAlex'te dokunulmayacak günlük hak (USD); araştırma havuzu 0 verir
        self.get, self.robots_get = get or _ham_get, robots_get or (lambda u: _ham_get(u, max_bytes=500_000))
        # Verilirse: kaynak bundan uzun bekletiyorsa (saniye) beklenmez, süresi dolana dek o kaynağa istek gitmez ve çağıran öteki dizine geçer.
        # 24 Aralık 2026: OpenAlex'in otuz saniyelik beklemeleri döngünün süresini yedi, 38 hipotezin hiçbiri sınanamadı.
        self.sabir = sabir
        self.sleep, self.clock, self.son = sleep, clock, {}
        self.hiz_reddi, self.kesik = {}, {}  # host → üst üste kalıcı 429 sayısı; host → kesicinin açılacağı an

    def json(self, url):
        """Cevap bir JSON sözlüğü değilse erişilememiş sayılır: çağıran, öbür kaynağa geçer (23 Aralık 2026 provası)."""
        try:
            veri = json.loads(self.ham(url))
        except ValueError as e:
            raise Erisilemedi("cevap okunamadı: JSON değil ya da yarım") from e
        if not isinstance(veri, dict):
            raise Erisilemedi(f"cevap beklenmeyen biçimde: {type(veri).__name__}")
        return veri

    def ham(self, url):
        """Robots kapısı, aralık ve sınırlı yeniden deneme ile ham bayt. Yalnız https."""
        from app import robots_gate
        parca = _up.urlsplit(url)
        host = parca.hostname
        if parca.scheme != "https" or parca.username or parca.password:
            raise Erisilemedi("yalnız https ve kimliksiz adres")
        kurallar = robots_gate.rules_for(url, self.robots_get)
        if not kurallar.can_fetch(AGENT, url):
            # Ret türü kayda doğru geçer: robots.txt kuralı mı, yoksa robots.txt'ye ulaşılamadığı için temkinli ret mi
            if kurallar.kind == robots_gate.PARSED:
                raise Erisilemedi("robots.txt izin vermiyor")
            raise Erisilemedi(f"robots.txt doğrulanamadı, temkinli ret: {kurallar.reason}")
        if self.kesik.get(host, -1e9) > self.clock():
            raise Erisilemedi(f"HTTP 429: {host} bu çalıştırmada hız sınırında, istek gönderilmedi (devre kesici)")
        if openalex_ayrildi(url, self.ayrilan):
            raise Erisilemedi("OpenAlex: kalan günlük hak araştırma havuzuna ayrıldı, istek gönderilmedi")
        for deneme in range(YENIDEN + 1):
            bekle = ARALIK.get(host, 1.0) - (self.clock() - self.son.get(host, -1e9))
            if bekle > 0:
                self.sleep(bekle)
            try:
                yanit = self.get(url)
                self.hiz_reddi.pop(host, None)
                return yanit
            except _uerr.HTTPError as e:
                if e.code == 429 or e.code >= 500:
                    if deneme == YENIDEN:
                        if e.code == 429:
                            self.hiz_reddi[host] = self.hiz_reddi.get(host, 0) + 1
                            if self.hiz_reddi[host] >= KESICI_ESIK:
                                self.kesik[host] = self.clock() + KESICI_SN
                        raise Erisilemedi(f"HTTP {e.code}: {YENIDEN} yeniden denemeden sonra sürdü") from e
                    ra = (e.headers or {}).get("Retry-After") if hasattr(e, "headers") else None
                    bekle = min(retry_after_sn(ra, 2 ** (deneme + 1)), BEKLE_UST)
                    if self.sabir is not None and bekle > self.sabir:
                        self.kesik[host] = self.clock() + bekle
                        raise Erisilemedi(f"HTTP {e.code}: {host} {bekle} saniye istedi, beklenmeden öteki dizine geçildi") from e
                    self.sleep(bekle)
                    continue
                raise Erisilemedi(f"HTTP {e.code}: kaynak isteği reddetti") from e
            except (_uerr.URLError, TimeoutError, OSError) as e:
                raise Erisilemedi(f"bağlantı: {type(e).__name__}") from e
            finally:
                self.son[host] = self.clock()


def _ozet_openalex(inv):
    """OpenAlex abstract_inverted_index → metin."""
    if not inv:
        return ""
    yer = sorted((p, w) for w, ps in sozluk(inv).items() for p in ps or [])
    return " ".join(w for _, w in yer)


def _kayit(saglayici, doi=None, kimlik=None, baslik="", ozet="", yil=None, dil=None, url=None, acik=None, lisans=None,
           dergi=None, ulkeler=(), acik_kopyalar=()):
    doi = (doi or "").lower().removeprefix("https://doi.org/") or None
    return {"saglayici": saglayici, "kimlik": ("doi:" + doi) if doi else kimlik, "doi": doi, "baslik": (baslik or "").strip(),
            "ozet": (ozet or "").strip(), "yil": yil, "dil": (dil or "").lower()[:2] or None, "url": url or (f"https://doi.org/{doi}" if doi else None),
            "acik_erisim": acik, "lisans": lisans, "dergi": dergi, "ulkeler": sorted(set(u for u in ulkeler if u)),
            "acik_kopyalar": list(acik_kopyalar)}


def openalex_ara(ist, sorgu, n=10, dil=None, yildan=2005):
    f = [f"from_publication_date:{yildan}-01-01", "type:article|review|book-chapter|report", "is_retracted:false"]
    if dil:
        f.append(f"language:{dil}")
    url = "https://api.openalex.org/works?" + _up.urlencode(
        {"search": sorgu, "per-page": n, "filter": ",".join(f),
         "select": "id,doi,title,language,publication_year,open_access,abstract_inverted_index,authorships,"
                   "primary_location,locations,best_oa_location"}, safe=":,|")
    out = []
    for w in kayitlar(ist.json(url), "results"):
        loc = w.get("primary_location") or {}
        oa = w.get("open_access") or {}
        kop = [x.get("landing_page_url") or x.get("pdf_url") for x in kayitlar(w, "locations") if x.get("is_oa")]
        out.append(_kayit("openalex", w.get("doi"), w.get("id"), w.get("title"), _ozet_openalex(w.get("abstract_inverted_index")),
                          w.get("publication_year"), w.get("language"), (loc.get("landing_page_url") or None),
                          oa.get("is_oa"), (w.get("best_oa_location") or {}).get("license"),
                          ((loc.get("source") or {}).get("display_name")),
                          [c for a in kayitlar(w, "authorships") for c in a.get("countries") or []], [k for k in kop if k]))
    return out


def crossref_ara(ist, sorgu, n=10, dil=None, yildan=2005, suzgec=""):
    url = "https://api.crossref.org/works?" + _up.urlencode(
        {"query.bibliographic": sorgu, "rows": n, "filter": f"from-pub-date:{yildan}-01-01{suzgec}",
         "select": "DOI,title,abstract,published,container-title,license"})
    out = []
    for r in kayitlar(ist.json(url), "message", "items"):
        if not r.get("DOI") or not r.get("title"):
            continue
        ozet = re.sub(r"<[^>]+>", " ", r.get("abstract") or "")
        yil = ((r.get("published") or {}).get("date-parts") or [[None]])[0][0]
        lis = next((x.get("URL") for x in kayitlar(r, "license")), None)
        out.append(_kayit("crossref", r["DOI"], None, r["title"][0], ozet, yil, None, None, None, lis,
                          (r.get("container-title") or [None])[0]))
    return out


def europepmc_ara(ist, sorgu, n=10, dil=None, yildan=2005, suzgec=""):
    q = f"({sorgu}) AND PUB_YEAR:[{yildan} TO 2100]{suzgec}"
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + _up.urlencode(
        {"query": q, "resultType": "core", "format": "json", "pageSize": n})
    out = []
    for x in kayitlar(ist.json(url), "resultList", "result"):
        out.append(_kayit("europepmc", x.get("doi"), "pmid:" + str(x.get("pmid") or x.get("id")), x.get("title"),
                          re.sub(r"<[^>]+>", " ", x.get("abstractText") or ""), int(x["pubYear"]) if str(x.get("pubYear", "")).isdigit() else None,
                          (x.get("language") or "")[:2] or None, None, x.get("isOpenAccess") == "Y", x.get("license"),
                          ((x.get("journalInfo") or {}).get("journal") or {}).get("title"),
                          acik_kopyalar=[f"https://europepmc.org/article/PMC/{x['pmcid']}"] if x.get("pmcid") else []))
    return out


def doaj_ara(ist, sorgu, n=10, dil=None, yildan=2005):
    url = "https://doaj.org/api/search/articles/" + _up.quote(sorgu) + "?" + _up.urlencode({"pageSize": n})
    out = []
    for r in kayitlar(ist.json(url), "results"):
        b = r.get("bibjson") or {}
        doi = next((i.get("id") for i in kayitlar(b, "identifier") if (i.get("type") or "").lower() == "doi"), None)
        yil = int(b["year"]) if str(b.get("year", "")).isdigit() else None
        if yil and yil < yildan:
            continue
        link = next((x.get("url") for x in kayitlar(b, "link") if x.get("url")), None)
        out.append(_kayit("doaj", doi, "doaj:" + str(r.get("id")), b.get("title"), b.get("abstract"), yil,
                          ((b.get("journal") or {}).get("language") or [None])[0], link, True, None,
                          (b.get("journal") or {}).get("title"), [(b.get("journal") or {}).get("country")],
                          [link] if link else []))
    return out


def semanticscholar_ara(ist, sorgu, n=10, dil=None, yildan=2005):
    url = "https://api.semanticscholar.org/graph/v1/paper/search?" + _up.urlencode(
        {"query": sorgu, "limit": n, "year": f"{yildan}-", "fields": "title,abstract,year,externalIds,openAccessPdf,url,venue"})
    out = []
    for w in kayitlar(ist.json(url), "data"):
        pdf = (w.get("openAccessPdf") or {}).get("url")
        out.append(_kayit("semanticscholar", (w.get("externalIds") or {}).get("DOI"), "s2:" + str(w.get("paperId")),
                          w.get("title"), w.get("abstract"), w.get("year"), None, w.get("url"), bool(pdf), None,
                          w.get("venue"), acik_kopyalar=[pdf] if pdf else []))
    return out


SAGLAYICILAR = {"openalex": openalex_ara, "europepmc": europepmc_ara, "crossref": crossref_ara, "doaj": doaj_ara,
                "semanticscholar": semanticscholar_ara}


def openalex_doi(ist, dois):
    """DOI listesi → {doi: normalize kayıt} (özet, dil, ülke, açık kopya tamamlamak ve geri çekilmeyi görmek
    için). 50'lik gruplar."""
    out = {}
    dois = [d for d in dict.fromkeys(d.lower() for d in dois if d)]
    for i in range(0, len(dois), 50):
        url = "https://api.openalex.org/works?" + _up.urlencode(
            {"filter": "doi:" + "|".join(dois[i:i + 50]), "per-page": 50,
             "select": "id,doi,title,language,publication_year,open_access,abstract_inverted_index,authorships,"
                       "primary_location,locations,best_oa_location,is_retracted"}, safe=":,|/")
        for w in kayitlar(ist.json(url), "results"):
            loc = w.get("primary_location") or {}
            kop = [x.get("landing_page_url") or x.get("pdf_url") for x in kayitlar(w, "locations") if x.get("is_oa")]
            k = _kayit("openalex", w.get("doi"), w.get("id"), w.get("title"), _ozet_openalex(w.get("abstract_inverted_index")),
                       w.get("publication_year"), w.get("language"), loc.get("landing_page_url"),
                       (w.get("open_access") or {}).get("is_oa"), (w.get("best_oa_location") or {}).get("license"),
                       (loc.get("source") or {}).get("display_name"),
                       [c for a in kayitlar(w, "authorships") for c in a.get("countries") or []], [x for x in kop if x])
            if k["doi"]:
                out[k["doi"]] = {**k, "geri_cekildi": bool(w.get("is_retracted"))}
    return out
