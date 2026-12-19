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
SENARYOLAR = ("hepsi", "motor-tek", "motor-ortak", "senaryolar", "sinav-80", "durum", "temizle-degil", "siniflandirma", "eksik",
              "kimlik-v2")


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



# ---------------------------------------------------------------- kimlik-v2 senaryosu (açık seçim; issue #511)
# Yalnız --senaryo kimlik-v2 ile çalışır. Diğer senaryolar ve kimlik v1 varsayılanı değişmez.
KIMLIK_V2 = "kimlik-v2"
KIMLIK_V2_T5_ANAHTAR = "app.kayit_kimligi:yeni_anahtar"
KIMLIK_V2_T5_KATMAN = "app.kayit_kimligi:KimlikKatmani"
ADAY_DEPOLAR = ("turkey_candidates", "world_candidates")


def _kv2_sorgu(db, sql, arg=()):
    import sqlite3
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return con.execute(sql, arg).fetchall()
    finally:
        con.close()


def _kv2_tablolar(db):
    return {r[0] for r in _kv2_sorgu(db, "SELECT name FROM sqlite_master WHERE type='table'")}


def _kv2_say(db, tablo):
    return _kv2_sorgu(db, f'SELECT COUNT(*) FROM "{tablo}"')[0][0] if tablo in _kv2_tablolar(db) else None


def _kv2_aday_inceleme(db):
    return _kv2_sorgu(db, "SELECT i.* FROM inceleme_kuyrugu i WHERE i.anahtar LIKE 'turkey_candidates|%' "
                          "OR i.anahtar LIKE 'world_candidates|%' ORDER BY i.anahtar")


def kimlik_v2_adim_olcumu(db, adim, v1_aday=None):
    """Bir adım sonrası salt okunur mutabakat sayıları."""
    t = _kv2_tablolar(db)
    m = {"adim": adim}
    for tb in ("sinif_gecmisi", "inceleme_kuyrugu", "anahtar_eslesme", "eslesme_inceleme", "inceleme_eslesme",
               "gelis_gecmisi", "gelis_kosulari", "kosu"):
        m[tb] = _kv2_say(db, tb)
    aday = _kv2_aday_inceleme(db) if "inceleme_kuyrugu" in t else []
    m["inceleme_aday_satir"] = len(aday)
    m["aday_anahtar"] = _kv2_sorgu(db, "SELECT COUNT(DISTINCT anahtar) FROM sinif_gecmisi WHERE depo IN (?, ?)",
                                   ADAY_DEPOLAR)[0][0] if "sinif_gecmisi" in t else None
    m["karar_aktarildi_sifirdan_farkli"] = (_kv2_sorgu(db, "SELECT COUNT(*) FROM inceleme_eslesme WHERE karar_aktarildi<>0")[0][0]
                                           if "inceleme_eslesme" in t else None)
    if "gelis_kosulari" in t:
        m["gelis_kosulari_satirlar"] = [list(r) for r in _kv2_sorgu(db, "SELECT sira, kosu, budandi FROM gelis_kosulari ORDER BY sira")]
    if v1_aday is not None:
        s = set(aday)
        m["v1_inceleme_aday_korunan"] = sum(1 for x in v1_aday if x in s)
        m["v1_inceleme_aday_toplam"] = len(v1_aday)
    return m


def _kv2_yinelenen_mutabakat(kopya):
    """v1 anahtarındaki yinelenen_anahtar ve dört sınıflı ayrımı (ortak_sinif.mutabakat_ayrimi ile aynı tanım)."""
    from collections import Counter, defaultdict
    from app import ortak_sinif as o
    from app.kayit_kimligi import kayit_ozeti
    anahtarlar, gruplar, giren = Counter(), defaultdict(list), 0
    for ham in o.hazine_kayitlari(str(kopya)):
        giren += 1
        h = o.kayit_hazirla(ham)
        anahtarlar[h["anahtar"]] += 1
        gruplar[h["anahtar"]].append((kayit_ozeti(ham), str(h["depo"]).split(":")[0]))
    ayrim = o.mutabakat_ayrimi(gruplar)
    yinelenen = sum(v - 1 for v in anahtarlar.values() if v > 1)
    return {"girdi": giren, "farkli_anahtar": len(anahtarlar), "yinelenen_anahtar": yinelenen, **ayrim,
            "mutabakat_tutar": sum(ayrim.values()) == yinelenen}


