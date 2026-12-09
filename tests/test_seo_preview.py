import pytest
from app.seo_preview import preview
def test_metadata_not_publication():
    r=preview({"title":"  Farm research  ","url":"https://example.org/news","suggested_category":"arastirma","language":"en"})
    assert r["source_title"]=="Farm research" and "title_suggestion" not in r
    assert r["canonical_url"] is None and r["description"] is None and not r["publishable"]
def test_invalid():
    with pytest.raises(ValueError):preview({"title":"Test","url":"http://example.org","suggested_category":"arastirma"})


def test_seo_for_draft_issue():
    from app.seo_preview import for_draft, meta_description
    draft = {"seo_title": "Domates hasadında robot dönemi: Türkiye neden geride?",
             "draft": "## Dünyada ne oluyor\nJaponya'da çiftlikler kiraz domates hasadında robot kullanmaya başladı [1]. "
                      "Bu uygulama işçilik açığını kapatmayı amaçlıyor ve hasat kayıplarını azaltabilir [2]. " * 3}
    inv = [{"id": "domates-fiyatlari", "baslik": "Domates fiyatları düştü", "tarih": "2026-12-01"},
           {"id": "bugday", "baslik": "Buğday alım fiyatı", "tarih": "2026-12-02"},
           {"id": "domates-robot", "baslik": "Domates hasadında robot denemesi", "tarih": "2026-11-01"}]
    seo = for_draft({"seo_phrase": "domates tarım teknolojisi Türkiye"}, draft, "practice_absent", ["tomato"], inv)
    assert len(seo["meta_description"]) <= 156 and "[1]" not in seo["meta_description"] and not seo["meta_description"].startswith("#")
    assert "domates tarım teknolojisi Türkiye" in seo["keywords"] and "domates" in seo["keywords"]
    assert seo["search_intent"].startswith("bilgi")
    assert [r["url"].rsplit("/", 1)[1] for r in seo["related_content"]] == ["domates-robot.html", "domates-fiyatlari.html"]
    assert seo["checks"] == [] and "siteye yazılmaz" in seo["note"]
    assert meta_description("Kısa metin [3].") == "Kısa metin ."


def test_seo_lines_rendered_in_issue():
    from app.comparison.draft_issues import seo_lines
    lines = seo_lines({"title": "T", "title_length": 1, "meta_description": "M", "keywords": ["a"], "search_intent": "bilgi",
                       "related_content": [{"title": "R", "url": "https://www.cukurovadefteri.com/yazi/r.html"}], "checks": ["uyarı"]})
    text = "\n".join(lines)
    assert "SEO önerisi" in text and "siteye yazılmadı" in text and "yazi/r.html" in text and "Uyarı: uyarı" in text
    assert seo_lines(None) == []


def test_editor_choice_category_is_previewed_without_category():
    """9 Aralık 2026: kural tutmayan Türkiye haberinde kategori None (editör seçer); source-intake düşmez."""
    r=preview({"title":"Celepler Grubu büyüyor","url":"https://example.org/n","suggested_category":None})
    assert r["category"] is None and r["missing"][0]=="category (editor choice)" and r["publishable"] is False
    with pytest.raises(ValueError):preview({"title":"Test","url":"https://example.org/n","suggested_category":"yok-boyle"})
