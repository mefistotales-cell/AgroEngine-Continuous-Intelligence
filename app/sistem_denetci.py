"""AgroEngine Üst-Denetçi (Supervisor) katmanı.

Sunucu motorunu baştan sona kontrol eder (cycle.sh tazeliği, server_sync sağlığı,
kaynak çekimi başarı oranı ve devre kesici, bayat kilit dosyaları, disk/veri sağlığı
ve fail-closed publish_enabled=false değişmezi).

Güvenli Seviye-1/2 otomatik düzeltmeler (--heal):
- Bayat kilit temizliği: YALNIZCA PID ölü VE yaş eşiği aşılmışsa kilit dosyasını kaldırır.
- Devre kesici tetikleme: Tekrarlayan başarısız adım/kaynak için oz_onarim soğuma kaydı yazar.
- Bozuk JSON karantinası: Orijinal dosyayı SİLMEDEN karantina klasörüne kopyalayıp işaretler.
- Seviye-3 sorunlar: Kod/yapılandırma düzeltmesi gerektiren bulguları yapılandırılmış
  onarım kuyruğu kaydına dönüştürür (otomatik veri silme, git rollback, sır/ayar
  değişikliği ve yayınlama KESİNLİKLE yoktur).

Çok katmanlı sıfır-PII / sıfır-sır garantisi:
1. Sabit alan beyaz-listesi (allowlist): ham os.environ, traceback veya bilinmeyen anahtarlar
   rapora asla akmaz.
2. Desen + duyarlı ortam değişkeni değer maskelemesi (temizle_metin).
3. Yazma öncesi zorunlu JSON şema doğrulaması (additionalProperties: false).
4. Yazma öncesi kesin sızıntı kapısı (rapor_sizinti_denetle): sızıntı yakalarsa diske
   yazmayı reddeder (SizintiEngeliError).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app import oz_onarim

V2_KATMAN = "Ortak orchestrator"
SCHEMA_SURUMU = "1.0"
VARSAYILAN_STATE = Path("/var/lib/agroengine")
VARSAYILAN_APP = Path("/opt/agroengine/app")
RAPOR_DOSYASI = "sistem_denetci_raporu.json"
SCHEMA_YOLU = Path(__file__).resolve().parents[1] / "config" / "schemas" / "sistem_denetci_raporu.schema.json"

# Eşikler (saniye / oran / yüzde)
CYCLE_TAZELIK_ESIK_SN = 6 * 3600       # 4 saatlik zamanlayıcı için 6 saat tazelik eşiği
SYNC_TAZELIK_ESIK_SN = 8 * 3600        # server_sync / export paketi tazelik eşiği
OUTBOX_BEKLEME_ESIK_SN = 24 * 3600     # giden kutusunda takılan paket eşiği
KILIT_YAS_ESIK_SN = 4 * 3600           # agroengine-cycle.service TimeoutStartSec=4h
KAYNAK_BASARI_UYARI_ESIK = 0.85
KAYNAK_BASARI_KRITIK_ESIK = 0.50
DISK_UYARI_YUZDE = 85.0
DISK_KRITIK_YUZDE = 95.0
DEVRE_ESIGI = 3

# Sıfır PII / sıfır sır desenleri (temizleme ve yazma öncesi sızıntı kapısı için ortak)
_PEM_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z0-9 ]*PRIVATE KEY-----|$)"
)
_JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\b")
_URL_CRED_RE = re.compile(r"(?i)\b[a-z][a-z0-9+.\-]*://[^\s/:@\"']+:[^\s/@\"']+@[^\s/\"']+")
_SIR_RE = re.compile(
    r"(?i)(?:bearer\s+[A-Za-z0-9._\-]{8,}|"
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{12,}\b|"
    r"\bgithub_pat_[A-Za-z0-9_]{20,}\b|"
    r"\bsk-[A-Za-z0-9\-_]{12,}\b|"
    r"\bAIza[0-9A-Za-z\-_]{20,}\b|"
    r"\bcf_[A-Za-z0-9_\-]{12,}\b|"
    r"\b(?:PANEL_CF_ACCESS_[A-Z0-9_]+|CF-Access-Client-Secret|[A-Z0-9_]+_(?:API_KEY|TOKEN|SECRET|PASSWORD|PRIVATE_KEY))\s*[=:]\s*[^\s,;\"']+|"
    r"(?:api[_-]?key|token|secret|password|passwd|parola)\s*[=:]\s*[^\s,;\"']+)"
)
_EPOSTA_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_IBAN_RE = re.compile(r"\bTR\d{2}(?:\s?\d{4}){5}\s?\d{2}\b", flags=re.IGNORECASE)
_TEL_RE = re.compile(r"(?:\+90|0)\s*5\d{2}[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}")
_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_IPV6_RE = re.compile(
    r"(?<![A-Za-z0-9:])(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])|"
    r"(?<![A-Za-z0-9:])(?:[0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])|"
    r"(?<![A-Za-z0-9:])::(?:[0-9a-fA-F]{1,4}:){0,5}[0-9a-fA-F]{1,4}(?![A-Za-z0-9:])"
)
_EV_YOLU_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._\-]+")
_DUYARLI_ENV_AD_RE = re.compile(
    r"^(?:PANEL_CF_ACCESS_.*|.*_(?:API_KEY|TOKEN|SECRET|PASSWORD|PRIVATE_KEY))$"
)

_SIZINTI_KURALLARI: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("pem_anahtar", _PEM_RE),
    ("jwt", _JWT_RE),
    ("url_kimlik", _URL_CRED_RE),
    ("sir_anahtar", _SIR_RE),
    ("eposta", _EPOSTA_RE),
    ("iban", _IBAN_RE),
    ("telefon", _TEL_RE),
    ("ipv4", _IPV4_RE),
    ("ipv6", _IPV6_RE),
    ("ev_yolu", _EV_YOLU_RE),
)

_DURUM_ONCELIK = {"saglikli": 0, "uyari": 1, "kritik": 2}
_IZINLI_KONTROL_ADLARI = (
    "cycle",
    "server_sync",
    "kaynak_cekimi",
    "kilit_dosyalari",
    "disk_ve_veri",
    "yayin_kilidi",
)


class SizintiEngeliError(ValueError):
    """Rapor çıktısında PII veya sır sızıntısı yakalandığında diske yazmayı engeller."""


def _duyarli_ortam_degerleri(ortam: Mapping[str, str] | None = None) -> list[str]:
    kaynak = os.environ if ortam is None else ortam
    degerler: list[str] = []
    for ad, deger in kaynak.items():
        if _DUYARLI_ENV_AD_RE.match(str(ad)) and isinstance(deger, str):
            temiz = deger.strip()
            if len(temiz) >= 8:
                degerler.append(temiz)
    return degerler


def _utc_simdi(simdi: datetime | None = None) -> datetime:
    if simdi is None:
        return datetime.now(timezone.utc)
    if simdi.tzinfo is None:
        return simdi.replace(tzinfo=timezone.utc)
    return simdi.astimezone(timezone.utc)


def _iso_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ts_parse(deger: str | None) -> datetime | None:
    if not deger or not isinstance(deger, str):
        return None
    metin = deger.strip()
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            dt = datetime.strptime(metin, fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    try:
        dt = datetime.fromisoformat(metin.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def temizle_metin(
    metin: Any,
    limit: int = 240,
    *,
    ortam: Mapping[str, str] | None = None,
) -> str:
    """Metindeki olası PII, sır ve duyarlı ortam değişkeni değerlerini temizler."""
    s = str(metin) if metin is not None else ""
    for gizli in _duyarli_ortam_degerleri(ortam):
        if gizli in s:
            s = s.replace(gizli, "[GIZLI-ORTAM-SIRRI]")
    s = _PEM_RE.sub("[GIZLI-PEM]", s)
    s = _JWT_RE.sub("[GIZLI-JWT]", s)
    s = _URL_CRED_RE.sub("[GIZLI-URL]", s)
    s = _SIR_RE.sub("[GIZLI-SIR]", s)
    s = _EPOSTA_RE.sub("[GIZLI-EPOSTA]", s)
    s = _IBAN_RE.sub("[GIZLI-IBAN]", s)
    s = _TEL_RE.sub("[GIZLI-TEL]", s)
    s = _EV_YOLU_RE.sub("/home/[KULLANICI]", s)
    s = _IPV4_RE.sub("[GIZLI-IP]", s)
    s = _IPV6_RE.sub("[GIZLI-IP]", s)
    s = " ".join(s.split())
    if len(s) > limit:
        s = s[: limit - 3] + "..."
    return s


def _temizle_nesne(deger: Any, *, ortam: Mapping[str, str] | None = None) -> Any:
    if isinstance(deger, str):
        return temizle_metin(deger, limit=400, ortam=ortam)
    if isinstance(deger, list):
        return [_temizle_nesne(x, ortam=ortam) for x in deger]
    if isinstance(deger, dict):
        return {str(k): _temizle_nesne(v, ortam=ortam) for k, v in deger.items()}
    return deger


def rapor_sizinti_denetle(
    metin: str,
    *,
    ortam: Mapping[str, str] | None = None,
) -> list[str]:
    """Serileştirilmiş JSON veya Markdown çıktısında kalan PII/sır kalıplarını denetler.

    Sızıntı yoksa boş liste döndürür; varsa yalnızca kategori etiketlerini döndürür
    (gizli değerlerin kendisini asla loglamaz/döndürmez).
    """
    bulunan: list[str] = []
    for gizli in _duyarli_ortam_degerleri(ortam):
        if gizli in metin:
            bulunan.append("ortam_degiskeni_sirri")
            break
    for etiket, desen in _SIZINTI_KURALLARI:
        if desen.search(metin):
            bulunan.append(etiket)
    return bulunan


def rapor_sema_dogrula(rapor: dict[str, Any], schema_path: Path = SCHEMA_YOLU) -> None:
    """Raporu JSON şemasına (additionalProperties: false) karşı zorunlu olarak doğrular."""
    if not isinstance(rapor, dict):
        raise ValueError("Rapor bir JSON nesnesi (dict) olmalıdır.")
    if rapor.get("publish_enabled") is not False:
        raise ValueError("publish_enabled=false değişmezi ihlal edildi.")
    if rapor.get("pii_icermiyor") is not True:
        raise ValueError("pii_icermiyor=true değişmezi ihlal edildi.")

    if schema_path.exists():
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        try:
            import jsonschema  # type: ignore

            jsonschema.Draft202012Validator(schema).validate(rapor)
            return
        except ImportError:
            pass

    # jsonschema kurulu değilse çekirdek yapısal kapı
    gerekli = {
        "schema_surumu",
        "uretildi_utc",
        "mod",
        "genel_durum",
        "publish_enabled",
        "pii_icermiyor",
        "kontroller",
        "uygulanan_onarimlar",
        "onarim_kuyrugu",
        "ozet_sayilar",
    }
    if set(rapor.keys()) != gerekli:
        raise ValueError("Rapor kök alanları şema beyaz-listesiyle uyuşmuyor.")


def _guvenli_metrik_suz(deger: Any, *, derinlik: int = 0, ortam: Mapping[str, str] | None = None) -> Any:
    """Metrikler sözlüğüne yalnızca sadeleştirilmiş temel tiplerin girmesine izin verir."""
    if deger is None or isinstance(deger, (bool, int, float)):
        return deger
    if isinstance(deger, str):
        return temizle_metin(deger, limit=200, ortam=ortam)
    if derinlik >= 2:
        return temizle_metin(deger, limit=120, ortam=ortam)
    if isinstance(deger, list):
        return [_guvenli_metrik_suz(x, derinlik=derinlik + 1, ortam=ortam) for x in deger[:30]]
    if isinstance(deger, dict):
        return {
            temizle_metin(k, limit=64, ortam=ortam): _guvenli_metrik_suz(
                v, derinlik=derinlik + 1, ortam=ortam
            )
            for k, v in list(deger.items())[:30]
        }
    return temizle_metin(deger, limit=120, ortam=ortam)


def _rapor_allowlist_suz(
    ham_rapor: dict[str, Any],
    *,
    ortam: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Yalnızca şemada izin verilen sabit alanları (allowlist) seri hâle getirir."""
    kontroller_out: dict[str, Any] = {}
    ham_kontroller = ham_rapor.get("kontroller") or {}
    for ad in _IZINLI_KONTROL_ADLARI:
        k = ham_kontroller.get(ad) or {}
        durum = k.get("durum") if k.get("durum") in _DURUM_ONCELIK else "kritik"
        kontroller_out[ad] = {
            "durum": durum,
            "ozet": temizle_metin(k.get("ozet") or "Özet yok.", limit=300, ortam=ortam),
            "metrikler": _guvenli_metrik_suz(k.get("metrikler") or {}, ortam=ortam),
            "bulgular": [
                temizle_metin(b, limit=300, ortam=ortam)
                for b in (k.get("bulgular") or [])[:30]
            ],
        }

    onarimlar_out: list[dict[str, Any]] = []
    for o in (ham_rapor.get("uygulanan_onarimlar") or [])[:100]:
        onarimlar_out.append(
            {
                "seviye": 1 if o.get("seviye") == 1 else 2,
                "islem": str(o.get("islem")),
                "hedef": temizle_metin(o.get("hedef") or "bilinmiyor", limit=160, ortam=ortam),
                "sonuc": str(o.get("sonuc") or "hata"),
                "zaman_utc": str(o.get("zaman_utc") or ""),
                "aciklama": temizle_metin(o.get("aciklama") or "", limit=300, ortam=ortam),
                "karantina_yolu": (
                    temizle_metin(o["karantina_yolu"], limit=160, ortam=ortam)
                    if o.get("karantina_yolu") is not None
                    else None
                ),
            }
        )

    kuyruk_out: list[dict[str, Any]] = []
    for k in (ham_rapor.get("onarim_kuyrugu") or [])[:100]:
        kuyruk_out.append(
            {
                "id": temizle_metin(k.get("id") or "bilinmiyor", limit=80, ortam=ortam),
                "seviye": 3,
                "modul": temizle_metin(k.get("modul") or "bilinmiyor", limit=80, ortam=ortam),
                "kaynak": temizle_metin(k.get("kaynak") or "bilinmiyor", limit=120, ortam=ortam),
                "kok_neden": temizle_metin(k.get("kok_neden") or "", limit=240, ortam=ortam),
                "onerilen_duzeltme": temizle_metin(
                    k.get("onerilen_duzeltme") or "", limit=240, ortam=ortam
                ),
                "oncelik": k.get("oncelik") if k.get("oncelik") in ("yuksek", "orta", "dusuk") else "orta",
                "otomatik_degil": True,
            }
        )

    durumlar = [v["durum"] for v in kontroller_out.values()]
    genel = _en_kotu_durum(*durumlar)
    return {
        "schema_surumu": SCHEMA_SURUMU,
        "uretildi_utc": str(ham_rapor.get("uretildi_utc") or _iso_utc(_utc_simdi())),
        "mod": "heal" if ham_rapor.get("mod") == "heal" else "check",
        "genel_durum": genel,
        "publish_enabled": False,
        "pii_icermiyor": True,
        "kontroller": kontroller_out,
        "uygulanan_onarimlar": onarimlar_out,
        "onarim_kuyrugu": kuyruk_out,
        "ozet_sayilar": {
            "saglikli_kontrol": sum(1 for d in durumlar if d == "saglikli"),
            "uyari_kontrol": sum(1 for d in durumlar if d == "uyari"),
            "kritik_kontrol": sum(1 for d in durumlar if d == "kritik"),
            "uygulanan_onarim": len(onarimlar_out),
            "seviye3_kuyruk": len(kuyruk_out),
        },
    }


