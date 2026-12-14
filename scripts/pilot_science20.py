"""AgroEngine V7 — 20 görevli bilimsel araştırma pilotu (maliyet yok). Çıktı: reports/pilot-science-20/.

Mevcut motorlar kullanılır, değiştirilmez:
  app.cozum_kesfi.kesfet  → OpenAlex, Europe PMC, Crossref, DOAJ, Semantic Scholar (robots kapısı, host başına hız sınırı)
  app.cozum_kesfi.europepmc_tam_metin → CC lisanslı PMC tam metni (resmî REST API, JATS XML)
Görev terimleri config/bilim_pilot20_gorevler.json'dadır. Özet ve tam metin saklanmaz; yalnız ≤300 karakterlik alıntı.
Bilgi hazinesine yazılmaz (tek yazar kuralı); publish_enabled false.

    python3 -I scripts/pilot_science20.py tara [--yalniz 1,2] [--butce-sn 1800]
"""
import argparse
import copy
import json
import re
import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import cozum_kesfi as ck  # noqa: E402
from app import multilingual_pilot as mp  # noqa: E402

GOREV = ROOT / "config" / "bilim_pilot20_gorevler.json"
CIKTI = ROOT / "reports" / "pilot-science-20"
DILLER = ["en", "tr", "de", "fr", "es", "pt", "ja", "zh"]
ALINTI = 300

# Teknolojik aşama: başlık+özet/tam metinde geçen ifadelere göre OTOMATİK ön sınıf (editör doğrulaması gerekir).
ASAMA = [("ticari", r"\bcommerciali[sz]\w*|\bmarket(ed|ing)? product|\bon the market\b|\bcommercial (product|scale|farms?)\b"),
         ("saha", r"\bfield (trial|experiment|stud|condition|test)\w*|\bon-farm\b|\bcommercial farm|\bfarm(s)? in\b|"
                  r"\btarla (denemesi|koşul)\w*|\bFeldversuch|\bessai au champ|\bensayo de campo|\bensaio de campo|\bherd\b"),
         ("prototip", r"\bprototype\w*|\bproof[- ]of[- ]concept|\bwe (developed|designed|built)\b|\bpilot (system|plant|scale)"),
         ("laboratuvar", r"\bin vitro\b|\blaborator\w*|\bgrowth chamber|\bpot (experiment|trial)|\bgreenhouse (experiment|trial|condition)|"
                         r"\bhydroponic|\bin silico\b|\bmodel(l)?ing study|\bsimulat\w*")]
YONTEM = re.compile(r"\b(randomi[sz]ed|control group|untreated control|replicat\w*|split[- ]plot|block design|RCBD|"
                    r"double[- ]blind|case[- ]control|cross[- ]over|Latin square|ANOVA|mixed model|cross-validation)\b", re.I)
ORNEKLEM = re.compile(r"\b(?:n\s*=\s*\d[\d,]*|\d[\d,]*\s+(?:cows|heifers|steers|calves|bulls|sheep|ewes|lambs|goats|pigs|"
                      r"broilers|hens|animals|plants|seedlings|plots|replicates|farms|herds|colonies|hives|genotypes|"
                      r"accessions|cultivars|varieties|lines|isolates|strains|samples|images|sites|locations|fields))\b", re.I)
SIFIR = re.compile(r"\b(no significant|not significant\w*|did not (affect|differ|change|improve|increase|reduce)|"
                   r"no (effect|difference)|non-?significant|unaffected|anlamlı (bir )?fark (bulunmadı|yok)|"
                   r"inconsistent|contradict\w*|conflicting)\b", re.I)


def gorevler():
    return json.loads(GOREV.read_text(encoding="utf-8"))["gorevler"]


def terim_sozlugu(g):
    """Mevcut keşif terimlerine görevin sorununu ekler (motor kodu değişmez; yalnız sözlük kopyası)."""
    t = copy.deepcopy(ck.terimler())
    anahtar = "bp_" + g["ad"]
    t["sorunlar"][anahtar] = g["terim"]
    t.setdefault("cekirdek", {})[anahtar] = g["cekirdek"]
    return t, anahtar


def asama(metin):
    for ad, desen in ASAMA:
        if re.search(desen, metin or "", re.I):
            return ad
    return "belirsiz"


def kisalt(s, n=ALINTI):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def pdf_metni(raw, sayfa=20):
    """İzinli (CC) PDF'in metni, pdfplumber ile; bellekte işlenir, diske yazılmaz, saklanmaz."""
    import io
    import pdfplumber
    with pdfplumber.open(io.BytesIO(raw)) as pdf:
        return "\n".join((pg.extract_text() or "") for pg in pdf.pages[:sayfa])


def cc_mi(lisans):
    """Creative Commons lisansı mı (OpenAlex 'cc-by' ya da creativecommons.org adresi)."""
    lis = (lisans or "").lower()
    return lis.startswith("cc") or "creativecommons.org/licenses" in lis or "creativecommons.org/publicdomain" in lis


