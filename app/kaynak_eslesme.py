"""Kaynak eşleşmesi: cümledeki sonuç, anılan kaynakta gerçekten o üründe ve o uygulamada mı ölçülmüş (kod denetler).

23 Aralık 2026'da siteye giden dokuz taslak yayın özetleriyle elle karşılaştırıldı. Sayıların hepsi kaynakta vardı, yani sayı denetimi
geçiyordu; ama kimi sayı başka bir ürünün ya da öteki uygulamanın sonucuydu: kışlık buğdayda ölçülen buharlaşma mısır yazısında ürün adı
verilmeden, tam sulamanın su miktarı "kısıntılı sulama" diye yazılmıştı. Bu modül o iki hatayı sayının geçtiği kaynak cümlesinden bulur.
Üçüncüsü yerdir: bir pamuk denemesine, yayının özetinde geçmeyen "Çanakkale'de" yazılmıştı; Çanakkale yazarın üniversitesiydi.

Yalnız sayı taşıyan cümleye bakar ve emin olduğunda konuşur: sayı kaynakta birden çok yerde geçiyorsa hepsi aynı şeyi söylemelidir. Etkinin
yönü, "fark bulunmadı" sonucunun etki gibi yazılması ve aşırı genelleme dil işidir; onları bağımsız denetçi arar (yazi_kurallari.ESLESME_DENETIMI).
"""
from __future__ import annotations

from functools import lru_cache
import re

from app.comparison.draft import sentences
from app.cozum_kesfi import _kucuk
from app.uygulanabilirlik import urun_adlari, urunler
from app.yenilik_takibi import kaynaksiz_sayilar

V2_KATMAN = "Yapay zekâ analiz katmanı"
# Birbirinin karşıtı uygulamalar: (ad, Türkçe deseni, İngilizce deseni).
_ciftler = (
    (("tam sulama", r"tam sulama", r"full(?:y)?[- ]irrigat\w+"),
     ("kısıntılı sulama", r"(?:kısıntılı|kısıtlı|eksik) sulama", r"(?:deficit|limited)[- ]irrigat\w+")),
    (("salma sulama", r"(?:salma|karık|yüzey) sulama", r"(?:flood|furrow|border|surface)[- ]irrigat\w+"),
     ("damla sulama", r"damla sulama", r"drip(?:[- ](?:irrigat\w+|fertigat\w+))?")),
    (("toprak işlemesiz ekim", r"(?:toprak )?işlemesiz (?:tarım|ekim)|sıfır toprak işleme|doğrudan ekim", r"(?:no|zero)[- ]till(?:age)?|direct (?:seeding|drilling)"),
     ("geleneksel toprak işleme", r"geleneksel (?:toprak )?işleme|pullukla", r"(?:conventional|intensive|deep) till(?:age)?|plough\w*|plow\w*")),
    (("yağmurla beslenen tarım", r"yağmurla beslenen|kuru tarım", r"rain[- ]?fed|dry[- ]?land"), ("sulu tarım", r"sulu tarım", r"irrigated")),
    (("kışlık ürün", r"kışlık", r"winter (?:wheat|barley|rapeseed|oilseed)"), ("yazlık ürün", r"yazlık", r"spring (?:wheat|barley|rapeseed|oilseed)")),
)
KARSIT = tuple(tuple((ad, re.compile(rf"(?<!\w)(?:{tr})"), re.compile(rf"(?<!\w)(?:{en})(?!\w)")) for ad, tr, en in cift) for cift in _ciftler)
# Kıyasın tabanı ("tam sulamaya göre", "compared with full irrigation") sonucun sahibi değildir.
TABAN_TR = re.compile(r"\w*(?: \w+)? (?:göre|kıyasla|oranla|nazaran|yerine)(?!\w)")
TABAN_EN = re.compile(r"(?:compared (?:to|with)|relative to|than|versus|vs\.?|over)(?: \w+){0,2} $")
# "full irrigation (FWR)": yayın sonra yalnız kısaltmayı yazar.
TANIM = re.compile(r"([A-Za-z][a-z-]+(?: [A-Za-z][a-z-]+){0,3}) \(([A-Z][A-Za-z]{1,6})\)")
ESANLAMLI = {"mantar"}  # yazılarda çoğu zaman hastalık etmenidir, ürün değil
ILLER = ("Adana Adıyaman Afyonkarahisar Ağrı Aksaray Amasya Ankara Antalya Ardahan Artvin Aydın Balıkesir Bartın Batman Bayburt Bilecik Bingöl Bitlis "
         "Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Düzce Edirne Elazığ Erzincan Erzurum Eskişehir Gaziantep Giresun Gümüşhane Hakkari "
         "Hatay Iğdır Isparta İstanbul İzmir Kahramanmaraş Karabük Karaman Kars Kastamonu Kayseri Kilis Kırıkkale Kırklareli Kırşehir Kocaeli Konya "
         "Kütahya Malatya Manisa Mardin Mersin Muğla Muş Nevşehir Niğde Ordu Osmaniye Rize Sakarya Samsun Siirt Sinop Sivas Şanlıurfa Şırnak Tekirdağ "
         "Tokat Trabzon Tunceli Uşak Van Yalova Yozgat Zonguldak").split()
