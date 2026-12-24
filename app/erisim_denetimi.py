"""Erişim denetimi (V7 CLC Aşama 4.1): her kaynağı katman katman dener, başarısızlığın nerede olduğunu ayırır.

Amaç "kaynak çalışmıyor" demek değil, NEDEN çalışmadığını ve sorunun kimde olduğunu bulmaktır:

  dns → tls → robots.txt (RFC 9309) → ana sayfa → akış/site haritası

Her katman, boru hattının kullandığı aynı TLS bağlamıyla (`app.tls`) ve aynı ajan adıyla denenir. Ardından
yalnız dürüst seçenekler denenir: www'li/www'siz ad, daha uzun zaman aşımı, robots.txt yönlendirmesini RFC 9309
§2.3.1.2'ye göre izleme, ana sayfanın ilan etmediği yaygın akış yolları (robots izin veriyorsa). Tarayıcı taklidi,
çerez, JavaScript çalıştırma ya da erişim engeli (Cloudflare, reCAPTCHA) aşma YOKTUR: böyle bir engel
"karşı taraf" diye kaydedilir.

Sonuç sınıfları (`taraf`):
  bizde       : kaynak erişilebilir; sorun bizim kayıt ya da kodumuzda (yanlış ad, kısa zaman aşımı, robots
                yönlendirmesini izlememek, ilan edilmemiş akış). `onarim` ne yapılacağını yazar.
  karsi_taraf : kaynak bize kapalı ya da yok (DNS kaydı yok, robots yasak, bot doğrulaması, her denemede 403/5xx).
  calisiyor   : boru hattı zaten okuyor.
  belirsiz    : tek denemeden karar verilemedi (zaman aşımı her yolda; ağ ortamına bağlı olabilir).

Ölçüm bu oturumun ağından yapılır. GitHub koşucusu ve sunucu farklı ağdır: sonuç yalnız bu ağ için geçerlidir ve
rapora ortam adı yazılır. Yayın yok, hazineye yazma yok.

    python -m app.erisim_denetimi --cikti erisim.json [--ortam bulut-oturumu] [--ad TÜİK --ad TMO]
"""

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12)
import argparse
import json
import re
import socket
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from app import robots_gate, tls
from app.research_network import registry
from app.yanit import birlestir

AJAN = "AgroEngineResearch"
UZUN = 30  # sn; boru hattı 7 sn kullanıyor (source_intake.fetch)
KISA = 7
SINIR = 2_000_000
YAYGIN_AKIS = ("/feed", "/feed/", "/rss", "/rss.xml", "/feed.xml", "/atom.xml", "/index.xml", "/news/rss",
               "/rss/news", "/en/rss.xml", "/news/feed", "/blog/feed")
ENGEL_IZI = (b"just a moment", b"cf-chl", b"challenge-platform", b"captcha", b"attention required",
             b"access denied", b"request unsuccessful. incapsula", b"_incapsula_", b"ddos-guard", b"sgcaptcha")


def _host(url):
    return (urllib.parse.urlsplit(url).hostname or "").lower()


def _alt(host):
    return host[4:] if host.startswith("www.") else "www." + host


def _neden(e):
    return robots_gate.cause(e)


def dns(host):
    try:
        return {"ok": True, "adres": sorted({a[4][0] for a in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)})[:3]}
    except OSError as e:
        return {"ok": False, "hata": _neden(e)}


def tls_dene(host, sure=UZUN):
    """Yalnız el sıkışma; doğrulama boru hattıyla aynı (sistem kökleri + certs/intermediates.pem)."""
    t0 = time.monotonic()
    try:
        with socket.create_connection((host, 443), timeout=sure) as s:
            with tls.context().wrap_socket(s, server_hostname=host) as ss:
                return {"ok": True, "surum": ss.version(), "sn": round(time.monotonic() - t0, 2)}
    except ssl.SSLCertVerificationError as e:
        return {"ok": False, "tur": "sertifika", "hata": _neden(e)[:160], "sn": round(time.monotonic() - t0, 2)}
    except ssl.SSLError as e:
        return {"ok": False, "tur": "tls", "hata": _neden(e)[:160], "sn": round(time.monotonic() - t0, 2)}
    except OSError as e:
        return {"ok": False, "tur": "baglanti", "hata": _neden(e)[:160], "sn": round(time.monotonic() - t0, 2)}


