"""Dış kaynaktan gelen cevabı güvenle okur (23 Aralık 2026, yerel prova bulgusu).

Yayın katalogları arada alanı boş (null), kaydı eksik ya da listesi yerine null olan cevap döndürür. Tek bozuk kayıt, ortak okuyucuyu
kullanan dört motoru aynı döngüde düşürüyordu. Buradaki işlevler yalnız biçimi süzer: bozuk kayıt atlanır, kalanlar okunur. Değer
uydurulmaz ve düzeltilmez. Cevabın bütünü beklenmeyen biçimdeyse karar çağıranındır (`Istemci.json` bunu erişim hatası sayar).
"""
from __future__ import annotations

from urllib.parse import urljoin, urlsplit

V2_KATMAN = "Veri toplama"


def sozluk(x) -> dict:
    """Sözlükse kendisi, değilse boş sözlük."""
    return x if isinstance(x, dict) else {}


def kayitlar(veri, *yol) -> list[dict]:
    """`veri` içinde `yol` izlenerek varılan listenin sözlük olan kayıtları; yol kopuksa ya da liste değilse boş liste."""
    for ad in yol:
        veri = sozluk(veri).get(ad)
    return [x for x in veri if isinstance(x, dict)] if isinstance(veri, list) else []


def birlestir(taban, bag) -> str:
    """Sayfadaki bağlantının tam adresi; adres bozuksa ("//[x", "http://site:kapı/") boş metin. Tek bozuk bağlantı bütün sayfayı düşürmesin."""
    try:
        u = urljoin(taban, bag)
        urlsplit(u).port  # geçersiz kapı numarası yalnız okununca hata verir
        return u
    except ValueError:
        return ""
