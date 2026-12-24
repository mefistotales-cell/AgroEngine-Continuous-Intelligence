"""Tarım ve Orman Bakanlığı ve TAGEM kurumsal kaynak ağı: envanter, sunucuda erişim ölçümü ve erişim hafızası.

AgroEngine V7 TOB/TAGEM derin erişim talimatı (13 Aralık 2026). Yeni motor değildir: istekler kayıt hattının
araçlarıyla yapılır (`source_intake.fetch`, `source_intake.fetch_robots`, `robots_gate`), bağlantı grupları
`kaynak_kesfi.gruplar` ile çıkarılır. Bu modül belge indirmez, yalnız belge bağlantılarını keşfeder; PDF'leri
`app.tob_belge` (aşama 2: Docling, mevcut `science_fulltext` yapısıyla) işler.

Kaynaklar:
  - `config/tob_kurumlari.json`: merkez, TAGEM, TEPGE, genel müdürlükler, bağlı ve ilgili kuruluşlar.
  - 81 İl Tarım ve Orman Müdürlüğü: `config/il_merkezleri.json` + adres kuralı `https://{slug}.tarimorman.gov.tr/`.

Her kaynak için (robots izniyle; kaynak başına en çok 1 + len(kesif_yollari) sayfa):
  1. robots.txt (RFC 9309). Yasaksa istek gönderilmez, neden yazılır; 30 gün sonra yeniden bakılır.
  2. Ana sayfa ve keşif yolları okunur. Hata kök nedene sınıflanır (§3): dns, ssl, http_403/404/429/5xx,
     zaman_asimi, adres_degisti (onaylı alan adı dışına yönlenme), javascript_icerik, sharepoint, kodlama.
  3. Bağlantılardan: belge bağlantıları (uzantı ya da /Belgeler/), ilçe sayfaları, alt birimler (araştırma
     portalında ilk yol bölümü), site haritaları (robots), haber/duyuru grupları.
  4. Erişim profili (§8) güncellenir: başarılı yöntem, son başarı, son hata, başarı oranı, belge sayısı, benzersiz
     belge, hata nedeni, ortalama süre, sonraki deneme.

Sunucu sınırları (4 GB / 4 CPU, §9): küçük parti (varsayılan 15 kaynak), toplam süre bütçesi, süreç bellek sınırı
(RLIMIT_AS), sıralı istek. Profil her kaynaktan sonra yazılır: yarıda kesilen çalışma bir sonraki döngüde kalan
kaynaklardan sürer (sonraki_deneme en eski olan önce). Belge bağlantısı tekildir (URL); aynı belge yeniden sayılmaz.

Okuma protokolü (14 Aralık 2026, `okuma_protokolu`): aynı alan adına en çok saniyede bir istek (kibar aralık);
SharePoint ile kurulmuş siteler (il müdürlükleri, araştırma portalı) bağlantı içeriyorsa okunmuş sayılır, yalnız
bağlantısız SharePoint kabuğu `sharepoint` nedeniyle kaydedilir; okunan sayfadaki yayın, istatistik, brifing, rapor ve
tarım takvimi gibi bağlantılar (anahtar sözcüklerle) ikinci katmanda, kaynak başına en çok `derin_sayfa_siniri` sayfa
okunur; robots izinli sunucudaki doğrulanmış belgeler (`dogrudan_belgeler`) kuyruğa doğrudan eklenir; robots yasağı,
403, TLS ve zaman aşımı nedeniyle okunamayan değerli sayfalar `tarayici-indirme-listesi.json` dosyasına yazılır
(kutudaki tarayıcıyla tek tek indirilmek üzere; sunucu tarayıcısı bu adreslere istek göndermez).

Engel aşılmaz: robots yasağı, kimlik doğrulama, CAPTCHA, 403 olduğu gibi kaydedilir; SSL doğrulaması kapatılmaz;
tarayıcı taklidi yoktur. Başarısız kaynak başarı sayılmaz. Hedefler (§10) geliştirme hedefidir; rapor ölçülen değeri
yanına yazar, ölçülmeyen alan "olculmedi" kalır.

    python -m app.tob_envanter CIKTI --durum DURUM/tob-erisim.sqlite3 [--parti 15] [--butce-sn 900] [--son DAMGA]
    python -m app.tob_envanter --envanter      # yalnız envanteri yaz (istek yok)
"""
import argparse
import hashlib
import json
import re
import sqlite3
import time
import unicodedata
import urllib.parse
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from app.yanit import birlestir

ROOT = Path(__file__).resolve().parents[1]
YAPILANDIRMA = ROOT / "config" / "tob_kurumlari.json"
ILLER = ROOT / "config" / "il_merkezleri.json"
PARTI = 15
BUTCE_SN = 900
V2_KATMAN = "Kaynak keşfi"
BELLEK_SINIRI = 1_500_000_000  # bayt; 4 GB sunucuda döngünün geri kalanına yer bırakır
ARALIK_SAAT = 1  # sürekli döngü (#425): saatte bir küçük parti; kurum başına bekleme süreleri ayrıca geçerli
BELGE_ORNEK = 20  # raporda kaynak başına en çok örnek belge
KUYRUK_SINIRI = 5000  # raporda değil; kuyruk dosyasında
ISTEK_ARALIGI_SN = 1.0  # aynı alan adına iki istek arası en az süre (kibar aralık)
SHAREPOINT_EN_AZ_BAGLANTI = 5  # bundan az bağlantılı SharePoint sayfası 'sharepoint' (içerik yok) sayılır
DERIN_SAYFA_SINIRI = 6  # kaynak başına ikinci katmanda okunan en çok sayfa
TARAYICI_NEDENLERI = ("robots_yasagi", "robots_erisilemez", "http_403", "ssl", "zaman_asimi", "javascript_icerik")

_TR = str.maketrans({"ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u"})


def slug(ad):
    """'Kahramanmaraş' → 'kahramanmaras', 'İzmir' → 'izmir', 'Iğdır' → 'igdir'. Türkçe büyük harf kuralıyla küçültülür."""
    s = ad.replace("İ", "i").replace("I", "ı").lower().translate(_TR)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s)


