"""Patent veri tabanı kanalları (V7 §14): lisans kapılı okuyucu, yalnız sunucuda.

Bir kanal ancak `config/patent_kanallari.json` içinde `etkin` ve `lisans_dogrulandi` birlikte doğruysa ve anahtar
dosyası sunucuda okunabiliyorsa sorgulanır. Koşul doğrulanana kadar sunucu yalnız kanalın koşul sayfasına erişimi
ölçer (robots izinliyse tek GET; durum kodu ve sayfa başlığı). Anahtar depoya konmaz, ücretli hizmet açılmaz.

Yanıtlar `app.agtech_ip.patent_record` ile §14 kaydına çevrilir: aile ülke tekrarlarını tekilleştirir, ihlal önerisi
üretilmez, yayın yok. Ayrıştırıcılar (`epo_ops`, `lens`) örnek yanıtla doğrulanmadı; ilk gerçek yanıt editör
incelemesinden geçer. Çıktı `<out>/patent-kanallari.json` (küçük; sunucu paketine `son_kesif` ile girer).

Sunucu istemcisi (`sorgula`): yalnız açık kanalda çağrılır. Anahtar yalnız sunucudaki dosyadan okunur; rapora, hataya ya da
günlüğe yazılmaz (hata metninden anahtar ve jeton silinir). API adresinde de robots.txt denetlenir. Kanal başına haftada
bir arama, tek sayfa (`kanal_basina_en_cok`); 429/503 yanıtında Retry-After kaydedilir ve yeniden denenmez. İstek biçimi
(EPO OPS CQL + OAuth istemci kimliği; Lens POST + erişim belirteci) belgelerden yazıldı, gerçek yanıtla doğrulanmadı.
"""
from __future__ import annotations

import argparse
import base64
import os
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import agtech_ip, robots_gate
from app.agtech_records import UNKNOWN

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
AGENT = "AgroEngineResearch"
DOSYA = "patent-kanallari.json"
ARALIK_SAAT = 24 * 7
_TITLE = re.compile(rb"<title[^>]*>(.*?)</title>", re.I | re.S)


def yukle(path=None):
    return json.loads(Path(path or ROOT / "config" / "patent_kanallari.json").read_text(encoding="utf-8"))


def acik_mi(kanal, anahtar_var=None):
    """(açık mı, neden). Üç koşul birlikte: etkin, lisans doğrulandı, anahtar sunucuda; biçim ve adres tanımlı."""
    if not kanal.get("etkin"):
        return False, "kapalı (etkin değil)"
    if not kanal.get("lisans_dogrulandi"):
        return False, "kapalı (kullanım koşulları editörce doğrulanmadı)"
    if not kanal.get("bicim") or not kanal.get("api_adresi"):
        return False, "kapalı (API adresi ya da ayrıştırıcı yok)"
    yol, ortam = kanal.get("anahtar_dosyasi"), kanal.get("anahtar_ortam")
    if not (yol or ortam):
        return True, ""
    if anahtar_var:
        var = anahtar_var(yol)
    else:
        var = bool((ortam and os.environ.get(ortam, "").strip()) or (yol and Path(yol).is_file()))
    if not var:
        return False, "kapalı (anahtar sunucuda yok" + (f": {ortam} ortam değişkeni" if ortam else "") + ")"
    return True, ""


def _ipc4(kod):
    k = re.sub(r"\s+", "", str(kod or "")).upper()
    return k[:4] if re.match(r"^[A-H]\d{2}[A-Z]", k) else None


def _tarih(s):
    s = str(s or "").strip()
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if re.fullmatch(r"\d{8}", s) else (s[:10] if re.match(r"\d{4}-\d{2}-\d{2}", s) else UNKNOWN)


def _liste(v):
    return v if isinstance(v, list) else ([v] if v else [])


def _deger(v):
    return v.get("$") if isinstance(v, dict) else v


