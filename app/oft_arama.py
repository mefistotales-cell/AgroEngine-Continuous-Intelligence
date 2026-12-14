"""Online Farm Trials (farmtrials.com.au) arama sayfalarından deneme üstverisi.

Koşullar (www.farmtrials.com.au/terms-of-use, 14 Aralık 2026): site kendini "open and free access" diye tanımlar, otomatik
erişimi yasaklamaz; istenenler: siteyi aksatmamak, her denemenin lisansına uymak (çoğu Creative Commons) ve kaynak göstermek.
robots.txt: /admin, /error, /utils ve /*export.php yasak (Crawl-delay 1). trial_data_explorer.php 403 verir ve hiç çağrılmaz.
Okunan yer yalnız /Advanced-Search arama sayfasıdır (aynı sayfa deneme künyelerini listeler).
Alınan alanlar: başlık, ürün/bitki etiketi, yıl, yer, katkıcı kurum, lisans, adres, sitenin verdiği atıf biçimi.
Alınmayan: araştırmacı adları ve e-posta (kişisel veri), dosya ve ek, deneme sonuç verisi. Lisansı belli olmayan kayıt
"lisans_belirsiz" işaretlenir ve doğrulanmış sayılmaz. Bu modül aday üretir; hazineye ya da siteye yazmaz.
Hız: ≥1 sn (KibarIstemci), Retry-After ve robots.txt korunur.
"""
import html as _html
import re
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "www.farmtrials.com.au"
ARAMA_YOLU = "/Advanced-Search"
IZINLI_KOK = "https://www.farmtrials.com.au/"
SAYFA_BOYUT = 25
LISANS_BELIRSIZ = "lisans_belirsiz"
KAYNAK_ADI = "Online Farm Trials"
_SATIR = '<div class="row trial_project_row trial_project_row_">'
_ALANLAR = ("deneme_no", "baslik", "urun", "yil", "yer", "kurumlar", "fonlayanlar", "lisans", "lisans_durumu", "adres", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})}, robots_fetch=robots_fetch or varsayilan_robots_fetch())


def url_kur(sorgu, ofset=0, boyut=SAYFA_BOYUT):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"action": "search", "query": str(sorgu).strip(), "typo_tolerance": "false", "sort_order": "year_desc",
         "offset": int(ofset), "num_recs": int(boyut)}
    return f"https://{HOST}{ARAMA_YOLU}?" + urllib.parse.urlencode(q)


def _duz(s):
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", s or "")).split())


def _lisans(satir):
    for alt in re.findall(r'<img[^>]+src="[^"]*/images/(?:cc[^"/]*|licen[^"/]*)\.(?:png|svg|jpg)"[^>]*alt="([^"]+)"', satir):
        if alt.strip():
            return _duz(alt)
    for alt in re.findall(r'<img[^>]+alt="((?:CC|Creative Commons)[^"]*)"', satir):
        return _duz(alt)
    return None


def _kurumlar(satir):
    """organisation-logos bloğu: ilk sütun araştırma kuruluşları, 'divider' sütunu fon verenler."""
    bolum = satir.split('<div class="organisation-logos row">')
    arastirma, fon = [], []
    if len(bolum) >= 3:
        govde = bolum[2]
        sol, _, sag = govde.partition('divider"')
        arastirma = [_duz(t) for t in re.findall(r'<a title="([^"]+)"', sol)]
        fon = [_duz(t) for t in re.findall(r'<a title="([^"]+)"', sag)]
    sirali = lambda l: list(dict.fromkeys(x for x in l if x))
    return sirali(arastirma), sirali(fon)


def atif(kurumlar, yil, baslik, deneme_no):
    """Sitenin 'Citations' bölümündeki deneme atıf biçimi (14 Aralık 2026)."""
    katkici = "; ".join(kurumlar) if kurumlar else "Katkıcı kurum belirtilmemiş"
    return (f"{katkici} ({yil or 's.t.'}) {baslik}. Online Farm Trials. Federation University Australia & GRDC. "
            f"Available at: https://{HOST}/trial/{deneme_no} [report]")


def kayit(satir):
    """Bir deneme satırı (HTML parçası) → üstveri. Deneme adresi ya da başlık yoksa None. Kişi adı alınmaz."""
    m = re.search(r'class="trial_project_heading"\s+href="https://www\.farmtrials\.com\.au/trial/(\d+)"[^>]*>(.*?)</a>', satir, re.S)
    if not m:
        return None
    no, baslik = m.group(1), _duz(m.group(2))
    if not baslik:
        return None
    y = re.search(r'class="trial-year">\s*(\d{4})', satir)
    yil = int(y.group(1)) if y else None
    urun = sorted({_duz(t) for t in re.findall(r'class="label crop-type[^"]*"[^>]*>(.*?)</a>', satir, re.S) if _duz(t)})
    yerler = [_duz(t) for t in re.findall(r'<span class="label label-default">([^<]*,\s*[A-Za-z]{2,3}[^<]*)</span>', satir)]
    yer = next((y_ for y_ in yerler if not re.search(r"\btrials?$", y_)), None)
    kurumlar, fonlayanlar = _kurumlar(satir)
    lisans = _lisans(satir)
    return {
        "deneme_no": no, "baslik": baslik, "urun": urun, "yil": yil, "yer": yer,
        "kurumlar": kurumlar, "fonlayanlar": fonlayanlar,
        "lisans": lisans or LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if lisans else LISANS_BELIRSIZ,
        "adres": f"https://{HOST}/trial/{no}", "atif": atif(kurumlar, yil, baslik, no),
    }


def ayristir(govde):
    """Arama sayfası HTML'si → (kayıtlar, toplam). Toplam sayfadaki 'N trial projects found' ifadesinden."""
    t = re.search(r"([\d,]+)\s+trial projects? found", govde)
    toplam = int(t.group(1).replace(",", "")) if t else None
    parcalar = govde.split(_SATIR)[1:]
    out = [k for k in (kayit(p) for p in parcalar) if k]
    return out, toplam


def ara(sorgu, istemci=None, en_cok_sayfa=1, boyut=SAYFA_BOYUT):
    """Sorguya uyan denemeler. Deneme no ile tekilleştirilir. Hata olursa o ana kadarki sonuç + hata metni."""
    ist = _istemci(istemci)
    sonuc, gorulen, toplam, hata, sayfa = [], set(), None, None, 0
    for n in range(int(en_cok_sayfa)):
        try:
            govde = ist.getir(url_kur(sorgu, n * int(boyut), boyut), kabul="text/html")
        except ErisimHatasi as e:
            hata = str(e)[:200]
            break
        sayfa += 1
        kayitlar, t = ayristir(govde if isinstance(govde, str) else govde.decode("utf-8", "replace"))
        toplam = t if t is not None else toplam
        for k in kayitlar:
            if k["deneme_no"] not in gorulen:
                gorulen.add(k["deneme_no"])
                sonuc.append(k)
        if len(kayitlar) < int(boyut):
            break
    belirsiz = sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ)
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata, "lisans_belirsiz": belirsiz,
            "kaynak": "Online Farm Trials arama sayfası (üstveri; lisans ve atıf kayıtta)",
            "uyari": "Aday üstveri; doğrulanmış sayılmaz. Her kaydın lisansına ve atıf biçimine uyulmalı."}


def main(argv=None):
    import argparse
    import json
    p = argparse.ArgumentParser(description="Online Farm Trials üstveri okuyucusu (yalnız arama sayfası)")
    p.add_argument("sorgu")
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps(ara(a.sorgu, en_cok_sayfa=a.sayfa), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
