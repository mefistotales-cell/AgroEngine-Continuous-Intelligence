from app.fairs import calendar, detect, upcoming


def test_known_fair_detected_turkish_and_foreign():
    assert detect({"title": "AGROEXPO 2027 kapılarını açıyor"})["id"] == "agroexpo"
    assert detect({"title": "Konya Tarım Fuarı'nda traktör satışları"})["id"] == "konya-tarim"
    assert detect({"title": "Agritechnica 2027 to focus on AI"})["id"] == "agritechnica"
    assert detect({"title": "Growtech Antalya'da tıbbi kenevir bölümü"})["id"] == "growtech-antalya"


def test_generic_fair_words_but_not_export():
    assert detect({"title": "Bursa'da tarım fuarı açıldı"}) == {"id": None, "name": None}
    assert detect({"title": "Feria agrícola de Mendoza"}) == {"id": None, "name": None}
    assert detect({"title": "Wheat exports rise"}) is None
    assert detect({"title": "Export prices for cotton"}) is None
    assert detect({"title": "Pamuk üretimi yarıya indi"}) is None
    assert detect({"title": "¿El lunes 7 de diciembre es feriado? Qué pasa con el agro"}) is None
    assert detect({"title": "Feira agropecuária em Goiás"}) == {"id": None, "name": None}


def test_upcoming_window_and_unverified_excluded():
    soon = upcoming("2026-12-06", days=90)
    ids = [f["id"] for f in soon]
    assert ids == ["agroexpo", "world-ag-expo"]
    assert soon[0]["days_until"] == 58
    assert all(f["date_status"] != "to_verify" for f in upcoming("2026-12-06", days=3650))
    # Süren fuar "0 veya negatif gün" ile listelenir, biten fuar listelenmez.
    assert "agroexpo" in [f["id"] for f in upcoming("2027-02-04", days=1)]
    assert "agroexpo" not in [f["id"] for f in upcoming("2027-02-07", days=1)]


def test_calendar_has_turkey_and_world():
    regions = {f["region"] for f in calendar()}
    assert "Türkiye" in regions and "Avrupa" in regions and "ABD" in regions