def pdf_adresleri(ist, doi):
    """OpenAlex'in DOI kaydındaki açık PDF adresleri (https)."""
    w = ist.json(f"https://api.openalex.org/works/doi:{doi}?select=best_oa_location,locations")
    urls = [(w.get("best_oa_location") or {}).get("pdf_url")] + [x.get("pdf_url") for x in w.get("locations") or [] if x.get("is_oa")]
    return [u for i, u in enumerate(urls) if u and u.startswith("https://") and u not in urls[:i]]


def tam_gecis(ist, r, t, en_cok=2, deneme_ust=5):
    """Taranmış görevin CC lisanslı DOI'li adayları için tam metin geçişi."""
    adaylar = []
    for a in r["adaylar"]:
        if len(adaylar) >= deneme_ust:
            break
        if a.get("doi") and cc_mi(a.get("lisans")):
            try:
                kop = pdf_adresleri(ist, a["doi"])
            except (mp.Erisilemedi, ValueError, KeyError):
                kop = []
            if kop:
                adaylar.append({**a, "acik_kopyalar": kop})
    return tam_metin(ist, adaylar, t, en_cok=en_cok, deneme_ust=deneme_ust)


def tam_metin(ist, adaylar, t, en_cok=2, deneme_ust=4):
    """CC lisanslı adayların açık PDF kopyasından (robots kapısı, https) en çok `en_cok` tam metin: yöntem, örneklem,
    ölçülmüş sonuç cümleleri. Lisansı belirtilmemiş ya da CC dışı yayın okunmaz."""
    out = []
    for a in adaylar:
        if sum(x["durum"] == "okundu" for x in out) >= en_cok or len(out) >= deneme_ust:
            break
        pdf = next((u for u in a.get("acik_kopyalar") or [] if u and u.startswith("https://") and "pdf" in u.lower()), None)
        if not (pdf and cc_mi(a.get("lisans"))):
            continue
        kayit = {"anahtar": a["anahtar"], "doi": a.get("doi"), "pmcid": None, "pdf": pdf, "lisans": a.get("lisans"), "durum": None}
        try:
            raw = ist.ham(pdf)
            if raw[:5] != b"%PDF-":
                raise ValueError("PDF değil")
            metin = pdf_metni(raw)
        except mp.Erisilemedi as e:
            kayit["durum"] = f"erişilemedi: {e.neden}"
            out.append(kayit)
            continue
        except Exception as e:  # noqa: BLE001 — bozuk XML kayda geçer
            kayit["durum"] = f"ayrıştırılamadı: {type(e).__name__}"
            out.append(kayit)
            continue
        cum = ck.cumleler(metin)
        kayit.update(
            durum="okundu", sozcuk=len(metin.split()),
            yontem=[kisalt(c) for c in cum if YONTEM.search(c)][:3],
            orneklem=sorted({m.group(0) for c in cum for m in ORNEKLEM.finditer(c)})[:8],
            sonuclar=[{"cumle": kisalt(c["cumle"]), "tur": c["tur"]} for c in ck.cozum_cumleleri(metin, t, en_cok=6)],
            sifir_bulgu=[kisalt(c) for c in cum if SIFIR.search(c)][:3],
            asama=asama(metin[:20000]))
        out.append(kayit)
    return out


def sadelestir(sonuc, en_cok=40):
    """Rapor için aday listesi: özet metni atılır, en çok 3 alıntı (≤300 karakter) tutulur."""
    out = []
    for a in sonuc["adaylar"][:en_cok]:
        ham = (a.get("baslik") or "") + " " + (a.get("ozet") or "")
        out.append({"anahtar": a["anahtar"], "doi": a.get("doi"), "baslik": kisalt(a.get("baslik"), 220), "yil": a.get("yil"),
                    "dil": a.get("dil"), "dergi": a.get("dergi"), "url": a.get("url"), "acik_erisim": a.get("acik_erisim"),
                    "lisans": a.get("lisans"), "ulkeler": a.get("ulkeler"), "bulan": a.get("bulan"),
                    "ozet_var": bool(a.get("ozet")), "metin_kaynagi": a.get("metin_kaynagi"),
                    "cozumler": [{"cumle": kisalt(c["cumle"]), "tur": c["tur"]} for c in a.get("cozumler") or []],
                    "sifir_bulgu": [kisalt(c) for c in ck.cumleler(a.get("ozet") or "") if SIFIR.search(c)][:2],
                    "orneklem": sorted({m.group(0) for m in ORNEKLEM.finditer(a.get("ozet") or "")})[:5],
                    "asama": asama(ham), "turkiye": "TR" in (a.get("ulkeler") or []) or a.get("dil") == "tr"})
    return out


