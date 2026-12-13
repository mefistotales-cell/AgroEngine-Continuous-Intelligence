"""CORDIS tarım projeleri: Horizon Europe (2021–2027) ve Horizon 2020 (2014–2020).

Kaynak: Avrupa Komisyonu CORDIS toplu proje veri kümeleri (aylık üretilir), CC BY 4.0.
Erişim: istek AgroEngine adıyla yapılır; robots.txt her çalışmada okunur, yasaklarsa indirilmez.

Ayıklama (kural tabanlı, yapay zekâ yok):
  1. EuroSciVoc yolu ``/agricultural sciences/`` ile başlayan proje alınır (``yontem=euroscivoc``).
  2. Yoksa başlıkta (özette değil) dar tarım terimi geçen proje alınır (``yontem=baslik``).
     Özet kullanılmaz: "food", "soil", "water" gibi geniş sözcükler enerji, batarya ve
     kuantum projelerini de içeri alıyordu.
Ortaklık: ``organization.csv`` içinde ülke kodu TR olan kuruluş varsa ``turkiye_ortakli=1``.

Alt komutlar:
  getir --dizin D      iki ZIP'i D'ye indirir (var olanı yeniden indirmez)
  uret --dizin D       ZIP'lerden datasets/agtech/cordis/ çıktılarını üretir
  parquetten --dosya P editörün verdiği ara Parquet'ten (CORDIS'in geniş süzülmüş alt kümesi) yalnız
                       başlık kuralıyla üretir; EuroSciVoc ve kuruluş tablosu olmadığından
                       ``uret``'in eksik bir yedeğidir (pyarrow gerekir)
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import time
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
CIKTI = KOK / "datasets" / "agtech" / "cordis"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
KAYNAKLAR = {
    "HORIZON": "https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip",
    "H2020": "https://cordis.europa.eu/data/cordis-h2020projects-csv.zip",
}
ATIF = ("European Commission, CORDIS – EU research projects under Horizon Europe (2021-2027) "
        "and Horizon 2020 (2014-2020), data.europa.eu. CC BY 4.0. Değiştirildi: tarım projeleri ayıklandı.")
TARIM_YOLU = "/agricultural sciences/"
BASLIK_TERIMLERI = re.compile(
    r"\b(?:agricultur\w*|agronom\w*|agroecolog\w*|agri-?food|agritech|farm|farms|farmers?|farming|"
    r"crops?|cropping|irrigat\w*|livestock|ruminants?|cattle|dairy|poultry|pigs?|sheep|goats?|"
    r"forage|fodder|silage|pastures?|grassland|horticultur\w*|viticultur\w*|vineyards?|orchards?|"
    r"greenhouses?|fertili[sz]\w*|pesticides?|herbicides?|weeds?|wheat|maize|barley|rice|cotton|"
    r"olives?|citrus|legumes?|soybeans?|seeds?|plant breeding|agricultural soils?|soil health)\b",
    re.I)
PROJE_ALANLARI = ["id", "acronym", "program", "status", "title", "startDate", "endDate", "totalCost",
                  "ecMaxContribution", "frameworkProgramme", "masterCall", "fundingScheme", "topics",
                  "yontem", "tarim_alani", "turkiye_ortakli"]
TR_ALANLARI = ["projectID", "program", "projectAcronym", "organisationID", "name", "shortName", "role",
               "activityType", "city", "ecContribution"]


def getir_url(url, zaman=300):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=zaman) as y:
        return y.read()


def robots_izni(url):
    from app import robots_gate
    kurallar = robots_gate.rules_for(url, getir_url)
    return kurallar.can_fetch(AGENT, url), kurallar.reason


def getir(dizin):
    dizin = Path(dizin)
    dizin.mkdir(parents=True, exist_ok=True)
    for prog, url in KAYNAKLAR.items():
        hedef = dizin / f"{prog}.zip"
        if hedef.exists():
            continue
        izinli, neden = robots_izni(url)
        if not izinli:
            raise SystemExit(f"{url}: robots.txt yasaklıyor ({neden}); indirilmedi.")
        t0 = time.time()
        veri = getir_url(url)
        hedef.write_bytes(veri)
        print(f"{prog}: {len(veri) / 1e6:.1f} MB, {time.time() - t0:.0f} sn ({neden})")


def csv_oku(zf, sonek):
    adlar = [n for n in zf.namelist() if n.rsplit("/", 1)[-1] == sonek]
    if len(adlar) != 1:
        raise SystemExit(f"ZIP'te tek {sonek} bekleniyordu: {adlar}")
    metin = io.TextIOWrapper(zf.open(adlar[0]), encoding="utf-8-sig", newline="")
    return list(csv.DictReader(metin, delimiter=";"))


def tarim_alanlari(voc):
    """projectID → EuroSciVoc tarım alt alanları (yolun ikinci düzeyi, sıralı)."""
    alan = {}
    for s in voc:
        yol = (s.get("euroSciVocPath") or "").strip()
        if yol.startswith(TARIM_YOLU):
            parca = [p for p in yol.split("/") if p]
            alan.setdefault(s["projectID"], set()).add(parca[1] if len(parca) > 1 else parca[0])
    return {k: sorted(v) for k, v in alan.items()}


def siniflandir(baslik, alanlar):
    """(yontem, tarim_alani) ya da None. EuroSciVoc önce gelir; başlık yalnız yedektir."""
    if alanlar:
        return "euroscivoc", "; ".join(alanlar)
    if BASLIK_TERIMLERI.search(baslik or ""):
        return "baslik", ""
    return None


def sayi(x):
    try:
        return float((x or "").replace(",", "."))
    except ValueError:
        return None


def program_isle(prog, zf):
    projeler = csv_oku(zf, "project.csv")
    orglar = csv_oku(zf, "organization.csv")
    alan = tarim_alanlari(csv_oku(zf, "euroSciVoc.csv"))
    tr = {}
    for o in orglar:
        if (o.get("country") or "").strip().upper() == "TR":
            tr.setdefault(o["projectID"], []).append(o)
    secilen, tr_satir = [], []
    for p in projeler:
        s = siniflandir(p.get("title"), alan.get(p["id"]))
        if not s:
            continue
        satir = {k: (p.get(k) or "").strip() for k in PROJE_ALANLARI if k in p}
        satir.update(program=prog, yontem=s[0], tarim_alani=s[1], turkiye_ortakli=int(p["id"] in tr))
        for k in ("totalCost", "ecMaxContribution"):
            satir[k] = sayi(p.get(k))
        secilen.append(satir)
        for o in tr.get(p["id"], []):
            t = {k: (o.get(k) or "").strip() for k in TR_ALANLARI}
            t["program"] = prog
            t["ecContribution"] = sayi(o.get("ecContribution"))
            tr_satir.append(t)
    return len(projeler), secilen, tr_satir


def yaz_csv(yol, alanlar, satirlar, sikistir=False):
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=alanlar, lineterminator="\n")
    w.writeheader()
    for s in satirlar:
        w.writerow({k: ("" if s.get(k) is None else s.get(k)) for k in alanlar})
    veri = tampon.getvalue().encode("utf-8")
    # mtime=0: aynı girdi aynı baytı üretir
    Path(yol).write_bytes(gzip.compress(veri, mtime=0) if sikistir else veri)


def uret(dizin, cikti=CIKTI):
    dizin, cikti = Path(dizin), Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    tum, tr_tum, kaynak = [], [], []
    for prog, url in KAYNAKLAR.items():
        zyol = dizin / f"{prog}.zip"
        with zipfile.ZipFile(zyol) as zf:
            toplam, secilen, tr_satir = program_isle(prog, zf)
        kaynak.append({"program": prog, "url": url, "bayt": zyol.stat().st_size,
                       "sha256": hashlib.sha256(zyol.read_bytes()).hexdigest(), "proje": toplam,
                       "tarim": len(secilen), "turkiye_ortakli": sum(s["turkiye_ortakli"] for s in secilen)})
        tum += secilen
        tr_tum += tr_satir
    gorulen, tekil = set(), []
    for s in tum:
        if s["id"] not in gorulen:
            gorulen.add(s["id"])
            tekil.append(s)
    tekil.sort(key=lambda s: (s["program"], s["id"]))
    tr_tum.sort(key=lambda s: (s["program"], s["projectID"], s["organisationID"]))
    yaz_csv(cikti / "cordis_tarim_projeleri.csv.gz", PROJE_ALANLARI, tekil, sikistir=True)
    yaz_csv(cikti / "cordis_tarim_turkiye_kuruluslari.csv", TR_ALANLARI, tr_tum)
    manifest = {
        "kaynak": kaynak, "uretim": date.today().isoformat(), "lisans": "CC BY 4.0", "atif": ATIF,
        "yontem": {"euroscivoc_yolu": TARIM_YOLU, "baslik_terimleri": BASLIK_TERIMLERI.pattern,
                   "not": "Özet metni kullanılmaz. Hibe kaydıdır; teknolojinin etkisini kanıtlamaz."},
        "ozet": {
            "proje": len(tekil),
            "euroscivoc": sum(s["yontem"] == "euroscivoc" for s in tekil),
            "baslik": sum(s["yontem"] == "baslik" for s in tekil),
            "turkiye_ortakli": sum(s["turkiye_ortakli"] for s in tekil),
            "turkiye_kurulus_satiri": len(tr_tum),
            "ab_katkisi_eur": round(sum(s["ecMaxContribution"] or 0 for s in tekil)),
        },
    }
    (cikti / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest["ozet"], ensure_ascii=False))
    return manifest


def parquetten(dosya, cikti=CIKTI):
    """Ara Parquet → yalnız başlık kuralıyla süzülmüş proje tablosu ve manifest."""
    import pandas as pd

    dosya, cikti = Path(dosya), Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    p = pd.read_parquet(dosya)
    secilen = []
    for r in p.to_dict("records"):
        s = siniflandir(r.get("title"), None)
        if not s:
            continue
        satir = {k: r.get(k) for k in PROJE_ALANLARI if k in r}
        satir = {k: ("" if v is None or (isinstance(v, float) and v != v) else v) for k, v in satir.items()}
        satir.update(id=str(r["id"]), yontem=s[0], tarim_alani="", turkiye_ortakli=int(bool(r["turkiye_ortakli"])))
        secilen.append(satir)
    secilen.sort(key=lambda s: (s["program"], s["id"]))
    yaz_csv(cikti / "cordis_tarim_projeleri.csv.gz", PROJE_ALANLARI, secilen, sikistir=True)
    programlar = sorted({s["program"] for s in secilen})
    manifest = {
        "kaynak": {
            "tur": "ara_parquet",
            "dosya": dosya.name.split("-", 1)[-1],
            "bayt": dosya.stat().st_size,
            "sha256": hashlib.sha256(dosya.read_bytes()).hexdigest(),
            "satir": len(p),
            "turkiye_ortakli": int(p["turkiye_ortakli"].sum()),
            "koken": ("Editörün 11 Aralık 2026'da verdiği dosya. Başka bir araçla CORDIS HORIZON ve H2020 toplu "
                      "ZIP'lerinden geniş süzgeçle (başlık+özet anahtar sözcüğü ya da EuroSciVoc) üretilmiş; "
                      "kaynak ZIP'lerin özeti bilinmiyor, o araç kendini başka bir tarayıcı adıyla tanıtıyordu."),
            "ozgun_url": KAYNAKLAR,
        },
        "uretim": date.today().isoformat(), "lisans": "CC BY 4.0", "atif": ATIF,
        "yontem": {"kural": "yalnız başlık", "baslik_terimleri": BASLIK_TERIMLERI.pattern,
                   "not": "Hibe kaydıdır; teknolojinin etkisini kanıtlamaz."},
        "sinirlar": [
            "Ara dosya geniş bir süzgeçle üretildiğinden, yalnız bu çalışmanın eklediği terimleri (ör. farm, crops, "
            "rice, seeds, citrus, legumes) taşıyan projeler eksik olabilir.",
            "EuroSciVoc yolu yok: tarim_alani boş, yontem hep 'baslik'.",
            "Türk kuruluşu tablosu yok: turkiye_ortakli yalnız ara dosyanın bayrağıdır, kuruluş adı ve katkısı verilmez.",
            "Tam ve doğrulanabilir üretim: cordis.europa.eu erişimiyle 'getir' + 'uret'.",
        ],
        "ozet": {
            "proje": len(secilen),
            "program": {g: sum(s["program"] == g for s in secilen) for g in programlar},
            "turkiye_ortakli": sum(s["turkiye_ortakli"] for s in secilen),
            "ab_katkisi_eur": round(sum(float(s["ecMaxContribution"] or 0) for s in secilen)),
            "turkiye_ortakli_ab_katkisi_eur": round(sum(float(s["ecMaxContribution"] or 0)
                                                        for s in secilen if s["turkiye_ortakli"])),
        },
    }
    (cikti / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest["ozet"], ensure_ascii=False))
    return manifest


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    for ad in ("getir", "uret"):
        alt.add_parser(ad).add_argument("--dizin", required=True)
    alt.add_parser("parquetten").add_argument("--dosya", required=True)
    a = ap.parse_args(argv)
    if a.komut == "parquetten":
        parquetten(a.dosya)
    else:
        (getir if a.komut == "getir" else uret)(a.dizin)


if __name__ == "__main__":
    main()