def _kv2_gorev(kopya):
    """Görev adayları v1 / v2 ve v1→v2 görev eşleme planı (salt hesap; kuyruğa yazılmaz)."""
    from app import eksik_dedektoru as ed
    from app import ortak_sinif as o
    v1, s1 = ed.tara(o.hazine_kayitlari(str(kopya)), kimlik_surumu=1)
    r1, _ = ed.rapor(v1, s1, None)
    es = {}
    v2, s2 = ed.tara(o.hazine_kayitlari(str(kopya)), kimlik_surumu=2, eslesme=es)
    r2, _ = ed.rapor(v2, s2, None)
    plan = ed.gorev_eslesme_planla(v1, v2, es)
    return {"v1_gorev_adayi": r1.get("gorev_adayi"), "v2_gorev_adayi": r2.get("gorev_adayi"),
            "eslesme_cifti": len(es),
            "gorev_eslesme": {k: v for k, v in plan.items() if k not in ("satirlar", "eslenemeyen", "yeni_eksik_gorevler")}}


def _kv2_t5(kopya, hedef):
    """T5'i (ve kök süreçteki T6 kaynak SHA denetimini) ayrı süreçte, aynı koşu kopyası üzerinde çalıştırır."""
    betik = ROOT / "scripts" / "tekrar_anahtar_dogrula.py"
    komut = [sys.executable, str(betik), "--kaynak", str(kopya), "--cikti", str(hedef),
             "--yeni-anahtar", KIMLIK_V2_T5_ANAHTAR, "--kimlik-katmani", KIMLIK_V2_T5_KATMAN, "--senaryo", "T5"]
    k = subprocess.run(komut, cwd=str(ROOT), capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH=str(ROOT), PYTHONHASHSEED="0"))
    rapor_yol = hedef / "rapor" / "rapor.json"
    sonuc = {"komut": " ".join(komut[1:]), "cikis_kodu": k.returncode}
    if not rapor_yol.exists():
        sonuc.update(durum="olculemedi", neden="T5 raporu yazılmadı", stderr=k.stderr[-2000:])
        return sonuc
    r = json.loads(rapor_yol.read_text(encoding="utf-8"))
    t5 = ((r.get("isci") or {}).get("senaryolar") or {}).get("T5") or {}
    t6 = r.get("T6") or {}
    sonuc.update({
        "genel_sonuc": r.get("genel_sonuc"), "isci_durumu": r.get("isci_durumu"),
        "genel_sonuc_notu": "yalnız T5 seçildiği için T1–T4 'kosulmadi' sayılır ve genel sonuç EKSIK olabilir; "
                            "karar T5 durumu ve T6 ile verilir",
        "t5_durum": t5.get("durum"), "t5_durdu": t5.get("durdu"), "t5_ayrinti": t5.get("ayrinti"),
        "ikinci_kosu_tablo_artisi": t5.get("ikinci_kosu_tablo_artisi"),
        "beklenen_artis_sayisi": t5.get("beklenen_artis_sayisi"),
        "zorunlu_artis_olculen": t5.get("zorunlu_artis_olculen"),
        "ikinci_kosu_yeni_surum": t5.get("ikinci_kosu_yeni_surum"),
        "icerik_butunlugu_sorunlar": (t5.get("icerik_butunlugu") or {}).get("sorunlar"),
        "icerik_butunlugu_olcum": (t5.get("icerik_butunlugu") or {}).get("olcum"),
        "t6_durum": t6.get("durum"), "t6_kaynak_sha256_once": t6.get("kaynak_sha256_once"),
        "t6_kaynak_sha256_sonra": t6.get("kaynak_sha256_sonra"),
        "rapor": str(rapor_yol.relative_to(hedef.parent)),
    })
    sonuc["durum"] = "gecti" if (t5.get("durum") == "gecti" and t6.get("durum") == "gecti") else "basarisiz"
    return sonuc