def yapilandirma(yol=YAPILANDIRMA):
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def protokol(c=None):
    """Okuma protokolü ayarları; yapılandırmada yoksa modül varsayılanları."""
    p = dict((c or {}).get("okuma_protokolu") or {})
    p.setdefault("istek_araligi_sn", ISTEK_ARALIGI_SN)
    p.setdefault("sharepoint_en_az_baglanti", SHAREPOINT_EN_AZ_BAGLANTI)
    p.setdefault("derin_sayfa_siniri", DERIN_SAYFA_SINIRI)
    p.setdefault("derin_anahtar_sozcukler", [])
    p.setdefault("derin_haric_sozcukler", [])
    p.setdefault("dogrudan_belgeler", [])
    p.setdefault("tarayici_belgeleri", [])
    return p


class Nazik:
    """Alan adı başına kibar aralık: aynı alan adına iki istek arasında en az `aralik` saniye beklenir.
    Saat ve uyku dışarıdan verilebilir (test)."""

    def __init__(self, aralik=ISTEK_ARALIGI_SN, saat=time.monotonic, uyku=time.sleep):
        self.aralik, self.saat, self.uyku, self.son = float(aralik), saat, uyku, {}

    def bekle(self, url):
        host = (urllib.parse.urlsplit(url).hostname or "").lower()
        simdi = self.saat()
        kalan = self.son.get(host, -1e18) + self.aralik - simdi
        if kalan > 0:
            self.uyku(kalan)
            simdi += kalan
        self.son[host] = simdi

    def sar(self, f):
        def sarili(url, *a, **k):
            self.bekle(url)
            return f(url, *a, **k)
        return sarili


def envanter(c=None, iller=None):
    """Kurumlar + 81 il müdürlüğü. Her kayıt: id, ad, tur, ust, il_plaka, il, adresler, kesif_adresleri,
    belge_kokleri, bilinen_erisim, adres_dogrulandi."""
    c = c or yapilandirma()
    iller = iller if iller is not None else json.loads(ILLER.read_text(encoding="utf-8"))["iller"]
    out = []
    for k in c["kurumlar"]:
        if not k["adresler"]:
            continue
        out.append({"id": k["id"], "ad": k["ad"], "tur": k["tur"], "ust": k["ust"], "il_plaka": None, "il": None,
                    "adresler": k["adresler"], "kesif_adresleri": [], "belge_kokleri": k["belge_kokleri"],
                    "bilinen_erisim": k["bilinen_erisim"],
                    "adres_dogrulandi": k["bilinen_erisim"] in ("liste_okunabilir", "robots_yasagi")})
    im = c["il_mudurlugu"]
    ok = set(im["sunucu_olcumu_ok"])
    for il in sorted(iller, key=lambda x: x["plaka"]):
        s = im["slug_istisnalari"].get(il["ad"], slug(il["ad"]))
        ana = im["adres_kurali"].format(slug=s)
        out.append({"id": f"il-{il['plaka']:02d}", "ad": f"{il['ad']} İl Tarım ve Orman Müdürlüğü", "tur": "il_mudurlugu",
                    "ust": "tob", "il_plaka": il["plaka"], "il": il["ad"], "adresler": [ana],
                    "kesif_adresleri": [ana + y for y in im["kesif_yollari"]], "belge_kokleri": [],
                    "bilinen_erisim": "liste_okunabilir" if il["ad"] in ok else "olculmedi", "adres_dogrulandi": il["ad"] in ok})
    return out


# ---------- erişim hafızası (§8) ----------
DDL = """
CREATE TABLE IF NOT EXISTS profil(
  id TEXT PRIMARY KEY, ad TEXT, tur TEXT, il TEXT, yontem TEXT, son_basari TEXT, son_hata TEXT, son_deneme TEXT,
  deneme INTEGER DEFAULT 0, basari INTEGER DEFAULT 0, ardisik_hata INTEGER DEFAULT 0, hata_nedeni TEXT, hata_ayrinti TEXT,
  toplam_sn REAL DEFAULT 0, belge INTEGER DEFAULT 0, sonraki_deneme TEXT, son_ozet TEXT);
CREATE TABLE IF NOT EXISTS belge(
  url TEXT PRIMARY KEY, kaynak_id TEXT, il TEXT, uzanti TEXT, metin TEXT, ilk_gorulme TEXT, sayfa_sha256 TEXT);
CREATE TABLE IF NOT EXISTS yerel(
  url TEXT PRIMARY KEY, kaynak_id TEXT, il TEXT, kategori TEXT, metin TEXT, ilk_gorulme TEXT);
CREATE TABLE IF NOT EXISTS sayfa(
  url TEXT PRIMARY KEY, kaynak_id TEXT, etag TEXT, sha256 TEXT, son_okuma TEXT, degisti INTEGER);
"""


def baglan(yol):
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(yol))
    db.executescript(DDL)
    return db


def sonraki(simdi, basarili, neden, ardisik):
    """Başarı: 7 gün. Robots yasağı: 30 gün (izin değişirse görülür). Diğer hata: 1, 2, 4, … en çok 30 gün."""
    if basarili:
        return simdi + timedelta(days=7)
    if neden == "robots_yasagi":
        return simdi + timedelta(days=30)
    return simdi + timedelta(days=min(30, 2 ** max(0, ardisik - 1)))


# Editör kararı (13 Aralık 2026): #419 kabul ölçütleri için araştırma enstitüleri, *.tarimorman.gov.tr alt alan adları,
# istatistik sitesi ve Bakanlık ana sitesi (robots durumu) sıranın başına alınır. Robots ve hız sınırları değişmez.
ONCELIKLI_TUR = {"enstitu": 0, "alt_alan_adi": 1, "istatistik": 1, "bakanlik": 2}


