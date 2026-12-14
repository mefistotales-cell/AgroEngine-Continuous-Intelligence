"""Ziraat odaları ek hedef listesi (editör isteği, 13 Aralık 2026): TZOB'un "Ziraat Odaları İletişim Bilgileri" sayfasından
il ve ilçe adları → config/ziraat_odalari.json.

Kaynak: https://www.tzob.org.tr/ziraat-odalari-iletisim-bilgileri/ (WordPress herkese açık sayfa içeriği,
/wp-json/wp/v2/pages?slug=...; robots.txt yalnız /wp-admin/ yasak). Yalnız il ve ilçe alınır: telefon, faks, e-posta ve
adres gibi iletişim bilgileri listeye yazılmaz (gereksiz veri toplanmaz). Liste elle düzenlenmez; bu betikle yenilenir.
Mevcut listedeki `kayit`/`kanal` eşlemeleri korunur.

Kullanım: python scripts/ziraat_odalari_listesi.py [--html KAYDEDILMIS_SAYFA.html]
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
HEDEF = KOK / "config/ziraat_odalari.json"
SAYFA = "https://www.tzob.org.tr/ziraat-odalari-iletisim-bilgileri/"
sys.path.insert(0, str(KOK))
from app.hedef_tazeleme import TZOB_API as API, TZOB_HOSTS, odalari_ayristir as ayristir  # noqa: E402


def liste(satirlar, guncelleme, onceki=None):
    eski = {(o["il"], o["ilce"]): o for o in (onceki or {}).get("odalar", [])}
    odalar = []
    for il, ilce in satirlar:
        o = eski.get((il, ilce), {})
        odalar.append({"ad": f"{il} {ilce} Ziraat Odası", "il": il, "ilce": ilce,
                       "kayit": o.get("kayit", []), "kanal": o.get("kanal", [])})
    return {"aciklama": "Ziraat odaları ek hedef listesi (editör isteği, 13 Aralık 2026): Türkiye 250'ye ek, her il ve ilçe "
                        "ziraat odası. Kaynak TZOB 'Ziraat Odaları İletişim Bilgileri' sayfası; yalnız il ve ilçe alınır "
                        "(iletişim bilgisi yazılmaz). scripts/ziraat_odalari_listesi.py ile yenilenir, elle düzenlenmez. "
                        "Durum scripts/turkiye_250_sayim.py ile kayıttan hesaplanır.",
            "kaynak": {"url": SAYFA, "sayfa_guncelleme": guncelleme}, "odalar": odalar}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--html", help="kaydedilmiş sayfa içeriği (ağsız yenileme)")
    a = ap.parse_args(argv)
    if a.html:
        icerik = Path(a.html).read_text(encoding="utf-8")
        guncelleme = (json.loads(HEDEF.read_text(encoding="utf-8")).get("kaynak") or {}).get("sayfa_guncelleme") if HEDEF.exists() else None
    else:
        from app import robots_gate, tls
        from app.cost_discovery import _get_once
        if not robots_gate.allowed(API, "AgroEngineResearch", lambda u: _get_once(u, robots_gate.hosts_with_aliases(TZOB_HOSTS))):
            raise SystemExit("robots.txt izin vermiyor")
        veri = json.loads(tls.urlopen(urllib.request.Request(API, headers={"User-Agent": "AgroEngineResearch"}), timeout=60).read())
        icerik, guncelleme = veri[0]["content"]["rendered"], veri[0].get("modified")
    satirlar = ayristir(icerik)
    if len(satirlar) < 500:
        raise SystemExit(f"beklenenden az oda ({len(satirlar)}): sayfa biçimi değişmiş olabilir, liste yazılmadı")
    onceki = json.loads(HEDEF.read_text(encoding="utf-8")) if HEDEF.exists() else None
    HEDEF.write_text(json.dumps(liste(satirlar, guncelleme, onceki), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"oda": len(satirlar), "il": len({s[0] for s in satirlar})}, ensure_ascii=False))


if __name__ == "__main__":
    main()