IL = re.compile(rf"(?<!\w)({'|'.join(ILLER)})['’](?=[a-zçğıöşü])")  # kesme işareti şart: "ordu", "van" gibi sözcükler il sayılmaz
OLASILIK = re.compile(r"\w[ae]bil(?:ir|ecek)|\bbeklen|\buygulanırsa\b|\buygulansa\b")  # "Konya'da ... beklenir" deneme yeri değildir
_HARF = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
_EK = r"(?:l[ae]r)?(?:[ıiuü]|[sy][ıiuü]|y?[ae]|n?[ıiuü]n|n?[dt][ae](?:n|ki)?|y?l[ae])?"


@lru_cache(maxsize=1)
def _turkce_adlar() -> tuple:
    """(ürün, ek almış adını da tanıyan desen). Uzun ad önce gelir: "yer fıstığı" önce, "çay" sonra."""
    kok = lambda ad: re.escape(ad[:-1]) + "[kğ]" if ad.endswith("k") else re.escape(ad)
    return tuple((tr, re.compile(rf"(?<!\w){kok(_kucuk(tr))}{_EK}(?![\w'’])")) for tr in sorted(set(urun_adlari()) - ESANLAMLI, key=len, reverse=True))


def cumledeki_urunler(metin: str) -> list[str]:
    """Türkçe metindeki ürünler, ek almış hâlleriyle ("mısırda", "kabağın"). "Mısır'da" ülkedir, ürün sayılmaz."""
    m, out = _kucuk(metin), []
    for tr, desen in _turkce_adlar():
        yeni = desen.sub(" ", m)
        if yeni != m:
            out.append(tr)
            m = yeni
    return out


def _acik(metin: str) -> str:
    """Yayının tanımladığı kısaltmaları açar: "FWR" → "full irrigation"."""
    tanim = {k: re.split(r"\b(?:and|or|of|under|with|the|as) ", a)[-1] for a, k in TANIM.findall(metin)}
    metin = TANIM.sub(lambda x: x[1], metin)
    return re.sub(r"(?<![\w-])[A-Z][A-Za-z]{1,6}(?![\w-])", lambda x: tanim.get(x[0], x[0]), metin) if tanim else metin


def _gecen(sayilar: list[str], metin: str) -> list[str]:
    """Kaynağın, bu sayıların en çoğunu taşıyan cümleleri."""
    adet = [(len(sayilar) - len(kaynaksiz_sayilar(sayilar, c)), c) for c in sentences(metin)]
    en_cok = max((n for n, _ in adet), default=0)
    return [c for n, c in adet if n == en_cok] if en_cok else []


