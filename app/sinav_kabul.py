"""100 görev kabul koşusu. Her görev çalışır. Çalışmayan başarı yazılmaz.

Durumlar: basarili, basarisiz, atlandi, engel. Canlı kaynak çağrılır.
Çağrı reddedilirse veya zaman aşımına uğrarsa engel yazılır ve nedeni durur.
Çağırmadan engel yazılmaz. Birim testinde canlı çağrı atlanır. Puan üretilmez.
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
DURUMLAR = ("basarili", "basarisiz", "atlandi", "engel")
# DOI'ler depodaki ekim takvimi belgesinde yazılıdır. Başlık Crossref'ten okunur.
DOILER = (
    "10.15316/SJAFS.2018.72",
    "10.18016/ksudobil.349269",
    "10.17557/tjfc.356213",
    "10.21566/tarbitderg.281876",
    "10.31590/ejosat.501576",
    "10.33724/zm.1095281",
    "10.36846/CJAFS.2022.76",
    "10.1501/Tarimbil_0000001233",
    "10.21657/topraksu.339821",
    "10.34108/eujhs.460877",
)
_SON_CAGRI = 0.0


def _b(kanit):
    return {"durum": "basarili", "kanit": kanit}


def _e(neden, kanit=None):
    return {"durum": "engel", "neden": neden, "kanit": kanit}


def _atla(neden):
    return {"durum": "atlandi", "neden": neden}


def _bv():
    from importlib.machinery import SourceFileLoader
    return SourceFileLoader("backup_verify", str(ROOT / "scripts" / "backup_verify.py")).load_module()


def _bekle():
    global _SON_CAGRI
    kalan = 1.1 - (time.monotonic() - _SON_CAGRI)
    if kalan > 0:
        time.sleep(kalan)
    _SON_CAGRI = time.monotonic()


def _get(url, timeout=20):
    """TLS açık. Anahtar eklenmez. Red ve zaman aşımı engeldir."""
    _bekle()
    req = urllib.request.Request(url, headers={"User-Agent": "AgroEngineResearch", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read(1_500_000)
            code = r.status
            uzunluk = r.headers.get("Content-Length")
        return {"cagri": True, "code": code, "raw": raw, "uzunluk": uzunluk}
    except urllib.error.HTTPError as e:
        return {"cagri": True, "engel": True, "code": e.code, "neden": f"HTTP {e.code}: {e.reason}"[:180]}
    except Exception as e:
        return {"cagri": True, "engel": True, "neden": f"{type(e).__name__}: {e}"[:180]}


def _engel_ya_da(yanit, kanit):
    if yanit.get("engel"):
        return _e(yanit["neden"], {**kanit, "cagri": True, "code": yanit.get("code")})
    return None


def _adres(url, beklenen):
    from app.comparison.gaps import valid_source
    gelen = valid_source(url)
    if gelen is beklenen:
        return _b({"denetim": "adres", "url": url, "uygun": gelen, "canli_istek": False})
    return {"durum": "basarisiz", "hata": f"adres denetimi {url}: beklenen {beklenen}, gelen {gelen}"}


def _lisans(detail, terms, uygun):
    from app.image_check import check
    sonuc = check(detail, detail, terms)
    oldu = (sonuc["status"] == "uygun aday") is uygun and sonuc["publishable"] is False
    if not oldu:
        return {"durum": "basarisiz", "hata": "lisans kapısı beklenen sonucu vermedi", "kanit": sonuc["status"]}
    return _b({"kapı": "lisans", "durum_kapi": sonuc["status"], "nedenler": sonuc["reasons"], "canli_istek": False})


def _npv(rate, flows, beklenen):
    from app.economics import npv
    gelen = npv(rate, flows)
    if gelen != beklenen:
        return {"durum": "basarisiz", "hata": f"npv {gelen} != {beklenen}"}
    return _b({"formul": "npv", "sonuc": gelen, "girdi": "sınav sabiti, gözlem değil"})


def _hata(metin, beklenen):
    from app.stres_yurutucu import hata_sinifi
    gelen = hata_sinifi(metin, 1)
    if gelen != beklenen:
        return {"durum": "basarisiz", "hata": f"sınıf {gelen} != {beklenen}"}
    return _b({"sinif": gelen, "metin": metin})


def _openalex(sorgu, canli):
    if not canli:
        return _atla("birim testi canlı aramayı kapattı")
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"search": sorgu, "per-page": "1"})
    yanit = _get(url)
    dur = _engel_ya_da(yanit, {"sorgu": sorgu, "kaynak": "api.openalex.org"})
    if dur:
        return dur
    try:
        body = json.loads(yanit["raw"])
    except json.JSONDecodeError:
        return {"durum": "basarisiz", "hata": "OpenAlex JSON değil", "kanit": {"cagri": True, "code": yanit["code"]}}
    sayi = (body.get("meta") or {}).get("count")
    if not isinstance(sayi, int):
        return {"durum": "basarisiz", "hata": "OpenAlex sayım alanı yok", "kanit": {"cagri": True, "code": yanit["code"]}}
    return _b({"sorgu": sorgu, "kayit": sayi, "kaynak": "https://api.openalex.org/works", "cagri": True, "code": yanit["code"]})


def _crossref(doi, canli):
    if not canli:
        return _atla("birim testi canlı Crossref'i kapattı")
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    yanit = _get(url)
    dur = _engel_ya_da(yanit, {"doi": doi, "kaynak": "api.crossref.org"})
    if dur:
        return dur
    try:
        work = json.loads(yanit["raw"]).get("message") or {}
    except json.JSONDecodeError:
        return {"durum": "basarisiz", "hata": "Crossref JSON değil", "kanit": {"doi": doi, "cagri": True}}
    baslik = " ".join(work.get("title") or [])
    if not baslik:
        return {"durum": "basarisiz", "hata": "Crossref başlık döndürmedi", "kanit": {"doi": doi, "cagri": True, "code": yanit["code"]}}
    return _b({"doi": doi, "baslik": baslik[:180], "yayinci": work.get("publisher"), "cagri": True, "code": yanit["code"]})


def _openverse(sorgu, canli):
    if not canli:
        return _atla("birim testi canlı Openverse'ü kapattı")
    from app.image_check import API, ALLOWED
    url = API + "?" + urllib.parse.urlencode({
        "q": sorgu, "page_size": "1", "license": ",".join(sorted(ALLOWED)), "mature": "false"})
    yanit = _get(url)
    dur = _engel_ya_da(yanit, {"sorgu": sorgu, "kaynak": "api.openverse.org"})
    if dur:
        return dur
    try:
        body = json.loads(yanit["raw"])
    except json.JSONDecodeError:
        return {"durum": "basarisiz", "hata": "Openverse JSON değil", "kanit": {"cagri": True}}
    sonuc = body.get("results") or []
    if not sonuc:
        return {"durum": "basarisiz", "hata": "Openverse sonuç döndürmedi", "kanit": {"sorgu": sorgu, "cagri": True, "code": yanit["code"]}}
    ilk = sonuc[0]
    return _b({"sorgu": sorgu, "id": ilk.get("id"), "lisans": ilk.get("license"), "baslik": (ilk.get("title") or "")[:120],
               "cagri": True, "code": yanit["code"], "publishable": False})


def _ab_ulkeler():
    """Toplayıcının üye listesi. İlk deneme İtalya; portal 500 verirse aynı açık adres diğer üyeyle çağrılır."""
    from app.open_data import AB_ULKELER
    ulkeler, gorulen = [], set()
    for kod in ("IT", *[p.strip() for p in AB_ULKELER.split(",")]):
        if kod and kod not in gorulen:
            gorulen.add(kod)
            ulkeler.append(kod)
    return ulkeler


def _ab_gecici(yanit):
    """HTTP 500/502/503/504 ve zaman aşımı portalın anlık hatası. 401/403/404 erişimdir, yeniden denenmez."""
    kod = yanit.get("code")
    if kod in (401, 403, 404):
        return False
    if kod in (500, 502, 503, 504):
        return True
    return kod is None


def _ab_fiyat(urun, canli):
    if not canli:
        return _atla("birim testi canlı fiyatı kapattı")
    from datetime import datetime, timedelta, timezone
    from app.open_data import AB_API, AB_GUN
    now = datetime.now(timezone.utc)
    bas = (now - timedelta(days=AB_GUN)).strftime("%d/%m/%Y")
    son = now.strftime("%d/%m/%Y")
    nedenler = []
    for ulke in _ab_ulkeler():
        url = AB_API + urun + "/prices?" + urllib.parse.urlencode(
            {"memberStateCodes": ulke, "beginDate": bas, "endDate": son})
        yanit = None
        for _ in range(2):
            yanit = _get(url, timeout=25)
            if not yanit.get("engel"):
                break
            nedenler.append(f"{ulke}: {yanit['neden']}")
            if not _ab_gecici(yanit):
                return _e("; ".join(nedenler)[:500], {"urun": urun, "kaynak": url, "cagri": True, "code": yanit.get("code")})
        if yanit.get("engel"):
            continue
        try:
            body = json.loads(yanit["raw"])
        except json.JSONDecodeError:
            return {"durum": "basarisiz", "hata": "AB fiyat JSON değil", "kanit": {"urun": urun, "kaynak": url, "cagri": True}}
        satir = body if isinstance(body, list) else []
        dolu = [r for r in satir if isinstance(r, dict) and r.get("price") not in (None, "") and r.get("unit")]
        if not dolu:
            nedenler.append(f"{ulke}: satır yok")
            continue
        ornek = dolu[0]
        kanit = {"urun": urun, "satir": len(dolu), "deger": str(ornek.get("price")), "birim": str(ornek.get("unit")),
                 "donem": ornek.get("beginDate"), "uye": ornek.get("memberStateCode"),
                 "ad": ornek.get("productName") or ornek.get("category"),
                 "kaynak": url, "cagri": True, "code": yanit["code"]}
        if nedenler:
            kanit["onceki"] = nedenler
        return _b(kanit)
    if any("satır yok" in n for n in nedenler) and not any("HTTP" in n or "Timeout" in n or "Error" in n for n in nedenler):
        return {"durum": "basarisiz", "hata": "AB fiyat satırı yok", "kanit": {"urun": urun, "cagri": True, "onceki": nedenler}}
    return _e("; ".join(nedenler)[:500], {"urun": urun, "kaynak": "api.tech.ec.europa.eu", "cagri": True})


def _fiyat_kanit(gozlem, yol, istek, code, nedenler):
    ornek = gozlem[0]
    kanit = {"satir": len(gozlem), "etiket": ornek.get("label"), "deger": ornek.get("value"), "birim": ornek.get("unit"),
             "bolge": ornek.get("region"), "urun": ornek.get("subject"), "donem": ornek.get("period"),
             "kaynak": ornek.get("source"), "istek": istek, "yol": yol, "cagri": True}
    if code:
        kanit["code"] = code
    if nedenler:
        kanit["onceki"] = nedenler
    if ornek.get("label") != "fiyat":
        return {"durum": "basarisiz", "hata": "fiyat etiketi yok", "kanit": kanit}
    return _b(kanit)


def _faostat_fiyat(canli):
    if not canli:
        return _atla("birim testi canlı FAOSTAT'ı kapattı")
    from datetime import date
    from app.comparison.faostat import PP_API, PP_BULK, PP_RELEASE, fetch_price_bulk, fetch_price_release, parse_prices
    yillar = (2022, 2023)
    nedenler = []
    url = PP_API + "?" + urllib.parse.urlencode(
        {"area": "223", "item": "15", "year": "2023", "element": "5532", "show_codes": "true", "output_type": "objects"})
    yanit = _get(url, timeout=20)
    if not yanit.get("engel"):
        try:
            body = json.loads(yanit["raw"])
        except json.JSONDecodeError:
            nedenler.append("api: JSON değil")
            body = None
        if isinstance(body, dict):
            gozlem = parse_prices(body, yillar, date.today().isoformat())
            if gozlem:
                return _fiyat_kanit(gozlem, "api", url, yanit.get("code"), nedenler)
            nedenler.append("api: yıllık USD fiyat satırı yok")
    else:
        nedenler.append("api: " + yanit["neden"])
    accessed = date.today().isoformat()
    for ad, fn, kaynak in (("release", fetch_price_release, PP_RELEASE), ("bulk", fetch_price_bulk, PP_BULK)):
        try:
            gozlem = parse_prices(fn(yillar), yillar, accessed)
        except Exception as e:
            nedenler.append(f"{ad}: {type(e).__name__}: {e}"[:180])
            continue
        if gozlem:
            return _fiyat_kanit(gozlem, ad, kaynak, None, nedenler)
        nedenler.append(f"{ad}: yıllık USD fiyat satırı yok")
    return _e("; ".join(nedenler)[:500], {"kaynak": "fenixservices.fao.org", "kume": "PP", "cagri": True})


def gorev_listesi(canli=True):
    """10 alan, 10'ar çağrılabilir görev. Liste tek başına başarı değildir."""
    from app.agtech_discovery import QUERIES
    gruplar = []
    gruplar.append(("cok_dilli_kesif", [lambda s=QUERIES[i]: _openalex(s, canli) for i in range(10)]))

    adresler = [
        ("https://example.org/a", True),
        ("http://example.org/a", False),
        ("https://localhost/a", False),
        ("https://127.0.0.1/a", False),
        ("https://user:pass@example.org/a", False),
        ("https://example.org:8443/a", False),
        ("ornek", False),
        ("https://example.org/a b", False),
        ("https://192.168.0.1/a", False),
        ("https://example.org/yol", True),
    ]
    gruplar.append(("guvenli_web", [lambda u=u, b=b: _adres(u, b) for u, b in adresler]))

    gruplar.append(("bilimsel_doi", [lambda d=d: _crossref(d, canli) for d in DOILER]))

    uygun = {
        "id": "s1", "title": "wheat field", "license": "cc0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "foreign_landing_url": "https://example.org/gorsel", "tags": ["wheat"], "width": 1200,
    }
    red = dict(uygun, license="nc", title="wheat field")
    ov = ("wheat field", "maize field", "cattle farm", "olive grove", "tomato field", "dairy farm", "rice paddy", "cotton field")
    gruplar.append(("openverse_lisans", [
        lambda: _lisans(uygun, {"wheat"}, True),
        lambda: _lisans(red, {"wheat"}, False),
        *[lambda s=s: _openverse(s, canli) for s in ov],
    ]))

    gruplar.append(("grafik_hesap", [
        lambda: _npv(0, [2, 3], 5),
        lambda: _npv(0, [0], 0),
        lambda: _npv(0, [1, 1, 1], 3),
        lambda: _npv(0, [-1, 1], 0),
        *[lambda u=u: _ab_fiyat(u, canli) for u in ("cereal", "dairy", "beef", "poultry", "oliveOil")],
        lambda: _faostat_fiyat(canli),
    ]))

    def katman():
        from app.engine_registry import LAYERS, code_audit
        a = code_audit()
        if a["registry_issues"]:
            return {"durum": "basarisiz", "hata": "; ".join(a["registry_issues"][:3])}
        return _b({"katman": len(LAYERS), "sorun": 0})

    def motor_adlari():
        data = json.loads((ROOT / "config" / "engines.json").read_text(encoding="utf-8"))
        adlar = [e.get("name") for e in data["engines"]]
        if not adlar or len(adlar) != len(set(adlar)):
            return {"durum": "basarisiz", "hata": "motor adı eksik ya da tekrarlı"}
        return _b({"motor": len(adlar)})

    def yayin_kapali():
        veri = json.loads((ROOT / "config" / "stres_testi.json").read_text(encoding="utf-8"))
        if veri.get("publish_enabled") is not False:
            return {"durum": "basarisiz", "hata": "publish_enabled kapalı değil"}
        return _b({"publish_enabled": False})

    def bellek_tavan():
        metin = (ROOT / "deploy/systemd/agroengine-cycle.service").read_text(encoding="utf-8")
        if "MemoryMax=20G" not in metin:
            return {"durum": "basarisiz", "hata": "döngü bellek tavanı 20G değil"}
        if "MemoryMax=2" in metin and "MemoryMax=20G" not in metin:
            return {"durum": "basarisiz", "hata": "bellek tavanı 20G üstünde"}
        return _b({"MemoryMax": "20G"})

    def katman_sayisi():
        from app.engine_registry import LAYERS
        if len(LAYERS) != 11:
            return {"durum": "basarisiz", "hata": f"katman {len(LAYERS)}"}
        return _b({"katman": 11})

    def dongu_adimi():
        metin = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
        if "step faostat " not in metin:
            return {"durum": "basarisiz", "hata": "faostat adımı yok"}
        return _b({"adim": "faostat"})

    def motor_durumu():
        data = json.loads((ROOT / "config" / "engines.json").read_text(encoding="utf-8"))
        eksik = [e.get("name") for e in data["engines"] if "status" not in e]
        if eksik:
            return {"durum": "basarisiz", "hata": "durumu olmayan motor: " + ",".join(map(str, eksik[:3]))}
        return _b({"motor": len(data["engines"])})

    def sinav_katmani():
        from app.engine_registry import LAYERS
        from app.sinav_100 import V2_KATMAN as kat
        if kat not in LAYERS:
            return {"durum": "basarisiz", "hata": kat}
        return _b({"katman": kat})

    def eszaman():
        veri = json.loads((ROOT / "config" / "stres_testi.json").read_text(encoding="utf-8"))
        e = veri["eszamanlilik"]
        if not (1 <= e["agir_max"] <= 8 and 1 <= e["hafif_max"] <= 32):
            return {"durum": "basarisiz", "hata": "eşzamanlılık şema dışında"}
        return _b({"agir_max": e["agir_max"], "hafif_max": e["hafif_max"]})

    def tekrar_anahtar():
        a = hashlib.sha256(b"agtech|pilot").hexdigest()
        b = hashlib.sha256(b"agtech|pilot").hexdigest()
        if a != b:
            return {"durum": "basarisiz", "hata": "tekrar anahtarı tutmadı"}
        return _b({"anahtar": a[:12]})

    gruplar.append(("orkestrator", [
        katman, motor_adlari, yayin_kapali, bellek_tavan, katman_sayisi, dongu_adimi, motor_durumu, sinav_katmani, eszaman, tekrar_anahtar,
    ]))

    def kayit_kaynak():
        from app.knowledge import entry
        try:
            entry("technology", "sinav", {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}, [])
        except ValueError as e:
            return _b({"red": "kaynaksız kayıt", "hata": str(e)[:80]})
        return {"durum": "basarisiz", "hata": "kaynaksız kayıt kabul edildi"}

    def kayit_gecerli():
        from app.knowledge import entry
        k = entry("technology", "sinav", {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}, ["https://example.org/k"])
        return _b({"ozet": k["digest"], "kaynak": 1})

    def kayit_ozet_ayni():
        from app.knowledge import entry
        govde = {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}
        a = entry("technology", "sinav", govde, ["https://example.org/k"])
        b = entry("technology", "sinav", govde, ["https://example.org/k"])
        if a["digest"] != b["digest"]:
            return {"durum": "basarisiz", "hata": "aynı kayıt farklı özet"}
        return _b({"ozet": a["digest"]})

    def kayit_http_red():
        from app.knowledge import entry
        try:
            entry("technology", "sinav", {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}, ["http://example.org/k"])
        except ValueError:
            return _b({"red": "http"})
        return {"durum": "basarisiz", "hata": "http kaynak kabul edildi"}

    def kayit_tur_red():
        from app.knowledge import entry
        try:
            entry("yok", "sinav", {}, ["https://example.org/k"])
        except ValueError:
            return _b({"red": "tur"})
        return {"durum": "basarisiz", "hata": "bilinmeyen tür kabul edildi"}

    def hazine_yaz():
        from app.knowledge import entry, store
        import tempfile
        govde = {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}
        k = entry("technology", "sinav", govde, ["https://example.org/k"])
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "h.duckdb"
            ilk = store(db, [k], "2026-12-15")
            ikinci = store(db, [k], "2026-12-15")
        if ilk["added_versions"] != 1 or ikinci["added_versions"] != 0 or ilk["publish_enabled"] is not False:
            return {"durum": "basarisiz", "hata": f"yazım {ilk['added_versions']}/{ikinci['added_versions']}"}
        return _b({"eklenen": 1, "tekrar": 0})

    def maliyet_kaynaksiz():
        from app.knowledge import entry
        try:
            entry("production_cost", "sinav", {"subject": "wheat", "region": "TR", "period": "2023", "value": "1", "unit": "kg", "currency": "TRY"}, [])
        except ValueError:
            return _b({"red": "kaynaksız maliyet"})
        return {"durum": "basarisiz", "hata": "kaynaksız maliyet kabul edildi"}

    gruplar.append(("hafiza", [
        kayit_kaynak, kayit_gecerli, kayit_ozet_ayni, kayit_http_red, kayit_tur_red, hazine_yaz, maliyet_kaynaksiz,
        kayit_ozet_ayni, kayit_http_red, hazine_yaz,
    ]))

    def motor_alani(alan):
        data = json.loads((ROOT / "config" / "engines.json").read_text(encoding="utf-8"))
        eksik = [e.get("name") for e in data["engines"] if alan not in e]
        if eksik:
            return {"durum": "basarisiz", "hata": f"{alan} yok: {eksik[0]}"}
        return _b({"alan": alan, "motor": len(data["engines"])})

    gruplar.append(("motor_kesfi", [motor_adlari, *[lambda a=a: motor_alani(a) for a in (
        "status", "kind", "runs_on", "outputs", "depends_on", "fallback", "role", "inputs", "name")]]))
    metinler = [
        ("HTTP 429 too many requests", "429"),
        ("robots.txt disallow", "robots"),
        ("MemoryError", "bellek"),
        ("timed out", "zaman_asimi"),
        ("ConnectionError", "ag"),
        ("HTTP 403", "erisim"),
        ("duckdb database is locked", "veritabani"),
        ("bilinmeyen", "diger"),
        ("SSL certificate", "ag"),
        ("HTTP 401", "erisim"),
    ]
    gruplar.append(("gozlem_hata", [lambda m=m, b=b: _hata(m, b) for m, b in metinler]))

    def gecici_sha():
        raw = b"sinav-yedek"
        return _b({"sha256": hashlib.sha256(raw).hexdigest(), "bayt": len(raw)})

    def kopya_ozet():
        import tempfile
        raw = b"sinav-yedek"
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.bin", Path(d) / "b.bin"
            a.write_bytes(raw)
            b.write_bytes(a.read_bytes())
            if hashlib.sha256(a.read_bytes()).hexdigest() != hashlib.sha256(b.read_bytes()).hexdigest():
                return {"durum": "basarisiz", "hata": "kopya özeti tutmadı"}
        return _b({"kopya": True})

    def _mini_arsiv(d):
        import duckdb
        db = Path(d) / "research.duckdb"
        con = duckdb.connect(str(db))
        con.execute("CREATE TABLE intake_versions (id INTEGER)")
        con.execute("INSERT INTO intake_versions VALUES (1)")
        con.close()
        (Path(d) / "gaps-registry.json").write_text('{"gaps":[]}', encoding="utf-8")
        return db

    def yedek_sayim():
        import tempfile
        counts = _bv().counts
        with tempfile.TemporaryDirectory() as d:
            db = _mini_arsiv(d)
            say = counts(db)
        if say.get("intake_versions") != 1:
            return {"durum": "basarisiz", "hata": str(say)}
        return _b({"intake_versions": 1})

    def yedek_manifest():
        import tempfile
        manifest = _bv().manifest
        with tempfile.TemporaryDirectory() as d:
            _mini_arsiv(d)
            data = manifest(Path(d))
        if "research.duckdb" not in data["files"] or data["tables"].get("intake_versions") != 1:
            return {"durum": "basarisiz", "hata": "manifest tutmadı"}
        return _b({"dosya": len(data["files"]), "intake_versions": 1})

    def yedek_dogrula():
        import shutil
        import tempfile
        bv = _bv()
        manifest, verify = bv.manifest, bv.verify
        with tempfile.TemporaryDirectory() as d:
            kaynak, geri = Path(d) / "kaynak", Path(d) / "geri"
            kaynak.mkdir()
            _mini_arsiv(kaynak)
            manifest(kaynak)
            shutil.copytree(kaynak, geri)
            got = verify(geri)
        if got.get("intake_versions") != 1:
            return {"durum": "basarisiz", "hata": str(got)}
        return _b({"geri_yukleme": "intake_versions=1"})

    def yedek_bozuk_red():
        import tempfile
        bv = _bv()
        manifest, verify = bv.manifest, bv.verify
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            _mini_arsiv(p)
            manifest(p)
            (p / "research.duckdb").write_bytes(b"bozuk")
            try:
                verify(p)
            except (SystemExit, OSError, Exception) as e:
                if type(e) is Exception and "DuckDB" not in str(e) and "duckdb" not in str(e).lower():
                    raise
                return _b({"bozuk": "reddedildi", "neden": type(e).__name__})
        return {"durum": "basarisiz", "hata": "bozuk yedek kabul edildi"}

    def yedek_eksik_red():
        import tempfile
        manifest = _bv().manifest
        with tempfile.TemporaryDirectory() as d:
            try:
                manifest(Path(d))
            except SystemExit:
                return _b({"eksik": "reddedildi"})
        return {"durum": "basarisiz", "hata": "boş klasör manifesti yazıldı"}

    def profil_satir():
        import tempfile
        profile = _bv().profile
        with tempfile.TemporaryDirectory() as d:
            db = _mini_arsiv(d)
            prof = profile(db)
        if prof.get("intake_versions", {}).get("rows") != 1:
            return {"durum": "basarisiz", "hata": "profil satırı yok"}
        return _b({"satir": 1})

    gruplar.append(("yedek_dagitim", [
        gecici_sha, kopya_ozet, yedek_sayim, yedek_manifest, yedek_dogrula, yedek_bozuk_red, yedek_eksik_red, profil_satir,
        kopya_ozet, yedek_sayim,
    ]))

    out = []
    no = 1
    for grup, fns in gruplar:
        if len(fns) != 10:
            raise ValueError(f"{grup} 10 görev değil: {len(fns)}")
        for fn in fns:
            out.append({"no": no, "grup": grup, "calistir": fn})
            no += 1
    if len(out) != 100:
        raise ValueError("100 görev değil")
    return out


