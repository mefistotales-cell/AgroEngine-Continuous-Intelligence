"""Haftalık hedef tazeleme (editör isteği, 13 Aralık 2026): hedef listelerinin resmî kaynaklarını haftada bir yeniden çeker,
depodaki listelerle karşılaştırır ve değişikliği raporlar. Liste dosyalarına yazmaz: değişiklik editör onaylı PR ile girer.

- Ziraat odaları: TZOB "Ziraat Odaları İletişim Bilgileri" sayfası (WordPress herkese açık sayfa içeriği). Yalnız il ve
  ilçe okunur; telefon, e-posta ve adres alınmaz. Rapor: güncel oda sayısı, listede olmayan (yeni) ve sayfadan kalkmış odalar.
- Ticaret borsaları: TOBB "İl bazında oda/borsa arama" sayfası, 81 il (il adları ziraat odaları listesinden; borsa
  hedefleri ilçe adı taşıyabilir: Polatlı, Kızıltepe). İstekler arasında bekleme; bağlantı kesilirse bir kez yeniden
  denenir, olmazsa il atlanır ve raporda hata olarak görünür. Rapor: her borsanın resmî web adresi ve
  sunucu keşfi adaylarındaki adresle uyuşup uyuşmadığı.

Her istek robots kapısından (app/robots_gate.py) ve TLS doğrulamasından (app/tls.py) geçer. Sonuç
`<cikti>/hedef-tazeleme.json`; sunucu paketiyle GitHub'a gelir (`server-status.json` → `hedef_tazeleme`).

Kullanım (sunucu döngüsü): python -m app.hedef_tazeleme CIKTI --son DURUM/hedef-tazeleme-son.json
"""
import argparse
import html
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

V2_KATMAN = "Kaynak keşfi"
KOK = Path(__file__).resolve().parents[1]
AGENT = "AgroEngineResearch"
ARALIK_GUN = 7
TZOB_SAYFA = "https://www.tzob.org.tr/ziraat-odalari-iletisim-bilgileri/"
TZOB_API = "https://www.tzob.org.tr/wp-json/wp/v2/pages?slug=ziraat-odalari-iletisim-bilgileri&_fields=content,modified"
TZOB_HOSTS = {"www.tzob.org.tr", "tzob.org.tr"}
TOBB_ARAMA = "https://www.tobb.org.tr/Sayfalar/IlBazindaOdaBorsaArama.php?"
TOBB_HOSTS = {"www.tobb.org.tr", "tobb.org.tr"}
BEKLE_SN = 3
# Her oda: rowspan'lı il ve ilçe hücreleri, ardından "Telefon" hücresi (iletişim hücreleri okunmaz)
_ODA = re.compile(r"<td[^>]*rowspan[^>]*>\s*([^<]{2,30}?)\s*</td>\s*<td[^>]*rowspan[^>]*>\s*([^<]{2,40}?)\s*</td>\s*"
                  r"<td[^>]*>\s*Telefon\s*</td>", re.I)
_BORSA = re.compile(r"([A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ .()-]*TİCARET BORSASI)(.*?)(?=[A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ .()-]*(?:TİCARET BORSASI|ODASI)|$)")
_UST = str.maketrans({"i": "İ", "ı": "I"})


def _duz(v):
    return html.unescape(re.sub(r"\s+", " ", v)).strip()


def odalari_ayristir(icerik):
    """TZOB sayfa HTML'i → [(il, ilçe)], sayfadaki sırayla, tekil."""
    gor, out = set(), []
    for il, ilce in _ODA.findall(icerik):
        k = (_duz(il), _duz(ilce))
        if k not in gor:
            gor.add(k)
            out.append(k)
    return out


def borsalari_ayristir(icerik):
    """TOBB il sayfası HTML'i → {BORSA ADI: web alanı, yazıldığı gibi (bozuk olabilir) ya da None}."""
    duz = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " | ", icerik)))
    out = {}
    for ad, govde in _BORSA.findall(duz):
        w = re.search(r"WEB : \|[ |]*(\S+)", govde)
        web = w.group(1).strip(" |") if w else None
        out[ad.strip(" |")] = web if web and web not in ("E-Posta", ":") else None
    return out


def _host(u):
    u = re.sub(r"^https?:/+", "", str(u or "").strip().lower())
    return u.split("/")[0].removeprefix("www.")


def _get(url, hosts, opener=None):
    from app import robots_gate
    from app.cost_discovery import _get_once
    if not robots_gate.allowed(url, AGENT, lambda u: _get_once(u, robots_gate.hosts_with_aliases(hosts), opener)):
        raise PermissionError("robots.txt izin vermiyor")
    return _get_once(url, hosts, opener)


