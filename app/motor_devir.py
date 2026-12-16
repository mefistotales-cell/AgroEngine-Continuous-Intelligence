"""Beş motorun gerçek veri devri.

Sözleşmedeki çıktı, tüketici motorun girdisi olur. Değer kayıttan kopyalanır; yeni sayı uydurulmaz.
Talep miktarı kaynakta yoksa `olculemedi` yazılır. Her kayıt işlenir: tüketilir ya da neden koduyla reddedilir.
"""
from __future__ import annotations

import csv
import json
import resource
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.agroengine_orchestrator import capraz_denetle, il_kapsami, motorlar
from app.db_kilit import Olcu, Yazici, onceki_yol, sonraki_yol
from app.eszaman_olcu import agirlikli, verim
from app.hazine_duzen import yukle

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]

KALITE = {
    "ortak_muhakeme": "kaynakli_cikti",
    "agtech_arastirma": "maliyet_degeri_tasiyan",
    "hayvancilik_arastirmasi": "olculu_besin",
    "ekonomik_veri": "kaynakli_fiyat",
    "bolgesel_urun_takvimleri": "penceresi_dolu",
}

ZORUNLU_KENAR = (
    ("ekonomik_veri", "ortak_muhakeme"),
    ("ekonomik_veri", "agtech_arastirma"),
    ("bolgesel_urun_takvimleri", "ortak_muhakeme"),
    ("bolgesel_urun_takvimleri", "hayvancilik_arastirmasi"),
    ("bolgesel_urun_takvimleri", "ekonomik_veri"),
    ("hayvancilik_arastirmasi", "ekonomik_veri"),
)


def katla(metin):
    s = (metin or "").casefold().replace("i̇", "i")
    return s.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))


def _sayi(deger):
    if deger is None or deger == "":
        return None
    if isinstance(deger, (int, float)) and not isinstance(deger, bool):
        return deger
    try:
        return float(str(deger).replace(",", "."))
    except ValueError:
        return None


def _pencere(kayit):
    if kayit.get("dikim_ay"):
        return str(kayit["dikim_ay"])
    ekim = kayit.get("ekim_ay")
    if isinstance(ekim, list) and ekim:
        return "-".join(str(x) for x in ekim)
    if isinstance(ekim, (str, int)) and str(ekim).strip():
        return str(ekim)
    erken, gec = kayit.get("erken_ekim_ay"), kayit.get("gec_ekim_ay")
    if erken and gec:
        return f"{erken}-{gec}"
    return ""


def _il_adi(kayit):
    if kayit.get("il"):
        return str(kayit["il"])
    iller = kayit.get("iller")
    if isinstance(iller, list) and iller:
        return str(iller[0])
    return str(kayit.get("ulke_tr") or kayit.get("ulke") or "il_yok")


def kaynaklari_oku(cfg, kok):
    """Sözleşmedeki dosyalardan üretici kayıtları. Dosya yoksa atlanan sayılır, satır uydurulmaz."""
    kok = Path(kok)
    kayitlar, atlanan = [], []
    for kaynak in cfg.get("devir_kaynaklari") or []:
        yol = kok / kaynak["yol"]
        if not yol.is_file():
            atlanan.append({"kayit": kaynak["yol"], "neden": "dosya_yok", "sayi": 1})
            continue
        if kaynak["tur"] == "fiyat_json":
            kayitlar.extend(_fiyatlar(yol, kaynak))
        elif kaynak["tur"] == "borsa_csv":
            kayitlar.extend(_borsa(yol, kaynak))
        elif kaynak["tur"] == "ekim_json":
            kayitlar.extend(_ekim(yol, kaynak))
        elif kaynak["tur"] == "yem_csv":
            kayitlar.extend(_yem(yol, kaynak))
        else:
            atlanan.append({"kayit": kaynak["yol"], "neden": "tur_yok", "sayi": 1})
    return kayitlar, atlanan