def epo_ops_kayitlari(veri):
    """OPS 'published-data/search/biblio' JSON'u → patent_record girdileri."""
    belgeler = _liste(((((veri or {}).get("ops:world-patent-data") or {}).get("ops:biblio-search") or {})
                       .get("ops:search-result") or {}).get("exchange-documents"))
    out = []
    for b in belgeler:
        d = (b or {}).get("exchange-document") or {}
        for doc in _liste(d):
            bib = doc.get("bibliographic-data") or {}
            ulke, no, tur = doc.get("@country"), doc.get("@doc-number"), doc.get("@kind")
            if not (ulke and no):
                continue
            ids = _liste((bib.get("publication-reference") or {}).get("document-id"))
            docdb = next((i for i in ids if i.get("@document-id-type") == "docdb"), ids[0] if ids else {})
            basliklar = _liste(bib.get("invention-title"))
            baslik = next((_deger(t) for t in basliklar if t.get("@lang") == "en"), _deger(basliklar[0]) if basliklar else "")
            ipc = [_ipc4(_deger(c.get("text"))) for c in _liste((bib.get("classifications-ipcr") or {}).get("classification-ipcr"))]
            basv = [((a.get("applicant-name") or {}).get("name") or {}) for a in
                    _liste(((bib.get("parties") or {}).get("applicants") or {}).get("applicant")) if a.get("@data-format") == "epodoc"]
            numara = f"{ulke}{no}{tur or ''}"
            out.append({"publication_number": numara, "patent_family": str(doc.get("@family-id") or ""),
                        "country": ulke, "publication_date": _tarih(_deger(docdb.get("date"))), "title": baslik or "",
                        "ipc": [k for k in ipc if k], "applicants": [_deger(n) for n in basv if _deger(n)],
                        "source": f"https://worldwide.espacenet.com/patent/search?q=pn%3D{numara}"})
    return out


def lens_kayitlari(veri):
    """Lens patent arama JSON'u → patent_record girdileri."""
    out = []
    for r in (veri or {}).get("data") or []:
        bib = r.get("biblio") or {}
        pub = bib.get("publication_reference") or {}
        ulke, no, tur = pub.get("jurisdiction"), pub.get("doc_number"), pub.get("kind")
        aile = ((r.get("families") or {}).get("simple_family") or {}).get("id")
        if not (ulke and no and r.get("lens_id")):
            continue
        basliklar = _liste(bib.get("invention_title"))
        baslik = next((t.get("text") for t in basliklar if t.get("lang") == "en"), basliklar[0].get("text") if basliklar else "")
        ipc = [_ipc4(c.get("symbol")) for c in _liste((bib.get("classifications_ipcr") or {}).get("classifications"))]
        basv = [((a.get("extracted_name") or {}).get("value")) for a in _liste((bib.get("parties") or {}).get("applicants"))]
        durum = {"ACTIVE": "tescil", "PENDING": "başvuru", "EXPIRED": "süresi doldu", "DISCONTINUED": "düştü",
                 "WITHDRAWN": "geri çekildi", "REJECTED": "reddedildi"}.get(str((r.get("legal_status") or {}).get("patent_status") or "").upper(), UNKNOWN)
        out.append({"publication_number": f"{ulke}{no}{tur or ''}", "patent_family": str(aile or r["lens_id"]),
                    "country": ulke, "publication_date": _tarih(r.get("date_published")), "title": baslik or "",
                    "abstract": " ".join(a.get("text", "") for a in _liste(r.get("abstract")))[:2000],
                    "ipc": [k for k in ipc if k], "applicants": [b for b in basv if b], "legal_status": durum,
                    "source": f"https://www.lens.org/lens/patent/{r['lens_id']}"})
    return out


# ---------- EPO açık kanallar (anahtarsız): Linked Open Data (SPARQL) + European Publication Server ----------
EPO_SPARQL = "https://data.epo.org/linked-data/query"
EPO_YAYIN = "https://data.epo.org/publication-server/rest/v1.2/patents"
_P = "http://data.epo.org/linked-data/def/patent/"
TESCIL_TURU = {"B1", "B2", "B3"}  # B: verilmiş patent; A: başvuru yayını