class _Izle(urllib.request.HTTPRedirectHandler):
    """Yönlendirmeleri kaydeder; yalnız https'e izin verir (en çok 5, RFC 9309 §2.3.1.2)."""
    max_redirections = 5

    def __init__(self):
        self.zincir = []

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https":
            raise ValueError(f"https olmayan yönlendirme: {newurl[:80]}")
        self.zincir.append((code, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def getir(url, sure=UZUN, sinir=SINIR, kabul="*/*"):
    """GET; (durum, son adres, başlıklar, gövde başı, yönlendirme zinciri, hata). İstisna fırlatmaz."""
    izle = _Izle()
    opener = urllib.request.build_opener(izle, tls.handler())
    req = urllib.request.Request(url, headers={"User-Agent": AJAN, "Accept": kabul})
    t0 = time.monotonic()
    try:
        with opener.open(req, timeout=sure) as r:
            govde = r.read(sinir + 1)
            return {"durum": r.status, "son": r.url, "baslik": {k.lower(): v for k, v in r.headers.items()},
                    "govde": govde[:sinir], "buyuk": len(govde) > sinir, "zincir": izle.zincir,
                    "sn": round(time.monotonic() - t0, 2)}
    except urllib.error.HTTPError as e:
        try:
            govde = e.read(65536)
        except Exception:  # noqa: BLE001
            govde = b""
        return {"durum": e.code, "son": e.url, "baslik": {k.lower(): v for k, v in (e.headers or {}).items()},
                "govde": govde, "zincir": izle.zincir, "sn": round(time.monotonic() - t0, 2)}
    except Exception as e:  # noqa: BLE001 — teşhis: her hata kaydedilir
        return {"durum": None, "hata": _neden(e)[:160], "zincir": izle.zincir, "sn": round(time.monotonic() - t0, 2)}


def engel_mi(yanit):
    """Bot doğrulaması / WAF engel sayfası izleri. Aşılmaz; yalnız kaydedilir."""
    b = (yanit.get("govde") or b"")[:20000].lower()
    h = yanit.get("baslik") or {}
    if h.get("cf-mitigated") == "challenge":
        return "Cloudflare bot doğrulaması"
    for iz in ENGEL_IZI:
        if iz in b:
            return "engel sayfası izi: " + iz.decode()
    if yanit.get("durum") in (403, 429, 503) and ("cloudflare" in str(h.get("server", "")).lower() or "cf-ray" in h):
        return f"Cloudflare {yanit['durum']}"
    if yanit.get("durum") in (403, 406) and any(k in h for k in ("x-amzn-waf-action", "x-iinfo", "x-akamai-transformed")):
        return f"WAF {yanit['durum']}"
    return None


def robots_rfc(host):
    """RFC 9309'a göre robots.txt: yönlendirmeler alan adı değişse de izlenir (en çok 5)."""
    y = getir(f"https://{robots_gate.canonical(host)}/robots.txt", kabul="text/plain,*/*")
    if y["durum"] is None:
        kural = robots_gate.evaluate(None, detail=y.get("hata", ""))
    elif y["durum"] >= 400:
        kural = robots_gate.evaluate(y["durum"])
    else:
        kural = robots_gate.evaluate(200, y.get("govde") or b"", y["baslik"].get("content-type", ""))
    return kural, y


def akis_mi(govde):
    b = (govde or b"")[:2048].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if b.startswith(b"\x1f\x8b"):
        return True
    return b.startswith((b"<?xml", b"<rss", b"<feed", b"<rdf")) and (b"<rss" in b or b"<feed" in b or b"<rdf" in b)


def _ilan_edilen(govde, taban):
    from app.source_intake import Links
    p = Links()
    try:
        p.feed((govde or b"").decode("utf-8", errors="replace"))
    except Exception:  # noqa: BLE001
        return []
    return [u for u in (birlestir(taban, x) for x in p.feeds) if u]


def mevcut_hat(kaynak, gun):
    """Boru hattının kendisi (source_intake.read_source), değiştirilmeden."""
    from app import source_intake
    t0 = time.monotonic()
    r = source_intake.read_source(kaynak, gun)
    return {"durum": r.get("status"), "hata": (r.get("error") or "")[:200], "akis": r.get("feed_url"),
            "yontem": r.get("method"), "haber": len(r.get("items") or []), "sn": round(time.monotonic() - t0, 2)}


def denetle(kaynak, gun=None, hat=True):
    gun = gun or datetime.now(timezone.utc).date().isoformat()
    ana = kaynak["homepage"]
    host = _host(ana)
    out = {"ad": kaynak["name"], "ana_sayfa": ana, "kayitli_akis": kaynak.get("feed_url"), "etkin": kaynak.get("enabled")}
    if hat:
        out["hat"] = mevcut_hat(kaynak, gun)
    out["dns"] = dns(host)
    alt = _alt(host)
    out["dns_alt"] = {"ad": alt, **dns(alt)}
    adaylar = [h for h, d in ((host, out["dns"]), (alt, out["dns_alt"])) if d["ok"]]
    out["tls"] = {h: tls_dene(h) for h in adaylar}
    calisan = [h for h in adaylar if out["tls"][h]["ok"]]
    if not calisan:
        return _sinifla(out)
    h0 = host if host in calisan else calisan[0]
    out["kullanilan_ad"] = h0
    kural, ry = robots_rfc(h0)
    out["robots"] = {"karar": kural.kind, "neden": kural.reason, "durum": ry["durum"], "son": ry.get("son"),
                     "zincir": [u for _, u in ry["zincir"]], "hata": ry.get("hata"), "sn": ry["sn"]}
    ana_url = urllib.parse.urlunsplit(urllib.parse.urlsplit(ana)._replace(netloc=h0))
    out["robots"]["ana_sayfa_izinli"] = kural.can_fetch(AJAN, ana_url)
    if not out["robots"]["ana_sayfa_izinli"]:
        return _sinifla(out)
    y = getir(ana_url, kabul="text/html,application/xhtml+xml,*/*;q=0.8")
    out["ana"] = {"durum": y["durum"], "son": y.get("son"), "zincir": [u for _, u in y["zincir"]], "hata": y.get("hata"),
                  "sn": y["sn"], "engel": engel_mi(y), "son_alan": _host(y.get("son") or "")}
    akislar = []
    if kaynak.get("feed_url"):
        akislar.append(kaynak["feed_url"])
    if y["durum"] == 200 and not out["ana"]["engel"]:
        akislar += _ilan_edilen(y.get("govde"), y.get("son") or ana_url)
    taban = f"https://{_host(y.get('son') or ana_url) or h0}"
    akislar += [taban + p for p in YAYGIN_AKIS]
    out["akis_denemesi"] = []
    gorulen = set()
    for a in akislar:
        if a in gorulen or len(out["akis_denemesi"]) >= 8:
            continue
        gorulen.add(a)
        if not kural.can_fetch(AJAN, a):
            out["akis_denemesi"].append({"url": a, "robots": "yasak"})
            continue
        fy = getir(a, sinir=200_000, kabul="application/rss+xml,application/atom+xml,application/xml,text/xml,*/*")
        ok = fy["durum"] == 200 and akis_mi(fy.get("govde"))
        out["akis_denemesi"].append({"url": a, "durum": fy["durum"], "akis": ok, "son": fy.get("son"), "sn": fy["sn"],
                                     "hata": fy.get("hata")})
        if ok:
            out["bulunan_akis"] = fy.get("son") or a
            break
    out["site_haritalari"] = kural.site_maps()[:5]
    return _sinifla(out)


def _sinifla(o):
    """Teşhis, taraf ve onarım önerisi. Kural tabanlı; tahmin yok."""
    hat = o.get("hat") or {}
    if hat.get("durum") == "ok":
        o.update(taraf="calisiyor", teshis="boru hattı okuyor", onarim=None)
        return o
    if not o["dns"]["ok"] and not o["dns_alt"]["ok"]:
        o.update(taraf="karsi_taraf", teshis="DNS kaydı yok (www'li ve www'siz)",
                 onarim="kurumun güncel alan adı araştırılmalı; bulunursa homepage güncellenir")
        return o
    host = _host(o["ana_sayfa"])
    tl = o.get("tls") or {}
    if not o.get("kullanilan_ad"):
        hatalar = "; ".join(f"{h}: {v.get('hata')}" for h, v in tl.items())
        tur = {v.get("tur") for v in tl.values()}
        if tur == {"baglanti"} and all("timed out" in (v.get("hata") or "") for v in tl.values()):
            o.update(taraf="belirsiz", teshis="bağlantı her adda zaman aşımı (ağ ortamına bağlı olabilir): " + hatalar,
                     onarim="başka ağdan (sunucu) denenmeli")
        elif "sertifika" in tur:
            o.update(taraf="karsi_taraf", teshis="sertifika doğrulanamıyor: " + hatalar,
                     onarim="eksik ara sertifikaysa certs/intermediates.pem'e eklenir (doğrulama kapatılmaz)")
        else:
            o.update(taraf="karsi_taraf", teshis="TLS kurulamıyor: " + hatalar, onarim=None)
        return o
    onarim = []
    if o["kullanilan_ad"] != host:
        onarim.append(f"homepage alan adı {host} → {o['kullanilan_ad']} ({tl.get(host, {}).get('hata') or 'DNS yok'})")
    rb = o.get("robots") or {}
    if not rb.get("ana_sayfa_izinli"):
        if rb.get("karar") == robots_gate.DENY_ALL and rb.get("durum") is None:
            o.update(taraf="belirsiz", teshis="robots.txt'ye ulaşılamadı: " + str(rb.get("hata")), onarim="; ".join(onarim) or None)
        elif rb.get("karar") == robots_gate.DENY_ALL:
            o.update(taraf="karsi_taraf", teshis="robots.txt tümü yasak: " + rb.get("neden", ""), onarim=None)
        else:
            o.update(taraf="karsi_taraf", teshis="robots.txt ana sayfayı yasaklıyor", onarim=None)
        return o
    ana = o.get("ana") or {}
    if ana.get("engel"):
        o.update(taraf="karsi_taraf", teshis="ana sayfa: " + ana["engel"], onarim="; ".join(onarim) or None)
        return o
    if ana.get("durum") != 200:
        if ana.get("durum") is None and "timed out" in str(ana.get("hata")):
            o.update(taraf="belirsiz", teshis=f"ana sayfa {UZUN} sn'de de yanıt vermedi", onarim="; ".join(onarim) or None)
        else:
            o.update(taraf="karsi_taraf", teshis=f"ana sayfa HTTP {ana.get('durum')} {ana.get('hata') or ''}".strip(),
                     onarim="; ".join(onarim) or None)
        return o
    son_alan = ana.get("son_alan")
    if son_alan and son_alan not in (host, _alt(host)) and not robots_gate.same_site(son_alan, host):
        onarim.append(f"ana sayfa başka alana taşınmış: {ana.get('son')} (homepage güncellenmeli)")
    if rb.get("zincir") and _host(rb["zincir"][-1]) not in (host, _alt(host)):
        onarim.append("robots.txt başka alana yönleniyor; RFC 9309 bu yönlendirmeyi izlemeyi ister")
    if ana.get("sn", 0) > KISA:
        onarim.append(f"ana sayfa {ana['sn']} sn sürdü; {KISA} sn zaman aşımı yetmiyor")
    if o.get("bulunan_akis"):
        if o.get("bulunan_akis") != o.get("kayitli_akis"):
            onarim.append(f"feed_url = {o['bulunan_akis']}")
        o.update(taraf="bizde", teshis="kaynak erişilebilir ve akış var; boru hattı okuyamıyor", onarim="; ".join(onarim))
        return o
    if onarim:
        o.update(taraf="bizde", teshis="kaynak erişilebilir; kayıt ya da kod düzeltmesi gerekiyor", onarim="; ".join(onarim))
        return o
    o.update(taraf="karsi_taraf" if not o.get("site_haritalari") else "bizde",
             teshis="erişilebilir ama RSS/Atom akışı yok" + ("; site haritası var" if o.get("site_haritalari") else ""),
             onarim=("site haritası haber tarihi taşımıyorsa HTML liste ayrıştırıcısı gerekir" if o.get("site_haritalari")
                     else "akış yok; kaynak haber akışı için uygun değil, veri/API kanalı ayrı değerlendirilmeli"))
    return o


def ozet(sonuclar):
    say = {}
    for s in sonuclar:
        say[s["taraf"]] = say.get(s["taraf"], 0) + 1
    return say


def calistir(adlar=None, ortam="bilinmiyor", hat=True, isci=8):
    kaynaklar = [s for s in registry() if not adlar or s["name"] in adlar]
    gun = datetime.now(timezone.utc).date().isoformat()
    with ThreadPoolExecutor(max_workers=isci) as havuz:
        sonuc = list(havuz.map(lambda k: denetle(k, gun, hat), kaynaklar))
    return {"ortam": ortam, "zaman": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "kaynak": len(sonuc),
            "ozet": ozet(sonuc), "sonuclar": sonuc, "publish_enabled": False}


VERI_YAPILANDIRMALARI = ("source_inventory", "cost_open_sources", "cost_sources", "cost_source_catalog", "tepge_raporlari",
                         "cause_sources", "agroengine_girdi_fiyatlari", "iklim_ham_veri", "pdf_sources", "indicators",
                         "iklim_katmani", "official_tables", "tuik_sdmx", "medas_files", "mgm_istasyon", "agtech")
API_IZI = ("/api", "api.", "redoc", "/rest", "sdmx", "/odata", "quickstats", "/developer", "/graphql", "format=json",
           "/services/", ".json", ".csv", ".zip", "/download", "/datasets/", "/catalog/")


def veri_adresleri(kok=None, adlar=VERI_YAPILANDIRMALARI):
    """Veri/API yapılandırmalarındaki bütün https adresleri: {adres: [yapılandırma, ...]}."""
    kok = Path(kok or Path(__file__).resolve().parents[1] / "config")
    out = {}
    for ad in adlar:
        f = kok / f"{ad}.json"
        if not f.exists():
            continue
        for u in re.findall(r'https://[^\s"\'<>)\\]+', f.read_text()):
            out.setdefault(u.rstrip(".,;"), []).append(ad)
    return {k: sorted(set(v)) for k, v in out.items()}


def kanal(url):
    u = url.lower()
    return "api_veri" if any(i in u for i in API_IZI) else "sayfa"


def url_denetle(url, robots_onbellek):
    """Tek adres: dns → tls → robots (RFC 9309) → GET (ilk 64 KB). Engel aşılmaz."""
    host = _host(url)
    o = {"url": url, "kanal": kanal(url), "alan": host}
    d = dns(host)
    if not d["ok"]:
        o.update(sonuc="dns_yok", taraf="karsi_taraf", hata=d["hata"])
        return o
    if host not in robots_onbellek:
        robots_onbellek[host] = robots_rfc(host)
    kural, ry = robots_onbellek[host]
    if ry["durum"] is None and kural.kind == robots_gate.DENY_ALL:
        t = tls_dene(host)
        if not t["ok"]:
            o.update(sonuc="tls_" + t["tur"], taraf="belirsiz" if "timed out" in t["hata"] else "karsi_taraf", hata=t["hata"])
            return o
    if not kural.can_fetch(AJAN, url):
        o.update(sonuc="robots_yasak" if ry["durum"] is not None else "robots_erisilemez",
                 taraf="karsi_taraf" if ry["durum"] is not None else "belirsiz", hata=kural.reason)
        return o
    y = getir(url, sinir=65536)
    o.update(durum=y["durum"], sn=y["sn"], son=y.get("son"), tur=(y.get("baslik") or {}).get("content-type"))
    e = engel_mi(y)
    if e:
        o.update(sonuc="engel", taraf="karsi_taraf", hata=e)
    elif y["durum"] and 200 <= y["durum"] < 300:
        o.update(sonuc="ok", taraf="calisiyor")
    elif y["durum"] in (401, 403) and o["kanal"] == "api_veri":
        o.update(sonuc=f"http_{y['durum']}", taraf="karsi_taraf", hata="anahtar/yetki gerektirebilir")
    elif y["durum"] in (404, 410):
        o.update(sonuc=f"http_{y['durum']}", taraf="bizde", hata="adres taşınmış ya da silinmiş: kayıt güncellenmeli")
    elif y["durum"] is None:
        o.update(sonuc="baglanti", taraf="belirsiz" if "timed out" in str(y.get("hata")) else "karsi_taraf", hata=y.get("hata"))
    else:
        o.update(sonuc=f"http_{y['durum']}", taraf="karsi_taraf")
    return o


def adres_envanteri(isci=8):
    """Veri yapılandırmalarındaki her adres; aynı alan adına istekler sıralı (alan başına tek işçi)."""
    adresler = veri_adresleri()
    alanlar = {}
    for u in adresler:
        alanlar.setdefault(_host(u), []).append(u)
    onbellek = {}

    def alan_isle(liste):
        return [url_denetle(u, onbellek) for u in liste]

    with ThreadPoolExecutor(max_workers=isci) as havuz:
        sonuc = [r for parca in havuz.map(alan_isle, alanlar.values()) for r in parca]
    for r in sonuc:
        r["yapilandirma"] = adresler[r["url"]]
    return sonuc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--ortam", default="bilinmiyor")
    ap.add_argument("--ad", action="append")
    ap.add_argument("--hatsiz", action="store_true", help="boru hattını çalıştırma, yalnız katman teşhisi")
    ap.add_argument("--adresler", action="store_true", help="haber kaynakları yerine veri/API yapılandırma adresleri")
    a = ap.parse_args(argv)
    if a.adresler:
        sonuc = adres_envanteri()
        rapor = {"ortam": a.ortam, "zaman": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "adres": len(sonuc),
                 "ozet": ozet(sonuc), "sonuclar": sonuc, "publish_enabled": False}
    else:
        rapor = calistir(a.ad, a.ortam, not a.hatsiz)
    Path(a.cikti).write_text(json.dumps(rapor, ensure_ascii=False, indent=1, default=str))
    print(json.dumps(rapor["ozet"], ensure_ascii=False))


if __name__ == "__main__":
    main()