def _fiyatlar(yol, kaynak):
    veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    adres = {d.get("id"): d.get("url") or "" for d in veri.get("documents") or []}
    out = []
    for p in veri.get("prices") or []:
        out.append({
            "motor": kaynak["motor"], "sinif": kaynak["sinif"], "anahtar": str(p.get("id") or ""),
            "urun": str(p.get("item") or p.get("key") or ""), "il": str(p.get("region") or "il_yok"),
            "alan": "fiyat", "deger": _sayi(p.get("value")), "birim": str(p.get("unit") or ""),
            "kaynak": adres.get(p.get("document")) or str(p.get("document") or kaynak["yol"]),
            "dosya": kaynak["yol"],
        })
    return out


def _borsa(yol, kaynak):
    out = []
    with Path(yol).open(encoding="utf-8", newline="") as fh:
        for satir in csv.DictReader(fh):
            deger = _sayi(satir.get("ortalama"))
            if deger is None:
                deger = _sayi(satir.get("en_az"))
            out.append({
                "motor": kaynak["motor"], "sinif": kaynak["sinif"], "anahtar": satir.get("kayit_id") or "",
                "urun": satir.get("urun_bultendeki") or "", "il": satir.get("il") or "il_yok",
                "alan": "fiyat", "deger": deger, "birim": satir.get("para_birimi") or "",
                "kaynak": satir.get("kaynak_url") or kaynak["yol"], "dosya": kaynak["yol"],
            })
    return out


def _ekim(yol, kaynak):
    veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    adres = {k.get("id"): k.get("url") or "" for k in veri.get("kaynaklar") or []}
    out = []
    for liste in ("tkk", "fao", "akademik", "uzman_beyani"):
        varsayilan = adres.get("tkk_csyc_2025") if liste == "tkk" else ""
        for i, kayit in enumerate(veri.get(liste) or []):
            if not isinstance(kayit, dict):
                out.append({
                    "motor": kaynak["motor"], "sinif": kaynak["sinif"], "anahtar": f"{liste}:{i}",
                    "urun": "", "il": "il_yok", "alan": "ekim_penceresi", "deger": None, "birim": "ay",
                    "kaynak": varsayilan or kaynak["yol"], "dosya": kaynak["yol"], "ham_yok": True,
                })
                continue
            pencere = _pencere(kayit)
            out.append({
                "motor": kaynak["motor"], "sinif": kaynak["sinif"], "anahtar": f"{liste}:{i}:{kayit.get('urun') or kayit.get('urun_tr') or ''}",
                "urun": str(kayit.get("urun_tr") or kayit.get("urun") or ""),
                "il": _il_adi(kayit), "alan": "ekim_penceresi", "deger": pencere or None, "birim": "ay",
                "kaynak": str(kayit.get("kaynak_url") or kayit.get("kaynak_adres") or varsayilan or kaynak["yol"]),
                "dosya": kaynak["yol"],
            })
    return out


def _yem(yol, kaynak):
    out = []
    with Path(yol).open(encoding="utf-8", newline="") as fh:
        for satir in csv.DictReader(fh):
            out.append({
                "motor": kaynak["motor"], "sinif": kaynak["sinif"], "anahtar": satir.get("kayit_id") or "",
                "urun": satir.get("yem_adi") or "", "il": satir.get("il") or "il_yok",
                "alan": satir.get("parametre") or "besin", "deger": _sayi(satir.get("ortalama")),
                "birim": satir.get("birim") or "", "kaynak": satir.get("url") or kaynak["yol"],
                "dosya": kaynak["yol"],
            })
    return out


def yem_adlari(kayitlar):
    return {katla(k["urun"]) for k in kayitlar if k.get("sinif") == "yem_besin" and k.get("urun")}


def yem_bitkisi(urun, adlar):
    """Yem adının kendisi ya da dört harften uzun bir parçası ürün adında geçiyor mu. Liste yem dosyasından."""
    u = katla(urun)
    if len(u) < 3:
        return False
    for ad in adlar:
        if not ad:
            continue
        if u in ad or ad in u:
            return True
        for parca in list(ad.split()) + list(u.split()):
            if len(parca) >= 4 and (parca in ad and parca in u):
                return True
    return False


