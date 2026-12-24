"""Editör hafızası: paneldeki onay, düzeltme ve ret kararlarından öğrenir; aynı uyarı sonraki yazılarda yeniden gerekmesin.

23 Aralık 2026 ölçümü: panelde 69 karar vardı (20 onay, 41 düzeltme, 8 ret). Düzeltme gerekçesi yalnız o yazıyı yeniden yazdırıyordu
(app/duzeltme_istegi.py); sonraki yazının yazarı onu hiç görmüyordu. Akış:

  1 oku     : panel, kararları ve editörün elle değiştirdiği cümleleri sunucunun kendi döngüsüne verir (app/api.py `/editor-kararlari`;
              tünelden gelen istek 404 alır).
  2 ayır    : gerekçe maddelerine bölünür, her madde sözcüklerinden türünü alır (akış, dil, sayı, kaynak, tekrar, karşılaştırma, Türkiye'ye uyma, konu).
              Kural tabanlıdır, yapay zekâ kullanmaz.
  3 yazara  : her yeni yazıda en sık yinelenen uyarı türleri, editörün kendi sözüyle ve kaç kez söylediğiyle yazarın önüne konur. Aynı ürünü
              anlatan yazıya söylenmiş söz ve en yeni söz önce gelir.
  4 seçim   : son kararı ret olan konu yeniden yazılmaz. Konusu yüzünden reddedilmiş yazıya çok benzeyen konu elenmez, sıranın sonuna iner.
  5 ölçü    : hafta hafta onay, düzeltme ve ret sayısı. Öğrenme işe yarıyorsa düzeltme payı düşer.

Gerekçe ve cümle metni bilgi hazinesine, rapora ve GitHub'a yazılmaz; raporda yalnız sayı vardır. Panel kapalıysa yazı uyarısız yazılır.
Karar editörde kalır: bu modül onaylamaz, reddetmez, yayımlamaz.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
import json
import re
import urllib.request

from app.yazi_suzgeci import _kucuk, konu_urunleri

V2_KATMAN = "Yapay zekâ analiz katmanı"
ADRES = "http://127.0.0.1:8790/editor-kararlari"
EN_COK_BOY = 3_000_000
EN_COK_TUR, EN_COK_SOZ, SOZ_BOYU, EN_AZ_SOZ, EN_COK_ORNEK = 8, 2, 240, 12, 3
HAFTA = 8
KONU, UYUM = "konu", "uyum"
# Tür → (yazara giden ad, sözcükler). Bir madde birden çok türe girebilir; hiçbirine girmeyen "diger" olur, kaybolmaz.
TURLER = {
    "akis": ("cümleler arasında kopukluk, kaybolan halka", r"kopu[kğ]|akıcı|akış|akmıyor|geçiş|halka|bağlan(?:mı|tı)|silin(?:miş|di)|yarım|havada kal|birden(?:bire)? |sıralama|hikaye|hikâye|anlatı(?:m|sı)|neden[- ]sonuç|giriş (?:çok|uzun|kısa|zayıf|yok)"),
    "dil": ("anlaşılmayan ya da ağır dil", r"anlaşıl|terim|kısaltma|sade|ağır dil|ingilizce|yabancı (?:söz|kelime)|rapor dili|akademik|anahtar kelime|başlı[kğ]|türkçe(?!si yok)|çeviri|cümle (?:bozuk|düşük)|yazım|imla|noktalama|materyal|reklam"),
    "sayi": ("sayı, birim ya da yer yanlış veya eksik", r"\d|sayı|rakam|yüzde|birim|oran|hesap|(?:il|ülke|yer|bölge)(?:nin|si|sini|yi|ini|leri|de|da)? (?:yaz|yapıl|belirt|yanlış|eksik)|doz(?!er)|miktar|ölçü"),
    "kaynak": ("kaynağa dayanmayan ya da yanlış bilgi", r"kayna[kğ]|kanıt|dayana[kğ]|uydur|yanlış|hatalı|doğru değil|doğrula|abart|kesin(?:miş|lik)? "),
    "tekrar": ("aynı düşüncenin tekrarı", r"tekrar|yinele|aynı (?:şey|cümle|konu|bilgi|yazı)|daha önce yaz|aynen|öncekini"),
    "kiyas": ("ülkeleri ya da illeri karşılaştırma", r"karşılaştır|kıyas"),
    UYUM: ("Türkiye'de uygulanacak karşılığı olmayan anlatım", r"türkiye|çukurova|bizde|bizim (?:çiftçi|iklim|şart|koşul)|uygulan(?:a|ı)|yetişm|ruhsat|yasak|çiftçi (?:ne|bunu|için)"),
    KONU: ("işe yaramayan konu seçimi", r"konu(?:su|yu|dan)? (?:uygun|ilgisiz|önemsiz|gereksiz|dışı|zayıf|yanlış)|ilgi(?:siz|lendirm|mizi)|gereksiz|gerek yok|istemiyor|işe yaramaz|önemsiz|yayımlan?maz|haber değeri"),
}
DIGER = "diger"
_DESEN = {t: re.compile(rf"(?<!\w)(?:{d})") for t, (_, d) in TURLER.items()}
_MADDE = re.compile(r"\s*(?:\n+|;\s+|(?<=[.!?])\s+|(?:^|(?<=\s))(?:[-•*–]|\d{1,2}[.)])\s+)\s*")
_GENEL = frozenset("tarım tarla çiftçi verim üretim ürün yöntem yeni daha için olan toprak bitki türkiye araştırma nasıl neden".split())


def kararlar(adres: str = ADRES) -> dict:
    """Panelin verdiği kararlar ve elle düzeltmeler. Panel kapalıysa ya da eski sürümse boş."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(adres, timeout=10) as r:
            v = json.loads(r.read(EN_COK_BOY))
        return {"kararlar": [{a: str(x.get(a) or "") for a in ("konu", "baslik", "karar", "gerekce", "gun")} for x in v["kararlar"]],
                "ornekler": [{a: str(x[a]) for a in ("once", "sonra")} for x in v["ornekler"]]}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}


