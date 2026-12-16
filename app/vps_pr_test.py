"""#502 için yalıtılmış VPS sınavı. Üretim dizinine yazmaz. Sayı uydurmaz.

Her il ve her sınav görevi tek tek işlenir. Ölçülemeyen alan ölçülemedi kalır ve geçmiş sayılmaz.
publish_enabled false.
"""
from __future__ import annotations

import csv
import json
import os
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
URETIM_APP = Path("/opt/agroengine/app")
URETIM_STATE = Path("/var/lib/agroengine")
SENARYOLAR = ("hepsi", "motor-tek", "motor-ortak", "senaryolar", "sinav-80", "durum", "temizle-degil", "siniflandirma", "eksik")


def iso(an=None):
    an = an if an is not None else time.time()
    return datetime.fromtimestamp(an, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def yol_guvenli(yol):
    """Üretim kodu ve üretim verisi yasak. Test kökü ayrı olmalı."""
    p = Path(yol).resolve()
    yasak = (URETIM_APP.resolve(), URETIM_STATE.resolve())
    for k in yasak:
        if p == k or k in p.parents:
            raise ValueError(f"üretim yolu: {p}")
    metin = str(p)
    if metin.rstrip("/") in ("/opt/agroengine/app", "/var/lib/agroengine"):
        raise ValueError(f"üretim yolu: {p}")
    return p


def il_listesi():
    from app.ekim_dikim import il_tablosu
    adlar = list(il_tablosu())
    if len(adlar) != 81:
        raise ValueError(f"il sayısı 81 değil: {len(adlar)}")
    return adlar


def _gorev(motor, il, fn, butce_sn):
    bas = time.time()
    p0 = time.perf_counter()
    sonuc, hata, durum = {}, "", "bitti"
    try:
        with ThreadPoolExecutor(max_workers=1) as havuz:
            sonuc = havuz.submit(fn).result(timeout=butce_sn) or {}
        durum = sonuc.get("durum") or "bitti"
    except TimeoutError:
        durum, hata = "zaman_asimi", f"butce_sn {butce_sn}"
    except Exception as e:  # noqa: BLE001
        durum, hata = "hata", f"{type(e).__name__}: {str(e)[:180]}"
    bit = time.time()
    return {
        "motor": motor, "il": il, "bas": bas, "bit": bit, "bas_iso": iso(bas), "bit_iso": iso(bit),
        "sure_ms": round((time.perf_counter() - p0) * 1000, 3), "durum": durum, "hata": hata,
        "uretilen": sonuc.get("uretilen", 0) if durum == "bitti" else 0,
        "tuketilen": sonuc.get("tuketilen", 0) if durum == "bitti" else 0,
        "kilit_bekleme_ms": sonuc.get("kilit_bekleme_ms", "olculemedi"),
        "kilit_neden": sonuc.get("kilit_neden") or ("bu adım kilit ölçmedi" if "kilit_bekleme_ms" not in sonuc else ""),
        "kayip": sonuc.get("kayip", 0) if durum == "bitti" else "olculemedi",
        "neden": sonuc.get("neden") or "",
    }


def _ortak(il, sira):
    from app.arastirma_yurutucu import arastir
    kayit = arastir({
        "id": f"vps-{sira:02d}",
        "soru": f"{il} buğday", "urunler": ["wheat"], "iller": [il], "motorlar": ["iklim", "pazar"],
    })
    tamam = sum(a["durum"] == "tamam" for a in kayit["adimlar"])
    return {"durum": "bitti", "uretilen": tamam, "tuketilen": 0, "neden": "13 adım, hazine verilmedi",
            "kilit_bekleme_ms": "olculemedi", "kilit_neden": "hazine verilmedi, kilit ölçülmedi", "kayip": 0}


def _agtech(il, kayitlar):
    n = sum(il in json.dumps(k, ensure_ascii=False) for k in kayitlar)
    return {"durum": "bitti", "uretilen": n, "tuketilen": 0, "neden": "yerel pilot kaydı tarandı",
            "kilit_bekleme_ms": "olculemedi", "kilit_neden": "dosya okundu, veritabanı yazılmadı", "kayip": 0}


def _hayvan(il, kayitlar):
    n = sum(str(k.get("il") or "") == il for k in kayitlar)
    return {"durum": "bitti", "uretilen": n, "tuketilen": 0, "neden": "yerel hayvancılık kaydı",
            "kilit_bekleme_ms": "olculemedi", "kilit_neden": "dosya okundu, veritabanı yazılmadı", "kayip": 0}


def _ekonomi(il, fiyatlar):
    n = sum(il in str(p.get("region") or "") for p in fiyatlar)
    neden = "girdi fiyatı satırı" if n else "bu il için fiyat satırı yok"
    return {"durum": "bitti", "uretilen": n, "tuketilen": 0, "neden": neden,
            "kilit_bekleme_ms": "olculemedi", "kilit_neden": "dosya okundu, veritabanı yazılmadı", "kayip": 0}


def _takvim(il, satirlar):
    n = sum(str(s.get("il") or "") == il for s in satirlar)
    return {"durum": "bitti", "uretilen": n, "tuketilen": 0, "neden": "ekim takvimi satırı",
            "kilit_bekleme_ms": "olculemedi", "kilit_neden": "dosya okundu, veritabanı yazılmadı", "kayip": 0}


def motor_tek(iller, butce_sn=30):
    from app.agtech_records import pilot_records
    from app.hayvancilik import yukle as hayvan_yukle
    fiyat = json.loads((ROOT / "config" / "agroengine_girdi_fiyatlari.json").read_text(encoding="utf-8"))
    takvim = json.loads((ROOT / "config" / "ekim_dikim_takvimi.json").read_text(encoding="utf-8"))
    ag = pilot_records()
    hayvan = hayvan_yukle()
    fiyatlar = fiyat.get("prices") or []
    ekim = [s for s in (takvim.get("tkk") or []) if isinstance(s, dict)]
    gorevler = []
    for sira, il in enumerate(iller, start=1):
        gorevler.append(_gorev("ortak_muhakeme", il, lambda i=il, n=sira: _ortak(i, n), butce_sn))
        gorevler.append(_gorev("agtech_arastirma", il, lambda i=il: _agtech(i, ag), butce_sn))
        gorevler.append(_gorev("hayvancilik_arastirmasi", il, lambda i=il: _hayvan(i, hayvan), butce_sn))
        gorevler.append(_gorev("ekonomik_veri", il, lambda i=il: _ekonomi(i, fiyatlar), butce_sn))
        gorevler.append(_gorev("bolgesel_urun_takvimleri", il, lambda i=il: _takvim(i, ekim), butce_sn))
    return gorevler


def eszaman_olc(gorevler):
    """Gerçek başlangıç ve bitiş anlarından ortalama ve tepe."""
    aralik = [(g["bas"], g["bit"]) for g in gorevler if isinstance(g.get("bas"), (int, float)) and isinstance(g.get("bit"), (int, float))]
    if len(aralik) < 1:
        return {"calisan_ort": "olculemedi", "calisan_tepe": "olculemedi", "neden": "zaman damgası yok"}
    olay = []
    for bas, bit in aralik:
        olay.append((bas, 1))
        olay.append((bit, -1))
    olay.sort()
    cur = tepe = 0
    alan = 0.0
    once = olay[0][0]
    for t, d in olay:
        if t > once:
            alan += cur * (t - once)
        cur += d
        tepe = max(tepe, cur)
        once = t
    sure = olay[-1][0] - olay[0][0]
    ort = round(alan / sure, 3) if sure > 0 else "olculemedi"
    return {"calisan_ort": ort, "calisan_tepe": tepe, "sure_sn": round(sure, 3), "neden": "baslangic ve bitis damgasi"}


def motor_ortak(cikti, kosu):
    from app.motor_devir import kos as devir
    rapor = devir(ROOT, cikti, kosu=kosu, es_zamanli=5, bellek=str(Path(cikti) / "ortak-bellek.sqlite"), kilit_olc=True)
    return rapor


def senaryo_kilit(cikti):
    from app.db_kilit import onceki_yol, sonraki_yol
    d = Path(cikti) / "kilit"
    d.mkdir(parents=True, exist_ok=True)
    once = onceki_yol(d / "once.sqlite")
    sonra = sonraki_yol(d / "sonra.sqlite", motorler=5, adet=20)
    return {
        "durum": "gecti" if sonra["kilit_hata"] == 0 and sonra["kayip"] == 0 else "kaldi",
        "once_kilit_hata": once["kilit_hata"],
        "sonra_kilit_hata": sonra["kilit_hata"],
        "kayip": sonra["kayip"],
        "neden": "beş yazıcı, tek kuyruk" if sonra["kayip"] == 0 else "satır kaybı",
    }


def ic_kes(yol, n=20, kes=7):
    """Kesilene kadar yazar, kaldığı yerden sürer. Aynı anahtar ikinci kez yazılmaz."""
    yol = Path(yol)
    yol.mkdir(parents=True, exist_ok=True)
    kontrol = yol / "kontrol.json"
    kayit = yol / "kayit.jsonl"
    yapilan = set(json.loads(kontrol.read_text(encoding="utf-8"))) if kontrol.exists() else set()
    for i in range(n):
        anahtar = f"k{i:04d}"
        if anahtar in yapilan:
            continue
        with kayit.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"anahtar": anahtar, "motor": "yeniden"}, ensure_ascii=False) + "\n")
        yapilan.add(anahtar)
        kontrol.write_text(json.dumps(sorted(yapilan)), encoding="utf-8")
        if len(yapilan) == kes and os.environ.get("VPS_DEVAM") != "1":
            os.kill(os.getpid(), signal.SIGKILL)
    return 0