def kusur(cumle: str, kaynaklar: list[dict], konu: str = "", onceki: str = "") -> str:
    """Cümledeki sayı başka ürünün ya da karşıt uygulamanın sonucuysa yazara ve editöre okunur açıklama, değilse boş metin.
    kaynaklar: cümlenin (yoksa bölümün) andığı araştırmalar. konu: yazının başlığı. onceki: ürünü bir önceki cümle söylemiş olabilir."""
    sayilar = kaynaksiz_sayilar(cumle, "")
    if not sayilar:
        return ""
    # Cümlenin bütün sayılarını taşıyan araştırma varsa sonuç onundur; yoksa hüküm verilmez (sayılar birkaç yayından derlenmiş olabilir).
    olcum = [(str(k.get("baslik") or ""), _acik(str(k.get("metin") or ""))) for k in kaynaklar]
    olcum = [(b, m, _gecen(sayilar, m)) for b, m in olcum if not kaynaksiz_sayilar(sayilar, f"{b} {m}")]
    olcum = [x for x in olcum if x[2]]
    return (_urun(cumle, olcum, konu, onceki) or _uygulama(cumle, [c for *_, g in olcum for c in g]) or _yer(cumle, olcum)) if olcum else ""


def _urun(cumle: str, olcum: list, konu: str, onceki: str) -> str:
    """Ölçülen ürün sayının geçtiği cümleden, orada yoksa yayının başlığından, orada da yoksa özetin bütününden okunur."""
    olculen = [urunler(" ".join(g)) or urunler(b) or urunler(m) for b, m, g in olcum]
    anilan = cumledeki_urunler(cumle)
    beklenen = anilan or [*cumledeki_urunler(onceki), *cumledeki_urunler(konu)]
    if not beklenen or not all(olculen) or any(_ayni(a, b) for a in beklenen for u in olculen for b in u):
        return ""
    ad = ", ".join(list(dict.fromkeys(b for u in olculen for b in u))[:3])
    return f"sayı kaynakta {ad} için ölçülmüş, cümle " + (f"{', '.join(anilan[:3])} diyor" if anilan else "bunu söylemiyor")


def _yer(cumle: str, olcum: list) -> str:
    """Sonucun ölçüldüğü yer diye yazılan il, sayıyı veren yayınların başlığında ya da özetinde geçmiyorsa."""
    if OLASILIK.search(cumle):
        return ""
    metin = " ".join(f"{b} {m}" for b, m, _ in olcum).translate(_HARF).lower()
    yok = [il for il in dict.fromkeys(IL.findall(cumle)) if not re.search(rf"(?<!\w){il.translate(_HARF).lower()}", metin)]
    return f"cümle sonucu {', '.join(yok)} iline bağlıyor, yayının özetinde bu yer geçmiyor" if yok else ""


def _ayni(a: str, b: str) -> bool:
    """"makarnalık buğday" ile "buğday" aynı ürün sayılır."""
    return a == b or a in b.split() or b in a.split() or "narenciye" in (a, b)


def _uygulama(cumle: str, gecen: list[str]) -> str:
    yazi, olcum = _kucuk(cumle), [" ".join(c.lower().split()) for c in gecen]
    for cift in KARSIT:
        yazan = [any(not TABAN_TR.match(yazi, x.end()) for x in tr.finditer(yazi)) for _, tr, _ in cift]
        if sum(yazan) != 1:
            continue
        yazilan, diger = cift[yazan.index(True)], cift[1 - yazan.index(True)]
        # Kaynak cümlesi yazıdaki uygulamayı hiç anmıyor, sonucu ötekine veriyorsa.
        if all(not yazilan[2].search(c) and any(not TABAN_EN.search(c[:x.start()]) for x in diger[2].finditer(c)) for c in olcum):
            return f"sayı kaynakta {diger[0]} için verilmiş, cümle {yazilan[0]} diyor"
    return ""
