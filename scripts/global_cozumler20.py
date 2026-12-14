"""AgroEngine V7 — Dünyadan Türkiye'ye çözüm araştırmaları (20 görev). Maliyet motoru çalıştırılmaz.

Mevcut motorlar değiştirilmeden kullanılır: app.cozum_kesfi.kesfet (OpenAlex, Crossref, DOAJ, Semantic Scholar; robots
kapısı), app.multilingual_pilot.europepmc_ara ve app.cozum_kesfi.europepmc_tam_metin. Europe PMC için istemciye
XML'i de kabul eden başlık ve 90 sn zaman aşımı veren bir `get` verilir (motor kodu değişmez; kalıcı düzeltme ayrı PR).

Önceki pilotun hatalarına karşı ilgi ve kanıt denetimi (bu betikte):
  * yayın: konu VE çözüm terimi VE tarım bağlamı; dışlama terimi → elenir (neden kaydı)
  * cümle: bulgu (sayı + etki + karşılaştırma), zayıf bulgu, arka plan, etkisiz/başarısız
  * çalışma türü ve kanıt düzeyi; birim ve koşul; üretici iddiası işareti; özet ve tam metin ayrı
DOI kanıt sayılmaz. Özet ve tam metin saklanmaz; alıntı ≤300 karakter. Hazineye ve siteye yazılmaz.

    python3 -I scripts/global_cozumler20.py tara --paralel 3 --yalniz 1,4,7
"""
import argparse
import copy
import io
import json
import re
import resource
import sys
import time
import urllib.parse as up
import urllib.request as ureq
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import cozum_kesfi as ck  # noqa: E402
from app import multilingual_pilot as mp  # noqa: E402

GOREV = ROOT / "config" / "global_cozumler20.json"
CIKTI = ROOT / "reports" / "pilot-global-solutions-20"
DILLER = ["en", "tr", "de", "fr", "es", "pt", "ja", "zh"]
SAGLAYICI = ["openalex", "crossref", "doaj", "semanticscholar"]
ALINTI = 300
KABUL = "application/json, application/xml;q=0.9, text/xml;q=0.9, application/pdf;q=0.8, text/html;q=0.7, */*;q=0.5"


def get(url, max_bytes=8_000_000):
    """Istemci için GET: XML/PDF kabul eder; Europe PMC'ye 90 sn, diğerlerine 45 sn."""
    zaman = 90 if up.urlsplit(url).hostname == "www.ebi.ac.uk" else 45
    req = ureq.Request(url, headers={"User-Agent": mp.AGENT, "Accept": KABUL})
    with ureq.urlopen(req, timeout=zaman) as r:
        raw = r.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("yanıt çok büyük")
    return raw


def istemci():
    return mp.Istemci(get=get, robots_get=lambda u: get(u, max_bytes=500_000))


DERS = ROOT / "config" / "arastirma_dersleri.json"


def dersler(path=DERS):
    """Hata defterindeki etkin dersler (aday ve emekli dersler uygulanmaz)."""
    if not Path(path).exists():
        return []
    return [d for d in json.loads(Path(path).read_text(encoding="utf-8"))["dersler"] if d.get("durum") == "etkin"]


def dersleri_uygula(cfg, ders_listesi):
    """Etkin derslerin dışlama ve arka plan kurallarını çalışma ayarına ekler; uygulanan ders kimliklerini döndürür."""
    global ARKA_PLAN
    uygulanan = []
    for d in ders_listesi:
        k = d.get("kural") or {}
        if k.get("tur") == "dislama" and k.get("gorev"):
            for g in cfg["gorevler"]:
                if g["no"] == k["gorev"]:
                    g["dislama"] = sorted(set(g.get("dislama") or []) | set(k["terimler"]))
            uygulanan.append(d["id"])
        elif k.get("tur") == "dislama":
            cfg["ortak_dislama"] = sorted(set(cfg["ortak_dislama"]) | set(k["terimler"]))
            uygulanan.append(d["id"])
        elif k.get("tur") == "arka_plan_kalibi":
            ARKA_PLAN = re.compile(ARKA_PLAN.pattern + "|" + "|".join(re.escape(x) for x in k["kaliplar"]), ARKA_PLAN.flags)
            uygulanan.append(d["id"])
    cfg["uygulanan_dersler"] = uygulanan
    return cfg


