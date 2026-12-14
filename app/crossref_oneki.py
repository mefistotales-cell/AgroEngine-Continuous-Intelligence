"""Crossref REST API ile DOI önekine göre yayın üstverisi (ASABE: 10.13031).

Neden: asabe.org TLS el sıkışmasında bağlantıyı kesiyor, elibrary.asabe.org yalnız ücretli ya da girişli içerik veriyor, www.asabe.org
zaman aşımına düşüyor. Crossref üstverisi (başlık, DOI, kaynak, yıl, yayıncı) açık REST API'den okunur; metin ve PDF alınmaz.
Yalnız üstveri: select ile yazar alanı hiç istenmez (kişi adı yok). Lisans Crossref'te yayıncının bildirdiği 'license' bağlantısıdır
(çoğu zaman metin-veri-madenciliği lisansı); yoksa 'lisans_belirsiz'. Atıf: yayıncı (yıl) başlık. kaynak. DOI bağlantısı.
Hız ≥1 sn, Retry-After ve robots KibarIstemci ile korunur. Aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "api.crossref.org"
LISANS_BELIRSIZ = "lisans_belirsiz"
ONEKLER = {"asabe": "10.13031"}
BOYUT_UST = 100
SECIM = "DOI,title,container-title,issued,publisher,license,type,URL"
ALANLAR = ("doi", "baslik", "kaynak", "yil", "yayinci", "tur", "lisans", "lisans_durumu", "adres", "atif")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    return KibarIstemci(aralik={HOST: 1.0, **((ayar().get("aralik_sn") or {})), **(aralik or {})},
                        robots_fetch=robots_fetch or varsayilan_robots_fetch())


def _duz(s):
    return " ".join(str(s or "").split())


def url_kur(oneki, sorgu=None, ofset=0, boyut=25):
    oneki = ONEKLER.get(str(oneki).lower(), str(oneki))
    if not oneki.startswith("10.") or "/" in oneki:
        raise ValueError("DOI öneki geçersiz")
    q = {"filter": "prefix:" + oneki, "rows": min(int(boyut), BOYUT_UST), "offset": int(ofset), "select": SECIM}
    if sorgu and str(sorgu).strip():
        q["query"] = str(sorgu).strip()
    return f"https://{HOST}/works?" + urllib.parse.urlencode(q, safe=":,")


def kayit(o):
    o = o or {}
    doi = _duz(o.get("DOI")).lower()
    baslik = _duz((o.get("title") or [""])[0] if isinstance(o.get("title"), list) else o.get("title"))
    if not doi or not baslik:
        return None
    kap = o.get("container-title")
    kaynak = _duz(kap[0] if isinstance(kap, list) and kap else kap) or None
    try:
        yil = ((o.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    except (IndexError, TypeError):
        yil = None
    yayinci = _duz(o.get("publisher")) or None
    lis = next((_duz(l.get("URL")) for l in (o.get("license") or []) if isinstance(l, dict) and l.get("URL")), None)
    adres = f"https://doi.org/{doi}"
    atif = f"{yayinci or 'Yayıncı belirtilmemiş'} ({yil or 's.t.'}) {baslik}." + (f" {kaynak}." if kaynak else "") + f" {adres}"
    return {"doi": doi, "baslik": baslik, "kaynak": kaynak, "yil": yil, "yayinci": yayinci, "tur": o.get("type"),
            "lisans": lis or LISANS_BELIRSIZ, "lisans_durumu": "belirtilmiş" if lis else LISANS_BELIRSIZ, "adres": adres, "atif": atif}


def ara(oneki, sorgu=None, istemci=None, en_cok_sayfa=1, boyut=25):
    ist = _istemci(istemci)
    sonuc, gorulen, toplam, hata, sayfa = [], set(), None, None, 0
    for n in range(int(en_cok_sayfa)):
        try:
            veri = json.loads(ist.getir(url_kur(oneki, sorgu, n * int(boyut), boyut)))
        except ErisimHatasi as e:
            hata = str(e)[:200]
            break
        except ValueError:
            hata = "yanıt JSON değil"
            break
        sayfa += 1
        msg = veri.get("message") or {}
        toplam = msg.get("total-results", toplam)
        ogeler = msg.get("items") or []
        for o in ogeler:
            k = kayit(o)
            if k and k["doi"] not in gorulen:
                gorulen.add(k["doi"])
                sonuc.append(k)
        if len(ogeler) < min(int(boyut), BOYUT_UST):
            break
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata,
            "lisans_belirsiz": sum(1 for k in sonuc if k["lisans"] == LISANS_BELIRSIZ), "kaynak": "Crossref REST works (üstveri)",
            "uyari": "Aday üstveri; metin indirilmedi, doğrulanmadı."}


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Crossref DOI öneki üstverisi")
    p.add_argument("oneki", help="asabe ya da 10.xxxx")
    p.add_argument("sorgu", nargs="?")
    p.add_argument("--sayfa", type=int, default=1)
    a = p.parse_args(argv)
    print(json.dumps(ara(a.oneki, a.sorgu, en_cok_sayfa=a.sayfa), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