def sira(db, env, simdi, parti):
    """Zamanı gelen kaynaklar: önce öncelikli türler (enstitü, alt alan adı, istatistik, ana site), sonra hiç denenmemiş
    ve en eski 'sonraki_deneme' (yarıda kalan çalışma buradan sürer)."""
    p = {r[0]: r[1] for r in db.execute("SELECT id, sonraki_deneme FROM profil")}
    gelen = [k for k in env if not p.get(k["id"]) or p[k["id"]] <= simdi.isoformat()]
    return sorted(gelen, key=lambda k: (ONCELIKLI_TUR.get(k.get("tur"), 9), p.get(k["id"]) or "", k["id"]))[:parti]


# ---------- tek kaynak ölçümü ----------
HREF = re.compile(r"<a\b[^>]*?href\s*=\s*[\"']([^\"'#]+)[\"'][^>]*>(.*?)</a>", re.I | re.S)
ETIKET = re.compile(r"<[^>]+>")
ILCE = re.compile(r"il[çc]e", re.I)


def _karsiliklar():
    try:
        return yapilandirma().get("alan_adi_karsiliklari", {})
    except (OSError, ValueError):
        return {}


KARSILIK = _karsiliklar()


def adres_duzelt(u, esler=None):
    """Eski alan adı → yeni (arastirma.tarim.gov.tr → arastirma.tarimorman.gov.tr); resmî .gov.tr adresinde http ve
    http://…:80 → https (port silinir); yoldaki boşluk ve Türkçe karakterler yüzde-kodlanır. Başka adres olduğu gibi
    döner (http kalır, sonra elenir)."""
    esler = KARSILIK if esler is None else esler
    p = urllib.parse.urlsplit(u)
    host = (p.hostname or "").lower()
    yeni = esler.get(host, host)
    if yeni == host and host.endswith(".tarim.gov.tr"):  # eski alan adı (ör. site haritasındaki konya.tarim.gov.tr)
        yeni = host[: -len(".tarim.gov.tr")] + ".tarimorman.gov.tr"
    yol = urllib.parse.quote(p.path, safe="/:@!$&'()*+,;=-._~%") if p.scheme in ("http", "https") else p.path
    degisti = (yeni != host) or (yol != p.path) or (p.scheme == "http" and yeni.endswith(".gov.tr")) or (p.port in (80, 443))
    if p.scheme in ("http", "https") and degisti:
        sema = "https" if (yeni != host or yeni.endswith(".gov.tr") or p.port in (80, 443)) else p.scheme
        netloc = yeni if p.port in (None, 80, 443) else f"{yeni}:{p.port}"
        return urllib.parse.urlunsplit((sema, netloc, yol, p.query, ""))
    return u


def baglantilar(govde, taban):
    out = []
    for h, metin in HREF.findall(govde):
        u = adres_duzelt(birlestir(taban, h.strip()))
        if urllib.parse.urlsplit(u).scheme == "https":
            out.append((u, re.sub(r"\s+", " ", ETIKET.sub(" ", metin)).strip()[:200]))
    return out


def belge_mi(url, uzantilar):
    yol = urllib.parse.urlsplit(url).path
    if not yol or yol.endswith("/"):
        return None
    son = yol.rsplit(".", 1)[-1].lower() if "." in yol.rsplit("/", 1)[-1] else ""
    if son in uzantilar:
        return son
    yol_k = yol.lower()
    if any(x in yol_k for x in ("/belgeler/", "/belgelerarsiv/", "/siteassets/", "/api/file/")):
        return son or "belge"
    return None


def neden(e):
    """Hata kök nedeni (§3). İstisna metninden; tahmin yok, eşleşmezse 'diger'."""
    m = f"{type(e).__name__}: {e}"
    kod = getattr(e, "code", None)
    k0 = m.lower()
    # Ajan vekil sunucusunun reddi (CONNECT 403, "Tunnel connection failed") ve bağlantı sıfırlaması ortamın ağ
    # kısıtlamasıdır, kurum hatası sayılmaz (#419 §5). Gerçek ölçüm sunucuda yapılır.
    if "tunnel connection failed" in k0 or "proxyerror" in k0 or ("proxy" in k0 and "403" in k0) or "reset" in k0:
        return "ortam_ag_kisitlamasi"
    if isinstance(kod, int):
        return f"http_{kod}" if kod in (403, 404, 429) else ("http_5xx" if kod >= 500 else f"http_{kod}")
    k = m.lower()
    for anahtar, sinif in (("certificate", "ssl"), ("ssl", "ssl"), ("name or service", "dns"), ("getaddrinfo", "dns"),
                           ("nodename", "dns"), ("timed out", "zaman_asimi"), ("timeout", "zaman_asimi"),
                           ("outside approved", "adres_degisti"), ("unapproved", "adres_degisti"),
                           ("codec", "kodlama"), ("refused", "baglanti_reddi")):
        if anahtar in k:
            return sinif
    return "diger"


def sharepoint_mi(govde):
    k = govde[:200_000].lower()
    return "_layouts/" in k or "sharepoint" in k


def icerik_sinifi(govde, baglanti_sayisi, sp_esik=SHAREPOINT_EN_AZ_BAGLANTI):
    """Sayfa okundu ama içerik yoksa nedeni: bağlantısız SharePoint kabuğu ya da JavaScript ile yüklenen içerik.
    SharePoint ile kurulmuş ama bağlantı içeren sayfa (il müdürlükleri, araştırma portalı) okunmuş sayılır: 13–14 Aralık
    sunucu ölçümünde 96 kaynak yalnız _layouts stil bağlantısı yüzünden başarısız sayılmıştı."""
    k = govde[:200_000].lower()
    if sharepoint_mi(govde) and baglanti_sayisi < sp_esik:
        return "sharepoint"
    if baglanti_sayisi < 5 and k.count("<script") >= 3:
        return "javascript_icerik"
    return None


LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.I)
HARITA_SINIRI = 3  # kaynak başına okunan site haritası (dizin dahil)


def yerel_kategori(metin, sozluk):
    """Bağlantı metninin il düzeyi bilgi kategorisi (§6); eşleşmezse None. İlk eşleşen kategori."""
    k = metin.replace("İ", "i").replace("I", "ı").lower()
    return next((kat for kat, sozcukler in sozluk.items() if any(x.lower() in k for x in sozcukler)), None)


