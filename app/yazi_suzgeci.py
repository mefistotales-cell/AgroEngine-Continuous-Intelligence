"""Yazı süzgeci: panel kuyruğundaki son yazılarda yinelenen yapısal hatalar, kod denetimi olarak (editör, 23 Aralık 2026).

Ana ilke: "Yapay zekâ üretmez, hazineden kanıtla seçer." Bu modül cümle üretmez; yazının Türkiye'ye uyup uymadığına, ülkesine, başka
yazıyla çakışmasına, terimine, birimine ve kendi içinde çelişip çelişmediğine bakar. Sözlükler config/yazi_suzgeci.json ve
config/ulkeler.json içindedir; editör kod değişmeden ekleme yapabilir. Kullananlar: app/yazi_kurallari.py, app/makale.py, app/yazi_masasi.py,
app/panel_besleme.py, app/yayin_koprusu.py.
"""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
import re

from app.comparison.draft import sentences
from app.cozum_kesfi import _kucuk

V2_KATMAN = "Yapay zekâ analiz katmanı"
KOK = Path(__file__).resolve().parents[1]
SURUM = 2  # kuyruk sonucuna yazılır: ülkesi ve kaynakçası bu kurallarla belirlenmiş yazı
EN_AZ_ORTAK_DOI = 2
COK_ANILAN = 3  # Türkiye'de bulunmayan bir canlı bu kadar cümlede geçiyorsa yazının konusudur
ULUSLARARASI = "Uluslararası"


@lru_cache(maxsize=1)
def _sozluk() -> dict:
    return json.loads((KOK / "config" / "yazi_suzgeci.json").read_text(encoding="utf-8"))


def _desen(adlar) -> re.Pattern:
    return re.compile(r"(?<!\w)(?:" + "|".join(re.escape(a) for a in sorted(adlar, key=len, reverse=True)) + ")")


# 1. TÜRKİYE'YE UYUM

@lru_cache(maxsize=1)
def _yok() -> tuple:
    return tuple((x["ad"], x["tur"], _desen(x["adlar"])) for x in _sozluk()["turkiyede_yok"])


def turkiyede_yok(metin: str) -> list[str]:
    """Metinde geçen, Türkiye'de tarımı ya da kendisi bulunmayan bitki, zararlı ve hastalıklar."""
    k = _kucuk(metin)
    return [ad for ad, _, d in _yok() if d.search(k)]


def uymayan_konu(baslik: str, ana_basliklar=()) -> list[str]:
    """Yazının konusu Türkiye'de bulunmayan bir canlı mı? Başlıkta ya da ana yayınların en az yarısının başlığında geçmelidir; aynı yöntemin
    dünyadaki öteki denemesi olarak anılması konuyu düşürmez."""
    if ad := turkiyede_yok(baslik):
        return ad
    tutan = [x for b in ana_basliklar if (x := turkiyede_yok(str(b)))]
    return tutan[0] if tutan and 2 * len(tutan) >= len(list(ana_basliklar)) else []


# Çiftçiye doğrudan satın alma ya da uygulama öğüdü ("kooperatiften alıp uygulayın").
SATIN_ALMA = re.compile(r"satın al|temin (?:et|ed)|(?:kooperatif|bayi|birlik|ziraat odası|market)\w*(?:\s+\w+){0,3}\s+(?:al(?:ıp|ın|ıyor|abil|arak|ına|malı|ması|sın)|edin|sağla)")
URUN_SOZU = re.compile(r"(?<!\w)(?:preparat|ilaç|ilac|etken madde|biyolojik ürün|mantar ürün|(?:zehirli|ilaçlı|tuzak) yem|bu (?:ürün|yem|mantar|ilaç|preparat))\w*")
RUHSAT_UYARISI = "Yazıda geçen ilaç, yem katkısı ve biyolojik ürünler için Türkiye'deki ruhsatlı ticari ürün durumu kontrol edilmelidir."

