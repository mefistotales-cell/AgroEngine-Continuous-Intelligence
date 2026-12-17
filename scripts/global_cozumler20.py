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

from app import arastirma_dersleri as ad  # noqa: E402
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
    """Etkin derslerin dışlama ve arka plan kurallarını çalışma ayarına ekler (ortak modül app.arastirma_dersleri)."""
    global ARKA_PLAN
    cfg = ad.dersleri_uygula(cfg, ders_listesi)
    kal = [x for d in ders_listesi if (d.get("kural") or {}).get("tur") == "arka_plan_kalibi" for x in d["kural"]["kaliplar"]]
    ARKA_PLAN = re.compile(ad.ARKA_PLAN.pattern + ("|" + "|".join(re.escape(x) for x in kal) if kal else ""), re.I)
    return cfg


def ayar():
    return dersleri_uygula(json.loads(GOREV.read_text(encoding="utf-8")), dersler())


desen = ad.desen  # sondaki boşluk tam sözcük demektir (D11)
kucuk = ad.kucuk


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
KARSILASTIRMA = ad.KARSILASTIRMA
ARKA_PLAN = ad.ARKA_PLAN
SIFIR = ad.SIFIR
BIRIM = ad.BIRIM
SURE = re.compile(r"\b(\d+|two|three|four|five|six|ten)[- ](years?|seasons?|growing seasons|yıl|sezon|años|anos|ans|jahre)\b", re.I)
FIRMA = re.compile(r"®|™|\b(Ltd|Inc\.|GmbH|S\.A\.|company|manufacturer|commercial product|proprietary|firma|şirket)\b")


BASLIK_DERLEME = re.compile(r"\b(scoping|literature|critical|narrative|state[- ]of[- ]the[- ]art)\s+review|\breview\b|perspectives?\b|"
                            r"derleme|overview|revisión|revisão|synthèse|übersicht", re.I)


def calisma_turu(metin, baslik=None):
    """Başlık kendini derleme/meta-analiz olarak tanımlıyorsa tür başlıktan gelir: özette geçen "field" ya da
    "greenhouse" sözcüğü derlemeyi saha denemesi yapmaz (sınav 100: başlığı derleme olan 19 yayının 8'i yanlış türde)."""
    if baslik:
        for tur_adi, duzey, d in TUR[:2]:
            if re.search(d, baslik, re.I):
                return tur_adi, duzey
        if BASLIK_DERLEME.search(baslik):
            return "derleme", 4
    for tur_adi, duzey, d in TUR:
        if re.search(d, metin or "", re.I):
            return tur_adi, duzey
    return "belirsiz", 5


def cumle_sinifi(c, ilgi_desen):
    if ad.etkisiz(c):
        return "etkisiz/başarısız"
    if ARKA_PLAN.search(c):
        return "arka plan"
    sayi = ck.SAYI.search(ck.ATIF_NO.sub(" ", c))
    if ilgi_desen is not None and not ilgi_desen.search(kucuk(c)):  # None: ilgi yayından devralındı (D10)
        return "soruyla ilişkisiz"
    if sayi and ad.karsilastirmali(c) and BIRIM.search(c):  # D08: birimsiz sayı bulgu değildir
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
        # Başlığında konu terimi olan tarım yayını, görevin dar çözüm listesindeki bir terimi taşımasa da ilgilidir
        # (sınav 100: kaçırılan 12 doğru yayının 9'u yalnız bu yüzden elendi; bağımsız sınav-50 örnekleminde duyarlılık
        # 0,733 -> 0,911, F1 0,795 -> 0,820).
        if not (var["konu"] and var["tarim"] and konu.search(kucuk(a.get("baslik") or ""))):
            return {"karar": "dışlandı", "neden": "konu ya da çözüm terimi yok", "eslesme": var}
        var["baslikta_konu"] = True
    karar = "ilgili" if var["tarim"] else "belirsiz"
    tur, duzey = calisma_turu(ham, a.get("baslik"))
    ilgi_desen = None if karar == "ilgili" and ad.cumle_ilgisi_devralinir() else desen(g["konu"] + g["cozum"])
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