def kimlik_v2_kontrolleri(r):
    """Tutarsızlık listesi. Boş liste: senaryo geçer."""
    h = []
    a = r.get("adimlar") or {}
    v1, t1, t2 = a.get("v1") or {}, a.get("v2_1") or {}, a.get("v2_2") or {}
    if not v1 or not t1 or not t2:
        return ["adım ölçümleri eksik"]
    if v1.get("kosu") not in (0, None):
        h.append(f"v1 sonrası kosu tablosu {v1.get('kosu')} satır (beklenen 0)")
    for ad, m in (("v2_1", t1), ("v2_2", t2)):
        if m.get("kosu") != 0:
            h.append(f"{ad} sonrası kosu tablosu {m.get('kosu')} satır (beklenen 0)")
        if m.get("karar_aktarildi_sifirdan_farkli") != 0:
            h.append(f"{ad}: karar_aktarildi<>0 satır {m.get('karar_aktarildi_sifirdan_farkli')}")
        if m.get("v1_inceleme_aday_korunan") != m.get("v1_inceleme_aday_toplam"):
            h.append(f"{ad}: v1 inceleme aday satırları korunmadı "
                     f"({m.get('v1_inceleme_aday_korunan')}/{m.get('v1_inceleme_aday_toplam')})")
    if t1.get("eslesme_inceleme") != v1.get("aday_anahtar"):
        h.append(f"eslesme_inceleme {t1.get('eslesme_inceleme')} != v1 aday anahtarı {v1.get('aday_anahtar')}")
    if (t1.get("gelis_kosulari") or 0) - (v1.get("gelis_kosulari") or 0) != 1:
        h.append("v2_1 gelis_kosulari artışı +1 değil")
    if (t2.get("gelis_kosulari") or 0) - (t1.get("gelis_kosulari") or 0) != 1:
        h.append("v2_2 gelis_kosulari artışı +1 değil")
    k = r.get("v2_kosulari") or {}
    if (k.get("v2_2") or {}).get("yeni_surum_kural", 1) != 0 or (k.get("v2_2") or {}).get("yeni_surum_son", 1) != 0:
        h.append(f"v2_2 yeni_surum sıfır değil: {k.get('v2_2')}")
    yin = r.get("yinelenen_anahtar_mutabakati") or {}
    if yin.get("mutabakat_tutar") is not True:
        h.append("yinelenen_anahtar mutabakatı tutmuyor")
    g = r.get("gorev") or {}
    ge = g.get("gorev_eslesme") or {}
    if not ge or ge.get("eslenemeyen_eski_gorev") != 0 or ge.get("otomatik_devir") != 0:
        h.append(f"gorev_eslesme planı tutarsız: eslenemeyen={ge.get('eslenemeyen_eski_gorev')} "
                 f"otomatik_devir={ge.get('otomatik_devir')}")
    t5 = r.get("t5") or {}
    if t5.get("durum") != "gecti":
        h.append(f"T5 durum={t5.get('durum')} durdu={t5.get('t5_durdu')}")
    z = t5.get("zorunlu_artis_olculen") or {}
    if z.get("gelis_kosulari") != 1:
        h.append(f"T5 gelis_kosulari artışı {z.get('gelis_kosulari')} (beklenen +1)")
    if z.get("kosu") != 0:
        h.append(f"T5 kosu artışı {z.get('kosu')} (beklenen 0)")
    if t5.get("icerik_butunlugu_sorunlar"):
        h.append("T5 içerik bütünlüğü sorunları var")
    return h



def _kv2_hash(satirlar):
    import hashlib
    metin = "\n".join(json.dumps(list(r), ensure_ascii=False) for r in sorted(satirlar, key=lambda r: str(r[0])))
    return hashlib.sha256(metin.encode("utf-8")).hexdigest()


