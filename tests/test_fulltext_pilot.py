import pytest
from app.fulltext_pilot import screen,retrieve
def test_structure():
    r=screen(b"<article><body><sec><title>Methods</title><p>Study design.</p></sec><sec><title>Results</title><p>Results here.</p><table-wrap/></sec></body></article>")
    assert r["methods_section"] and r["results_section"] and r["tables"]==1
    assert not r["claims_verified"] and not r["publishable"]
def test_reject():
    with pytest.raises(ValueError):screen(b"<!DOCTYPE article><article/>")
    with pytest.raises(ValueError):retrieve("../bad")
    with pytest.raises(ValueError):screen(b"<article/>")
