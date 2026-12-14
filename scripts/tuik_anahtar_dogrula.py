"""TÜİK API anahtarını gerçek bir okumayla doğrular (salt okur; depoya ve data dalına yazmaz).

Anahtar TUIK_API_KEY ortam değişkeninden alınır (iş akışı secrets.TUIK_API_KEY || secrets.TUIK_SDMX_API_KEY verir).
Akış: anahtar → giris.tuik.gov.tr belirteci (grant_type=password, client_id=nsi-ws-consumer, api_key) → Bearer →
nsiws.tuik.gov.tr/rest/dataflow/TR/all/latest → bir tarım akışından son gözlemler.

Anahtar ve belirteç hiçbir yere yazılmaz: GitHub Actions'ta ::add-mask:: ile maskelenir, hata iletilerine konmaz.
Yazdırılanlar: HTTP kodları, veri akışı sayısı, seçilen akış, örnek seri ve dönemi.

Kullanım: TUIK_API_KEY=... python -m scripts.tuik_anahtar_dogrula
"""
import csv
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
BASE = "https://nsiws.tuik.gov.tr/rest/"
AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
CSV_ACCEPT = "application/vnd.sdmx.data+csv;version=2.0"
TERCIH = ["DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2", "DF_TARIMSAL_GIRDI_FIYAT_ENDEKSI_DEGISIM_V2"]
TARIM = re.compile(r"BITKISEL|TARIM|TARIMSAL", re.I)
BEKLE_SN = 12.5  # TÜİK servisine iki istek arasında en az bekleme (app/tuik_sdmx.py ile aynı)


def maskele(*degerler):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        for d in degerler:
            if d:
                print("::add-mask::" + d, flush=True)


def istek(url, headers, data=None, opener=None, timeout=120):
    """(durum, gövde). HTTP hatasında gövde boş döner; gövde ve anahtar yazdırılmaz."""
    if opener:
        return opener(url, headers, data)
    req = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(60_000_000)
    except urllib.error.HTTPError as e:
        return e.code, b""


def akis_sec(akislar):
    ids = [a[0] for a in akislar]
    for t in TERCIH:
        if t in ids:
            return next(a for a in akislar if a[0] == t)
    for a in akislar:
        if "BITKISEL" in a[0].upper() or "bitkisel" in (a[1] or "").lower():
            return a
    for a in akislar:
        if TARIM.search(f"{a[0]} {a[1]}"):
            return a
    return None


def son_gozlemler(raw, n=3):
    okuyucu = csv.reader(io.StringIO(raw.decode("utf-8-sig", errors="replace")))
    baslik = next(okuyucu, [])
    if "TIME_PERIOD" not in baslik or "OBS_VALUE" not in baslik:
        return baslik, []
    bas = baslik.index("ACTION") + 1 if "ACTION" in baslik else 0
    boyut = [c for c in baslik[bas:baslik.index("TIME_PERIOD")] if c not in ("STRUCTURE", "STRUCTURE_ID", "DATAFLOW")]
    satirlar = []
    for v in okuyucu:
        r = dict(zip(baslik, v))
        if not (r.get("TIME_PERIOD") or "").strip() or not (r.get("OBS_VALUE") or "").strip():
            continue
        seri = ".".join(f"{k}={r[k]}" for k in boyut if r.get(k))
        satirlar.append((seri, r["TIME_PERIOD"].strip(), r["OBS_VALUE"].strip()))
    satirlar.sort(key=lambda x: x[1])
    return baslik, satirlar[-n:]


def dogrula(env=None, opener=None, sleep=time.sleep, out=print):
    env = os.environ if env is None else env
    sonuc = {}
    anahtar = (env.get("TUIK_API_KEY") or "").strip()
    maskele(anahtar)
    if not anahtar:
        out("TUIK_DOGRULA anahtar yok (TUIK_API_KEY ortam değişkeni boş)")
        return 2, sonuc
    govde = urllib.parse.urlencode({"grant_type": "password", "client_id": "nsi-ws-consumer",
                                    "api_key": anahtar}).encode()
    try:
        durum, ham = istek(TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, govde, opener, 60)
    except Exception as e:
        out(f"TUIK_DOGRULA belirteç isteği başarısız: {type(e).__name__}")
        return 1, sonuc
    tok = None
    if durum == 200:
        try:
            tok = json.loads(ham).get("access_token")
        except ValueError:
            tok = None
    maskele(tok)
    sonuc["belirtec_http"] = durum
    out(f"TUIK_DOGRULA belirteç HTTP {durum}; access_token {'var' if tok else 'yok'}")
    if not tok:
        return 1, sonuc
    yetki = {"Authorization": "Bearer " + tok}
    sleep(BEKLE_SN)
    try:
        durum, ham = istek(BASE + "dataflow/TR/all/latest", {**yetki, "Accept": "application/vnd.sdmx.structure+json;version=1.0"},
                           None, opener)
    except Exception as e:
        out(f"TUIK_DOGRULA veri akışı listesi başarısız: {type(e).__name__}")
        return 1, sonuc
    sonuc["dataflow_http"] = durum
    if durum != 200:
        out(f"TUIK_DOGRULA veri akışı listesi HTTP {durum}")
        return 1, sonuc
    try:
        akislar = [(f["id"], (f.get("names") or {}).get("tr") or f.get("name") or f["id"])
                   for f in json.loads(ham)["data"]["dataflows"]]
    except (ValueError, KeyError, TypeError) as e:
        out(f"TUIK_DOGRULA veri akışı listesi okunamadı: {type(e).__name__}")
        return 1, sonuc
    sonuc["dataflow_sayisi"] = len(akislar)
    tarim = [a for a in akislar if TARIM.search(f"{a[0]} {a[1]}")]
    sonuc["tarim_akisi"] = len(tarim)
    out(f"TUIK_DOGRULA veri akışı listesi HTTP {durum}; veri akışı sayısı {len(akislar)}; tarım/bitkisel adlı akış {len(tarim)}")
    sec = akis_sec(akislar)
    if not sec:
        out("TUIK_DOGRULA tarım akışı bulunamadı")
        return 1, sonuc
    sonuc["secilen"] = {"id": sec[0], "ad": sec[1]}
    sleep(BEKLE_SN)
    url = BASE + f"data/{sec[0]}/all?" + urllib.parse.urlencode({"startPeriod": "2024"})
    try:
        durum, ham = istek(url, {**yetki, "Accept": CSV_ACCEPT}, None, opener, 180)
    except Exception as e:
        out(f"TUIK_DOGRULA veri isteği başarısız: {type(e).__name__}")
        return 1, sonuc
    sonuc["veri_http"] = durum
    baslik, son = son_gozlemler(ham) if durum == 200 else ([], [])
    sonuc["ornekler"] = [{"seri": s, "donem": d, "deger": v} for s, d, v in son]
    out(f"TUIK_DOGRULA veri HTTP {durum}; akış {sec[0]} ({sec[1]}); {len(ham)} bayt")
    for s, d, v in son:
        out(f"TUIK_DOGRULA örnek seri {s} | dönem {d} | değer {v}")
    if durum != 200 or not son:
        return 1, sonuc
    out("TUIK_DOGRULA sonuç: anahtar çalışıyor, gerçek okuma yapıldı")
    return 0, sonuc


def main():
    kod, _ = dogrula()
    return kod


if __name__ == "__main__":
    sys.exit(main())