def _goreli_etiket(yol: Path, kok: Path) -> str:
    try:
        return str(yol.resolve().relative_to(kok.resolve()))
    except ValueError:
        return yol.name


def _atomik_metin_yaz(yol: Path, metin: str) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_name(f".{yol.name}.tmp")
    gecici.write_text(metin, encoding="utf-8")
    os.replace(gecici, yol)


def _atomik_json_yaz(yol: Path, veri: Any) -> None:
    _atomik_metin_yaz(yol, json.dumps(veri, ensure_ascii=False, indent=2) + "\n")


def raporu_guvenli_yaz(
    rapor: dict[str, Any],
    *,
    json_yol: Path | None = None,
    md_yol: Path | None = None,
    ortam: Mapping[str, str] | None = None,
) -> tuple[str, str]:
    """Raporu şema + sızıntı kapısından geçirir; yalnız ikisi de geçerse diske yazar."""
    rapor_sema_dogrula(rapor)
    json_metin = json.dumps(rapor, ensure_ascii=False, indent=2) + "\n"
    md_metin = markdown_ozet(rapor)

    json_sizinti = rapor_sizinti_denetle(json_metin, ortam=ortam)
    md_sizinti = rapor_sizinti_denetle(md_metin, ortam=ortam)
    tum_sizinti = sorted(set(json_sizinti + md_sizinti))
    if tum_sizinti:
        raise SizintiEngeliError(
            f"Rapor çıktısında PII/sır sızıntısı yakalandı, diske yazım engellendi: {', '.join(tum_sizinti)}"
        )

    if json_yol is not None:
        _atomik_metin_yaz(json_yol, json_metin)
    if md_yol is not None:
        _atomik_metin_yaz(md_yol, md_metin)
    return json_metin, md_metin


