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
    # 9 Aralık 2026: Türkiye haberinde kural tutmazsa "araştırma" değil, editör seçer
    r=classify("Hasat başladı","","Türkiye",["policy"])
    assert r["suggested_category"] is None and r["category_reason"]==["editor_choice"] and r["category_editor_choice"]
    assert classify("Harvest","","ABD",["technology"])["suggested_category"]=="dunyadan"

@pytest.mark.parametrize("title,expected",[
    ("Yeni model traktör",None),
    ("primer gübre",None),
    ("baraj doluluk oranı",None),
    ("prim ödemeleri","destekler-ve-mevzuat"),
    ("dolu vurdu","hava-ve-iklim"),
    ("Çözüm modeli geliştirildi","yapilmasi-gerekenler"),
    ("Primlerinden yararlanıyor","destekler-ve-mevzuat"),
])
def test_ambiguous_roots(title,expected):
    assert classify(title,"","Türkiye")["suggested_category"]==expected


# Kabul tablosu: 9 Aralık 2026 inceleme kuyruğu (issue #194), talimat "Haber kategori ayrımı düzeltmesi"
@pytest.mark.parametrize("title,expected",[
    ("Sebze fidesi fiyatlarında rekabet ihlali! İşte ceza kesilen 16 firma ve üretici birliği", {"destekler-ve-mevzuat"}),
    ("Fidecilere 81,3 milyon lira ceza", {"destekler-ve-mevzuat"}),
    ("Gönen'de tarım arazisine dökülen atığa 105 milyon TL ceza", {"destekler-ve-mevzuat"}),
    ("Birliğin ihmalinin faturası yetiştiriciye çıktı! Çorum'da koyun keçi üreticileri ilave destekten mahrum kaldı!",
     {"destekler-ve-mevzuat", "sorunlar"}),
    ('Şeker Sektöründe Alarm: "Maliyetler ve Kayıt Dışı Tatlandırıcılar Sektörü Zorluyor"', {"sorunlar"}),
    ("2027 yılında geçerli birinci derece tarımsal örgütler listesi açıklandı", {"destekler-ve-mevzuat"}),
])
def test_acceptance_categories(title,expected):
    r=classify(title,"","Türkiye")
    assert r["suggested_category"] in expected and r["category_review_required"]

@pytest.mark.parametrize("title,topic",[
    ("Dünya piyasalarında üre fiyatları geriledi! Türkiye'de gübre fiyatları düşecek mi?", "market"),
    ("Brezilya canlı sığır ihracatında tarihi rekor kırdı", "trade"),
    ("Yumurta sektöründen planlı üretim ve öngörülebilir ihracat çağrısı", "trade"),
    ("Celepler Grubu Hayvancılıkta Entegrasyonla Büyüyor", None),
])
def test_unmatched_turkey_news_goes_to_editor_not_research(title,topic):
    r=classify(title,"","Türkiye")
    assert r["suggested_category"] is None and r["category_editor_choice"] and r["category_review_required"]
    assert r["category_reason"][0]=="editor_choice"
    assert (r["category_reason"][1:]==[topic]) if topic else r["category_reason"]==["editor_choice"]

def test_research_only_with_research_words():
    assert classify("Üniversitede yeni buğday çeşidi denemesi","","Türkiye")["suggested_category"]=="arastirma"
    assert classify("Bilimsel çalışma: toprak nemi","","Türkiye")["suggested_category"]=="arastirma"

def test_scoring_picks_most_hits_and_ties_keep_rule_order():
    # sorunlar 2 isabet (ihmal, mahrum) > destekler 1 (destek)
    assert classify("Birliğin ihmali","Üreticiler destekten mahrum kaldı","Türkiye")["suggested_category"]=="sorunlar"
    # eşitlik: bugünkü sıra (sorunlar, destekler, ..., teknoloji)
    assert classify("Drone desteği","Üreticinin borçlarını artırdı","Türkiye")["suggested_category"]=="sorunlar"

def test_world_news_unchanged():
    assert classify("Harvest","","ABD",["technology"])["suggested_category"]=="dunyadan"
    assert classify("New research on wheat","","Avrupa")["suggested_category"]=="dunyadan"
    assert classify("Üretim","Yeni sensörler","ABD")["suggested_category"]=="teknoloji"

def test_site_memory_accepts_editor_choice_but_not_unknown_category():
    from app.site_memory import inspect
    cand={"id":"x","kategori":None,"tarih":"2026-12-09","baslik":"Celepler Grubu büyüyor","kaynaklar":[]}
    assert inspect(cand,[])["status"]=="draft_review"
    with pytest.raises(ValueError):inspect({**cand,"kategori":"yok-boyle"},[])


# ---- #197 sonrası ince ayar (editör, 9 Aralık 2026) ----
@pytest.mark.parametrize("title",["Kararlı adımlar sürüyor","Cezaevinde tarım atölyesi açıldı","Gübre fiyat listesi yayımlandı",
                                  "Kuru incir ihracatı yasaklanacak mı"])
def test_narrow_roots_do_not_overmatch(title):
    r=classify(title,"","Türkiye")
    assert r["suggested_category"]!="destekler-ve-mevzuat", r

@pytest.mark.parametrize("title",["2027 örgütler listesi açıklandı","Bakanlık kararı yayımlandı","İhracat yasağı kalktı",
                                  "Fidecilere 81,3 milyon lira ceza"])
def test_narrow_roots_still_match_their_forms(title):
    assert classify(title,"","Türkiye")["suggested_category"]=="destekler-ve-mevzuat"

def test_alarm_only_for_turkey_world_unchanged():
    assert classify("Şeker sektöründe alarm","","Türkiye")["suggested_category"]=="sorunlar"
    for region in ("Avrupa","ABD"):
        r=classify("Avrupa'da kuş gribi alarmı","",region)
        assert r["suggested_category"]=="dunyadan" and r["category_reason"]==["region_fallback"]

def test_same_root_counts_once():
    r=classify("Üreticiye para cezası: ceza 5 milyon lira","","Türkiye")
    assert r["category_reason"]==["ceza"]
    # 'ceza' ve 'para cezası' tek isabet (1) < iki sorun sözcüğü (ihmal, mahrum); birleştirme olmasa 2–2 eşitlikte
    # yaptırım kuralı mevzuata götürürdü
    assert classify("Birliğin ihmali: para cezası ve ceza","Üretici mahrum kaldı","Türkiye")["suggested_category"]=="sorunlar"

def test_regression_tarim_kredi_insurance_crisis_is_a_problem():
    """Tarım Kredi kurum adıdır (kredi desteği değil), 'sigorta primi' destek primi değildir; haber Sorunlar'a gider.
    #197 öncesi Sorunlar idi; #197 puanlaması 'kredi' ve 'prim' ile mevzuata kaydırmıştı."""
    r=classify("Tarım Kredi'de sigorta primi krizi","","Türkiye")
    assert r["suggested_category"]=="sorunlar" and r["category_reason"]==["kriz"]
    assert classify("Çiftçiye faizsiz kredi desteği","","Türkiye")["suggested_category"]=="destekler-ve-mevzuat"
