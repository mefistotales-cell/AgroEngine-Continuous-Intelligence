"""Ortak test düzeni."""
import pytest


@pytest.fixture(autouse=True)
def _saglayicilar_acik(monkeypatch):
    """Sıra, kota ve geçiş testleri bütün sağlayıcılarla sınanır; editörün kapattıkları (model_router.KAPALI) ayrı testtedir."""
    monkeypatch.setenv("MODEL_KAPALI", "")


@pytest.fixture(autouse=True)
def _tukenen_model_izi_kalmaz(monkeypatch):
    """Bir testte "tükendi" sayılan model sonraki testte de tükenmiş görünmesin: testler tek süreçte ve her sırada aynı sonucu verir."""
    from app import model_draft
    monkeypatch.setattr(model_draft, "EXHAUSTED", {})
