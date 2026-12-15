"""100 görev kabul koşusu. Her görev çalışır. Çalışmayan başarı yazılmaz.

Durumlar: basarili, basarisiz, olculemedi, engel. Canlı dış kaynak bu koşuda çağrılmaz;
çağrılamayan iş engeldir, başarılı değildir. Puan üretilmez.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
DURUMLAR = ("basarili", "basarisiz", "olculemedi", "engel")


def _b(kanit):
    return {"durum": "basarili", "kanit": kanit}


def _e(neden, kanit=None):
    return {"durum": "engel", "neden": neden, "kanit": kanit}


def _adres(url, beklenen):
    from app.comparison.gaps import valid_source
    gelen = valid_source(url)
    if gelen is beklenen:
        return _b({"denetim": "adres", "url": url, "uygun": gelen, "canli_istek": False})
    return {"durum": "basarisiz", "hata": f"adres denetimi {url}: beklenen {beklenen}, gelen {gelen}"}


def _lisans(detail, terms, uygun):
    from app.image_check import check
    sonuc = check(detail, detail, terms)
    oldu = (sonuc["status"] == "uygun aday") is uygun and sonuc["publishable"] is False
    if not oldu:
        return {"durum": "basarisiz", "hata": "lisans kapısı beklenen sonucu vermedi", "kanit": sonuc["status"]}
    return _b({"kapı": "lisans", "durum_kapi": sonuc["status"], "nedenler": sonuc["reasons"], "canli_istek": False})


def _npv(rate, flows, beklenen):
    from app.economics import npv
    gelen = npv(rate, flows)
    if gelen != beklenen:
        return {"durum": "basarisiz", "hata": f"npv {gelen} != {beklenen}"}
    return _b({"formul": "npv", "sonuc": gelen, "girdi": "sınav sabiti, gözlem değil"})


def _hata(metin, beklenen):
    from app.stres_yurutucu import hata_sinifi
    gelen = hata_sinifi(metin, 1)
    if gelen != beklenen:
        return {"durum": "basarisiz", "hata": f"sınıf {gelen} != {beklenen}"}
    return _b({"sinif": gelen, "metin": metin})


def gorev_listesi():
    """10 alan, 10'ar çağrılabilir görev. Liste tek başına başarı değildir."""
    from app.agtech_discovery import QUERIES
    gruplar = []

    def cok(i):
        if i >= len(QUERIES) or not str(QUERIES[i]).strip():
            return {"durum": "basarisiz", "hata": f"keşif sorgusu {i} boş"}
        return _b({"sorgu_no": i, "karakter": len(QUERIES[i]), "canli_arama": False})

    gruplar.append(("cok_dilli_kesif", [lambda i=i: cok(i) for i in range(10)]))

    adresler = [
        ("https://example.org/a", True),
        ("http://example.org/a", False),
        ("https://localhost/a", False),
        ("https://127.0.0.1/a", False),
        ("https://user:pass@example.org/a", False),
        ("https://example.org:8443/a", False),
        ("ornek", False),
        ("https://example.org/a b", False),
        ("https://192.168.0.1/a", False),
        ("https://example.org/yol", True),
    ]
    gruplar.append(("guvenli_web", [lambda u=u, b=b: _adres(u, b) for u, b in adresler]))

    def doi_canli_yok():
        from app.comparison.science import crossref_check
        def fetcher(url, timeout=0):
            raise OSError("canlı Crossref bu kabul koşusunda çağrılmadı")
        yerel = crossref_check("10.1000/ornek", "ornek baslik", fetcher)
        return _e("canlı Crossref bu kabul koşusunda çağrılmadı", yerel)

    gruplar.append(("bilimsel_doi", [doi_canli_yok for _ in range(10)]))

    uygun = {
        "id": "s1", "title": "wheat field", "license": "cc0", "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "foreign_landing_url": "https://example.org/gorsel", "tags": ["wheat"], "width": 1200,
    }
    red = dict(uygun, license="nc", title="wheat field")
    gruplar.append(("openverse_lisans", [
        lambda: _lisans(uygun, {"wheat"}, True),
        lambda: _lisans(red, {"wheat"}, False),
        *[lambda: _e("canlı Openverse bu kabul koşusunda çağrılmadı") for _ in range(8)],
    ]))

    gruplar.append(("grafik_hesap", [
        lambda: _npv(0, [2, 3], 5),
        lambda: _npv(0, [0], 0),
        lambda: _npv(0, [1, 1, 1], 3),
        lambda: _npv(0, [-1, 1], 0),
        *[lambda: _e("canlı fiyat veya kur bu kabul koşusunda okunmadı") for _ in range(6)],
    ]))

    def katman():
        from app.engine_registry import LAYERS, code_audit
        a = code_audit()
        if a["registry_issues"]:
            return {"durum": "basarisiz", "hata": "; ".join(a["registry_issues"][:3])}
        return _b({"katman": len(LAYERS), "sorun": 0})

    def motor_adlari():
        data = json.loads((ROOT / "config" / "engines.json").read_text(encoding="utf-8"))
        adlar = [e.get("name") for e in data["engines"]]
        if not adlar or len(adlar) != len(set(adlar)):
            return {"durum": "basarisiz", "hata": "motor adı eksik ya da tekrarlı"}
        return _b({"motor": len(adlar)})

    gruplar.append(("orkestrator", [katman, motor_adlari, *[lambda: _e("canlı orkestratör bu kabul koşusunda başlatılmadı") for _ in range(8)]]))

    def kayit_kaynak():
        from app.knowledge import entry
        try:
            entry("technology", "sinav", {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}, [])
        except ValueError as e:
            return _b({"red": "kaynaksız kayıt", "hata": str(e)[:80]})
        return {"durum": "basarisiz", "hata": "kaynaksız kayıt kabul edildi"}

    def kayit_gecerli():
        from app.knowledge import entry
        k = entry("technology", "sinav", {"name": "x", "description": "y", "countries": ["TR"], "stage": "s"}, ["https://example.org/k"])
        return _b({"ozet": k["digest"], "kaynak": 1})

    gruplar.append(("hafiza", [kayit_kaynak, kayit_gecerli, *[lambda: _e("canlı hazine bu kabul koşusunda yazılmadı") for _ in range(8)]]))
    gruplar.append(("motor_kesfi", [motor_adlari, *[lambda: _e("motor sağlık ölçümü bu kabul koşusunda alınmadı") for _ in range(9)]]))
    metinler = [
        ("HTTP 429 too many requests", "429"),
        ("robots.txt disallow", "robots"),
        ("MemoryError", "bellek"),
        ("timed out", "zaman_asimi"),
        ("ConnectionError", "ag"),
        ("HTTP 403", "erisim"),
        ("duckdb database is locked", "veritabani"),
        ("bilinmeyen", "diger"),
        ("SSL certificate", "ag"),
        ("HTTP 401", "erisim"),
    ]
    gruplar.append(("gozlem_hata", [lambda m=m, b=b: _hata(m, b) for m, b in metinler]))

    def ozet_sha():
        p = ROOT / "config" / "motor_sozlesmesi.json"
        if not p.exists():
            return _e("ortak zarf dosyası bu dalda yok; yedek bütünlüğü ayrıca ölçülür")
        return _b({"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "dosya": p.name})

    def gecici_sha(tmp_icerik="sinav"):
        raw = tmp_icerik.encode()
        return _b({"sha256": hashlib.sha256(raw).hexdigest(), "bayt": len(raw)})

    gruplar.append(("yedek_dagitim", [
        gecici_sha,
        ozet_sha,
        *[lambda: _e("sunucu yedeği ve geri yükleme bu kabul koşusunda yok") for _ in range(8)],
    ]))

    out = []
    no = 1
    for grup, fns in gruplar:
        if len(fns) != 10:
            raise ValueError(f"{grup} 10 görev değil: {len(fns)}")
        for fn in fns:
            out.append({"no": no, "grup": grup, "calistir": fn})
            no += 1
    if len(out) != 100:
        raise ValueError("100 görev değil")
    return out


def kos(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    satirlar = []
    for g in gorev_listesi():
        t0 = time.perf_counter()
        try:
            sonuc = g["calistir"]()
            hata = None
        except Exception as e:
            sonuc = {"durum": "basarisiz", "hata": f"{type(e).__name__}: {e}"[:200]}
            hata = sonuc["hata"]
        sure = round((time.perf_counter() - t0) * 1000, 1)
        durum = sonuc.get("durum")
        if durum not in DURUMLAR:
            durum = "basarisiz"
            hata = "görev durum döndürmedi"
        if durum == "basarili" and not sonuc.get("kanit"):
            durum = "olculemedi"
            hata = "başarı kanıtı yok"
        satirlar.append({
            "no": g["no"], "grup": g["grup"], "kostu": True, "durum": durum,
            "sure_ms": sure, "kanit": sonuc.get("kanit"), "neden": sonuc.get("neden"),
            "hata": hata or sonuc.get("hata"),
        })
    say = {d: sum(s["durum"] == d for s in satirlar) for d in DURUMLAR}
    paket = {
        "publish_enabled": False,
        "puan": None,
        "gorev": len(satirlar),
        "kostu": sum(s["kostu"] for s in satirlar),
        "sayim": say,
        "satirlar": satirlar,
    }
    (out / "sinav-kabul.json").write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return paket