def site_haritasi(haritalar, fetch, rp, agent, hosts, uzantilar):
    """robots.txt'de ilan edilen site haritalarından belge adresleri (§3). Yalnız aynı kurumun alan adı ve robots izni;
    en çok HARITA_SINIRI dosya. Döner: (belgeler, özet)."""
    kuyruk, okunan, belgeler, adres = [adres_duzelt(h) for h in haritalar], 0, [], 0
    ozet = {"ilan": len(haritalar), "okunan": 0, "adres": 0, "hata": None}
    while kuyruk and okunan < HARITA_SINIRI:
        h = kuyruk.pop(0)
        if urllib.parse.urlsplit(h).hostname not in hosts or not rp.can_fetch(agent, h):
            continue
        try:
            raw, _ = fetch(h, hosts, accept="application/xml,text/xml;q=0.9,*/*;q=0.5", truncate=True)
        except Exception as e:  # noqa: BLE001
            ozet["hata"] = f"{neden(e)}: {str(e)[:100]}"
            continue
        okunan += 1
        govde = raw.decode("utf-8", "replace")
        locs = [adres_duzelt(u) for u in LOC.findall(govde)]
        if "<sitemapindex" in govde[:2000].lower():
            kuyruk += [u for u in locs if u not in kuyruk]
            continue
        adres += len(locs)
        for u in locs:
            uz = belge_mi(u, uzantilar)
            if uz and urllib.parse.urlsplit(u).hostname in hosts:
                belgeler.append({"url": u, "uzanti": uz, "metin": urllib.parse.unquote(urllib.parse.urlsplit(u).path.rsplit("/", 1)[-1])[:200],
                                 "sayfa_sha256": None})
    ozet.update(okunan=okunan, adres=adres)
    return belgeler, ozet


def _kucuk(m):
    return m.replace("İ", "i").replace("I", "ı").lower()


def derin_adaylar(bag, hosts, uzantilar, anahtar, haric, gorulen, sinir):
    """Okunan sayfanın aynı kurum alan adındaki bağlantılarından ikinci katman adayları: bağlantı metni ya da adres
    yolu anahtar sözcük içerir, hariç sözcük içermez, belge değildir, daha önce görülmemiştir. Sıra sayfadaki sıradır."""
    out = []
    if not anahtar or sinir <= 0:
        return out
    for u, metin in bag:
        if len(out) >= sinir:
            break
        p = urllib.parse.urlsplit(u)
        if p.hostname not in hosts or u in gorulen or belge_mi(u, uzantilar) or "/_layouts/" in p.path:
            continue
        hedef = _kucuk(metin + " " + urllib.parse.unquote(p.path).replace("-", " "))
        if any(_kucuk(h) in hedef for h in haric) or not any(_kucuk(a) in hedef for a in anahtar):
            continue
        out.append(u)
        gorulen.add(u)
    return out


def olc(kaynak, fetch, robots_for, accept, agent, uzantilar, simdi, yerel_sozluk=None, pro=None):
    """Bir kaynağın erişim ölçümü. Döner: sonuç sözlüğü (istisna fırlatmaz)."""
    from app import kaynak_kesfi as kk
    t0 = time.monotonic()
    ana = kaynak["adresler"][0]
    host = urllib.parse.urlsplit(ana).hostname
    hosts = {host, host.removeprefix("www."), "www." + host.removeprefix("www.")}
    r = {"id": kaynak["id"], "ad": kaynak["ad"], "tur": kaynak["tur"], "il": kaynak["il"], "ana": ana,
         "sayfalar": [], "belgeler": [], "ilce": [], "yerel": [], "alt_birimler": [], "site_haritalari": [], "gruplar": []}
    try:
        rp = robots_for(f"https://{host}/robots.txt")
    except Exception as e:  # noqa: BLE001
        r.update(basarili=False, neden=neden(e), ayrinti=f"robots: {str(e)[:160]}", sn=round(time.monotonic() - t0, 2))
        return r
    r["site_haritalari"] = list(rp.site_maps() or [])[:10] if hasattr(rp, "site_maps") else []
    okunan, gruplar = 0, Counter()
    pro = pro or protokol()
    kuyruk = [(a, 0) for a in [*kaynak["adresler"], *kaynak.get("kesif_adresleri", [])]]
    gorulen = {a for a, _ in kuyruk}
    derin_kalan = int(pro["derin_sayfa_siniri"])
    r["derin_sayfa"] = 0
    while kuyruk:
        adres, katman = kuyruk.pop(0)
        s = {"adres": adres, "robots": rp.can_fetch(agent, adres), "katman": katman}
        r["sayfalar"].append(s)
        if not s["robots"]:
            sebep = str(getattr(rp, "reason", ""))
            # Gerçek yasak (robots.txt okundu) ile okunamayan robots.txt (RFC 9309: erişilemezse tümü yasak) ayrılır:
            # ikincisi ağ sorunudur, 30 gün beklemez; ikisinde de istek gönderilmez.
            s["neden"] = "robots_yasagi" if kk.GERCEK_YASAK in sebep else "robots_erisilemez"
            s["ayrinti"] = sebep[:160]
            continue
        try:
            raw, son = fetch(adres, hosts, accept=accept, truncate=True)
        except Exception as e:  # noqa: BLE001
            s["neden"], s["ayrinti"] = neden(e), str(e)[:160]
            continue
        try:
            govde = raw.decode("utf-8")
        except UnicodeDecodeError:
            govde = raw.decode("windows-1254", "replace")
            s["kodlama"] = "windows-1254"
        s.update(bayt=len(raw), sha256=hashlib.sha256(raw).hexdigest(), son=son)
        bag = baglantilar(govde, son)
        s["baglanti"] = len(bag)
        if sharepoint_mi(govde):
            s["platform"] = "sharepoint"
        ic = icerik_sinifi(govde, len(bag), pro["sharepoint_en_az_baglanti"])
        if ic:
            s["neden"] = ic
            continue
        okunan += 1
        if katman:
            r["derin_sayfa"] += 1
        if katman == 0 and derin_kalan > 0:
            yeni = derin_adaylar(bag, hosts, uzantilar, pro["derin_anahtar_sozcukler"], pro["derin_haric_sozcukler"],
                                 gorulen, derin_kalan)
            derin_kalan -= len(yeni)
            kuyruk += [(u, 1) for u in yeni]
        for u, metin in bag:
            uz = belge_mi(u, uzantilar)
            if uz:
                r["belgeler"].append({"url": u, "uzanti": uz, "metin": metin, "sayfa_sha256": s["sha256"]})
            elif urllib.parse.urlsplit(u).hostname in hosts:
                if ILCE.search(metin):
                    r["ilce"].append({"url": u, "metin": metin})
                kat = yerel_kategori(metin, yerel_sozluk) if yerel_sozluk and metin else None
                if kat:
                    r["yerel"].append({"url": u, "kategori": kat, "metin": metin})
        for k, v in kk.gruplar(govde, son, hosts).items():
            gruplar[k] += len(v)
        if kaynak["tur"] == "arastirma_portali":
            bolumler = {urllib.parse.urlsplit(u).path.strip("/").split("/")[0] for u, _ in bag
                        if urllib.parse.urlsplit(u).hostname in hosts}
            r["alt_birimler"] = sorted(b for b in bolumler if b and "." not in b)
    if okunan and r["site_haritalari"]:
        hb, r["site_haritasi"] = site_haritasi(r["site_haritalari"], fetch, rp, agent, hosts, uzantilar)
        r["belgeler"] += hb
    tekil = {}
    for b in r["belgeler"]:
        tekil.setdefault(b["url"], b)
    r["belgeler"] = list(tekil.values())
    r["ilce"] = list({i["url"]: i for i in r["ilce"]}.values())[:100]
    r["yerel"] = list({i["url"]: i for i in r["yerel"]}.values())[:300]
    r["gruplar"] = [{"onek": k, "baglanti": n} for k, n in gruplar.most_common(8)]
    r["tarayici"] = [{"url": s["adres"], "neden": s["neden"], "ayrinti": s.get("ayrinti")} for s in r["sayfalar"]
                     if s.get("neden") in TARAYICI_NEDENLERI]
    nedenler = [s["neden"] for s in r["sayfalar"] if s.get("neden")]
    r["basarili"] = okunan > 0
    r["yontem"] = "html_sayfa" if okunan else None
    r["neden"] = None if okunan else (Counter(nedenler).most_common(1)[0][0] if nedenler else "diger")
    r["ayrinti"] = None if okunan else next((s.get("ayrinti") for s in r["sayfalar"] if s.get("ayrinti")), None)
    r["sn"] = round(time.monotonic() - t0, 2)
    return r


