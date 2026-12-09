"""Meteostat günlük istasyon dosyası. Lisans sayfası CC BY 4.0 (2026-12-09).

Ham seri depoya yazılmaz: sıcaklık çoğu Türkiye istasyonunda NOAA ISD-Lite'tır (#231 ile aynı ağ),
yağış sütununda metno_forecast doldurması görülebilir. Yalnız kaynak sayımı ve SHA-256 manifesti kalır.
robots.txt her indirmede okunur. Tahmin kaynağı gözlem diye etiketlenmez.
"""
import csv
import gzip
import hashlib
import io
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from app import robots_gate

KOK = Path(__file__).resolve().parents[1]
AYAR = KOK / "config" / "iklim_ham_veri.json"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
LISANS_ADRES = "https://meteostat.net/docs/license"


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))["kaynaklar"]["meteostat"]


def _getir(url, zaman=60):
    istek = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(istek, timeout=zaman) as y:
        return y.read()


def robots_izin(url):
    kural = robots_gate.rules_for(url, _getir)
    return kural.can_fetch(AGENT, url), kural.reason


def _model_mi(kaynak, belirtecler):
    parcalar = [p for p in (kaynak or "").split() if p]
    if not parcalar:
        return True
    return all(any(b in p for b in belirtecler) for p in parcalar)


def gozlem_satirlari(metin, belirtecler):
    """Tahminle doldurulmuş hücreler boşaltılır. Değerler döner; depoya ham yazmak çağıranın işi."""
    rows = list(csv.DictReader(io.StringIO(metin)))
    if not rows:
        return []
    deger_sutun = [c for c in rows[0] if not c.endswith("_source") and c not in ("year", "month", "day")]
    out = []
    for r in rows:
        gun = {"tarih": f"{r['year']}-{int(r['month']):02d}-{int(r['day']):02d}"}
        for c in deger_sutun:
            kaynak = r.get(c + "_source", "")
            if r.get(c, "") == "" or _model_mi(kaynak, belirtecler):
                gun[c] = ""
                gun[c + "_gozlem"] = False
            else:
                gun[c] = r[c]
                gun[c + "_gozlem"] = True
            gun[c + "_source"] = kaynak
        out.append(gun)
    return out


def kapsam_say(metin, belirtecler):
    """Sıcaklık değeri yazmadan sütun doluluk ve kaynak sayımı."""
    rows = list(csv.DictReader(io.StringIO(metin)))
    if not rows:
        return {"satir": 0, "sutun": {}}
    sutun = {}
    for c in rows[0]:
        if c.endswith("_source") or c in ("year", "month", "day"):
            continue
        bos = 0
        yalniz_model = 0
        gozlem = 0
        kaynaklar = {}
        for r in rows:
            kaynak = r.get(c + "_source", "")
            if r.get(c, "") == "":
                bos += 1
            elif _model_mi(kaynak, belirtecler):
                yalniz_model += 1
            else:
                gozlem += 1
            kaynaklar[kaynak] = kaynaklar.get(kaynak, 0) + 1
        sutun[c] = {"bos": bos, "yalniz_model": yalniz_model, "gozlem": gozlem, "kaynak": kaynaklar}
    return {"satir": len(rows), "sutun": sutun}


def indir_yil(istasyon, yil, bekle=None):
    """Bir istasyon-yıl. robots yasaksa indirilmez. Döner: (url, sha256, metin) veya HTTP koduyla hata."""
    a = ayar()
    url = a["gunluk_url"].format(yil=int(yil), istasyon=istasyon)
    izin, neden = robots_izin(url)
    if not izin:
        raise RuntimeError(f"robots izin vermiyor ({neden}); indirilmedi")
    time.sleep(float(a.get("bekleme_sn") if bekle is None else bekle))
    try:
        ham = _getir(url)
    except urllib.error.HTTPError as e:
        return {"url": url, "http": e.code, "sha256": None, "metin": None, "robots": neden}
    return {"url": url, "http": 200, "sha256": hashlib.sha256(ham).hexdigest(),
            "metin": gzip.decompress(ham).decode("utf-8"), "robots": neden, "bayt": len(ham)}


def kapsam_yaz(sonuc, istasyon, yil, yol):
    """Ham değerler yazılmaz. Lisans ve SHA-256 zorunlu."""
    a = ayar()
    if sonuc.get("http") != 200:
        kayit = {"istasyon": str(istasyon), "yil": int(yil), "url": sonuc["url"], "http": sonuc["http"],
                 "lisans": a["lisans"], "sha256": None, "eksik_hucre": None,
                 "not": "Dosya yok ya da indirilemedi. Değer uydurulmadı."}
    else:
        sayim = kapsam_say(sonuc["metin"], a["model_kaynak_belirtecleri"])
        kayit = {
            "istasyon": str(istasyon), "yil": int(yil), "url": sonuc["url"], "http": 200,
            "sha256": sonuc["sha256"], "bayt": sonuc["bayt"], "lisans": a["lisans"],
            "lisans_adresi": a["lisans_adresi"], "robots": sonuc["robots"],
            "satir": sayim["satir"], "sutun": sayim["sutun"],
            "eksik_hucre": {c: v["bos"] + v["yalniz_model"] for c, v in sayim["sutun"].items()},
            "ham_depoya": False,
            "not": a.get("neden_depoya_konmaz", ""),
        }
    if kayit["http"] == 200:
        if not kayit["lisans"] or len(kayit["sha256"]) != 64 or "eksik_hucre" not in kayit:
            raise ValueError("manifest eksik")
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    Path(yol).write_text(json.dumps(kayit, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return kayit


def ham_depoya_yazilabilir():
    """CC BY yeniden dağıtıma izin verse de bu depo ham Meteostat serisini tutmaz."""
    return bool(ayar().get("ham_depoya"))


def main(argv=None):
    """python -m app.istasyon_meteostat kapsam ISTASYON YIL CIKTI.json"""
    import sys
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) == 4 and argv[0] == "kapsam":
        _, istasyon, yil, yol = argv
        sonuc = indir_yil(istasyon, int(yil))
        kayit = kapsam_yaz(sonuc, istasyon, int(yil), yol)
        print(json.dumps({"istasyon": istasyon, "yil": int(yil), "http": kayit["http"]}, ensure_ascii=False))
        return 0
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