def _kv2_kuyruk_anlik(db):
    """İnceleme kuyruğunun salt okunur anlık görüntüsü: satır sayısı, tüm satırların hash'i, durum dağılımı."""
    tum = _kv2_sorgu(db, "SELECT * FROM inceleme_kuyrugu ORDER BY anahtar")
    aday = _kv2_aday_inceleme(db)
    durum = {}
    for r in tum:
        durum[str(r[8])] = durum.get(str(r[8]), 0) + 1
    return {"kuyruk": len(tum), "kuyruk_hash": _kv2_hash(tum), "aday": len(aday), "aday_hash": _kv2_hash(aday),
            "durum_dagilimi": dict(sorted(durum.items()))}


def kimlik_v2_inceleme_kaniti(v1_db, db):
    """Eski inceleme satırlarının birebir korunması, 263 belirsiz eşleşmenin durumu ve otomatik karar aktarımı.
    v1_db: v1 temel koşusunun SQLite'ı; db: v2 koşularından sonraki geçiş SQLite'ı. İkisi de salt okunur açılır."""
    eski = _kv2_aday_inceleme(v1_db)
    eski_kume = set(eski)
    simdi = _kv2_aday_inceleme(db)
    simdi_ayni = [r for r in simdi if r in eski_kume]
    eski_anahtar = {r[0] for r in eski}
    karsilik = [r for r in simdi if r[0] in eski_anahtar]
    karsilik_kume = set(karsilik)
    eksik_satir = len(eski_anahtar - {r[0] for r in karsilik})
    degisen_satir = sum(1 for r in eski if r[0] in {x[0] for x in karsilik} and r not in karsilik_kume)
    yeni = [r for r in simdi if r[0] not in eski_anahtar]
    t = _kv2_tablolar(db)
    kanit = {
        "eski_aday_satir": len(eski),
        "v2_sonrasi_ayni_anahtarli": len(karsilik),
        "birebir_ayni_satir": len(simdi_ayni),
        "full_outer_uyusmazlik": eksik_satir + degisen_satir,
        "eski_hash": _kv2_hash(eski),
        "v2_sonrasi_karsilik_hash": _kv2_hash(karsilik),
        "eski_durum": {},
        "yeni_aday_satir": len(yeni),
        "yeni_aday_kosu": {},
        "yeni_aday_durum": {},
        "yeni_aday_eski_anahtarla_ayni": sum(1 for r in yeni if r[0] in eski_anahtar),
    }
    kanit["hash_esit"] = kanit["eski_hash"] == kanit["v2_sonrasi_karsilik_hash"]
    for r in eski:
        kanit["eski_durum"][str(r[8])] = kanit["eski_durum"].get(str(r[8]), 0) + 1
    for r in yeni:
        kanit["yeni_aday_kosu"][str(r[1])] = kanit["yeni_aday_kosu"].get(str(r[1]), 0) + 1
        kanit["yeni_aday_durum"][str(r[8])] = kanit["yeni_aday_durum"].get(str(r[8]), 0) + 1
    # eski karar içeriği yeni satıra taşınmış mı: yeni satırın karar alanı (durum) bekliyor dışında mı
    kanit["yeni_aday_karar_verilmis"] = sum(1 for r in yeni if r[8] != "bekliyor")
    if "inceleme_eslesme" in t:
        kanit["karar_aktarildi_sifirdan_farkli"] = _kv2_sorgu(
            db, "SELECT COUNT(*) FROM inceleme_eslesme WHERE karar_aktarildi IS NOT 0")[0][0]
        kanit["inceleme_eslesme_dagilimi"] = [list(r) for r in _kv2_sorgu(
            db, "SELECT eski_durum, yeni_durum, karar_aktarildi, COUNT(*) FROM inceleme_eslesme GROUP BY 1, 2, 3")]
        bagli = {r[0] for r in _kv2_sorgu(db, "SELECT yeni_anahtar FROM inceleme_eslesme")}
        kanit["yeni_aday_eslesmeye_bagli"] = sum(1 for r in yeni if r[0] in bagli)
    if "eslesme_inceleme" in t:
        kanit["eslesme_inceleme_durum"] = {str(a): b for a, b in _kv2_sorgu(
            db, "SELECT durum, COUNT(*) FROM eslesme_inceleme GROUP BY 1")}
        kanit["eslesme_inceleme"] = sum(kanit["eslesme_inceleme_durum"].values())
        kanit["eslesme_inceleme_eski_kuyruk_durumu"] = {str(a): b for a, b in _kv2_sorgu(
            db, "SELECT i.durum, COUNT(*) FROM eslesme_inceleme s LEFT JOIN inceleme_kuyrugu i ON i.anahtar = s.eski_anahtar "
                "GROUP BY 1")}
    return kanit


