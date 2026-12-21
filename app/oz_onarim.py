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

import json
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
