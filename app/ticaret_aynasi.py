"""Dış ticaret aynası: Türkiye'nin bildirdiği ihracat ile alıcının gümrüğünde kaydedilen ithalat (miktar, ton).

Aynı malı iki ayrı idare tartar: Türkiye'nin sayısı TÜİK kökenlidir, alıcının sayısı kendi gümrüğünündür. Bu yüzden iki
bildirim birbirinden bağımsızdır ve çapraz doğrulamada (app/cross_verify.py) iki ayrı köken sayılır.

  - BM Comtrade (comtradeapi.un.org, anahtarsız önizleme): Türkiye'nin ihracatı ve ülkelerin Türkiye'den ithalatı. Yalnız
    iki tarafın da bildirdiği ülkeler toplanır; miktarı tahminse (isNetWgtEstimated) o ülke karşılaştırmaya girmez.
  - Eurostat Comext (DS-045409, giriş gerektirmez): AB-27'nin Türkiye'den ithalatı; Türkiye'nin AB-27'ye bildirimiyle kıyaslanır.

Yalnız toplamlar kaydedilir, ülke satırları saklanmaz. Fark düzeltilmez ve nedeni tahmin edilmez: yıl sonu sevkiyatı, aktarma
ya da menşe farkı olabilir. Son altı tamamlanmış yıl okunur; her okumada listenin bir bölümü (`sira`). Toplayan ve kaydeden: app/open_data.py ("ticaret").
"""
from __future__ import annotations

import json
import time
import urllib.parse