def _json_oku(yol: Path) -> tuple[Any | None, str | None]:
    """(veri, hata) döndürür; dosya yoksa (None, None)."""
    if not yol.exists():
        return None, None
    try:
        return json.loads(yol.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as exc:
        return None, temizle_metin(f"{type(exc).__name__}: {exc}", limit=160)


def rapor_ozeti(state: Path | str, simdi: datetime | None = None) -> dict[str, Any]:
    """Son raporun durum dosyasına giden kısa özeti. `okundu`, özetin alındığı andır: rapor yaşı buna göre ölçülür,
    böylece GitHub'ın eşitleme gecikmesi denetçinin susması sanılmaz. Rapor yoksa ya da bozuksa `uretildi_utc` boştur."""
    rapor, _ = _json_oku(Path(state) / RAPOR_DOSYASI)
    rapor = rapor if isinstance(rapor, dict) else {}
    kontroller = rapor.get("kontroller") if isinstance(rapor.get("kontroller"), dict) else {}
    return {
        "okundu": _iso_utc(_utc_simdi(simdi)),
        "uretildi_utc": rapor.get("uretildi_utc"),
        "genel_durum": rapor.get("genel_durum"),
        "kontroller": {ad: {"durum": k.get("durum"), "ozet": k.get("ozet"), "bulgular": (k.get("bulgular") or [])[:3]}
                       for ad, k in kontroller.items() if isinstance(k, dict)},
        "onarimlar": [{k: o.get(k) for k in ("islem", "hedef", "sonuc", "zaman_utc")}
                      for o in (rapor.get("uygulanan_onarimlar") or [])[:10]],
        "sayilar": rapor.get("ozet_sayilar"),
    }


def pid_yasiyor_mu(pid: int) -> bool:
    """Verilen PID'in işletim sisteminde canlı olup olmadığını döndürür."""
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False


def _kilit_pid_oku(yol: Path) -> int | None:
    try:
        icerik = yol.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return None
    if not icerik:
        return None
    if icerik.startswith("{"):
        try:
            veri = json.loads(icerik)
            pid = veri.get("pid")
            return int(pid) if isinstance(pid, int) and pid > 0 else None
        except (ValueError, TypeError):
            return None
    ilk_satir = icerik.splitlines()[0].strip()
    if ilk_satir.isdigit():
        pid = int(ilk_satir)
        return pid if pid > 0 else None
    m = re.search(r"\bpid\s*[=:]\s*(\d+)\b", icerik, flags=re.IGNORECASE)
    if m:
        pid = int(m.group(1))
        return pid if pid > 0 else None
    return None


def _en_kotu_durum(*durumlar: str) -> str:
    secilen = "saglikli"
    for d in durumlar:
        if _DURUM_ONCELIK.get(d, 0) > _DURUM_ONCELIK[secilen]:
            secilen = d
    return secilen


def _kuyruk_ogesi(
    id_str: str,
    modul: str,
    kaynak: str,
    kok_neden: str,
    onerilen_duzeltme: str,
    oncelik: str = "orta",
) -> dict[str, Any]:
    return {
        "id": temizle_metin(id_str, limit=80),
        "seviye": 3,
        "modul": temizle_metin(modul, limit=80),
        "kaynak": temizle_metin(kaynak, limit=120),
        "kok_neden": temizle_metin(kok_neden, limit=240),
        "onerilen_duzeltme": temizle_metin(onerilen_duzeltme, limit=240),
        "oncelik": oncelik if oncelik in ("yuksek", "orta", "dusuk") else "orta",
        "otomatik_degil": True,
    }


def _uptime_son_kosular(state: Path, limit: int = 10) -> list[dict[str, Any]]:
    yol = state / "uptime.log"
    if not yol.exists():
        return []
    satirlar: list[dict[str, Any]] = []
    try:
        for line in yol.read_text(encoding="utf-8", errors="replace").splitlines()[-limit:]:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    satirlar.append(obj)
            except ValueError:
                continue
    except OSError:
        return []
    return satirlar


def _ardisik_basarisiz_adimlar(state: Path, esik: int = DEVRE_ESIGI) -> dict[str, int]:
    """Son uptime.log kayıtlarında üst üste başarısız olan adımları sayar."""
    kosular = _uptime_son_kosular(state, limit=max(esik + 2, 8))
    if not kosular:
        return {}
    son_failed = set(str(kosular[-1].get("failed") or "").split())
    ardisik: dict[str, int] = {}
    for adim in sorted(son_failed):
        sayac = 0
        for kosu in reversed(kosular):
            failed_set = set(str(kosu.get("failed") or "").split())
            if adim in failed_set:
                sayac += 1
            else:
                break
        if sayac >= esik:
            ardisik[adim] = sayac
    return ardisik


def _kontrol_cycle(
    state: Path,
    simdi: datetime,
    bozuk_dosyalar: list[tuple[Path, str]],
    kuyruk: list[dict[str, Any]],
    esik_sn: int = CYCLE_TAZELIK_ESIK_SN,
) -> dict[str, Any]:
    hb_yol = state / "heartbeat.json"
    hb, hata = _json_oku(hb_yol)
    bulgular: list[str] = []
    durum = "saglikli"

    if hata:
        bozuk_dosyalar.append((hb_yol, hata))
        durum = "kritik"
        bulgular.append(f"heartbeat.json okunamadı ({hata}).")
        kuyruk.append(
            _kuyruk_ogesi(
                "cycle-heartbeat-bozuk",
                "scripts/server/cycle.sh",
                "heartbeat.json",
                f"Sunucu nabız dosyası bozuk JSON içeriyor: {hata}",
                "cycle.sh çıkış yazımının atomik olduğundan emin olun ve son koşu günlüğünü inceleyin.",
                "yuksek",
            )
        )
        return {
            "durum": durum,
            "ozet": "heartbeat.json bozuk; döngü durumu doğrulanamadı.",
            "metrikler": {"dosya_var": True, "bozuk": True},
            "bulgular": bulgular,
        }

    if hb is None or not isinstance(hb, dict):
        durum = "kritik"
        bulgular.append("heartbeat.json bulunamadı; cycle.sh henüz çalışmamış veya durum klasörü eksik.")
        kuyruk.append(
            _kuyruk_ogesi(
                "cycle-heartbeat-eksik",
                "scripts/server/cycle.sh",
                "heartbeat.json",
                "Sunucu nabız dosyası mevcut değil.",
                "agroengine-cycle.timer ve agroengine-cycle.service durumunu kontrol edin.",
                "yuksek",
            )
        )
        return {
            "durum": durum,
            "ozet": "heartbeat.json eksik; döngü kaydı yok.",
            "metrikler": {"dosya_var": False},
            "bulgular": bulgular,
        }

    ts_dt = _ts_parse(hb.get("ts"))
    yas_sn = int((simdi - ts_dt).total_seconds()) if ts_dt else None
    failed_list = [f for f in str(hb.get("failed") or "").split() if f]
    hb_status = str(hb.get("status") or "bilinmiyor")

    if ts_dt is None:
        durum = "kritik"
        bulgular.append("heartbeat.json içindeki 'ts' zaman damgası geçersiz.")
    elif yas_sn is not None and yas_sn > esik_sn * 2:
        durum = "kritik"
        bulgular.append(f"cycle.sh son çalışması {yas_sn} sn önce (kritik eşik {esik_sn * 2} sn aşıldı).")
        kuyruk.append(
            _kuyruk_ogesi(
                "cycle-uzun-gecikme",
                "scripts/server/cycle.sh",
                "agroengine-cycle.timer",
                f"Son döngü {yas_sn} saniyedir tazelenmedi.",
                "Systemd zamanlayıcısını ve takılan alt süreçleri inceleyin.",
                "yuksek",
            )
        )
    elif yas_sn is not None and yas_sn > esik_sn:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"cycle.sh son çalışması {yas_sn} sn önce (tazelik eşiği {esik_sn} sn aşıldı).")

    if hb_status != "ok" or failed_list:
        durum = _en_kotu_durum(durum, "uyari" if len(failed_list) <= 2 else "kritik")
        bulgular.append(
            f"Son döngü durumu '{hb_status}'; başarısız adımlar ({len(failed_list)}): {', '.join(failed_list[:8]) or 'yok'}."
        )

    ardisik = _ardisik_basarisiz_adimlar(state)
    if ardisik:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(
            "Tekrarlayan başarısız adımlar: "
            + ", ".join(f"{k} ({v}x)" for k, v in sorted(ardisik.items()))
        )

    ozet = (
        "Döngü güncel ve sağlıklı."
        if durum == "saglikli"
        else f"Döngü durumu {durum}; son statü={hb_status}, başarısız adım={len(failed_list)}."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "dosya_var": True,
            "son_ts": hb.get("ts"),
            "yas_sn": yas_sn,
            "son_durum": hb_status,
            "basarisiz_adim_sayisi": len(failed_list),
            "basarisiz_adimlar": failed_list[:20],
            "ardisik_basarisiz_adimlar": ardisik,
        },
        "bulgular": bulgular,
    }


