"""Bounded RSS/Atom discovery for registered public publishers."""
import json, re, threading, time, urllib.error, urllib.request, urllib.parse
from html.parser import HTMLParser
from html.entities import name2codepoint
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from defusedxml import ElementTree as ET
from app.research_network import registry,intake
from app.site_memory import canonical,inspect,read_inventory
from app.category_map import classify,classify_topic
from app.konu_kapisi import tarim_basligi
from app.sitemap_intake import discover as discover_sitemap
from app.yanit import birlestir

KNOWN={"USDA NASS":"https://www.nass.usda.gov/rss/news.xml","FAOSTAT":"https://www.fao.org/feeds/fao-newsroom-rss",
       # TCMB resmî Atom akışı (Alt menü > RSS; 13 Ara 2026): veri yayın takvimi (enflasyon, ödemeler dengesi, anketler).
       # Tarihler Türkçe ("11 Ara 2026"), bağlantılar http:// → turkce_tarih ve kendi_https.
       "TCMB":"https://www.tcmb.gov.tr/wps/wcm/connect/TR/TCMB+TR/Bottom+Menu/Diger/RSS/Veriler"}
AGENT="AgroEngineResearch"
class Links(HTMLParser):
    def __init__(self):super().__init__();self.feeds=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="link" and "alternate" in a.get("rel","").lower().split() and a.get("type","").lower() in ("application/rss+xml","application/atom+xml") and a.get("href"):self.feeds.append(a["href"])
def allowed(url,hosts):
    u=urllib.parse.urlsplit(url)
    return u.scheme=="https" and u.hostname in hosts and not u.username and not u.password and u.port in (None,443)
def https_upgrade(url):
    """http:// yönlendirmesini aynı adresin https:// biçimine çevirir (Aşama 4.1). Bazı sunucular (argentina.gob.ar,
    ers.usda.gov, dergipark DOI) önce http'ye, sonra yine https'e yönlendirir; http'yi hiç açmadan https denenir.
    Kimlik bilgisi taşıyan adres yükseltilmez."""
    u=urllib.parse.urlsplit(url)
    if u.scheme=="http" and not u.username and not u.password and u.port in (None,80):
        return urllib.parse.urlunsplit(("https",u.hostname,u.path,u.query,u.fragment))
    return url
class Redirect(urllib.request.HTTPRedirectHandler):
    def __init__(self,hosts):self.hosts=hosts
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        newurl=https_upgrade(newurl)
        if not allowed(newurl,self.hosts):raise ValueError("Redirect outside approved publisher: "+newurl[:160])
        return super().redirect_request(req,fp,code,msg,headers,newurl)
# Zaman aşımı (sn). 7 sn, yavaş resmî sunucularda (TÜİK, TKDK, La France Agricole) sağlıklı yanıtı kesiyordu;
# Aşama 4.1 erişim denetiminde bu kaynaklar 8-20 sn'de yanıt verdi. 8 işçiyle toplam süre sınırlı kalır.
TIMEOUT=25
ROBOTS_MAX=512_000  # RFC 9309 §2.5: en az 500 KiB ayrıştırılmalı
class RobotsRedirect(urllib.request.HTTPRedirectHandler):
    """RFC 9309 §2.3.1.2: robots.txt yönlendirmeleri alan adı değişse de izlenir (en çok 5). Yalnız https.
    Kurallar yine ilk alan adına uygulanır. Önceden onaylı yayıncı dışına yönlenen robots.txt 'erişilemez' sayılıyor,
    bu da RFC'ye göre 'tümü yasak' kararı verip kaynağı kapatıyordu (All About Feed, CEPEA, Dairy Global, ODEPA)."""
    max_redirections=5
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        newurl=https_upgrade(newurl);u=urllib.parse.urlsplit(newurl)
        if u.scheme!="https" or u.username or u.password:raise ValueError("robots.txt https dışına yönleniyor")
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch_robots(url,retries=2,sleep=None):
    import time
    from app import tls
    u=urllib.parse.urlsplit(url)
    if u.scheme!="https" or u.path!="/robots.txt":raise ValueError("Yalnız https robots.txt")
    opener=urllib.request.build_opener(RobotsRedirect(),tls.handler())
    req=urllib.request.Request(url,headers={"User-Agent":AGENT,"Accept":"text/plain,*/*;q=0.5"})
    pause=sleep or time.sleep
    for attempt in range(retries+1):
        try:
            with opener.open(req,timeout=TIMEOUT) as r:
                return r.read(ROBOTS_MAX),r.url
        except urllib.error.HTTPError:
            raise
        except (TimeoutError,urllib.error.URLError,OSError):
            if attempt>=retries:raise
            pause(1.0*(attempt+1))
