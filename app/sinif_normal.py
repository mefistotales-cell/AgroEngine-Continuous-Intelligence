"""Türkçe/İngilizce metin normalizasyonu ve sözlük eşleştirme (ortak sınıflandırma hizmeti için).

Saf işlevler; ağ, veritabanı ve dosya yazımı yoktur. Aynı girdi her zaman aynı çıktıyı verir.

Kurallar:
- Unicode NFKC, İ→i ve I→ı ile küçük harf, Türkçe harf katlama (ı→i, ş→s, ğ→g, ü→u, ö→o, ç→c, â→a, î→i, û→u).
- Noktalama, tire, alt çizgi ve eğik çizgi boşluk olur; birden çok boşluk teke iner. Birleşik yazım
  (cold-chain, cold_chain) "cold chain" ile aynı biçime iner.
- 4 harf ve üstü tek sözcüklü terim, sözcük başında önek olarak eşleşir: gübre → gübreler, fertilizer → fertilizers.
- k/p/t ile biten Türkçe kök yumuşamış biçimiyle de eşleşir: toprak → toprağı (topragi).
- '=' ile başlayan terim yalnız tam sözcük eşleşir (don, et, ai, gis gibi kısa veya çok anlamlı sözcükler).
- Çok sözcüklü terim sözcük başında art arda eşleşir; son sözcük ek alabilir.
"""
from __future__ import annotations

V2_KATMAN = "Veri temizleme ve doğrulama"

import bisect
import re
import unicodedata

KATLA = str.maketrans({"ı": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c", "â": "a", "î": "i", "û": "u",
                       "é": "e", "è": "e", "á": "a", "í": "i", "ó": "o", "ú": "u", "ã": "a", "õ": "o", "ê": "e",
                       "ô": "o", "à": "a", "ä": "a", "ß": "ss"})
_AYIRAC = re.compile(r"[^0-9a-z]+")
YUMUSAMA = {"k": "g", "p": "b", "t": "d"}
TR_DURAK = {"ve", "bir", "bu", "icin", "ile", "da", "de", "olarak", "olan", "gibi", "daha", "cok", "en", "ise", "veya"}
EN_DURAK = {"the", "and", "of", "for", "with", "to", "in", "is", "on", "are", "this", "that", "from", "by", "an"}


def kucuk(metin):
    m = unicodedata.normalize("NFKC", str(metin or ""))
    return m.replace("İ", "i").replace("I", "ı").lower()


def normalize(metin):
    """Karşılaştırma biçimi: küçük, katlanmış, yalnız a-z0-9 ve tek boşluk."""
    return " ".join(_AYIRAC.split(kucuk(metin).translate(KATLA))).strip()


def sozcukler(metin):
    n = normalize(metin)
    return n.split() if n else []


def dil(metin):
    """tr / en / karma / bilinmiyor. Yalnız durak sözcük ve Türkçe harf sayımı; tahmin değil sayımdır."""
    # Yalnız özgün metindeki Türkçe harfler sayılır: büyük "I" (İngilizce CI, INFO) Türkçe işaret değildir.
    ham = str(metin or "")
    sz = sozcukler(metin)
    tr = sum(1 for s in sz if s in TR_DURAK) + (2 if any(c in "ışğİŞĞ" for c in ham) else 0)
    en = sum(1 for s in sz if s in EN_DURAK)
    if tr >= 2 and en >= 2:
        return "tr" if tr >= 3 * en else "en" if en >= 3 * tr else "karma"
    if tr >= 2:
        return "tr"
    if en >= 2:
        return "en"
    return "bilinmiyor"


def terim_derle(terim):
    """Sözlük terimini eşleştirme biçimine çevirir: (tur, biçimler, gösterim).

    tur: 'tam' (tek sözcük, tam eşleşme), 'onek' (tek sözcük, önek), 'cok' (çok sözcük)."""
    tam = terim.startswith("=")
    govde = normalize(terim[1:] if tam else terim)
    if not govde:
        return None
    parca = govde.split()
    if len(parca) > 1:
        return ("cok", (govde,), terim)
    if tam or len(govde) < 4:
        return ("tam", (govde,), terim)
    bicim = {govde}
    if govde[-1] in YUMUSAMA and len(govde) >= 5:
        bicim.add(govde[:-1] + YUMUSAMA[govde[-1]])
    return ("onek", tuple(sorted(bicim)), terim)


class AlanMetni:
    """Bir alanın normalize metni, sözcük kümesi ve önek araması için sıralı sözcük listesi."""

    __slots__ = ("metin", "kume", "sirali")

    def __init__(self, metin):
        self.metin = " " + normalize(metin) + " "
        sz = self.metin.split()
        self.kume = set(sz)
        self.sirali = sorted(self.kume)

    def var_mi(self, derli):
        tur, bicimler, _ = derli
        if tur == "tam":
            return bicimler[0] in self.kume
        if tur == "cok":
            return (" " + bicimler[0]) in self.metin
        for b in bicimler:
            i = bisect.bisect_left(self.sirali, b)
            if i < len(self.sirali) and self.sirali[i].startswith(b):
                return True
        return False