def ayar():
    return dersleri_uygula(json.loads(GOREV.read_text(encoding="utf-8")), dersler())


def desen(terimler):
    """Sözcük başında eşleşme (CJK için alt dize)."""
    lat = [t.strip().lower() for t in terimler if t.strip() and re.search(r"[a-zçğıöşüéèáíóúãõâêôàäß]", t.lower())]
    cjk = [t for t in terimler if t.strip() and not re.search(r"[a-z]", t.lower())]
    parca = []
    if lat:
        parca.append(r"(?<![^\W\d_])(?:" + "|".join(re.escape(x) for x in lat) + ")")
    if cjk:
        parca.append("|".join(re.escape(x) for x in cjk))
    return re.compile("|".join(parca), re.I) if parca else None


def kucuk(m):
    return (m or "").replace("İ", "i").replace("I", "ı").lower()


def kisalt(s, n=ALINTI):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


# --- çalışma türü ve kanıt düzeyi (1 en güçlü) ---
TUR = [("meta-analiz", 1, r"meta-?analy|metaanaliz|méta-analyse|metaanálisis|meta-análise|メタ解析|荟萃分析|meta分析"),
       ("sistematik derleme", 2, r"systematic (literature )?review|sistematik derleme|revisión sistemática|revisão sistemática"),
       ("saha denemesi", 2, r"field (trial|experiment|stud|test|evaluation|condition)\w*|on-farm|farm trial|commercial (farm|orchard|herd)|"
                            r"tarla (denemesi|koşul)|feldversuch|essai au champ|ensayo de campo|experimento de campo|ensaio de campo|"
                            r"\b(two|three|four|five|2|3|4|5)[- ](year|season)|herds?\b|圃場|田间"),
       ("sera/saksı", 3, r"greenhouse|pot (experiment|trial)|growth chamber|glasshouse|sera (denemesi|koşul)|saksı|invernadero|estufa"),
       ("laboratuvar", 3, r"in vitro|laborator|in situ hybrid|petri"),
       ("model/benzetim", 4, r"simulat|model(l)?ing|crop model|scenario"),
       ("anket/gözlem", 4, r"survey|questionnaire|interview|anket|encuesta|entrevista"),
       ("derleme", 4, r"\breview\b|derleme|overview|revisión|revisão|synthèse|übersicht")]
KARSILASTIRMA = re.compile(r"compared|than\b|control|versus|\bvs\.?|relative to|untreated|baseline|kontrol|göre|karşı|"
                           r"gegenüber|im vergleich|kontroll|par rapport|témoin|comparad|respecto|em relação|testemunha|对照|比", re.I)
ARKA_PLAN = re.compile(r"\b(worldwide|globally|global(ly)? |world'?s|by 20[3-9]0|projected|population (growth|will)|"
                       r"since (19|20)\d\d|account(s|ed)? for|responsible for|market|billion|million (people|tonnes|ha)|"
                       r"dünya genelinde|küresel|dünyada|mondial|mundial|weltweit|is estimated|estimated to)\b", re.I)
SIFIR = re.compile(r"\b(no significant|not significant\w*|did not (affect|differ|change|improve|increase|reduce|prevent)|"
                   r"no (effect|difference|benefit)|non-?significant|unaffected|failed to|ineffective|not effective|"
                   r"anlamlı (bir )?(fark|etki) (bulunmadı|yok|görülmedi)|etkisiz|sin efecto|sin diferencias|sem efeito|"
                   r"keine signifikant|pas d'effet|aucun effet)\b", re.I)