# Accept başlığı: başlıksız istek bazı WAF'larda 403 alıyordu (Drovers index.rss: başlıksız 403, başlıkla 200).
# Ajan adı değişmez; tarayıcı taklidi yoktur.
ACCEPT_FEED="application/rss+xml,application/atom+xml,application/xml;q=0.9,text/xml;q=0.9,*/*;q=0.5"
ACCEPT_HTML="text/html,application/xhtml+xml;q=0.9,*/*;q=0.5"
def fetch(url,hosts,accept=ACCEPT_FEED,truncate=False):
    """truncate=True: sınırı aşan gövde hata yerine ilk 2 MB ile döner (ana sayfada akış bağlantısı <head> içindedir;
    Crossref ana sayfası 2 MB'ı aşıyordu ve akış keşfi 'Response too large' ile düşüyordu)."""
    if not allowed(url,hosts):raise ValueError("Unapproved publisher URL")
    from app import tls
    opener=urllib.request.build_opener(Redirect(hosts),tls.handler())
    req=urllib.request.Request(url,headers={"User-Agent":AGENT,"Accept":accept})
    with opener.open(req,timeout=TIMEOUT) as r:
        raw=r.read(2_000_001)
        if len(raw)>2_000_000:
            if not truncate:raise ValueError("Response too large")
            raw=raw[:2_000_000]
        return raw,r.url
TR_AYLAR={"oca":1,"şub":2,"mar":3,"nis":4,"may":5,"haz":6,"tem":7,"ağu":8,"eyl":9,"eki":10,"kas":11,"ara":12}
def turkce_tarih(s):
    """'11 Ara 2026 10:00:00' / '11 Aralık 2026' (TCMB Atom akışları) → ISO gün; saat dilimi yazılmadığı için güven 'orta'.
    Ay adı ya da kısaltması tanınmazsa ya da gün geçersizse None (tahmin yok)."""
    m=re.fullmatch(r"(\d{1,2})\s+([^\W\d_]+)\s+(\d{4})(?:\s+\d{1,2}:\d\d(?::\d\d)?)?",s.strip())
    if not m:return None
    ay=TR_AYLAR.get(m.group(2).replace("İ","i").replace("I","ı").lower()[:3])
    if not ay:return None
    try:return datetime(int(m.group(3)),ay,int(m.group(1))).date().isoformat()
    except ValueError:return None
HAFTA_GUNLERI=("mon","tue","wed","thu","fri","sat","sun")
def ay_gun_tarihi(s):
    """Kaynağın kendisi ay/gün sırası beyan ettiğinde (kayıtta tarih_sirasi: "ay_gun"): 'Sat, 12/12/2026 - 09:47' → '2026-12-12'.
    Tahmin yok: biçim tutmazsa, gün geçersizse ya da yazılı haftanın günü tarihle uyuşmazsa ValueError. Saat dilimi yazılmadığı
    için güven date_info'da 'orta' kalır. Biçim uymayan (RFC 822/ISO) tarih olduğu gibi döner."""
    m=re.fullmatch(r"(?:([A-Za-z]{3})[a-z]*,?\s+)?(\d{1,2})/(\d{1,2})/(\d{4})(?:\s*-?\s*\d{1,2}:\d\d(?::\d\d)?)?",(s or "").strip())
    if not m:return s
    try:d=datetime(int(m.group(4)),int(m.group(2)),int(m.group(3))).date()
    except ValueError:raise ValueError("Ay/gün tarihi geçersiz") from None
    if m.group(1) and m.group(1).lower()!=HAFTA_GUNLERI[d.weekday()]:raise ValueError("Haftanın günü tarihle uyuşmuyor")
    return d.isoformat()
def date_info(s):
    """Yayın tarihi ve güveni. Saat dilimli tarih UTC gününe çevrilir (Türkiye'de gece 00-03 arası yayınlar
    UTC'de önceki gündür; yerel tarih 'gelecek' sayılıp atılmamalı). Saat dilimsiz ya da yalnızca gün → 'orta'."""
    s=(s or "").strip()
    if not s:raise ValueError("Tarih yok")
    try:stamp=datetime.fromisoformat(s.replace("Z","+00:00"))
    except ValueError:
        tr=turkce_tarih(s)
        if tr:return tr,"orta"
        stamp=parsedate_to_datetime(s)
        if stamp is None:raise ValueError("Tarih çözülemedi")
    if stamp.tzinfo is None:
        return stamp.date().isoformat(),"orta"
    if len(s)<=10:return stamp.date().isoformat(),"orta"
    return stamp.astimezone(timezone.utc).date().isoformat(),"yüksek"
def date_value(s):
    return date_info(s)[0]
XML_ENTITIES={"amp","lt","gt","quot","apos"}
def html_entities_to_numeric(raw):
    """XML'de tanımsız HTML adlı varlıklarını (&nbsp; &ccedil; …) sayısal karşılığına çevirir.

    Bazı yayıncılar (ör. TÜSEDAD) RSS içine HTML varlığı koyar; XML ayrıştırıcı "undefined entity" ile reddeder.
    Yalnız html.entities'te bilinen adlar çevrilir; bilinmeyen ad olduğu gibi kalır (ayrıştırma yine dürüstçe başarısız).
    DTD/dış varlık açılmaz: defusedxml korunur.
    """
    def num(m):
        name=m.group(1).decode("ascii")
        code=None if name in XML_ENTITIES else name2codepoint.get(name)
        return b"&#%d;"%code if code is not None else m.group(0)
    return re.sub(rb"&([A-Za-z][A-Za-z0-9]{1,31});",num,raw)
