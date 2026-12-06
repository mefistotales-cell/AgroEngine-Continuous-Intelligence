import pytest
from app.seo_preview import preview
def test_metadata_not_publication():
    r=preview({"title":"  Farm research  ","url":"https://example.org/news","suggested_category":"arastirma","language":"en"})
    assert r["source_title"]=="Farm research" and "title_suggestion" not in r
    assert r["canonical_url"] is None and r["description"] is None and not r["publishable"]
def test_invalid():
    with pytest.raises(ValueError):preview({"title":"Test","url":"http://example.org","suggested_category":"arastirma"})