BIRIM = re.compile(r"\d+(?:[.,]\d+)?\s*(?:%|°C|℃|t\s?ha[- ]?1|t/ha|kg\s?ha[- ]?1|kg/ha|kg/da|mg\s?(?:kg|L|l)[- ]?1|mg/(?:kg|L|l)|"
                   r"g\s?(?:kg|d|L)[- ]?1|g/(?:d|day|kg|L)|dS\s?m[- ]?1|dS/m|mm\b|m3|m³|L\b|kWh|kg\b|days?\b|d\b|h\b|"
                   r"cows|animals|plants|plots|farms|trees|calves|ha\b|da\b|ppm|μmol|µmol|cells/mL|×\s?10)", re.I)
SURE = re.compile(r"\b(\d+|two|three|four|five|six|ten)[- ](years?|seasons?|growing seasons|yıl|sezon|años|anos|ans|jahre)\b", re.I)
FIRMA = re.compile(r"®|™|\b(Ltd|Inc\.|GmbH|S\.A\.|company|manufacturer|commercial product|proprietary|firma|şirket)\b")


def calisma_turu(metin):
    for ad, duzey, d in TUR:
        if re.search(d, metin or "", re.I):
            return ad, duzey
    return "belirsiz", 5


def cumle_sinifi(c, ilgi_desen):
    if SIFIR.search(c):
        return "etkisiz/başarısız"
    if ARKA_PLAN.search(c):
        return "arka plan"
    sayi = ck.SAYI.search(ck.ATIF_NO.sub(" ", c))
    if not (ilgi_desen and ilgi_desen.search(kucuk(c))):
        return "soruyla ilişkisiz"
    if sayi and KARSILASTIRMA.search(c) and BIRIM.search(c):  # D08: birimsiz sayı bulgu değildir
        return "bulgu"
    return "zayıf bulgu" if sayi else "nitel"


def denetle(a, g, ortak):
    """Yayın düzeyinde ilgi denetimi; cümle sınıfları; tür, birim, koşul, başarısızlık, üretici iddiası."""
    ham = (a.get("baslik") or "") + " " + (a.get("ozet") or "")
    k = kucuk(ham)
    dis = desen(g.get("dislama", []) + ortak["ortak_dislama"])
    if dis and dis.search(k):
        return {"karar": "dışlandı", "neden": "dışlama terimi: " + dis.search(k).group(0).strip()}
    konu, coz, tar = desen(g["konu"]), desen(g["cozum"]), desen(ortak["tarim_baglam"])
    var = {"konu": bool(konu.search(k)), "cozum": bool(coz.search(k)), "tarim": bool(tar.search(k))}
    if not (var["konu"] and var["cozum"]):
        return {"karar": "dışlandı", "neden": "konu ya da çözüm terimi yok", "eslesme": var}
    karar = "ilgili" if var["tarim"] else "belirsiz"
    tur, duzey = calisma_turu(ham)
    ilgi_desen = desen(g["konu"] + g["cozum"])
    cumleler = []
    for c in a.get("cozumler") or []:
        cumleler.append({"cumle": kisalt(c["cumle"]), "sinif": cumle_sinifi(c["cumle"], ilgi_desen),
                         "birimler": sorted({m.group(0).strip() for m in BIRIM.finditer(c["cumle"])})[:6]})
    basarisiz = [kisalt(c) for c in ck.cumleler(a.get("ozet") or "") if SIFIR.search(c)][:2]
    return {"karar": karar, "eslesme": var, "calisma_turu": tur, "kanit_duzeyi": duzey, "ozet_var": bool(a.get("ozet")),
            "cumleler": cumleler, "basarisiz": basarisiz,
            "kosul": {"ulkeler": a.get("ulkeler") or [], "sure": sorted({m.group(0) for m in SURE.finditer(a.get("ozet") or "")})[:3]},
            "kaynak_turu": "üretici iddiası olabilir" if FIRMA.search(ham) and not a.get("doi") else
                           ("hakemli yayın varsayılmaz; DOI'li yayın" if a.get("doi") else "DOI'siz kayıt")}