# Çiftçinin yapmayacağı iş: model kurmak, görüntü etiketlemek, ortak telefon almak.
GERCEK_DISI = re.compile(
    r"(?:makine öğrenmesi|derin öğrenme|yapay zek|tahmin)\w*(?:\s+\w+){0,2}\s+(?:model|algoritma)\w*(?:\s+\w+){0,2}\s+(?:kur|eğit|geliştir|oluştur|hazırla)|"
    r"kendi\s+(?:\w+\s+){0,3}(?:model|algoritma|yazılım)\w*(?:\s+\w+){0,2}\s+(?:kur|eğit|geliştir|oluştur|yaz)|(?:görüntü|fotoğraf|resim)\w*(?:\s+\w+){0,2}\s+etiketle|"
    r"veri seti(?:ni)?\s+(?:hazırla|oluştur|etiketle)|ortak(?:laşa)?(?:\s+\w+){0,2}\s+telefon")
KURUM = re.compile(r"üniversite|enstitü|araştırmacı|bakanlı|yazılım (?:şirket|firma|geliştir)|teknokent|mühendis")


def gercek_disi(cumle: str) -> bool:
    """Çiftçiden istenemeyecek yazılım işi. Üniversitenin ya da yazılım firmasının yapacağı iş anlatılıyorsa sorun yoktur."""
    k = _kucuk(cumle)
    return bool(GERCEK_DISI.search(k)) and not KURUM.search(k)


# 2. ÜLKE

@lru_cache(maxsize=1)
def _ulkeler() -> tuple[dict, re.Pattern, dict]:
    liste = json.loads((KOK / "config" / "ulkeler.json").read_text(encoding="utf-8"))["ulkeler"]
    ad = {_kucuk(x): u["ad"] for u in liste for x in (u["kod"], u["ad"], *u["diger"])}
    # Yayın metninde yalnız İngilizce adlar aranır: Türkçe "Mısır" ürünün de adıdır. Büyük harf korunur: "turkey" hindidir.
    metinde = {x: u["ad"] for u in liste for x in u["diger"] if len(x) > 3 or x in ("USA",)}
    metinde |= {x: x for x in ("Türkiye", "Peru", "Mali", "Nepal", "Kenya", "Pakistan", "Tunus", "Portugal", "Bangladesh") if x in {u["ad"] for u in liste}}
    for x in ("Guinea", "Jersey", "Georgia", "Jordan", "Chad"):  # hayvan ırkı, ABD eyaleti ve kişi adı da olur
        metinde.pop(x, None)
    return ad, re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(x) for x in sorted(metinde, key=len, reverse=True)) + r")(?![\w-])"), metinde


def ulke_adi(deger) -> str:
    """"CZ" → "Çekya", "China" → "Çin", "CN, EG" → "Çin, Mısır". Tanınmayan kod düşer; tanınmayan uzun ad olduğu gibi kalır."""
    out = []
    for p in re.split(r"\s*[,;/]\s*", re.sub(r"\([^)]*\)", "", str(deger or "")).strip()):
        ad = _ulkeler()[0].get(_kucuk(p)) or (p if len(p) > 3 and _kucuk(p) not in ("bilinmiyor", "belirtilmedi", "belirtilmemiş", "unknown") else "")
        if ad and ad not in out:
            out.append(ad)
    return ", ".join(out)


def metindeki_ulkeler(metin: str) -> list[str]:
    _, desen, ad = _ulkeler()
    return list(dict.fromkeys(ad[m.group(0)] for m in desen.finditer(str(metin or ""))))


def yazi_ulkesi(kaynaklar: list[dict], bilinen: str = "") -> str:
    """Yazının dayandığı denemelerin ülkesi: yayının metninde geçen ülke, sonra kaydın bilinen ülkesi, sonra yazarın tek ülkesi. Türkiye'nin
    istatistik ve iklim kaynakları ülke sayılmaz; yazar kurumu Türkiye'de diye çalışma Türkiye'de yapılmış da sayılmaz. Üçten çok ülke
    "Uluslararası"dır, hiçbiri bilinmiyorsa alan boş kalır."""
    out: list[str] = []
    for i, k in enumerate(kaynaklar):
        if str(k.get("tur") or "").startswith(("Türkiye", "ana veri")):
            continue
        adlar = metindeki_ulkeler(f"{k.get('baslik') or ''} {k.get('metin') or ''}")
        if not adlar and i == 0 and bilinen:
            adlar = [x for x in ulke_adi(bilinen).split(", ") if x]
        if not adlar:
            kurum = [x for x in ulke_adi(k.get("ulkeler")).split(", ") if x]
            adlar = kurum if len(kurum) == 1 and kurum != ["Türkiye"] else []
        out += [x for x in adlar if x not in out]
    if ULUSLARARASI in out or len(out) > 3:
        return ULUSLARARASI
    return ", ".join(out)