GZIP_LIMIT=10_000_000
def body_kind(raw):
    """Ayrıştırılamayan gövdenin türü (yalnız kayıt için): gerçek nedeni bir sonraki çalışma gösterir (K-001)."""
    b=(raw if isinstance(raw,bytes) else str(raw).encode("utf-8"))[:512].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if not b:return "boş gövde"
    if b.startswith(b"\x1f\x8b"):return "gzip gövde"
    if b.startswith((b"<!doctype html",b"<html",b"<head",b"<body")) or b"<html" in b:return "akış yerine HTML sayfası"
    if b[:1] in (b"{",b"["):return "akış yerine JSON"
    if b.startswith((b"<?xml",b"<rss",b"<feed",b"<rdf")):return "bozuk XML akışı"
    return "tanınmayan gövde"
def feed_root(raw):
    # Bazı sunucular (ör. AHDB /rss, 11 Aralık 2026) belgenin sonuna NUL baytı dolgusu ekler; yalnız sondaki dolgu atılır.
    if isinstance(raw,bytes):
        # İstemeden gzip gönderen sunucu ve baştaki BOM/boşluk (XML bildirimi belgenin ilk baytında olmalı)
        if raw[:2]==b"\x1f\x8b":
            import zlib
            d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(raw,GZIP_LIMIT)
            if d.unconsumed_tail:raise ValueError("Response too large (gzip açılınca)")
        raw=raw.rstrip(b"\x00").lstrip(b"\xef\xbb\xbf \t\r\n")
    try:return ET.fromstring(raw)
    except ET.ParseError as e:
        if "undefined entity" in str(e):
            return ET.fromstring(html_entities_to_numeric(raw if isinstance(raw,bytes) else str(raw).encode("utf-8")))
        cut=truncated_feed(raw)
        if cut is not None:
            try:return ET.fromstring(cut)
            except ET.ParseError:pass
        raise ET.ParseError(f"{body_kind(raw)}: {e}") from e
def truncated_feed(raw):
    """Sonu bozuk akış (kesik gövde, kapanmamış CDATA: MPOB, 13 Aralık 2026): son TAM öğeye kadar alınır, kök etiketler
    kapatılır. Yalnız kurtarma; bozuk öğe uydurulmaz, atılır. Hiç tam öğe yoksa None."""
    if not isinstance(raw,bytes):raw=str(raw).encode("utf-8")
    for end,close in ((b"</item>",b"</channel></rss>"),(b"</entry>",b"</feed>")):
        i=raw.rfind(end)
        if i>0 and (b"<rss" in raw[:4096] or b"<feed" in raw[:4096]):
            return raw[:i+len(end)]+close
    return None
def kendi_https(link,source):
    """Akışta http:// yazılmış bağlantı, kaynağın KENDİ alan adındaysa https'e yükseltilir (TCMB Atom akışları http
    yazar, site https sunar). Başka alan adındaki http bağlantısı olduğu gibi kalır ve intake'te reddedilir."""
    ev=(urllib.parse.urlsplit(source.get("homepage") or "").hostname or "").removeprefix("www.")
    h=(urllib.parse.urlsplit(link).hostname or "").removeprefix("www.")
    return https_upgrade(link) if ev and h==ev else link
def _elenme(e):
    """Elenen maddenin nedeni (app/kaynak_nobeti.py): sessiz yayıncı ile okunamayan akış birbirinden ayrılır."""
    m=str(e)
    if "Outside date window" in m:return "eski"
    if "HTTPS" in m or "Missing url" in m:return "adres"
    if "Tarih" in m or "date" in m.lower() or "tarih" in m:return "tarihsiz"
    return "diğer"
def _say(sayac,neden):
    if sayac is not None:sayac.setdefault("elenen",{})[neden]=sayac.get("elenen",{}).get(neden,0)+1
def parse_feed(raw,source,day,sayac=None,tarihsiz=None):
    """sayac: görülen, alınan ve nedeniyle elenen madde sayıları. tarihsiz: tarihi akışta yazmayan maddeler (link, başlık, özet)."""
    root=feed_root(raw);out=[]
    if sayac is not None:sayac.update(gorulen=0,kabul=0,elenen={})
    if root.tag.split("}")[-1] not in ("rss","feed","RDF"):raise ValueError("Not RSS/Atom")
    for e in list(root.iter()):
        if e.tag.split("}")[-1] not in ("item","entry"):continue
        fields={x.tag.split("}")[-1]:x for x in e}
        def val(k):return "".join(fields[k].itertext()).strip() if k in fields else ""
        if sayac is not None:sayac["gorulen"]+=1
        try:
            link=val("link")
            if "link" in fields and not link:link=fields["link"].get("href","")
            link=kendi_https(link,source)
            stamp=val("published") or val("pubDate") or val("date") or val("issued")
            # Atom'da yayın tarihi isteğe bağlı, güncelleme tarihi zorunludur (RFC 4287 §4.2.15); GOV.UK yalnız onu yazar.
            guncelleme=not stamp and val("updated")
            title=val("title")
            summary=val("description") or val("summary") or val("content")
            if not stamp and not guncelleme:
                if tarihsiz is not None:tarihsiz.append((link,title,summary))
                raise ValueError("Tarih yok")
            item=build_item(source,day,link,title,stamp or guncelleme,summary)
            if item:out.append({**item,"date_confidence":"orta"} if guncelleme else item)
            else:_say(sayac,"konu dışı")
        except (ValueError,TypeError,AttributeError,IndexError) as e:
            _say(sayac,_elenme(e));continue
        if len(out)>=30:break
    if sayac is not None:sayac["kabul"]=len(out)
    return out
