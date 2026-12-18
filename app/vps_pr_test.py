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
            durum, neden = sinav_hukmu(no, sonuc.get("olcum") or {})
            satirlar.append({**g, "durum": durum, "neden": neden, "olcum": sonuc.get("olcum")})
        else:
            satirlar.append({**g, "durum": "olculemedi", "neden": sonuc.get("neden") or "ölçülemedi"})
    return satirlar


SINAV_DURUMLARI = ("gecti", "kaldi", "olculdu", "olculemedi")


def sinav_hukmu(no, olcum):
    """Yerel koşucu olculdu döndü: ölçüm yapıldı, başarı değil. Hüküm görevin kendi ölçütünden çıkar.

    gecti: ölçüm görevin başarı ölçütünü karşılıyor.
    kaldi: ölçüm görevin başarısız olduğunu gösteriyor.
    olculdu: ölçüm var ama başarı ya da başarısızlık hükmü vermiyor.
    Tanımsız görev hiçbir koşulda gecti olmaz; olculdu kalır.
    """
    no = int(no)
    if no == 8:
        # Görev 8: kaynak/dil seçiminde hafıza. Hüküm 7 davranış koşulunun tamamına bağlıdır.
        kosul = olcum.get("kosullar")
        if not isinstance(kosul, dict) or len(kosul) != 7:
            return "olculemedi", "7 davranış koşulu ölçülemedi; hüküm yok"
        kalan = sorted(k for k, v in kosul.items() if v is not True)
        ozet = (f"hafızasız çağrı {olcum.get('bos', {}).get('cagri')}, hafızalı çağrı {olcum.get('yeterli', {}).get('cagri')}, "
                f"atlanan {olcum.get('yeterli', {}).get('atlandi')}, ek_tur çağrı "
                f"{olcum.get('ek_tur_bos', {}).get('cagri')}→{olcum.get('ek_tur_atla', {}).get('cagri')}")
        if kalan:
            return "kaldi", f"davranış koşulu başarısız: {', '.join(kalan)}; {ozet}"
        return "gecti", f"7/7 davranış koşulu geçti; {ozet}; puan değil"
    if no == 36:
        # Görev 36: şekilden veri çıkarma. Şekil bloğu alınmıyorsa yetenek yok, sınanamaz.
        if olcum.get("sekil_blogu") is False:
            return "olculemedi", "şekil bloğu alınmıyor, şekilden veri çıkarma yeteneği yok; sınanamaz"
        if olcum.get("sekil_blogu") is True:
            return "olculdu", "şekil bloğu alınıyor; şekil verisi doğruluğu bu koşuda hüküm almadı"
        return "olculdu", "şekil bloğu ölçümü yok; hüküm yok"
    if no == 82:
        # Görev 82: Retry-After ve devre kesici. Koşucu ancak bütün denetimler tutunca olculdu döner.
        if olcum.get("kesici") is True and olcum.get("saniye") == 7 and olcum.get("bozuk") == 2:
            return "gecti", "Retry-After ve devre kesici denetimleri tuttu; puan değil"
        return "kaldi", "Retry-After ya da devre kesici denetimi tutmadı"
    if no == 3:
        # Görev 3: ders kaydı sayımı. Sayım, derslerin uygulandığını tek başına göstermez.
        return "olculdu", "ders kaydı sayıldı; uygulanma hükmü bu ölçümden çıkmaz"
    return "olculdu", "ölçüm var; bu görev için başarı ölçütü tanımlı değil, gecti sayılmaz"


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
                  f"- geçti {s['gecti']}, kaldı {s['kaldi']}, ölçüldü (hüküm yok) {s.get('olculdu', 0)}, "
                  f"ölçülemedi {s['olculemedi']}",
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
    jsonl_hata = os.environ.get("HAZINE_JSONL_HATA") or ""
    if jsonl_hata:
        return {"durum": "olculemedi", "neden": f"pc_import kopyalanamadı: {jsonl_hata}"}
    jsonl_dizin = os.environ.get("HAZINE_JSONL_DIZIN") or ""
    if jsonl_dizin:
        jd = Path(jsonl_dizin)
        if not jd.is_dir():
            return {"durum": "olculemedi", "neden": f"pc_import kopya dizini yok: {jd}"}
        try:
            jsonl = sorted(str(p) for p in jd.iterdir() if p.is_file() and p.suffix == ".jsonl")
        except OSError as e:
            return {"durum": "olculemedi", "neden": f"pc_import okunamadı: {type(e).__name__}: {e}"}
    else:
        jsonl = []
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
    """KRO alan bazlı eksik dedektörü, üretim hazinesinin bu koşu için alınmış tutarlı kopyası üzerinde.

    Kopya betik tarafından koşu dizinine alınır (HAZINE_KOPYA, hazine_tutarli_kopyala). Üretim veritabanı açılmaz.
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
    sonuc = {"durum": "olculdu" if kod == 0 else "basarisiz", "sure_sn": round(time.time() - bas, 1),
             **{k: r.get(k) for k in ("kayit", "teknik_hata", "karantina", "karantina_neden", "mutabakat",
                                      "eksik_bilgili_kayit", "tekil_kimlik", "tekrar_surumu",
                                      "veri_kumesinde_toplanan_satir", "kayit_turu", "gorev_adayi", "gorev_adayi_alan",
                                      "kuyrukta_mevcut", "kuyruga_verilecek", "sonraki_kosuya_kalan", "yonlendirilen",
                                      "uzmanlik_dagilimi", "tutar", "kuyruk")},
             "neden_ilk": dict(list((r.get("neden") or {}).items())[:20]), "rapor": "eksik/eksik_raporu.json"}
    if kod != 0:
        sonuc["neden"] = (f"dedektör çıkış kodu {kod}: teknik_hata={r.get('teknik_hata')} tutar={r.get('tutar')}")
    return sonuc


def eksik_sorunu(ek):
    """eksik sonucu yeşil sayılabilir mi? Sorun varsa neden metni, yoksa None."""
    if not isinstance(ek, dict):
        return "eksik özeti nesne değil"
    if ek.get("durum") != "olculdu":
        return ek.get("neden") or f"durum={ek.get('durum')}"
    if ek.get("tutar") is not True:
        return "eksik tutar=False"
    th = ek.get("teknik_hata")
    if not isinstance(th, int) or isinstance(th, bool) or th != 0:
        return f"eksik teknik_hata={th}"
    return None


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
            **{d: sum(s["durum"] == d for s in sinav) for d in SINAV_DURUMLARI},
            # Katalogdan beklenen sayı: 100 görev eksi çekme aralığı (41–60). Satır sayısı ayrı tutulur.
            "giren": sinav_beklenen(),
            "satir": len(sinav),
        }
    sinif_basarisiz = None
    eksik_basarisiz = None
    if senaryo == "eksik":
        ek = eksik(cikti)
        govde["eksik"] = ek
        sorun = eksik_sorunu(ek)
        if sorun is not None:
            govde["atlanan"].append({"kayit": "eksik", "neden": sorun, "sayi": 1})
            eksik_basarisiz = (ek.get("durum") if ek.get("durum") in ("olculemedi", "basarisiz") else "basarisiz", sorun)
    if senaryo == "siniflandirma":
        sf = siniflandirma(cikti)
        govde["siniflandirma"] = sf
        if sf.get("durum") != "olculdu" or sf.get("tutar") is not True:
            neden = sf.get("neden") or (f"durum={sf.get('durum')}" if sf.get("durum") != "olculdu" else "siniflandirma tutar=False")
            govde["atlanan"].append({"kayit": "siniflandirma", "neden": neden, "sayi": 1})
            sinif_basarisiz = (sf.get("durum") if sf.get("durum") in ("olculemedi", "basarisiz") else "basarisiz", neden)
    if senaryo == "durum":
        govde["durum_neden"] = "ayrı koşu seçilmedi; ölçüm bu çağrının kendi saatidir"
    if senaryo == "temizle-degil":
        kok = cikti.parent
        once = sorted(p.name for p in kok.glob("*/") if p.is_dir()) if kok.exists() else []
        govde["temizle"] = {"silinen": 0, "gorulen": once, "neden": "bu koşturucu dizin silmez"}
    govde["motorlar"] = _ozet_motor(govde["gorevler"])
    govde["eszaman"] = eszaman_olc(govde["gorevler"])
    # Üç sayı birbirinden bağımsız kaynaklardan gelir:
    # giren = planlanan görev (seçilen il sayısı x 5 motor + katalogdan beklenen sınav görevi + siniflandirma),
    # islenen = gerçekten kaydedilen motor görevi + sınav satırı + ölçülen siniflandirma,
    # atlanan_sayi = atlanan kayıt listesi.
    govde["atlanan_sayi"] = sum(a.get("sayi", 1) for a in govde["atlanan"])
    sinif_islenen = 1 if (senaryo == "siniflandirma" and sinif_basarisiz is None) else 0
    eksik_islenen = 1 if (senaryo == "eksik" and eksik_basarisiz is None) else 0
    govde["islenen"] = len(govde["gorevler"]) + len(govde.get("sinav_satirlari") or []) + sinif_islenen + eksik_islenen
    govde["giren"] = beklenen_giren(senaryo, secilen)
    govde["tutar"] = govde["giren"] == govde["islenen"] + govde["atlanan_sayi"]
    if "devir" in govde and govde["devir"].get("tutar") is not True:
        govde["tutar"] = False
    if "siniflandirma" in govde and govde["siniflandirma"].get("tutar") is not True and govde["siniflandirma"].get("durum") == "olculdu":
        govde["tutar"] = False
    govde["damga"] = iso()
    # Sınav bu süreçte gerçekten koştu; ölçülemeyen görevler ayrıca sayılır ve geçmiş sayılmaz.
    if sinif_basarisiz is not None:
        govde["durum"], govde["neden"] = sinif_basarisiz
    elif eksik_basarisiz is not None:
        govde["durum"], govde["neden"] = eksik_basarisiz
    else:
        govde["durum"] = "olculdu"
    govde["kaynak"] = kaynak_olc(bas)
    rapor_yaz(cikti, run_id, govde)
    return govde


MOTOR_SAYISI = 5


def sinav_beklenen():
    """Sınav 80 için beklenen görev sayısı katalogdan: 1–100 eksi çekme aralığı."""
    from app.sinav_100 import ayar, katalog
    cfg = ayar()
    ilk, son = int(cfg["cekme_ilk"]), int(cfg["cekme_son"])
    return sum(1 for g in katalog() if not (ilk <= g["no"] <= son))


def beklenen_giren(senaryo, secilen):
    """Planlanan görev sayısı. Üretilen sonuç listelerinden değil, il listesi ve katalogdan hesaplanır."""
    n = 0
    if senaryo in ("hepsi", "motor-tek"):
        n += len(secilen) * MOTOR_SAYISI
    if senaryo in ("hepsi", "sinav-80"):
        n += sinav_beklenen()
    if senaryo == "siniflandirma":
        n += 1
    if senaryo == "eksik":
        n += 1
    return n


def kapi_nedenleri(d):
    """CI kapısı: kırmızı nedenlerin listesi. Boş liste yeşil. Sınavdaki olculemedi tek başına kırmızı değildir."""
    nedenler = []
    if not isinstance(d, dict):
        return ["vps-test.json nesne değil"]
    if d.get("durum") != "olculdu":
        nedenler.append(f"durum={d.get('durum')} neden={d.get('neden', '-')}")
    if d.get("tutar") is not True:
        nedenler.append(
            f"tutar={d.get('tutar')} (giren {d.get('giren')}, işlenen {d.get('islenen')}, atlanan {d.get('atlanan_sayi')})")
    for motor, h in (d.get("motorlar") or {}).items():
        if not isinstance(h, dict):
            nedenler.append(f"motor {motor}: özet okunamadı")
            continue
        if (h.get("hata") or 0) > 0:
            nedenler.append(f"motor {motor}: hata {h.get('hata')}")
        if (h.get("zaman_asimi") or 0) > 0:
            nedenler.append(f"motor {motor}: zaman aşımı {h.get('zaman_asimi')}")
    for ad in ("kilit", "yeniden", "karisim"):
        sn = d.get(ad)
        if isinstance(sn, dict) and sn.get("durum") != "gecti":
            nedenler.append(f"senaryo {ad}: {sn.get('durum')}")
    devir = d.get("devir")
    if isinstance(devir, dict):
        if devir.get("tutar") is not True:
            nedenler.append("devir tutmadı")
        if (devir.get("kilit_hata") or 0) > 0:
            nedenler.append(f"devir kilit hatası {devir.get('kilit_hata')}")
    atlanan = d.get("atlanan_sayi")
    if not isinstance(atlanan, int) or atlanan > 0:
        nedenler.append(f"atlanan_sayi={atlanan}")
    sinav = d.get("sinav")
    if isinstance(sinav, dict) and (sinav.get("kaldi") or 0) > 0:
        nedenler.append(f"sınav kaldı {sinav.get('kaldi')}")
    for s in d.get("sinav_satirlari") or []:
        if s.get("durum") not in SINAV_DURUMLARI:
            nedenler.append(f"sınav #{s.get('no')}: bilinmeyen durum {s.get('durum')}")
    sf = d.get("siniflandirma")
    if d.get("senaryo") == "siniflandirma" and sf is None:
        nedenler.append("siniflandirma sonucu eksik")
    elif sf is not None:
        if not isinstance(sf, dict):
            nedenler.append("siniflandirma özeti nesne değil")
        else:
            if sf.get("durum") != "olculdu":
                nedenler.append(f"siniflandirma durum={sf.get('durum')} neden={sf.get('neden', '-')}")
            if sf.get("tutar") is not True:
                nedenler.append(
                    f"siniflandirma tutar={sf.get('tutar')} "
                    f"(giren {sf.get('giren')}, işlenen {sf.get('islenen')}, atlanan {sf.get('atlanan_sayi')})")
    ek = d.get("eksik")
    if d.get("senaryo") == "eksik" and ek is None:
        nedenler.append("eksik sonucu eksik")
    elif ek is not None:
        sorun = eksik_sorunu(ek)
        if sorun is not None:
            nedenler.append(f"eksik: {sorun}")
    return nedenler


def kapi_main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="VPS denemesi sonuç kapısı")
    p.add_argument("dizin", help="vps-test.json bulunan çıktı dizini")
    a = p.parse_args(argv)
    k = Path(a.dizin)
    try:
        d = json.loads((k / "vps-test.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"::error::vps-test.json okunamadı: {type(e).__name__}: {e}")
        return 1
    for ad in ("kaynak-olcum.txt", "git-sahiplik.txt", "uretim-once.txt", "uretim-sonra.txt"):
        f = k / ad
        print(f"--- {ad}")
        print(f.read_text(encoding="utf-8") if f.exists() else "yok")
    print("surec_olcumu:", json.dumps(d.get("kaynak"), ensure_ascii=False))
    print("durum:", d.get("durum"), "| neden:", d.get("neden", "-"), "| tutar:", d.get("tutar"), "| sinav:", d.get("sinav"))
    if d.get("siniflandirma") is not None:
        print("siniflandirma:", json.dumps(d.get("siniflandirma"), ensure_ascii=False)[:3000])
    if d.get("eksik") is not None:
        print("eksik:", json.dumps(d.get("eksik"), ensure_ascii=False)[:3000])
    nedenler = kapi_nedenleri(d)
    for n in nedenler:
        print(f"::error::VPS denemesi kapısı: {n}")
    if nedenler:
        return 1
    print("kapi=yesil")
    return 0


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="PR 502 yalıtılmış VPS testi")
    p.add_argument("--cikti")
    p.add_argument("--senaryo", default="hepsi", choices=SENARYOLAR)
    p.add_argument("--butce-sn", type=float, default=30)
    p.add_argument("--run-id", default="")
    p.add_argument("--ic-kes")
    p.add_argument("--kapi", help="çıktı dizinindeki vps-test.json için CI kapısı; kırmızıysa çıkış 1")
    a = p.parse_args(argv)
    if a.ic_kes:
        return ic_kes(a.ic_kes)
    if a.kapi:
        return kapi_main([a.kapi])
    if not a.cikti:
        p.error("--cikti gerekli")
    govde = kos(a.cikti, a.senaryo, butce_sn=a.butce_sn, run_id=a.run_id or None)
    print(json.dumps({
        "run_id": govde["run_id"], "tutar": govde["tutar"], "giren": govde["giren"],
        "islenen": govde["islenen"], "atlanan": govde["atlanan_sayi"], "publish_enabled": False,
    }, ensure_ascii=False))
    return 0 if (govde["tutar"] and govde.get("durum") == "olculdu") else 1


if __name__ == "__main__":
    raise SystemExit(main())
