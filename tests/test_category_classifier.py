import pytest
from app.category_map import classify
@pytest.mark.parametrize("title,expected",[
("Çiftçiler borçlarını ödeyemiyor","sorunlar"),("Üretici maliyet artışından mağdur","sorunlar"),
("Üreticiler desteklerinden yararlanıyor","destekler-ve-mevzuat"),("Hibe başvuruları başladı","destekler-ve-mevzuat"),
("Kuraklıkta üretim","hava-ve-iklim"),("Zirai don uyarısı","hava-ve-iklim"),
("KDV oranı değişti","muhasebe-ve-vergi"),("E-fatura uygulaması","muhasebe-ve-vergi"),
("Drone ile tarla ölçümü","teknoloji"),("Yapay zekâ uygulamaları","teknoloji"),
("Üretim için çözüm önerisi","yapilmasi-gerekenler"),("Örnek uygulama yaygınlaşmalı","yapilmasi-gerekenler")])
def test_categories(title,expected):
    r=classify(title,"","Türkiye")
    assert r["suggested_category"]==expected and r["category_reason"] and r["category_review_required"]
def test_priority_and_summary():
    assert classify("Drone desteği","Üreticinin borçlarını artırdı","Türkiye")["suggested_category"]=="sorunlar"
    assert classify("Üretim","Yeni sensörler","ABD")["suggested_category"]=="teknoloji"
def test_region_fallback():
    assert classify("Hasat başladı","","Türkiye",["policy"])["suggested_category"]=="arastirma"
    assert classify("Harvest","","ABD",["technology"])["suggested_category"]=="dunyadan"

@pytest.mark.parametrize("title,expected",[
    ("Yeni model traktör","arastirma"),
    ("primer gübre","arastirma"),
    ("baraj doluluk oranı","arastirma"),
    ("prim ödemeleri","destekler-ve-mevzuat"),
    ("dolu vurdu","hava-ve-iklim"),
    ("Çözüm modeli geliştirildi","yapilmasi-gerekenler"),
    ("Primlerinden yararlanıyor","destekler-ve-mevzuat"),
])
def test_ambiguous_roots(title,expected):
    assert classify(title,"","Türkiye")["suggested_category"]==expected