def carsambalar(simdi, gun):
    """EP yayınları çarşamba çıkar: son `gun` gün içindeki çarşambalar (yeniden eskiye)."""
    out, d = [], simdi.date()
    for i in range(gun + 1):
        g = d - timedelta(days=i)
        if g.weekday() == 2:
            out.append(g)
    return out


def epo_lod_sorgusu(gun, siniflar, sinir):
    """Bir yayın günündeki EP yayınlarından, buluş sınıfı (CPC) verilen öneklerden biriyle başlayanlar. Açık veride sınıf
    CPC olarak tutulur; IPC alt sınıfları (A01B, A23K, C05...) CPC'de aynı önekle başlar."""
    suz = " || ".join(f'STRSTARTS(STR(?sinif), "http://data.epo.org/linked-data/def/cpc/{k}")' for k in siniflar)
    return (f"PREFIX p: <{_P}>\nSELECT ?no ?tur ?aile (GROUP_CONCAT(DISTINCT STRAFTER(STR(?sinif), \"/cpc/\"); separator=\" \") AS ?cpc) "
            f"WHERE {{ ?pub p:publicationDate \"{gun:%Y-%m-%d}\"^^<http://www.w3.org/2001/XMLSchema#date> ; "
            f"p:publicationAuthority <http://data.epo.org/linked-data/id/st3/EP> ; p:publicationNumber ?no ; "
            f"p:publicationKind ?tur ; p:application ?app . ?app p:classificationCPCInventive ?sinif . "
            f"OPTIONAL {{ ?app p:familyMemberOf ?aile }} FILTER({suz}) }} GROUP BY ?no ?tur ?aile LIMIT {sinir}")


def _x(metin, etiket, hepsi=False):
    import html
    bul = re.findall(rf"<{etiket}\b[^>]*>(.*?)</{etiket}>", metin, re.S)
    temiz = [html.unescape(" ".join(re.sub(r"<!--.*?-->|<[^>]+>", " ", b, flags=re.S).split())) for b in bul]
    return temiz if hepsi else (temiz[0] if temiz else "")


def epo_belge_ozeti(xml):
    """EP belge XML'i (ep-patent-document) → başlık (İngilizce), özet, ilk istem, IPC, başvuru sahipleri, yayın tarihi.
    Yalnız kısa alıntı tutulur; tam metin saklanmaz."""
    t = xml.decode("utf-8", "replace") if isinstance(xml, bytes) else xml
    diller = _x(t, "B541", True)
    basliklar = _x(t, "B542", True)
    baslik = next((b for dl, b in zip(diller, basliklar) if dl == "en"), basliklar[0] if basliklar else "")
    import html
    # Verilmiş patentte istemler üç dilde: İngilizce istem bloğu önce, yoksa ilk blok.
    bloklar = re.findall(r'<claims\b([^>]*)>(.*?)</claims>', t, re.S)
    blok = next((b for a, b in bloklar if 'lang="en"' in a), bloklar[0][1] if bloklar else "")
    istem = re.search(r"<claim\b[^>]*>(.*?)</claim>", blok, re.S)
    sahipler = [html.unescape(" ".join(re.sub(r"<[^>]+>", " ", m).split()))
                for m in re.findall(r"<B731>.*?<snm>(.*?)</snm>", t, re.S)]
    ipc = [_ipc4(k.split("  ")[0]) for k in _x(t, "classification-ipcr", True)]
    tarih = re.search(r'date-publ="(\d{8})"', t)
    return {"title": baslik, "abstract": _x(t, "abstract")[:1500],
            "ilk_istem": html.unescape(" ".join(re.sub(r"<!--.*?-->|<[^>]+>", " ", istem.group(1), flags=re.S).split()))[:1500]
            if istem else "",
            "applicants": [x for x in sahipler if x], "ipc": [k for k in ipc if k],
            "publication_date": _tarih(tarih.group(1)) if tarih else UNKNOWN}


