from app.category_map import classify

def test_unrelated_words_do_not_trigger_crisis_or_protest():
    for title in ("Krizantem üretimi", "Eylemsizlik ölçümü", "Su yüzeylerinde enerji", "Tarım stratejisi"):
        assert classify(title, "", "Türkiye")["suggested_category"] == "arastirma"

def test_real_crisis_and_protest_inflections():
    for title in ("Üreticinin krizi", "Çiftçilerin eylemleri", "Süt krizinde yeni gelişme", "Çiftçi eyleminde açıklama"):
        assert classify(title, "", "Türkiye")["suggested_category"] == "sorunlar"

def test_summary_remains_evidence():
    assert classify("Tarım stratejisi", "Üreticiler kriz nedeniyle zorlanıyor", "Türkiye")["suggested_category"] == "sorunlar"
