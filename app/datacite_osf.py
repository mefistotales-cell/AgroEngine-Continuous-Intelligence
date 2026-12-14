"""DataCite REST API üzerinden OSF kayıtlarının üstverisi (DOI öneki 10.17605).

Neden bu yol: api.osf.io robots.txt ile tümü yasak; osf.io sayfaları betikle yüklenir. DataCite üstverisi CC0'dır ve
toplu okumaya açıktır (support.datacite.org "Harvesting DataCite DOI Metadata", 14 Aralık 2026). Yalnız üstveri okunur:
DOI, başlık, tür, yayın yılı, yayıncı, konu etiketleri, lisans etiketi, kayıt adresi. Dosya ve tam içerik okunmaz;
yazar adları alınmaz (kişisel veri). Hız: ana bilgisayar başına ≥1 sn (DataCite sınırı kimliksiz 500 istek/5 dk);
robots.txt ve Retry-After KibarIstemci ile korunur. Bu modül kayıt değil aday üretir; hazineye ya da siteye yazmaz.
"""
import json
import urllib.parse

from app.dis_kaynak_erisim import ErisimHatasi, KibarIstemci, ayar, varsayilan_robots_fetch

V2_KATMAN = "Kaynak keşfi"  # motor envanteri (V2 §12) katmanı
HOST = "api.datacite.org"
OSF_ONEKI = "10.17605"
SAYFA_BOYUT_UST = 100
ALANLAR = ("doi", "baslik", "tur", "yil", "yayinci", "konular", "lisans", "adres")


def _istemci(istemci=None, aralik=None, robots_fetch=None):
    if istemci is not None:
        return istemci
    cfg_aralik = (ayar().get("aralik_sn") or {})
    return KibarIstemci(aralik={HOST: 1.0, **cfg_aralik, **(aralik or {})}, robots_fetch=robots_fetch or varsayilan_robots_fetch())


def url_kur(sorgu, sayfa=1, boyut=25, oneki=OSF_ONEKI):
    if not sorgu or not str(sorgu).strip():
        raise ValueError("sorgu boş")
    q = {"prefix": oneki, "query": str(sorgu).strip(), "page[size]": min(int(boyut), SAYFA_BOYUT_UST), "page[number]": int(sayfa)}
    return f"https://{HOST}/dois?" + urllib.parse.urlencode(q, safe="[]:")


def kayit(ogeler):
    """DataCite 'data' öğesi → üstveri satırı. Önek dışı, DOI'siz ya da başlıksız öğe None (sayılmaz)."""
    a = (ogeler or {}).get("attributes") or {}
    doi = str(a.get("doi") or "").strip().lower()
    basliklar = [t.get("title") for t in a.get("titles") or [] if isinstance(t, dict) and t.get("title")]
    if not doi.startswith(OSF_ONEKI + "/") or not basliklar:
        return None
    tur = ((a.get("types") or {}).get("resourceTypeGeneral")) or None
    haklar = [r.get("rights") or r.get("rightsIdentifier") for r in a.get("rightsList") or [] if isinstance(r, dict)]
    return {
        "doi": doi,
        "baslik": " ".join(str(basliklar[0]).split()),
        "tur": tur,
        "yil": a.get("publicationYear"),
        "yayinci": a.get("publisher") if isinstance(a.get("publisher"), str) else (a.get("publisher") or {}).get("name"),
        "konular": sorted({s.get("subject") for s in a.get("subjects") or [] if isinstance(s, dict) and s.get("subject")})[:10],
        "lisans": next((h for h in haklar if h), None),
        "adres": a.get("url") or f"https://doi.org/{doi}",
    }


def ara(sorgu, istemci=None, en_cok_sayfa=2, boyut=25):
    """Sorguya uyan OSF kayıtlarının üstverisi. DOI ile tekilleştirilir. Hata olursa o ana kadarki sonuç + hata metni."""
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
        toplam = (veri.get("meta") or {}).get("total", toplam)
        ogeler = veri.get("data") or []
        for o in ogeler:
            k = kayit(o)
            if k and k["doi"] not in gorulen:
                gorulen.add(k["doi"])
                sonuc.append(k)
        if len(ogeler) < min(int(boyut), SAYFA_BOYUT_UST):
            break
    return {"kayitlar": sonuc, "toplam": toplam, "sayfa": sayfa, "hata": hata, "kaynak": "DataCite REST (CC0 üstveri)",
            "uyari": "Aday üstveri; içerik ve bulgu doğrulanmadı."}


if __name__ == "__main__":
    import argparse

    from app import robots_gate
    from app.dis_kaynak_erisim import _ac

    p = argparse.ArgumentParser(description="OSF üstverisi (DataCite); yalnız okur")
    p.add_argument("sorgu")
    p.add_argument("--sayfa", type=int, default=2)
    a = p.parse_args()

    def rf(u):
        return _ac(__import__("urllib.request").request.Request(u, headers={"User-Agent": "AgroEngineResearch"}), 30)[2]

    r = ara(a.sorgu, KibarIstemci(aralik={HOST: 1.0}, robots_fetch=rf), en_cok_sayfa=a.sayfa)
    print(json.dumps({"toplam": r["toplam"], "kayit": len(r["kayitlar"]), "sayfa": r["sayfa"], "hata": r["hata"],
                      "ornek": r["kayitlar"][:3]}, ensure_ascii=False, indent=1))
