"""Yazı kuralları: editörün 44 yazılık incelemesinde yinelenen kusurlar, kod denetimi olarak.

23 Aralık 2026 değerlendirmesi (9 yazı onaya hazır, 31 düzeltilmeli, 4 yeniden yazılmalı): 42 yazıda denetim cümle silmiş, bir
bölümünde "üçüncü halka" kaybolmuş ya da "Yani", "Projede" diye başlayan cümle ortada kalmıştı. İlaç ve kimyasal uyarısız öneriliyor,
Türkiye'de yetişmeyen bitki çiftçiye salık veriliyor, çeviri kalıntısı ve açılmamış kısaltma okura gidiyordu.

Üç iş yapar: `kopukluk` (silinen cümlenin izi), `kusurlar` (yazarın düzelteceği kusurlar) ve `editor_notlari` (panelde editörün
bakacağı yerler). Modül cümle yazmaz; yalnız tek karşılığı olan çeviri sözcüklerini değiştirir (`cevir`). Kullanan: app/makale.py.
"""
from __future__ import annotations

import html
import re

from app import yazi_suzgeci
from app.comparison.draft import sentences
from app.cozum_kesfi import _kucuk

V2_KATMAN = "Yapay zekâ analiz katmanı"

SIRA = ("birinci", "ikinci", "üçüncü", "dördüncü", "beşinci", "altıncı", "yedinci")
_AD = r"(?:halka|çözüm|neden|adım|önlem|yol|sorun|aya[kğ])"
SIRALI = re.compile(rf"(?<!\w)({'|'.join(SIRA)})\s+({_AD[3:-1]})")
DUYURU = re.compile(rf"(?:zincirin\s+)?(?:ilk|son|{'|'.join(SIRA)})\s+{_AD}")
YENI_MADDE = re.compile(rf"(?:{DUYURU.pattern}|son olarak|bir (?:diğer|başka) {_AD})")
BOS_DUYURU = 90  # bundan kısa "Dördüncü çözüm destek sulamadır." cümlesi, ardından açıklama gelmiyorsa boştur
# "Birinci" söylenmeden "ikinci" anılırsa baştaki madde silinmiştir. "Yol, sorun, adım" sayılmadan da ikinciye geçilebilir.
BASTAN_SAYILAN = ("halka", "çözüm", "neden", "önlem", "ayak")
# Öneriler bölümü bunlardan biriyle açılıyorsa girişi silinmiştir.
ONERI_ONCULSUZ = re.compile(r"(?:oysa|yani|ardından|ayrıca|üstelik|sonra(?:sında)?|daha sonra|bunun yanında|ikinci|üçüncü|bu (?:deneme|parsel|ürün|yem|karışım|uygulama)\w*)(?!\w)")
ONCULSUZ = re.compile(r"(?:oysa|yani|ardından|ayrıca|üstelik|bu durum|bu nedenle|bu yüzden|sonuçlar)(?!\w)")
PARAGRAF_ONCULSUZ = re.compile(r"(?:yani|ardından|ayrıca|sonuçlar)(?!\w)")

# Çözümleme notundaki alan adları yazıya etiket olarak geçmez: "Amaç: ... Adımlar: ... Ölçülecek göstergeler: ..."
KALIP = re.compile(r"(?<!\w)(?:örnek proje|amaç|adımlar|uygulayıcılar|sorumlular|ölçülecek(?:ler| göstergeler)?|göstergeler)\s*:|"
                   r"(?<!\w)bu yazı(?:da|mızda)(?!\w)|(?<!\w)bu yazı(?:nın)?(?!\w)[^.]*(?:anlat|ele al|incele|açıkla)|(?<!\w)yeni fikir olarak|"
                   r"(?<!\w)örnek (?:bir )?proje(?:nin|de|ye|yle)? kapsam\w+|(?<!\w)örnek proje(?:nin|de|ye|yle)?(?!\w)|(?<!\w)(?:bu|pilot) proje(?:nin)? kapsam\w+")  # "Örnek proje kapsamında ...": rapor dili (23 Aralık 2026, üç taslak)
# Tek karşılığı olan çeviri sözcükleri doğrudan değişir; bağlama göre değişenleri yazar düzeltir (CEVIRI).
SOZLUK = tuple((re.compile(d, re.I), y) for d, y in (
    (r"çekirdek pamuk", "kütlü pamuk"), (r"(?<!\w)lysin(?=[ei]?\w*)", "lizin"), (r"(?<!\w)supermarket", "süpermarket"),
    (r"tolerans edilebilir", "kabul edilebilir"), (r"(?<![\d.,%])(\d+(?:,\d+)?)%(?!\d)", r"%\1")))