V2_KATMAN = "Veri toplama"
COMTRADE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS?"
COMEXT = "https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?"
SUNUCULAR = ("comtradeapi.un.org", "ec.europa.eu")
KAYNAK, KAYNAK_AB = "BM Comtrade", "Eurostat Comext"
TURKIYE, DUNYA = 792, 0
AB27 = frozenset((40, 56, 100, 191, 196, 203, 208, 233, 246, 251, 276, 300, 348, 372, 380, 428, 440, 442, 470, 528, 616, 620, 642, 703, 705, 724, 752))
# konu anahtarı → (yazıdaki adı, HS 2022 kodu). Kod birden çok ürünü topluyorsa ad bunu söyler. Nar, dut, çoğu ot ve baharat HS'de kendi kodu
# olmayan "diğerleri" satırındadır: hangi ürünün ihracatı olduğu bilinemediği için listede yoktur.
URUNLER = {
    "wheat": ("buğday", "1001"), "rye": ("çavdar", "1002"), "barley": ("arpa", "1003"), "oat": ("yulaf", "1004"), "maize": ("mısır", "1005"), "rice": ("pirinç ve çeltik", "1006"),
    "buckwheat": ("karabuğday", "100810"), "chickpea": ("nohut", "071320"), "lentil": ("mercimek", "071340"), "dry_bean": ("kuru fasulye", "071333"),
    "dry_pea": ("kuru bezelye", "071310"), "faba_bean": ("kuru bakla", "071350"), "sunflower": ("ayçiçeği tohumu", "1206"), "soy": ("soya", "1201"), "cotton": ("lif pamuk", "5201"),
    "peanut": ("yer fıstığı", "1202"), "sesame": ("susam", "120740"), "rapeseed": ("kanola", "1205"), "safflower": ("aspir", "120760"), "poppy": ("haşhaş tohumu", "120791"),
    "flax": ("keten tohumu", "1204"), "potato": ("patates", "0701"), "sweet_potato": ("tatlı patates", "071420"), "tobacco": ("yaprak tütün", "2401"), "hop": ("şerbetçiotu", "1210"),
    "tomato": ("domates", "0702"), "pepper": ("biber", "070960"), "eggplant": ("patlıcan", "070930"), "cucumber": ("hıyar", "0707"), "watermelon": ("karpuz", "080711"),
    "melon": ("kavun", "080719"), "onion": ("kuru ve taze soğan", "070310"), "garlic": ("sarımsak", "070320"), "leek": ("pırasa", "070390"), "green_bean": ("taze fasulye", "070820"),
    "green_pea": ("taze bezelye", "070810"), "spinach": ("ıspanak", "070970"), "cabbage": ("lahana", "070490"), "cauliflower": ("karnabahar ve brokoli", "070410"),
    "lettuce": ("marul ve hindiba", "0705"), "carrot": ("havuç ve şalgam", "070610"), "zucchini": ("kabak", "070993"), "artichoke": ("enginar", "070991"),
    "asparagus": ("kuşkonmaz", "070920"), "celery": ("sap kerevizi", "070940"), "mushroom": ("kültür mantarı", "070951"),
    "lemon": ("limon", "080550"), "mandarin": ("mandalina", "080521"), "orange": ("portakal", "080510"), "grapefruit": ("greyfurt", "080540"),
    "apple": ("elma", "080810"), "pear": ("armut", "080830"), "quince": ("ayva", "080840"), "apricot": ("taze kayısı", "080910"), "dried_apricot": ("kuru kayısı", "081310"),
    "cherry": ("kiraz", "080929"), "sour_cherry": ("vişne", "080921"), "peach": ("şeftali ve nektarin", "080930"), "plum": ("erik", "080940"), "grape_fresh": ("taze üzüm", "080610"),
    "raisin": ("kuru üzüm", "080620"), "fig": ("incir", "080420"), "banana": ("muz", "0803"), "avocado": ("avokado", "080440"), "kiwifruit": ("kivi", "081050"),
    "strawberry": ("çilek", "081010"), "raspberry": ("ahududu ve böğürtlen", "081020"), "blueberry": ("maviyemiş", "081040"), "persimmon": ("Trabzon hurması", "081070"),
    "hazelnut_shelled": ("iç fındık", "080222"), "hazelnut_inshell": ("kabuklu fındık", "080221"), "walnut_shelled": ("iç ceviz", "080232"), "walnut_inshell": ("kabuklu ceviz", "080231"),
    "almond_shelled": ("iç badem", "080212"), "almond_inshell": ("kabuklu badem", "080211"), "pistachio_inshell": ("kabuklu Antep fıstığı", "080251"),
    "pistachio_shelled": ("iç Antep fıstığı", "080252"), "chestnut": ("kabuklu kestane", "080241"), "tea": ("çay", "0902"), "cumin": ("kimyon", "090931"), "coriander": ("kişniş", "090921"),
    "anise": ("anason, rezene ve benzeri tohumlar", "090961"), "saffron": ("safran", "091020"), "carob": ("keçiboynuzu", "121292"), "olive_oil": ("zeytinyağı", "1509"),
    "table_olive": ("sofralık zeytin", "200570"), "tomato_paste": ("domates salçası", "200290"), "wheat_flour": ("buğday unu", "1101"), "sunflower_oil": ("ayçiçeği ve aspir yağı", "1512"),
    "sugar": ("şeker", "1701")}
TR_BILDIRIM, ALICI_BILDIRIM, AB_BILDIRIM = "ihracat (Türkiye bildirimi)", "ithalat (alıcı ülke bildirimi)", "ithalat (AB bildirimi)"
BOLGE_DUNYA, BOLGE_ORTAK, BOLGE_AB = "Türkiye → dünya", "Türkiye → ortak alıcılar", "Türkiye → AB-27"
ONIZLEME_SINIRI, EN_AZ_ULKE, PAKET, DENEME = 500, 5, 3, 4
PAY, YIL_CIFTI = 10, 3  # Comtrade yavaştır (istek başına ~10 sn): her okumada 10 ürünün iki yılı; 27 okumada bütün ürünlerin son altı yılı