def terim_sozlugu(g):
    t = copy.deepcopy(ck.terimler())
    anahtar = "gc_" + g["ad"]
    t["sorunlar"][anahtar] = g["terim"]
    t.setdefault("cekirdek", {})[anahtar] = g["konu"]
    return t, anahtar


def epmc_ekle(ist, g, t, adaylar, n=15):
    """Europe PMC (yalnız İngilizce sorgu) sonuçlarını DOI/başlıkla tekilleştirerek ekler."""
    try:
        kayitlar = mp.europepmc_ara(ist, g["terim"]["en"], n=n)
    except mp.Erisilemedi as e:
        return {"durum": "erisilemedi", "neden": e.neden, "sayi": 0, "yeni": 0}
    mevcut = {a.get("doi") for a in adaylar if a.get("doi")} | {re.sub(r"\W+", " ", (a.get("baslik") or "").lower()).strip() for a in adaylar}
    yeni = 0
    for k in kayitlar:
        bkey = re.sub(r"\W+", " ", (k.get("baslik") or "").lower()).strip()
        if not bkey or k.get("doi") in mevcut or bkey in mevcut:
            for a in adaylar:  # aynı yayın: bulan listesine eklenir, ikinci kez sayılmaz
                if (k.get("doi") and a.get("doi") == k.get("doi")) or re.sub(r"\W+", " ", (a.get("baslik") or "").lower()).strip() == bkey:
                    a["bulan"].append("europepmc:en")
                    a["acik_kopyalar"] = sorted(set(a.get("acik_kopyalar") or []) | set(k.get("acik_kopyalar") or []))
                    a["ozet"] = a.get("ozet") or k.get("ozet")
            continue
        adaylar.append({**k, "anahtar": k["kimlik"] or "baslik:" + bkey, "bulan": ["europepmc:en"],
                        "cozumler": ck.cozum_cumleleri(k.get("ozet"), t)})
        mevcut |= {k.get("doi"), bkey}
        yeni += 1
    return {"durum": "sonuc_var" if kayitlar else "sonuc_yok", "sayi": len(kayitlar), "yeni": yeni, "neden": None}


def cc_mi(lisans):
    lis = (lisans or "").lower()
    return lis.startswith("cc") or "creativecommons.org" in lis


def pdf_metni(raw, sayfa=25):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(raw)) as pdf:
        return "\n".join((pg.extract_text() or "") for pg in pdf.pages[:sayfa])


