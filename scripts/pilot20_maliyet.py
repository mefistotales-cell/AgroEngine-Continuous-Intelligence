"""#421 ek: maliyet ve kârlılık eksiği için kaynaklı yayın değerleri (OpenAlex arama + özet; kısa alıntı).

Yürütücünün ekonomi motoru kaynaklı kullanım miktarı ve fiyat olmadan maliyet hesaplamaz (kural). Bu betik eksik kalan
pilotlar için Türkiye adresli yayınlarda (OpenAlex `authorships.countries:tr`) yayımlanmış maliyet, gelir ve kârlılık
değerlerini arar; yalnız birim taşıyan sayılar (TL/da, TL/kg, TL/L, TL/baş, $/ha …) ve en çok 300 karakterlik alıntı
saklanır, özet metni saklanmaz. Değerler yayının kendi yılı ve yeriyle verilir; AgroEngine hesabı değildir, editör
doğrulaması bekler. Kişisel bilgi gönderilmez, saniyede en çok 1 istek.

    python scripts/pilot20_maliyet.py  →  reports/pilot-20/maliyet_kaynaklari.json
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "reports" / "pilot-20" / "maliyet_kaynaklari.json"
AJAN = "AgroEngineResearch"

ARAMALAR = {
    1: ["milk production cost dairy farms", "süt sığırcılığı işletme maliyet karlılık"],
    2: ["beef cattle fattening cost profitability", "besi sığırcılığı maliyet karlılık",
        "canlı ağırlık artış maliyeti besi", "feedlot cattle live weight gain cost", "sığır besiciliği ekonomik analiz"],
    3: ["soybean meal alternative feed cost ruminant", "yerli yem kaynakları soya küspesi ikame maliyet"],
    4: ["sheep goat farm profitability production cost", "koyun keçi işletme karlılık maliyet"],
    5: ["wheat production cost profitability", "buğday üretim maliyeti karlılık"],
    6: ["maize corn production cost profitability", "mısır üretim maliyeti karlılık"],
    7: ["citrus orange mandarin lemon production cost profitability", "turunçgil narenciye üretim maliyeti"],
    8: ["sunflower production cost profitability", "ayçiçeği üretim maliyeti karlılık"],
    9: ["drip irrigation economic analysis cost", "damla sulama ekonomik analiz maliyet"],
    14: ["agricultural robot economic analysis cost", "tarım robotu otomasyon ekonomik analiz maliyet",
         "farm mechanization cost profitability"],
    15: ["precision agriculture economic analysis cost", "hassas tarım ekonomik analiz maliyet",
         "drone UAV spraying cost agriculture", "variable rate application economic"],
    18: ["agricultural support payments farm income", "tarımsal destekleme ödemeleri çiftçi gelir"],
    19: ["postharvest loss economic", "hasat sonrası kayıp ekonomik", "postharvest losses tomato citrus percentage",
         "hasat sonrası kayıp oranı meyve sebze", "food loss fruit vegetable supply chain Turkey", "soğuk hava deposu ekonomik analiz"],
}

BIRIM = re.compile(
    r"(\d[\d.,]*\s*(?:-|–|to|ile)?\s*\d*[\d.,]*)\s*"
    r"(TL|TRY|₺|Turkish Lira|USD|US\$|\$|€|EUR)\s*(?:/|per|da-1|ha-1|kg-1|head-1|l-1)?\s*"
    r"(da|dekar|decare|ha|hectare|kg|ton|t|L|l|lt|litre|liter|head|baş|animal|hayvan)?", re.I)
ANAHTAR = re.compile(r"cost|maliyet|profit|kâr|kar\b|karlılık|gross margin|brüt|net (?:return|income|gelir)|income|gelir|"
                     r"benefit|fayda|return|getiri|price|fiyat|loss|kayıp|support|destek", re.I)


def getir(url):
    req = urllib.request.Request(url, headers={"User-Agent": AJAN, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def ara(ifade, sayi=40):
    q = urllib.parse.urlencode({
        "search": ifade, "per_page": sayi,
        "filter": "authorships.countries:tr,has_abstract:true,publication_year:2012-2026,type:article",
        "select": "id,doi,title,publication_year,primary_location,open_access,best_oa_location,abstract_inverted_index",
    }, safe=":,")
    return getir("https://api.openalex.org/works?" + q).get("results", [])


def cumleler(metin):
    return [c.strip() for c in re.split(r"(?<=[.;!?])\s+(?=[A-ZÇĞİÖŞÜ0-9])", metin) if c.strip()]


KAYIP = re.compile(r"\bloss|kayıp|kayb|waste|israf|\bfire\b", re.I)
YUZDE = re.compile(r"(?:%\s*\d[\d.,]*|\d[\d.,]*\s*(?:%|percent|yüzde))", re.I)


def degerler(metin):
    out = []
    for c in cumleler(metin):
        if not ANAHTAR.search(c):
            continue
        m = [x for x in BIRIM.finditer(c) if re.search(r"\d", x.group(1))]
        if not m and KAYIP.search(c):  # kayıp oranı (yüzde) da ekonomik değerdir
            m = list(YUZDE.finditer(c))
        if m:
            out.append({"alinti": c[:300], "birimli_deger": [x.group(0).strip()[:60] for x in m][:4]})
    return out[:4]


def main():
    from app import tob_belge as tb
    sonuc, n = {}, 0
    for no, ifadeler in ARAMALAR.items():
        gor, kayit = set(), []
        for ifade in ifadeler:
            if n:
                time.sleep(1.1)
            n += 1
            try:
                isler = ara(ifade)
            except Exception as e:  # noqa: BLE001
                kayit.append({"hata": f"{ifade}: {str(e)[:120]}"})
                continue
            for w in isler:
                wid = str(w["id"]).rsplit("/", 1)[-1]
                if wid in gor:
                    continue
                gor.add(wid)
                metin = tb.ters_dizin_metni(w.get("abstract_inverted_index"))
                d = degerler(metin or "")
                if not d:
                    continue
                loc = w.get("primary_location") or {}
                oa = w.get("best_oa_location") or {}
                kayit.append({"openalex": wid, "doi": (w.get("doi") or "").replace("https://doi.org/", "") or None,
                              "baslik": (w.get("title") or "")[:200], "yil": w.get("publication_year"),
                              "dergi": ((loc.get("source") or {}).get("display_name")),
                              "acik_erisim": bool((w.get("open_access") or {}).get("is_oa")),
                              "lisans": oa.get("license"), "arama": ifade, "degerler": d})
        sonuc[str(no)] = kayit
        print(no, len([k for k in kayit if "degerler" in k]), flush=True)
    OUT.write_text(json.dumps({"uretildi": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "istek": n,
                               "not": "Yayın değerleridir (kendi yılı ve yeri); AgroEngine hesabı değildir; editör doğrulaması bekler.",
                               "pilotlar": sonuc}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