def _kontrol_server_sync(
    state: Path,
    simdi: datetime,
    bozuk_dosyalar: list[tuple[Path, str]],
    kuyruk: list[dict[str, Any]],
    esik_sn: int = SYNC_TAZELIK_ESIK_SN,
    outbox_esik_sn: int = OUTBOX_BEKLEME_ESIK_SN,
) -> dict[str, Any]:
    export_yol = state / "export" / "latest.json"
    paket, hata = _json_oku(export_yol)
    bulgular: list[str] = []
    durum = "saglikli"

    if hata:
        bozuk_dosyalar.append((export_yol, hata))
        durum = "kritik"
        bulgular.append(f"export/latest.json bozuk ({hata}).")
        kuyruk.append(
            _kuyruk_ogesi(
                "server-sync-paket-bozuk",
                "app/server_sync.py",
                "export/latest.json",
                f"Sunucu dışa aktarım paketi bozuk JSON: {hata}",
                "app.server_sync export adımını ve disk alanını kontrol edin.",
                "yuksek",
            )
        )
        return {
            "durum": durum,
            "ozet": "Sunucu senkronizasyon paketi bozuk.",
            "metrikler": {"paket_var": True, "bozuk": True},
            "bulgular": bulgular,
        }

    if paket is None or not isinstance(paket, dict):
        durum = "uyari"
        bulgular.append("export/latest.json henüz oluşturulmamış.")
        return {
            "durum": durum,
            "ozet": "Senkronizasyon paketi bulunamadı.",
            "metrikler": {"paket_var": False, "takilan_outbox": 0},
            "bulgular": bulgular,
        }

    exp_dt = _ts_parse(paket.get("exported_at"))
    yas_sn = int((simdi - exp_dt).total_seconds()) if exp_dt else None
    if exp_dt is None:
        durum = "kritik"
        bulgular.append("export/latest.json içinde geçerli exported_at alanı yok.")
    elif yas_sn is not None and yas_sn > esik_sn * 2:
        durum = "kritik"
        bulgular.append(f"server_sync paketi {yas_sn} sn önce üretildi (kritik gecikme).")
        kuyruk.append(
            _kuyruk_ogesi(
                "server-sync-gecikme",
                "app/server_sync.py",
                "server-sync.yml",
                f"Senkronizasyon paketi {yas_sn} saniyedir güncellenmiyor.",
                "cycle.sh sonundaki app.server_sync export çıktısını ve server-sync.yml iş akışını kontrol edin.",
                "yuksek",
            )
        )
    elif yas_sn is not None and yas_sn > esik_sn:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"server_sync paketi {yas_sn} sn önce üretildi (eşik {esik_sn} sn).")

    outbox_dir = state / "outbox"
    takilan_outbox = 0
    toplam_outbox = 0
    if outbox_dir.is_dir():
        for dosya in sorted(outbox_dir.iterdir()):
            if not dosya.is_file():
                continue
            toplam_outbox += 1
            dosya_yasi = int(simdi.timestamp() - dosya.stat().st_mtime)
            if dosya_yasi > outbox_esik_sn:
                takilan_outbox += 1
    if takilan_outbox > 0:
        durum = _en_kotu_durum(durum, "uyari" if takilan_outbox < 5 else "kritik")
        bulgular.append(f"outbox klasöründe {takilan_outbox} paket {outbox_esik_sn} sn sınırını aşmış bekliyor.")
        kuyruk.append(
            _kuyruk_ogesi(
                "server-sync-outbox-takili",
                "app/toplama_paketi.py",
                "outbox",
                f"{takilan_outbox} paket onaylanmadan outbox'ta bekliyor.",
                "GitHub server-sync.yml birleştirmesini ve outbox_ack adımını kontrol edin.",
                "orta" if takilan_outbox < 5 else "yuksek",
            )
        )

    sync_durum_yol = state / "server_sync_status.json"
    sync_durum, sync_hata = _json_oku(sync_durum_yol)
    if sync_hata:
        bozuk_dosyalar.append((sync_durum_yol, sync_hata))
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"server_sync_status.json bozuk ({sync_hata}).")
    elif isinstance(sync_durum, dict) and sync_durum.get("error"):
        durum = _en_kotu_durum(durum, "kritik")
        bulgular.append(f"Son server_sync hata bildirdi: {temizle_metin(sync_durum.get('error'), 120)}")
        kuyruk.append(
            _kuyruk_ogesi(
                "server-sync-son-hata",
                "app/server_sync.py",
                "server_sync_status.json",
                f"Son senkronizasyon hatası: {temizle_metin(sync_durum.get('error'), 160)}",
                "server_sync.ingest doğrulama kurallarını ve arşiv kilidini inceleyin.",
                "yuksek",
            )
        )

    ozet = (
        "Sunucu senkronizasyon paketi güncel."
        if durum == "saglikli"
        else f"Senkronizasyon durumu {durum}; paket yaşı={yas_sn} sn, takılan outbox={takilan_outbox}."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "paket_var": True,
            "exported_at": paket.get("exported_at"),
            "yas_sn": yas_sn,
            "schema": paket.get("schema"),
            "toplam_outbox": toplam_outbox,
            "takilan_outbox": takilan_outbox,
        },
        "bulgular": bulgular,
    }