def cpc_kodu(k):
    """Açık verideki CPC biçimi "A01K5-004" → "A01K 5/004"; tanınmazsa None."""
    m = re.fullmatch(r"([A-H]\d{2}[A-Z])(\d{1,4})-(\d{1,6})", str(k or "").strip())
    return f"{m.group(1)} {m.group(2)}/{m.group(3)}" if m else None


def epo_acik_kayitlari(veri):
    """EPO açık kanal (sorgula'nın topladığı SPARQL + belge özetleri) → patent_record girdileri."""
    out = []
    for r in (veri or {}).get("kayitlar") or []:
        no, tur = r.get("no"), r.get("tur")
        if not (no and tur):
            continue
        out.append({"publication_number": f"EP{no}{tur}", "patent_family": str(r.get("aile") or f"EP{no}"), "country": "EP",
                    "publication_date": r.get("publication_date") or UNKNOWN, "title": r.get("title") or "",
                    "abstract": r.get("abstract") or r.get("ilk_istem") or "", "ipc": r.get("ipc") or [],
                    "cpc": [cpc_kodu(k) for k in r.get("cpc") or [] if cpc_kodu(k)], "applicants": r.get("applicants") or [],
                    "legal_status": "tescil" if tur in TESCIL_TURU else ("başvuru" if tur.startswith("A") else UNKNOWN),
                    "innovation": (r.get("ilk_istem") or UNKNOWN)[:600],
                    "source": f"{EPO_YAYIN}/EP{no}NW{tur}/document.html"})
    return out


def uspto_parametreleri(sorgu, simdi):
    """USPTO ODP patent başvuru araması (GET, basit sorgu sözdizimi): verilme tarihi aralığı ve CPC önekleri.
    Belgelerden yazıldı (data.uspto.gov API Syntax Examples); gerçek yanıtla doğrulanmadı."""
    bas, bit = tarih_araligi(sorgu, simdi)
    siniflar = " OR ".join(f"applicationMetaData.cpcClassificationBag:{k}*" for k in sorgu["ipc_siniflari"])
    return {"q": f"({siniflar}) AND applicationMetaData.grantDate:[{bas:%Y-%m-%d} TO {bit:%Y-%m-%d}]",
            "limit": min(100, sorgu["kanal_basina_en_cok"]), "offset": 0}


def uspto_odp_kayitlari(veri):
    """USPTO ODP 'patentFileWrapperDataBag' JSON'u → patent_record girdileri (verilmiş patentler)."""
    out = []
    for r in (veri or {}).get("patentFileWrapperDataBag") or []:
        m = r.get("applicationMetaData") or {}
        no = str(m.get("patentNumber") or "").strip()
        if not no:
            continue
        cpc = [str(c) for c in _liste(m.get("cpcClassificationBag"))]
        basv = [a.get("applicantNameText") for a in _liste(m.get("applicantBag")) if isinstance(a, dict)]
        out.append({"publication_number": f"US{no}", "patent_family": str(r.get("applicationNumberText") or f"US{no}"),
                    "country": "US", "publication_date": _tarih(m.get("grantDate")), "title": m.get("inventionTitle") or "",
                    "ipc": [k for k in (_ipc4(c) for c in cpc) if k], "applicants": [b for b in basv if b],
                    "legal_status": "tescil",
                    "source": f"https://data.uspto.gov/patent-file-wrapper/search/details/{r.get('applicationNumberText') or no}"})
    return out


AYRISTIRICILAR = {"epo_ops": epo_ops_kayitlari, "lens": lens_kayitlari, "epo_acik": epo_acik_kayitlari,
                  "uspto_odp": uspto_odp_kayitlari}


def kayitlara_cevir(bicim, veri):
    """Ayrıştır ve §14 kaydına çevir; geçersiz kayıt sayılır, atlanır."""
    kayit, gecersiz = [], 0
    for raw in AYRISTIRICILAR[bicim](veri):
        try:
            kayit.append(agtech_ip.patent_record(raw))
        except ValueError:
            gecersiz += 1
    return kayit, gecersiz


def _get(url, accept="text/html"):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read(400_000)


