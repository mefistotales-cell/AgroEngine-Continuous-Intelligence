"""Dış kaynak erişimi: ücretsiz, yasal ve robots.txt'ye uyan yollar (14 Aralık 2026).

Sekiz dış kaynağın erişim sorunu için tek yer (kök neden ve yol: docs/DIS_KAYNAK_ERISIM.md, ayar:
config/dis_kaynak_erisim.json):

- **Anahtarlar yalnız ortam değişkeninden** (yoksa /etc/agroengine/<dosya> yedeği). Değer hiçbir rapora, hataya ya da
  günlüğe yazılmaz; raporda yalnız değişkenin adı ve "var/yok" durumu görünür. Anahtar yoksa ilgili kanal temiz atlanır.
- **OpenAlex:** OPENALEX_API_KEY varsa her isteğe api_key parametresi eklenir (OpenAlex belgesi, 14 Aralık 2026:
  anahtarsız kullanım IP başına ortak günlük bütçeyle sınırlı; ilk sayfadan sonraki imleçli sayfalama anahtar ister).
  OPENALEX_MAILTO tanımlıysa mailto da eklenir. Anahtar yoksa yalnız ilk sayfa okunur, imleçle devam edilmez.
- **Kibar istemci:** ana bilgisayar başına en az bekleme, robots.txt denetimi (Crawl-delay okunur), 429/503'te
  Retry-After'a uyan üstel geri çekilme; Retry-After üst sınırı aşarsa (ör. OpenAlex günlük bütçe bitti) beklemez, durur.
  Tarayıcı taklidi yok, TLS doğrulaması kapatılmaz (app.tls).
- **Açık erişim tam metin:** Unpaywall (UNPAYWALL_EMAIL), Europe PMC (anahtarsız), CORE (CORE_API_KEY), Springer Nature
  OpenAccess API (SPRINGER_OA_API_KEY). Yalnız açık erişim bağlantısı döner; ücretli tam metin istenmez, kazınmaz.
- **Feedipedia:** robots.txt /node/ sayfalarına izin veriyor (Crawl-delay 10). Tablolar 10 sn aralıkla okunur, git dışındaki
  data/ klasörüne yazılır. Lisans yalnız araştırma ve ticari olmayan sınırlı kullanım; yayın yok, hazineye gerçek diye
  girmez.

Kullanım (sunucu): python -m app.dis_kaynak_erisim durum <out>
                   python -m app.dis_kaynak_erisim openalex-dene
                   python -m app.dis_kaynak_erisim feedipedia [--en-cok N]
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from app import robots_gate

V2_KATMAN = "Kaynak keşfi"
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "dis_kaynak_erisim.json"
AGENT = "AgroEngineResearch"
OPENALEX_HOST = "api.openalex.org"
GERI_CEKILME_UST_SN = 120  # Retry-After bundan uzunsa beklenmez (günlük bütçe bitti demektir)


def ayar(path=None):
    return json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))


# ---------- anahtarlar ----------
def anahtar(ad, dosya=None, env=None):
    """Ortam değişkeni, yoksa /etc/agroengine/<dosya>. Yoksa None. Değer hiçbir yere yazılmaz."""
    env = os.environ if env is None else env
    deger = (env.get(ad) or "").strip()
    if deger:
        return deger
    if dosya:
        p = Path(dosya)
        try:
            if p.is_file():
                return p.read_text(encoding="utf-8").strip() or None
        except OSError:
            return None
    return None


def gizle(metin, gizliler):
    """Hata metninden anahtar değerlerini ve api_key=... parametresini siler."""
    metin = str(metin)
    for g in gizliler:
        if g:
            metin = metin.replace(g, "***")
    return re.sub(r"(api_key|apikey|api-key|token)=[^&\s\"']+", r"\1=***", metin, flags=re.I)


def anahtar_durumu(cfg=None, env=None):
    """{değişken adı: True/False}. Değer değil, yalnız var/yok."""
    cfg = cfg or ayar()
    out = {}
    for k in cfg["kaynaklar"]:
        for d in k.get("ortam_degiskenleri") or []:
            out[d["ad"]] = anahtar(d["ad"], d.get("dosya"), env) is not None
    return out


# ---------- OpenAlex ----------
def openalex_url(url, env=None):
    """api.openalex.org adresine OPENALEX_API_KEY (api_key) ve OPENALEX_MAILTO (mailto) ekler; başka adresi değiştirmez.
    Dönen adres anahtar içerebilir: rapora ya da günlüğe yazılmaz, yalnız istekte kullanılır."""
    u = urllib.parse.urlsplit(url)
    if u.hostname != OPENALEX_HOST:
        return url
    q = urllib.parse.parse_qsl(u.query, keep_blank_values=True)
    adlar = {k for k, _ in q}
    key = anahtar("OPENALEX_API_KEY", env=env)
    mail = anahtar("OPENALEX_MAILTO", env=env)
    if key and "api_key" not in adlar:
        q.append(("api_key", key))
    if mail and "mailto" not in adlar:
        q.append(("mailto", mail))
    return urllib.parse.urlunsplit(u._replace(query=urllib.parse.urlencode(q, safe=":,|/")))


# OpenAlex'in ücretsiz günlük hakkı 1 USD; her cevap kalanı başlıkta yazar (22 Aralık 2026 ölçümü: süzgeçli liste 0,0001, arama 0,001 USD, tek DOI
# bedava). Araştırma havuzu dışındaki aramalar son AYRILAN_USD'ye dokunmaz: o gün hak akşama kalmadan bitmiş, havuzun beş aramasının beşi de
# geri çevrilmişti.
AYRILAN_USD = 0.25
KALAN_USD = {}


def openalex_kalan_yaz(url, basliklar):
    """Cevap başlığındaki kalan günlük hakkı bu çalıştırma için saklar; başlık yoksa ya da okunamıyorsa hiçbir şey değişmez."""
    if urllib.parse.urlsplit(url).hostname != OPENALEX_HOST or basliklar is None:
        return
    try:
        KALAN_USD["openalex"] = float(basliklar.get("X-RateLimit-Remaining-USD"))
    except (TypeError, ValueError):
        pass


def openalex_ayrildi(url, ayrilan=AYRILAN_USD):
    """Bu arama gönderilirse havuza ayrılan hak mı harcanır? Yalnız arama sayılır: liste ve tek DOI sorgusu ucuzdur, durdurulmaz."""
    u = urllib.parse.urlsplit(url)
    return (u.hostname == OPENALEX_HOST and any(k == "search" or ".search:" in v for k, v in urllib.parse.parse_qsl(u.query))
            and KALAN_USD.get("openalex", ayrilan) < ayrilan)


def openalex_anahtar_var(env=None):
    return anahtar("OPENALEX_API_KEY", env=env) is not None


class ErisimHatasi(Exception):
    """İstek başarısız; metinde anahtar bulunmaz."""


# ---------- kibar istemci ----------
class KibarIstemci:
    """Ana bilgisayar başına hız sınırı + robots.txt + Retry-After'a uyan üstel geri çekilme.

    ac(Request, timeout) -> (kod, başlıklar, gövde); testte sahte verilir. robots_fetch(url) -> (bayt, son_url).
    """

    def __init__(self, aralik=None, ac=None, robots_fetch=None, uyku=None, saat=None, deneme=4, ust_sn=GERI_CEKILME_UST_SN):
        self.aralik = dict(aralik or {})
        self.ac = ac or _ac
        self.robots_fetch = robots_fetch
        self.uyku = uyku or time.sleep
        self.saat = saat or time.monotonic
        self.deneme = deneme
        self.ust_sn = ust_sn
        self._son = {}
        self._kural = {}
        self._gecikme = {}

    def _robots(self, url):
        if self.robots_fetch is None:
            return None
        host = urllib.parse.urlsplit(url).hostname
        if host not in self._kural:
            self._kural[host] = robots_gate.rules_for(url, self.robots_fetch)
            try:
                got = self.robots_fetch(f"https://{robots_gate.canonical(host)}/robots.txt")
                ham = got[0] if isinstance(got, tuple) else got
                self._gecikme[host] = crawl_delay_metin((ham or b"").decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001 — robots kararı rules_for'da; burada yalnız Crawl-delay okunur
                self._gecikme[host] = None
        return self._kural[host]

    def bekleme(self, url):
        host = urllib.parse.urlsplit(url).hostname
        sn = float(self.aralik.get(host, 1.0))
        self._robots(url)
        return max(sn, self._gecikme.get(host) or 0.0)

    def _hiz(self, url):
        host = urllib.parse.urlsplit(url).hostname
        gerek = self.bekleme(url)
        son = self._son.get(host)
        if son is not None:
            kalan = gerek - (self.saat() - son)
            if kalan > 0:
                self.uyku(kalan)
        self._son[host] = self.saat()

    def getir(self, url, ust=None, gizliler=(), kabul="application/json"):
        """Gövdeyi döndürür. robots izin vermezse ya da deneme biterse ErisimHatasi."""
        kural = self._robots(url)
        if kural is not None and not kural.can_fetch(AGENT, url):
            raise ErisimHatasi("robots.txt izin vermiyor: " + gizle(urllib.parse.urlsplit(url).path, gizliler))
        basliklar = {"User-Agent": AGENT, "Accept": kabul, **(ust or {})}
        for i in range(self.deneme):
            self._hiz(url)
            try:
                kod, _, govde = self.ac(urllib.request.Request(url, headers=basliklar), 60)
                if 200 <= kod < 300:
                    return govde
                raise ErisimHatasi(f"HTTP {kod}")
            except urllib.error.HTTPError as e:
                ra = retry_after(e.headers.get("Retry-After") if e.headers is not None else None)
                if e.code not in (429, 500, 502, 503, 504):
                    raise ErisimHatasi(f"HTTP {e.code}") from None
                bekle = ra if ra is not None else min(2 ** i * 2, self.ust_sn)
                if bekle > self.ust_sn:
                    raise ErisimHatasi(f"HTTP {e.code}; Retry-After {int(bekle)} sn, üst sınır {self.ust_sn} sn: beklenmedi "
                                       "(günlük kota bitmiş olabilir)") from None
                if i == self.deneme - 1:
                    raise ErisimHatasi(f"HTTP {e.code}; {self.deneme} deneme bitti") from None
                self.uyku(bekle)
            except ErisimHatasi:
                raise
            except Exception as e:  # noqa: BLE001 — metinden anahtar silinir
                if i == self.deneme - 1:
                    raise ErisimHatasi(gizle(f"{type(e).__name__}: {e}", gizliler)[:200]) from None
                self.uyku(min(2 ** i * 2, self.ust_sn))
        raise ErisimHatasi("deneme bitti")


def varsayilan_robots_fetch():
    """Üstveri okuyucularının varsayılan robots.txt getirici: robots kapısı (RFC 9309) kapalı bırakılamaz."""
    from app.source_intake import fetch_robots
    return fetch_robots


def _ac(req, timeout=60):
    from app import tls
    with tls.urlopen(req, timeout=timeout) as r:
        return r.status, dict(r.headers.items()), r.read(10_000_000)


def retry_after(deger):
    """Retry-After saniye ya da HTTP tarihi → saniye; okunamazsa None."""
    if deger is None:
        return None
    s = str(deger).strip()
    if re.fullmatch(r"\d+(\.\d+)?", s):
        return float(s)
    try:
        from email.utils import parsedate_to_datetime
        from datetime import datetime, timezone
        return max(0.0, (parsedate_to_datetime(s) - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError):
        return None


def crawl_delay_metin(metin):
    """robots.txt metninden AgroEngineResearch ya da '*' grubunun Crawl-delay değeri."""
    gruplar, ajanlar, kurallar, kural_basladi = [], [], {}, False
    for satir in str(metin).splitlines():
        satir = satir.split("#", 1)[0].strip()
        if ":" not in satir:
            continue
        k, v = (x.strip() for x in satir.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if kural_basladi:
                gruplar.append((ajanlar, kurallar))
                ajanlar, kurallar, kural_basladi = [], {}, False
            ajanlar.append(v.lower())
        elif ajanlar:
            kural_basladi = True
            if k == "crawl-delay":
                try:
                    kurallar["crawl-delay"] = float(v)
                except ValueError:
                    pass
    if ajanlar:
        gruplar.append((ajanlar, kurallar))
    for hedef in (AGENT.lower(), "*"):
        for a, kur in gruplar:
            if hedef in a and "crawl-delay" in kur:
                return kur["crawl-delay"]
    return None


# ---------- OpenAlex imleçli sayfalama (sürdürülebilir) ----------
def openalex_sayfalar(params, istemci, durum_dosyasi=None, en_cok_sayfa=5, env=None):
    """/works araması; per-page 200'e kadar. İmleç durum dosyasına yazılır, yarıda kalan iş oradan sürer.
    Anahtar yoksa yalnız ilk sayfa okunur (OpenAlex imleçli sayfalamada anahtar ister)."""
    key = anahtar("OPENALEX_API_KEY", env=env)
    durum = {}
    if durum_dosyasi and Path(durum_dosyasi).is_file():
        durum = json.loads(Path(durum_dosyasi).read_text(encoding="utf-8"))
    imlec = durum.get("imlec") or "*"
    if imlec is None or durum.get("bitti"):
        return {"kayitlar": [], "sayfa": 0, "bitti": True, "anahtar": bool(key)}
    sinir = en_cok_sayfa if key else 1
    kayitlar, sayfa, toplam = [], 0, None
    while sayfa < sinir:
        q = dict(params)
        q["per-page"] = min(int(q.get("per-page", 200)), 200)
        if key:
            q["cursor"] = imlec
        url = openalex_url("https://api.openalex.org/works?" + urllib.parse.urlencode(q, safe=":,|/*"), env=env)
        veri = json.loads(istemci.getir(url, gizliler=[key] if key else []))
        sayfa += 1
        toplam = (veri.get("meta") or {}).get("count")
        kayitlar += veri.get("results") or []
        imlec = (veri.get("meta") or {}).get("next_cursor") if key else None
        if not imlec:
            break
    bitti = not imlec
    if durum_dosyasi:
        Path(durum_dosyasi).parent.mkdir(parents=True, exist_ok=True)
        Path(durum_dosyasi).write_text(json.dumps({"imlec": imlec, "bitti": bitti, "toplam": toplam,
                                                   "okunan": int(durum.get("okunan") or 0) + len(kayitlar)}) + "\n",
                                       encoding="utf-8")
    return {"kayitlar": kayitlar, "sayfa": sayfa, "bitti": bitti, "toplam": toplam, "anahtar": bool(key)}


# ---------- açık erişim tam metin ----------
def oa_tam_metin(doi, istemci, env=None):
    """DOI için yalnız açık erişim bağlantıları: [{kaynak, url, lisans, surum}]. Ücretli tam metin istenmez.
    Her kanal kendi ücretsiz anahtarı/e-postası yoksa atlanır; atlananlar 'atlanan' listesinde."""
    doi = str(doi or "").strip().removeprefix("https://doi.org/").lower()
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise ValueError("geçerli DOI değil")
    out, atlanan, hatalar = [], [], {}
    q = urllib.parse.quote(doi, safe="/")
    mail = anahtar("UNPAYWALL_EMAIL", env=env)
    if mail:
        try:
            v = json.loads(istemci.getir(f"https://api.unpaywall.org/v2/{q}?" + urllib.parse.urlencode({"email": mail})))
            for loc in v.get("oa_locations") or []:
                u = loc.get("url_for_pdf") or loc.get("url")
                if u:
                    out.append({"kaynak": "unpaywall", "url": u, "lisans": loc.get("license"), "surum": loc.get("version")})
        except ErisimHatasi as e:
            hatalar["unpaywall"] = gizle(e, [mail])
    else:
        atlanan.append("unpaywall (UNPAYWALL_EMAIL yok)")
    try:
        v = json.loads(istemci.getir("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urllib.parse.urlencode(
            {"query": f'DOI:"{doi}" AND OPEN_ACCESS:y', "format": "json", "resultType": "core", "pageSize": 1})))
        for r in (v.get("resultList") or {}).get("result") or []:
            for f in ((r.get("fullTextUrlList") or {}).get("fullTextUrl") or []):
                if f.get("availabilityCode") in ("OA", "F"):
                    out.append({"kaynak": "europepmc", "url": f.get("url"), "lisans": r.get("license"), "surum": f.get("documentStyle")})
    except ErisimHatasi as e:
        hatalar["europepmc"] = str(e)
    core = anahtar("CORE_API_KEY", env=env)
    if core:
        try:
            v = json.loads(istemci.getir("https://api.core.ac.uk/v3/search/works?" + urllib.parse.urlencode(
                {"q": f'doi:"{doi}"', "limit": 1}), ust={"Authorization": "Bearer " + core}, gizliler=[core]))
            for r in v.get("results") or []:
                if r.get("downloadUrl"):
                    out.append({"kaynak": "core", "url": r["downloadUrl"], "lisans": None, "surum": None})
        except ErisimHatasi as e:
            hatalar["core"] = gizle(e, [core])
    else:
        atlanan.append("core (CORE_API_KEY yok)")
    spr = anahtar("SPRINGER_OA_API_KEY", env=env)
    if spr:
        try:
            v = json.loads(istemci.getir("https://api.springernature.com/openaccess/json?" + urllib.parse.urlencode(
                {"q": f"doi:{doi}", "api_key": spr}), gizliler=[spr]))
            for r in v.get("records") or []:
                for u in r.get("url") or []:
                    if u.get("value"):
                        out.append({"kaynak": "springer_oa", "url": u["value"], "lisans": "açık erişim", "surum": u.get("format")})
        except ErisimHatasi as e:
            hatalar["springer_oa"] = gizle(e, [spr])
    else:
        atlanan.append("springer_oa (SPRINGER_OA_API_KEY yok)")
    tekil, gor = [], set()
    for x in out:
        if x["url"] and x["url"] not in gor:
            gor.add(x["url"])
            tekil.append(x)
    return {"doi": doi, "acik_erisim": tekil, "atlanan": atlanan, "hatalar": hatalar}


# ---------- Feedipedia ----------
_H3 = re.compile(r'<h3>\s*<a href="/node/(\d+)">(.*?)</a>\s*</h3>', re.S)
_TABLO = re.compile(r"<table\b.*?</table>", re.S)
_SATIR = re.compile(r"<tr\b.*?</tr>", re.S)
_HUCRE = re.compile(r"<td\b[^>]*>(.*?)</td>", re.S)


def _temiz(h):
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", h).split()))


def feedipedia_tablolar(govde, dugum=None):
    """Feedipedia yem sayfası → satırlar: yem, bolum, parametre, birim, ort, sd, min, max, n. Boş hücre boş kalır."""
    t = govde.decode("utf-8", "replace") if isinstance(govde, bytes) else govde
    basliklar = list(_H3.finditer(t))
    out = []
    for i, b in enumerate(basliklar):
        bitis = basliklar[i + 1].start() if i + 1 < len(basliklar) else len(t)
        parca = t[b.end():bitis]
        for tablo in _TABLO.findall(parca):
            satirlar = _SATIR.findall(tablo)
            if not satirlar:
                continue
            bas = [_temiz(h) for h in _HUCRE.findall(satirlar[0])]
            if len(bas) < 7 or bas[2] != "Avg":
                continue
            for s in satirlar[1:]:
                h = [_temiz(x) for x in _HUCRE.findall(s)]
                if len(h) < 7 or not h[0]:
                    continue
                out.append({"dugum": dugum, "yem_dugumu": b.group(1), "yem": _temiz(b.group(2)), "bolum": bas[0],
                            "parametre": h[0], "birim": h[1], "ort": h[2], "sd": h[3], "min": h[4], "max": h[5], "n": h[6]})
    return out


def feedipedia_oku(dugumler, istemci, cikti=None):
    """Yem sayfalarını Crawl-delay'e uyarak okur, satırları git dışındaki data/ altına yazar (yayın yok)."""
    cikti = Path(cikti or ROOT / "data" / "feedipedia_tablolar_ic.csv")
    satirlar, durum = [], []
    for d in dugumler:
        url = f"https://www.feedipedia.org/node/{int(d)}"
        try:
            s = feedipedia_tablolar(istemci.getir(url, kabul="text/html"), dugum=str(d))
            satirlar += s
            durum.append({"dugum": d, "satir": len(s)})
        except ErisimHatasi as e:
            durum.append({"dugum": d, "hata": str(e)[:160]})
    if satirlar:
        cikti.parent.mkdir(parents=True, exist_ok=True)
        with cikti.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
            w.writeheader()
            w.writerows(satirlar)
    return {"satir": len(satirlar), "dugumler": durum, "cikti": str(cikti) if satirlar else None,
            "kaynak": "Feedipedia (INRAE, CIRAD, AFZ, FAO); yalnız araştırma amaçlı iç kullanım, yayın yok"}


