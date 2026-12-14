"""Research Data Australia (researchdata.edu.au) kayıt üstverisi: /api/registry/records.

Bulgu (14 Aralık 2026): 'query' parametresi süzmez (ilk 10 kayıt aynı gelir); 'title' ve 'class' parametreleri süzer.
robots.txt yalnız /cgi-bin/, /etc/, /engine/, /registry/, /view/ yollarını yasaklar; /api/registry/ yasak değildir.
Bu uç lisans ya da atıf alanı vermez: lisans her kayıtta 'lisans_belirsiz', atıf kayıtta bulunan alanlardan kurulur ve
doğrulanmış sayılmaz. Alınan: kayıt no, anahtar, sınıf, tür, başlık, veri sağlayıcı grup, tarihler. record_owner alanı alınmaz.
Hız ≥1 sn, Retry-After ve robots KibarIstemci ile korunur. Aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "researchdata.edu.au"
LISANS_BELIRSIZ = "lisans_belirsiz"
SINIFLAR = ("collection", "activity", "party", "service")
ALANLAR = ("kayit_no", "anahtar", "sinif", "tur", "baslik", "saglayici", "durum", "olusturma", "degisiklik", "lisans",
           "lisans_durumu", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})},
                        robots_fetch=robots_fetch or varsayilan_robots_fetch())


def _duz(s, ust=None):
    s = " ".join(str(s or "").split())
    return s[:ust] if ust else s


def url_kur(baslik, sinif="collection", boyut=10):
    if not baslik or not str(baslik).strip():
        raise ValueError("başlık sorgusu boş")
    if sinif not in SINIFLAR:
        raise ValueError("sınıf geçersiz")
    q = {"title": str(baslik).strip(), "class": sinif, "limit": int(boyut)}
    return f"https://{HOST}/api/registry/records?" + urllib.parse.urlencode(q)


def kayit(o):
    o = o or {}
    baslik, no = _duz(o.get("title")), o.get("registry_object_id")
    if not baslik or no is None or o.get("deleted_at"):
        return None
    yil = str(o.get("modified_at") or "")[:4]
    saglayici = _duz(o.get("group")) or None
    return {"kayit_no": no, "anahtar": o.get("key"), "sinif": o.get("class"), "tur": o.get("type"), "baslik": baslik,
            "saglayici": saglayici, "durum": o.get("status"), "olusturma": str(o.get("created_at") or "")[:10] or None,
            "degisiklik": str(o.get("modified_at") or "")[:10] or None, "lisans": LISANS_BELIRSIZ, "lisans_durumu": LISANS_BELIRSIZ,
            "atif": f"{saglayici or 'Sağlayıcı belirtilmemiş'} ({yil or 's.t.'}) {baslik}. Research Data Australia (kayıt {no})."}


def ara(baslik, sinif="collection", istemci=None, boyut=10):
    ist = _istemci(istemci)
    sonuc, gorulen, hata = [], set(), None
    try:
        veri = json.loads(ist.getir(url_kur(baslik, sinif, boyut)))
        if not isinstance(veri, list):
            raise ValueError
    except ErisimHatasi as e:
        veri, hata = [], str(e)[:200]
    except ValueError:
        veri, hata = [], "yanıt liste değil"
    for o in veri:
        k = kayit(o)
        if k and k["kayit_no"] not in gorulen:
            gorulen.add(k["kayit_no"])
            sonuc.append(k)
    return {"kayitlar": sonuc, "toplam": None, "hata": hata, "lisans_belirsiz": len(sonuc),
            "kaynak": "Research Data Australia /api/registry/records (lisans alanı sunmaz)",
            "uyari": "Aday üstveri; lisans ve içerik doğrulanmadı."}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Research Data Australia kayıt üstverisi")
    p.add_argument("baslik")
    p.add_argument("--sinif", default="collection")
    a = p.parse_args(argv)
    print(json.dumps(ara(a.baslik, a.sinif), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
