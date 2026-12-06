from app.site_memory import similarity,inspect

def test_inflection():
    assert similarity("Gübre fiyatları yükseldi","Gübrede fiyatlar yükseliyor")>0.45
    assert similarity("Gübre fiyatları yükseldi","Ayçiçeği hasadı başladı")<0.45

def test_exact():
    assert similarity("Gübre fiyatları","Gübre fiyatları")==1

def test_shared_source_review():
    row={"id":"a","kategori":"arastirma","tarih":"2026-12-01","baslik":"Gübre fiyatları","kaynaklar":[{"url":"https://example.org/a"}]}
    candidate={**row,"id":"b","baslik":"Different title"}
    assert inspect(candidate,[row])["status"]=="review_duplicate"