def kaydet(db, k, r, simdi):
    ts = simdi.isoformat(timespec="seconds")
    eski = db.execute("SELECT ardisik_hata FROM profil WHERE id=?", (k["id"],)).fetchone()
    ardisik = 0 if r["basarili"] else (eski[0] if eski else 0) + 1
    yeni = 0
    for b in r["belgeler"]:
        yeni += db.execute("INSERT OR IGNORE INTO belge VALUES (?,?,?,?,?,?,?)",
                           (b["url"], k["id"], k["il"], b["uzanti"], b["metin"], ts, b["sayfa_sha256"])).rowcount
    for y in r["yerel"]:
        db.execute("INSERT OR IGNORE INTO yerel VALUES (?,?,?,?,?,?)", (y["url"], k["id"], k["il"], y["kategori"], y["metin"], ts))
    for s in r["sayfalar"]:
        if s.get("sha256"):
            o = db.execute("SELECT sha256 FROM sayfa WHERE url=?", (s["adres"],)).fetchone()
            s["degisti"] = (o is None) or o[0] != s["sha256"]
            db.execute("INSERT OR REPLACE INTO sayfa VALUES (?,?,?,?,?,?)",
                       (s["adres"], k["id"], None, s["sha256"], ts, int(s["degisti"])))
    ozet = {x: r[x] for x in ("alt_birimler", "site_haritalari", "gruplar")}
    ozet["site_haritasi"] = r.get("site_haritasi")
    ozet["ilce"] = len(r["ilce"])
    db.execute("""INSERT INTO profil(id, ad, tur, il, deneme) VALUES (?,?,?,?,0) ON CONFLICT(id) DO NOTHING""",
               (k["id"], k["ad"], k["tur"], k["il"]))
    db.execute("""UPDATE profil SET deneme=deneme+1, basari=basari+?, ardisik_hata=?, son_deneme=?,
                  son_basari=CASE WHEN ? THEN ? ELSE son_basari END, son_hata=CASE WHEN ? THEN son_hata ELSE ? END,
                  yontem=COALESCE(?, yontem), hata_nedeni=?, hata_ayrinti=?, toplam_sn=toplam_sn+?,
                  belge=(SELECT count(*) FROM belge WHERE kaynak_id=?), sonraki_deneme=?, son_ozet=? WHERE id=?""",
               (int(r["basarili"]), ardisik, ts, r["basarili"], ts, r["basarili"], ts, r["yontem"], r["neden"],
                (r["ayrinti"] or "")[:200] or None, r["sn"], k["id"],
                sonraki(simdi, r["basarili"], r["neden"], ardisik).isoformat(timespec="seconds"),
                json.dumps(ozet, ensure_ascii=False), k["id"]))
    db.commit()
    return yeni


# ---------- rapor (§13) ----------
def pilot_eslesme(db, pilotlar, sinir=10):
    """Keşfedilen belge bağlantılarının bağlantı metnine göre pilotlara aday eşlemesi. Bulgu/ekonomik etki belge
    işlenmeden yazılmaz: 'kanıt gerekli'."""
    rows = db.execute("SELECT url, kaynak_id, il, metin FROM belge").fetchall()
    out = []
    for p in pilotlar:
        kel = [k.lower() for k in p["anahtar_sozcukler"]]
        es = [r for r in rows if any(k in (r[3] or "").replace("İ", "i").lower() for k in kel)]
        out.append({"id": p["id"], "ad": p["ad"], "arastirma_sorusu": p["arastirma_sorusu"], "aday_belge": len(es),
                    "ornekler": [{"url": u, "kaynak_id": s, "il": i, "metin": m} for u, s, i, m in es[:sinir]],
                    "yontem": "kanıt gerekli (belge Docling ile işlenmedi)", "bulgu": "kanıt gerekli",
                    "ekonomik_etki": "kanıt gerekli", "uygulanabilirlik": "kanıt gerekli"})
    return out


