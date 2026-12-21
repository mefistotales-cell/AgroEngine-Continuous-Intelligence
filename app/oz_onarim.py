"""Kendi kendini düzeltme: teşhis ve devre kesici (editör onayı, 21 Aralık 2026).

Seviye 1 (otomatik, güvenli): gecikmiş bir işi yeniden başlatmadan önce son koşulara bakılır. Bir koşu sürüyorsa
beklenir (üst üste yığılma olmaz). Aynı iş üst üste `devre_esigi` kez düştüyse yeniden tetikleme durur (devre
kesici): bugün Server sync'in 20'den fazla kez aynı 90 MB hatasıyla boşuna başlatılması gibi durumlar önlenir.
Başarılı bir koşu gelince devre kendiliğinden yeniden kapanır.
Seviye 2 (teşhis): hata günlüğünden bilinen imzalar tanınır; geçici mi kalıcı mı olduğu, nedeni ve önerilen
düzeltme yazılır. Düzeltme otomatik uygulanmaz; editör onayıyla PR olarak gelir.
Seviye 3 hiçbir zaman otomatik değildir: birleştirme, veri silme/geri alma, sunucu yapılandırması, sırlar, yayın.

Bu modül yalnız karar verir; ağ erişimi ve yazma yoktur (test edilebilir).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import sys
import re
import time
from pathlib import Path

AYAR = Path(__file__).resolve().parents[1] / "config" / "oz_onarim.json"
MOTOR_SOGUMA_SANIYE = 900
VARSAYILAN = {"etkin": True, "devre_esigi": 3, "motor_soguma_saniye": MOTOR_SOGUMA_SANIYE,
              "izlenen_olaylar": ["schedule", "workflow_dispatch", "workflow_run"], "izlenen_dal": "main"}
HATA = {"failure", "cancelled", "timed_out", "startup_failure"}
SURUYOR = {"queued", "in_progress", "waiting", "requested", "pending"}

# (imza, düzenli ifade, tür, neden, önerilen düzeltme). Tür "kalici" ise yeniden denemek düzeltmez.
IMZALAR = (
    ("arsiv_boyut_siniri", r"SINIR_USTU|Archive exceeds Git data branch limit|Sıkıştırma sonrası boyut sınırı aşıldı",
     "kalici", "Arşiv dosyası 90 MB sınırını aşıyor; yeniden denemek düzeltmez.",
     "Büyüyen tabloyu Parquet hazineye taşıyın (app/hazine_store.py) ya da ayrı dosyaya ayırın; data-kapisi çıktısını inceleyin."),
    ("is_zaman_asimi", r"has exceeded the maximum execution time",
     "kalici", "İş, iş akışındaki zaman sınırını aşıyor.",
     "En uzun adımı bulun (adım süreleri); sunucu durumu bayatsa önce Server sync'i düzeltin, gerekirse adımı sunucuya taşıyın."),
    ("modul_bulunamadi", r"ModuleNotFoundError|ImportError",
     "kalici", "Kod ya da ortam hatası: modül bulunamadı.",
     "PYTHONPATH ve çalışma dizinini denetleyin; testleri temiz ortamda (env -u PYTHONPATH -u PYTHONSAFEPATH) koşun."),
    ("parmak_izi", r"SERVER_HOST_FINGERPRINT eksik|parmak izi (beklenenle )?uyuşmuyor|parmak izi eşleşmedi",
     "kalici", "Sunucu SSH parmak izi eksik ya da uyuşmuyor.",
     "SERVER_HOST_FINGERPRINT sırrını sunucunun gerçek ED25519 parmak iziyle karşılaştırın; uyuşmazlık saldırı belirtisi olabilir."),
    ("sir_eksik", r"GitHub Secrets eksik",
     "kalici", "Gerekli bir GitHub sırrı tanımlı değil.", "Hata satırında adı geçen sırrı editör tanımlamalı."),
    ("motor_engeli", r"(?i)captcha|access denied|too many requests|\b403\b|\b429\b|suspended",
     "gecici", "Arama motoru istek sınırı ya da bot doğrulaması (CAPTCHA/403/429) verdi.",
     "Motoru soğuma süresince atlayın; yedek motorları kullanın."),
    ("push_yarisi", r"\[rejected\]|non-fast-forward|fetch first|failed to push some refs",
     "gecici", "data dalına aynı anda başka bir yazım oldu (yarış).", "Bir sonraki koşu yeniden dener; tekrarlarsa eşzamanlılık grubunu denetleyin."),
    ("ag_gecici", r"HTTP Error 5\d\d|Connection reset|Temporary failure in name resolution|timed out|RemoteDisconnected|"
                  r"Could not resolve host|Connection refused",
     "gecici", "Geçici ağ ya da karşı sunucu hatası.", "Bir sonraki koşu yeniden dener."),
)


def ayar_yukle(yol=AYAR):
    try:
        return {**VARSAYILAN, **json.loads(Path(yol).read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        return dict(VARSAYILAN)


def teshis(metin):
    """Hata günlüğünden bilinen imzayı bulur. Bulamazsa tür 'bilinmiyor' (sorun gizlenmez, tahmin yürütülmez)."""
    metin = metin or ""
    for imza, desen, tur, neden, oneri in IMZALAR:
        m = re.search(desen, metin)
        if m:
            bas = metin.rfind("\n", 0, m.start()) + 1
            son = metin.find("\n", m.end())
            alinti = metin[bas:son if son >= 0 else len(metin)].strip()[:300]
            return {"imza": imza, "tur": tur, "neden": neden, "oneri": oneri, "alinti": alinti}
    return {"imza": "bilinmiyor", "tur": "bilinmiyor", "neden": "Bilinen bir hata imzası bulunamadı.",
            "oneri": "Günlüğü elle inceleyin.", "alinti": ""}


def karar(kosular, ayar=None):
    """Gecikmiş bir iş için Seviye 1 kararı.

    kosular: GitHub koşuları (yeniden eskiye), alanlar: status, conclusion, event, head_branch, html_url.
    Dönüş: {"eylem": "tetikle" | "bekle" | "devre_kesik", "ardisik_hata": n, "neden": str, "son": url}."""
    ayar = ayar or ayar_yukle()
    if not ayar.get("etkin", True):
        return {"eylem": "tetikle", "ardisik_hata": 0, "neden": "öz onarım kapalı (etkin=false)", "son": None}
    olaylar = set(ayar.get("izlenen_olaylar") or VARSAYILAN["izlenen_olaylar"])
    dal = ayar.get("izlenen_dal", "main")
    ilgili = [k for k in kosular or [] if k.get("event") in olaylar and k.get("head_branch") in (dal, None)]
    if any(k.get("status") in SURUYOR for k in ilgili):
        return {"eylem": "bekle", "ardisik_hata": 0, "neden": "bir koşu zaten sürüyor ya da kuyrukta", "son": None}
    ardisik, son = 0, None
    for k in ilgili:
        if k.get("status") != "completed":
            continue
        if k.get("conclusion") in HATA:
            ardisik += 1
            son = son or k.get("html_url")
        elif k.get("conclusion") == "success":
            break
    if ardisik >= int(ayar.get("devre_esigi", 3)):
        return {"eylem": "devre_kesik", "ardisik_hata": ardisik, "son": son,
                "neden": f"son {ardisik} koşu üst üste düştü; aynı hatayı yeniden denemek düzeltmez (devre kesici)"}
    return {"eylem": "tetikle", "ardisik_hata": ardisik, "neden": "geçici gecikme; yeniden tetiklenir", "son": son}


def _motor_kosusu(conclusion):
    return {"status": "completed", "conclusion": conclusion, "event": "schedule", "head_branch": "main"}


def motor_durumu_guncelle(durum, motor, basarili, neden=None, simdi=None, ayar=None):
    """Arama motoru sonucunu ortak devre kesiciye (karar + teshis) işler.

    CAPTCHA / access denied / 403 / 429 / too many requests ('motor_engeli') doğrudan devreyi açar ve
    motoru soğuma süresince atlatır. Diğer hatalar üst üste `devre_esigi` kez olursa devre açılır.
    Başarılı bir yanıt geldiğinde devre kendiliğinden kapanır.
    """
    simdi = time.time() if simdi is None else float(simdi)
    ayar = ayar or ayar_yukle()
    esik = int(ayar.get("devre_esigi", 3))
    soguma = float(ayar.get("motor_soguma_saniye", MOTOR_SOGUMA_SANIYE))
    kayit = durum.setdefault(motor, {"kosular": [], "devre_acik_kadar": 0.0, "son_neden": None, "son_imza": None})
    if basarili:
        kayit["kosular"] = ([_motor_kosusu("success")] + kayit["kosular"])[: esik + 2]
        kayit["devre_acik_kadar"] = 0.0
        kayit["son_neden"] = None
        kayit["son_imza"] = None
        return karar(kayit["kosular"], ayar=ayar)
    t = teshis(neden or "")
    kayit["son_neden"] = str(neden or "bilinmiyor")[:120]
    kayit["son_imza"] = t["imza"]
    ek = [_motor_kosusu("failure")] * (esik if t["imza"] == "motor_engeli" else 1)
    kayit["kosular"] = (ek + kayit["kosular"])[: esik + 2]
    k = karar(kayit["kosular"], ayar=ayar)
    if k["eylem"] == "devre_kesik":
        kayit["devre_acik_kadar"] = max(float(kayit.get("devre_acik_kadar") or 0.0), simdi + soguma)
    return k


def motor_devre_karari(durum, motor, simdi=None, ayar=None):
    """Arama motoru için soğuma pencereli devre kesici kararı (karar() üzerine kurulu)."""
    simdi = time.time() if simdi is None else float(simdi)
    ayar = ayar or ayar_yukle()
    if not ayar.get("etkin", True):
        return {"eylem": "kullan", "ardisik_hata": 0, "kalan_saniye": 0.0,
                "neden": "öz onarım kapalı (etkin=false)", "imza": None}
    kayit = (durum or {}).get(motor)
    if not kayit:
        return {"eylem": "kullan", "ardisik_hata": 0, "kalan_saniye": 0.0, "neden": "motor sağlıklı", "imza": None}
    k = karar(kayit.get("kosular") or [], ayar=ayar)
    acik_kadar = float(kayit.get("devre_acik_kadar") or 0.0)
    if k["eylem"] == "devre_kesik" and simdi < acik_kadar:
        return {"eylem": "devre_kesik", "ardisik_hata": k["ardisik_hata"], "kalan_saniye": round(acik_kadar - simdi, 1),
                "neden": kayit.get("son_neden") or k["neden"], "imza": kayit.get("son_imza")}
    neden = "soğuma süresi doldu; motor yeniden denenir" if k["eylem"] == "devre_kesik" else "motor sağlıklı"
    return {"eylem": "kullan", "ardisik_hata": k["ardisik_hata"], "kalan_saniye": 0.0,
            "neden": neden, "imza": kayit.get("son_imza")}


def _durum_oku(yol):
    try:
        veri = json.loads(Path(yol).read_text(encoding="utf-8"))
        if isinstance(veri, dict):
            return {"adimlar": dict(veri.get("adimlar") or {}), "motorlar": dict(veri.get("motorlar") or {})}
    except (OSError, ValueError):
        pass
    return {"adimlar": {}, "motorlar": {}}


def _durum_yaz(yol, veri):
    p = Path(yol)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(p)


def _adimlari_oku(adimlar_yol):
    """steps.txt satırlarından (durum, ad) çiftleri: ok / FAIL / skip."""
    if not adimlar_yol or not Path(adimlar_yol).exists():
        return []
    out = []
    for line in Path(adimlar_yol).read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0] in ("ok", "FAIL", "skip"):
            out.append((parts[0], parts[1]))
    return out


def _log_kuyruk(log_yol, en_cok_bayt=32768):
    if not log_yol or not Path(log_yol).exists():
        return ""
    p = Path(log_yol)
    try:
        data = p.read_bytes()
        return data[-en_cok_bayt:].decode("utf-8", errors="replace")
    except OSError:
        return ""


def sunucu_dongusu(out, durum_yol, adimlar_yol=None, log_yol=None, simdi=None, ayar=None):
    """Sunucu döngüsü sonunda Seviye 1+2 öz-onarım: adım ve arama motoru devre kesicisi + hata teşhisi.

    Üst üste hata veren adım/motorları soğuma penceresine alır, başarıda devreyi otomatik kapatır.
    Veri silme, geri alma, sır/yapılandırma değişikliği ve yayın ASLA yapmaz.
    """
    simdi = time.time() if simdi is None else float(simdi)
    ayar = ayar or ayar_yukle()
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    durum = _durum_oku(durum_yol)
    log_metin = _log_kuyruk(log_yol)
    genel_teshis = teshis(log_metin) if log_metin else None

    adimlar = _adimlari_oku(adimlar_yol)
    duzelen_adimlar = []
    basarisiz_adimlar = []
    for d, ad in adimlar:
        if d == "skip" or ad == "oz_onarim":
            continue
        onceki = motor_devre_karari(durum["adimlar"], ad, simdi=simdi, ayar=ayar)
        if d == "ok":
            motor_durumu_guncelle(durum["adimlar"], ad, basarili=True, simdi=simdi, ayar=ayar)
            if onceki["ardisik_hata"] > 0 or onceki["eylem"] == "devre_kesik":
                duzelen_adimlar.append(ad)
        elif d == "FAIL":
            basarisiz_adimlar.append(ad)
            neden = (genel_teshis or {}).get("alinti") or f"{ad} adımı başarısız"
            motor_durumu_guncelle(durum["adimlar"], ad, basarili=False, neden=neden, simdi=simdi, ayar=ayar)

    duzelen_motorlar = []
    ts_yol = out_dir / "turkey-search.json"
    if ts_yol.exists():
        try:
            ts_veri = json.loads(ts_yol.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            ts_veri = {}
        for motor, ist in (ts_veri.get("engines") or {}).items():
            if not isinstance(ist, dict):
                continue
            sorgu = int(ist.get("sorgu") or 0)
            yanit = int(ist.get("sorgu_yaniti") or 0)
            cevapsiz = int(ist.get("cevapsiz") or 0)
            # Hiç sorgu çalıştırılmadıysa (sorgu=0, yanıt=0, cevapsız=0) motor denenmemiştir:
            # hatalı pozitif iyileşme yazılmaz, mevcut devre/soğuma durumu korunur.
            if sorgu <= 0 and yanit <= 0 and cevapsiz <= 0:
                continue
            onceki = motor_devre_karari(durum["motorlar"], motor, simdi=simdi, ayar=ayar)
            basarili = yanit > 0 and cevapsiz == 0
            nedenler = ist.get("nedenler") or {}
            neden = ", ".join(sorted(nedenler)[:3]) if isinstance(nedenler, dict) and nedenler else "cevapsız motor"
            motor_durumu_guncelle(durum["motorlar"], motor, basarili=basarili,
                                  neden=None if basarili else neden, simdi=simdi, ayar=ayar)
            if basarili and (onceki["ardisik_hata"] > 0 or onceki["eylem"] == "devre_kesik"):
                duzelen_motorlar.append(motor)

    _durum_yaz(durum_yol, durum)

    acik_adimlar = {ad: motor_devre_karari(durum["adimlar"], ad, simdi=simdi, ayar=ayar)
                    for ad in sorted(durum["adimlar"])
                    if motor_devre_karari(durum["adimlar"], ad, simdi=simdi, ayar=ayar)["eylem"] == "devre_kesik"}
    acik_motorlar = {m: motor_devre_karari(durum["motorlar"], m, simdi=simdi, ayar=ayar)
                     for m in sorted(durum["motorlar"])
                     if motor_devre_karari(durum["motorlar"], m, simdi=simdi, ayar=ayar)["eylem"] == "devre_kesik"}

    teshisler = []
    if basarisiz_adimlar and genel_teshis and genel_teshis["imza"] != "bilinmiyor":
        teshisler.append({k: genel_teshis[k] for k in ("imza", "tur", "neden", "oneri")})

    rapor = {
        "ts": datetime.fromtimestamp(simdi, tz=timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        "etkin": bool(ayar.get("etkin", True)),
        "duzey": "Seviye 1+2 (devre kesici + teşhis; otomatik veri silme ve yayın yok)",
        "incelenen_adim": sum(1 for d, a in adimlar if d != "skip" and a != "oz_onarim"),
        "basarisiz_adimlar": sorted(set(basarisiz_adimlar)),
        "devre_kesik_adimlar": acik_adimlar,
        "devre_kesik_motorlar": acik_motorlar,
        "duzelen_adimlar": sorted(set(duzelen_adimlar)),
        "duzelen_motorlar": sorted(set(duzelen_motorlar)),
        "teshisler": teshisler,
        "veri_silme": False,
        "publish_enabled": False,
    }
    (out_dir / "oz-onarim.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    return rapor


DEVRE_ATLA_CIKIS = 42
KRITIK_ADIMLAR = frozenset({"baseline", "outbox_ack", "oz_onarim", "run_ledger", "motor_sayim"})


def adim_atlanmali(durum_yol, adim, simdi=None, ayar=None):
    """cycle.sh step() öncesi devre kesici denetimi: adım soğuma süresindeyse 'devre_kesik' döner."""
    if adim in KRITIK_ADIMLAR or not durum_yol or not Path(durum_yol).exists():
        return {"eylem": "kullan", "ardisik_hata": 0, "kalan_saniye": 0.0, "neden": "adım çalıştırılır", "imza": None}
    durum = _durum_oku(durum_yol)
    return motor_devre_karari(durum["adimlar"], adim, simdi=simdi, ayar=ayar)


def main(argv=None):
    p = argparse.ArgumentParser(description="Sunucu döngüsü Seviye 1+2 öz-onarım ve devre kesici (veri silme/yayın yok)")
    p.add_argument("output", nargs="?", help="Döngü çıktı klasörü ($OUT)")
    p.add_argument("--durum", required=True, help="Kalıcı devre kesici durum dosyası ($STATE/oz-onarim-durum.json)")
    p.add_argument("--adim-kontrol", help="Belirtilen adım soğumadaysa çıkış kodu 42 ile atlama sinyali verir")
    p.add_argument("--simdi", type=float, help="Testler için isteğe bağlı unix zaman damgası")
    p.add_argument("--adimlar", help="Döngü adım günlüğü ($RUN/steps.txt)")
    p.add_argument("--log", help="Döngü hata günlüğü ($RUN/log.txt)")
    args = p.parse_args(argv)
    if args.adim_kontrol:
        k = adim_atlanmali(args.durum, args.adim_kontrol, simdi=args.simdi)
        if k["eylem"] == "devre_kesik":
            print(f"devre_kesik ({k['kalan_saniye']}s kaldı; {k['neden']})")
            return DEVRE_ATLA_CIKIS
        return 0
    if not args.output:
        p.error("output klasörü veya --adim-kontrol gerekli")
    rapor = sunucu_dongusu(args.output, args.durum, adimlar_yol=args.adimlar, log_yol=args.log, simdi=args.simdi)
    print(json.dumps({"devre_kesik_adim": len(rapor["devre_kesik_adimlar"]),
                      "devre_kesik_motor": len(rapor["devre_kesik_motorlar"]),
                      "duzelen": len(rapor["duzelen_adimlar"]) + len(rapor["duzelen_motorlar"]),
                      "teshis": len(rapor["teshisler"]), "publish_enabled": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