TARIHSIZ_SAYFA=5
def tarihi_sayfadan(source,day,maddeler,hosts,sayac=None):
    """Akışında tarih yazmayan yayıncı: haberin kendi sayfasındaki yayın tarihi okunur (en çok TARIHSIZ_SAYFA sayfa, robots izniyle)."""
    from app import liste_okuyucu as lo, robots_gate
    out=[]
    for link,title,summary in maddeler[:TARIHSIZ_SAYFA]:
        try:
            if not allowed(link,hosts) or not robots_gate.rules_for(link,fetch_robots).can_fetch(AGENT,link):continue
            g=fetch(link,hosts,accept=ACCEPT_HTML,truncate=True)[0].decode("utf-8","replace")
            stamp=lo.adres_tarihi(link) or lo.sayfa_tarihi(g) or lo.gorunur_tarih(g)
            item=build_item(source,day,link,title,stamp,summary) if stamp else None
        except Exception as e:
            _say(sayac,"sayfadan "+_elenme(e));continue
        if item:out.append({**item,"date_confidence":"orta"})
    if sayac is not None:sayac["sayfadan"]=len(out);sayac["kabul"]=sayac.get("kabul",0)+len(out)
    return out
EUROSTAT_TARIM=re.compile(r"^(APRO|AACT|AEI|AGR|EF|ORG|TAG\d|FOOD|SDG_02)[A-Z0-9_]*\b")
def build_item(source,day,link,title,stamp,summary):
    """Akış ve API öğesi için ortak yol: süzgeç, sınıflandırma, tarih penceresi (intake). Süzgeçten geçmezse None."""
    # General news feeds contribute only explicitly agricultural headlines.
    if source.get("filter")=="agri_only" and not tarim_basligi(title):return None
    if source.get("filter")=="eurostat_tarim":
        # Eurostat veri seti güncelleme akışı: yalnız tarım veri setleri (kod öneki); başlık kod + veri seti adı
        m=EUROSTAT_TARIM.match(title)
        if not m:return None
        title=f"Eurostat veri güncellemesi: {m.group(0)} — {summary}".strip(" —")
    classification=classify_topic(title,summary,source.get("topics",[]))
    if source.get("tarih_sirasi")=="ay_gun":stamp=ay_gun_tarihi(stamp)
    published,confidence=date_info(stamp)
    item=intake(dict(url=link,publisher=source["name"],title=title,published=published,region=source["region"],topic=classification["topic"],language=source["language"],topic_review_required=True),day)
    item["date_confidence"]=confidence
    return {**item,**classification,**classify(title,summary,source["region"],source.get("topics",[]))}
def _gizle_api_hata(e, gizliler):
    from app import dis_kaynak_erisim
    if isinstance(e, urllib.error.HTTPError):
        return urllib.error.HTTPError(
            dis_kaynak_erisim.gizle(e.url, gizliler), e.code,
            dis_kaynak_erisim.gizle(e.msg, gizliler), e.hdrs, None)
    return RuntimeError(dis_kaynak_erisim.gizle(f"{type(e).__name__}: {e}", gizliler))
_API_LOCK=threading.Lock()
_API_LAST={}
_API_HOST_INTERVAL={"api.openalex.org":0.25}
_API_MAX_ATTEMPTS=3
_API_RETRY_CAP=30.0
def _api_pace(host,sleep=time.sleep,clock=time.monotonic):
    """Aynı API alan adına eşzamanlı 8 işçiyle yığılmayı önler (ör. OpenAlex 429)."""
    interval=_API_HOST_INTERVAL.get(host,0.0)
    if interval<=0:return
    with _API_LOCK:
        now=clock()
        last=_API_LAST.get(host)
        wait=(interval-(now-last)) if last is not None else 0.0
        if wait>0:
            sleep(wait)
            now=clock()
        _API_LAST[host]=now
