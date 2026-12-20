"""Erişim onarımı (V7 CLC Aşama 4.1): bir kaynak düştüğünde bilgi akışı kopmasın.

`source_intake.read_source` ilk okuma başarısız olunca bu modülü çağırır. Onarım zinciri yalnız GÜVENLİ ve DÜRÜST
yollardan oluşur; her yol robots.txt kapısından geçer:

  1. gecici_yeniden : zaman aşımı, bağlantı kesilmesi, 5xx, 429 → kısa beklemeyle bir kez daha.
  2. bilinen_iyi    : bu kaynakta daha önce çalışmış akış adresi (arşivdeki `erisim_hafizasi` tablosu; yol
                      AGROENGINE_ARSIV ortam değişkeni ya da memory-data/archive/research.duckdb).
  3. kesif          : kayıtlı akış düştüyse ana sayfadan yeniden akış keşfi.
  4. alan_adi       : DNS/TLS/sertifika/ad uyuşmazlığında www'li ↔ www'siz ad.
  5. akis_yolu      : ana sayfanın ilan etmediği yaygın akış yolları (/rss.xml, /feed …), robots izniyle.

YOKTUR: tarayıcı taklidi, çerez, JavaScript, bot doğrulaması (Cloudflare, reCAPTCHA) aşma, doğrulamayı kapatma.
Engel "karşı taraf" olarak kalır ve rapora çözüm önerisiyle yazılır.

Onarım kaydı DEĞİŞTİRMEZ (güvenli öğrenme sınırı, V7 §19). Çalışan yol bu çalışmada kullanılır ve
`erisim-onarim.json` raporuna kalıcı kayıt düzeltmesi önerisi olarak yazılır; kaydı editör PR ile günceller.
Onarılamayan kaynak için hata sınıfına göre somut çözüm önerisi üretilir (`cozum`).
"""
from app.consistency import open_archive_db

V2_KATMAN = "Veri toplama"  # motor envanteri (V2 §12)
import os
import re
import time
import urllib.parse
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARSIV_ADAYLARI = ("memory-data/archive/research.duckdb",)
AKIS_YOLLARI = ("/rss.xml", "/feed", "/feed/", "/rss", "/feed.xml", "/atom.xml", "/index.rss", "/index.xml")
EN_COK_DENEME = 8
SURE_BUTCESI = 60  # sn: tek kaynağın onarımı için üst sınır (8 işçiyle toplam süre sınırlı)
GECICI = re.compile(r"timed? ?out|TimeoutError|Connection (reset|aborted|refused)|Remote end closed|RemoteDisconnected"
                    r"|HTTP Error (429|5\d\d)|handshake|Temporary failure", re.I)
AD_SORUNU = re.compile(r"Name or service not known|No address associated|getaddrinfo|nodename nor servname|Hostname mismatch"
                       r"|unrecognized name|CERTIFICATE_VERIFY_FAILED|certificate|SSL|Tunnel connection failed", re.I)
DDL = ("CREATE TABLE IF NOT EXISTS erisim_hafizasi (name VARCHAR PRIMARY KEY, feed_url VARCHAR, homepage VARCHAR, "
       "method VARCHAR, last_ok TIMESTAMP, last_try TIMESTAMP, ok_streak INTEGER, fail_streak INTEGER, last_error VARCHAR, "
       "repaired_by VARCHAR)")


def _host(url):
    return (urllib.parse.urlsplit(url or "").hostname or "").lower()


def _www(host):
    return host[4:] if host.startswith("www.") else "www." + host


def _ana_degistir(url, host):
    u = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(("https", host, u.path or "/", u.query, ""))