# 4. AYNI YAYINLARA DAYANAN YAZI

def doi(adres) -> str:
    """Yayın DOI'si, küçük harfle. Yağış ve sıcaklık veri setlerinin DOI'si yayın sayılmaz: Türkiye bölümü olan her yazıda aynıdır."""
    m = re.search(r"10\.\d{4,9}/[^\s?#]+", str(adres or "").lower())
    d = m.group(0).rstrip(".,;)") if m else ""
    return "" if d.startswith(tuple(_sozluk()["veri_doi"])) else d


def doiler(adresler) -> set[str]:
    return {d for a in adresler or [] if (d := doi(a))}


@lru_cache(maxsize=1)
def _urun_deseni() -> re.Pattern:
    from app.uygulanabilirlik import urun_adlari  # döngüsel içe aktarma olmasın
    ek = r"(?:[dt][ae]n?|s?[ıiuü]nd[ae]n?|y?[ıiuüae]|n?[ıiuü]n|s[ıiuü]n?[ae]?|l[ae]r\w*|l[ıiuü]k\w*)?"
    adlar = sorted({_kucuk(u) for u in urun_adlari()}, key=len, reverse=True)
    return re.compile("|".join(rf"(?<!\w)(?P<u{i}>{re.escape(a[:-1]) + '[kğ]' if a.endswith('k') else re.escape(a)}){ek}(?!\w)" for i, a in enumerate(adlar)))


def konu_urunleri(metin: str) -> set[str]:
    """Metindeki ürünler, Türkçe ekiyle de ("Pamukta", "mısırın"); uygulanabilirlik.urunler yalnız yalın adı tanır."""
    from app.uygulanabilirlik import urunler
    return {m.group(m.lastgroup).replace("ğ", "k") if m.group(m.lastgroup).endswith("ğ") else m.group(m.lastgroup) for m in _urun_deseni().finditer(_kucuk(metin))} | set(map(_kucuk, urunler(metin)))


def ayni_konu(a: str, b: str) -> bool:
    """İki başlık açıkça ayrı ürünleri anlatmıyorsa aynı konudur (ortak yayınlar zaten konuyu yaklaştırır)."""
    x, y = konu_urunleri(a), konu_urunleri(b)
    return not (x and y) or bool(x & y)


def cakisan(baslik: str, adresler, digerleri) -> str | None:
    """Aynı konuda en az iki ortak yayını olan yazının adı. digerleri: (ad, başlık, adresler)."""
    benim = doiler(adresler)
    return next((ad for ad, b, k in digerleri if len(benim & doiler(k)) >= EN_AZ_ORTAK_DOI and ayni_konu(baslik, b)), None) if len(benim) >= EN_AZ_ORTAK_DOI else None


def yayin_anahtari(k: dict) -> set[str]:
    """Aynı yayını tanıtan işaretler: DOI ve sadeleşmiş ad (ön baskı ile dergi sürümünün DOI'si ayrı, adı aynıdır)."""
    ad = re.sub(r"\W+", "", _kucuk(re.sub(r"<[^>]+>", "", str(k.get("baslik") or ""))))
    return {x for x in (doi(k.get("kaynak")) or str(k.get("kaynak") or "").lower().rstrip("/"), ad if len(ad) >= 25 else "") if x}


def tekil_yayinlar(kaynaklar: list[dict], once=()) -> list[dict]:
    """Yayın yılı olmayan ve daha önce (listede ya da `once` içinde) geçen yayını çıkarır."""
    out, gorulen = [], {a for k in once for a in yayin_anahtari(k)}
    for k in kaynaklar:
        a = yayin_anahtari(k)
        if not re.search(r"(?:19|20)\d\d", str(k.get("yil") or "")) or a & gorulen:
            continue
        gorulen |= a
        out.append(k)
    return out


# 5. DİL, TERİM, BİRİM