def _fetch_api(url,hosts,accept,host,fetch_fn=None,sleep=time.sleep,clock=time.monotonic,gizliler=()):
    """API isteği: alan adına göre hız sınırı ve HTTP 429/503 için sınırlı Retry-After geri çekilmesi.
    Günlük kota tükendiyse (Retry-After > 30 sn) döngüyü kilitlemeden hızlı başarısız olur; hata metninden anahtar silinir."""
    from app import dis_kaynak_erisim
    fn=fetch_fn or fetch
    for attempt in range(_API_MAX_ATTEMPTS):
        _api_pace(host,sleep=sleep,clock=clock)
        try:
            return fn(url,hosts,accept=accept)
        except urllib.error.HTTPError as e:
            if e.code in (429,503) and attempt<_API_MAX_ATTEMPTS-1:
                ra=dis_kaynak_erisim.retry_after(e.headers.get("Retry-After") if e.headers is not None else None)
                if ra is not None and ra>_API_RETRY_CAP:
                    raise _gizle_api_hata(urllib.error.HTTPError(e.url,e.code,f"{e.msg} (Retry-After {int(ra)}s > {int(_API_RETRY_CAP)}s)",e.hdrs,None),gizliler) from None
                sleep(ra if ra is not None else min(2**attempt,8))
                continue
            raise _gizle_api_hata(e,gizliler) from None
        except Exception as e:
            raise _gizle_api_hata(e,gizliler) from None
    raise ValueError("API deneme sınırı aşıldı")
def read_api(source,day,hosts):
    """Resmî JSON API kanalı (app.api_kanallari); robots API alan adında denetlenir, engel aşılmaz.
    OpenAlex kanalları tanımlıysa OPENALEX_API_KEY/OPENALEX_MAILTO ve hız sınırını kullanır; anahtar rapora yazılmaz."""
    from app import api_kanallari, dis_kaynak_erisim, robots_gate
    url=api_kanallari.istek(source["api"],day,source)
    host=urllib.parse.urlsplit(url).hostname
    rp=robots_gate.rules_for(url,fetch_robots)
    if not rp.can_fetch(AGENT,url):raise ValueError("robots disallows API: "+rp.reason)
    req_url=dis_kaynak_erisim.openalex_url(url) if host==dis_kaynak_erisim.OPENALEX_HOST else url
    gizliler=[v for v in (dis_kaynak_erisim.anahtar("OPENALEX_API_KEY"),dis_kaynak_erisim.anahtar("OPENALEX_MAILTO")) if v] if host==dis_kaynak_erisim.OPENALEX_HOST else ()
    raw,_=_fetch_api(req_url,hosts|{host},accept=api_kanallari.ACCEPT_JSON,host=host,gizliler=gizliler)
    out=[];sayac={"gorulen":0,"kabul":0,"elenen":{}}
    for r in api_kanallari.satirlar(source["api"],raw):
        sayac["gorulen"]+=1
        try:
            item=build_item(source,day,r["link"],r["title"],r["stamp"],r["summary"])
        except (ValueError,TypeError) as e:
            _say(sayac,_elenme(e));continue
        if item:out.append(item)
        else:_say(sayac,"konu dışı")
        if len(out)>=30:break
    sayac["kabul"]=len(out)
    return {"name":source["name"],"status":"ok","feed_url":url,"method":"api","sayac":sayac,"items":out}
def read_source(source,day):
    """Kaynağı okur; başarısızsa güvenli onarım zincirini dener (app.erisim_onarim). Bilgi akışı tek hatayla kopmaz."""
    first=read_once(source,day)
    if first["status"]!="ok":
        from app import erisim_onarim
        first=erisim_onarim.onar(source,day,first,read_once)
    elif source.get("_bos_onar") and first.get("sayac") and first.get("method")!="api" and not first["items"]:
        first=bos_onar(source,day,first)
    first.setdefault("homepage",source["homepage"])
    return first
def bos_onar(source,day,ilk):
    """Akış okunuyor ama işe yarar madde vermiyor (boş ya da tarihsiz): aynı yayıncının öteki yolları denenir. Maddeleri yalnız eski ya
    da konu dışı olan kaynağa, nöbet kaydı "olu" demedikçe dokunulmaz. Yol bulunamazsa ilk sonuç aynen döner."""
    from app import erisim_onarim,kaynak_nobeti
    if source["_bos_onar"]!="olu" and kaynak_nobeti.neden(ilk["sayac"]) not in kaynak_nobeti.ARIZA_NEDENLERI:return ilk
    def okuyucu(s,g):
        r=read_once(s,g)
        return r if r["status"]!="ok" or r["items"] else {**r,"status":"bos","items":None}
    r=erisim_onarim.onar(source,day,{**ilk,"status":"bos","error":"akış okundu, işe yarar madde yok"},okuyucu)
    return {**(r if r["status"]=="ok" else ilk),"bos_onarim":True}
