"""GBIF (api.gbif.org) veri seti üstverisi ve sayımlar.

GBIF API'si belgelidir (anahtarsız okuma). Yalnız üstveri: veri seti anahtarı, başlık, DOI, tür, yayıncı kuruluş, lisans (CC bağlantısı),
kayıt sayısı, değişiklik tarihi, adres, atıf. Katkıcı kişi adı ve e-posta alınmaz; tür kayıtları ve oluşum kayıtları indirilmez.
Sayım: veri seti ve takson adı sayısı (limit=1, yalnız 'count'). Lisansı belli olmayan kayıt 'lisans_belirsiz'.
Hız ≥1 sn, Retry-After ve robots KibarIstemci ile korunur. Aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "api.gbif.org"
LISANS_BELIRSIZ = "lisans_belirsiz"
BOYUT_UST = 100
ALANLAR = ("anahtar", "baslik", "doi", "tur", "yayinci", "lisans", "lisans_durumu", "kayit_sayisi", "degisiklik", "adres", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})},
                        robots_fetch=robots_fetch or varsayilan_robots_fetch())


def _duz(s, ust=None):
    s = " ".join(str(s or "").split())
    return s[:ust] if ust else s


def url_kur(sorgu, ofset=0, boyut=25, yol="dataset/search"):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"q": str(sorgu).strip(), "limit": min(int(boyut), BOYUT_UST), "offset": int(ofset)}
    return f"https://{HOST}/v1/{yol}?" + urllib.parse.urlencode(q)


def kayit(o):
    o = o or {}
    baslik, anahtar = _duz(o.get("title")), o.get("key")
    if not baslik or not anahtar:
        return None
    lic = _duz(o.get("license"))
    belli = bool(lic) and lic.lower() not in ("unspecified", "unsupported")
    doi = _duz(o.get("doi")) or None
    yayinci = _duz(o.get("publishingOrganizationTitle")) or None
    yil = str(o.get("modified") or "")[:4]
    adres = f"https://www.gbif.org/dataset/{anahtar}"
    atif = f"{yayinci or 'Yayıncı belirtilmemiş'} ({yil or 's.t.'}) {baslik}. GBIF. " + (f"https://doi.org/{doi}" if doi else adres)
    return {"anahtar": anahtar, "baslik": baslik, "doi": doi, "tur": o.get("type"), "yayinci": yayinci,
            "lisans": lic if belli else LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if belli else LISANS_BELIRSIZ,
            "kayit_sayisi": o.get("recordCount"), "degisiklik": str(o.get("modified") or "")[:10] or None, "adres": adres, "atif": atif}


def ara(sorgu, istemci=None, en_cok_sayfa=1, boyut=25):
    ist = _istemci(istemci)
    sonuc, gorulen, toplam, hata, sayfa = [], set(), None, None, 0
    for n in range(int(en_cok_sayfa)):
        try:
            veri = json.loads(ist.getir(url_kur(sorgu, n * int(boyut), boyut)))
        except ErisimHatasi as e:
            hata = str(e)[:200]
            break
        except ValueError:
            hata = "yanıt JSON değil"
            break
        sayfa += 1
        toplam = veri.get("count", toplam)
        for o in veri.get("results") or []:
            k = kayit(o)
            if k and k["anahtar"] not in gorulen:
                gorulen.add(k["anahtar"])
                sonuc.append(k)
        if veri.get("endOfRecords", True):
            break
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata,
            "lisans_belirsiz": sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ), "kaynak": "GBIF dataset/search (üstveri)",
            "uyari": "Aday üstveri; veri seti içeriği indirilmedi, doğrulanmadı."}


def sayim(sorgu, istemci=None):
    """Veri seti ve takson adı sayısı; kayıt dönmez, yalnız 'count' okunur."""
    ist = _istemci(istemci)
    cikti, hatalar = {}, {}
    for ad, yol in (("veri_seti", "dataset/search"), ("takson_adi", "species/search")):
        try:
            cikti[ad] = json.loads(ist.getir(url_kur(sorgu, 0, 1, yol))).get("count")
        except ErisimHatasi as e:
            cikti[ad], hatalar[ad] = None, str(e)[:120]
        except ValueError:
            cikti[ad], hatalar[ad] = None, "yanıt JSON değil"
    return {"sorgu": str(sorgu), "sayim": cikti, "hata": hatalar or None}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="GBIF veri seti üstverisi ve sayımlar")
    p.add_argument("sorgu")
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps({"ara": ara(a.sorgu, en_cok_sayfa=a.sayfa), "sayim": sayim(a.sorgu)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