# ---------- durum raporu ----------
def durum(cfg=None, env=None):
    """Her kaynak için kök neden, ücretsiz yol, anahtar adları (var/yok) ve tarayıcı listesi. Değer yazılmaz."""
    cfg = cfg or ayar()
    var = anahtar_durumu(cfg, env)
    out = []
    for k in cfg["kaynaklar"]:
        degiskenler = [{"ad": d["ad"], "var": var.get(d["ad"], False), "nasil": d["nasil"]} for d in k.get("ortam_degiskenleri") or []]
        eksik = [d["ad"] for d in degiskenler if not d["var"]]
        out.append({"kaynak": k["ad"], "kok_neden": k["kok_neden"], "ucretsiz_yol": k["ucretsiz_yol"],
                    "otomatik": k["otomatik"], "degiskenler": degiskenler,
                    "hazir": k["otomatik"] != "yok" and not [d for d in k.get("ortam_degiskenleri") or [] if d.get("zorunlu") and d["ad"] in eksik],
                    "tarayici_listesi": k.get("tarayici_listesi") or []})
    return {"yayin": False, "kaynaklar": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    alt = ap.add_subparsers(dest="komut", required=True)
    d = alt.add_parser("durum")
    d.add_argument("out")
    alt.add_parser("openalex-dene")
    f = alt.add_parser("feedipedia")
    f.add_argument("--en-cok", type=int, default=5)
    f.add_argument("--cikti")
    a = ap.parse_args(argv)
    cfg = ayar()
    from app.source_intake import fetch_robots
    istemci = KibarIstemci(aralik=cfg["aralik_sn"], robots_fetch=fetch_robots)
    if a.komut == "durum":
        rapor = durum(cfg)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "dis-kaynak-erisim.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("DIS_KAYNAK " + json.dumps([{x["kaynak"]: x["hazir"]} for x in rapor["kaynaklar"]], ensure_ascii=False))
    elif a.komut == "openalex-dene":
        try:
            r = openalex_sayfalar({"filter": "title.search:cotton", "per-page": 1, "select": "id"}, istemci, en_cok_sayfa=1)
            print(f"OPENALEX anahtar={'var' if r['anahtar'] else 'yok'} sayfa={r['sayfa']} toplam={r['toplam']}")
        except ErisimHatasi as e:
            print(f"OPENALEX hata: {e}")
            return 1
    elif a.komut == "feedipedia":
        dug = cfg["feedipedia"]["dugumler"][: a.en_cok]
        r = feedipedia_oku(dug, istemci, a.cikti)
        print("FEEDIPEDIA " + json.dumps({k: r[k] for k in ("satir", "dugumler")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
