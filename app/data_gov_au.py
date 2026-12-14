"""data.gov.au (CKAN) veri seti üstverisi.

CKAN package_search uçu belgelidir ve robots.txt'te yasak değildir. Yalnız üstveri: başlık, kuruluş, lisans, açıklama (300 karakter),
değişiklik tarihi, adres, atıf. Yazar ve bakımcı alanları (kişi adı, e-posta) alınmaz. Lisans 'notspecified' ya da boşsa
'lisans_belirsiz' işaretlenir, doğrulanmış sayılmaz. Kısaltma ("GRDC") eşleşmez; kurumun tam adı kullanılır.
Hız ≥1 sn, Retry-After ve robots KibarIstemci ile korunur. Aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "data.gov.au"
LISANS_BELIRSIZ = "lisans_belirsiz"
VARSAYILAN_SORGU = "Grains Research and Development Corporation"
BOYUT_UST = 50
ALANLAR = ("kimlik", "ad", "baslik", "kurulus", "lisans", "lisans_durumu", "aciklama", "degisiklik", "adres", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})},
                        robots_fetch=robots_fetch or varsayilan_robots_fetch())


def _duz(s, ust=None):
    s = " ".join(str(s or "").split())
    return s[:ust] if ust else s


def url_kur(sorgu=VARSAYILAN_SORGU, ofset=0, boyut=25):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"q": str(sorgu).strip(), "rows": min(int(boyut), BOYUT_UST), "start": int(ofset)}
    return f"https://{HOST}/data/api/3/action/package_search?" + urllib.parse.urlencode(q)


def kayit(p):
    p = p or {}
    baslik, ad = _duz(p.get("title")), _duz(p.get("name"))
    if not baslik or not ad:
        return None
    lic = _duz(p.get("license_title") or p.get("license_id"))
    belli = bool(lic) and lic.lower() not in ("notspecified", "not specified", "other", "unknown")
    org = p.get("organization") or {}
    kurulus = _duz(org.get("title")) or None
    yil = (p.get("metadata_modified") or "")[:4]
    adres = f"https://{HOST}/data/dataset/{ad}"
    return {"kimlik": p.get("id"), "ad": ad, "baslik": baslik, "kurulus": kurulus,
            "lisans": lic if belli else LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if belli else LISANS_BELIRSIZ,
            "aciklama": _duz(p.get("notes"), 300) or None, "degisiklik": (p.get("metadata_modified") or "")[:10] or None,
            "adres": adres, "atif": f"{kurulus or 'Kuruluş belirtilmemiş'} ({yil or 's.t.'}) {baslik}. data.gov.au. {adres}"}


def ara(sorgu=VARSAYILAN_SORGU, istemci=None, en_cok_sayfa=1, boyut=25):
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
        if not veri.get("success"):
            hata = "success=false"
            break
        sayfa += 1
        r = veri.get("result") or {}
        toplam = r.get("count", toplam)
        ogeler = r.get("results") or []
        for o in ogeler:
            k = kayit(o)
            if k and k["kimlik"] not in gorulen:
                gorulen.add(k["kimlik"])
                sonuc.append(k)
        if len(ogeler) < min(int(boyut), BOYUT_UST):
            break
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata,
            "lisans_belirsiz": sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ), "kaynak": "data.gov.au CKAN package_search",
            "uyari": "Aday üstveri; doğrulanmış sayılmaz."}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="data.gov.au veri seti üstverisi")
    p.add_argument("sorgu", nargs="?", default=VARSAYILAN_SORGU)
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps(ara(a.sorgu, en_cok_sayfa=a.sayfa), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