def maddeler(gerekce: str) -> list[str]:
    """Gerekçedeki ayrı istekler: satır, madde imi, noktalı virgül ve cümle sonu böler. "Olmamış" gibi yol göstermeyen kısa söz sayılmaz."""
    return [m for x in _MADDE.split(str(gerekce or "")) if len(m := " ".join(x.split()).strip(" -•*–")) >= EN_AZ_SOZ]


def turleri(madde: str) -> list[str]:
    metin = _kucuk(madde)
    return [t for t, d in _DESEN.items() if d.search(metin)] or [DIGER]


def _sozcukler(metin: str) -> set[str]:
    """Konu sözcüklerinin kökü (ilk beş harf); her yazıda geçen genel sözcükler sayılmaz."""
    return {s[:5] for s in re.findall(r"[^\W\d_]{4,}", _kucuk(metin)) if not any(s.startswith(g) for g in _GENEL)}


def yazara(veri: dict | None, konu: str = "") -> dict:
    """Yazara giden alanlar (app/makale.py). Söylenmiş bir uyarı yoksa boş: yazarın gördüğü metin değişmez."""
    urun, gruplar, kac = konu_urunleri(konu) if konu else set(), defaultdict(list), Counter()
    for sira, k in enumerate((veri or {}).get("kararlar") or []):  # eskiden yeniye
        if k["karar"] not in ("duzeltme", "ret"):
            continue
        ayni_urun = bool(urun & konu_urunleri(k["baslik"]))
        for m in maddeler(k["gerekce"]):
            turler = [t for t in turleri(m) if t != KONU]  # konu seçimi yazarın işi değildir (reddedilen, benzer_ret)
            for i, t in enumerate(turler):
                kac[t] += 1
                if i == 0:  # aynı söz yazara bir kez gider
                    gruplar[t].append((ayni_urun, sira, m[:SOZ_BOYU]))
    out = []
    for t, n in sorted(kac.items(), key=lambda x: (x[0] == DIGER, -x[1], x[0])):
        sozler = list(dict.fromkeys(m for *_, m in sorted(gruplar[t], reverse=True)))[:EN_COK_SOZ * (1 + (t == DIGER))]  # türü bilinmeyen uyarının tek anlatanı sözün kendisidir
        out.append({"hata": TURLER[t][0] if t in TURLER else "öteki istekler", "kac_kez": n, **({"editorun_sozu": sozler} if sozler else {})})
    ornek = [{a: x[a][:SOZ_BOYU * 2] for a in ("once", "sonra")} for x in ((veri or {}).get("ornekler") or [])[-EN_COK_ORNEK:]]
    return {**({"editor_kurallari": out[:EN_COK_TUR]} if out else {}), **({"editor_ornekleri": ornek} if ornek else {})}


def _son(veri: dict | None) -> dict[str, dict]:
    """Konu → son karar."""
    return {k["konu"]: k for k in (veri or {}).get("kararlar") or [] if k["konu"]}


def reddedilen(veri: dict | None) -> set[str]:
    """Son kararı ret olan konular ("yazi|...", "cozum|..."): yeniden yazılmaz. Editör sonradan düzeltme isterse ya da onaylarsa çıkar."""
    return {a for a, k in _son(veri).items() if k["karar"] == "ret"}


def konu_retleri(veri: dict | None) -> list[tuple[set, set]]:
    """Konusu yüzünden reddedilen yazıların ürünleri ve konu sözcükleri. Üslubu ya da kaynağı yüzünden reddedilen konuyu geriye düşürmez."""
    return [(konu_urunleri(k["baslik"]), _sozcukler(k["baslik"])) for k in (veri or {}).get("kararlar") or []
            if k["karar"] == "ret" and k["baslik"] and {KONU, UYUM} & {t for m in maddeler(k["gerekce"]) for t in turleri(m)}]


def benzer_ret(metin: str, retler: list[tuple[set, set]]) -> bool:
    """Konu, konusu yüzünden reddedilmiş bir yazıya çok benziyor mu? Üç ortak konu sözcüğü; ikisi de ürün anıyorsa ürün de ortak olmalı."""
    if not retler:
        return False
    urun, soz = konu_urunleri(metin), _sozcukler(metin)
    return any(len(soz & s) >= 3 and (not (urun and u) or bool(urun & u)) for u, s in retler)


def ozet(veri: dict | None) -> dict:
    """Rapora giden sayılar; metin, konu adı ve kullanıcı adı yoktur."""
    if not veri:
        return {"okundu": False}
    liste = veri["kararlar"]
    hafta = defaultdict(Counter)
    for k in liste:
        try:
            y, h, _ = date.fromisoformat(k["gun"][:10]).isocalendar()
        except ValueError:
            continue
        hafta[f"{y}-{h:02}"][k["karar"]] += 1
    say = lambda c: {a: c[a] for a in ("onay", "duzeltme", "ret")}
    return {"okundu": True, "kararlar": say(Counter(k["karar"] for k in liste)), "elle_duzeltilen_cumle": len(veri["ornekler"]),
            "uyarilar": dict(Counter(t for k in liste if k["karar"] != "onay" for m in maddeler(k["gerekce"]) for t in turleri(m)).most_common()),
            "haftalar": {h: say(hafta[h]) for h in sorted(hafta)[-HAFTA:]}}