CEVIRI = re.compile(r"(?<!\w)\d+ kalemde(?!\w)|belirsiz getirim|\w*\d[\d.,]* tedavisi|kırılma (?:ve \w+ )?(?:olgunluk )?(?:aşama|dönem)|"
                    r"(?<!\w)(?:meal|expellers?|rapeseed|bean|seed|treatment|mulch)(?!\w)|uzun kısa süreli bellek")
KISA_AD = re.compile(r"(?<!\w)[A-ZÇĞİÖŞÜ]{2,}[a-zçğıöşü](?!\w)|\([ZE]\)-\d-\w+|(?<!\w)AFB1(?!\w)")
TUR_ADI = re.compile(r"(?<!\w)[A-Z]\. ([a-z]{5,})(?!\w)")

# Çiftçiye önerilince ruhsat ya da güvenlik uyarısı isteyen maddeler.
MADDE = re.compile(r"\w*(?:strobin|konazol|conazole|kloprid|cloprid|permetrin|permethrin|deltametrin|sihalotrin|klorpirifos|abamektin|emamektin|tiamet?oksam)\w*|neonikotinoid\w*|orto-?fenil\s?fenol\w*|"
                   r"sodyum hidroksit\w*|(?<!\w)kostik\w*|(?<!\w)üre(?:yle| ile) (?:işle|muamele)\w*|krom propiyonat\w*|organik krom\w*|odun sirkesi\w*|"
                   r"atoksijenik\w*|spinosad\w*|spinetoram\w*|(?:trichoderma|serratia|bacillus|pseudomonas|beauveria|metarhizium)\w*|aflasafe\w*|formaldehit\w*|metil bromür\w*|kükürt dioksit\w*")
# Bunlardan biri geçen yazının sonuna ruhsat uyarısı eklenir (makale.ruhsat_uyarisi).
RUHSATLI = re.compile(MADDE.pattern + r"|(?<!\w)(?:yem katkı|probiyotik|biyolojik (?:preparat|ilaç|mücadele ürün)|biyokontrol ürün|zehirli yem|ilaçlı yem|insektisit|fungisit|herbisit|nematisit)\w*")
RUHSAT_TEYIDI = re.compile(r"ruhsat\w*(?:\s+\w+){0,5}\s+(?:kontrol ed|sorgula|doğrula|bak(?:ıl|ma))")
GUVENLIK = re.compile(r"ruhsat|etiket|veteriner|ziraat mühendis|bitki koruma|teknik eleman|uzman|zehirlen|eldiven|koruyucu (?:giysi|gözlük|maske|önlem|donanım)")
DOZ = re.compile(r"\d[\d.,]*\s*(?:mg|miligram|gr?|gram|ml|mililitre|cc|litre|ppm)(?!\w)")
# Türkiye'de tarımı yapılmayan bitkiler: dünyadaki sonuç anlatılır ama Türkiye bölümünde çiftçiye önerilmez.
TROPIK = re.compile(r"(?<!\w)(?:gliricidia|kahve (?:posa|kabu|çekirde|yetiş|bahçe)\w*|kakao\w*|şeker kamışı\w*|manyok\w*|hurma yağı\w*|palm(?:iye)? (?:çekirde|yağ|küspe)\w*|hindistan cevizi\w*)")
YERLI = ("turkiye", "uygulama")
BASLIK_ORANI = re.compile(r"(?<!\w)(?:yarı(?:sı|dan)|üçte|dörtte|beşte|çeyre[kğ]|[iı]ki kat|üç kat|[iı]ki misli)")
ON_BASKI = re.compile(r"researchsquare|/10\.(?:21203|1101|2139|20944|5281|48550|31219|31220)/|biorxiv|arxiv|ssrn|preprints\.org|zenodo", re.I)
ON_BASKI_NOTU = "ön baskı, hakem denetiminden geçmemiş"

# Son turda yazıyı düşürmeyen kusurlar: editöre not olur (app/makale.py USLUP).
KISA_TUR, UYARI, BASLIK_IDDIASI = "Kısaltılmış tür adı", "İlaç ya da kimyasal uyarısız", "Başlıktaki iddia"