def tam_metin(ist, adaylar, t, g, okuma_ust=2, deneme_ust=5):
    """İlgili ve CC lisanslı adaylar: önce Europe PMC tam metin (PMC), yoksa OpenAlex'teki açık PDF."""
    out = []
    ilgi_desen = desen(g["konu"] + g["cozum"])
    for a in adaylar:
        if sum(x["durum"] == "okundu" for x in out) >= okuma_ust or len(out) >= deneme_ust:
            break
        if a["denetim"]["karar"] != "ilgili" or not cc_mi(a.get("lisans")):
            continue
        pmc = next((m.group(1).upper() for u in a.get("acik_kopyalar") or [] for m in [ck.PMC_URL.match(u or "")] if m), None)
        kayit = {"doi": a.get("doi"), "lisans": a.get("lisans"), "yol": None, "durum": None}
        try:
            if pmc:
                kayit["yol"] = f"Europe PMC tam metin {pmc}"
                metin = ck.europepmc_tam_metin(ist, pmc)
            elif a.get("doi"):
                w = ist.json(f"https://api.openalex.org/works/doi:{a['doi']}?select=best_oa_location,locations")
                urls = [(w.get("best_oa_location") or {}).get("pdf_url")] + [x.get("pdf_url") for x in w.get("locations") or [] if x.get("is_oa")]
                pdf = next((u for u in urls if u and u.startswith("https://")), None)
                if not pdf:
                    continue
                kayit["yol"] = f"açık PDF {pdf}"
                raw = ist.ham(pdf)
                if raw[:5] != b"%PDF-":
                    raise ValueError("PDF değil")
                metin = pdf_metni(raw)
            else:
                continue
        except mp.Erisilemedi as e:
            kayit["durum"] = f"erişilemedi: {e.neden}"
            out.append(kayit)
            continue
        except Exception as e:  # noqa: BLE001 — bozuk belge kayda geçer
            kayit["durum"] = f"ayrıştırılamadı: {type(e).__name__}"
            out.append(kayit)
            continue
        cum = ck.cumleler(metin)
        sonuc = [{"cumle": kisalt(c["cumle"]), "sinif": cumle_sinifi(c["cumle"], ilgi_desen),
                  "birimler": sorted({m.group(0).strip() for m in BIRIM.finditer(c["cumle"])})[:6]}
                 for c in ck.cozum_cumleleri(metin, t, en_cok=10)]
        tur, duzey = calisma_turu(metin[:15000])
        kayit.update(durum="okundu", sozcuk=len(metin.split()), calisma_turu=tur, kanit_duzeyi=duzey, cumleler=sonuc,
                     basarisiz=[kisalt(c) for c in cum if SIFIR.search(c)][:3],
                     orneklem=sorted({m.group(0) for c in cum for m in re.finditer(
                         r"\bn\s*=\s*\d[\d,]*|\b\d[\d,]*\s+(?:cows|heifers|calves|animals|plants|plots|farms|trees|herds|replicates|sites|fields)\b", c, re.I)})[:8])
        out.append(kayit)
    return out


def kurumlar(ist, sorgu):
    """OpenAlex gruplama: konudaki yayınların kurum ve ülke dağılımı (2010+)."""
    out = {}
    for alan, anahtar in (("authorships.institutions.lineage", "kurumlar"), ("authorships.countries", "ulkeler")):
        url = "https://api.openalex.org/works?" + up.urlencode({"search": sorgu, "filter": "from_publication_date:2010-01-01",
                                                                 "group_by": alan}, safe=":,")
        try:
            grup = ist.json(url).get("group_by") or []
            out[anahtar] = [{"ad": x.get("key_display_name"), "sayi": x.get("count")} for x in grup[:12]]
            if anahtar == "ulkeler":
                out["turkiye"] = next((x.get("count") for x in grup if (x.get("key") or "").upper().endswith("TR")), 0)
        except (mp.Erisilemedi, ValueError, KeyError) as e:
            out[anahtar] = {"hata": getattr(e, "neden", type(e).__name__)}
    return out


def sadelestir(a):
    return {"anahtar": a["anahtar"], "doi": a.get("doi"), "baslik": kisalt(a.get("baslik"), 220), "yil": a.get("yil"),
            "dil": a.get("dil"), "dergi": a.get("dergi"), "url": a.get("url"), "acik_erisim": a.get("acik_erisim"),
            "lisans": a.get("lisans"), "bulan": sorted(set(a.get("bulan") or [])),
            "turkce_ya_da_tr": "TR" in (a.get("ulkeler") or []) or a.get("dil") == "tr" or bool(re.search(r"[ğşıİĞŞ]", a.get("baslik") or "")),
            **a["denetim"]}


EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")


def kisisel_temizle(metin):
    """Tam metinden gelen yazar e-postası gibi kişisel verileri maskeler (kişisel veri toplanmaz)."""
    return EPOSTA.sub("[e-posta silindi]", metin)


def hiz_siniri(paralel):
    for h in list(mp.ARALIK):
        mp.ARALIK[h] = max(mp.ARALIK[h], 1.0) * paralel