def ziraat_odalari(liste, opener=None):
    veri = json.loads(_get(TZOB_API, TZOB_HOSTS, opener))
    guncel = odalari_ayristir(veri[0]["content"]["rendered"])
    if len(guncel) < 500:
        raise ValueError(f"beklenenden az oda ({len(guncel)}): sayfa biçimi değişmiş olabilir")
    eski = {(o["il"], o["ilce"]) for o in (liste or {}).get("odalar", [])}
    yeni = set(guncel)
    return {"kaynak": TZOB_SAYFA, "sayfa_guncelleme": veri[0].get("modified"), "oda": len(guncel),
            "il": len({il for il, _ in guncel}), "listede": len(eski),
            "yeni": [f"{il} {ilce}" for il, ilce in guncel if (il, ilce) not in eski],
            "kaldirilan": sorted(f"{il} {ilce}" for il, ilce in eski - yeni)}


def _ust(v):
    return v.translate(_UST).upper()


def borsalar(hedef, adaylar, iller, opener=None, bekle=BEKLE_SN):
    """Hedefteki borsaların TOBB'daki resmî web adresi; sunucu keşfi adaylarındaki adresle karşılaştırma.
    Durum: uyusuyor | aday_farkli | aday_yok | web_yok | tobb_listesinde_yok | eksik_okuma (bazı iller okunamadı)."""
    aday = {a["name"]: a["homepage"] for a in (adaylar or {}).get("adaylar", []) if a.get("kategori") == "borsa"}
    hedef_ad = [s["ad"] for s in (hedef or {}).get("kaynaklar", []) if s.get("kategori") == "borsa"]
    tobb, hatalar = {}, {}
    for i, il in enumerate(sorted(set(iller))):
        for deneme in range(2):
            if bekle and (i or deneme):
                time.sleep(bekle * (1 + 2 * deneme))
            try:
                ham = _get(TOBB_ARAMA + urllib.parse.urlencode({"combobox": _ust(il)}), TOBB_HOSTS, opener)
                tobb.update(borsalari_ayristir(ham.decode("utf-8", "replace")))
                hatalar.pop(il, None)
                break
            except Exception as e:  # noqa: BLE001
                hatalar[il] = f"{type(e).__name__}: {str(e)[:120]}"
    out = {}
    for ad in hedef_ad:
        anahtar = _ust(ad)
        if anahtar not in tobb:
            durum = "eksik_okuma" if hatalar else "tobb_listesinde_yok"
        elif not tobb[anahtar] or not re.match(r"https?://[\w-]+(\.[\w-]+)+(/|$)", tobb[anahtar]):
            durum = "web_yok"                                       # boş ya da bozuk yazılmış (ham değer raporda)
        elif ad not in aday:
            durum = "aday_yok"
        else:
            durum = "uyusuyor" if _host(aday[ad]) == _host(tobb[anahtar]) else "aday_farkli"
        out[ad] = {"tobb_web": tobb.get(anahtar), "aday": aday.get(ad), "durum": durum}
    return {"kaynak": TOBB_ARAMA.rstrip("?"), "il": len(set(iller)), "borsalar": out, "hatalar": hatalar}


def run(cikti, opener=None, bekle=BEKLE_SN, simdi=None):
    simdi = simdi or datetime.now(timezone.utc)
    oku = lambda ad: json.loads((KOK / "config" / ad).read_text(encoding="utf-8"))  # noqa: E731
    rapor = {"uretildi": simdi.isoformat(timespec="seconds")}
    odalar = oku("ziraat_odalari.json")
    iller = [o["il"] for o in odalar["odalar"]]
    for ad, is_ in (("ziraat_odalari", lambda: ziraat_odalari(odalar, opener)),
                    ("borsalar", lambda: borsalar(oku("turkiye_250.json"), oku("kaynak_adaylari.json"), iller, opener, bekle))):
        try:
            rapor[ad] = is_()
        except Exception as e:  # noqa: BLE001
            rapor[ad] = {"hata": f"{type(e).__name__}: {str(e)[:200]}"}
    Path(cikti).mkdir(parents=True, exist_ok=True)
    (Path(cikti) / "hedef-tazeleme.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1))
    oz = rapor.get("ziraat_odalari", {})
    print("HEDEF_TAZELEME " + json.dumps({"oda": oz.get("oda"), "yeni": len(oz.get("yeni", [])),
                                           "kaldirilan": len(oz.get("kaldirilan", [])),
                                           "borsa_hata": len(rapor.get("borsalar", {}).get("hatalar", {}))}, ensure_ascii=False))
    return rapor


def zamani_geldi(son_dosya, simdi=None):
    simdi = simdi or datetime.now(timezone.utc)
    try:
        son = datetime.fromisoformat(json.loads(Path(son_dosya).read_text())["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return simdi - son >= timedelta(days=ARALIK_GUN)


def main(argv=None, simdi=None):
    from app.kaynak_kesfi import damgala
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cikti")
    ap.add_argument("--son", help="son çalışma damgası; verilirse en çok haftada bir çalışır")
    x = ap.parse_args(argv)
    if x.son and not zamani_geldi(x.son, simdi):
        print(json.dumps({"atlandi": f"son tazeleme {ARALIK_GUN} günden yeni"}, ensure_ascii=False))
        return None
    rapor = run(x.cikti, simdi=simdi)
    if x.son and "hata" not in rapor.get("ziraat_odalari", {}):
        damgala(x.son, simdi)
    return rapor


if __name__ == "__main__":
    main()