def _kv2_gorev_iliskisi(kopya, db):
    """Yeni aday inceleme satırlarının v2 görevleriyle ilişkisi ve dökümü (salt hesap)."""
    import hashlib
    from collections import Counter, defaultdict
    from app import eksik_dedektoru as ed
    from app import ortak_sinif as o
    v1, _ = ed.tara(o.hazine_kayitlari(str(kopya)), kimlik_surumu=1)
    es = {}
    v2, _ = ed.tara(o.hazine_kayitlari(str(kopya)), kimlik_surumu=2, eslesme=es)
    plan = ed.gorev_eslesme_planla(v1, v2, es)
    aday = _kv2_aday_inceleme(db)
    yeni = [r for r in aday if r[1] != "v1"]
    bol, bir = defaultdict(set), defaultdict(set)
    for s in plan["satirlar"]:
        (bol if s["iliski"] == "bolundu" else bir)[(s["yeni_kimlik"], s["alan"])].add(s["eski_gorev_id"])
    ye = {(s["yeni_kimlik"], s["alan"]) for s in plan["yeni_eksik_gorevler"]}
    gorevler, yetim, gorevsiz = [], 0, 0
    for anahtar, _kosu, neden, _am, _ak, _g, _ag, _yk, durum, _t in yeni:
        s = v2.get(anahtar)
        if s is None:
            yetim += 1
            continue
        if not s["arastirilacak"]:
            gorevsiz += 1
        for alan in s["arastirilacak"]:
            gid = "kro-" + hashlib.sha256(json.dumps([s["kimlik"], alan], ensure_ascii=False).encode()).hexdigest()[:16]
            if (s["kimlik"], alan) in ye:
                kaynak = "yeni_eksik"
            elif (s["kimlik"], alan) in bol:
                kaynak = "bolunmus_eski_gorev"
            elif (s["kimlik"], alan) in bir:
                kaynak = "birebir_eski_gorev"
            else:
                kaynak = "iliskisiz"
            gorevler.append((anahtar, gid, alan, s["anahtar"], str(neden), str(durum), kaynak))
    say = lambda i: dict(sorted(Counter(g[i] for g in gorevler).items()))  # noqa: E731
    return {
        "yeni_aday_satir": len(yeni),
        "yetim_yeni_satir": yetim,
        "gorevsiz_yeni_satir": gorevsiz,
        "yeni_satir_gorevleri": len(gorevler),
        "iliskisiz_gorev": sum(1 for g in gorevler if g[6] == "iliskisiz"),
        "mukerrer_gorev_alan": sum(v - 1 for v in Counter((g[1], g[2]) for g in gorevler).values() if v > 1),
        "mukerrer_gorev_alan_kayit": sum(v - 1 for v in Counter((g[1], g[2], g[3]) for g in gorevler).values() if v > 1),
        "mukerrer_inceleme_anahtari": sum(v - 1 for v in Counter(r[0] for r in yeni).values() if v > 1),
        "alan": say(2), "neden": say(4), "durum": say(5), "bag_kaynagi": say(6),
        "kapsam": dict(sorted(Counter(r[0].split("|")[0] for r in yeni).items())),
        "alan_x_bag_kaynagi": {f"{a}|{b}": n for (a, b), n in sorted(Counter((g[2], g[6]) for g in gorevler).items())},
        "plan_yeni_eksik": plan["yeni_eksik"], "plan_bag": plan["bag"],
        "otomatik_devir": plan["otomatik_devir"],
    }