def devir_isleri(kayitlar, cfg):
    """Her çıktı kaydı, sözleşmedeki her tüketici için ayrı iş. Kayıt düşmez."""
    tuketen = {}
    for s in cfg["siniflar"]:
        tuketen[s["id"]] = [m for m in (s.get("girdi") or []) if m != s["motor"]]
    isler = []
    for k in kayitlar:
        for motor in tuketen.get(k["sinif"], []):
            isler.append({**k, "uretici": k["motor"], "tuketen": motor})
    return isler


def tuket(is_kaydi, adlar):
    """Tüketici kayıttaki değeri kullanır. Eksik değer reddedilir, atlanmaz."""
    deger = is_kaydi.get("deger")
    kaynak = is_kaydi.get("kaynak") or ""
    if is_kaydi["sinif"] == "ekim_takvimi" and is_kaydi["tuketen"] == "hayvancilik_arastirmasi":
        if not deger:
            return _sonuc(is_kaydi, "red", "pencere_yok", None)
        if not yem_bitkisi(is_kaydi.get("urun"), adlar):
            return _sonuc(is_kaydi, "red", "yem_bitkisi_degil", None)
        return _sonuc(is_kaydi, "tuketildi", "yem_ekim_penceresi", deger)
    if is_kaydi["sinif"] == "ekim_takvimi":
        if not deger:
            return _sonuc(is_kaydi, "red", "pencere_yok", None)
        return _sonuc(is_kaydi, "tuketildi", "ekim_penceresi_kullanildi", deger)
    if is_kaydi["sinif"] == "yem_besin":
        if deger is None:
            return _sonuc(is_kaydi, "red", "olcum_yok", None)
        if not str(kaynak).startswith("http"):
            return _sonuc(is_kaydi, "red", "kaynak_yok", None)
        sonuc = _sonuc(is_kaydi, "tuketildi", "besin_degeri_kullanildi", deger)
        sonuc["talep_miktari"] = None
        sonuc["talep_durumu"] = "olculemedi"
        return sonuc
    if deger is None:
        return _sonuc(is_kaydi, "red", "deger_yok", None)
    if not kaynak or kaynak.endswith(".csv") or kaynak.endswith(".json"):
        return _sonuc(is_kaydi, "red", "kaynak_yok", None)
    neden = "fiyat_kullanildi" if is_kaydi["tuketen"] != "agtech_arastirma" else "maliyet_baglami"
    return _sonuc(is_kaydi, "tuketildi", neden, deger)


def _sonuc(is_kaydi, durum, neden, deger):
    return {
        "uretici": is_kaydi["uretici"], "tuketen": is_kaydi["tuketen"], "sinif": is_kaydi["sinif"],
        "anahtar": f"{is_kaydi['tuketen']}:{is_kaydi['anahtar']}", "kaynak_anahtar": is_kaydi["anahtar"],
        "alan": is_kaydi["alan"], "deger": deger, "birim": is_kaydi.get("birim") or "",
        "kaynak": is_kaydi.get("kaynak") or "", "il": is_kaydi.get("il") or "il_yok",
        "urun": is_kaydi.get("urun") or "", "durum": durum, "neden": neden,
        "talep_miktari": None, "talep_durumu": "olculemedi" if is_kaydi["sinif"] == "yem_besin" else None,
    }


def _calistir(isler, adlar, es_zamanli, ornek):
    """Her tüketici motor kendi kuyruğunu işler. Eşzamanlılık motor sayısıyla sınırlıdır."""
    grup = defaultdict(list)
    for is_kaydi in isler:
        grup[is_kaydi["tuketen"]].append(is_kaydi)
    motor_adlari = list(grup)
    aktif = {"n": 0}
    kilit = threading.Lock()

    def bir_motor(motor):
        with kilit:
            aktif["n"] += 1
            ornek.append((time.perf_counter(), aktif["n"], es_zamanli, 0))
        try:
            return [tuket(is_kaydi, adlar) for is_kaydi in grup[motor]]
        finally:
            with kilit:
                aktif["n"] -= 1
                ornek.append((time.perf_counter(), aktif["n"], es_zamanli, 0))

    if not motor_adlari:
        return []
    with ThreadPoolExecutor(max_workers=max(1, min(es_zamanli, len(motor_adlari)))) as havuz:
        parcalar = list(havuz.map(bir_motor, motor_adlari))
    return [s for parca in parcalar for s in parca]


