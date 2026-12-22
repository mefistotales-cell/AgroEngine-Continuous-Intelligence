"""Ortak test düzeni."""
import pytest


@pytest.fixture(autouse=True)
def _saglayicilar_acik(monkeypatch):
    """Sıra, kota ve geçiş testleri bütün sağlayıcılarla sınanır; editörün kapattıkları (model_router.KAPALI) ayrı testtedir."""
    monkeypatch.setenv("MODEL_KAPALI", "")