def _kaynak_durumlarini_oku(state: Path) -> tuple[list[dict[str, Any]], str]:
    """Son kaynak çekimi durum kayıtlarını DuckDB veya son koşu JSON'undan okur."""
    db_yol = state / "research.duckdb"
    if db_yol.exists() and db_yol.stat().st_size > 0:
        try:
            from app.consistency import open_archive_db

            with open_archive_db(db_yol, read_only=True) as con:
                tablolar = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
                if "server_source_status" in tablolar:
                    son_ts = con.execute("SELECT MAX(ts) FROM server_source_status").fetchone()[0]
                    if son_ts:
                        satirlar = con.execute(
                            "SELECT name, status, error, items FROM server_source_status WHERE ts = ?",
                            [son_ts],
                        ).fetchall()
                        return [
                            {"name": r[0], "status": r[1], "error": r[2], "items": r[3]}
                            for r in satirlar
                        ], "research.duckdb:server_source_status"
        except Exception:
            pass

    runs_dir = state / "runs"
    if runs_dir.is_dir():
        kosular = sorted([p for p in runs_dir.iterdir() if p.is_dir()], reverse=True)
        for kosu in kosular[:3]:
            si = kosu / "pilot-output" / "source-intake.json"
            veri, hata = _json_oku(si)
            if not hata and isinstance(veri, dict):
                kaynaklar = veri.get("sources") or veri.get("source_statuses")
                if isinstance(kaynaklar, list):
                    return kaynaklar, f"runs/{kosu.name}/pilot-output/source-intake.json"

    return [], "yok"


def _kontrol_kaynak_cekimi(
    state: Path,
    simdi: datetime,
    bozuk_dosyalar: list[tuple[Path, str]],
    kuyruk: list[dict[str, Any]],
) -> dict[str, Any]:
    kaynaklar, veri_kaynagi = _kaynak_durumlarini_oku(state)
    oz_yol = state / "oz_onarim_durum.json"
    oz_veri, oz_hata = _json_oku(oz_yol)

    bulgular: list[str] = []
    durum = "saglikli"

    if oz_hata:
        bozuk_dosyalar.append((oz_yol, oz_hata))
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"oz_onarim_durum.json bozuk ({oz_hata}).")
        oz_veri = {}

    acik_devreler: list[str] = []
    if isinstance(oz_veri, dict):
        for motor_adi in sorted(oz_veri.keys()):
            if isinstance(oz_veri.get(motor_adi), dict):
                karar_info = oz_onarim.motor_devre_karari(oz_veri, motor_adi, simdi=simdi.timestamp())
                if karar_info.get("eylem") == "devre_kesik":
                    acik_devreler.append(motor_adi)

    toplam = len(kaynaklar)
    basarili = sum(
        1 for k in kaynaklar if str(k.get("status") or "").lower() in ("ok", "success", "basarili")
    )
    basarisiz = toplam - basarili
    basari_orani = round(basarili / toplam, 4) if toplam > 0 else None

    if toplam == 0:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append("Son kaynak çekimi ölçümü bulunamadı.")
    elif basari_orani is not None and basari_orani < KAYNAK_BASARI_KRITIK_ESIK:
        durum = "kritik"
        bulgular.append(
            f"Kaynak çekimi başarı oranı kritik düzeyde düşük: %{basari_orani * 100:.1f} ({basarili}/{toplam})."
        )
        kuyruk.append(
            _kuyruk_ogesi(
                "kaynak-basari-orani-kritik",
                "app/source_intake.py",
                veri_kaynagi,
                f"Kaynak başarı oranı %{basari_orani * 100:.1f} ({basarili}/{toplam}); eşik %{KAYNAK_BASARI_KRITIK_ESIK * 100:.0f}.",
                "Ağ erişimini, DNS çözümlemesini ve başarısız kaynakların yapılandırmasını inceleyin.",
                "yuksek",
            )
        )
    elif basari_orani is not None and basari_orani < KAYNAK_BASARI_UYARI_ESIK:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(
            f"Kaynak çekimi başarı oranı uyarı eşiğinin altında: %{basari_orani * 100:.1f} ({basarili}/{toplam})."
        )

    if acik_devreler:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"Soğumadaki devre kesiciler ({len(acik_devreler)}): {', '.join(acik_devreler[:10])}.")

    ozet = (
        f"Kaynak çekimi sağlıklı ({basarili}/{toplam}, %{basari_orani * 100:.1f})."
        if durum == "saglikli" and basari_orani is not None
        else f"Kaynak çekimi durumu {durum}; ölçüm={basarili}/{toplam}, açık devre={len(acik_devreler)}."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "veri_kaynagi": veri_kaynagi,
            "toplam_kaynak": toplam,
            "basarili_kaynak": basarili,
            "basarisiz_kaynak": basarisiz,
            "basari_orani": basari_orani,
            "acik_devre_sayisi": len(acik_devreler),
            "acik_devreler": acik_devreler[:20],
        },
        "bulgular": bulgular,
    }


def _kilit_dosyalarini_tara(
    state: Path,
    simdi: datetime,
    pid_kontrol: Callable[[int], bool] = pid_yasiyor_mu,
    yas_esik_sn: int = KILIT_YAS_ESIK_SN,
) -> list[dict[str, Any]]:
    adaylar: list[Path] = []
    if state.is_dir():
        adaylar.extend(sorted(state.glob("*.lock")))
        locks_dir = state / "locks"
        if locks_dir.is_dir():
            adaylar.extend(sorted(locks_dir.glob("*.lock")))

    sonuclar: list[dict[str, Any]] = []
    for yol in adaylar:
        if not yol.is_file():
            continue
        if yol.name == "denetci.lock":
            continue
        yas_sn = max(0, int(simdi.timestamp() - yol.stat().st_mtime))
        pid = _kilit_pid_oku(yol)
        if pid is not None:
            canli = bool(pid_kontrol(pid))
            if canli:
                kilit_durum = "canli"
            elif yas_sn > yas_esik_sn:
                kilit_durum = "bayat"
            else:
                kilit_durum = "olu_yeni"
        else:
            canli = False
            kilit_durum = "belirsiz_eski" if yas_sn > yas_esik_sn else "belirsiz_yeni"

        sonuclar.append(
            {
                "yol": yol,
                "etiket": _goreli_etiket(yol, state),
                "pid": pid,
                "canli": canli,
                "yas_sn": yas_sn,
                "durum": kilit_durum,
            }
        )
    return sonuclar


def _kontrol_kilit_dosyalari(kilitler: list[dict[str, Any]]) -> dict[str, Any]:
    bayat = [k for k in kilitler if k["durum"] == "bayat"]
    canli = [k for k in kilitler if k["durum"] == "canli"]
    belirsiz_eski = [k for k in kilitler if k["durum"] == "belirsiz_eski"]
    bulgular: list[str] = []
    durum = "saglikli"

    if bayat:
        durum = "uyari"
        bulgular.append(
            f"{len(bayat)} bayat kilit dosyası tespit edildi (PID ölü ve yaş eşiği aşıldı): "
            + ", ".join(k["etiket"] for k in bayat[:10])
        )
    if belirsiz_eski:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(
            f"{len(belirsiz_eski)} PID bilgisiz eski kilit dosyası elle inceleme bekliyor: "
            + ", ".join(k["etiket"] for k in belirsiz_eski[:10])
        )

    ozet = (
        f"Bayat kilit yok (canlı kilit={len(canli)})."
        if durum == "saglikli"
        else f"Kilit denetimi {durum}; bayat={len(bayat)}, canlı={len(canli)}, belirsiz_eski={len(belirsiz_eski)}."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "toplam_kilit": len(kilitler),
            "canli_kilit": len(canli),
            "bayat_kilit": len(bayat),
            "belirsiz_eski_kilit": len(belirsiz_eski),
        },
        "bulgular": bulgular,
    }


