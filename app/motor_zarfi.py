"""Ortak motor zarfı. Ölçülmeyen alan null kalır; başarı kanıtsız yazılmaz.

V7 sözleşme alanları. Sayı üretilmez. Yayın kapalı.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "motor_sozlesmesi.json"

DURUMLAR = ("basarili", "basarisiz", "olculemedi", "engel")
KANIT_TURLERI = ("varsayim", "aday", "kunye", "dogrulandi", "editor_onayli")


def sozlesme(yol=None):
    data = json.loads(Path(yol or CONFIG).read_text(encoding="utf-8"))
    if data.get("publish_enabled") is not False:
        raise ValueError("publish_enabled false olmalı")
    return data


def tekrar_anahtari(engine_id, input_ref, icerik_hash=None):
    """Aynı motor, girdi ve içerik ikinci kez yeni iş sayılmaz."""
    ham = "|".join("" if x is None else str(x) for x in (engine_id, input_ref, icerik_hash))
    return hashlib.sha256(ham.encode("utf-8")).hexdigest()


def gorev_zarfi(olculen=None):
    """Eksik ölçüm null. Başarı, çıktı ve bitiş olmadan ve hata kodu varken yazılmaz."""
    s = sozlesme()
    alanlar = s["gorev_alanlari"]
    z = {k: None for k in alanlar}
    z["schema_version"] = s["schema_version"]
    z["source_refs"] = []
    z["attempt"] = 1
    z["retryable"] = False
    z["status"] = "olculemedi"
    for k, v in (olculen or {}).items():
        if k not in z:
            raise ValueError(f"tanımsız görev alanı: {k}")
        z[k] = v
    if z["status"] not in s["durumlar"]:
        raise ValueError(f"tanımsız durum: {z['status']}")
    if z["status"] == "basarili":
        if not z["output_ref"] or not z["finished_at"]:
            raise ValueError("başarı çıktı ve bitiş olmadan yazılmaz")
        if z["error_code"]:
            raise ValueError("hatalı görev başarılı sayılmaz")
    for sayi in ("cpu_seconds", "peak_memory_bytes", "io_bytes", "duration_ms", "attempt"):
        v = z[sayi]
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            raise ValueError(f"{sayi} ölçülmüş sayı olmalı ya da null")
    if not isinstance(z["source_refs"], list):
        raise ValueError("source_refs liste olmalı")
    return z


def kanit_kaydi(olculen=None):
    """Kanıt kaydı. Doğrulandı ve editör onayı kaynak adres ister. Eksik karşılaştırma kanıt gerekli kalır."""
    s = sozlesme()
    alanlar = s["kanit_alanlari"]
    k = {a: None for a in alanlar}
    k["kanit_turu"] = "aday"
    for ad, v in (olculen or {}).items():
        if ad not in k:
            raise ValueError(f"tanımsız kanıt alanı: {ad}")
        k[ad] = v
    if k["kanit_turu"] not in s["kanit_turleri"]:
        raise ValueError(f"tanımsız kanıt türü: {k['kanit_turu']}")
    if k["kanit_turu"] in ("dogrulandi", "editor_onayli") and not k["canonical_url"]:
        raise ValueError("doğrulama kaynak adres olmadan yazılmaz")
    if k["turkiye_karsilastirmasi"] is None:
        k["turkiye_karsilastirmasi"] = {"durum": "kanıt gerekli", "gerekce": "Türkiye kaydı verilmedi"}
    if k["ekonomik_degerlendirme"] is None:
        k["ekonomik_degerlendirme"] = {"durum": "kanıt gerekli", "gerekce": "maliyet veya getiri kaydı verilmedi"}
    return k