YONERGE = (
    "EDİTÖRÜN SIK GÖRDÜĞÜ KUSURLAR\n"
    "- Bilgi üretmezsin; verilen kaynaklardan kanıtıyla seçip anlatırsın. Yazıda en az bir ölçülmüş sonuç sayısıyla geçer.\n"
    "- Türkiye'de bulunmayan zararlıyı, hastalığı ve bitkiyi (Bactrocera minax, moringa, manyok) Türkiye'nin sorunu ya da çaresi gibi anlatma.\n"
    "- Ruhsatını bilmediğin ilaç, yem ve biyolojik ürün için \"kooperatiften alıp uygulayın\" deme.\n"
    "- Her miktarın neye göre olduğunu söyle: dekara, ağaca, hayvan başına, yemin tonuna. \"685 adet ip\" gibi ölçüsüz sayı yazma. Ondalığı virgülle yaz: 56,9. Pamukta kozalak değil koza denir.\n"
    "- \"Rastgele orman, gradyan artırma, F1-skoru, YOLOv3, yüzde 10 önem düzeyinde\" gibi sözleri yazma; yöntemin çiftçiye ne haber verdiğini söyle. Çiftçiden model kurmasını, görüntü etiketlemesini, ortak telefon almasını isteme; "
    "hazır uyarı ya da izleme yazılımını nasıl kullanacağını anlat.\n"
    "- Yazı kendisiyle çelişmesin: başlıkta düşen maliyet gövdede artmaz, artan davranış aynı koşulda azalmaz. Koşul değişiyorsa koşulu söyle.\n"
    "- Yurt dışında ölçülen sonucu ülkesiyle ver: \"Etiyopya'da gelir arttı\". Kaynak eskiyse yılını söyle; eski sayıyı \"bugün, son yıllarda\" diye verme. Yabancı para ülkesi ve yılıyla geçer.\n"
    "- Kaynaktaki hayvan ya da ürün yazının konusundan başkaysa adını açıkça söyle ya da kullanma: oğlakta ölçüleni koyunda, elmada ölçüleni narenciyede, sanayilik üründe ölçüleni sofralıkta ölçülmüş gibi yazma.\n"
    "- Türkiye'de tarımı yapılmayan bitkiyi (kahve, şeker kamışı, Gliricidia) ve Türkiye'nin üretim biçimine uymayan işi (biçerdöverle hasat edilen üründe el hasadı, küçük işletmede kendi yosununu üretmek) Türkiye için önerme.\n"
    "- İlaç, yem katkısı, biyolojik preparat ve kimyasalda çiftçiye doz ve ticari marka verme. Önerirken aynı yerde söyle: yalnız Türkiye'de ruhsatlı ürün, etiketine göre, ziraat mühendisi ya da veteriner hekim gözetiminde. "
    "Kostik ve üreyle yem işlemede yanık ve zehirlenme tehlikesini de yaz. Laboratuvar aşamasındaki yöntemi hazır ürün gibi sunma.\n"
    "- \"İkinci halka, üçüncü çözüm\" diye sayıyorsan hiçbirini atlama ve her birini hemen ardından en az iki cümleyle açıkla. Başlangıç denemesini \"Örnek proje kapsamında\" kalıbıyla ya da \"Amaç:, Adımlar:, Uygulayıcılar:\" etiketleriyle değil, kim nerede ne yapar diye anlat.\n"
    "- Başlıkta ne söz veriyorsan yazıda onu anlat; yazıda geçmeyen oranı ve aracı başlığa koyma. Başlıkta yalnız ilk sözcük ve özel adlar büyük başlar.\n"
    "- Deneme sonucunu yarım bırakma: neyin neyle kıyaslandığını ve sonucun ne çıktığını söyle; aynı sonucu iki yerde farklı kıyasla verme.\n"
    "- Çeviri sözlüğü: seed cotton kütlü pamuk, treatment uygulama, pen bölme, breaker stage renk dönümü, lysine lizin, incidence görülme oranı, raised bed sırta ekim, crop evapotranspiration bitki su tüketimi.\n"
)
DENETIM_EKI = (
    "(7) a result measured in another animal species, crop or growing system (goat for sheep, apple for citrus, processing fruit for table fruit) written as if it were measured in the article's own subject; "
    "(8) a figure from another country written as if it described Turkey, or an old figure written as today's situation; (9) a claim in the title that the draft never tells or contradicts; "
    "(10) two sentences of the draft that contradict each other on the direction of the same effect or behaviour (it increases in one place, it stops or decreases in another) without naming different conditions: list the later sentence; "
    "(11) a pest, disease or plant that does not occur in Turkey presented as a problem or a remedy for farmers in Turkey; (12) a farmer told to build or train a model, to label images or to buy a shared phone. "
    "Advice to use only licensed products, to follow the label, to consult an agronomist or veterinarian and to take protective measures is allowed, do not report it. "
)
# 23 Aralık 2026: dokuz taslağın yayın özetleriyle elle karşılaştırılmasında sayılar doğru, sahipleri yanlıştı (docstring: app/kaynak_eslesme.py).
ESLESME_DENETIMI = (
    "MATCHING: for every sentence that reports a result, find the excerpt sentence it comes from and compare them on six points: crop or animal, disease or pest, "
    "treatment (which arm of the trial), what it was compared with, direction of the effect, place. Report a sentence when a point differs: the figure of the full irrigation arm written as "
    "deficit irrigation, a result on one disease used as proof for another disease, a study from an irrigated or rice area used as an example of dry farming, an effect of one practice credited to "
    "another practice of the same study. Report a sentence that claims an effect where the excerpt says there was no effect or no significant difference, and a sentence that calls a method the best, "
    "the most effective or generally valid when no excerpt says so. If the draft states the difference openly (\"buğdayda ölçüldü\") it is correct, do not report it. "
)