def _kontrol_disk_ve_veri(
    state: Path,
    bozuk_dosyalar: list[tuple[Path, str]],
    kuyruk: list[dict[str, Any]],
) -> dict[str, Any]:
    bulgular: list[str] = []
    durum = "saglikli"

    if not state.exists() or not state.is_dir():
        durum = "kritik"
        bulgular.append("Durum klasörü (STATE) mevcut değil.")
        kuyruk.append(
            _kuyruk_ogesi(
                "state-klasoru-eksik",
                "scripts/server/bootstrap.sh",
                "STATE",
                "Sunucu durum klasörü bulunamadı.",
                "STATE klasörünü oluşturun ve servis izinlerini doğrulayın.",
                "yuksek",
            )
        )
        return {
            "durum": durum,
            "ozet": "Durum klasörü eksik.",
            "metrikler": {"state_var": False, "bozuk_dosya_sayisi": len(bozuk_dosyalar)},
            "bulgular": bulgular,
        }

    kullanim = shutil.disk_usage(state)
    doluluk_yuzde = round((kullanim.used / kullanim.total) * 100.0, 2) if kullanim.total else 0.0
    bos_mb = round(kullanim.free / (1024 * 1024), 1)

    if doluluk_yuzde >= DISK_KRITIK_YUZDE:
        durum = "kritik"
        bulgular.append(f"Disk doluluğu kritik seviyede: %{doluluk_yuzde} (boş {bos_mb} MB).")
        kuyruk.append(
            _kuyruk_ogesi(
                "disk-dolulugu-kritik",
                "scripts/server/cycle.sh",
                "disk",
                f"Disk doluluğu %{doluluk_yuzde}; kritik eşik %{DISK_KRITIK_YUZDE}.",
                "Eski günlükleri ve geçici klasörleri insan incelemesiyle temizleyin veya disk kapasitesini artırın.",
                "yuksek",
            )
        )
    elif doluluk_yuzde >= DISK_UYARI_YUZDE:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(f"Disk doluluğu uyarı eşiğinde: %{doluluk_yuzde} (boş {bos_mb} MB).")

    arsiv = state / "research.duckdb"
    arsiv_var = arsiv.exists() and arsiv.stat().st_size > 0
    arsiv_mb = round(arsiv.stat().st_size / (1024 * 1024), 2) if arsiv.exists() else 0.0
    if not arsiv_var:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append("research.duckdb arşivi eksik veya boş.")

    ek_dosyalar = [state / "denetci_onarim_kuyrugu.json"]
    runs_dir = state / "runs"
    if runs_dir.is_dir():
        kosular = sorted([p for p in runs_dir.iterdir() if p.is_dir()], reverse=True)
        if kosular:
            po = kosular[0] / "pilot-output"
            if po.is_dir():
                ek_dosyalar.extend(sorted(po.glob("*.json"))[:20])

    goren = {p.resolve() for p, _ in bozuk_dosyalar}
    for dosya in ek_dosyalar:
        if dosya.exists() and dosya.resolve() not in goren:
            _, hata = _json_oku(dosya)
            if hata:
                bozuk_dosyalar.append((dosya, hata))
                goren.add(dosya.resolve())

    if bozuk_dosyalar:
        durum = _en_kotu_durum(durum, "uyari")
        bulgular.append(
            f"{len(bozuk_dosyalar)} bozuk JSON dosyası tespit edildi: "
            + ", ".join(_goreli_etiket(p, state) for p, _ in bozuk_dosyalar[:10])
        )

    ozet = (
        f"Disk ve veri klasörü sağlıklı (doluluk %{doluluk_yuzde}, boş {bos_mb} MB)."
        if durum == "saglikli"
        else f"Disk/veri durumu {durum}; doluluk=%{doluluk_yuzde}, bozuk dosya={len(bozuk_dosyalar)}."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "state_var": True,
            "disk_doluluk_yuzde": doluluk_yuzde,
            "disk_bos_mb": bos_mb,
            "arsiv_var": arsiv_var,
            "arsiv_mb": arsiv_mb,
            "bozuk_dosya_sayisi": len(bozuk_dosyalar),
        },
        "bulgular": bulgular,
    }


def _yayin_kilidi_dosya_denetle(
    yol: Path,
    etiket: str,
    modul: str,
    id_onek: str,
    zorunlu: bool,
    bulgular: list[str],
    kuyruk: list[dict[str, Any]],
) -> bool | None:
    """Tek bir JSON dosyasında publish_enabled === False (fail-closed) doğrular.

    Returns: True (doğrulandı), False (KRİTİK ihlal/eksik/bozuk), None (isteğe bağlı dosya yok).
    """
    if not yol.exists():
        if not zorunlu:
            return None
        bulgular.append(f"KRİTİK: {etiket} bulunamadı; publish_enabled=false doğrulanamadı (fail-closed).")
        kuyruk.append(
            _kuyruk_ogesi(
                f"{id_onek}-eksik",
                modul,
                etiket,
                f"{etiket} eksik olduğu için publish_enabled=false kilidi doğrulanamadı.",
                f"{etiket} dosyasının varlığını ve publish_enabled=false alanını doğrulayın.",
                "yuksek",
            )
        )
        return False

    veri, hata = _json_oku(yol)
    if hata or not isinstance(veri, dict):
        bulgular.append(f"KRİTİK: {etiket} okunamadı veya geçersiz JSON; publish_enabled doğrulanamadı.")
        kuyruk.append(
            _kuyruk_ogesi(
                f"{id_onek}-bozuk",
                modul,
                etiket,
                f"{etiket} bozuk/okunamayan JSON içeriyor; yayın kilidi doğrulanamadı.",
                f"{etiket} dosyasını onarın ve publish_enabled=false değerini doğrulayın.",
                "yuksek",
            )
        )
        return False

    if "publish_enabled" not in veri:
        bulgular.append(f"KRİTİK: {etiket} içinde 'publish_enabled' alanı eksik (fail-closed).")
        kuyruk.append(
            _kuyruk_ogesi(
                f"{id_onek}-alan-eksik",
                modul,
                etiket,
                f"{etiket} dosyasında publish_enabled anahtarı eksik.",
                f"{etiket} çıktısına/yapılandırmasına açıkça publish_enabled: false ekleyin.",
                "yuksek",
            )
        )
        return False

    deger = veri["publish_enabled"]
    if type(deger) is not bool or deger is not False:
        tip_adi = type(deger).__name__
        bulgular.append(
            f"KRİTİK İHLAL: {etiket} içinde publish_enabled tam olarak bool False değil (tip={tip_adi})."
        )
        kuyruk.append(
            _kuyruk_ogesi(
                f"{id_onek}-ihlali",
                modul,
                etiket,
                f"{etiket} içinde publish_enabled=false değişmezi bozulmuş (tip={tip_adi}).",
                f"{etiket} içinde publish_enabled değerini kesin olarak false (boolean) yapın.",
                "yuksek",
            )
        )
        return False

    return True