OPENALEX = ROOT / "config" / "tob_openalex.json"
IZIN_TASLAGI = ROOT / "docs" / "izin-basvurusu" / "tarim-orman-bakanligi.md"


def kabul(env, okunabilir):
    """#419 kabul ölçütleri için sunucu ölçümü: en az bir kez gerçek içerik okunan enstitü ve Bakanlık alt alan adı
    (www dışındaki *.tarimorman.gov.tr; il müdürlükleri dahil). HTTP 200 tek başına sayılmaz: `basarili` sayfa
    gövdesinin okunduğu ve içerik sınıfının (SharePoint/JavaScript boş sayfa) engel olmadığı durumdur."""
    hosts = {urllib.parse.urlsplit(k["adresler"][0]).hostname for k in okunabilir}
    alt = sorted(h for h in hosts if h and h.endswith(".tarimorman.gov.tr") and h != "www.tarimorman.gov.tr")
    return {"enstitu_okunan": sorted(k["id"] for k in okunabilir if k["tur"] == "enstitu"),
            "alt_alan_adi_okunan": len(alt), "alt_alan_adlari": alt[:30],
            "olcut": "en az 10 enstitü ve en az 3 alt alan adı; PDF ve sayısal veri ölçütleri tob-belge.json → kunye"}


def ana_site(pro):
    """Bakanlık ana sitesi (www.tarimorman.gov.tr): robots yasağı başarı sayılmaz; açık kanallardan gelen yayın sayısı ve
    izin taslağının durumu yazılır."""
    try:
        n = json.loads(OPENALEX.read_text(encoding="utf-8"))["ozet"]["benzersiz_kunye"]
    except (OSError, ValueError, KeyError):
        n = "olculmedi"
    durum = (pro.get("tob") or [None] * 6)[5] or "olculmedi"
    taslak = "izin taslağı hazır" if IZIN_TASLAGI.exists() else "izin taslağı yok"
    return {"durum": durum, "acik_kanal_yayin": n, "izin_taslagi": taslak, "basari_sayilmaz": True,
            "ozet": f"{durum}; açık kanallardan {n} yayın; {taslak}"}


def rapor(db, env, c, calisma, kaynak_sonuclari, durum_yolu):
    import resource
    pro = {r[0]: r for r in db.execute(
        "SELECT id, tur, il, deneme, basari, hata_nedeni, son_basari, belge, toplam_sn, sonraki_deneme, yontem, son_hata, hata_ayrinti FROM profil")}
    il_env = [k for k in env if k["tur"] == "il_mudurlugu"]
    denenen = [k for k in env if k["id"] in pro]
    okunabilir = [k for k in denenen if pro[k["id"]][6]]
    son_okuma_basarili = [k for k in denenen if pro[k["id"]][5] is None and pro[k["id"]][6]]
    # Ortamın ağ kısıtlaması (vekil sunucu reddi, bağlantı sıfırlaması) kurum hatası sayılmaz: payda dışında.
    izinli = [k for k in denenen if pro[k["id"]][5] not in ("robots_yasagi", "ortam_ag_kisitlamasi")]
    belge_say = db.execute("SELECT count(*) FROM belge").fetchone()[0]
    # benzersiz kayıt: aşama 2 (app.tob_belge) tablosu varsa kaynak başına sayısal kayıt
    tekil = {}
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='sayisal'").fetchone():
        tekil = dict(db.execute("SELECT kaynak_id, count(*) FROM sayisal GROUP BY 1").fetchall())
    uz = dict(db.execute("SELECT uzanti, count(*) FROM belge GROUP BY 1 ORDER BY 2 DESC").fetchall())
    il_belge = db.execute("SELECT count(DISTINCT il) FROM belge WHERE il IS NOT NULL").fetchone()[0]
    ru = resource.getrusage(resource.RUSAGE_SELF)
    olcum = {
        "İl müdürlüğü envanteri": len(il_env),
        "TAGEM bağlı birimlerinin keşfi": "olculmedi" if not any(pro.get(k["id"]) for k in env if k["tur"] == "arastirma_portali")
        else "birim listesi doğrulanmadı (yüzde hesaplanamaz)",
        "İzinli ve erişilebilir kurumsal kaynakların okuma başarısı":
            round(100 * len(son_okuma_basarili) / len(izinli), 1) if izinli else "olculmedi",
        "Bilimsel belge keşfi": belge_say,
        "Benzersiz bilimsel belge işleme": "olculmedi",
        "Teknik ve sayısal veri çıkarımı": "olculmedi",
        "Kaynak bağlantısı bulunan kayıtlar": 100.0 if belge_say else "olculmedi",
        "Mükerrer kayıt oranı": 0.0 if belge_say else "olculmedi",
    }
    hedefler = [{**h, "olculen": olcum.get(h["alan"], "olculmedi"), "durum": "geliştirme hedefi"} for h in c["hedefler_30_gun"]]
    hatalar = Counter(pro[k["id"]][5] for k in denenen if pro[k["id"]][5])
    return {
        "calisma": calisma,
        "kurum": {"envanter": len(env), "denenen": len(denenen), "en_az_bir_kez_okunan": len(okunabilir),
                  "son_denemede_okunan": len(son_okuma_basarili), "robots_yasagi": hatalar.get("robots_yasagi", 0),
                  "ortam_ag_kisitlamasi": hatalar.get("ortam_ag_kisitlamasi", 0)},
        "kabul": kabul(env, okunabilir),
        "ana_site": ana_site(pro),
        "il_kapsami": {"envanter": len(il_env), "denenen": sum(1 for k in il_env if k["id"] in pro),
                       "okunan": sum(1 for k in il_env if k in son_okuma_basarili), "belgesi_bulunan_il": il_belge},
        "belge": {"kesfedilen_benzersiz": belge_say, "uzanti": uz, "indirilen": 0, "islenen": 0,
                  "not": "Belge indirme ve Docling işleme app.pdf_tables hattına bırakılır; bu adım yalnız keşfeder."},
        "hatalar": [{"neden": n, "kaynak": s,
                     "ornekler": [{"id": k["id"], "ad": k["ad"], "ayrinti": pro[k["id"]][12]} for k in denenen if pro[k["id"]][5] == n][:5]}
                    for n, s in hatalar.most_common()],
        "hedefler_30_gun": hedefler,
        "pilotlar": pilot_eslesme(db, c["pilotlar"]),
        "kaynaklar": [{"id": r["id"], "ad": r["ad"], "il": r["il"], "basarili": r["basarili"], "neden": r["neden"],
                       "ayrinti": r["ayrinti"], "sn": r["sn"], "belge": len(r["belgeler"]), "ilce": len(r["ilce"]),
                       "alt_birimler": r["alt_birimler"][:30], "site_haritalari": r["site_haritalari"],
                       "gruplar": r["gruplar"]} for r in kaynak_sonuclari],
        "profil": [{"id": i, "tur": p[1], "il": p[2], "deneme": p[3], "basari": p[4],
                    "basari_orani": round(p[4] / p[3], 2) if p[3] else None, "yontem": p[10], "son_basari": p[6],
                    "son_hata": p[11], "hata_nedeni": p[5], "belge": p[7], "benzersiz_kayit": tekil.get(i, 0),
                    "ort_sn": round(p[8] / p[3], 2) if p[3] else None, "sonraki_deneme": p[9]} for i, p in sorted(pro.items())],
        "kaynak_tuketimi": {"cpu_sn": round(ru.ru_utime + ru.ru_stime, 1), "tepe_bellek_mb": round(ru.ru_maxrss / 1024, 1),
                            "durum_dosyasi_kb": round(Path(durum_yolu).stat().st_size / 1024, 1) if Path(durum_yolu).exists() else 0},
        "il_envanteri": il_envanteri(db, il_env, pro),
        "yerel_bilgi": dict(db.execute("SELECT kategori, count(*) FROM yerel GROUP BY 1 ORDER BY 2 DESC").fetchall()),
        "okuma_protokolu": {"istek_araligi_sn": protokol(c)["istek_araligi_sn"],
                            "derin_sayfa_siniri": protokol(c)["derin_sayfa_siniri"],
                            "sharepoint_okunan": sum(1 for r in kaynak_sonuclari if r["basarili"]
                                                     and any(s.get("platform") == "sharepoint" for s in r["sayfalar"]))},
        "publish_enabled": False,
    }