def cevir(metin: str, baglam: str = "") -> str:
    """baglam: yazının tamamı; terim konuya bağlıdır ("kozalak" yalnız pamuk yazısında yanlıştır)."""
    for desen, yeni in SOZLUK:
        metin = desen.sub(yeni, metin)
    return yazi_suzgeci.duzelt(metin, baglam)


def baslik_duzeni(baslik: str, metin: str) -> str:
    """"Kısıntılı Sulama: Suyu Azaltırken" → "Kısıntılı sulama: Suyu azaltırken". Yazının içinde cümle ortasında büyük geçen ad büyük kalır."""
    sozcuk = [s for s in re.findall(r"[^\W\d_]+", baslik) if len(s) > 3]
    if len(sozcuk) < 3 or sum(s[0].isupper() for s in sozcuk) < 0.7 * len(sozcuk):
        return baslik
    ozel = {_kucuk(s)[:5] for s in re.findall(r"(?<=[^\W\d_.!?:…] )[A-ZÇĞİÖŞÜ][^\W\d_]+", metin)}

    def kucult(m):
        s, once = m.group(0), baslik[:m.start()].rstrip()
        if not once or once[-1] in ":.—" or m.end() < len(baslik) and baslik[m.end()] in "'’" or s[1:].lower() != s[1:] or _kucuk(s)[:5] in ozel:
            return s
        return _kucuk(s)
    return re.sub(r"[^\W\d_]+", kucult, baslik)


def _paragraflar(y: dict) -> list[str]:
    return [p.strip() for t in (y["giris"], *(b["metin"] for b in y["bolumler"]), y["sonuc"]) for p in t.split("\n") if p.strip()]


def kopukluk(y: dict) -> list[str]:
    """Silinen cümlenin bıraktığı izler: atlanan sıra, açıklamasız madde, öncülü olmayan başlangıç. Boş liste: yazı kopmadan okunuyor."""
    out, paragraflar = [], _paragraflar(y)
    duz = _kucuk(" ".join(paragraflar))
    sayilan: dict[str, set[int]] = {}
    for sira, ad in SIRALI.findall(duz):
        sayilan.setdefault(ad.replace("ayağ", "ayak"), set()).add(SIRA.index(sira))
    for ad, nolar in sayilan.items():
        out += [f"{SIRA[n]} {ad} yazıda yok ama {SIRA[max(nolar)]} {ad} anılıyor" for n in range(1, max(nolar)) if n not in nolar]
        if ad in BASTAN_SAYILAN and 1 in nolar and 0 not in nolar and not re.search(rf"(?<!\w)(?:ilk|bir)\s+(?:\w+\s+)?{ad[:-1]}|(?<!\w)(?:ilki|birincisi)", duz):
            out.append(f"birinci {ad} yazıda yok ama ikinci {ad} anılıyor")
    if oneri := next((c for b in y["bolumler"] if b.get("tur") == "uygulama" for c in sentences(b["metin"])[:1] if ONERI_ONCULSUZ.match(_kucuk(c))), None):
        out.append(f"önerilerin girişi kopuk: {oneri[:140]}")
    proje = False
    for i, p in enumerate(paragraflar):
        cumle = sentences(p)
        for j, c in enumerate(cumle):
            k = _kucuk(c)
            if DUYURU.match(k) and len(c) < BOS_DUYURU and not re.search(r"[\d;:]", k) and (j + 1 == len(cumle) or YENI_MADDE.match(_kucuk(cumle[j + 1]))):
                out.append(f"açıklaması olmayan madde: {c}")
            if j == 0 and (ONCULSUZ if i == 0 else PARAGRAF_ONCULSUZ).match(k):
                out.append(f"öncülü olmayan başlangıç: {c[:140]}")
            if k.startswith("projede ") and not proje:
                out.append(f"anlatılmamış projeye bağlanan cümle: {c[:140]}")
            proje = proje or "proje" in k
    return list(dict.fromkeys(out))