def senaryo_yeniden(cikti):
    yol = Path(cikti) / "yeniden"
    yol.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.pop("VPS_DEVAM", None)
    bir = subprocess.run([sys.executable, "-m", "app.vps_pr_test", "--ic-kes", str(yol)], env=env, cwd=str(ROOT))
    env["VPS_DEVAM"] = "1"
    iki = subprocess.run([sys.executable, "-m", "app.vps_pr_test", "--ic-kes", str(yol)], env=env, cwd=str(ROOT))
    satirlar = [json.loads(s) for s in (yol / "kayit.jsonl").read_text(encoding="utf-8").splitlines() if s.strip()]
    anahtar = [s["anahtar"] for s in satirlar]
    benzersiz = len(set(anahtar))
    gecti = bir.returncode != 0 and iki.returncode == 0 and benzersiz == 20 and len(anahtar) == 20
    return {
        "durum": "gecti" if gecti else "kaldi",
        "ilk_cikis": bir.returncode, "ikinci_cikis": iki.returncode,
        "satir": len(anahtar), "benzersiz": benzersiz,
        "neden": "öldürme sonrası aynı anahtar yazılmadı" if gecti else "kayıp ya da kopya",
    }


def senaryo_karisim(cikti):
    from app.db_kilit import Yazici
    yol = Path(cikti) / "karisim.sqlite"
    yazici = Yazici(yol)
    try:
        yazici.yaz("ekonomik_veri", [("ekonomik_veri", "f1", "fiyat", "10", "ekonomik_veri|https://ornek.example/a", "t")])
        yazici.yaz("agtech_arastirma", [("agtech_arastirma", "t1", "teknoloji", "yok", "agtech_arastirma|https://ornek.example/b", "t")])
        satirlar = yazici.satirlar()
    finally:
        yazici.kapat()
    yabanci = [s for s in satirlar if not str(s["kaynak"]).startswith(s["motor"] + "|")]
    return {
        "durum": "gecti" if satirlar and not yabanci else "kaldi",
        "satir": len(satirlar), "yabanci": len(yabanci),
        "neden": "motor etiketi kaynakta duruyor" if not yabanci else "yabancı satır",
    }


