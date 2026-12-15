"""Ortak zarf ölçülmeyen alanı null bırakır ve kanıtsız başarı yazmaz."""
import pytest

from app.motor_zarfi import gorev_zarfi, kanit_kaydi, sozlesme, tekrar_anahtari


def test_olculmeyen_alan_null():
    z = gorev_zarfi({"task_id": "t1", "engine_id": "agtech"})
    assert z["cpu_seconds"] is None and z["peak_memory_bytes"] is None
    assert z["status"] == "olculemedi"
    assert sozlesme()["publish_enabled"] is False


def test_basari_cikti_ve_bitis_ister():
    with pytest.raises(ValueError):
        gorev_zarfi({"status": "basarili"})
    with pytest.raises(ValueError):
        gorev_zarfi({"status": "basarili", "output_ref": "cikti.json", "finished_at": "2026-12-15T00:00:00Z", "error_code": "x"})
    z = gorev_zarfi({"status": "basarili", "output_ref": "cikti.json", "finished_at": "2026-12-15T00:00:00Z", "source_refs": ["https://example.org/a"]})
    assert z["status"] == "basarili" and z["error_code"] is None


def test_ayni_girdi_ayni_anahtar():
    a = tekrar_anahtari("agtech", "pilot-1", "abc")
    b = tekrar_anahtari("agtech", "pilot-1", "abc")
    c = tekrar_anahtari("agtech", "pilot-1", "def")
    assert a == b and a != c


def test_dogrulama_kaynak_ister_ve_bos_karsilastirma_kanit_gerekli():
    with pytest.raises(ValueError):
        kanit_kaydi({"kanit_turu": "dogrulandi"})
    k = kanit_kaydi({"kayit_id": "p1", "baslik": "örnek"})
    assert k["kanit_turu"] == "aday"
    assert k["turkiye_karsilastirmasi"]["durum"] == "kanıt gerekli"
    assert k["ekonomik_degerlendirme"]["durum"] == "kanıt gerekli"
    assert k["sure_ms"] is None