def _yabanci(cumle: str) -> bool:
    return bool(TROPIK.search(_kucuk(cumle)) or yazi_suzgeci.turkiyede_yok(cumle))


def satin_alma(cumle: str) -> bool:
    """Ruhsatı söylenmeden "alıp uygulayın" denen ilaç, yem ya da biyolojik ürün."""
    k = _kucuk(cumle)
    return bool(yazi_suzgeci.SATIN_ALMA.search(k) and (RUHSATLI.search(k) or yazi_suzgeci.URUN_SOZU.search(k))) and "ruhsat" not in k


def onerilemez(cumle: str, bolum: str) -> bool:
    """Çiftçiye önerilen bölümde kalamayacak cümle: ilaç ya da katkı dozu, ruhsatsız satın alma öğüdü, Türkiye'de bulunmayan canlı, çiftçiden
    istenemeyecek yazılım işi. Son turda kod çıkarır."""
    k = _kucuk(cumle)
    return bolum in YERLI and bool(_yabanci(cumle) or MADDE.search(k) and DOZ.search(k) or satin_alma(cumle) or yazi_suzgeci.gercek_disi(cumle))


def cumle_kusurlu(cumle: str) -> bool:
    """Yazar düzeltmezse son turda çıkarılan cümle: çözümleme etiketi, çeviri kalıntısı, ağır terim ve birimsiz miktar."""
    k = _kucuk(cumle)
    return bool(KALIP.search(k) or CEVIRI.search(k) or yazi_suzgeci.agir_terim(cumle) or yazi_suzgeci.birimsiz(cumle))


def _tur_kisaltmasi(metin: str) -> list[str]:
    """Açık adı yazıda hiç geçmeyen tür kısaltması: "T. evanescens". Açık ad geçtiyse kısaltma okunur."""
    return [m.group(0) for m in TUR_ADI.finditer(metin) if not re.search(rf"[A-Z][a-z]+ {m.group(1)}", metin)]


