"""Yazı yaması: geri dönen yazı baştan yazılmaz, yalnız kusurlu cümleleri düzelir (editör, 24 Aralık 2026).

Son yedi günde yazı masasının 939 cevabının 797'si geri çevrildi. Bir iki cümle yüzünden dönen yazının tamamı yeniden yazılıyor, eski kusur
giderken başka yerde yenisi çıkıyordu. Akış:

  1. Yazar önceki yazıyı cümle numaralarıyla ve kusur listesiyle görür; yalnız değişen cümleleri verir (`numarali`, `coz`).
  2. Kod değişen cümleleri yerine koyar (`uygula`). Öteki cümleler harfi harfine aynı kalır.
  3. Kod süzgeci yazının tamamına yeniden bakar; denetçi yalnız değişen paragrafları okur (`temiz`, `kalan_paragraflar`).

Modül cümle yazmaz, model çağırmaz, süzgeci ve denetimi gevşetmez. Yama yazıyı bozuyorsa ya da hiçbir şey değiştirmiyorsa sonuç None'dır,
yazar yazıyı eskisi gibi baştan yazar. Kullanan: app/makale.py.
"""
from __future__ import annotations

import hashlib
import json
import re

from app.comparison.draft import sentences
from app.cozum_kesfi import _kucuk
from app.yenilik_takibi import _json

V2_KATMAN = "Yapay zekâ analiz katmanı"
ATIF = re.compile(r"\s*\[\d{1,2}(?:\s*[,;–-]\s*\d{1,2})*\]")

YONERGE = (
    "Yazının tamamını yeniden yazma. onceki_yazi cümle numaralarıyla verildi. Yalnız duzeltmeler listesindeki kusurları gidermek için değişmesi gereken cümleleri ver; "
    "öteki cümlelere dokunma, onları cevaba yazma. hatali_cumleler verilmişse denetçinin hatalı bulduğu cümlelerin numaralarıdır: her birini düzelt ya da sil, hiçbirini olduğu gibi bırakma; "
    "öncekini yineleyen cümleyi sil. Değişen cümle önceki ve sonraki cümleyle akmalı, yukarıdaki kurallara uymalı, kaynak numarasını [n] korumalı. "
    "Sayıyı kaynaktan al; kaynakta olmayan bilgiyi ekleme. Kusurlu cümlenin kaynakta karşılığı yoksa onu sil: yeni alanını boş bırak. "
    "Eksik bilgi isteniyorsa en uygun cümlenin yerine o cümleyi ve ardından yeni cümleyi yaz. 0 numara başlıktır.\n"
    "Cevabı yalnız JSON olarak ver: {\"degisen\": [{\"no\": 12, \"yeni\": \"düzeltilmiş cümle [1].\"}]}"
)


def _alanlar(y: dict) -> list[tuple[str, str]]:
    return [("giris", y["giris"]), *((b["tur"], b["metin"]) for b in y["bolumler"]), ("sonuc", y["sonuc"])]


def _satirlar(y: dict) -> list[tuple[str, list[list[str]]]]:
    """Her alanın paragrafları, her paragrafın cümleleri."""
    return [(ad, [sentences(p) for p in metin.split("\n") if p.strip()]) for ad, metin in _alanlar(y)]


def numarali(y: dict) -> dict:
    """Yazara giden önceki yazı: cümleler numaralı, 0 başlık."""
    no, bolumler = 0, []
    for ad, paragraflar in _satirlar(y):
        satir = []
        for p in paragraflar:
            for c in p:
                no += 1
                satir.append({"no": no, "metin": c})
        bolumler.append({"tur": ad, "cumleler": satir})
    return {"baslik": {"no": 0, "metin": y["baslik"]}, "bolumler": bolumler}