def _matris(sonuclar, cfg):
    adlar = motorlar(cfg)
    hucre = {a: {b: {"gonderilen": 0, "tuketilen": 0, "reddedilen": 0, "hata": 0} for b in adlar} for a in adlar}
    nedenler = defaultdict(int)
    for s in sonuclar:
        k = hucre[s["uretici"]][s["tuketen"]]
        k["gonderilen"] += 1
        if s["durum"] == "tuketildi":
            k["tuketilen"] += 1
        elif s["durum"] == "hata":
            k["hata"] += 1
        else:
            k["reddedilen"] += 1
            nedenler[f"{s['uretici']}->{s['tuketen']}:{s['neden']}"] += 1
    return hucre, [{"neden": n, "sayi": c} for n, c in sorted(nedenler.items())]


def _motor_olcu(kayitlar, sonuclar, cfg):
    olcu = {
        m: {"gorev": 0, "uretilen": 0, "tuketilen": 0, "basarili": 0, "hata": 0, "kalite_ad": KALITE[m], "kalite": 0}
        for m in motorlar(cfg)
    }
    for k in kayitlar:
        m = olcu[k["motor"]]
        m["gorev"] += 1
        m["uretilen"] += 1
        m["basarili"] += 1
        if k["motor"] == "bolgesel_urun_takvimleri" and k.get("deger"):
            m["kalite"] += 1
        if k["motor"] == "hayvancilik_arastirmasi" and k.get("deger") is not None:
            m["kalite"] += 1
        if k["motor"] == "ekonomik_veri" and k.get("deger") is not None and str(k.get("kaynak") or "").startswith("http"):
            m["kalite"] += 1
    for s in sonuclar:
        m = olcu[s["tuketen"]]
        m["gorev"] += 1
        if s["durum"] == "hata":
            m["hata"] += 1
        else:
            m["basarili"] += 1
        if s["durum"] == "tuketildi":
            m["tuketilen"] += 1
            if s["tuketen"] == "ortak_muhakeme" and str(s.get("kaynak") or "").startswith("http"):
                m["kalite"] += 1
            if s["tuketen"] == "agtech_arastirma" and s.get("deger") is not None:
                m["kalite"] += 1
    return olcu


def _bellege(yazici, sonuclar, kosu):
    satirlar = []
    for s in sonuclar:
        if s["durum"] != "tuketildi":
            continue
        satirlar.append((
            s["tuketen"], s["anahtar"], s["alan"], None if s["deger"] is None else str(s["deger"]),
            f"{s['uretici']}|{s['kaynak']}", kosu or "kosu_yok",
        ))
    for motor in {s[0] for s in satirlar}:
        parcasi = [s for s in satirlar if s[0] == motor]
        for i in range(0, len(parcasi), 400):
            yazici.yaz(motor, parcasi[i:i + 400])