def kimlik_v2_kanit_kontrolleri(r):
    """Ek kanıt tutarsızlıkları: koruma, belirsiz eşleşme, yeni satır ilişkisi, tekrar koşusu."""
    h = []
    k = r.get("inceleme_kaniti")
    if not k:
        return ["inceleme kanıtı yok"]
    if k.get("full_outer_uyusmazlik") != 0 or k.get("hash_esit") is not True or \
            k.get("birebir_ayni_satir") != k.get("eski_aday_satir"):
        h.append(f"eski inceleme satırları birebir korunmadı: uyuşmazlık={k.get('full_outer_uyusmazlik')} "
                 f"hash_esit={k.get('hash_esit')}")
    if k.get("karar_aktarildi_sifirdan_farkli") != 0:
        h.append(f"karar_aktarildi<>0: {k.get('karar_aktarildi_sifirdan_farkli')}")
    if k.get("yeni_aday_karar_verilmis"):
        h.append(f"yeni inceleme satırlarında bekliyor dışı karar: {k.get('yeni_aday_karar_verilmis')}")
    if k.get("yeni_aday_eslesmeye_bagli") != k.get("yeni_aday_satir"):
        h.append("yeni inceleme satırlarının tümü inceleme_eslesme ile eski satıra bağlı değil")
    ed_durum = k.get("eslesme_inceleme_durum") or {}
    if not ed_durum or set(ed_durum) != {"inceleme_otomatik_birlestirme_yok"}:
        h.append(f"belirsiz eşleşmeler insan incelemesinde değil: {ed_durum}")
    g = r.get("yeni_satir_gorev_iliskisi")
    if not g:
        h.append("yeni satır görev ilişkisi yok")
    else:
        for alan in ("yetim_yeni_satir", "gorevsiz_yeni_satir", "iliskisiz_gorev", "mukerrer_gorev_alan",
                     "mukerrer_gorev_alan_kayit", "mukerrer_inceleme_anahtari"):
            if g.get(alan) != 0:
                h.append(f"yeni satır görev ilişkisi {alan}={g.get(alan)}")
        if g.get("yeni_aday_satir") != k.get("yeni_aday_satir"):
            h.append("yeni satır sayısı görev ilişkisinde farklı")
        if g.get("otomatik_devir") != 0:
            h.append(f"otomatik_devir={g.get('otomatik_devir')}")
    a = r.get("kuyruk_anlik") or {}
    if not all(x in a for x in ("v2_1", "v2_2", "v2_3")):
        h.append("kuyruk anlık görüntüleri eksik (v2_1, v2_2, v2_3)")
    else:
        for x, y in (("v2_1", "v2_2"), ("v2_2", "v2_3")):
            if a[x]["kuyruk_hash"] != a[y]["kuyruk_hash"] or a[x]["kuyruk"] != a[y]["kuyruk"]: \
                h.append(f"inceleme kuyruğu {x} → {y} arasında değişti")
    v3 = (r.get("v2_kosulari") or {}).get("v2_3") or {}
    if v3.get("yeni_surum_kural", 1) != 0 or v3.get("yeni_surum_son", 1) != 0:
        h.append(f"v2_3 yeni_surum sıfır değil: {v3}")
    return h