def coz(metin) -> dict[int, str] | None:
    """Model cevabı → {cümle no: yeni metin}. Biçim yanlışsa None."""
    v = _json(metin)
    liste = v.get("degisen") if isinstance(v, dict) else None
    if not isinstance(liste, list) or not liste:
        return None
    out = {}
    for x in liste:
        if not isinstance(x, dict) or type(x.get("no")) is not int or not isinstance(x.get("yeni"), str) or x["no"] in out:
            return None
        out[x["no"]] = " ".join(x["yeni"].split())
    return out


def uygula(y: dict, degisen: dict[int, str]) -> str | None:
    """Yamalı yazının JSON metni (app/makale.py coz okur). Numara yanlışsa, başlık siliniyorsa ya da hiçbir cümle değişmiyorsa None."""
    no, oldu, alanlar = 0, 0, []
    for ad, paragraflar in _satirlar(y):
        yeni_p = []
        for p in paragraflar:
            yeni_c = []
            for c in p:
                no += 1
                yeni = degisen.get(no, c)
                oldu += yeni != c
                yeni_c += [yeni] if yeni else []
            yeni_p += [" ".join(yeni_c)] if yeni_c else []
        alanlar.append((ad, "\n\n".join(yeni_p)))
    baslik = degisen.get(0, y["baslik"])
    if not baslik or set(degisen) - set(range(no + 1)) or not (oldu or baslik != y["baslik"]):
        return None
    return json.dumps({"baslik": baslik, "giris": alanlar[0][1], "bolumler": [{"tur": ad, "metin": m} for ad, m in alanlar[1:-1]], "sonuc": alanlar[-1][1],
                       "ilgisiz_kaynak": y.get("ilgisiz_kaynak") or []}, ensure_ascii=False)


def _duz(metin: str) -> str:
    return re.sub(r"\W+", " ", _kucuk(ATIF.sub("", metin))).strip()


def numaralar(y: dict, cumleler: list[str]) -> list[int]:
    """Denetçinin birebir gösterdiği cümlelerin yazıdaki numaraları; bulunamayan atlanır."""
    aranan = {_duz(c) for c in cumleler} - {""}
    satir = [(0, y["baslik"]), *((c["no"], c["metin"]) for b in numarali(y)["bolumler"] for c in b["cumleler"])]
    return [no for no, metin in satir if _duz(metin) in aranan]


def _iz(paragraf: str) -> str:
    return hashlib.sha256(" ".join(paragraf.split()).encode()).hexdigest()[:16]


def _paragraflar(y: dict) -> list[str]:
    return [p for _, metin in _alanlar(y) for p in metin.split("\n") if p.strip()]


def temiz(y: dict, hatali: list[str] | None = None) -> list[str]:
    """Denetçinin okuyup hata göstermediği paragrafların izi. hatali: denetçinin gösterdiği cümleler; biri bile yazıda bulunamazsa hangi
    paragrafın hatalı olduğu bilinmiyordur, hiçbir paragraf temiz sayılmaz."""
    aranan, bulunan, out = {_duz(c) for c in hatali or []}, set(), []
    for p in _paragraflar(y):
        burada = {_duz(c) for c in sentences(p)} & aranan
        bulunan |= burada
        if not burada:
            out.append(_iz(p))
    return out if bulunan == aranan else []


def kalan_paragraflar(y: dict, izler) -> dict | None:
    """Yazının yalnız denetlenmemiş paragrafları, aynı biçimde. Hepsi ya da hiçbiri denetlenmemişse None (yazının tamamı okunur)."""
    izler, hepsi = set(izler or ()), _paragraflar(y)
    acik = [p for p in hepsi if _iz(p) not in izler]
    if not acik or len(acik) == len(hepsi):
        return None
    sec = lambda metin: "\n\n".join(p for p in metin.split("\n") if p.strip() and _iz(p) not in izler)
    return {**y, "giris": sec(y["giris"]), "bolumler": [{**b, "metin": m} for b in y["bolumler"] if (m := sec(b["metin"]))], "sonuc": sec(y["sonuc"])}