ONDALIK = re.compile(r"(?<![\w.,/-])(\d{1,4})\.(\d{1,2}|\d{4,})(?![\d/]|[.,]\d)")
# Saat noktalı kalır: "sabah 06.30", "21.00 ile 23.30 arasında", "14.30'da".
SAAT = re.compile(r"(?:[01]?\d|2[0-3])\.[0-5]\d")
SAAT_ONCE = re.compile(r"(?:saat\w*|sabah|akşam|öğle\w*|gece|gün|ile|arası|[–-]|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\s*$", re.I)
SAAT_SONRA = re.compile(r"\s*(?:['’]|[–-]\s*\d|ile \d|ile (?:sabah|akşam|öğle|gece)|sular|\d)")
SIFIRLI = re.compile(r"(?<![\d.,/])0\.(\d+)(?![\d/]|[.,]\d)")
ONEM = re.compile(r",?\s*\(?(?:(?:yüzde|%)\s*\d+(?:,\d+)?|\d+(?:,\d+)?|%\d+)\s+(?:önem|anlamlılık) (?:düzey|seviye)(?:inde|sinde)\)?,?|\s*\((?:p|P)\s*[<≤=]\s*0[.,]\d+\)")


def duzelt(metin: str, baglam: str = "") -> str:
    """Tek karşılığı olan yazım: İngilizce ondalık nokta, önem düzeyi eki ve terim ("pamuk kozalağı" → "pamuk kozası"). "1.600" binliktir, durur."""
    def virgul(m):
        saat = SAAT.fullmatch(m.group(0)) and (SAAT_ONCE.search(metin[:m.start()]) or SAAT_SONRA.match(metin[m.end():]))
        return m.group(0) if saat else f"{m.group(1)},{m.group(2)}"
    metin = ONEM.sub("", SIFIRLI.sub(r"0,\1", ONDALIK.sub(virgul, metin)))
    ortam = _kucuk(f"{baglam} {metin}")
    for t in _sozluk()["terimler"]:
        if t["baglam"] in ortam:
            cekim = t["cekimler"]
            d = re.compile(r"(?<!\w)(?:" + "|".join(sorted(cekim, key=len, reverse=True)) + r")(?!\w)", re.I)
            metin = d.sub(lambda m: (y := cekim[_kucuk(m.group(0))]) and (y[0].upper() + y[1:] if m.group(0)[0].isupper() else y), metin)
    return metin


@lru_cache(maxsize=1)
def _agir() -> tuple:
    return tuple((_desen(x["adlar"]), x["sade"]) for x in _sozluk()["agir_terimler"])


def agir_terim(metin: str) -> tuple[str, str] | None:
    """(geçen ağır terim, sade karşılığı)."""
    k = _kucuk(metin)
    return next(((m.group(0), sade) for d, sade in _agir() if (m := d.search(k))), None)


ADET = re.compile(r"\d[\d.,]*\s+adet(?!\w)")
DOZ = re.compile(r"\d[\d.,]*\s*(?:kilogram|kg|gram|gr|g|litre|lt|mililitre|ml|cc)(?:\s+[^\W\d_]+){1,4}?\s+(?:uygulan|uygula|serp|püskürt|atıl|atın|kat(?:ıl|ın)|karıştır|dökül|veril(?:di|ir|me|eb|en))")
PAYDA = re.compile(r"dekar|hektar|dönüm|metrekare|metreküp|m²|m³|(?<!\w)(?:da|ha)(?!\w)|başına|başa|ağa[çc]|fidan|bitki(?:ye|de)|saksı|sıra(?:ya|da) |hayvan|inek|ineğe|koyun|kuzu|buzağı|tavuk|piliç|kovan|parsel|"
                   r"(?:kilogram|kilo|gram|ton|litre)(?:a|ya|e|lık|luk|da|una|ına|sine|unda|ında|sinde)(?!\w)|(?:kg|ton|litre)\s*(?:başına|toprak|yem|su)|yüzde|%|/")


def birimsiz(cumle: str) -> bool:
    """Alanı, kütlesi ya da hayvanı söylenmeyen miktar: "685 adet ip", "20 kilogram gübre uygulanır"."""
    k = _kucuk(cumle)
    return bool(ADET.search(k) or DOZ.search(k)) and not PAYDA.search(k)