def kimlik_v2(cikti):
    """Kimlik v2 geçişi + T5, üretim hazinesinin bu koşu için alınmış tutarlı kopyası üzerinde.
    Adımlar: v1 temel koşu (kimlik v1) → v2_1 → v2_2 → v2_3 aynı SQLite üzerinde → T5 aynı kopya üzerinde."""
    import shutil
    kopya = os.environ.get("HAZINE_KOPYA") or ""
    if not kopya or not Path(kopya).is_file():
        return {"durum": "olculemedi", "neden": "hazine kopyası yok", "publish_enabled": False}
    from app import kayit_kimligi as kk
    from app import ortak_sinif as o
    hedef = Path(cikti) / KIMLIK_V2
    hedef.mkdir(parents=True, exist_ok=True)
    db = hedef / "gecis.sqlite"
    bas = time.time()
    r = {"kimlik_surumu_v1": 1, "kimlik_surumu_v2": 2, "publish_enabled": False, "adimlar": {}, "v2_kosulari": {}}
    try:
        t = time.time()
        rv1 = o.karsilastir(hedef / "v1", db=str(kopya), kosu="v1", ai_butce=0, kimlik_surumu=1)
        shutil.copyfile(hedef / "v1" / "ortak_sinif_test.sqlite", db)
        r["v1"] = {"kimlik_surumu": rv1.get("kimlik_surumu"), "giren": rv1.get("giren"), "islenen": rv1.get("islenen"),
                   "atlanan": rv1.get("atlanan_sayi"), "tutar": rv1.get("tutar"), "mutabakat": rv1.get("mutabakat"),
                   "sure_sn": round(time.time() - t, 1)}
        del rv1  # özet alanlar ayrıldı; büyük sonuç sözlüğü bellekten bırakılır
        v1_aday = _kv2_aday_inceleme(db)
        r["adimlar"]["v1"] = kimlik_v2_adim_olcumu(db, "v1")
        r["kuyruk_anlik"] = {}
        for kosu in ("v2_1", "v2_2", "v2_3"):
            t = time.time()
            x = o.calistir(o.hazine_kayitlari(str(kopya)), db, kosu=kosu, kimlik=kk.KimlikKatmani())
            kim = x.get("kimlik") or {}
            r["v2_kosulari"][kosu] = {
                "yeni_surum_kural": x["yazim"]["kural"]["yeni_surum"], "yeni_surum_son": x["yazim"]["son"]["yeni_surum"],
                "kimlik": {a: kim.get(a) for a in ("kimlik_surumu", "kayit", "eslesme_cifti", "degisen_anahtarli_kayit_cifti",
                                                    "gelis_cifti", "inceleme_eski_anahtar", "gelis_mutabakati",
                                                    "tablo_artisi", "inceleme_eslesme")},
                "sure_sn": round(time.time() - t, 1)}
            r["adimlar"][kosu] = kimlik_v2_adim_olcumu(db, kosu, v1_aday)
            r["kuyruk_anlik"][kosu] = _kv2_kuyruk_anlik(db)
            del x, kim  # sonraki koşu ve T5 öncesi koşu sonucu referansları bırakılır
        r["yinelenen_anahtar_mutabakati"] = _kv2_yinelenen_mutabakat(kopya)
        r["gorev"] = _kv2_gorev(kopya)
        r["t5"] = _kv2_t5(kopya, hedef / "t5")
        r["inceleme_kaniti"] = kimlik_v2_inceleme_kaniti(hedef / "v1" / "ortak_sinif_test.sqlite", db)
        r["yeni_satir_gorev_iliskisi"] = _kv2_gorev_iliskisi(kopya, db)
    except Exception as e:  # noqa: BLE001 — hata raporda görünür, gizlenmez
        r.update(durum="basarisiz", neden=f"{type(e).__name__}: {str(e)[:300]}")
    r["sure_sn"] = round(time.time() - bas, 1)
    if "durum" not in r:
        sorunlar = kimlik_v2_kontrolleri(r)
        sorunlar = sorunlar + kimlik_v2_kanit_kontrolleri(r)
        r["tutarsizliklar"] = sorunlar
        r["durum"] = "gecti" if not sorunlar else "basarisiz"
    (hedef / "kimlik_v2_rapor.json").write_text(json.dumps(r, ensure_ascii=False, indent=1, default=str) + "\n",
                                                encoding="utf-8")
    r["rapor"] = f"{KIMLIK_V2}/kimlik_v2_rapor.json"
    return r