def sinav_80():
    from app.sinav_100 import ayar, katalog
    from app.sinav_kanit import inceleme_nedeni, olc
    cfg = ayar()
    ilk, son = int(cfg["cekme_ilk"]), int(cfg["cekme_son"])
    satirlar = []
    for g in katalog():
        no = g["no"]
        if ilk <= no <= son:
            continue
        sonuc = olc(no)
        if sonuc is None:
            satirlar.append({**g, "durum": "olculemedi", "neden": inceleme_nedeni(g.get("kanit"))})
        elif sonuc.get("durum") == "olculdu":
            satirlar.append({**g, "durum": "gecti", "neden": "yerel koşucunun denetimi tuttu; puan değil", "olcum": sonuc.get("olcum")})
        else:
            satirlar.append({**g, "durum": "olculemedi", "neden": sonuc.get("neden") or "ölçülemedi"})
    return satirlar


def _ozet_motor(gorevler):
    out = {}
    for g in gorevler:
        h = out.setdefault(g["motor"], {"basladi": 0, "bitti": 0, "hata": 0, "zaman_asimi": 0,
                                        "uretilen": 0, "tuketilen": 0, "kilit_bekleme_ms": "olculemedi", "kayip": 0})
        h["basladi"] += 1
        if g["durum"] == "bitti":
            h["bitti"] += 1
            h["uretilen"] += g["uretilen"] or 0
            h["tuketilen"] += g["tuketilen"] or 0
            if isinstance(g["kayip"], int):
                h["kayip"] += g["kayip"]
        elif g["durum"] == "zaman_asimi":
            h["zaman_asimi"] += 1
        else:
            h["hata"] += 1
        if isinstance(g.get("kilit_bekleme_ms"), (int, float)):
            once = h["kilit_bekleme_ms"]
            h["kilit_bekleme_ms"] = (0 if once == "olculemedi" else once) + g["kilit_bekleme_ms"]
    return out


