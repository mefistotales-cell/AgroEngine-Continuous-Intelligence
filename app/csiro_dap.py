"""CSIRO Data Access Portal (data.csiro.au) belgelenmiş REST API'si üzerinden veri koleksiyonu üstverisi.

Neden bu yol: portalın arayüzü betikle yüklenir (sayfa kabuğu boş); önceki envanter bu yüzden 'betik kabuğu' demişti. Ama
/dap/ws/v2/ REST uçları JSON döner. robots.txt (14 Aralık 2026): 'Allow: /dap/ws/v2/' ile bu yol açıkça izinli; veri indirme
uçları (…/data/, downloadzip, downloadtar, downloadfile, mount, data/token) ve /dap/api/v2/ yasak: çağrılmaz. Content-Signal:
search=yes, ai-train=no, use=reference. Bu yüzden kayıtlar yalnız başvuru (bilgi taraması) içindir; model eğitimine girmez.
Alınan alanlar: DOI, başlık, kısa açıklama, lisans adı ve bağlantısı, sitenin verdiği atıf cümlesi, yayın tarihi, tür, alan,
kısıtlı mı, açılış sayfası. Alınmayan: araştırmacı ve katkıcı adları (kişisel veri), dosyalar. Lisansı belli olmayan kayıt
'lisans_belirsiz' işaretlenir ve doğrulanmış sayılmaz. Hız ≥1 sn (KibarIstemci), Retry-After ve robots korunur.
Bu modül aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "data.csiro.au"
YOL = "/dap/ws/v2/collections"
LISANS_BELIRSIZ = "lisans_belirsiz"
SAYFA_BOYUT_UST = 50
ALANLAR = ("doi", "baslik", "aciklama", "lisans", "lisans_durumu", "lisans_adres", "atif", "yayin", "tur", "alan",
           "kisitli", "adres")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})}, robots_fetch=robots_fetch or varsayilan_robots_fetch())


def url_kur(sorgu, sayfa=1, boyut=25):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"q": str(sorgu).strip(), "rpp": min(int(boyut), SAYFA_BOYUT_UST), "p": int(sayfa)}
    return f"https://{HOST}{YOL}.json?" + urllib.parse.urlencode(q)


def _duz(s, ust=None):
    s = " ".join(str(s or "").split())
    return s[:ust] if ust else s


def kayit(ogeler):
    """API koleksiyon öğesi → üstveri satırı. DOI'siz ya da başlıksız öğe None. Kişi adı alınmaz."""
    o = ogeler or {}
    baslik = _duz(o.get("title"))
    doi = _duz(o.get("doi")).lower()
    if not baslik or not doi:
        return None
    lisans = _duz(o.get("licence")) or None
    adres = ((o.get("landingPage") or {}).get("href")) or f"https://doi.org/{doi}"
    return {
        "doi": doi, "baslik": baslik, "aciklama": _duz(o.get("description"), 300) or None,
        "lisans": lisans or LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if lisans else LISANS_BELIRSIZ,
        "lisans_adres": ((o.get("licenceLink") or {}).get("href")) if lisans else None,
        "atif": _duz(o.get("attributionStatement")) or None,
        "yayin": (o.get("published") or "")[:10] or None, "tur": o.get("collectionType"), "alan": o.get("domainType"),
        "kisitli": str(o.get("dataRestricted")).upper() == "TRUE", "adres": adres,
    }


def ara(sorgu, istemci=None, en_cok_sayfa=1, boyut=25):
    """Sorguya uyan koleksiyonlar. DOI ile tekilleştirilir. Hata olursa o ana kadarki sonuç + hata metni."""
    ist = _istemci(istemci)
    sonuc, gorulen, toplam, hata, sayfa = [], set(), None, None, 0
    for n in range(1, int(en_cok_sayfa) + 1):
        try:
            veri = json.loads(ist.getir(url_kur(sorgu, n, boyut)))
        except ErisimHatasi as e:
            hata = str(e)[:200]
            break
        except ValueError:
            hata = "yanıt JSON değil"
            break
        sayfa += 1
        if veri.get("totalResults") is not None:
            try:
                toplam = int(veri["totalResults"])
            except (TypeError, ValueError):
                pass
        ogeler = veri.get("dataCollections") or []
        for o in ogeler:
            k = kayit(o)
            if k and k["doi"] not in gorulen:
                gorulen.add(k["doi"])
                sonuc.append(k)
        if len(ogeler) < min(int(boyut), SAYFA_BOYUT_UST) or not (veri.get("next") or {}).get("href"):
            break
    belirsiz = sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ)
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata, "lisans_belirsiz": belirsiz,
            "kaynak": "CSIRO DAP REST v2 (üstveri; lisans ve atıf kayıtta)",
            "uyari": "Aday üstveri; doğrulanmış sayılmaz. Content-Signal ai-train=no: model eğitimine girmez, yalnız başvuru."}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="CSIRO DAP koleksiyon üstverisi (yalnız /dap/ws/v2/collections)")
    p.add_argument("sorgu")
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps(ara(a.sorgu, en_cok_sayfa=a.sayfa), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