def uretim_db_karsilastir(cikti):
    """Kabuğun yazdığı üretim DB önce/sonra kayıtlarını karşılaştırır. Kayıt yoksa ölçülemedi."""
    k = Path(cikti)
    o_yol, s_yol = k / "uretim-db-once.json", k / "uretim-db-sonra.json"
    if not o_yol.exists():
        return {"durum": "olculemedi", "neden": "üretim DB önce kaydı yok"}
    if not s_yol.exists():
        return {"durum": "sonra_bekleniyor", "once": json.loads(o_yol.read_text(encoding="utf-8"))}
    once = json.loads(o_yol.read_text(encoding="utf-8"))
    sonra = json.loads(s_yol.read_text(encoding="utf-8"))
    alanlar = ("db_sha256", "db_kimlik", "wal_var", "wal_sha256", "wal_kimlik")
    fark = [a for a in alanlar if once.get(a) != sonra.get(a)]
    olculemedi = once.get("db_sha256") in (None, "", "olculemedi") or sonra.get("db_sha256") in (None, "", "olculemedi")
    return {"once": once, "sonra": sonra, "farkli_alanlar": fark,
            "durum": "olculemedi" if olculemedi else ("degismedi" if not fark else "degisti")}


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
    kv2_basarisiz = None
    if senaryo == KIMLIK_V2:
        kv2 = kimlik_v2(cikti)
        kv2["uretim_db"] = uretim_db_karsilastir(cikti)
        govde["kimlik_v2"] = kv2
        sorunlar = []
        if kv2.get("durum") != "gecti":
            sorunlar.append(kv2.get("neden") or "; ".join(kv2.get("tutarsizliklar") or []) or f"durum={kv2.get('durum')}")
        # sonra kaydı kabuk tarafından senaryo bittikten sonra yazılır; o aşamada yalnız önce kaydı beklenir.
        # Önce/sonra karşılaştırmasını kapı (--kapi) yapıt dizinindeki iki kayıtla yapar.
        if kv2["uretim_db"].get("durum") not in ("degismedi", "sonra_bekleniyor"):
            sorunlar.append(f"uretim DB {kv2['uretim_db'].get('durum')}: "
                            f"{kv2['uretim_db'].get('farkli_alanlar', kv2['uretim_db'].get('neden'))}")
        if sorunlar:
            neden = " | ".join(sorunlar)
            govde["atlanan"].append({"kayit": KIMLIK_V2, "neden": neden, "sayi": 1})
            kv2_basarisiz = ("olculemedi" if kv2.get("durum") == "olculemedi" else "basarisiz", neden)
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
    kv2_islenen = 1 if (senaryo == KIMLIK_V2 and kv2_basarisiz is None) else 0
    govde["islenen"] = (len(govde["gorevler"]) + len(govde.get("sinav_satirlari") or []) + sinif_islenen + eksik_islenen
                        + kv2_islenen)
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
    elif kv2_basarisiz is not None:
        govde["durum"], govde["neden"] = kv2_basarisiz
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
    if senaryo == KIMLIK_V2:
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
    kv2 = d.get("kimlik_v2")
    if d.get("senaryo") == KIMLIK_V2 and kv2 is None:
        nedenler.append("kimlik-v2 sonucu eksik")
    elif kv2 is not None:
        if not isinstance(kv2, dict):
            nedenler.append("kimlik-v2 özeti nesne değil")
        else:
            if kv2.get("durum") != "gecti":
                nedenler.append(f"kimlik-v2 durum={kv2.get('durum')}")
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
    if d.get("kimlik_v2") is not None:
        kv2 = d["kimlik_v2"]
        print("kimlik-v2:", json.dumps({k: kv2.get(k) for k in ("durum", "tutarsizliklar", "uretim_db", "rapor")},
                                     ensure_ascii=False, default=str)[:4000])
        for ad in ("uretim-db-once.json", "uretim-db-sonra.json"):
            f = k / ad
            print(f"--- {ad}")
            print(f.read_text(encoding="utf-8") if f.exists() else "yok")
    nedenler = kapi_nedenleri(d)
    if d.get("senaryo") == KIMLIK_V2:
        udb = uretim_db_karsilastir(k)
        print("uretim_db_karsilastirma:", json.dumps({x: udb.get(x) for x in ("durum", "farkli_alanlar", "neden")},
                                                 ensure_ascii=False))
        if udb.get("durum") != "degismedi":
            nedenler.append(f"kimlik-v2 uretim DB {udb.get('durum')}: {udb.get('farkli_alanlar', udb.get('neden'))}")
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