def tara(g, ortak, ist, n=12):
    t, anahtar = terim_sozlugu(g)
    t0 = time.monotonic()
    sonuc = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=SAGLAYICI, diller=DILLER, n=n, t=t, metin_ust=0)
    adaylar = sonuc["adaylar"]
    epmc = epmc_ekle(ist, g, t, adaylar)
    for a in adaylar:
        a["denetim"] = denetle(a, g, ortak)
    sira = sorted(adaylar, key=lambda a: ({"ilgili": 0, "belirsiz": 1}.get(a["denetim"]["karar"], 2),
                                          a["denetim"].get("kanit_duzeyi", 9),
                                          -sum(c["sinif"] == "bulgu" for c in a["denetim"].get("cumleler") or []), -(a.get("yil") or 0)))
    tm = tam_metin(ist, sira, t, g)
    kur = kurumlar(ist, g["terim"]["en"])
    dis = [a for a in sira if a["denetim"]["karar"] == "dışlandı"]
    return {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "soru": g["soru"], "sorgular": sonuc["sorgular"],
            "denemeler": sonuc["denemeler"] + [{"saglayici": "europepmc", "dil": "en", **epmc}],
            "ham_sonuc": sonuc["ozet"]["ham_sonuc"] + epmc.get("sayi", 0), "tekil_aday": len(adaylar),
            "adaylar": [sadelestir(a) for a in sira if a["denetim"]["karar"] != "dışlandı"][:60],
            "dislanan": {"sayi": len(dis), "ornek": [{"baslik": kisalt(a.get("baslik"), 140), "neden": a["denetim"]["neden"]} for a in dis[:12]]},
            "tam_metin": tm, "kurum_ulke": kur, "robots_reddi": sonuc["robots_reddi"],
            "sure_sn": round(time.monotonic() - t0, 1), "ram_mb_tepe": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "uygulanan_dersler": ortak.get("uygulanan_dersler", []),
            "publish_enabled": False}