def kos(kok, cikti, *, kosu="", es_zamanli=5, bellek=None, kilit_olc=True):
    """Depodaki kaynaklarla bir tur. `es_zamanli` en çok 5."""
    cfg = yukle()
    es_zamanli = max(1, min(int(es_zamanli), 5))
    bellek_once = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    kayitlar, atlanan = kaynaklari_oku(cfg, kok)
    isler = devir_isleri(kayitlar, cfg)
    adlar = yem_adlari(kayitlar)
    bellek_ara = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    once_ornek = [(time.perf_counter(), 0, 1, 0)]
    once_bas = time.perf_counter()
    _calistir(isler, adlar, 1, once_ornek)
    once_ornek.append((time.perf_counter(), 0, 1, 0))
    once_sure = time.perf_counter() - once_bas
    ornek = [(time.perf_counter(), 0, es_zamanli, 0)]
    sonra_bas = time.perf_counter()
    sonuclar = _calistir(isler, adlar, es_zamanli, ornek)
    ornek.append((time.perf_counter(), 0, es_zamanli, 0))
    sure = time.perf_counter() - sonra_bas
    matris, red = _matris(sonuclar, cfg)
    olcu = _motor_olcu(kayitlar, sonuclar, cfg)
    bellek_yol = Path(bellek) if bellek else Path(cikti) / "ortak-bellek.sqlite"
    bellek_yol.parent.mkdir(parents=True, exist_ok=True)
    yazici = Yazici(bellek_yol, Olcu())
    try:
        _bellege(yazici, sonuclar, kosu)
        kilit = yazici.olcu.ozet()
    finally:
        yazici.kapat()
    bellek_sonra = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    capraz_girdi = [
        {"motor": s["tuketen"], "anahtar": s["kaynak_anahtar"], "alan": s["alan"], "deger": s["deger"]}
        for s in sonuclar if s["durum"] == "tuketildi" and s["deger"] is not None
    ]
    celiski = capraz_denetle(capraz_girdi)
    for c in celiski:
        c["puan"] = None
    giren = len(isler) + sum(a["sayi"] for a in atlanan)
    islenen = len(sonuclar)
    tutar = giren == islenen + sum(a["sayi"] for a in atlanan)
    kilit_karsilastirma = None
    if kilit_olc:
        dizin = Path(cikti)
        kilit_karsilastirma = {
            "once": onceki_yol(dizin / "kilit-once.sqlite"),
            "sonra": sonraki_yol(dizin / "kilit-sonra.sqlite"),
        }
    rapor = {
        "kosu": kosu or "kosu_yok",
        "kapsam": il_kapsami(),
        "kaynak_dosyalar": [k["yol"] for k in cfg.get("devir_kaynaklari") or []],
        "giren": giren,
        "islenen": islenen,
        "atlanan": atlanan,
        "atlanan_sayi": sum(a["sayi"] for a in atlanan),
        "tutar": tutar,
        "motorlar": olcu,
        "matris": matris,
        "red_nedenleri": red,
        "celiski": celiski,
        "celiski_sayi": len(celiski),
        "kilit": kilit,
        "kilit_karsilastirma": kilit_karsilastirma,
        "eszaman": {
            "once": {**agirlikli(once_ornek), "verim_saat": verim(len(isler), once_sure),
                     "bellek_zirve_kb": bellek_ara, "es_zamanli": 1},
            "sonra": {**agirlikli(ornek), "verim_saat": verim(len(sonuclar), sure),
                      "bellek_zirve_kb": bellek_sonra, "es_zamanli": es_zamanli},
            **agirlikli(ornek),
            "verim_saat": verim(len(sonuclar), sure),
            "bellek_once_kb": bellek_once,
            "bellek_sonra_kb": bellek_sonra,
            "bellek_zirve_kb": max(bellek_once, bellek_ara, bellek_sonra),
        },
        "publish_enabled": False,
    }
    _yaz(cikti, rapor, sonuclar)
    return rapor