# Başarısız erişim hafızası (acil düzeltme 2, 14 Aralık 2026). Sınav 100'de 1. turda erişilemeyen 23 DOI 2. turda
# yeniden istendi. Kalıcı hatalar (izin yok, bulunamadı, robots, PDF değil) HAFIZA_GUN gün yeniden denenmez; geçici
# hatalar (429, 5xx, bağlantı, zaman aşımı) her çalıştırmada yeniden denenir. Aynı hosttan HOST_ESIK kez izin reddi
# (401/403/robots) alınmışsa o hosttaki başka belgeler de istenmez. Erişim engeli aşılmaz; yalnız boşa istek kesilir.
KALICI = re.compile(r"HTTP (?:401|403|404|410|451)\b|robots\.txt|PDF değil|ayrıştırılamadı", re.I)
ENGEL = re.compile(r"HTTP (?:401|403)\b|robots\.txt", re.I)
HAFIZA_GUN, HOST_ESIK = 30, 2


def kalici_hata(durum):
    return bool(durum) and (durum.startswith("erişilemedi") or durum.startswith("ayrıştırılamadı")) and bool(KALICI.search(durum))


def taze(ts, gun=HAFIZA_GUN, simdi=None):
    """`ts` (ISO, Z) son `gun` gün içinde mi; tarihsiz kayıt taze sayılmaz (yeniden denenir)."""
    try:
        t = time.mktime(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
    except (TypeError, ValueError):
        return False
    return (simdi if simdi is not None else time.time()) - t <= gun * 86400


def host(yol):
    m = re.search(r"https?://([^/\s]+)", yol or "")
    return m.group(1).lower() if m else None


def hafiza(g, kok=None):
    """Aramadan önce hafıza: önceki çalıştırmaların ham kayıtlarında (reports/*/ham/*.json) bu göreve uyan ilgili
    yayınlar ve okunmuş tam metinler. Ağ isteği yok. Eşleşme başlıkta konu + çözüm terimiyle (özet depoda yok);
    eski cümleler bugünkü kurallarla yeniden sınıflanır."""
    kok = Path(kok or ROOT / "reports")
    konu, coz = desen(g["konu"]), desen(g["cozum"])
    ilgi_desen = desen(g["konu"] + g["cozum"])
    yayin, tam, basarisiz, engel = {}, {}, {}, {}
    for f in sorted(kok.glob("*/ham/*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        kaynak = f"{f.parent.parent.name}/{f.stem}"
        for a in r.get("adaylar") or []:
            b = kucuk(a.get("baslik"))
            if a.get("karar") != "ilgili" or not (konu and coz and konu.search(b) and coz.search(b)):
                continue
            yayin.setdefault(a.get("doi") or a.get("anahtar"), {
                "doi": a.get("doi"), "baslik": a.get("baslik"), "kaynak": kaynak,
                "bulgu": [c["cumle"] for c in a.get("cumleler") or [] if cumle_sinifi(c["cumle"], ilgi_desen) == "bulgu"]})
        for t in r.get("tam_metin") or []:
            if t.get("durum") == "okundu" and t.get("doi"):
                tam.setdefault(t["doi"].lower(), {**t, "kaynak": kaynak})
            elif kalici_hata(t.get("durum")) and t.get("doi") and taze(r.get("ts")):
                k = {"doi": t["doi"], "durum": t["durum"], "kaynak": kaynak, "ts": r.get("ts"), "host": host(t.get("yol"))}
                basarisiz.setdefault(t["doi"].lower(), k)
    for k in basarisiz.values():
        if k["host"] and ENGEL.search(k["durum"]):
            engel[k["host"]] = engel.get(k["host"], 0) + 1
    return {"yayin": list(yayin.values()), "tam_metin": tam, "basarisiz": basarisiz,
            "engelli_host": {h: n for h, n in engel.items() if n >= HOST_ESIK}}


# Kaynak ve dil seçiminde deneyim hafızası (acil düzeltme 3, 14 Aralık 2026). Önceki çalıştırmaların denemeleri ve
# ilgili adaylarının `bulan` listesinden her (sağlayıcı, dil) birleşiminin deneme başına yalnız kendisinin bulduğu
# ilgili yayın sayısı çıkar. Son VERIM_GUN günde en az VERIM_EN_AZ kez denenmiş ve bu oran VERIM_ESIK altında kalan
# birleşim atlanır. Atlanan birleşim yeni kayıt üretmediği için VERIM_GUN gün sonra kendiliğinden yeniden denenir.
VERIM_GUN, VERIM_EN_AZ, VERIM_ESIK = 60, 20, 0.05


def verim(kok=None, simdi=None):
    """{(sağlayıcı, dil): {"deneme", "ilgili", "ozgun", "erisilemedi"}} — ağ isteği yok."""
    kok = Path(kok or ROOT / "reports")
    out = {}
    for f in sorted(kok.glob("*/ham/*.json")):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not taze(r.get("ts"), VERIM_GUN, simdi):
            continue
        for d in r.get("denemeler") or []:
            if d.get("durum") == "atlandi":
                continue
            x = out.setdefault((d.get("saglayici"), d.get("dil")), {"deneme": 0, "ilgili": 0, "ozgun": 0, "erisilemedi": 0})
            x["deneme"] += 1
            x["ilgili"] += d.get("ilgili") or 0
            x["erisilemedi"] += d.get("durum") == "erisilemedi"
        for a in r.get("adaylar") or []:
            bulan = set(a.get("bulan") or [])
            if a.get("karar") == "ilgili" and len(bulan) == 1:
                k = tuple(next(iter(bulan)).split(":", 1))
                if k in out:
                    out[k]["ozgun"] += 1
    return out


def verimsiz(v, en_az=VERIM_EN_AZ, esik=VERIM_ESIK):
    """Atlanacak birleşimler ve gerekçeleri. Erişim hatası (429) verimsizlik sayılmaz: o istemcinin işidir."""
    return {k: f"verim hafızası: {x['deneme']} denemede {x['ozgun']} özgün ilgili yayın" for k, x in v.items()
            if x["deneme"] - x["erisilemedi"] >= en_az and x["ozgun"] / (x["deneme"] - x["erisilemedi"]) < esik}


def cc_mi(lisans):
    lis = (lisans or "").lower()
    return lis.startswith("cc") or "creativecommons.org" in lis


def pdf_metni(raw, sayfa=25):
    import pdfplumber
    with pdfplumber.open(io.BytesIO(raw)) as pdf:
        return "\n".join((pg.extract_text() or "") for pg in pdf.pages[:sayfa])


def sekil_ozeti(raw, sayfa=25, ornek=3):
    """Açık PDF'teki vektörel grafiklerden okunan değerler (app.sekil_verisi). Değerler doğrulanmamıştır: kayda
    yalnız özet ve birkaç örnek girer, bilgi hazinesine yazılmaz."""
    import pdfplumber
    from app import sekil_verisi as sv
    try:
        with pdfplumber.open(io.BytesIO(raw)) as pdf:
            s = [x for i, pg in enumerate(pdf.pages[:sayfa], 1) for x in sv.sayfa_sekilleri(pg, i)]
    except Exception as e:  # noqa: BLE001 — şekil okuma tam metni düşürmez
        return {"hata": type(e).__name__}
    okunan = [x for x in s if x["durum"] == "okundu"]
    return {"sekil": len(s), "okunan": len(okunan), "raster": sum(x["durum"].startswith("raster") for x in s),
            "uyari": sv.UYARI, "ornek": okunan[:ornek]}


def tam_metin(ist, adaylar, t, g, okuma_ust=2, deneme_ust=5, bitis=None, onceki=None, basarisiz=None, engelli_host=None):
    """İlgili ve CC lisanslı adaylar: önce Europe PMC tam metin (PMC), yoksa OpenAlex'teki açık PDF.
    `bitis` (time.monotonic) geçildiyse yeni belge istenmez (D06). `onceki` (hafiza()["tam_metin"]): daha önce
    okunmuş belge yeniden indirilmez, kaydı bugünkü kurallarla kullanılır. `basarisiz`/`engelli_host`
    (hafiza()): kalıcı hata veren DOI ya da izin reddeden host yeniden istenmez; atlanan kayıt deneme hakkı tüketmez."""
    out = []

    def denenen():
        return sum(not str(x.get("durum", "")).startswith("atlandı: hafıza") for x in out)
    ilgi_desen = desen(g["konu"] + g["cozum"])
    for a in adaylar:
        if sum(x["durum"] == "okundu" for x in out) >= okuma_ust or denenen() >= deneme_ust:
            break
        if bitis is not None and time.monotonic() > bitis:
            out.append({"doi": None, "durum": "atlandı: D06 süre sınırı"})
            break
        if a["denetim"]["karar"] != "ilgili" or not cc_mi(a.get("lisans")):
            continue
        eski = (onceki or {}).get((a.get("doi") or "").lower())
        if eski:
            out.append({**{k: v for k, v in eski.items() if k != "kaynak"}, "yol": f"hafıza: {eski['kaynak']} ({eski.get('yol')})",
                        "cumleler": [{**c, "sinif": cumle_sinifi(c["cumle"], ilgi_desen)} for c in eski.get("cumleler") or []]})
            continue
        hata = (basarisiz or {}).get((a.get("doi") or "").lower())
        if hata:
            out.append({"doi": a.get("doi"), "lisans": a.get("lisans"), "yol": f"hafıza: {hata['kaynak']}",
                        "durum": f"atlandı: hafızada kalıcı erişim hatası ({hata['durum']})"})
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
                if host(pdf) in (engelli_host or {}):
                    kayit["durum"] = f"atlandı: hafızada izin reddeden host ({host(pdf)}, {engelli_host[host(pdf)]} kez)"
                    out.append(kayit)
                    continue
                raw = ist.ham(pdf)
                if raw[:5] != b"%PDF-":
                    raise ValueError("PDF değil")
                metin = pdf_metni(raw)
                kayit["sekiller"] = sekil_ozeti(raw)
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


EPOSTA = ad.EPOSTA
kisisel_temizle = ad.kisisel_temizle


def hiz_siniri(paralel):
    for h in list(mp.ARALIK):
        mp.ARALIK[h] = max(mp.ARALIK[h], 1.0) * paralel


def tara(g, ortak, ist, n=12):
    t, anahtar = terim_sozlugu(g)
    t0 = time.monotonic()
    ust = ortak.get("gorev_ust_sn")  # D06: üst süre aşılınca pahalı adımlar atlanır, arama yarıda kesilmez
    atlanan = []

    def sure_var(adim):
        if ust and time.monotonic() - t0 > ust:
            atlanan.append(adim)
            return False
        return True
    haf = hafiza(g)  # aramadan önce: önceki çalıştırmalar
    atla = verimsiz(verim())  # deneyim hafızası: verimsiz sağlayıcı/dil birleşimleri
    sonuc = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=SAGLAYICI, diller=DILLER, n=n, t=t, metin_ust=0,
                      ders_dislama=False, atla=atla)  # dersler denetle() içinde uygulanır; dışlananlar raporda sayılır
    adaylar = sonuc["adaylar"]
    epmc = epmc_ekle(ist, g, t, adaylar) if sure_var("europepmc") else {"durum": "atlandi", "neden": "D06 süre sınırı", "sayi": 0, "yeni": 0}
    for a in adaylar:
        a["denetim"] = denetle(a, g, ortak)
    sira = sorted(adaylar, key=lambda a: ({"ilgili": 0, "belirsiz": 1}.get(a["denetim"]["karar"], 2),
                                          a["denetim"].get("kanit_duzeyi", 9),
                                          -sum(c["sinif"] == "bulgu" for c in a["denetim"].get("cumleler") or []), -(a.get("yil") or 0)))
    tm = tam_metin(ist, sira, t, g, bitis=t0 + ust if ust else None, onceki=haf["tam_metin"], basarisiz=haf["basarisiz"],
                   engelli_host=haf["engelli_host"])
    if ust and any(x.get("durum") == "atlandı: D06 süre sınırı" for x in tm):
        atlanan.append("tam_metin")
        tm = [x for x in tm if x.get("durum") != "atlandı: D06 süre sınırı"]
    kur = kurumlar(ist, g["terim"]["en"]) if sure_var("kurum_ulke") else {"atlandi": "D06 süre sınırı"}
    dis = [a for a in sira if a["denetim"]["karar"] == "dışlandı"]
    return {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "soru": g["soru"], "sorgular": sonuc["sorgular"],
            "denemeler": sonuc["denemeler"] + [{"saglayici": "europepmc", "dil": "en", **epmc}],
            "ham_sonuc": sonuc["ozet"]["ham_sonuc"] + epmc.get("sayi", 0), "tekil_aday": len(adaylar),
            "adaylar": [sadelestir(a) for a in sira if a["denetim"]["karar"] != "dışlandı"][:60],
            "dislanan": {"sayi": len(dis), "ornek": [{"baslik": kisalt(a.get("baslik"), 140), "neden": a["denetim"]["neden"]} for a in dis[:12]]},
            "tam_metin": tm, "kurum_ulke": kur, "robots_reddi": sonuc["robots_reddi"],
            "sure_sn": round(time.monotonic() - t0, 1), "ram_mb_tepe": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "uygulanan_dersler": ortak.get("uygulanan_dersler", []),
            "sure_siniri": {"ust_sn": ust, "atlanan": atlanan},
            "hafiza": {"onceki_ilgili_yayin": len(haf["yayin"]), "bugunku_kurallarla_bulgu": sum(len(y["bulgu"]) for y in haf["yayin"]),
                       "yeniden_indirilmeyen_tam_metin": sum(x.get("durum") == "okundu" and str(x.get("yol", "")).startswith("hafıza:") for x in tm),
                       "atlanan_kalici_hata": sum(str(x.get("durum", "")).startswith("atlandı: hafıza") for x in tm),
                       "engelli_host": haf["engelli_host"],
                       "ornek": [{k: y[k] for k in ("doi", "baslik", "kaynak")} | {"bulgu": y["bulgu"][:2]}
                                 for y in sorted(haf["yayin"], key=lambda y: -len(y["bulgu"]))[:10]]},
            "publish_enabled": False}


def ek_tur(g, ortak, ist, hedef, n=15, atla=None):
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
    # Deneyim hafızası ikinci turda da geçerli: çağıran vermezse tara() ile aynı verim hafızasından hesaplanır.
    if atla is None:
        atla = verimsiz(verim())
    for q in g.get("ek_sorgu") or []:
        t2 = copy.deepcopy(t)
        t2["sorunlar"][anahtar] = {"en": q}
        sonuc = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=SAGLAYICI, diller=["en"], n=n, t=t2, metin_ust=0,
                          ders_dislama=False, atla=atla)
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
        haf = hafiza(g)
        r["tam_metin"] += tam_metin(ist, sorted(yeniler, key=lambda a: a["denetim"].get("kanit_duzeyi", 9)), t, g, okuma_ust=2 - okunan,
                                    onceki=haf["tam_metin"], basarisiz=haf["basarisiz"], engelli_host=haf["engelli_host"])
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
        hedef = CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json"
        if hedef.exists():
            try:
                eski = json.loads(hedef.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                eski = {}
            if not eski.get("hata"):
                print(f"{g['no']:02d} mevcut kayıt, atlandı", flush=True)
                continue
        if time.monotonic() - bas > a.butce_sn:
            print(f"{g['no']:02d} bütçe doldu, başlatılmadı", flush=True)
            continue
        try:
            r = tara(g, cfg, ist)
        except Exception as e:  # noqa: BLE001 — görev çökmesi kayda geçer, diğerleri sürer
            r = {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "hata": f"{type(e).__name__}: {e}"[:300]}
        hedef.write_text(kisisel_temizle(json.dumps(r, ensure_ascii=False, indent=1)), encoding="utf-8")
        ad = r.get("adaylar") or []
        print(f"{g['no']:02d} {g['baslik']}: ham {r.get('ham_sonuc')} tekil {r.get('tekil_aday')} ilgili "
              f"{sum(x['karar'] == 'ilgili' for x in ad)} dışlanan {(r.get('dislanan') or {}).get('sayi')} bulgu "
              f"{sum(c['sinif'] == 'bulgu' for x in ad for c in x['cumleler'])} tam metin "
              f"{sum(x['durum'] == 'okundu' for x in r.get('tam_metin') or [])} {r.get('sure_sn')} sn {r.get('hata') or ''}", flush=True)
    kalan = 0
    for g in cfg["gorevler"]:
        if sec and g["no"] not in sec:
            continue
        hedef = CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json"
        if not hedef.exists():
            kalan += 1
    print(json.dumps({"asama": "tara", "devam": kalan > 0, "kalan": kalan}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