def bilinen_iyi(arsiv=None):
    """{kaynak adı: son çalışan akış adresi} (arşiv hafızası). Arşiv yoksa boş: onarım yine çalışır."""
    out = {}
    arsiv = arsiv or os.environ.get("AGROENGINE_ARSIV") or next((a for a in ARSIV_ADAYLARI if Path(a).exists()), None)
    if arsiv and Path(arsiv).exists():
        try:
            import duckdb
            with open_archive_db(str(arsiv), read_only=True) as db:
                if "erisim_hafizasi" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
                    for name, feed in db.execute("SELECT name, feed_url FROM erisim_hafizasi WHERE feed_url IS NOT NULL "
                                                 "AND last_ok IS NOT NULL").fetchall():
                        out[name] = feed
        except Exception:  # noqa: BLE001 — hafıza okunamazsa onarım yine çalışır
            pass
    return out


_BILINEN = None


def _bilinen():
    global _BILINEN
    if _BILINEN is None:
        _BILINEN = bilinen_iyi()
    return _BILINEN


def sifirla():
    global _BILINEN
    _BILINEN = None


def alternatifler(source, ilk, bilinen=None):
    """(yol, kaynak kopyası) üretir. Sıra: ucuz ve olası olandan pahalıya. Tekrarlı deneme üretilmez."""
    hata = str(ilk.get("error") or ilk.get("status") or "")
    ana = source["homepage"]
    host = _host(ana)
    gorulen = set()

    def yeni(yol, **degisen):
        k = {**source, **degisen}
        imza = (k["homepage"], k.get("feed_url"))
        if imza in gorulen:
            return None
        gorulen.add(imza)
        return yol, k

    gorulen.add((ana, source.get("feed_url")))
    if GECICI.search(hata):
        gorulen.discard((ana, source.get("feed_url")))
        r = yeni("gecici_yeniden")
        if r:
            yield r
    bilinen = _bilinen() if bilinen is None else bilinen
    mem = bilinen.get(source["name"])
    if mem and mem != source.get("feed_url"):
        r = yeni("bilinen_iyi", feed_url=mem, _robots_kontrol=True)
        if r:
            yield r
    if source.get("feed_url"):
        r = yeni("kesif", feed_url=None)
        if r:
            yield r
    tasinma = re.search(r"Redirect outside approved publisher: (https://[^\s)\"']+)", hata)
    if tasinma:
        # Yayıncının kendi kalıcı yönlendirmesi: kaynak taşınmış. Yeni adres bu çalışmada okunur ve kayıt önerilir.
        hedef = tasinma.group(1)
        r = yeni("tasinmis", homepage=hedef, feed_url=None)
        if r:
            yield r
    hostlar = [host]
    if AD_SORUNU.search(hata) or (tasinma and _host(tasinma.group(1)) == _www(host)):
        alt = _www(host)
        # Ana ad ağ/TLS düzeyinde düşmüş: onun yolları denenmez, deneme hakkı sağlam ada harcanır (USDA AMS, MAFF, ICAR).
        hostlar = [alt]
        r = yeni("alan_adi", homepage=_ana_degistir(ana, alt), feed_url=None)
        if r:
            yield r
    if "robots disallows homepage: robots.txt okundu" in hata:
        return  # gerçek Disallow: site sahibinin kararı; tahmini yol denenmez
    if GECICI.search(hata) and not AD_SORUNU.search(hata):
        return  # sunucu ağ düzeyinde yanıt vermiyor: aynı sunucuda başka yol denemek boşuna yük
    for h in hostlar:
        for yol in AKIS_YOLLARI:
            r = yeni("akis_yolu", homepage=_ana_degistir(ana, h), feed_url=f"https://{h}{yol}", _robots_kontrol=True)
            if r:
                yield r