# Europe PMC araması 13 Aralık 2026 20:31 UTC denemesinde 8 dilin 4'ünde zaman aşımına düştü (görev 9); bu çalıştırmada
# arama listesinden çıkarıldı ve raporlarda erişilemeyen kaynak olarak yazılır.
SAGLAYICI = ["openalex", "crossref", "doaj", "semanticscholar"]


def hiz_siniri(paralel):
    """Paralel süreçlerin toplamı host başına saniyede 1 isteği geçmesin (EK §2): aralık = max(mevcut, 1 sn) × süreç."""
    for h in list(mp.ARALIK):
        mp.ARALIK[h] = max(mp.ARALIK[h], 1.0) * paralel


def tara(g, ist, n=10, metin_ust=2, tam_ust=2):
    t, anahtar = terim_sozlugu(g)
    t0 = time.monotonic()
    sonuc = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=SAGLAYICI, diller=DILLER, n=n, t=t, metin_ust=metin_ust)
    tm = tam_metin(ist, sonuc["adaylar"], t, en_cok=tam_ust)
    sure = round(time.monotonic() - t0, 1)
    ram = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    return {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "soru": g["soru"], "diller": DILLER,
            "sorgular": sonuc["sorgular"], "denemeler": sonuc["denemeler"], "ozet": sonuc["ozet"],
            "adaylar": sadelestir(sonuc), "tam_metin": tm, "editor_bakabilir": sonuc["editor_bakabilir"],
            "robots_reddi": sonuc["robots_reddi"], "sure_sn": sure, "ram_mb_tepe": ram,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "publish_enabled": False,
            "uyari": "Alıntılar yayın özetinden ya da CC lisanslı tam metinden otomatik seçildi; aşama sınıfı sözcük "
                     "kalıbına dayalı ön sınıftır. Doğrulanmış bilgi değildir; hazineye yazılmadı."}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("komut", choices=["tara", "tam"])
    p.add_argument("--yalniz", help="virgülle görev numaraları")
    p.add_argument("--butce-sn", type=float, default=1800)
    p.add_argument("-n", type=int, default=10)
    p.add_argument("--paralel", type=int, default=1, help="aynı anda çalışan süreç sayısı (hız sınırı bölünür)")
    a = p.parse_args(argv)
    hiz_siniri(a.paralel)
    sec = {int(x) for x in a.yalniz.split(",")} if a.yalniz else None
    ist = mp.Istemci()
    if any(h not in mp.ARALIK for h in ("api.openalex.org", "api.crossref.org", "doaj.org", "api.semanticscholar.org")):
        print("uyarı: bazı hostlar ARALIK'ta yok; varsayılan 1 sn × paralel kullanılmaz", file=sys.stderr)
    bas = time.monotonic()
    (CIKTI / "ham").mkdir(parents=True, exist_ok=True)
    if a.komut == "tam":
        for g in gorevler():
            hedef = CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json"
            if (sec and g["no"] not in sec) or not hedef.exists() or time.monotonic() - bas > a.butce_sn:
                continue
            r = json.loads(hedef.read_text(encoding="utf-8"))
            if r.get("hata"):
                continue
            t0 = time.monotonic()
            r["tam_metin"] = tam_gecis(ist, r, terim_sozlugu(g)[0])
            r["tam_metin_sn"] = round(time.monotonic() - t0, 1)
            r["ram_mb_tepe"] = max(r["ram_mb_tepe"], round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1))
            hedef.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{g['no']:02d} tam metin: " + ", ".join(f"{x.get('doi')}={x['durum']}" for x in r["tam_metin"]), flush=True)
        return
    for g in gorevler():
        if sec and g["no"] not in sec:
            continue
        hedef = CIKTI / "ham" / f"{g['no']:02d}-{g['ad']}.json"
        if time.monotonic() - bas > a.butce_sn:
            print(f"{g['no']:02d} bütçe doldu, başlatılmadı", flush=True)
            continue
        try:
            r = tara(g, ist, n=a.n)
        except Exception as e:  # noqa: BLE001 — bir görevin çökmesi diğerlerini durdurmaz; kayda geçer
            r = {"no": g["no"], "ad": g["ad"], "baslik": g["baslik"], "hata": f"{type(e).__name__}: {e}"[:300]}
        hedef.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        o = r.get("ozet") or {}
        print(f"{g['no']:02d} {g['baslik']}: ham {o.get('ham_sonuc')} ilgili {o.get('ilgili_yayin')} "
              f"cümleli {o.get('cozum_cumlesi_olan')} ölçülmüş {o.get('olculmus_etki_olan')} "
              f"tam metin {sum(x.get('durum') == 'okundu' for x in r.get('tam_metin') or [])} "
              f"{r.get('sure_sn')} sn {r.get('hata') or ''}", flush=True)


if __name__ == "__main__":
    main()