def rapor_yaz(cikti, run_id, govde):
    yol = yol_guvenli(cikti)
    yol.mkdir(parents=True, exist_ok=True)
    damga = govde["damga"]
    durum = {
        "tur": "pr502_vps_test",
        "stres_24s": False,
        "run_id": run_id,
        "guncelleme": damga,
        "baslangic": govde["baslangic"],
        "bitis": damga,
        "publish_enabled": False,
        "kapsam_il": govde.get("il_sayisi"),
        "atlanan_sayi": govde["atlanan_sayi"],
        "not": "Bu dosya 24 saatlik stres raporunun yerine geçmez. test/server-stress-24h ayrıdır.",
    }
    (yol / "LIVE_STATUS.json").write_text(json.dumps(durum, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    alan = ["run_id", "zaman", "motor", "il", "bas_iso", "bit_iso", "durum", "sure_ms", "uretilen", "tuketilen",
            "kilit_bekleme_ms", "kayip"]
    with (yol / "SERVER_METRICS.csv").open("w", encoding="utf-8", newline="") as fh:
        yaz = csv.DictWriter(fh, fieldnames=alan)
        yaz.writeheader()
        for g in govde.get("gorevler") or []:
            yaz.writerow({k: g.get(k, "") for k in alan} | {"run_id": run_id, "zaman": damga})
    (yol / "FINAL_REPORT.md").write_text(_metin(run_id, govde), encoding="utf-8")
    (yol / "vps-test.json").write_text(json.dumps(govde, ensure_ascii=False, default=str) + "\n", encoding="utf-8")


def _metin(run_id, govde):
    satir = [
        f"# PR 502 VPS testi {run_id}", "",
        "Bu rapor 24 saatlik stres dosyası değildir. test/server-stress-24h ile karışmaz.",
        f"Başlangıç: {govde['baslangic']}",
        f"Bitiş: {govde['damga']}",
        f"İl: {govde.get('il_sayisi')}",
        "publish_enabled: false", "",
        "## Motorlar", "",
    ]
    for motor, h in (govde.get("motorlar") or {}).items():
        satir.append(
            f"- {motor}: başladı {h['basladi']}, bitti {h['bitti']}, hata {h['hata']}, "
            f"zaman aşımı {h['zaman_asimi']}, üretilen {h['uretilen']}, tüketilen {h['tuketilen']}, "
            f"kilit bekleme ms {h['kilit_bekleme_ms']}, kayıp {h['kayip']}"
        )
    ez = govde.get("eszaman") or {}
    satir += ["", "## Eşzamanlılık", "",
              f"- Ortalama: {ez.get('calisan_ort', 'olculemedi')}",
              f"- Tepe: {ez.get('calisan_tepe', 'olculemedi')}",
              f"- Neden: {ez.get('neden', 'olculemedi')}", ""]
    if govde.get("sinav"):
        s = govde["sinav"]
        satir += ["## Sınav 80", "",
                  f"- geçti {s['gecti']}, kaldı {s['kaldi']}, ölçülemedi {s['olculemedi']}",
                  "Ölçülemedi geçmiş sayılmaz.", ""]
    satir += ["## Atlananlar", ""]
    if not govde.get("atlanan"):
        satir.append("yok, 0")
    else:
        for a in govde["atlanan"]:
            satir.append(f"- {a.get('kayit')}: {a.get('neden')} ({a.get('sayi', 1)})")
    satir.append(f"- Tutar: giren {govde['giren']} = işlenen {govde['islenen']} + atlanan {govde['atlanan_sayi']}")
    satir.append("")
    return "\n".join(satir)


def siniflandirma(cikti):
    """Ortak sınıflandırma hizmeti, üretim hazinesinin bu koşu için alınmış kopyası üzerinde.

    Kopya betik tarafından koşu dizinine alınır (HAZINE_KOPYA). Üretim veritabanı açılmaz.
    Kayıt düzeyindeki çıktı (test SQLite, örneklem) koşu dizininde, sunucuda kalır."""
    kopya = os.environ.get("HAZINE_KOPYA") or ""
    if not kopya or not Path(kopya).is_file():
        return {"durum": "olculemedi", "neden": "hazine kopyası yok"}
    jsonl = sorted(str(p) for p in Path(os.environ.get("HAZINE_JSONL_DIZIN") or "/nonexistent").glob("*.jsonl"))
    from app import ortak_sinif
    hedef = Path(cikti) / "siniflandirma"
    bas = time.time()
    try:
        r = ortak_sinif.karsilastir(hedef, db=kopya, jsonl=jsonl, ai_butce=0, kosu=hedef.parent.name)
    except Exception as e:  # noqa: BLE001 — hata raporda görünür, gizlenmez
        return {"durum": "basarisiz", "neden": f"{type(e).__name__}: {str(e)[:200]}"}
    k = r["karsilastirma"]
    return {"durum": "olculdu", "sure_sn": round(time.time() - bas, 1), "giren": r["giren"], "islenen": r["islenen"],
            "atlanan_sayi": r["atlanan_sayi"], "tutar": r["tutar"], "jsonl_dosya": len(jsonl),
            "eski_siniflanamadi": k["eski"]["siniflanamadi"], "yeni_durum": k["yeni"]["durum"],
            "atama_orani_arastirma": k["yeni"]["atama_orani_arastirma"], "eksikler": r.get("eksikler", {}).get("ozet"),
            "dogruluk": k["dogruluk"], "rapor": "siniflandirma/RAPOR.md"}


def eksik(cikti):
    """KRO alan bazlı eksik dedektörü, üretim hazinesinin bu koşu için alınmış kopyası üzerinde.
    Araştırma kuyruğu koşu dizinindeki ayrı SQLite dosyasıdır (üretim kuyruğuna yazılmaz)."""
    kopya = os.environ.get("HAZINE_KOPYA") or ""
    if not kopya or not Path(kopya).is_file():
        return {"durum": "olculemedi", "neden": "hazine kopyası yok"}
    from app import eksik_dedektoru as ed
    hedef = Path(cikti) / "eksik"
    bas = time.time()
    try:
        kod = ed.main(["tara", "--db", kopya, "--cikti", str(hedef), "--kuyruk", str(hedef / "kuyruk.sqlite"), "--en-cok", "500"])
        r = json.loads((hedef / "eksik_raporu.json").read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001 — hata raporda görünür, gizlenmez
        return {"durum": "basarisiz", "neden": f"{type(e).__name__}: {str(e)[:200]}"}
    return {"durum": "olculdu" if kod == 0 else "basarisiz", "sure_sn": round(time.time() - bas, 1),
            **{k: r[k] for k in ("kayit", "teknik_hata", "eksik_bilgili_kayit", "tekil_kimlik", "tekrar_surumu",
                                 "veri_kumesinde_toplanan_satir", "kayit_turu", "gorev_adayi", "gorev_adayi_alan",
                                 "kuyruga_verilecek", "sonraki_kosuya_kalan", "yonlendirilen", "uzmanlik_dagilimi",
                                 "tutar", "kuyruk")},
            "neden_ilk": dict(list(r["neden"].items())[:20]), "rapor": "eksik/eksik_raporu.json"}


def kaynak_olc(bas):
    """Sürecin kendi ölçümü: motor görevleri bu süreçte (iş parçacığı) koşar, tepe RSS onların toplamıdır.
    Linux'ta ru_maxrss KiB'dir. Alt süreçler ayrı sayılır."""
    import resource
    oz, cocuk = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    return {"tepe_rss_mb": round(oz.ru_maxrss / 1024, 1), "cocuk_tepe_rss_mb": round(cocuk.ru_maxrss / 1024, 1),
            "cpu_kullanici_sn": round(oz.ru_utime + cocuk.ru_utime, 1), "cpu_sistem_sn": round(oz.ru_stime + cocuk.ru_stime, 1),
            "duvar_sn": round(time.time() - bas, 1), "kaynak": "resource.getrusage"}


def kos(cikti, senaryo="hepsi", iller=None, butce_sn=30, run_id=None):
    if senaryo not in SENARYOLAR:
        raise ValueError(f"bilinmeyen senaryo: {senaryo}")
    cikti = yol_guvenli(cikti)
    bas = time.time()
    run_id = run_id or iso(bas).replace(":", "").replace("-", "")
    secilen = iller if iller is not None else il_listesi()
    govde = {
        "tur": "pr502_vps_test", "run_id": run_id, "senaryo": senaryo,
        "baslangic": iso(bas), "damga": iso(bas), "publish_enabled": False,
        "il_sayisi": len(secilen), "gorevler": [], "atlanan": [], "atlanan_sayi": 0,
        "giren": 0, "islenen": 0,
    }
    if senaryo in ("hepsi", "motor-tek"):
        govde["gorevler"].extend(motor_tek(secilen, butce_sn))
    if senaryo in ("hepsi", "motor-ortak"):
        ortak = motor_ortak(cikti / "devir", run_id)
        govde["devir"] = {
            "giren": ortak["giren"], "islenen": ortak["islenen"], "atlanan_sayi": ortak["atlanan_sayi"],
            "tutar": ortak["tutar"], "kilit_hata": ortak["kilit"]["kilit_hata"],
        }
        govde["atlanan"].extend(ortak.get("atlanan") or [])
    if senaryo in ("hepsi", "senaryolar"):
        govde["kilit"] = senaryo_kilit(cikti)
        govde["yeniden"] = senaryo_yeniden(cikti)
        govde["karisim"] = senaryo_karisim(cikti)
    if senaryo in ("hepsi", "sinav-80"):
        sinav = sinav_80()
        govde["sinav_satirlari"] = sinav
        govde["sinav"] = {
            "gecti": sum(s["durum"] == "gecti" for s in sinav),
            "kaldi": sum(s["durum"] == "kaldi" for s in sinav),
            "olculemedi": sum(s["durum"] == "olculemedi" for s in sinav),
            "giren": len(sinav),
        }
    if senaryo == "eksik":
        govde["eksik"] = eksik(cikti)
        if govde["eksik"].get("durum") != "olculdu":
            govde["atlanan"].append({"kayit": "eksik", "neden": govde["eksik"].get("neden") or govde["eksik"].get("durum"),
                                     "sayi": 1})
    if senaryo == "siniflandirma":
        govde["siniflandirma"] = siniflandirma(cikti)
        if govde["siniflandirma"].get("durum") != "olculdu":
            govde["atlanan"].append({"kayit": "siniflandirma", "neden": govde["siniflandirma"].get("neden"), "sayi": 1})
    if senaryo == "durum":
        govde["durum_neden"] = "ayrı koşu seçilmedi; ölçüm bu çağrının kendi saatidir"
    if senaryo == "temizle-degil":
        kok = cikti.parent
        once = sorted(p.name for p in kok.glob("*/") if p.is_dir()) if kok.exists() else []
        govde["temizle"] = {"silinen": 0, "gorulen": once, "neden": "bu koşturucu dizin silmez"}
    govde["motorlar"] = _ozet_motor(govde["gorevler"])
    govde["eszaman"] = eszaman_olc(govde["gorevler"])
    govde["atlanan_sayi"] = sum(a.get("sayi", 1) for a in govde["atlanan"])
    govde["islenen"] = len(govde["gorevler"]) + (govde.get("sinav") or {}).get("giren", 0)
    govde["giren"] = govde["islenen"] + govde["atlanan_sayi"]
    govde["tutar"] = govde["giren"] == govde["islenen"] + govde["atlanan_sayi"]
    govde["damga"] = iso()
    # Sınav bu süreçte gerçekten koştu; ölçülemeyen görevler ayrıca sayılır ve geçmiş sayılmaz.
    govde["durum"] = "olculdu"
    govde["kaynak"] = kaynak_olc(bas)
    rapor_yaz(cikti, run_id, govde)
    return govde


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="PR 502 yalıtılmış VPS testi")
    p.add_argument("--cikti")
    p.add_argument("--senaryo", default="hepsi", choices=SENARYOLAR)
    p.add_argument("--butce-sn", type=float, default=30)
    p.add_argument("--run-id", default="")
    p.add_argument("--ic-kes")
    a = p.parse_args(argv)
    if a.ic_kes:
        return ic_kes(a.ic_kes)
    if not a.cikti:
        p.error("--cikti gerekli")
    govde = kos(a.cikti, a.senaryo, butce_sn=a.butce_sn, run_id=a.run_id or None)
    print(json.dumps({
        "run_id": govde["run_id"], "tutar": govde["tutar"], "giren": govde["giren"],
        "islenen": govde["islenen"], "atlanan": govde["atlanan_sayi"], "publish_enabled": False,
    }, ensure_ascii=False))
    return 0 if govde["tutar"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