SAYFA_HAFIZASI={}  # okunmuş haber sayfaları (app/liste_okuyucu.py); `run` nöbet kaydının yanındaki dosyadan doldurur ve oraya yazar
GUNLER=("pazartesi","sali","carsamba","persembe","cuma","cumartesi","pazar")
GUNLUK="gunluk"
GUNLUK_SAAT=range(4,8)  # UTC; sunucu döngüsü 00/4:17'de: günde tek döngü (04.17 UTC = 07.17 TSİ) bu aralığa düşer
def haftalik_atla(source,day,saat=None):
    """Kayıtta `okuma_gunu` varsa kaynak yalnız o gün okunur (haftalık; ör. dergi kanalları). "gunluk": her gün yalnız
    GUNLUK_SAAT aralığındaki döngüde (günde bir kez). Diğer zamanlarda hiç istek gönderilmez; durum "ok" kalır (kaynak
    hatası değildir, onarım zinciri tetiklenmez), `atlandi` nedeni yazar."""
    g=source.get("okuma_gunu")
    if g==GUNLUK:
        saat=datetime.now(timezone.utc).hour if saat is None else saat
        if saat in GUNLUK_SAAT:return None
        return {"name":source["name"],"status":"ok","method":"gunluk","atlandi":f"günlük kaynak: yalnız {GUNLUK_SAAT.start:02d}-{GUNLUK_SAAT.stop:02d} UTC döngüsünde okunur","items":[]}
    if not g or GUNLER.index(g)+1==datetime.fromisoformat(day).isoweekday():return None
    return {"name":source["name"],"status":"ok","method":"haftalik","atlandi":f"haftalık kaynak: yalnız {g} okunur","items":[]}
def read_once(source,day):
    atla=haftalik_atla(source,day)
    if atla:return atla
    home=source["homepage"];host=urllib.parse.urlsplit(home).hostname
    hosts={host,host.removeprefix("www."),"www."+host.removeprefix("www.")}
    from app import robots_gate
    hosts=set(robots_gate.hosts_with_aliases(hosts))  # robots_gate eş ada gider (data.tuik → veriportali.tuik); K-001
    feed=source.get("feed_url") or KNOWN.get(source["name"])
    if feed:hosts.add(urllib.parse.urlsplit(feed).hostname)
    try:
        if source.get("api"):return read_api(source,day,hosts)
        if not feed:
            robots_url="https://"+host+"/robots.txt"
            try:
                from app import robots_gate  # RFC 9309: 4xx serbest, 5xx/erişilemez/HTML yasak
                rp=robots_gate.rules_for(robots_url,fetch_robots)
                if not rp.can_fetch(AGENT,home):raise ValueError("robots disallows homepage: "+rp.reason)
            except Exception as e:return {"name":source["name"],"status":"robots_unavailable_or_disallowed","error":str(e)[:180],"items":[]}
            if source.get("liste_url"):
                from app import liste_okuyucu
                return liste_okuyucu.oku(source,day,rp,hosts,fetch,ACCEPT_HTML,AGENT,build_item,SAYFA_HAFIZASI)
            if source.get("sitemap_url"):
                return discover_sitemap(source,day,rp,hosts,fetch,allowed,date_value,AGENT)
            raw,final=fetch(home,hosts,accept=ACCEPT_HTML,truncate=True);parser=Links();parser.feed(raw.decode("utf-8",errors="replace"))
            candidates=[u for u in (birlestir(final, x) for x in parser.feeds) if u]
            feed=next((x for x in candidates if allowed(x,hosts) and rp.can_fetch(AGENT,x)),None)
            if not feed:return discover_sitemap(source,day,rp,hosts,fetch,allowed,date_value,AGENT)
        if source.get("_robots_kontrol"):
            # Onarımın tahmin ettiği akış yolu (kayıtlı değil): robots.txt izni olmadan istenmez.
            from app import robots_gate
            rp=robots_gate.rules_for(feed,fetch_robots)
            if not rp.can_fetch(AGENT,feed):raise ValueError("robots disallows guessed feed: "+rp.reason)
        sayac,tarihsiz={},[]
        raw,_=fetch(feed,hosts,truncate=True);items=parse_feed(raw,source,day,sayac,tarihsiz)  # kesik akış: truncated_feed son tam öğeye kadar kurtarır (Crossref blog >2 MB)
        if not items and tarihsiz:items=tarihi_sayfadan(source,day,tarihsiz,hosts,sayac)
        return {"name":source["name"],"status":"ok","feed_url":feed,"sayac":sayac,"items":items}
    except Exception as e:return {"name":source["name"],"status":"failed","feed_url":feed,"error":str(e)[:200],"items":[]}