def _oku(getir, adres, bekle):
    """429 ve sunucu hatasında bekleyip yeniden dener; diğer hata yukarı gider."""
    for i in range(DENEME):
        try:
            return json.loads(getir(adres))
        except Exception as h:  # noqa: BLE001 — geçici hata ayrılır, kalıcı hata yükseltilir
            kod = getattr(h, "code", None)
            if i == DENEME - 1 or not (kod == 429 or (kod or 0) >= 500 or isinstance(h, TimeoutError)):
                raise
            bekle(3 + 3 * i)


def _comtrade_adresi(yil, kodlar, ihracat):
    taraf = {"reporterCode": TURKIYE} if ihracat else {"partnerCode": TURKIYE}
    return COMTRADE + urllib.parse.urlencode({"period": yil, **taraf, "cmdCode": ",".join(kodlar), "flowCode": "X" if ihracat else "M"}, safe=",")


def comtrade(getir, yil, kodlar, ihracat, bekle=time.sleep):
    """{HS kodu: {ülke: (ton, miktar tahmini mi)}}. Önizleme 500 satırda kesilir: sınıra dayanan istek ikiye bölünür, tek kodda kesilen sonuç kullanılmaz."""
    veri = _oku(getir, _comtrade_adresi(yil, kodlar, ihracat), bekle)
    satirlar = veri.get("data")
    if not isinstance(satirlar, list):
        raise ValueError("Comtrade yanıtında veri listesi yok")
    bekle(1)
    if len(satirlar) >= ONIZLEME_SINIRI:
        if len(kodlar) == 1:
            raise ValueError(f"Comtrade önizleme sınırı: {kodlar[0]} {yil} eksik gelmiş olabilir")
        orta = len(kodlar) // 2
        return comtrade(getir, yil, kodlar[:orta], ihracat, bekle) | comtrade(getir, yil, kodlar[orta:], ihracat, bekle)
    out = {k: {} for k in kodlar}
    for r in satirlar:
        if r.get("cmdCode") not in out or r.get("partner2Code") or r.get("motCode") or r.get("customsCode") not in (None, "C00"):
            continue  # alt kırılım satırı toplamla birlikte sayılmaz
        if r.get("netWgt"):
            out[r["cmdCode"]][r["partnerCode" if ihracat else "reporterCode"]] = float(r["netWgt"]) / 1000, bool(r.get("isNetWgtEstimated"))
    return out


def comext(getir, yillar, kod, bekle=time.sleep):
    """{yıl: ton}: AB-27'nin Türkiye'den ithalatı (kaynakta 100 kg)."""
    adres = COMEXT + urllib.parse.urlencode([("freq", "A"), ("reporter", "EU27_2020"), ("partner", "TR"), ("product", kod), ("flow", 1),
                                             ("indicators", "QUANTITY_IN_100KG"), *(("time", y) for y in yillar)])
    veri = _oku(getir, adres, bekle)
    if veri["dimension"]["indicators"]["category"]["index"].keys() != {"QUANTITY_IN_100KG"}:
        raise ValueError("Comext beklenen ölçüyü vermedi")
    # Yıl dışındaki her boyut tek değerlidir: değerin sırası yılın sırasıdır.
    return {int(y): float(veri["value"][str(i)]) / 10 for y, i in veri["dimension"]["time"]["category"]["index"].items() if veri["value"].get(str(i)) is not None}


def _kayit(konu, yil, bolge, olcu, ton, not_, adres, erisim, ab=False):
    kod = URUNLER[konu][1]
    ad = "Eurostat Comext (DS-045409)" if ab else "BM Comtrade"
    return {"source": KAYNAK_AB if ab else KAYNAK, "dataset": "comext_ds045409" if ab else "comtrade_hs", "subject": konu, "region": bolge, "period": str(yil),
            "measure": olcu, "value": str(round(ton)), "unit": "ton", "series": f"{kod}|{bolge}|{olcu}", "source_url": adres,
            "citation": f"{ad}, HS {kod}; {not_}; erişim {erisim}"}