def kosul_olc(url, get=None, robots_fetch=None):
    """Koşul sayfasına robots izinliyse tek istek: durum kodu ve başlık. Lisans kararı editördedir."""
    if not url:
        return {"durum": "adres_yok"}
    get = get or _get
    try:
        kural = robots_gate.rules_for(url, robots_fetch) if robots_fetch is not None else None
        if kural is not None and not kural.can_fetch(AGENT, url):
            # robots.txt'ye ulaşılamaması da izin yok sayılır; neden ayrımı için robots_gate gerekçesi yazılır
            return {"durum": "robots_izin_yok", "adres": url, "neden": str(getattr(kural, "reason", "") or "")[:160] or None}
        kod, govde = get(url)
        m = _TITLE.search(govde or b"")
        return {"durum": "erisildi" if 200 <= kod < 300 else "hata", "kod": kod, "adres": url,
                "baslik": m.group(1).decode("utf-8", "replace").strip()[:200] if m else None}
    except Exception as e:
        return {"durum": "hata", "adres": url, "hata": str(e)[:160]}


# ---------- sunucu istemcisi ----------
class KanalHatasi(Exception):
    """Kanal isteği başarısız; metinde anahtar ya da jeton bulunmaz."""


def kanal_anahtari(kanal):
    """Önce anahtar_ortam ortam değişkeni (ör. LENS_API_TOKEN), yoksa anahtar_dosyasi. Değer yazılmaz."""
    ortam = kanal.get("anahtar_ortam")
    deger = (os.environ.get(ortam) or "").strip() if ortam else ""
    if deger:
        return deger
    if kanal.get("anahtar_dosyasi"):
        return anahtar_oku(kanal["anahtar_dosyasi"])
    raise KanalHatasi("anahtar yok" + (f" ({ortam})" if ortam else ""))


def anahtar_oku(yol):
    """Anahtar dosyası: tek satır. EPO için 'istemci_kimligi:gizli', Lens için erişim belirteci. Boş dosya hatadır."""
    deger = Path(yol).read_text(encoding="utf-8").strip()
    if not deger:
        raise KanalHatasi("anahtar dosyası boş")
    return deger


def _temiz(metin, gizliler):
    metin = str(metin)
    for g in gizliler:
        if g:
            metin = metin.replace(g, "***")
    return metin[:160]


def tarih_araligi(sorgu, simdi):
    bas = (simdi - timedelta(days=sorgu["son_gun"])).date()
    return bas, simdi.date()


def epo_cql(sorgu, simdi):
    """OPS CQL: IPC sınıflarından biri ve yayın tarihi aralığı. 'C05' gibi kısa sınıf önek araması olur."""
    bas, bit = tarih_araligi(sorgu, simdi)
    siniflar = " or ".join(f"ic={k}" for k in sorgu["ipc_siniflari"])
    return f'({siniflar}) and pd within "{bas:%Y%m%d} {bit:%Y%m%d}"'


def lens_govdesi(sorgu, simdi):
    bas, bit = tarih_araligi(sorgu, simdi)
    siniflar = " OR ".join(f"{k}*" for k in sorgu["ipc_siniflari"])
    return {"query": {"bool": {"must": [{"query_string": {"query": f"class_ipcr.symbol:({siniflar})"}},
                                        {"range": {"date_published": {"gte": f"{bas:%Y-%m-%d}", "lte": f"{bit:%Y-%m-%d}"}}}]}},
            "size": sorgu["kanal_basina_en_cok"],
            "include": ["lens_id", "date_published", "biblio", "families", "legal_status", "abstract"]}


def _ac(req, timeout=60):
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, dict(r.headers.items()), r.read(5_000_000)