def kusurlar(y: dict, metin: str) -> list[str]:
    """Kod süzgecinin editör kuralları; metin: kaynak numaraları silinmiş gövde."""
    sorun, cumle = [], sentences(f"{y['baslik']}\n{metin}")
    goster = lambda liste: " | ".join(c[:140] for c in liste[:3])
    if kalip := [c for c in cumle if KALIP.search(_kucuk(c))]:
        sorun.append("Rapor kalıbı var (Amaç:, Adımlar:, Uygulayıcılar:, bu yazıda); etiketsiz, cümleyle anlat: " + goster(kalip))
    if ceviri := [c for c in cumle if CEVIRI.search(_kucuk(c))]:
        sorun.append("Çeviri hatası ya da yabancı sözcük var; tarımda kullanılan Türkçe karşılığını yaz: " + goster(ceviri))
    yerli = [(b["tur"], c) for b in y["bolumler"] if b["tur"] in YERLI for c in sentences(b["metin"])]
    if doz := [c for t, c in yerli if MADDE.search(_kucuk(c)) and DOZ.search(_kucuk(c)) and not _yabanci(c)]:
        sorun.append("Çiftçiye ilaç, katkı ya da kimyasal dozu verilmiş; dozu çıkar, ruhsatlı ürünün etiketine ve uzmana yönlendir: " + goster(doz))
    if alim := [c for _, c in yerli if satin_alma(c)]:
        sorun.append("Ruhsatı bilinmeyen ürün için satın alıp uygulama öğüdü verilmiş; öğüdü çıkar, yalnız ruhsatlı ürünün etiketine göre kullanılacağını söyle: " + goster(alim))
    if yazilim := [c for _, c in yerli if yazi_suzgeci.gercek_disi(c)]:
        sorun.append("Çiftçiden yazılım işi istenmiş (model kurmak, görüntü etiketlemek, ortak telefon); hazır uyarı ya da izleme yazılımının kullanımını anlat: " + goster(yazilim))
    if agir := [t for c in cumle if (t := yazi_suzgeci.agir_terim(c))]:
        sorun.append("Ağır terim var; çiftçi diliyle yaz: " + ", ".join(dict.fromkeys(f"{x} ({sade})" for x, sade in agir[:4])))
    if birim := [c for c in cumle if yazi_suzgeci.birimsiz(c)]:
        sorun.append("Miktarın birimi eksik; dekara, ağaca, hayvan başına ya da kütlesine göre söyle: " + goster(birim))
    if celiski := yazi_suzgeci.celiskiler(y["baslik"], metin):
        sorun.append("Yazı kendisiyle çelişiyor; doğru yönü kaynaktan bul ya da koşulu söyle: " + " | ".join(celiski[:3]))
    if yok := yazi_suzgeci.turkiyede_yok(y["baslik"]) or [a for a in yazi_suzgeci.turkiyede_yok(metin) if sum(a in yazi_suzgeci.turkiyede_yok(c) for c in cumle) >= yazi_suzgeci.COK_ANILAN]:
        sorun.append(f"Yazının konusu Türkiye'de bulunmuyor ({', '.join(yok)}); Türkiye'deki bir sorunu ve onu çözen yöntemi anlat")
    if tropik := [c for _, c in yerli if _yabanci(c)]:
        sorun.append("Türkiye'de tarımı yapılmayan bitki ya da bulunmayan canlı önerilmiş; Türkiye'de bulunan karşılığını yaz ya da çıkar: " + goster(tropik))
    if (madde := maddeler(" ".join(c for _, c in yerli))) and not GUVENLIK.search(_kucuk(metin)):
        sorun.append(f"{UYARI} önerilmiş ({', '.join(madde[:4])}); yalnız Türkiye'de ruhsatlı ürünün, etiketine göre ve uzman gözetiminde kullanılacağını, tehlikesi varsa önlemini söyle")
    if tur := _tur_kisaltmasi(metin):
        sorun.append(f"{KISA_TUR} var; Türkçe adını yaz: " + ", ".join(tur[:4]))
    if (oran := BASLIK_ORANI.search(_kucuk(y["baslik"]))) and oran.group(0)[:4] not in _kucuk(metin):
        sorun.append(f"{BASLIK_IDDIASI} yazıda geçmiyor: {oran.group(0)}; başlığı yazının anlattığına göre değiştir")
    return sorun


def maddeler(metin: str) -> list[str]:
    return list(dict.fromkeys(m.group(0).strip() for m in MADDE.finditer(_kucuk(metin))))


def on_baski(adres: str) -> bool:
    return bool(ON_BASKI.search(str(adres)))


def temiz_ad(ad: str) -> str:
    """Yayın adından HTML etiketini ve sistemin kendi kayıt kodunu siler: "<i>Short</i>", "Saha denemesi DEN-006: soya"."""
    ad = re.sub(r"</?[a-z][^>]{0,60}>", "", html.unescape(html.unescape(ad)), flags=re.I)
    return " ".join(re.sub(r"(?<!\w)(Saha denemesi) [A-Z]{2,4}-\d+(?=\W|$)", r"\1", ad).split())


def editor_notlari(y: dict, metin: str, kaynaklar: list[dict]) -> list[str]:
    """Panelde editörün bakacağı yerler. kaynaklar: kaynakçaya giren kaynaklar."""
    notlar = [f"Kopuk kalmış olabilir: {k}" for k in kopukluk(y)[:4]]
    if madde := maddeler(metin):
        notlar.append("Türkiye'deki ruhsat ve güvenlik durumuna bakın: " + ", ".join(madde[:6]))
    if baski := [i for i, k in enumerate(kaynaklar, 1) if on_baski(k["kaynak"])]:
        notlar.append(f"Hakem denetiminden geçmemiş ön baskı kaynak: {', '.join(map(str, baski))}")
    return notlar
