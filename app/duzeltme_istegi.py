"""Panelde "Düzeltme iste" denen otomatik yazı, editörün gerekçesiyle yeniden yazılır.

23 Aralık 2026'ya kadar istek yalnız panelde duruyordu: yazar görmüyor, yazı kendiliğinden yenilenmiyordu. Akış:

  1. Editör panelde düzeltme ister ve nedenini yazar.
  2. Panel, bekleyen istekleri sunucunun kendi döngüsüne verir (app/api.py `/duzeltme-istekleri`; tünelden gelen istek 404 alır).
  3. Yazı masası ve çözüm üretici bu yazıları öne alır; yazar gerekçeyi ve editörün okuduğu metni görür (app/makale.py). Kaynak
     kuralları, süzgeç ve denetim aynıdır.
  4. Yeni yazı onay kuyruğuna yeniden "onay bekliyor" girer. Onay ve yayın editörde kalır; eski sürüm arşive
     kalkar (metni ve geçmişi durur).

Aynı istek bir kez yazdırır. Panel kapalıyken istek üzerine yazılmış yazı eski hâline döndürülmez. Gerekçe ve metin bilgi hazinesine,
rapora ve GitHub'a yazılmaz.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request

V2_KATMAN = "Yapay zekâ analiz katmanı"
ADRES = "http://127.0.0.1:8790/duzeltme-istekleri"
EN_COK_BOY = 3_000_000


def istekler(adres: str = ADRES) -> dict[str, dict]:
    """Bekleyen istekler: "yazi|<konu>" ya da "cozum|<sorun>" → {kimlik, gerekce, metin}. Panel kapalıysa boş."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(adres, timeout=10) as r:
            liste = json.loads(r.read(EN_COK_BOY))
        return {str(x["konu"]): {a: str(x[a]) for a in ("kimlik", "gerekce", "metin")} for x in liste}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def girdi(kuyruk, tur: str, konu: str, temel: str, istek: dict | None) -> str | None:
    """Görevin girdi anahtarı. İstek yoksa temel anahtar; istek üzerine yazılmış yazı, isteği görünmez olunca yeniden yazılmaz.
    None: istek üzerine başlamış ama bitmemiş yazı; istek şu an okunamıyor, bekler."""
    if istek:
        return hashlib.sha256(json.dumps([temel, istek["kimlik"]]).encode()).hexdigest()[:20]
    gorev = kuyruk.get(tur, konu) or {}
    if (gorev.get("result") or {}).get("temel_girdi") != temel:
        return temel
    return gorev["input_key"] if gorev["status"] == "done" else None


def yazara(istek: dict | None) -> dict | None:
    """Yazara giden alanlar (app/makale.py)."""
    return {"editor_istegi": istek["gerekce"][:2000], "editorun_okudugu_yazi": istek["metin"][:9000]} if istek else None