def ek_tur(g, ortak, ist, hedef, n=15):
    """İkinci tur: zayıf görevde İngilizce alternatif sorgular (her sağlayıcı + Europe PMC). Yeni yayın denetlenir, DOI/başlıkla
    tekilleştirilerek eklenir; ilgili ve CC lisanslı yeni adaylarda tam metin denenir."""
    r = json.loads(hedef.read_text(encoding="utf-8"))
    t, anahtar = terim_sozlugu(g)
    t0 = time.monotonic()
    # D09: dışlama listesi sonradan genişlerse eldeki adaylar da yeniden denetlenir (başlık + saklanan cümleler).
    dis = desen(g.get("dislama", []) + ortak["ortak_dislama"])
    for a in r["adaylar"]:
        metin = kucuk((a.get("baslik") or "") + " " + " ".join(c["cumle"] for c in a.get("cumleler") or []))
        if dis and a.get("karar") != "dışlandı" and dis.search(metin):
            a.update(karar="dışlandı", neden="dışlama terimi (yeniden denetim): " + dis.search(metin).group(0).strip())
            r["dislanan"]["sayi"] += 1
    anahtarlar = {a.get("doi") for a in r["adaylar"] if a.get("doi")} | {re.sub(r"\W+", " ", (a.get("baslik") or "").lower()).strip() for a in r["adaylar"]}
    yeni_ham, eklenen, yeniler = 0, 0, []
    for q in g.get("ek_sorgu") or []:
        t2 = copy.deepcopy(t)
        t2["sorunlar"][anahtar] = {"en": q}
        sonuc = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=SAGLAYICI, diller=["en"], n=n, t=t2, metin_ust=0)
        adaylar = sonuc["adaylar"]
        epmc = epmc_ekle(ist, {**g, "terim": {"en": q}}, t2, adaylar)
        yeni_ham += sonuc["ozet"]["ham_sonuc"] + epmc.get("sayi", 0)
        r["denemeler"] += sonuc["denemeler"] + [{"saglayici": "europepmc", "dil": "en", "sorgu": q, **epmc}]
        r["sorgular"].append(["en (ikinci tur)", q])
        for a in adaylar:
            k = re.sub(r"\W+", " ", (a.get("baslik") or "").lower()).strip()
            if (a.get("doi") and a["doi"] in anahtarlar) or k in anahtarlar:
                continue
            anahtarlar |= {a.get("doi"), k}
            a["denetim"] = denetle(a, g, ortak)
            if a["denetim"]["karar"] == "dışlandı":
                r["dislanan"]["sayi"] += 1
                continue
            yeniler.append(a)
            eklenen += 1
    okunan = sum(x.get("durum") == "okundu" for x in r["tam_metin"])
    if okunan < 2:
        r["tam_metin"] += tam_metin(ist, sorted(yeniler, key=lambda a: a["denetim"].get("kanit_duzeyi", 9)), t, g, okuma_ust=2 - okunan)
    r["adaylar"] += [sadelestir(a) for a in yeniler]
    r["adaylar"].sort(key=lambda a: ({"ilgili": 0, "belirsiz": 1}.get(a["karar"], 2), a.get("kanit_duzeyi", 9),
                                     -sum(c["sinif"] == "bulgu" for c in a["cumleler"]), -(a.get("yil") or 0)))
    r["ham_sonuc"] += yeni_ham
    r["tekil_aday"] += eklenen
    r["ikinci_tur"] = {"sorgular": g.get("ek_sorgu"), "ham": yeni_ham, "eklenen": eklenen, "sure_sn": round(time.monotonic() - t0, 1)}
    r["sure_sn"] = round(r["sure_sn"] + time.monotonic() - t0, 1)
    r["ram_mb_tepe"] = max(r["ram_mb_tepe"], round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1))
    hedef.write_text(kisisel_temizle(json.dumps(r, ensure_ascii=False, indent=1)), encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("komut", choices=["tara", "ek"])
    p.add_argument("--yalniz")
    p.add_argument("--paralel", type=int, default=1)
    p.add_argument("--butce-sn", type=float, default=1500)
    a = p.parse_args(argv)
    hiz_siniri(a.paralel)
    cfg = ayar()
    sec = {int(x) for x in a.yalniz.split(",")} if a.yalniz else None
    ist = istemci()
    bas = time.monotonic()
    (CIKTI / "ham").mkdir(parents=True, exist_ok=True)
    if a.komut == "ek":
        for g in cfg["gorevler"]:
            hedef = CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json"
            if (sec and g["no"] not in sec) or not hedef.exists() or time.monotonic() - bas > a.butce_sn:
                continue
            try:
                r = ek_tur(g, cfg, ist, hedef)
                print(f"{g['no']:02d} ikinci tur: {json.dumps(r['ikinci_tur'], ensure_ascii=False)}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"{g['no']:02d} ikinci tur hata: {type(e).__name__}: {e}"[:300], flush=True)
        return
    for g in cfg["gorevler"]:
        if sec and g["no"] not in sec:
            continue
        if time.monotonic() - bas > a.butce_sn:
            print(f"{g['no']:02d} bütçe doldu, başlatılmadı", flush=True)
            continue
        try:
            r = tara(g, cfg, ist)
        except Exception as e:  # noqa: BLE001 — görev çökmesi kayda geçer, diğerleri sürer
            r = {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "hata": f"{type(e).__name__}: {e}"[:300]}
        (CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json").write_text(kisisel_temizle(json.dumps(r, ensure_ascii=False, indent=1)), encoding="utf-8")
        ad = r.get("adaylar") or []
        print(f"{g['no']:02d} {g['baslik']}: ham {r.get('ham_sonuc')} tekil {r.get('tekil_aday')} ilgili "
              f"{sum(x['karar'] == 'ilgili' for x in ad)} dışlanan {(r.get('dislanan') or {}).get('sayi')} bulgu "
              f"{sum(c['sinif'] == 'bulgu' for x in ad for c in x['cumleler'])} tam metin "
              f"{sum(x['durum'] == 'okundu' for x in r.get('tam_metin') or [])} {r.get('sure_sn')} sn {r.get('hata') or ''}", flush=True)


if __name__ == "__main__":
    main()