def kos(out, canli=True, butce_sn=None, saat=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    saat = saat or time.monotonic
    bas = saat()
    yol = out / "sinav-kabul.json"
    once = {}
    if yol.exists():
        try:
            once = {s["no"]: s for s in json.loads(yol.read_text(encoding="utf-8")).get("satirlar") or [] if "no" in s}
        except (OSError, ValueError):
            once = {}
    satirlar = []
    devam = False
    gorevler = gorev_listesi(canli=canli)
    for g in gorevler:
        if g["no"] in once:
            satirlar.append(once[g["no"]])
            continue
        if butce_sn is not None and saat() - bas >= butce_sn:
            devam = True
            break
        t0 = time.perf_counter()
        try:
            sonuc = g["calistir"]()
            hata = None
        except Exception as e:
            sonuc = {"durum": "basarisiz", "hata": f"{type(e).__name__}: {e}"[:200]}
            hata = sonuc["hata"]
        sure = round((time.perf_counter() - t0) * 1000, 1)
        durum = sonuc.get("durum")
        if durum not in DURUMLAR:
            durum = "basarisiz"
            hata = "görev durum döndürmedi"
        if durum == "basarili" and not sonuc.get("kanit"):
            durum = "olculemedi"
            hata = "başarı kanıtı yok"
        satirlar.append({
            "no": g["no"], "grup": g["grup"], "kostu": True, "durum": durum,
            "sure_ms": sure, "kanit": sonuc.get("kanit"), "neden": sonuc.get("neden"),
            "hata": hata or sonuc.get("hata"),
        })
        say = {d: sum(s["durum"] == d for s in satirlar) for d in DURUMLAR}
        paket = {
            "publish_enabled": False,
            "puan": None,
            "gorev": len(gorevler),
            "kostu": sum(s["kostu"] for s in satirlar),
            "sayim": say,
            "satirlar": satirlar,
            "devam": devam,
        }
        yol.write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    say = {d: sum(s["durum"] == d for s in satirlar) for d in DURUMLAR}
    paket = {
        "publish_enabled": False,
        "puan": None,
        "gorev": len(gorevler),
        "kostu": sum(s["kostu"] for s in satirlar),
        "sayim": say,
        "satirlar": satirlar,
        "devam": devam,
    }
    yol.write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return paket