def sorgula(kanal, sorgu, simdi=None, ac=None, anahtar=None, robots_fetch=None):
    """Açık kanalın tek arama isteği → ham JSON. `ac(Request)` → (kod, başlıklar, gövde); testte sahte verilir."""
    simdi = simdi or datetime.now(timezone.utc)
    ac = ac or _ac
    gizli = anahtar if anahtar is not None else (
        kanal_anahtari(kanal) if (kanal.get("anahtar_dosyasi") or kanal.get("anahtar_ortam")) else "")
    gizliler = [g for g in [gizli] + gizli.split(":", 1) if g]
    api = kanal["api_adresi"].rstrip("/")
    if robots_fetch is not None:
        kural = robots_gate.rules_for(api + "/", robots_fetch)
        if not kural.can_fetch(AGENT, api + "/"):
            raise KanalHatasi("robots.txt API adresine izin vermiyor")
    ust = {"User-Agent": AGENT, "Accept": "application/json"}
    try:
        if kanal["bicim"] == "epo_ops":
            if ":" not in gizli:
                raise KanalHatasi("EPO anahtar dosyası 'istemci_kimligi:gizli' biçiminde olmalı")
            kimlik = base64.b64encode(gizli.encode()).decode()
            kok = api.rsplit("/rest-services", 1)[0]
            _, _, govde = ac(urllib.request.Request(
                f"{kok}/auth/accesstoken", data=b"grant_type=client_credentials", method="POST",
                headers={**ust, "Authorization": f"Basic {kimlik}", "Content-Type": "application/x-www-form-urlencoded"}))
            jeton = json.loads(govde).get("access_token")
            if not jeton:
                raise KanalHatasi("EPO erişim jetonu alınamadı")
            gizliler.append(jeton)
            q = urllib.parse.urlencode({"q": epo_cql(sorgu, simdi), "Range": f"1-{min(100, sorgu['kanal_basina_en_cok'])}"})
            _, _, govde = ac(urllib.request.Request(f"{api}/published-data/search/biblio?{q}",
                                                    headers={**ust, "Authorization": f"Bearer {jeton}"}))
        elif kanal["bicim"] == "epo_acik":
            return epo_acik_topla(sorgu, simdi, ac, ust, robots_fetch)
        elif kanal["bicim"] == "lens":
            _, _, govde = ac(urllib.request.Request(
                api, data=json.dumps(lens_govdesi(sorgu, simdi)).encode(), method="POST",
                headers={**ust, "Authorization": f"Bearer {gizli}", "Content-Type": "application/json"}))
        elif kanal["bicim"] == "uspto_odp":
            q = urllib.parse.urlencode(uspto_parametreleri(sorgu, simdi))
            _, _, govde = ac(urllib.request.Request(f"{api}?{q}", headers={**ust, "X-API-KEY": gizli}))
        else:
            raise KanalHatasi(f"biçim için istemci yok: {kanal.get('bicim')}")
        return json.loads(govde)
    except urllib.error.HTTPError as e:
        ra = e.headers.get("Retry-After") if e.headers is not None else None
        raise KanalHatasi(f"HTTP {e.code}" + (f"; Retry-After {ra}; yeniden denenmez" if e.code in (429, 503) else "")) from None
    except KanalHatasi:
        raise
    except Exception as e:  # noqa: BLE001 — metinden anahtar/jeton silinir
        raise KanalHatasi(_temiz(f"{type(e).__name__}: {e}", gizliler)) from None


