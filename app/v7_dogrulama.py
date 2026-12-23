"""V7 sunucu doğrulaması: bulut oturumundan erişilemeyen dış kayıtları sunucuda ölçer (salt okur).

Sunucu ilkesi (13 Aralık 2026): toplama ve doğrulama sunucuda, yayın GitHub'da. Bu modül iki kaydı ölçer:

- **AGROVOC:** `config/v7_gelistirme.json` `maliyet_urunleri` içinde anahtarı olup `config/agrovoc_concepts.json`
  içinde olmayan ürünler, `scripts/agrovoc_build.py` terimleriyle aranır. Bulunan kavram adresi ve Türkçe/İngilizce adı
  rapora yazılır. Kavram dosyası elle değiştirilmez; editör `scripts/agrovoc_build.py` çıktısıyla PR açar.
- **OpenAlex dergileri:** `talimat_dergileri` içinde dergi ağında (Küresel 1000 sayımı) olmayan dergiler, OpenAlex
  kaynak aramasında ad tam eşleşmesiyle aranır: kimlik, ISSN-L, yayıncı, açık erişim. Kayda ekleme insan incelemesiyle.

Çıktı `<out>/v7-dogrulama.json` (küçük; sunucu paketine `son_kesif` ile girer). Haftada bir çalışır (`--son`).
Arşive, yapılandırmaya ve siteye yazmaz; sayı uydurmaz: bulunamayan kayıt `bulunamadi` olarak kalır.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import kayitlar

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
AGENT = "AgroEngineResearch"
OPENALEX = "https://api.openalex.org/sources"
ARALIK_SAAT = 24 * 7
DOSYA = "v7-dogrulama.json"


def _json(ad):
    return json.loads((ROOT / "config" / f"{ad}.json").read_text(encoding="utf-8"))


def _agrovoc_build():
    spec = importlib.util.spec_from_file_location("agrovoc_build", ROOT / "scripts" / "agrovoc_build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _getir(url):
    req = urllib.request.Request(openalex_url(url), headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read(5_000_000))


def eksik_urunler(cfg=None, kavramlar=None):
    """(ürün, anahtar) çiftleri: anahtarı var, kavram dosyasında yok."""
    cfg = cfg or _json("v7_gelistirme")
    kavramlar = set((kavramlar if kavramlar is not None else _json("agrovoc_concepts")).get("concepts", {}))
    return [(u["urun"], u["anahtar"]) for u in cfg["maliyet_urunleri"] if u["anahtar"] and u["anahtar"] not in kavramlar]


def agrovoc_olc(urunler, ab=None, opener=None):
    ab = ab or _agrovoc_build()
    out = []
    for urun, anahtar in urunler:
        terimler = ab.TERMS.get(anahtar)
        if not terimler:
            out.append({"urun": urun, "anahtar": anahtar, "durum": "terim_yok"})
            continue
        try:
            uri = next((u for u in (ab.find(t, opener) for t in terimler) if u), None)
            if not uri:
                out.append({"urun": urun, "anahtar": anahtar, "durum": "bulunamadi", "terimler": terimler})
                continue
            et = ab.labels(uri, opener)
            out.append({"urun": urun, "anahtar": anahtar, "durum": "bulundu", "uri": uri, "id": uri.rsplit("/", 1)[1],
                        "tr": (et.get("tr") or {}).get("pref"), "en": (et.get("en") or {}).get("pref")})
        except Exception as e:  # erişim hatası ölçümdür, sonraki hafta yeniden denenir
            out.append({"urun": urun, "anahtar": anahtar, "durum": "hata", "hata": str(e)[:160]})
    return out


def eksik_dergiler(cfg=None, kayitli=None):
    cfg = cfg or _json("v7_gelistirme")
    if kayitli is None:
        kayitli = {s["name"].casefold() for s in _json("global_sources") if isinstance(s, dict) and s.get("name")}
    return [d for d in cfg["talimat_dergileri"] if d.casefold() not in kayitli]


def dergi_olc(dergiler, getir=None):
    getir = getir or _getir
    out = []
    for ad in dergiler:
        try:
            veri = getir(OPENALEX + "?" + urllib.parse.urlencode({"search": ad, "per-page": 10}))
            es = next((r for r in kayitlar(veri, "results") if (r.get("display_name") or "").casefold() == ad.casefold()), None)
            if not es:
                out.append({"dergi": ad, "durum": "bulunamadi",
                            "ilk_sonuclar": [r.get("display_name") for r in kayitlar(veri, "results")[:3]]})
                continue
            out.append({"dergi": ad, "durum": "bulundu", "openalex": str(es.get("id", "")).rsplit("/", 1)[-1],
                        "issn_l": es.get("issn_l"), "issn": es.get("issn") or [],
                        "yayinci": es.get("host_organization_name"), "acik_erisim": es.get("is_oa"),
                        "anasayfa": es.get("homepage_url")})
        except Exception as e:
            out.append({"dergi": ad, "durum": "hata", "hata": str(e)[:160]})
    return out


def calistir(out, simdi=None, opener=None, getir=None, ab=None):
    simdi = simdi or datetime.now(timezone.utc)
    rapor = {"ts": simdi.strftime("%Y%m%dT%H%M%SZ"), "yayin": False,
             "agrovoc": agrovoc_olc(eksik_urunler(), ab=ab, opener=opener),
             "dergiler": dergi_olc(eksik_dergiler(), getir=getir)}
    rapor["ozet"] = {k: {d: sum(1 for r in rapor[k] if r["durum"] == d) for d in ("bulundu", "bulunamadi", "hata", "terim_yok")}
                     for k in ("agrovoc", "dergiler")}
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / DOSYA).write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rapor


def _zamani_geldi(son, simdi):
    try:
        t = datetime.fromisoformat(json.loads(Path(son).read_text())["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return simdi - t >= timedelta(hours=ARALIK_SAAT)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--son", help="son başarılı ölçüm damgası; haftada bir")
    a = ap.parse_args(argv)
    simdi = datetime.now(timezone.utc)
    if a.son and not _zamani_geldi(a.son, simdi):
        print("V7_DOGRULAMA atlandi (son ölçüm bir haftadan yeni)")
        return 0
    rapor = calistir(a.out, simdi)
    print("V7_DOGRULAMA " + json.dumps(rapor["ozet"], ensure_ascii=False))
    hepsi_hata = all(r["durum"] == "hata" for k in ("agrovoc", "dergiler") for r in rapor[k]) and \
        any(rapor[k] for k in ("agrovoc", "dergiler"))
    if a.son and not hepsi_hata:
        Path(a.son).parent.mkdir(parents=True, exist_ok=True)
        Path(a.son).write_text(json.dumps({"ts": simdi.isoformat(timespec="seconds")}) + "\n")
    return 1 if hepsi_hata else 0


if __name__ == "__main__":
    raise SystemExit(main())