def _yaz(cikti, rapor, sonuclar):
    yol = Path(cikti)
    yol.mkdir(parents=True, exist_ok=True)
    ozet = {k: v for k, v in rapor.items()}
    (yol / "devir-matrisi.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (yol / "devir-matrisi.md").write_text(metin(rapor), encoding="utf-8")
    with (yol / "devir-cikti.jsonl").open("w", encoding="utf-8") as fh:
        for s in sonuclar:
            if s["durum"] == "tuketildi":
                fh.write(json.dumps({
                    "tuketen": s["tuketen"], "uretici": s["uretici"], "anahtar": s["kaynak_anahtar"],
                    "alan": s["alan"], "deger": s["deger"], "birim": s["birim"], "kaynak": s["kaynak"],
                    "il": s["il"], "talep_durumu": s.get("talep_durumu"),
                }, ensure_ascii=False) + "\n")
    (yol / "devir.log").write_text(
        f"giren={rapor['giren']} islenen={rapor['islenen']} atlanan={rapor['atlanan_sayi']} "
        f"kilit_hata={rapor['kilit']['kilit_hata']} eszaman_ort={rapor['eszaman'].get('calisan_ort')}\n",
        encoding="utf-8",
    )


def metin(rapor):
    satir = [
        "# Motor devri", "",
        f"Kapsam: {rapor['kapsam']['kapsam']} ({rapor['kapsam']['sayi']} il).",
        "Değerler depodaki kayıtlardan kopyalandı. Talep miktarı kaynakta yoksa olculemedi.",
        "",
        f"- Giren: {rapor['giren']}",
        f"- İşlenen: {rapor['islenen']}",
        f"- Tutar: {rapor['tutar']}",
        "",
        "## Motorlar", "",
    ]
    for ad, m in rapor["motorlar"].items():
        satir.append(
            f"- {ad}: görev {m['gorev']}, üretilen {m['uretilen']}, tüketilen {m['tuketilen']}, "
            f"başarılı {m['basarili']}, hata {m['hata']}, {m['kalite_ad']} {m['kalite']}"
        )
    satir += ["", "## Devir matrisi (gönderilen / tüketilen)", ""]
    adlar = list(rapor["matris"])
    satir.append("| | " + " | ".join(adlar) + " |")
    satir.append("|---|" + "|".join("---" for _ in adlar) + "|")
    for a in adlar:
        hucre = []
        for b in adlar:
            k = rapor["matris"][a][b]
            hucre.append(f"{k['gonderilen']}/{k['tuketilen']}")
        satir.append("| " + a + " | " + " | ".join(hucre) + " |")
    satir += ["", "## Ret nedenleri", ""]
    if not rapor["red_nedenleri"]:
        satir.append("yok, 0")
    else:
        for r in rapor["red_nedenleri"]:
            satir.append(f"- {r['neden']}: {r['sayi']}")
    ez = rapor.get("eszaman") or {}
    satir += [
        "", "## Eşzamanlılık", "",
        f"- Önce (tek motor kuyruğu) ortalama: {(ez.get('once') or {}).get('calisan_ort', 'olculemedi')}, verim/saat {(ez.get('once') or {}).get('verim_saat', 'olculemedi')}",
        f"- Sonra (motor başına kuyruk) ortalama: {(ez.get('sonra') or {}).get('calisan_ort', 'olculemedi')}, verim/saat {(ez.get('sonra') or {}).get('verim_saat', 'olculemedi')}",
        f"- Ortalama çalışan: {ez.get('calisan_ort', 'olculemedi')}",
        f"- Tepe: {ez.get('calisan_tepe', 'olculemedi')}",
        f"- Boş slot %: {ez.get('bos_slot_yuzde', 'olculemedi')}",
        f"- Verim (iş/saat): {ez.get('verim_saat', 'olculemedi')}",
        f"- Bellek zirvesi (KB, bu süreç): {ez.get('bellek_zirve_kb', 'olculemedi')}",
        "", "## Kilit", "",
        f"- Üretim yazımı kilit hatası: {rapor['kilit']['kilit_hata']}",
        f"- Zaman aşımı: {rapor['kilit']['zaman_asimi']}",
        f"- Bekleme sayısı: {rapor['kilit']['bekleme_sayisi']}",
        f"- Toplam bekleme ms: {rapor['kilit']['toplam_ms']}",
    ]
    kars = rapor.get("kilit_karsilastirma") or {}
    if kars:
        satir.append(f"- Önceki yol kilit hatası: {kars['once']['kilit_hata']}")
        satir.append(f"- Sonraki yol kilit hatası: {kars['sonra']['kilit_hata']}, kayıp satır {kars['sonra']['kayip']}")
    satir += ["", "## Çelişki", ""]
    if not rapor["celiski"]:
        satir.append("yok, 0")
    else:
        for c in rapor["celiski"]:
            satir.append(f"- {c['anahtar']} / {c['alan']}: puan yok")
    satir += ["", "## Atlananlar", ""]
    if not rapor["atlanan"]:
        satir.append("yok, 0")
    else:
        for a in rapor["atlanan"]:
            satir.append(f"- {a.get('kayit')}: {a.get('neden')} ({a.get('sayi', 1)})")
    satir.append("")
    return "\n".join(satir)
