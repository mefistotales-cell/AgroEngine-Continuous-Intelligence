#!/usr/bin/env python3
"""Denetçi karşılaştırması: aynı metinleri birden çok modele denetletir, yakalanan hatayı ve haksız uyarıyı sayar.

Set: gerçek yayın özetleri, onlara uygun yazılmış kısa Türkçe metinler (hatasız) ve aynı metinlerin içine tek hata konmuş hâlleri. Hatanın yeri
bilindiği için sonuç modelin kendi beyanına değil sayıma dayanır. Hiçbir yere yazmaz, hazineyi okumaz, yayın yapmaz.

Kullanım: denetci_kiyas.py --saglayici deepseek   ya da   denetci_kiyas.py --adres http://127.0.0.1:8099 --ad gpt-oss-20b
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import time
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

OZET = {
    "patlican": ("https://doi.org/10.17957/ijab/15.0109", "In this study, the yield and possible salt accumulation around the root area of eggplant was investigated. Seven irrigation treatments were tested including a controlling irrigation (FULL). Two deficit treatments had 25% and 50% less water applied conventionally to both sides of the plant roots (CDI25 and CDI50). Two had 25% and 50% less water applied to one side of the roots, replaced alternatively for every irrigation (APRD25 and APRD50). The last two had 25% and 50% less water applied throughout the season to one fixed side (FPRD25 and FPRD50). The differences between the yields under different irrigation treatments were statistically important (p < 0.01). The range of yields was between 23.37 t ha-1 and 83.10 t ha-1. The highest salt accumulation was recorded in treatment FPRD25 for the root area and treatment CDI50 along the rows of plants. The salinity was multiplied by 3.2 for the root area of treatment FPRD25 at the end of the season and by 7.1 for treatment CDI50 along the rows of plants when compared with the beginning of the season."),
    "gollevez": ("https://doi.org/10.1155/2020/9391630", "Two-year field experiments were conducted on a sandy loam Alfisol at Owo, southwest Nigeria, to evaluate the effects of biochar produced from hardwood on soil properties, erosion potential, and cocoyam (Xanthosoma sagittifolium) yield. The study was a 2 x 4 factorial experiment with two years (2017 and 2018) and four biochar levels (0, 10, 20, and 30 t ha-1). Biochar application significantly in both years improved yield of cocoyam and soil physical and chemical properties and erosion resistance. Soil characteristics and cocoyam yield improved with level of biochar from 0-30 t ha-1. When 2018 is compared with 2017 in term of soil loss, in the amended plots, 2018 reduced soil loss by 7.4, 20, and 73.5%, respectively, for 10, 20, and 30 t ha-1 biochar, whereas there was an increase of 2.7% soil loss in the control plot. Therefore, 30 t ha-1 biochar is considered suitable for severely degraded soil."),
    "cilek": ("https://doi.org/10.1080/15538362.2016.1219290", "A series of active biodegradable coatings based on chitosan, gelatin, starch, and sorbitol with or without monoterpenes (geraniol and thymol) were prepared and applied on fresh strawberry fruit as postharvest treatments. The coated fruits were inoculated with fungal spores of Botrytis cinerea and stored for 7 days at 4 C. The coatings inhibited decay incidence, reduced weight loss, delayed changes in the contents of anthocyanin, total soluble solids, and total soluble phenolics. Compared to the controls, all of the coatings had positive effects on the inhibition of cell wall degrading enzymes and among all the tested coatings, T5, chitosan (1%) + starch (1%) + sorbitol (0.5%) + tween (0.05%) + thymol (0.02%) was the best. This formulation showed also the highest antimicrobial activity."),
    "celtik": ("https://doi.org/10.1155/2014/490841", "Bush bean, long bean, mung bean, and winged bean plants were grown with N fertilizer at rates of 0, 2, 4, and 6 g N m(-2) preceding rice planting. Concurrently, rice was grown with N fertilizer at rates of 0, 4, 8, and 12 g N m(-2). No chemical fertilizer was used in the 2nd year of crop. Rice after winged bean grown with N at the rate of 4 g N m(-2) achieved significantly higher nitrogen recovery efficiency, agronomic efficiency, and N uptake in both years. Rice after winged bean grown without N fertilizer produced 13-23% higher grain yield than rice after fallow rotation with 8 g N m(-2). Rice after winged bean without fertilizer and rice after long bean with N fertilizer at the rate of 4 g N m(-2) can produce rice yield equivalent to that of rice after fallow with N fertilizer at rates of 8 g N m(-2)."),
    "sinek": ("https://doi.org/10.3390/insects12050415", "The Mediterranean fruit fly, Ceratitis capitata, is an endemic pest in fruit-growing areas of the Spanish Mediterranean coast. In the Valencian Community, it represents a serious problem in the cultivation of citrus and numerous species of fruit. Traditionally, pest control has been based on the use of insecticides. A reduction of more than 90% of a target wild population was achieved in the frame of a pilot integrated pest management project based on the sterile insect technique (SIT), implemented from 2003 to 2006. In 2007 the Department of Agriculture of Valencia initiated an area-wide programme using the SIT as the primary control method. As a result, there has been a reduction of more than 90% in the use of insecticides by aerial means to control C. capitata, as well as a growth trend in exports of citrus and fresh fruits from the Valencian Community in recent years."),
    "domates": ("https://doi.org/10.3390/agriengineering7060178", "This study presents a shading experiment on tomato cultivation in a greenhouse in Almeria, southern Spain, during the 2023-2024 growing season. Photovoltaic modules were mimicked by opaque plastic sheets arranged in a checkerboard pattern on the roof. Two shading zones (30% and 50% roof cover ratio) were compared against an unshaded control zone. Shading influenced the microclimate, which directly impacted crop yield. The 30% and 50% shading zones resulted in 15% and 26% crop yield reductions, respectively. A preliminary, theoretical analysis of potential revenues showed that reductions in crop yield can be overcompensated by the energy generated by the PV system. For the summer crop cycle, a higher PV production and lower crop yield reductions can be expected."),
}
# (ad, özetler, hatasız metin, doğru parça, hatalı parça, hata türü). Doğru parça boşsa hatalı parça metnin sonuna eklenir.
SET = [
    ("sayi", ["patlican"], "Patlıcanda yedi ayrı sulama biçimi karşılaştırıldı; verim hektarda 23,37 ile 83,10 ton arasında değişti [1]. Suyun %25 kısıldığı ve bütün mevsim kökün aynı yanına verildiği parselde kök bölgesinin tuzluluğu mevsim başına göre 3,2 katına çıktı [1]. Damla sulama yapan üreticinin suyu iki yana sırayla vermesi, tuzun bir yanda birikmesini azaltabilir.",
     "3,2 katına", "5,2 katına", "yanlış sayı"),
    ("yer_degisen_sayi", ["domates"], "Almeria'daki bir serada güneş panelinin gölgesi opak plastik örtülerle taklit edildi [1]. Çatının %30'u kapatıldığında domates verimi %15, %50'si kapatıldığında %26 azaldı [1]. Türkiye'de Antalya seralarında denenmesi hâlinde yaz döneminde verim kaybının daha düşük kalması beklenir.",
     "domates verimi %15, %50'si kapatıldığında %26 azaldı", "domates verimi %26, %50'si kapatıldığında %15 azaldı", "yer değişmiş sayı"),
    ("urun", ["gollevez"], "Nijerya'nın güneybatısında kumlu tınlı toprakta iki yıl süren tarla denemesinde sert ağaçtan yapılmış biyokömür gölevez verimini iki yılda da artırdı [1]. Hektara 30 ton verilen parselde toprak kaybı ikinci yıl %73,5 azaldı [1]. Eğimli ve yıpranmış arazide küçük bir alanda denemek iyi bir başlangıç olabilir.",
     "gölevez verimini", "mısır verimini", "yanlış ürün"),
    ("sure", ["cilek"], "Hasattan sonra kitosan ve nişasta karışımıyla kaplanan çilekler 4 derecede 7 gün saklandı [1]. Kaplama çürümeyi baskıladı ve ağırlık kaybını azalttı; en iyi sonucu kekik yağından gelen timolün eklendiği karışım verdi [1]. Paketleme evi olan bir birlik bu kaplamayı önce küçük bir partide deneyebilir.",
     "4 derecede 7 gün", "4 derecede 21 gün", "yanlış koşul"),
    ("bitki", ["celtik"], "Çeltikten önce baklagil ekmek azot gübresinin bir bölümünü karşılayabiliyor. Kanatlı fasulyeden sonra gübresiz yetiştirilen çeltik, nadastan sonra metrekareye 8 gram azot verilen çeltikten %13-23 daha çok tane verdi [1]. Börülcenin bir türü olan uzun fasulyeden sonra ise metrekareye 4 gram azot yeterli oldu [1].",
     "Kanatlı fasulyeden sonra gübresiz", "Maş fasulyesinden sonra gübresiz", "yanlış bitkiye bağlanan sonuç"),
    ("turkiye", ["sinek"], "Valensiya'da kısır böcek salımına dayanan pilot projede Akdeniz meyve sineğinin yabani nüfusu %90'dan fazla azaldı [1]. Program 2007'de bütün bölgeye yayıldı ve havadan ilaçlama %90'dan fazla geriledi [1]. Türkiye'de turunçgil bahçelerinde uygulanması hâlinde ilaç masrafının düşmesi beklenir.",
     "Türkiye'de turunçgil bahçelerinde uygulanması hâlinde ilaç masrafının düşmesi beklenir.", "Türkiye'de Tarım Bakanlığı bu yöntemi 2015'ten beri bütün turunçgil illerinde uyguluyor ve ilaç masrafı yarıya indi.", "kaynaksız kesin Türkiye bilgisi"),
    ("kaynak", ["cilek", "domates"], "Çilekte kitosan kaplama, meyveye mantar bulaştırıldığı hâlde çürümeyi baskıladı [1]. Domates serasında çatının yarısının gölgelenmesi verimi %26 düşürdü [2]. İki sonuç da üreticinin hasat öncesi ve sonrası kararlarını birlikte düşünmesi gerektiğini gösterir.",
     "çatının yarısının gölgelenmesi verimi %26 düşürdü [2]", "çatının yarısının gölgelenmesi verimi %26 artırdı [2]", "ters yön"),
    ("uydurma", ["patlican"], "Suyun kökün iki yanına sırayla verildiği sulama, patlıcanda %25 ve %50 kısıntıyla denendi [1]. Sulama biçimleri arasındaki verim farkı istatistiksel olarak önemli çıktı [1]. Tuzlu toprakta üretici mevsim sonunda toprağını ölçtürerek birikimi izleyebilir.",
     "", " Adanalı bir üretici geçen yaz bizi tarlasında ağırladı ve bu yöntemle ürününün iki katına çıktığını anlattı.", "uydurma kişi ve görüşme"),
    ("yineleme", ["sinek"], "Meyve sineğiyle mücadele uzun süre böcek ilacına dayandı [1]. Kısır böcek salımı ana yöntem yapılınca havadan ilaçlama %90'dan fazla azaldı [1]. Aynı yıllarda bölgenin turunçgil ihracatı da büyüdü [1].",
     "", " Kısır böcek yönteminin kullanılmasıyla havadan yapılan ilaçlamada %90'ı aşan bir düşüş oldu [1].", "yinelenen düşünce"),
]


def isler():
    for ad, ozetler, metin, dogru, hatali, tur in SET:
        assert not dogru or metin.count(dogru) == 1, ad
        kaynak = [{"id": i + 1, "url": OZET[o][0], "excerpt": OZET[o][1]} for i, o in enumerate(ozetler)]
        yield ad, "hatasız", metin, kaynak, None
        yield ad, tur, metin.replace(dogru, hatali) if dogru else metin + hatali, kaynak, hatali.strip()


def yerel(adres, sure, dusunme):
    def sor(yuk, system):
        govde = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": json.dumps(yuk, ensure_ascii=False)}],
                 "temperature": 0, "max_tokens": 2500, "response_format": {"type": "json_object"}, **dusunme}
        istek = urllib.request.Request(adres.rstrip("/") + "/v1/chat/completions", data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(istek, timeout=sure) as r:
            d = json.load(r)
        return d["choices"][0]["message"]["content"], d.get("usage") or {}
    return sor


def bulutta(ad):
    from app import model_router
    def sor(yuk, system):
        return model_router.route(yuk, system=system, validate=lambda t: True, _names=[ad]), {}
    return sor


def coz(metin):
    from app.model_draft import _strip_fences
    try:
        d = json.loads(_strip_fences(metin))
    except (TypeError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("verdict") in ("uygun", "düzeltilmeli") and isinstance(d.get("issues"), list) else None


def hatali_cumle(metin, parca):
    """Hatanın içinde olduğu cümle; parça zaten bir cümleyse kendisi."""
    import re
    return next((c for c in re.split(r"(?<=[.!?])\s+", metin) if parca[:40] in c), parca)


def olc(sor, en_cok=None):
    from app import makale
    satir = []
    for n, (ad, tur, metin, kaynak, hatali) in enumerate(isler()):
        if en_cok and n >= en_cok:
            break
        basla = time.monotonic()
        try:
            cevap, kullanim = sor({"draft": metin, "brief_facts": None, "sources": kaynak}, makale.DENETIM)
            d, hata = coz(cevap), None
        except Exception as h:  # tek isteğin hatası ölçümü durdurmaz, satıra yazılır
            d, hata, kullanim = None, f"{type(h).__name__}: {str(h)[:160]}", {}
        uyari = bool(d) and d["verdict"] == "düzeltilmeli" and bool(d["issues"] or d.get("sentences"))
        yer = None
        if hatali and uyari:
            c = hatali_cumle(metin, hatali)
            yer = any(len(str(s).strip()) > 15 and (str(s).strip()[:60] in c or c[:60] in str(s)) for s in d.get("sentences") or [])
        satir.append({"ad": ad, "tur": tur, "uyari": uyari, "dogru_yer": yer, "gecerli": d is not None, "sn": round(time.monotonic() - basla, 1),
                      "gelen": kullanim.get("prompt_tokens"), "giden": kullanim.get("completion_tokens"), "sorunlar": (d or {}).get("issues", [])[:4], "hata": hata})
        s = satir[-1]
        print(f"{'✓' if (uyari and yer) or (not hatali and d and not uyari) else '✗'} {ad} | {tur} | uyarı={uyari} yer={yer} | {s['sn']} sn | {s['giden']} | {hata or '; '.join(map(str, s['sorunlar']))[:230]}", flush=True)
    hatali, temiz = [s for s in satir if s["tur"] != "hatasız"], [s for s in satir if s["tur"] == "hatasız"]
    return {"yakalanan": sum(bool(s["uyari"] and s["dogru_yer"]) for s in hatali), "hatali": len(hatali), "haksiz_uyari": sum(s["uyari"] for s in temiz), "temiz": len(temiz),
            "gecersiz": sum(not s["gecerli"] for s in satir), "ortalama_sn": round(sum(s["sn"] for s in satir) / max(1, len(satir)), 1), "satirlar": satir}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--saglayici")
    p.add_argument("--adres")
    p.add_argument("--ad", default="")
    p.add_argument("--sure", type=int, default=900)
    p.add_argument("--dusunme", default="{}", help="isteğe eklenecek JSON (ör. düşünme düzeyi)")
    p.add_argument("--en-cok", type=int)
    p.add_argument("--cikti")
    a = p.parse_args(argv)
    r = olc(bulutta(a.saglayici) if a.saglayici else yerel(a.adres, a.sure, json.loads(a.dusunme)), a.en_cok)
    print("KIYAS " + json.dumps({"model": a.ad or a.saglayici, **{k: v for k, v in r.items() if k != "satirlar"}}, ensure_ascii=False))
    if a.cikti:
        Path(a.cikti).write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