def epo_acik_topla(sorgu, simdi, ac, ust, robots_fetch=None, uyku=None):
    """Anahtarsız EPO kanalı: son `son_gun` gündeki çarşambalar için SPARQL (tarım CPC sınıfları), sonra en çok
    `kanal_basina_en_cok` yayının belge XML'i yayın sunucusundan (saniyede en çok 1 istek). robots.txt: /linked-data/query
    ve /publication-server/rest izinli; /linked-data/representation gibi yasak yollar istenmez."""
    import time as _time
    uyku = uyku or _time.sleep
    if robots_fetch is not None:
        for u in (EPO_SPARQL, EPO_YAYIN + "/"):
            if not robots_gate.rules_for(u, robots_fetch).can_fetch(AGENT, u):
                raise KanalHatasi(f"robots.txt izin vermiyor: {u}")
    en_cok = sorgu["kanal_basina_en_cok"]
    bulunan = {}
    for gun in carsambalar(simdi, sorgu["son_gun"]):
        q = urllib.parse.urlencode({"query": epo_lod_sorgusu(gun, sorgu["ipc_siniflari"], en_cok)})
        _, _, govde = ac(urllib.request.Request(f"{EPO_SPARQL}?{q}", headers={**ust, "Accept": "application/sparql-results+json"}))
        for b in json.loads(govde)["results"]["bindings"]:
            no, tur = b["no"]["value"], b["tur"]["value"].rsplit("_", 1)[-1]
            bulunan.setdefault((no, tur), {"no": no, "tur": tur, "aile": b.get("aile", {}).get("value", "").rsplit("/", 1)[-1],
                                           "cpc": b.get("cpc", {}).get("value", "").split()})
        uyku(1)
        if len(bulunan) >= en_cok:
            break
    kayitlar = []
    for r in list(bulunan.values())[:en_cok]:
        _, _, xml = ac(urllib.request.Request(f"{EPO_YAYIN}/EP{r['no']}NW{r['tur']}/document.xml",
                                              headers={**ust, "Accept": "application/xml"}))
        kayitlar.append({**r, **epo_belge_ozeti(xml)})
        uyku(1)
    return {"kayitlar": kayitlar, "bulunan": len(bulunan)}


def calistir(out, cfg=None, simdi=None, get=None, robots_fetch=None, anahtar_var=None, sorgula=None):
    """Kapalı kanalda koşul sayfası ölçülür; açık kanalda `sorgula(kanal, sorgu)` ham yanıt döndürür (sunucu istemcisi)."""
    cfg = cfg or yukle()
    simdi = simdi or datetime.now(timezone.utc)
    rapor = {"ts": simdi.strftime("%Y%m%dT%H%M%SZ"), "yayin": False, "ihlal_onerisi": "üretilmez", "kanallar": []}
    tum = []
    for k in cfg["kanallar"]:
        acik, neden = acik_mi(k, anahtar_var)
        satir = {"ad": k["ad"], "acik": acik, "neden": neden or None}
        if not acik:
            satir["kosul_sayfasi"] = kosul_olc(k.get("kosullar_adresi"), get=get, robots_fetch=robots_fetch)
        elif sorgula is None:
            satir["neden"] = "açık ama sunucu istemcisi bağlı değil"
        else:
            try:
                kayit, gecersiz = kayitlara_cevir(k["bicim"], sorgula(k, cfg["sorgu"]))
                kayit = kayit[:cfg["sorgu"]["kanal_basina_en_cok"]]
                tum += kayit
                satir.update({"kayit": len(kayit), "gecersiz": gecersiz})
            except Exception as e:
                satir.update({"hata": str(e)[:160]})
        rapor["kanallar"].append(satir)
    rapor["aile"] = agtech_ip.aile_sayimi(tum)
    rapor["kayitlar"] = tum
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / DOSYA).write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rapor


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--son", help="son ölçüm damgası; haftada bir")
    a = ap.parse_args(argv)
    simdi = datetime.now(timezone.utc)
    if a.son:
        try:
            if simdi - datetime.fromisoformat(json.loads(Path(a.son).read_text())["ts"]) < timedelta(hours=ARALIK_SAAT):
                print("PATENT_KANALLARI atlandi (son ölçüm bir haftadan yeni)")
                return 0
        except (OSError, ValueError, KeyError, TypeError):
            pass
    from app.source_intake import fetch_robots
    rapor = calistir(a.out, simdi=simdi, robots_fetch=fetch_robots,
                     sorgula=lambda k, s: sorgula(k, s, simdi=simdi, robots_fetch=fetch_robots))
    print("PATENT_KANALLARI " + json.dumps([{k: s.get(k) for k in ("ad", "acik", "neden")} for s in rapor["kanallar"]], ensure_ascii=False))
    if a.son:
        Path(a.son).parent.mkdir(parents=True, exist_ok=True)
        Path(a.son).write_text(json.dumps({"ts": simdi.isoformat(timespec="seconds")}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