YONLENDIRME_URL="https://raw.githubusercontent.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/data/archive/server-status.json"
def sunucu_durumu(url=YONLENDIRME_URL,simdi=None,getir=None):
    """(yönlendirme, sunucu adayları): server-sync'in data dalına yazdığı server-status.json.

    Editör kararı (21 Aralık 2026): toplama yalnız sunucuda; GitHub geliştirme ve yayın yeridir, hiçbir koşulda kaynak
    sorgulamaz. GitHub'da her kaynak sunucuya yönlenir (`*` anahtarı). server-status.json taze ise sunucunun okuduğu
    adaylar işlenir. Dosya 24 saatten eski, bozuk ya da alınamıyorsa da GitHub kaynak okumaz (eski "acil yedek"
    kaldırıldı): o turda sunucudan aday gelmez, durum `sunucu_durumu.bayat` ile ve `::warning::` ile görünür kılınır,
    raporda kaynaklar "sunucu_sonucu_bilinmiyor" sayılır. Sunucuda (GITHUB_ACTIONS yok) yönlendirme yoktur, sunucu
    kaynakları kendisi okur."""
    import os
    sunucu_durumu.bayat=None
    if os.environ.get("GITHUB_ACTIONS")!="true":return {},{}
    hepsi={"*":"sunucu"}
    try:
        raw=(getir or (lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":AGENT}),timeout=20).read(12_000_000)))(url)
        d=json.loads(raw);y=d.get("kaynak_yonlendirme") or {}
        sunucu_durumu.saglik=d.get("server_sources") if isinstance(d.get("server_sources"),dict) else None
        now=simdi or datetime.now(timezone.utc)
        t=datetime.strptime(y["uretildi"],"%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        yas=(now-t).total_seconds()/3600
        if yas>24:
            sunucu_durumu.saglik=None
            return _bayat(f"server-status.json {yas:.1f} saat eski (sınır 24 saat)",hepsi)
        yon={**{k:"sunucu" for k in (y.get("kaynaklar") or {})},**hepsi}
        adaylar={}
        for c in (d.get("sunucu_adaylari") or {}).get("adaylar") or []:
            if isinstance(c,dict) and c.get("publisher"):adaylar.setdefault(c["publisher"],[]).append(c)
        return yon,adaylar
    except Exception as e:
        sunucu_durumu.saglik=None
        return _bayat(f"server-status.json okunamadı: {type(e).__name__}",hepsi)
sunucu_durumu.bayat=None
sunucu_durumu.saglik=None
def _bayat(neden,hepsi):
    sunucu_durumu.bayat=neden
    print(f"::warning::Sunucu durumu güncel değil ({neden}). GitHub kaynak okumaz; bu turda sunucudan aday gelmedi. "
          "Server sync ve sunucu döngüsü denetlenmeli.",flush=True)
    return dict(hepsi),{}
def yonlendirme(url=YONLENDIRME_URL,simdi=None,getir=None):
    return sunucu_durumu(url,simdi,getir)[0]
def sunucudan(adaylar,day):
    """Sunucunun okuduğu adaylar GitHub'ın tarih penceresinden yeniden geçer (eski haber işleme zincirine girmez)."""
    out=[]
    for c in adaylar:
        try:intake({k:c[k] for k in ("url","publisher","title","published","region","topic","language")},day)
        except (ValueError,KeyError,TypeError):continue
        out.append({**c,"okuyan_ortam":"sunucu"})
    return out
def source_execution_status(results,saglik=None):
    """Kaynağın NEREDE ve NASIL sorgulandığı ayrı sayılır: GitHub'da sorgulanmayan (sunucuya yönlendirilmiş) kaynak ile
    sunucuda başarıyla sorgulanan kaynak karışmaz. saglik: server-status.json 'server_sources' ({'total','ok','failed'});
    yoksa sunucudaki kaynakların sonucu 'sunucu_sonucu_bilinmiyor' sayılır (başarılı sayılmaz)."""
    basarisiz=set((saglik or {}).get("failed") or [])
    say={"github_basarili":0,"github_basarisiz":0,"sunucu_basarili":0,"sunucu_basarisiz":0,"sunucu_sonucu_bilinmiyor":0}
    for r in results:
        if r.get("status")=="sunucuda":
            k="sunucu_sonucu_bilinmiyor" if saglik is None else ("sunucu_basarisiz" if r["name"] in basarisiz else "sunucu_basarili")
        else:
            k="github_basarili" if r.get("status")=="ok" else "github_basarisiz"
        r["execution"]=k;say[k]+=1
    toplam=len(results);calisan=say["github_basarili"]+say["sunucu_basarili"]
    return {"sayim":say,"toplam":toplam,"dogrulanmis_calisan":calisan,"dogrulanmis_oran":round(calisan/toplam,4) if toplam else 0.0,
            "sunucu_ozeti":{k:(v if k!="failed" else len(v)) for k,v in (saglik or {}).items() if k in ("total","ok","failed")} or None}
def _onbellek_anahtari(source,day):
    """OpenAlex kanalının o günkü isteği (gün ve kurum adresin içindedir); başka kaynakta None."""
    if not str(source.get("api") or "").startswith("openalex"):return None
    from app import api_kanallari
    try:return source["name"]+" "+api_kanallari.istek(source["api"],day,source)
    except (ValueError,KeyError):return None
def _onbellek_oku(yol):
    try:return json.loads(Path(yol).read_text(encoding="utf-8")) if yol else {}
    except (OSError,ValueError):return {}
def run(output,onbellek=None,nobet=None):
    """onbellek: OpenAlex kanallarının o günkü sonuçları. Haftalık kanal kendi gününde her döngüde yeniden soruluyordu: 22 Aralık 2026
    salı günü 291 kanal, on döngüden fazla; ücretsiz günlük hak akşam bitti, haber sayısı 7.460'tan 1.762'ye düştü. Bir kez okunan
    kanal o gün saklanan sonucuyla gelir, okunamayan sonraki döngüde yeniden sorulur.
    nobet: kaynak başına son gerçek okuma kaydı (app/kaynak_nobeti.py). Verilirse günü kaçan ya da hiç okunmamış kaynak gününü beklemez,
    bizi kabul etmeyen site dinlendirilir ve okunmuş haber sayfaları (haber-sayfalari.json) yeniden indirilmez."""
    from app import kaynak_nobeti
    p=Path(output);p.mkdir(parents=True,exist_ok=True);day=datetime.now(timezone.utc).date().isoformat()
    inv=p/"inventory.json";rows=read_inventory(inv) if inv.exists() else None
    sources=registry()
    sunucu_durumu.saglik=None
    yon,sunucu_adaylari=sunucu_durumu()
    sakli,yeni=_onbellek_oku(onbellek),{}
    kayit=kaynak_nobeti.oku(nobet) if nobet else None
    sayfa_yolu=Path(nobet).with_name("haber-sayfalari.json") if nobet else None
    SAYFA_HAFIZASI.clear();SAYFA_HAFIZASI.update(kaynak_nobeti.sayfalari_oku(sayfa_yolu,day))
    erken,bitti=kaynak_nobeti.sirasi_gelen(sources,kayit,day) if nobet else (set(),set())
    def oku(s):
        # Dağıtık toplama: sunucunun düzenli okuduğu kaynak GitHub'da yeniden sorgulanmaz; sunucunun okuduğu adaylar
        # (server-status.json) işleme zincirine buradan girer, hazineye ayrıca paketle yazılır.
        if yon.get(s["name"],yon.get("*"))=="sunucu":
            return {"name":s["name"],"status":"sunucuda","items":sunucudan(sunucu_adaylari.get(s["name"],[]),day),"homepage":s["homepage"]}
        anahtar=_onbellek_anahtari(s,day) if onbellek else None
        if anahtar in sakli:
            yeni[anahtar]=sakli[anahtar]
            return {**sakli[anahtar],"onbellek":True}
        if s["name"] in bitti:
            return {"name":s["name"],"status":"ok","method":"gunluk","atlandi":"günlük kaynak: bugün okundu","items":[],"homepage":s["homepage"]}
        if nobet:
            dinlenen=kaynak_nobeti.dinleniyor(kayit,s,day)
            if dinlenen:return {**dinlenen,"homepage":s["homepage"]}
            s={**s,**({"okuma_gunu":None} if s["name"] in erken else {}),"_bos_onar":kaynak_nobeti.onarilacak(kayit,s["name"],day)}
        r=read_source(s,day)
        if anahtar and r["status"]=="ok" and r.get("method")=="api":yeni[anahtar]=dict(r)
        return r
    with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(oku,sources))
    if onbellek:
        gecici=Path(str(onbellek)+".yeni")
        gecici.write_text(json.dumps(yeni,ensure_ascii=False),encoding="utf-8")
        gecici.replace(onbellek)
    for r in results:r["item_count"]=None if r.get("atlandi") or r.get("dinleniyor") else len(r["items"])
    ozet=None
    if nobet:
        ozet={**kaynak_nobeti.isle(kayit,results,day),"erken_okunan":len(erken)}
        kaynak_nobeti.yaz(nobet,kayit)
        kaynak_nobeti.yaz(sayfa_yolu,SAYFA_HAFIZASI)
    seen=set();items=[]
    for r in results:
        for item in r.pop("items"):
            key=canonical(item["url"])
            if key in seen:continue
            seen.add(key)
            candidate={"id":"source-"+str(len(seen)),"kategori":item["suggested_category"],"tarih":item["published"],"baslik":item["title"],"kaynaklar":[{"url":item["url"]}]}
            items.append({**item,"site_review":inspect(candidate,rows) if rows is not None else None})
    durum=source_execution_status(results,getattr(sunucu_durumu,"saglik",None))
    report={"date":day,"registered_sources":len(sources),"sources":results,"candidates":items,"inventory_available":rows is not None,
            "source_execution_status":durum,**({"nobet":ozet} if ozet else {}),"publish_enabled":False}
    (p/"source-intake.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    from app import erisim_onarim  # onarılanlar (kayıt önerisiyle) ve onarılamayanlar (çözüm önerisiyle); kayıt değişmez
    (p/"erisim-onarim.json").write_text(json.dumps(erisim_onarim.rapor(results,day),ensure_ascii=False,indent=2))
    print(json.dumps({"source_execution_status":durum["sayim"],"registered_sources":len(sources),"working_feeds":sum(r["status"]=="ok" and r.get("feed_url") is not None for r in results),"working_sitemaps":sum(r["status"]=="ok" and r.get("method")=="news_sitemap" for r in results),"unique_candidates":len(items),"inventory_available":rows is not None}))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output",sys.argv[2] if len(sys.argv)>2 else None,sys.argv[3] if len(sys.argv)>3 else None)
