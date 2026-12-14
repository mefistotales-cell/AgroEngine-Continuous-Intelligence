"""OpenAIRE eski arama ucu (api.openaire.eu/search/publications) yayın üstverisi ve sayım.

Çalışan uç budur (14 Aralık 2026): GET, format=json. Graph v1 yolu (api.openaire.eu/graph/v1/researchProducts) GET'e 405 verir;
api.graph.openaire.eu ana makinesinin robots.txt'i okunamadığından (TLS kopması) kapıdan geçmez; ikisi de kullanılmaz.
Yalnız üstveri: kimlik, başlık, yıl, yayıncı, erişim hakkı, lisans (örnek varsa), DOI, adres, atıf. Yazar adları (creator),
e-posta ve tam metin bağlantısı alınmaz. Lisans yoksa 'lisans_belirsiz'. Sayım: 'total' (size=1).
Hız ≥1 sn, Retry-After ve robots KibarIstemci ile korunur. Aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "api.openaire.eu"
LISANS_BELIRSIZ = "lisans_belirsiz"
BOYUT_UST = 100
ALANLAR = ("kimlik", "baslik", "yil", "yayinci", "erisim", "lisans", "lisans_durumu", "doi", "adres", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})},
                        robots_fetch=robots_fetch or varsayilan_robots_fetch())


def _duz(s, ust=None):
    s = " ".join(str(s or "").split())
    return s[:ust] if ust else s


def url_kur(sorgu, sayfa=1, boyut=25):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"keywords": str(sorgu).strip(), "format": "json", "size": min(int(boyut), BOYUT_UST), "page": int(sayfa)}
    return f"https://{HOST}/search/publications?" + urllib.parse.urlencode(q)


def _liste(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def _deger(x):
    if isinstance(x, dict):
        return _duz(x.get("$"))
    return _duz(x)


def kayit(ogeler):
    """Arama sonucu → üstveri satırı. Başlıksız öğe None. Yazar alanı okunmaz."""
    try:
        r = ogeler["metadata"]["oaf:entity"]["oaf:result"]
        kimlik = _deger(((ogeler.get("header") or {}).get("dri:objIdentifier")))
    except (KeyError, TypeError, AttributeError):
        return None
    basliklar = _liste(r.get("title"))
    ana = next((b for b in basliklar if isinstance(b, dict) and b.get("@classid") == "main title"), basliklar[0] if basliklar else None)
    baslik = _deger(ana)
    if not baslik:
        return None
    doi = None
    for p in _liste(r.get("pid")):
        if isinstance(p, dict) and str(p.get("@classid", "")).lower() == "doi" and _deger(p):
            doi = _deger(p).lower()
            break
    lisans, sayfa_adresi = None, None
    for inst in _liste((r.get("children") or {}).get("instance")):
        if not isinstance(inst, dict):
            continue
        if doi is None:
            for a in _liste(inst.get("alternateidentifier")):
                if isinstance(a, dict) and str(a.get("@classid", "")).lower() == "doi" and _deger(a):
                    doi = _deger(a).lower()
                    break
        if sayfa_adresi is None:
            sayfa_adresi = _deger(inst.get("url")) or None
        lic = inst.get("license") or inst.get("licence")
        lisans = (_duz(lic.get("@classname") or lic.get("@classid") or lic.get("$")) if isinstance(lic, dict) else _duz(lic)) or None
        if lisans:
            break
    yil = _deger(r.get("dateofacceptance"))[:4]
    yayinci = _deger(r.get("publisher")) or None
    erisim = ((r.get("bestaccessright") or {}).get("@classid")) if isinstance(r.get("bestaccessright"), dict) else None
    adres = f"https://doi.org/{doi}" if doi else sayfa_adresi
    return {"kimlik": kimlik or None, "baslik": baslik, "yil": int(yil) if yil.isdigit() else None, "yayinci": yayinci, "erisim": erisim,
            "lisans": lisans or LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if lisans else LISANS_BELIRSIZ, "doi": doi, "adres": adres,
            "atif": f"{yayinci or 'Yayıncı belirtilmemiş'} ({yil or 's.t.'}) {baslik}. OpenAIRE. " + (adres or "adres yok")}


def _toplam(veri):
    t = (((veri.get("response") or {}).get("header") or {}).get("total"))
    try:
        return int(_deger(t))
    except (TypeError, ValueError):
        return None


def ara(sorgu, istemci=None, en_cok_sayfa=1, boyut=25):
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
        toplam = _toplam(veri) if _toplam(veri) is not None else toplam
        ogeler = _liste((((veri.get("response") or {}).get("results") or {}).get("result")))
        for o in ogeler:
            k = kayit(o)
            if k and (k["kimlik"] or k["baslik"]) not in gorulen:
                gorulen.add(k["kimlik"] or k["baslik"])
                sonuc.append(k)
        if len(ogeler) < min(int(boyut), BOYUT_UST):
            break
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata,
            "lisans_belirsiz": sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ), "kaynak": "OpenAIRE search/publications (üstveri)",
            "uyari": "Aday üstveri; tam metin indirilmedi, doğrulanmadı."}


def sayim(sorgu, istemci=None):
    """Yayın sayısı ('total'); kayıt döndürmez."""
    r = ara(sorgu, istemci, en_cok_sayfa=1, boyut=1)
    return {"sorgu": str(sorgu), "yayin": r["toplam"], "hata": r["hata"]}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="OpenAIRE yayın üstverisi ve sayım")
    p.add_argument("sorgu")
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps(ara(a.sorgu, en_cok_sayfa=a.sayfa), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
