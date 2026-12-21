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
from pathlib import Path

AYAR = Path(__file__).resolve().parents[1] / "config" / "oz_onarim.json"
VARSAYILAN = {"etkin": True, "devre_esigi": 3, "izlenen_olaylar": ["schedule", "workflow_dispatch", "workflow_run"],
              "izlenen_dal": "main"}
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