def il_envanteri(db, il_env, pro):
    """81 il için ayrı satır (§6): adres, doğrulama, erişim durumu, belge, ilçe bağlantısı ve yerel bilgi kategorileri.
    Ölçülmemiş il 'olculmedi' kalır."""
    belge = dict(db.execute("SELECT kaynak_id, count(*) FROM belge GROUP BY 1").fetchall())
    yerel = {}
    for kid, kat, n in db.execute("SELECT kaynak_id, kategori, count(*) FROM yerel GROUP BY 1, 2"):
        yerel.setdefault(kid, {})[kat] = n
    ozet = {i: json.loads(o or "{}") for i, o in db.execute("SELECT id, son_ozet FROM profil")}
    out = []
    for k in il_env:
        p = pro.get(k["id"])
        durum = "olculmedi" if not p else ("okundu" if p[5] is None and p[6] else (p[5] or "diger"))
        out.append({"plaka": k["il_plaka"], "il": k["il"], "adres": k["adresler"][0], "adres_dogrulandi": k["adres_dogrulandi"],
                    "durum": durum, "son_basari": p[6] if p else None, "belge": belge.get(k["id"], 0),
                    "ilce_baglantisi": (ozet.get(k["id"]) or {}).get("ilce", 0), "yerel_bilgi": yerel.get(k["id"], {})})
    return out


def dogrudan_belge_ekle(db, belgeler, simdi):
    """Yapılandırmadaki doğrulanmış belge adreslerini (robots izinli sunucuda, ör. cdniys.tarimorman.gov.tr) belge
    tablosuna ekler. İndirme yapılmaz; app.tob_belge indirmeden önce robots.txt'ye yeniden bakar. Döner: yeni kayıt."""
    ts, n = simdi.isoformat(timespec="seconds"), 0
    for b in belgeler:
        uz = b["url"].rsplit(".", 1)[-1].lower() if "." in b["url"].rsplit("/", 1)[-1] else "belge"
        n += db.execute("INSERT OR IGNORE INTO belge VALUES (?,?,?,?,?,?,?)",
                        (b["url"], b["kurum"], None, uz, b["ne"][:200], ts, None)).rowcount
    db.commit()
    return n


def tarayici_listesi_yaz(db, sonuclar, pro, yol, simdi):
    """Sunucu tarayıcısının okumadığı (robots yasağı, 403, TLS, zaman aşımı, JavaScript) sayfalar ve yapılandırmadaki
    değerli belgeler: kutudaki tarayıcıyla tek tek indirilecek liste. Bu adreslere sunucudan istek gönderilmez.
    Önceki listedeki kayıtlar korunur (adres tekil)."""
    eski = {}
    try:
        eski = {x["url"]: x for x in json.loads(Path(yol).read_text(encoding="utf-8")).get("kayitlar", [])}
    except (OSError, ValueError, AttributeError):
        pass
    ts = simdi.isoformat(timespec="seconds")
    for b in pro["tarayici_belgeleri"]:
        eski[b["url"]] = {"url": b["url"], "kurum": b["kurum"], "ne": b["ne"], "neden_onemli": b["neden_onemli"],
                          "engel": b["engel"], "kaynak": "yapilandirma", "son_gorulme": ts}
    for r in sonuclar:
        for x in r.get("tarayici", []):
            o = eski.get(x["url"], {})
            eski[x["url"]] = {"url": x["url"], "kurum": r["id"], "ne": o.get("ne") or r["ad"],
                              "neden_onemli": o.get("neden_onemli") or "kurum sayfası; belge ve tablo bağlantıları burada",
                              "engel": x["neden"], "kaynak": o.get("kaynak") or "sunucu_olcumu", "son_gorulme": ts}
    kayitlar = sorted(eski.values(), key=lambda x: (x["kaynak"] != "yapilandirma", x["kurum"], x["url"]))
    Path(yol).write_text(json.dumps({"ts": ts, "not": "Kutudaki tarayıcıyla insan hızında tek tek indirilecek; "
                                     "sunucu tarayıcısı bu adreslere istek göndermez. publish_enabled false.",
                                     "kayitlar": kayitlar, "publish_enabled": False}, ensure_ascii=False, indent=1))
    # rapora (server-status.json) ilk 100 kayıt; tam liste sunucudaki dosyada
    return {"kayit": len(kayitlar), "engel": dict(Counter(x["engel"] for x in kayitlar)), "kayitlar": kayitlar[:100]}