def onar(source, day, ilk, okuyucu, bilinen=None, uyku=time.sleep, saat=time.monotonic):
    """Onarım zinciri. Başarıda sonuç `onarim` alanı taşır; başarısızlıkta ilk sonuç `onarim_denemeleri` ve `cozum` ile döner."""
    t0 = saat()
    denemeler = []
    for yol, alt in alternatifler(source, ilk, bilinen):
        if len(denemeler) >= EN_COK_DENEME or saat() - t0 > SURE_BUTCESI:
            break
        if yol == "gecici_yeniden":
            uyku(3)
        r = okuyucu(alt, day)
        denemeler.append({"yol": yol, "homepage": alt["homepage"], "feed_url": alt.get("feed_url"), "durum": r["status"],
                          "hata": str(r.get("error") or "")[:120]})
        if r["status"] == "ok" and r.get("items") is not None:
            r["name"] = source["name"]
            r["homepage"] = alt["homepage"]
            r["onarim"] = {"yol": yol, "onceki_hata": str(ilk.get("error") or ilk.get("status"))[:160],
                           "oneri": oneri(source, alt, r, yol), "deneme": len(denemeler)}
            return r
    ilk = dict(ilk)
    ilk.setdefault("name", source["name"])
    ilk["onarim_denemeleri"] = denemeler
    ilk["cozum"] = cozum(ilk)
    return ilk


def oneri(source, alt, sonuc, yol):
    """Kalıcı kayıt düzeltmesi önerisi (uygulanmaz). Geçici hata için öneri yoktur."""
    if yol == "gecici_yeniden":
        return None
    degisiklik = {}
    if alt["homepage"] != source["homepage"]:
        degisiklik["homepage"] = alt["homepage"]
    akis = sonuc.get("feed_url")
    if akis and akis != source.get("feed_url"):
        degisiklik["feed_url"] = akis
    return {"name": source["name"], "degisiklik": degisiklik} if degisiklik else None


# Hata sınıfı (run_ledger.failure_kind) → somut çözüm önerisi. Karar editörün; öneri kanıtsız iddia içermez.
COZUMLER = {
    "robots": "robots.txt bu sayfayı yasaklıyor: site sahibinin kararı. Kurumun resmî API'si, veri portalı ya da "
              "akış alt alanı (feeds., rss.) araştırılmalı; yoksa kaynak kayıttan çıkarılır.",
    "robots_ssl": "robots.txt'ye TLS ile ulaşılamadı. Sertifika süresi dolmuş ya da ad uyuşmuyorsa karşı tarafın "
                  "sorunudur; eksik ara sertifikaysa certs/intermediates.pem'e eklenir (doğrulama kapatılmaz).",
    "robots_zaman_asimi": "robots.txt zaman aşımı: sunucu yabancı IP'lere yanıt vermiyor olabilir. Sunucudan "
                          "(Hetzner) ayrıca denenmeli; orada çalışıyorsa kaynak sunucu kanalına alınır.",
    "robots_baglanti": "Bağlantı karşı taraftan kesiliyor (coğrafi/IP engeli olası). Sunucudan denenmeli.",
    "robots_erisilemez": "Alan adı çözülmüyor: kurumun güncel adresi araştırılmalı (homepage güncellemesi).",
    "robots_yonlendirme": "robots.txt yönlendirmesi https dışına gidiyor; adres elle doğrulanmalı.",
    "http_403": "Sunucu 403 veriyor. Bot doğrulaması (Cloudflare vb.) aşılmaz: kurumun resmî akış adresi, "
                "e-bülten arşivi ya da API'si aranmalı.",
    "http_404": "Adres kaldırılmış: ana sayfadan güncel akış/sayfa bulunup kayıt güncellenmeli.",
    "http_429": "Hız sınırı: istek aralığı açılmalı; kaynak bir sonraki çalışmada kendiliğinden döner.",
    "http_5xx": "Sunucu hatası (geçici olası): üst üste 3 çalışmada sürerse kurum bilgilendirilir.",
    "ssl": "TLS doğrulanamıyor: sertifika karşı tarafta bozuk ya da eksik zincir. Eksik zincirse ara sertifika eklenir.",
    "dns": "Alan adı çözülmüyor: kurumun güncel adresi araştırılmalı.",
    "zaman_asimi": "Zaman aşımı: sunucudan (farklı ağ) denenmeli; yavaş sunucuysa kaynak ayrı, uzun süreli işe alınır.",
    "baglanti": "Bağlantı kesiliyor (IP/coğrafi engel olası): sunucudan denenmeli.",
    "yonlendirme": "Kaynak başka alana taşınmış: yeni alan adı doğrulanıp homepage güncellenmeli.",
    "akis_yok": "Akış bulunamadı ve tahmini yollar da yok. Site haritası haber tarihi taşımıyorsa, HTML liste "
                "ayrıştırıcısı ya da kurumun e-bülten/API kanalı gerekir.",
    "akis_html": "Akış adresi HTML döndürüyor: akış adresi değişmiş; ana sayfadan yeniden keşfedilmeli.",
    "ayristirma": "Akış bozuk: son tam öğeye kadar kurtarma denendi; tamamen bozuksa kurum bilgilendirilir.",
    "yanit_cok_buyuk": "Yanıt çok büyük: akış adresi doğrudan kaydedilmeli (ana sayfa yerine).",
}