def _kontrol_yayin_kilidi(
    state: Path,
    app_dir: Path | None,
    kuyruk: list[dict[str, Any]],
) -> dict[str, Any]:
    """Fail-closed yayın kilidi denetimi: eksik, bozuk, tip hatalı veya True değer her durumda KRİTİK."""
    bulgular: list[str] = []
    kontroller_ok: dict[str, bool] = {}

    if app_dir is not None:
        sonuc_cfg = _yayin_kilidi_dosya_denetle(
            app_dir / "config" / "research.json",
            "config/research.json",
            "config/research.json",
            "yayin-kilidi-config",
            zorunlu=True,
            bulgular=bulgular,
            kuyruk=kuyruk,
        )
        kontroller_ok["config_research"] = bool(sonuc_cfg)

    sonuc_hb = _yayin_kilidi_dosya_denetle(
        state / "heartbeat.json",
        "heartbeat.json",
        "scripts/server/cycle.sh",
        "yayin-kilidi-heartbeat",
        zorunlu=True,
        bulgular=bulgular,
        kuyruk=kuyruk,
    )
    kontroller_ok["heartbeat"] = bool(sonuc_hb)

    sonuc_kuyruk = _yayin_kilidi_dosya_denetle(
        state / "denetci_onarim_kuyrugu.json",
        "denetci_onarim_kuyrugu.json",
        "app/sistem_denetci.py",
        "yayin-kilidi-kuyruk",
        zorunlu=False,
        bulgular=bulgular,
        kuyruk=kuyruk,
    )
    if sonuc_kuyruk is not None:
        kontroller_ok["onarim_kuyrugu"] = bool(sonuc_kuyruk)

    hepsi_ok = bool(kontroller_ok) and all(kontroller_ok.values())
    durum = "saglikli" if hepsi_ok else "kritik"
    ozet = (
        "publish_enabled=false değişmezi tüm noktalarda doğrulandı."
        if durum == "saglikli"
        else "KRİTİK: publish_enabled=false değişmezi eksik, bozuk veya ihlal edilmiş (fail-closed)."
    )
    return {
        "durum": durum,
        "ozet": ozet,
        "metrikler": {
            "publish_enabled": False,
            "dogrulanan_noktalar": kontroller_ok,
        },
        "bulgular": bulgular,
    }


def _olay_kaydet(state: Path, olay: dict[str, Any]) -> None:
    try:
        olay_yol = state / "denetci-olaylar.jsonl"
        olay_yol.parent.mkdir(parents=True, exist_ok=True)
        satir = json.dumps(_temizle_nesne(olay), ensure_ascii=False)
        if rapor_sizinti_denetle(satir):
            return
        with olay_yol.open("a", encoding="utf-8") as fh:
            fh.write(satir + "\n")
    except OSError:
        pass


def _guvenli_onarimlari_uygula(
    state: Path,
    simdi: datetime,
    kilitler: list[dict[str, Any]],
    ardisik_adimlar: dict[str, int],
    bozuk_dosyalar: list[tuple[Path, str]],
) -> list[dict[str, Any]]:
    """Seviye-1 ve Seviye-2 güvenli otomatik düzeltmeleri uygular. Veri silmez."""
    uygulanan: list[dict[str, Any]] = []
    zaman_str = _iso_utc(simdi)
    ts_etiket = simdi.strftime("%Y%m%dT%H%M%SZ")

    # 1. Bayat kilit temizliği (YALNIZCA PID ölü VE yaş eşiği aşılmışsa)
    for kilit in kilitler:
        if kilit["durum"] != "bayat" or kilit["canli"]:
            continue
        yol: Path = kilit["yol"]
        try:
            yol.unlink()
            kayit = {
                "seviye": 1,
                "islem": "bayat_kilit_temizlendi",
                "hedef": kilit["etiket"],
                "sonuc": "uygulandi",
                "zaman_utc": zaman_str,
                "aciklama": f"Ölü PID ({kilit['pid']}) ve yaş ({kilit['yas_sn']} sn) eşiği aşıldığı için kilit temizlendi.",
                "karantina_yolu": None,
            }
        except OSError as exc:
            kayit = {
                "seviye": 1,
                "islem": "bayat_kilit_temizlendi",
                "hedef": kilit["etiket"],
                "sonuc": "hata",
                "zaman_utc": zaman_str,
                "aciklama": f"Kilit kaldırılamadı: {temizle_metin(exc, 120)}",
                "karantina_yolu": None,
            }
        uygulanan.append(kayit)
        _olay_kaydet(state, kayit)

    # 2. Tekrarlayan başarısız adım için oz_onarim devre kesici / soğuma kaydı
    if ardisik_adimlar:
        oz_yol = state / "oz_onarim_durum.json"
        oz_durum, oz_hata = _json_oku(oz_yol)
        if oz_hata or not isinstance(oz_durum, dict):
            oz_durum = {}
        degisti = False
        for adim, sayac in sorted(ardisik_adimlar.items()):
            mevcut = oz_onarim.motor_devre_karari(oz_durum, adim, simdi=simdi.timestamp())
            if mevcut.get("eylem") == "devre_kesik":
                continue
            eksik = max(1, DEVRE_ESIGI - int(mevcut.get("ardisik_hata", 0)))
            for _ in range(eksik):
                oz_onarim.motor_durumu_guncelle(
                    oz_durum,
                    adim,
                    basarili=False,
                    neden=f"sistem_denetci:{sayac}x_ardisik_hata",
                    simdi=simdi.timestamp(),
                )
            degisti = True
            kayit = {
                "seviye": 1,
                "islem": "devre_kesici_tetiklendi",
                "hedef": adim,
                "sonuc": "uygulandi",
                "zaman_utc": zaman_str,
                "aciklama": f"'{adim}' adımı {sayac} kez üst üste başarısız olduğu için soğuma devre kesicisi kaydedildi.",
                "karantina_yolu": None,
            }
            uygulanan.append(kayit)
            _olay_kaydet(state, kayit)
        if degisti:
            _atomik_json_yaz(oz_yol, oz_durum)

    # 3. Bozuk tekil JSON/rapor dosyasını SİLMEDEN karantina klasörüne kopyalayıp işaretleme
    if bozuk_dosyalar:
        karantina_dir = state / "karantina"
        karantina_dir.mkdir(parents=True, exist_ok=True)
        for dosya, hata in bozuk_dosyalar:
            etiket = _goreli_etiket(dosya, state)
            hedef_ad = f"{ts_etiket}-{dosya.name}"
            hedef_yol = karantina_dir / hedef_ad
            isaret_yol = karantina_dir / f"{hedef_ad}.karantina.json"
            try:
                shutil.copy2(dosya, hedef_yol)
                sha = hashlib.sha256(dosya.read_bytes()).hexdigest()
                _atomik_json_yaz(
                    isaret_yol,
                    _temizle_nesne(
                        {
                            "zaman_utc": zaman_str,
                            "orijinal_goreli_yol": etiket,
                            "karantina_dosyasi": f"karantina/{hedef_ad}",
                            "sha256": sha,
                            "hata": hata,
                            "orijinal_silindi": False,
                        }
                    ),
                )
                kayit = {
                    "seviye": 2,
                    "islem": "bozuk_dosya_karantinaya_kopyalandi",
                    "hedef": etiket,
                    "sonuc": "uygulandi",
                    "zaman_utc": zaman_str,
                    "aciklama": f"Bozuk JSON orijinali korunarak karantina klasörüne kopyalandı ({hata}).",
                    "karantina_yolu": f"karantina/{hedef_ad}",
                }
            except OSError as exc:
                kayit = {
                    "seviye": 2,
                    "islem": "bozuk_dosya_karantinaya_kopyalandi",
                    "hedef": etiket,
                    "sonuc": "hata",
                    "zaman_utc": zaman_str,
                    "aciklama": f"Karantinaya kopyalanamadı: {temizle_metin(exc, 120)}",
                    "karantina_yolu": None,
                }
            uygulanan.append(kayit)
            _olay_kaydet(state, kayit)

    return uygulanan


def _kuyrugu_tekillestir(kuyruk: list[dict[str, Any]]) -> list[dict[str, Any]]:
    goren: set[str] = set()
    sonuc: list[dict[str, Any]] = []
    for oge in kuyruk:
        if oge["id"] not in goren:
            goren.add(oge["id"])
            sonuc.append(oge)
    return sonuc