def kayitlar(konu, yil, tr, alici, ab, erisim):
    """Bir ürün ve yılın toplamları. Karşılaştırılacak iki taraf yoksa o çift yazılmaz (eksik taraf sıfır sayılmaz)."""
    kod, out = URUNLER[konu][1], []
    giden, gelen = _comtrade_adresi(yil, [kod], True), _comtrade_adresi(yil, [kod], False)
    if tr.get(DUNYA):
        out.append(_kayit(konu, yil, BOLGE_DUNYA, TR_BILDIRIM, tr[DUNYA][0], "Türkiye'nin bildirdiği toplam ihracat", giden, erisim))
    # Miktarı BM'nin değerden tahmin ettiği ülke ikili karşılaştırmaya girmez; toplamlardan ise düşürülmez (düşürmek yapay fark yaratır).
    ortak = sorted(c for c, (_, tahmin) in alici.items() if c != DUNYA and not tahmin and c in tr and not tr[c][1])
    if len(ortak) >= EN_AZ_ULKE:
        not_ = f"iki tarafın da bildirdiği {len(ortak)} ülke"
        out.append(_kayit(konu, yil, BOLGE_ORTAK, TR_BILDIRIM, sum(tr[c][0] for c in ortak), not_, giden, erisim))
        out.append(_kayit(konu, yil, BOLGE_ORTAK, ALICI_BILDIRIM, sum(alici[c][0] for c in ortak), not_, gelen, erisim))
    ab_tr = sum(ton for c, (ton, _) in tr.items() if c in AB27)
    if ab and ab_tr:
        out.append(_kayit(konu, yil, BOLGE_AB, TR_BILDIRIM, ab_tr, "Türkiye'nin 27 AB ülkesine bildirdiği ihracat", giden, erisim))
        out.append(_kayit(konu, yil, BOLGE_AB, AB_BILDIRIM, ab, "AB-27'nin Türkiye'den ithalatı", COMEXT + urllib.parse.urlencode(
            {"freq": "A", "reporter": "EU27_2020", "partner": "TR", "product": kod, "flow": 1, "indicators": "QUANTITY_IN_100KG", "time": yil}), erisim, ab=True))
    return out


def sira(kacinci, bu_yil):
    """(konular, yıllar): kacinci okumanın payı. Önce bütün ürünlerin son iki yılı, sonra önceki yıllar; bitince başa döner."""
    bolum = -(-len(URUNLER) // PAY)
    geri = 2 * (kacinci // bolum % YIL_CIFTI)
    return list(URUNLER)[kacinci % bolum::bolum], (bu_yil - 2 - geri, bu_yil - 1 - geri)


def topla(getir, konular, yillar, erisim, bekle=time.sleep):
    """(kayıtlar, hatalar). Bir istek düşerse o ürünler atlanır, diğerleri okunur."""
    hata = []
    kod = {k: URUNLER[k][1] for k in konular}

    def dene(ad, is_, bos):
        try:
            return is_()
        except Exception as h:  # noqa: BLE001 — kaynak hatası raporda görünür
            hata.append(f"{ad}: {type(h).__name__} {getattr(h, 'code', '') or str(h)[:80]}".strip())
            return bos
    ab = {k: dene(f"Comext {URUNLER[k][0]}", lambda k=k: comext(getir, yillar, kod[k], bekle), {}) for k in konular}
    out = []
    for yil in yillar:
        for i in range(0, len(konular), PAKET):
            grup = konular[i:i + PAKET]
            taraf = [dene(f"Comtrade {yil} {'ihracat' if x else 'ithalat'} {', '.join(URUNLER[k][0] for k in grup)}",
                          lambda x=x: comtrade(getir, yil, [kod[k] for k in grup], x, bekle), {}) for x in (True, False)]
            for k in grup:
                out += kayitlar(k, yil, taraf[0].get(kod[k], {}), taraf[1].get(kod[k], {}), ab[k].get(yil), erisim)
    return out, hata