_SAYI = re.compile(r"\d+(?:[.,]\d+)*")


def sayi_var(metin: str) -> bool:
    """Yıl dışında bir sayı: ölçülmüş sonuç."""
    return any(not re.fullmatch(r"(?:19|20)\d\d", s) for s in _SAYI.findall(metin))


# 6. KENDİ İÇİNDE ÇELİŞKİ

_ASAGI = r"(?:düş(?:er|tü|üy|ür|üş|en|me)|azal|gerile|hafifle|kısal|küçül|bırak|kesil|in(?:di|er|iyor)(?!\w))"
_YUKARI = r"(?:art(?:ar|tı|ıy|ır|ış|an|ma)|yüksel|çoğal|büyü(?:r|dü|yor|t|me)|uza(?:r|dı|t))"
YON = re.compile(rf"(?<!\w)(?:(?P<a>{_ASAGI})|(?P<y>{_YUKARI}))\w*")
OLCU = ("maliyet", "masraf", "gider", "verim", "gelir", "kazanç", "fire", "kayıp", "kayb", "hastalık", "tüketim", "fatura")
TERS = re.compile(r"(?<!\w)(?:ancak|ama|ise|oysa|fakat|karşın|rağmen|yerine|kadar|sonra|önce|ilk|ikinci|üçüncü|son|sonraki|önceki|izleyen)(?!\w)|(?:ken|dıkça|dikçe|dukça|dükçe|tıkça|tikçe|ınca|ince|unca|ünce|[ıiuü]rs[ae]|d[ae]ysa|d[ae]yse)(?!\w)|m(?:[ıiuü]yor|[ae]z|[ae]d[ıi])(?!\w)")


def _yonler(cumle: str) -> list[tuple[str, str, str]]:
    """(önceki iki sözcüğün kökü, son sözcük, yön). Son iki sözcük sonucun sahibidir: "dışarıda yatma artar"."""
    k, out = _kucuk(cumle), []
    for m in YON.finditer(k):
        once = re.findall(r"[^\W\d_]+", k[:m.start()].rsplit(",", 1)[-1])
        if len(once) >= 2:
            out.append((once[-2][:5], once[-1], "aşağı" if m.group("a") else "yukarı"))
    return out


def _olcu(sozcuk: str) -> str:
    return next((o for o in OLCU if sozcuk.startswith(o)), "").replace("kayb", "kayıp")


def _baslik_yonleri(metin: str) -> set[tuple[str, str]]:
    """(ölçü, yön): "maliyeti düşürüyor", "maliyet yüzde 12 arttı"."""
    out = set()
    for c in sentences(metin):
        k = _kucuk(c)
        for m in YON.finditer(k):
            once = re.findall(r"[^\W\d_]+", re.sub(r"yüzde|\d+", " ", k[:m.start()].rsplit(",", 1)[-1]))[-2:]
            if once and (o := _olcu(once[-1])):
                out.add((o, "aşağı" if m.group("a") else "yukarı"))
    return out


def celiskiler(baslik: str, metin: str) -> list[str]:
    """Başlığın söylediğinin tersini anlatan gövde ve aynı paragrafta aynı şeyin hem artıp hem azalması. Koşulu ya da karşıtlığı söylenmiş cümle
    çelişki sayılmaz. Daha ince çelişkiyi bağımsız denetçi arar (yazi_kurallari.DENETIM_EKI)."""
    ters, govde, out = {"aşağı": "yukarı", "yukarı": "aşağı"}, _baslik_yonleri(metin), []
    for olcu, yon in _baslik_yonleri(baslik):
        if (olcu, ters[yon]) in govde and (olcu, yon) not in govde:
            out.append(f"başlık {olcu} için {yon} diyor, gövde {ters[yon]} anlatıyor")
    for p in metin.split("\n"):
        gorulen: dict[tuple[str, str], tuple[str, str]] = {}
        for c in sentences(p):
            if TERS.search(_kucuk(c)) or re.search(r"\d", c):
                continue
            for a, b, yon in _yonler(c):
                once = gorulen.setdefault((a, b[:5]), (yon, c))
                if once[0] != yon and once[1] != c:
                    out.append(f"{once[1][:120]} / {c[:120]}")
    return list(dict.fromkeys(out))