def kuyruk_yaz(db, yol):
    """Docling hattı için belge kuyruğu (yalnız PDF; ilk görülme sırasıyla, en çok KUYRUK_SINIRI)."""
    rows = db.execute("SELECT url, kaynak_id, il, metin, ilk_gorulme FROM belge WHERE uzanti='pdf' ORDER BY ilk_gorulme, url LIMIT ?",
                      (KUYRUK_SINIRI,)).fetchall()
    Path(yol).write_text(json.dumps([{"url": u, "kaynak_id": k, "il": i, "metin": m, "ilk_gorulme": t} for u, k, i, m, t in rows],
                                    ensure_ascii=False, indent=0))
    return len(rows)


def bellek_siniri(bayt=BELLEK_SINIRI):
    try:
        import resource
        yumusak, sert = resource.getrlimit(resource.RLIMIT_AS)
        if yumusak == resource.RLIM_INFINITY or yumusak > bayt:
            resource.setrlimit(resource.RLIMIT_AS, (bayt, sert))
    except (ImportError, ValueError, OSError):
        pass


def calistir(cikti, durum, parti=PARTI, butce_sn=BUTCE_SN, simdi=None, fetch=None, robots_for=None, c=None, iller=None):
    from app import robots_gate
    from app import source_intake as si
    simdi = simdi or datetime.now(timezone.utc)
    c = c or yapilandirma()
    env = envanter(c, iller)
    pro = protokol(c)
    if fetch is None or robots_for is None:  # gerçek ağ: alan adı başına kibar aralık (robots.txt istekleri dahil)
        nazik = Nazik(pro["istek_araligi_sn"])
        fetch = fetch or nazik.sar(si.fetch)
        robots_for = robots_for or (lambda u: robots_gate.rules_for(u, nazik.sar(si.fetch_robots)))
    db = baglan(durum)
    dogrudan = dogrudan_belge_ekle(db, pro["dogrudan_belgeler"], simdi)
    secilen = sira(db, env, simdi, parti)
    t0, sonuclar, yeni = time.monotonic(), [], 0
    for k in secilen:  # sıralı: kamu sunucularına aynı anda tek istek
        if time.monotonic() - t0 > butce_sn:
            break
        r = olc(k, fetch, robots_for, si.ACCEPT_HTML, si.AGENT, set(c["belge_uzantilari"]), simdi, c.get("yerel_bilgi_sozlugu"), pro)
        yeni += kaydet(db, k, r, simdi)
        sonuclar.append(r)
    calisma = {"ts": simdi.isoformat(timespec="seconds"), "secilen": len(secilen), "olculen": len(sonuclar),
               "yarida_kalan": len(secilen) - len(sonuclar), "yeni_belge": yeni, "dogrudan_belge_eklenen": dogrudan,
               "derin_sayfa": sum(r.get("derin_sayfa", 0) for r in sonuclar), "sure_sn": round(time.monotonic() - t0, 1)}
    out = rapor(db, env, c, calisma, sonuclar, durum)
    Path(cikti).mkdir(parents=True, exist_ok=True)
    out["calisma"]["kuyruk"] = kuyruk_yaz(db, Path(cikti) / "tob-belge-kuyrugu.json")
    out["tarayici_listesi"] = tarayici_listesi_yaz(db, sonuclar, pro, Path(cikti) / "tarayici-indirme-listesi.json", simdi)
    (Path(cikti) / "tob-erisim.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    db.close()
    print(json.dumps({"calisma": out["calisma"], "kurum": out["kurum"], "il": out["il_kapsami"]}, ensure_ascii=False))
    return out


def main(argv=None, simdi=None):
    from app import kaynak_kesfi as kk
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cikti", nargs="?")
    ap.add_argument("--durum", help="erişim hafızası (sqlite)")
    ap.add_argument("--parti", type=int, default=PARTI)
    ap.add_argument("--butce-sn", type=int, default=BUTCE_SN)
    ap.add_argument("--son", help="damga; verilirse en çok ARALIK_SAAT saatte bir çalışır")
    ap.add_argument("--envanter", action="store_true", help="yalnız envanteri yaz (istek göndermez)")
    x = ap.parse_args(argv)
    if x.envanter:
        e = envanter()
        print(json.dumps({"kayit": len(e), "il_mudurlugu": sum(k["tur"] == "il_mudurlugu" for k in e), "envanter": e},
                         ensure_ascii=False, indent=1))
        return e
    if not (x.cikti and x.durum):
        ap.error("CIKTI ve --durum gerekli")
    if x.son:
        try:
            son = datetime.fromisoformat(json.loads(Path(x.son).read_text())["ts"])
            if (simdi or datetime.now(timezone.utc)) - son < timedelta(hours=ARALIK_SAAT):
                print(json.dumps({"atlandi": f"son çalışma {ARALIK_SAAT} saatten yeni"}, ensure_ascii=False))
                return None
        except (OSError, ValueError, KeyError, TypeError):
            pass
    bellek_siniri()
    out = calistir(x.cikti, x.durum, x.parti, x.butce_sn, simdi)
    if x.son:
        kk.damgala(x.son, simdi)
    return out


if __name__ == "__main__":
    main()