def denetle(
    state: Path | str = VARSAYILAN_STATE,
    *,
    app_dir: Path | str | None = None,
    heal: bool = False,
    simdi: datetime | None = None,
    pid_kontrol: Callable[[int], bool] = pid_yasiyor_mu,
    cycle_esik_sn: int = CYCLE_TAZELIK_ESIK_SN,
    sync_esik_sn: int = SYNC_TAZELIK_ESIK_SN,
    kilit_esik_sn: int = KILIT_YAS_ESIK_SN,
    ortam: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """AgroEngine sunucu durumunu denetler; heal=True ise güvenli Seviye-1/2 onarım uygular."""
    state_yol = Path(state)
    app_yol = Path(app_dir) if app_dir is not None else None
    simdi_dt = _utc_simdi(simdi)

    bozuk_dosyalar: list[tuple[Path, str]] = []
    kuyruk: list[dict[str, Any]] = []

    cycle_k = _kontrol_cycle(state_yol, simdi_dt, bozuk_dosyalar, kuyruk, esik_sn=cycle_esik_sn)
    sync_k = _kontrol_server_sync(state_yol, simdi_dt, bozuk_dosyalar, kuyruk, esik_sn=sync_esik_sn)
    kaynak_k = _kontrol_kaynak_cekimi(state_yol, simdi_dt, bozuk_dosyalar, kuyruk)
    kilitler = _kilit_dosyalarini_tara(
        state_yol, simdi_dt, pid_kontrol=pid_kontrol, yas_esik_sn=kilit_esik_sn
    )
    kilit_k = _kontrol_kilit_dosyalari(kilitler)
    disk_k = _kontrol_disk_ve_veri(state_yol, bozuk_dosyalar, kuyruk)
    yayin_k = _kontrol_yayin_kilidi(state_yol, app_yol, kuyruk)

    uygulanan: list[dict[str, Any]] = []
    if heal and state_yol.exists() and state_yol.is_dir():
        ardisik = cycle_k["metrikler"].get("ardisik_basarisiz_adimlar") or {}
        uygulanan = _guvenli_onarimlari_uygula(
            state_yol, simdi_dt, kilitler, ardisik, bozuk_dosyalar
        )

    kuyruk_tekil = _kuyrugu_tekillestir(kuyruk)
    ham_rapor = {
        "schema_surumu": SCHEMA_SURUMU,
        "uretildi_utc": _iso_utc(simdi_dt),
        "mod": "heal" if heal else "check",
        "kontroller": {
            "cycle": cycle_k,
            "server_sync": sync_k,
            "kaynak_cekimi": kaynak_k,
            "kilit_dosyalari": kilit_k,
            "disk_ve_veri": disk_k,
            "yayin_kilidi": yayin_k,
        },
        "uygulanan_onarimlar": uygulanan,
        "onarim_kuyrugu": kuyruk_tekil,
    }
    rapor = _rapor_allowlist_suz(ham_rapor, ortam=ortam)
    rapor_sema_dogrula(rapor)

    if heal and state_yol.exists() and state_yol.is_dir():
        kuyruk_veri = {
            "uretildi_utc": _iso_utc(simdi_dt),
            "publish_enabled": False,
            "kayitlar": rapor["onarim_kuyrugu"],
        }
        kuyruk_metin = json.dumps(kuyruk_veri, ensure_ascii=False, indent=2) + "\n"
        if not rapor_sizinti_denetle(kuyruk_metin, ortam=ortam):
            _atomik_metin_yaz(state_yol / "denetci_onarim_kuyrugu.json", kuyruk_metin)

    return rapor


def markdown_ozet(rapor: dict[str, Any]) -> str:
    """Denetçi raporundan kısa, okunabilir, sıfır-PII Türkçe Markdown özet üretir."""
    say = rapor["ozet_sayilar"]
    satirlar = [
        "# AgroEngine Üst-Denetçi Raporu",
        "",
        f"- **Zaman (UTC):** {rapor['uretildi_utc']}",
        f"- **Mod:** `{rapor['mod']}`",
        f"- **Genel durum:** `{rapor['genel_durum']}`",
        "- **Yayın kilidi:** `publish_enabled=false` | **Sıfır PII:** doğrulandı",
        (
            f"- **Özet:** {say['saglikli_kontrol']} sağlıklı, {say['uyari_kontrol']} uyarı, "
            f"{say['kritik_kontrol']} kritik | {say['uygulanan_onarim']} güvenli onarım | "
            f"{say['seviye3_kuyruk']} Seviye-3 kuyruk kaydı"
        ),
        "",
        "## Kontrol Sonuçları",
        "",
        "| Kontrol | Durum | Özet |",
        "|---|---|---|",
    ]
    for ad, bilgi in rapor["kontroller"].items():
        satirlar.append(f"| `{ad}` | `{bilgi['durum']}` | {bilgi['ozet']} |")

    if rapor["uygulanan_onarimlar"]:
        satirlar.extend(["", "## Uygulanan Güvenli Onarımlar (Seviye 1–2)", ""])
        for o in rapor["uygulanan_onarimlar"]:
            satirlar.append(
                f"- **S{o['seviye']} `{o['islem']}`** (`{o['hedef']}` → `{o['sonuc']}`): {o['aciklama']}"
            )

    if rapor["onarim_kuyrugu"]:
        satirlar.extend(["", "## Seviye-3 Onarım Kuyruğu (İnsan / Kod İncelemesi)", ""])
        for k in rapor["onarim_kuyrugu"]:
            satirlar.append(
                f"- **[{k['oncelik'].upper()}] `{k['id']}`** (`{k['modul']}` / `{k['kaynak']}`): "
                f"{k['kok_neden']} — *Öneri:* {k['onerilen_duzeltme']}"
            )

    return "\n".join(satirlar) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 -m app.sistem_denetci",
        description="AgroEngine Üst-Denetçi (kontrol, güvenli Seviye-1/2 onarım, sıfır-PII rapor).",
    )
    mod_grup = parser.add_mutually_exclusive_group()
    mod_grup.add_argument("--check", action="store_true", help="Salt okunur sistem kontrolü.")
    mod_grup.add_argument("--heal", action="store_true", help="Güvenli Seviye-1/2 onarım ve rapor üretimi.")
    parser.add_argument("--report-md", action="store_true", help="Türkçe Markdown özeti stdout'a yaz.")
    parser.add_argument("--state", default=str(VARSAYILAN_STATE), help="Sunucu durum klasörü (STATE).")
    parser.add_argument("--app-dir", default=None, help="AgroEngine uygulama klasörü (opsiyonel).")
    parser.add_argument("--out", default=None, help="JSON rapor çıktı yolu (varsayılan: --heal için STATE/sistem_denetci_raporu.json).")
    parser.add_argument("--md-out", default=None, help="Markdown rapor çıktı yolu.")
    parser.add_argument(
        "--fail-on-critical",
        action="store_true",
        help="Genel durum 'kritik' ise çıkış kodu 2 döndür.",
    )
    args = parser.parse_args(argv)

    heal = bool(args.heal)
    state_yol = Path(args.state)
    rapor = denetle(state_yol, app_dir=args.app_dir, heal=heal)

    out_yol: Path | None = Path(args.out) if args.out else (
        state_yol / RAPOR_DOSYASI if heal and state_yol.is_dir() else None
    )
    md_yol: Path | None = Path(args.md_out) if args.md_out else (
        state_yol / "sistem_denetci_raporu.md" if heal and state_yol.is_dir() else None
    )
    json_metin, md_metin = raporu_guvenli_yaz(rapor, json_yol=out_yol, md_yol=md_yol)

    if args.report_md:
        sys.stdout.write(md_metin)
    elif out_yol is None:
        sys.stdout.write(json_metin)

    if args.fail_on_critical and rapor["genel_durum"] == "kritik":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