def cozum(sonuc):
    from app.run_ledger import failure_kind
    kind = failure_kind({"status": sonuc.get("status"), "error": sonuc.get("error")})
    return {"sinif": kind, "oneri": COZUMLER.get(kind, "Neden sınıflanamadı: erisim_denetimi ile katman katman teşhis edilmeli "
                                                   "(python -m app.erisim_denetimi --ad '<kaynak>').")}


def rapor(sonuclar, gun):
    """Bu çalışmanın onarım raporu: onarılanlar (kayıt önerisiyle), onarılamayanlar (çözüm önerisiyle)."""
    onarilan = [{"ad": r["name"], "yol": r["onarim"]["yol"], "onceki_hata": r["onarim"]["onceki_hata"],
                 "oneri": r["onarim"]["oneri"]} for r in sonuclar if r.get("onarim")]
    cozumsuz = [{"ad": r["name"], "durum": r.get("status"), "hata": str(r.get("error") or "")[:160],
                 "cozum": r.get("cozum"), "denenen": [d["yol"] for d in r.get("onarim_denemeleri") or []]}
                for r in sonuclar if r.get("status") not in ("ok", "sunucuda")]
    return {"tarih": gun, "kaynak": len(sonuclar), "calisan": sum(r.get("status") == "ok" for r in sonuclar),
            "onarilan": onarilan, "cozumsuz": cozumsuz,
            "kayit_onerileri": [o["oneri"] for o in onarilan if o["oneri"]], "kayit_degistirildi": False,
            "publish_enabled": False}


def hafiza_yaz(db, sonuclar, ts):
    """Arşivde kaynak başına son çalışan yol ve ardışık başarı/başarısızlık (data dalında kalıcı). Kayıt değişmez."""
    db.execute(DDL)
    eski = {r[0]: r[1:] for r in db.execute("SELECT name, ok_streak, fail_streak FROM erisim_hafizasi").fetchall()}
    for r in sonuclar:
        ok = r.get("status") == "ok"
        o_s, f_s = eski.get(r["name"], (0, 0))
        o_s, f_s = ((o_s or 0) + 1, 0) if ok else (0, (f_s or 0) + 1)
        if ok:
            db.execute("INSERT OR REPLACE INTO erisim_hafizasi VALUES (?,?,?,?,?,?,?,?,?,?)",
                       [r["name"], r.get("feed_url"), r.get("homepage"), r.get("method") or ("rss" if r.get("feed_url") else None),
                        ts, ts, o_s, f_s, None, (r.get("onarim") or {}).get("yol")])
        elif r["name"] in eski:
            db.execute("UPDATE erisim_hafizasi SET last_try=?, ok_streak=?, fail_streak=?, last_error=? WHERE name=?",
                       [ts, o_s, f_s, str(r.get("error") or r.get("status"))[:200], r["name"]])
        else:
            db.execute("INSERT INTO erisim_hafizasi VALUES (?,?,?,?,?,?,?,?,?,?)",
                       [r["name"], None, None, None, None, ts, o_s, f_s, str(r.get("error") or r.get("status"))[:200], None])
