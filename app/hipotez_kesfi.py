"""Hipotez keşfi: keşfedilen konulardan ve eldeki veriden sınanabilir hipotez kurar, kaliteden geçirir, sırayla sınar.

Editör isteği (23 Aralık 2026). Yapay zekâsızdır; yazı üretmez, yayın yapmaz (publish_enabled=false). Kendi dosyasında çalışır,
hazineyi yalnız okur.

Dört kaynak:
  veri iliskisi  : ürün × iklim ölçüsü × dönem; beklenen yön sınamadan önce config/kesif_hipotezleri.json'a yazılmıştır
  bolgesel sorun : etkinin kurak/yağışlı ya da serin/sıcak illerde farklı olması
  celiski        : yayınların zıt yön gösterdiği konu; ayırıcı koşul önerilir
  bilgi boslugu  : bir üründe tutarlı sonucun benzer üründe ya da Türkiye'de hiç ölçülmemiş olması

Veri sınaması (ölçütler sonuçtan önce sabitlendi):
  1. İl verimi ve iklim, kendi eğiliminden arındırılır; yıllar bütün illerde birlikte karıştırılır. Eşik bütün ailenin en büyüğüdür.
  2. Sahte sınama: hasattan sonraki yılın havası verimi etkileyemez; ilişki orada da çıkıyorsa hipotez elenir.
  3. Tekrar: 2015 ve sonrası tek başına aynı yönde ve anlamlı çıkmalı; ilk dönem ve ikinci iklim kaynağı da aynı yönü göstermelidir.
     2015 sonrası ilk sınamanın da içindedir; bu yüzden sonuç "tekrarlandı"dır, tam bağımsız doğrulama değildir (o, yeni yılların
     verisi ya da saha denemesiyle olur).
Önceki sonuçtan yeni hipotez (turet): sınanan her ilişki için "yalnız belli illerde mi", "hangi ayda" ve "dönem kayınca" soruları yeni hipotezdir.
İlk kuşağın adayları sonuçlara bakılmadan bellidir ve hepsi birden tek ailedir; sonraki kuşak yalnız tutandan iner, eşiği her kuşakta yarılanır.
Aynı kayıtlarla sınandıkları için atalarından bağımsız kanıt sayılmazlar.

Aşmayan ilişki "çürütüldü" değil "kanıt yetersiz" yazılır. Ters yönde aşan "çürütüldü" olur. İlişki neden değildir.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import sqlite3

from app import kesif_motoru as km, konu_kesfi as kk, veri_tazele

V2_KATMAN = "Uzman araştırma motorları"
KURAL = kk.KOK / "config" / "kesif_hipotezleri.json"
BAGIMSIZ_YIL = 2015
P_ESIK, EN_AZ_IL, EN_COK_EKSIK, KARISTIRMA = 0.05, 5, 4, 2000
EN_AZ_TUTARLI, TUTARLI_PAY = 3, 0.8   # aktarma ve Türkiye hipotezi için yayın sayısı ve aynı yön payı
YENI_YAYIN = 3                        # yayınla sınamada, kurulduktan sonra gelen en az yayın
TUR_EN_COK, NESNE_EN_COK = 45, 8
KUSAK_EN_COK, UC_AY = 4, 3            # türetme derinliği; daha uzun dönem tek tek aylara bölünmez
KUYRUK, BEKLIYOR, DESTEK, DOGRU, CURUK, YETERSIZ, SINANAMAZ = ("sırada", "beklemede", "veride destekleniyor", "ayrı sınamalarda tekrarlandı", "çürütüldü",
                                                                "kanıt yetersiz", "veri yok, deneme gerekli")
YAYIN_BEKLE = "yeni yayın bekliyor"
ETIKET = "hipotez; doğrulanmış bulgu değildir"
AY = [*"ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık".split()]
IKLIM_DESEN = {"yağış": r"rainfall|precipitation|drought|water deficit|soil moisture|water stress", "yağış düzensizliği": r"rainfall|precipitation|drought",
               "sıcaklık": r"temperature|\bheat\b|warming|chilling|climate", "en yüksek sıcaklık": r"\bheat\b|high temperature|temperature|climate",
               "en düşük sıcaklık": r"frost|cold|freez|chilling|low temperature|climate", "don günü": r"frost|cold|freez|chilling|low temperature|climate"}
YON_ADI = {1: "artar", -1: "azalır"}
# Hepsi NASA POWER noktalarından; ikinci kaynak yağışta NASA POWER, ötekilerde ERA5-Land.
NOKTA = {"sıcaklık": "t2m_ort", "don günü": "don_gunu", "en düşük sıcaklık": "t2m_min_en_dusuk", "en yüksek sıcaklık": "t2m_max_en_yuksek"}
ERA = {"sıcaklık": "t2m_ort_c", "don günü": "don_gunu_tmin_lt0", "en düşük sıcaklık": "t2m_min_en_dusuk_c", "en yüksek sıcaklık": "t2m_max_en_yuksek_c"}


def kurallar(yol=KURAL) -> dict:
    return json.loads(Path(yol).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- iklim ve ölçü
def iklim_oku(dizin=km.IKLIM) -> tuple[dict, dict]:
    """(birinci kaynak, ikinci kaynak): {(ölçü, il, yıl, ay): değer}."""
    bir, iki, nokta = {k: v for k, v in km.iklim_oku(dizin).items() if k[0] == "yağış"}, {}, defaultdict(list)
    with gzip.open(veri_tazele.dosya(dizin, "nasa_power_nokta_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yer = (r["il"], int(r["yil"]), int(r["ay"]))
            for ad, s in NOKTA.items():
                if r[s]:
                    nokta[ad, *yer].append(float(r[s]))
            if r["yagis_mm_top"]:
                nokta["2yağış", *yer].append(float(r["yagis_mm_top"]))
    for k, v in nokta.items():
        o = sum(v) / len(v)
        if k[0] == "2yağış":
            iki["yağış", *k[1:]] = o
        else:
            bir[k] = o
    with gzip.open(veri_tazele.dosya(dizin, "era5land_il_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["agirlik"] == "tarim" or (r["agirlik"] == "alan" and ("sıcaklık", r["il"], int(r["yil"]), int(r["ay"])) not in iki):
                for ad, s in ERA.items():
                    if r[s]:
                        iki[ad, r["il"], int(r["yil"]), int(r["ay"])] = float(r[s])
    return bir, iki


def deger(iklim, olcu, il, yil, kayma, aylar):
    """Dönemin ölçüsü; bir ayı bile eksikse None. Düzensizlik, yağışın aylara toplanma derecesidir (Oliver yağış yoğunlaşma göstergesi)."""
    ham = "yağış" if olcu == "yağış düzensizliği" else olcu
    v = [iklim.get((ham, il, yil + kayma + (a - 1) // 12, (a - 1) % 12 + 1)) for a in aylar]
    if None in v:
        return None
    if olcu == "yağış düzensizliği":
        return 100 * sum(x * x for x in v) / sum(v) ** 2 if sum(v) > 0 else None
    return {"en düşük sıcaklık": min, "en yüksek sıcaklık": max}.get(olcu, sum)(v) / (len(v) if olcu == "sıcaklık" else 1)


def donem(kayma, aylar) -> str:
    ad = [AY[(a - 1) % 12] for a in (aylar[0], aylar[-1])]
    return ("önceki yılın " if kayma and aylar[-1] <= 12 else "") + "–".join(dict.fromkeys(ad))


def _iller(seri, iklim, urun, olcu, kayma, aylar, yillar, kaydir=0) -> dict:
    out = {}
    for (u, il), s in seri.items():
        if u == urun:
            v = {y: x for y in yillar if y in s and (x := deger(iklim, olcu, il, y + kaydir, kayma, aylar)) is not None}
            if len(v) >= len(yillar) - min(EN_COK_EKSIK, len(yillar) // 4) - kaydir:
                ys = sorted(v)
                out[il] = (ys, km._sapma(ys, [s[y] for y in ys]), km._sapma(ys, [v[y] for y in ys]))
    return out


def olc(seri, iklim, h, yillar, kaydir=0, ayrac=None) -> dict | None:
    """Bir hipotezin yıl × yıl matrisi. Bölgesel hipotezde güçlü beklenen iller eksi öteki iller."""
    k = h["sinama"]
    iller = _iller(seri, iklim, k["urun"], k["olcu"], k["kayma"], k["aylar"], yillar, kaydir)
    n = len(yillar)
    if k.get("ayrac"):
        sirali = sorted((il for il in iller if ayrac and (k["ayrac"], il) in ayrac), key=lambda il: (ayrac[k["ayrac"], il], il))
        yari = len(sirali) // 2
        if yari < EN_AZ_IL:
            return None
        a, b = sirali[:yari], sirali[-yari:]
        guclu, oteki = (a, b) if k["guclu"] == "düşük" else (b, a)
        x, _ = km.capraz([iller[i] for i in guclu], yillar)
        y, _ = km.capraz([iller[i] for i in oteki], yillar)
        m = [[p - q for p, q in zip(s, t)] for s, t in zip(x, y)]
        ek = {"r_guclu": round(sum(x[i][i] for i in range(n)), 2), "r_oteki": round(sum(y[i][i] for i in range(n)), 2), "iller": len(sirali)}
    else:
        if len(iller) < EN_AZ_IL:
            return None
        m, r = km.capraz(list(iller.values()), yillar)
        ek = {"iller": len(iller), "ayni_yon": round(100 * sum(1 for v in r if v is not None and v * h["yon"] > 0) / len(r))}
    return {"m": m, "r": sum(m[i][i] for i in range(n)), **ek}


def sina(hipotezler: list[dict], seri, iklim, iklim2, karistirma=KARISTIRMA, esik=P_ESIK) -> None:
    """Veriyle sınanabilen bütün hipotezleri tek aile olarak sınar; durum ve ölçüleri yazar. Kaynak veri değişmez."""
    son = max((y for s in seri.values() for y in s), default=km.ILK_YIL)
    yillar = list(range(km.ILK_YIL, son + 1))
    yeni = [y for y in yillar if y >= BAGIMSIZ_YIL]
    ayrac = _ayrac(iklim, yillar)
    aile = []
    for h in hipotezler:
        s = olc(seri, iklim, h, yillar, 0, ayrac)
        if s is None:
            h.update(durum=SINANAMAZ, sonuc={"neden": f"en az {EN_AZ_IL} ilde yeterli yıl yok"})
        else:
            aile.append((h, s))
    if not aile:
        return
    km._ele([s for _, s in aile], len(yillar), karistirma)
    for h, s in aile:
        o = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if k not in ("m", "z")} | {"aile": len(aile), "yillar": [yillar[0], son]}
        yon = 1 if s["r"] > 0 else -1
        if s["p"] > esik:
            h.update(durum=YETERSIZ, sonuc=o | {"neden": "ilişki tesadüf sınırını aşmıyor"})
            continue
        # İkinci iklim yılı hasattan sonradır: önceki yıldan başlayan pencerede iki yıl kaydırılır.
        sahte = olc(seri, iklim, h, yillar[:-1], 1 - h["sinama"]["kayma"], ayrac)
        if sahte and km._ele([sahte], len(yillar) - 1, karistirma)[0]["p"] <= P_ESIK:
            h.update(durum=YETERSIZ, sonuc=o | {"neden": "hasattan sonraki havayla da aynı ilişki çıkıyor"})
            continue
        b, i = olc(seri, iklim, h, yeni, 0, ayrac), olc(seri, iklim2, h, yeni, 0, ayrac)
        ilk = olc(seri, iklim, h, [y for y in yillar if y < BAGIMSIZ_YIL], 0, ayrac)
        o["ilk_donem_r"] = round(ilk["r"], 3) if ilk else None
        if b:
            km._ele([b], len(yeni), karistirma)
            o["ayri_donem"] = {"yillar": [yeni[0], son], "r": round(b["r"], 3), "p": round(b["p"], 4)}
        if i:
            km._ele([i], len(yeni), karistirma)
            o["ikinci_kaynak"] = {"r": round(i["r"], 3), "p": round(i["p"], 4)}
        o["yon"] = yon
        if yon != h["yon"]:
            h.update(durum=CURUK, sonuc=o | {"neden": "ilişki beklenenin tersi yönde"})
        elif b and i and ilk and ilk["r"] * yon > 0 and b["r"] * yon > 0 and b["p"] <= P_ESIK and i["r"] * yon > 0:
            h.update(durum=DOGRU, sonuc=o)
        else:
            h.update(durum=DESTEK, sonuc=o | {"neden": "ayrı dönemde ya da ikinci iklim kaynağında tekrarlanmadı"})


def _ayrac(iklim, yillar) -> dict:
    top, say = defaultdict(float), Counter()
    for (o, il, y, _), v in iklim.items():
        if o in ("yağış", "sıcaklık") and yillar[0] <= y <= yillar[-1]:
            top[o, il] += v
            say[o, il] += 1
    return {(f"uzun yıllar {'yağışı' if o == 'yağış' else 'sıcaklığı'}", il): v / say[o, il] for (o, il), v in top.items()}


# ---------------------------------------------------------------- hipotez kurma
def _kimlik(*p) -> str:
    return "hip-" + hashlib.sha256("|".join(map(str, p)).encode()).hexdigest()[:12]


def _de(s: str) -> str:
    """Bağlaç olan de/da, önündeki sözcüğün son ünlüsüne uyar."""
    return "da" if next((c for c in reversed(s) if c in "aeıioöuü"), "e") in "aıou" else "de"


def _buyuk(s: str) -> str:
    return ("İ" if s[0] == "i" else s[0].upper()) + s[1:]


def _kaynak_ara(yay, urun_desen, iklim_desen) -> list[dict]:
    u, i = re.compile(urun_desen), re.compile(iklim_desen)
    v = [(d, y) for d, y in yay.items() if u.search(y["cumle"][0]) and any(i.search(c) for c in y["cumle"])]
    v.sort(key=lambda x: (not i.search(x[1]["cumle"][0]), not x[1]["tr"], -(x[1]["yil"] or 0), x[0]))
    return [{"doi": d, "baslik": y["baslik"], "yil": y["yil"], "tr": y["tr"]} for d, y in v[:5]]


def veri_hipotezleri(k: dict, yay: dict, ing: dict) -> list[dict]:
    out, bellek = [], {}

    def kaynak(urun, olcu):
        if (urun, olcu) not in bellek:
            ad = ing.get(urun, "").removeprefix("dry ").removeprefix("green ")
            bellek[urun, olcu] = _kaynak_ara(yay, rf"\b{re.escape(ad)}(?:s|es)?\b", IKLIM_DESEN[olcu]) if ad else []
        return bellek[urun, olcu]

    ortak = {"sinir": ["İlişki neden kanıtı değildir", "İl ortalaması tek tarlayı temsil etmez", "Sulama, çeşit ve ekim tarihi il düzeyinde ayrılamaz"],
             "yontem": "Eğilimden arındırılmış il verimi ile iklim sapmasının ortak ilişkisi; yıllar birlikte karıştırılarak aile eşiği",
             "dogrulama": f"{BAGIMSIZ_YIL} ve sonrası ayrı dönem; ikinci iklim kaynağı; hasattan sonraki havayla sahte sınama", "veri": "elde var",
             "veri_kaynagi": [km.KAYNAKLAR["tuik"], km.KAYNAKLAR["yağış"], km.KAYNAKLAR["sıcaklık"]], "olcum": "il ortalama verimi, dekara kilogram"}
    for r in k["kurallar"]:
        for u in k["gruplar"][r["grup"]]:
            d = donem(r["kayma"], r["aylar"])
            out.append({"kimlik": _kimlik("veri", u, r["olcu"], r["kayma"], r["aylar"]), "tur": "veri_iliskisi", "nesne": u, "yon": r["yon"],
                        "hipotez": f"{_buyuk(u)}: {d} döneminde {r['olcu']} arttığında verim {YON_ADI[r['yon']]}.", "bagimsiz_degisken": f"{d} {r['olcu']}",
                        "sonuc_degiskeni": f"{u} verimi", "gerekce": r["neden"], "alternatif": r["alternatif"], "kaynaklar": kaynak(u, r["olcu"]),
                        "yanlislama": f"İlişki tesadüf sınırını aşar ve ters yönde çıkarsa ({YON_ADI[-r['yon']]}) hipotez çürür; aşmazsa kanıt yetersiz sayılır",
                        "sinama": {"urun": u, "olcu": r["olcu"], "kayma": r["kayma"], "aylar": r["aylar"]}, **ortak})
    for b in k["bolgesel"]:
        temel = next(r["yon"] for r in k["kurallar"] if b["urun"] in k["gruplar"][r["grup"]] and r["olcu"] == b["olcu"] and r["aylar"] == b["aylar"])
        d = donem(b["kayma"], b["aylar"])
        out.append({"kimlik": _kimlik("bolge", b["urun"], b["olcu"], b["aylar"], b["ayrac"]), "tur": "bolgesel_sorun", "nesne": b["urun"], "yon": temel,
                    "hipotez": f"{_buyuk(b['urun'])}: {d} {b['olcu']} ile verim arasındaki bağ, {b['ayrac']} {b['guclu']} olan illerde daha güçlüdür.",
                    "bagimsiz_degisken": f"{d} {b['olcu']} ve ilin {b['ayrac']}", "sonuc_degiskeni": f"{b['urun']} verimi", "gerekce": b["neden"],
                    "alternatif": ["İki il grubunda sulama payı farklıdır", "İki il grubunda çeşit farklıdır"], "kaynaklar": kaynak(b["urun"], b["olcu"]),
                    "yanlislama": "İki il grubu arasındaki fark tesadüf sınırını aşar ve ters yönde çıkarsa hipotez çürür; aşmazsa kanıt yetersiz sayılır",
                    "sinama": {"urun": b["urun"], "olcu": b["olcu"], "kayma": b["kayma"], "aylar": b["aylar"], "ayrac": b["ayrac"], "guclu": b["guclu"]}, **ortak})
    return out


def _tutarli(t) -> int | None:
    y = [k["yon"] for k in t["kaynaklar"] if k["yon"]]
    s = Counter(y).most_common(1)
    return s[0][0] if len(y) >= EN_AZ_TUTARLI and s[0][1] >= TUTARLI_PAY * len(y) else None


def konu_hipotezleri(konular: list[dict], tum_konu: list[dict], k: dict, a: dict) -> list[dict]:
    """Seçilmiş konulardan çelişki, aktarma ve Türkiye hipotezleri; öncelik puanı yüksek konu önce."""
    ad, out = a["nesneler"], []
    var = {(t["nesne"], t["etken"], t["sonuc"]) for t in tum_konu}
    kume = {n: [m for m in v if m != n] for v in k["kume"].values() for n in v}

    def kur(tur, t, nesne, yon, metin, bag, gerekce, alt, yanlis, **ek):
        out.append({"kimlik": _kimlik(tur, nesne, t["etken"], t["sonuc"]), "tur": tur, "nesne": ad[nesne][1], "yon": yon, "hipotez": metin, "bagimsiz_degisken": bag,
                    "sonuc_degiskeni": f"{ad[nesne][1]}: {t['sonuc']}", "gerekce": gerekce, "alternatif": alt, "yanlislama": yanlis, "konu": t["kimlik"], "alan": t["alan"],
                    "kaynaklar": [{x: s[x] for x in ("doi", "baslik", "yil", "tr", "yon")} for s in t["kaynaklar"]], "olcum": t["sonuc"], "puan_konu": t["puan"],
                    "yontem": "Kurulduktan sonra bulunan yayınların yönü sayılır; tarla ya da ahır denemesi kesin sonuç verir", "veri": t["veri"]["durum"],
                    "veri_kaynagi": [], "izle": {"nesne": nesne, "etken": t["etken"], "sonuc": t["sonuc"], "alan": t["alan"], **ek},
                    "dogrulama": f"Hipotez kurulurken kullanılmamış en az {YENI_YAYIN} yayın; ardından yerinde tekrarlı deneme",
                    "sinir": ["Yön, yayın cümlesinden kuralla okundu; tam metin denetlenmedi", "Yayınlarda uygulama dozu ve süresi farklıdır"]})

    for t in sorted(konular, key=lambda t: (-t["puan"], t["kimlik"])):
        n, e, s = t["nesne"], t["etken"], t["sonuc"]
        yonler = Counter(x["yon"] for x in t["kaynaklar"] if x["yon"])
        if "celiski" in t["bosluk_turu"] and yonler[1] and yonler[-1]:
            kosul, bek = k["kosul"][t["alan"]]
            kur("celiski", t, n, None, f"{_buyuk(e)} {ad[n][0]} {s} bazı çalışmalarda artırıyor, bazılarında azaltıyor; farkı {kosul} belirler: {bek}.", f"{e}; ayırıcı koşul: {kosul}",
                f"Hafızadaki yayınlardan {yonler[1]} tanesi artış, {yonler[-1]} tanesi azalış gösteriyor", ["Ölçüm yöntemi yayınlar arasında farklı olabilir", "Çeşit ya da ırk farkı"],
                "Aynı koşuldaki çalışmalarda da yön karışık kalırsa hipotez çürür")
        yon = _tutarli(t)
        if yon is None:
            continue
        if not any(x["tr"] for x in t["kaynaklar"]):
            kur("turkiye_boslugu", t, n, yon, f"{_buyuk(e)} Türkiye koşullarında da {ad[n][0]} {s} {'artırır' if yon > 0 else 'azaltır'}.", e,
                "Başka ülkelerdeki yayınlar aynı yönü gösteriyor; hafızada Türkiye ölçümü yok", ["Toprak ve iklim farkı", "Çeşit ya da ırk farkı"],
                "Türkiye'de yapılan çalışmalar ters yönü gösterirse hipotez çürür", tr=True)
        for m in kume.get(n, []):
            al = next(x for x in a["alanlar"] if x["id"] == t["alan"])
            if m in al["nesneler"] and (m, e, s) not in var:
                kur("bilgi_boslugu", t, m, yon, f"{_buyuk(ad[n][0])} görülen sonuç {ad[m][0]} {_de(ad[m][0])} geçerlidir: {e} {s} {'artırır' if yon > 0 else 'azaltır'}.", e,
                    f"{_buyuk(ad[n][1])} için yayınlar aynı yönü gösteriyor; {ad[m][1]} için hafızada yayın yok", ["İki bitkinin ya da hayvanın dayanıklılığı farklıdır", "Uygulama zamanı farklıdır"],
                    f"{_buyuk(ad[m][0])} yapılan çalışmalar ters yönü gösterirse hipotez çürür", kaynak_nesne=n)
                break
    return out


# ---------------------------------------------------------------- önceki sonuçtan yeni hipotez
def turet(hepsi: dict[str, dict], kusak: int) -> list[dict]:
    """`kusak` kuşağının hipotezleri, bir önceki kuşağın sınanmış ilişkilerinden. Birinci kuşakta bütün atalar (tutan da tutmayan da), sonra yalnız tutanlar.
    Beklenen yön atasınındır; sınamadan önce bellidir. Kurulmuş olan yeniden kurulmaz. Tutan ilişkinin dönemi uzatılmaz: arpada nisan–mayıs yağışı
    tutunca nisan–haziran, mart–temmuz da "tutar" ve hafıza aynı sonucun tekrarıyla dolar. Dönem, ürünün araştırma kurallarındaki aylarının dışına çıkmaz."""
    out, aylar = {}, defaultdict(set)
    for h in hepsi.values():
        if (s := h.get("sinama")) and not s["kayma"] and not h.get("kusak"):
            aylar[s["urun"]] |= set(s["aylar"])
    for h in sorted(hepsi.values(), key=lambda h: h["kimlik"]):
        s = h.get("sinama")
        if not s or s.get("ayrac") or h.get("kusak", 0) != kusak - 1 or h["durum"] not in ((DOGRU, DESTEK, CURUK, YETERSIZ) if kusak == 1 else (DOGRU,)):
            continue
        u, o, ay = s["urun"], s["olcu"], s["aylar"]
        adaylar = [(s | {"aylar": [m]}, "etki dönemin hangi ayından geliyor") for m in ay if 1 < len(ay) <= UC_AY]
        if not s["kayma"] and h["durum"] not in (DOGRU, DESTEK):
            adaylar += [(s | {"aylar": sorted([*ay, m])}, "dönem bir ay uzayınca ilişki belirginleşiyor mu") for m in (ay[0] - 1, ay[-1] + 1) if min(aylar[u]) <= m <= max(aylar[u])]
        su = o.startswith("yağış")
        ayrac, guclu = ("uzun yıllar yağışı", "düşük") if su else ("uzun yıllar sıcaklığı", "düşük" if o == "don günü" or h["yon"] > 0 else "yüksek")
        adaylar.append((s | {"ayrac": ayrac, "guclu": guclu}, "ilişki yalnız belli illerde mi görülüyor"))
        for y, soru in adaylar:
            d = donem(y["kayma"], y["aylar"])
            if y.get("ayrac"):
                k = _kimlik("bolge", u, o, y["aylar"], ayrac)
                ek = {"tur": "bolgesel_sorun", "hipotez": f"{_buyuk(u)}: {d} {o} ile verim arasındaki bağ, {ayrac} {guclu} olan illerde daha güçlüdür.",
                      "bagimsiz_degisken": f"{d} {o} ve ilin {ayrac}", "alternatif": ["İki il grubunda sulama payı farklıdır", "İki il grubunda çeşit farklıdır"]}
            else:
                k = _kimlik("veri", u, o, y["kayma"], y["aylar"])
                ek = {"tur": "veri_iliskisi", "hipotez": f"{_buyuk(u)}: {d} döneminde {o} arttığında verim {YON_ADI[h['yon']]}.", "bagimsiz_degisken": f"{d} {o}"}
            if k not in hepsi and k not in out:
                out[k] = {**{a: v for a, v in h.items() if a != "sonuc"}, **ek, "kimlik": k, "kusak": kusak, "ata": h["kimlik"], "sinama": y, "durum": KUYRUK, "eksik": [],
                          "gerekce": f"Önceki hipotezden doğdu ({h['hipotez'].rstrip('.')}): {soru}?",
                          "yanlislama": "Tesadüf sınırını aşar ve beklenenin tersi yönde çıkarsa hipotez çürür; aşmazsa kanıt yetersiz sayılır"}
                out[k]["oncelik"] = oncelik(out[k])
    return list(out.values())


# ---------------------------------------------------------------- kalite kapısı
def _iz(h: dict) -> frozenset:
    return kk.kokler(h["hipotez"] + (" " + h["sinama"]["olcu"] if h.get("sinama") else ""))


def kalite(h: dict, bilinen_kok: list[frozenset], gorulen: list[frozenset]) -> list[str]:
    """Geçmeyen ölçütler (boş liste: geçti). Eksik hipotez sayıyı tamamlamak için zorlanmaz."""
    k, eksik = _iz(h), []
    if k in gorulen or any(kk._oran(k, b) >= kk.BENZER for b in bilinen_kok):
        eksik.append("özgünlük: aynı hipotez ya da soru hafızada var")
    if not h["kaynaklar"] or not all(re.match(r"10\.\d{4,9}/\S+$", s["doi"]) for s in h["kaynaklar"]):
        eksik.append("kaynak doğrulaması: hafızada bu bağı işleyen yayın yok")
    if not (h.get("olcum") and h.get("bagimsiz_degisken") and h.get("sonuc_degiskeni")):
        eksik.append("ölçülebilirlik: değişken eksik")
    if not h.get("veri"):
        eksik.append("veri erişilebilirliği: veri tanımı yok")
    if not h.get("yanlislama"):
        eksik.append("yanlışlama yöntemi yok")
    if not h.get("dogrulama"):
        eksik.append("bağımsız doğrulama planı yok")
    if not (h.get("sinir") and h.get("alternatif")):
        eksik.append("belirsizlik ve öteki açıklama yazılmamış")
    if h["tur"] != "celiski" and h.get("yon") not in (1, -1):
        eksik.append("beklenen yön yok")
    return eksik


def oncelik(h: dict) -> float:
    return round(3.0 * bool(h.get("sinama")) + 1.0 * (h["tur"] == "bolgesel_sorun") + min(2.0, 0.4 * len(h["kaynaklar"])) + 0.5 * any(s["tr"] for s in h["kaynaklar"])
                 + 0.2 * h.get("puan_konu", 0), 3)


def kur(veri: list[dict], konu: list[dict], hedef: int, bilinen=(), mevcut=()) -> tuple[list[dict], list[dict]]:
    """(geçen, bekleyen). Önce veriyle sınanabilenler, sonra konu hipotezleri türler arasında sırayla. mevcut: kurulmuş hipotezler;
    yenisi eklenmez, hedefe, paylara ve tekrar denetimine sayılır."""
    bk = [k for m in bilinen if len(k := kk.kokler(m)) >= 3]
    gecen, bekleyen, gorulen, kimlik, tur, nesne = [], [], [], set(), Counter(), Counter()

    for h in mevcut:
        gorulen.append(_iz(h))
        kimlik.add(h["kimlik"])
        if not h.get("sinama"):
            tur[h["tur"]] += 1
            nesne[h["nesne"]] += 1

    def dene(h, pay):
        if len(gecen) + len(mevcut) >= hedef or h["kimlik"] in kimlik or (pay and (tur[h["tur"]] >= TUR_EN_COK or nesne[h["nesne"]] >= NESNE_EN_COK)):
            return False
        kimlik.add(h["kimlik"])
        eksik = kalite(h, bk, gorulen)
        h.update(etiket=ETIKET, oncelik=oncelik(h), durum=BEKLIYOR if eksik else KUYRUK if h.get("sinama") else YAYIN_BEKLE, eksik=eksik)
        (bekleyen if eksik else gecen).append(h)
        if eksik:
            return False
        gorulen.append(_iz(h))
        if pay:
            tur[h["tur"]] += 1
            nesne[h["nesne"]] += 1
        return True

    for h in veri:
        dene(h, False)
    sira = defaultdict(list)
    for h in konu:
        sira[h["tur"]].append(h)
    while len(gecen) + len(mevcut) < hedef and any(sira.values()):
        for t in sorted(sira):
            while sira[t] and not dene(sira[t].pop(0), True):
                pass
    return gecen, bekleyen


def yayinla_sina(h: dict, tum_konu: dict) -> bool:
    """Hipotez kurulurken kullanılmamış yayınlarla sınar. Değiştiyse True. Çelişki hipotezi yön saymayla çözülmez, denemeye kalır."""
    z = h["izle"]
    t = tum_konu.get((z["nesne"], z["etken"], z["sonuc"]))
    eski = {s["doi"] for s in h["kaynaklar"]}
    y = [s for s in (t or {}).get("kaynaklar", []) if s["doi"] not in eski and s["yon"] and (s["tr"] or not z.get("tr"))]
    sonuc = {"yeni_yayin": len(y), "gereken": YENI_YAYIN, "ayni_yon": sum(s["yon"] == h["yon"] for s in y), "doi": [s["doi"] for s in y]}
    durum = YAYIN_BEKLE
    if h["yon"] and len(y) >= YENI_YAYIN:
        pay = sonuc["ayni_yon"] / len(y)
        durum = "yeni yayınlar destekliyor" if pay >= TUTARLI_PAY else CURUK if pay <= 1 - TUTARLI_PAY else YETERSIZ
    degisti = (h["durum"], h.get("sonuc")) != (durum, sonuc)
    h.update(durum=durum, sonuc=sonuc)
    return degisti


# ---------------------------------------------------------------- kalıcı durum
class Depo:
    """Kendi sqlite dosyası. Satır satır yazılır; yarıda kesilen çalışma kaldığı yerden sürer, aynı iş ikinci kez yazılmaz."""

    def __init__(self, yol):
        Path(yol).parent.mkdir(parents=True, exist_ok=True)
        self.c = sqlite3.connect(yol, timeout=60)
        self.c.execute("CREATE TABLE IF NOT EXISTS kesif_konu (kimlik TEXT PRIMARY KEY, durum TEXT, oncelik REAL, kuruldu TEXT, son_islem TEXT, veri TEXT)")
        self.c.execute("CREATE TABLE IF NOT EXISTS kesif_hipotez (kimlik TEXT PRIMARY KEY, durum TEXT, oncelik REAL, kuruldu TEXT, son_islem TEXT, veri TEXT)")
        self.c.execute("CREATE TABLE IF NOT EXISTS kesif_bilgi (ad TEXT PRIMARY KEY, deger TEXT)")

    def oku(self, t) -> dict:
        return {k: json.loads(v) for k, v in self.c.execute(f"SELECT kimlik, veri FROM {t} ORDER BY oncelik DESC, kimlik")}

    def yaz(self, t, kayitlar, simdi: str) -> int:
        n = 0
        with self.c:
            for v in kayitlar:
                metin = json.dumps(v, ensure_ascii=False, sort_keys=True)
                eski = self.c.execute(f"SELECT veri, kuruldu FROM {t} WHERE kimlik = ?", (v["kimlik"],)).fetchone()
                if eski and eski[0] == metin:
                    continue
                self.c.execute(f"INSERT OR REPLACE INTO {t} VALUES (?, ?, ?, ?, ?, ?)",
                               (v["kimlik"], v.get("durum", "açık"), v.get("oncelik", v.get("puan", 0)), eski[1] if eski else simdi, simdi, metin))
                n += 1
        return n

    def bilgi(self, ad, deger=None):
        if deger is not None:
            with self.c:
                self.c.execute("INSERT OR REPLACE INTO kesif_bilgi VALUES (?, ?)", (ad, str(deger)))
            return deger
        r = self.c.execute("SELECT deger FROM kesif_bilgi WHERE ad = ?", (ad,)).fetchone()
        return r[0] if r else None

    def kapat(self):
        self.c.close()


def rapor(konular: dict, hipotezler: dict, bekleyen: int, sayac: dict, a: dict) -> dict:
    d = Counter(h["durum"] for h in hipotezler.values() if h["durum"] != BEKLIYOR)
    g = {k: h for k, h in hipotezler.items() if h["durum"] != BEKLIYOR}
    return {"konu": len(konular), "konu_hedef": sum(x["hedef"] for x in a["alanlar"]), "hipotez": len(g), "hipotez_bekleyen": bekleyen,
            "alanlar": {x["ad"]: {"hedef": x["hedef"], "konu": sum(t["alan"] == x["id"] for t in konular.values())} for x in a["alanlar"]},
            "tekrar_elenen": {k: v for k, v in sayac.items() if not k.startswith("alan:")}, "veri_kaynagi_bulunan": sum(h["veri"] == "elde var" for h in g.values()),
            "test_edilebilir": sum(bool(h.get("sinama")) and h["durum"] != SINANAMAZ for h in g.values()), "yetersiz_kanit": d[YETERSIZ],
            "arastirmasi_tamamlanan": sum(d[x] for x in (DESTEK, DOGRU, CURUK, YETERSIZ, "yeni yayınlar destekliyor")), "tekrarlanan": d[DOGRU],
            "sonuctan_dogan": sum(bool(h.get("kusak")) for h in g.values()), "sonuctan_dogup_tekrarlanan": sum(bool(h.get("kusak")) and h["durum"] == DOGRU for h in g.values()),
            "durum": dict(d), "tur": dict(Counter(h["tur"] for h in g.values())), "etiket": ETIKET, "publish_enabled": False,
            "tekrarlananlar": [{"hipotez": h["hipotez"], **{k: h["sonuc"].get(k) for k in ("r", "p", "iller", "ayri_donem", "ikinci_kaynak")}} for h in g.values() if h["durum"] == DOGRU]}


def calistir(out, tuik_db, hazine_db, durum_yolu, bilinen=(), iklim_dizin=km.IKLIM, karistirma=KARISTIRMA, simdi=None, yay=None, defter=None) -> dict:
    """Aynı veriyle ikinci çalışma hiçbir satırı değiştirmez; biten her sınama öğrenme defterine eklenir. Kurulan konu ve hipotez silinmez; hedef dolana dek yenisi eklenir."""
    simdi = (simdi or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    a, k, depo = kk.ayar(), kurallar(), Depo(durum_yolu)
    try:
        yay = kk.yayin_oku(hazine_db) if yay is None else yay
        seri, ing = km.verim_oku(tuik_db)
        ilde = {u for u, _ in seri}
        ilde |= {n for n, v in a["nesneler"].items() if v[1] in ilde}
        tum = kk.adaylar(yay, a, int(simdi[:4]), ilde)
        konular, sayac = depo.oku("kesif_konu"), json.loads(depo.bilgi("sayac") or "{}")
        if len(konular) < sum(x["hedef"] for x in a["alanlar"]):
            kanit = {t["kimlik"]: t["_kanit"] for t in tum}
            yeni, s = kk.sec(tum, a, bilinen, [t | {"_kanit": kanit.get(t["kimlik"], set())} for t in konular.values()])
            if not konular:
                sayac = s
                depo.bilgi("sayac", json.dumps(s))
            depo.yaz("kesif_konu", yeni, simdi)
            konular = depo.oku("kesif_konu")
        hepsi = depo.oku("kesif_hipotez")
        gecen = [h for h in hepsi.values() if h["durum"] != BEKLIYOR and not h.get("kusak")]  # hedef, kuralla kurulanlar içindir
        if len(gecen) < k["hedef"]:
            g, b = kur(veri_hipotezleri(k, yay, ing), konu_hipotezleri(list(konular.values()), tum, k, a), k["hedef"], bilinen, gecen)
            depo.yaz("kesif_hipotez", [*g, *b], simdi)
            hepsi = depo.oku("kesif_hipotez")
        iklim, iklim2 = iklim_oku(iklim_dizin)
        ozet = hashlib.sha256((km.veri_ozeti(seri, {x: v for x, v in iklim.items() if x[0] in km.OLCU}) + Path(KURAL).read_text(encoding="utf-8")).encode()).hexdigest()[:16]
        veri_yeni = depo.bilgi("veri_ozeti") != ozet
        for kusak in range(KUSAK_EN_COK + 1):  # her kuşak ayrı ailedir: yeni hipotez eklenince eski hüküm değişmez
            if kusak:
                yeni = turet(hepsi, kusak)
                depo.yaz("kesif_hipotez", yeni, simdi)
                hepsi |= {h["kimlik"]: h for h in yeni}
            aile = [h for h in hepsi.values() if h.get("sinama") and h["durum"] != BEKLIYOR and h.get("kusak", 0) == kusak]
            if aile and (veri_yeni or any(h["durum"] == KUYRUK for h in aile)):
                sina(aile, seri, iklim, iklim2, karistirma, P_ESIK / 2 ** max(0, kusak - 1))
                depo.yaz("kesif_hipotez", aile, simdi)
        depo.bilgi("veri_ozeti", ozet)
        ara = {(t["nesne"], t["etken"], t["sonuc"]): t for t in tum}
        depo.yaz("kesif_hipotez", [h for h in hepsi.values() if h.get("izle") and h["durum"] != BEKLIYOR and yayinla_sina(h, ara)], simdi)
        from app import art_arda_yil, yarinin_yeri  # bu modülün iklim okuyucusunu kullanır; döngüsel içe aktarma olmasın
        art_arda = art_arda_yil.sina(seri, iklim)
        yarin = yarinin_yeri.sina(yarinin_yeri.alan_oku(tuik_db), iklim) if tuik_db else []
        r = rapor(konular, hepsi, sum(h["durum"] == BEKLIYOR for h in hepsi.values()), sayac, a)
        for ad, liste in (("art_arda_yil", art_arda), ("yarinin_yeri", yarin)):
            r[ad] = {"sinanan": len(liste), "durum": dict(Counter(h["durum"] for h in liste)), "tutan": [h["hipotez"] for h in liste if h["durum"] == DOGRU]}
        if defter:
            from app import ogrenme_defteri as od  # defter bu modülün hükümlerini okur; döngüsel içe aktarma olmasın
            r["defter"] = od.ekle(defter, od.kesif_kayitlari([*hepsi.values(), *art_arda, *yarin]), date.fromisoformat(simdi[:10]))
    finally:
        depo.kapat()
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "hipotez-kesfi.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--tuik", required=True)
    p.add_argument("--hazine", required=True)
    p.add_argument("--durum", required=True)
    p.add_argument("--defter", help="öğrenme defteri (app/ogrenme_defteri.py)")
    n = p.parse_args(argv)
    from app import soru_talimati
    r = calistir(n.out, n.tuik, n.hazine, n.durum, bilinen=[q.get("soru") or "" for q in soru_talimati.tum_sorular()], defter=n.defter)
    print(json.dumps({k: r[k] for k in ("konu", "hipotez", "durum", "tekrarlanan")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
