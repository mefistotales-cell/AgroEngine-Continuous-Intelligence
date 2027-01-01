import json

import pytest

from app import cost_discovery as cd

SEED = "https://arastirma.tarimorman.gov.tr/tepge/Menu/36/Durum-Ve-Tahmin-Raporlari"
SPEC = {"id": "tepge", "institution": "TEPGE", "region": "Türkiye", "seed": SEED, "hosts": ["arastirma.tarimorman.gov.tr"],
        "link_pattern": "Durum.{0,4}Tahmin.*\\.pdf$", "formats": ["pdf"], "max_documents": 2}
HTML = b"""<html><a href="/tepge/Belgeler/PDF Durum-Tahmin Raporlari/Pamuk Durum Tahmin Raporu 2024.pdf">Pamuk</a>
<a href="https://evil.example/Durum Tahmin.pdf">dis</a><a href="/tepge/iletisim">iletisim</a>
<a href="/tepge/Belgeler/Bugday Durum Tahmin 2025.pdf">Bugday</a><a href="/tepge/Belgeler/Misir Durum Tahmin 2025.pdf">Misir</a></html>"""
ERS = (b'"Commodity","Category","Item","Units","Size","Region","Country","Year","Value","Survey base year"\n'
       b'"Wheat","Operating costs","Fertilizer  ","dollars per planted acre","No specific size","U.S. total","United States","2024","58.1","2022"\n'
       b'"Wheat","Operating costs","Fertilizer  ","dollars per planted acre","No specific size","Heartland","United States","2024","103.7","2022"\n'
       b'"Wheat","Gross value of production","Yield","bushels per planted acre","No specific size","U.S. total","United States","2024","51.7","2022"\n'
       b'"Wheat","Net value","Value of production less total costs listed","dollars per planted acre","No specific size","U.S. total","United States","2024","-120.5","2022"\n')
TABLE = {"page": 37, "index": 20, "caption": "Ek Tablo 20. Birim pamuk maliyeti", "rows": [
    ["", "2021", "2022", "2023"],
    ["Birim maliyet (TL/kg)", "6,10", "11,85", "19,40"],
    ["Mazot desteği (TL/da)", "22", "75", "103"],
    ["Kütlü verim", "480", "490", "500"],  # birim yok: alınmaz
]}


def test_discover_only_allowed_hosts_and_pattern():
    docs = cd.discover(SPEC, opener=lambda url: HTML)
    assert [d["url"].rsplit("/", 1)[1] for d in docs] == ["Pamuk%20Durum%20Tahmin%20Raporu%202024.pdf", "Bugday%20Durum%20Tahmin%202025.pdf"]
    assert all(d["url"].startswith("https://arastirma.tarimorman.gov.tr/") for d in docs)  # en çok 2, dış alan adı yok


def test_ers_csv_us_total_only_with_units():
    vals = cd.from_ers_csv(ERS, {})
    assert [(v["item"], v["value"], v["unit"]) for v in vals] == [
        ("fertilizer", "58.1", "dollars per planted acre"), ("yield", "51.7", "bushels per planted acre"),
        ("net_return", "-120.5", "dollars per planted acre")]
    with pytest.raises(ValueError):
        cd.from_ers_csv(b'"a","b"\n1,2\n', {})


def test_tables_need_explicit_unit_and_separate_support():
    vals = cd.from_tables([TABLE], {})
    items = {(v["item"], v["period"], v["value"]) for v in vals}
    assert ("total_cost", "2023", "19.4") in items and ("support", "2022", "75") in items
    assert not any(v["item"] == "yield" for v in vals)  # birimsiz verim satırı alınmadı
    assert "sayfa 37, tablo 20" in vals[0]["record"]


def test_run_end_to_end_with_errors_reported(tmp_path):
    sources = tmp_path / "s.json"
    broken = dict(SPEC, id="kapali", seed="https://arastirma.tarimorman.gov.tr/yok")
    sources.write_text(json.dumps({"note": "", "sources": [SPEC, broken]}))

    def opener(url):
        if url.endswith("robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        if url == SEED:
            return HTML
        if url.endswith("/yok"):
            raise OSError("404")
        return b"%PDF-1.4 fixture"
    report = cd.run(tmp_path, sources, opener=opener, tables_of=lambda path: [TABLE])
    src = {s["source_id"]: s for s in report["sources"]}
    assert src["tepge"]["extraction"]["read"] == 2 and src["kapali"]["errors"] and src["kapali"]["access"]["ok"] == 0
    assert report["totals"]["access_attempted"] == 4 and report["totals"]["access_ok"] == 3  # 2 kaynak + 2 belge
    assert report["totals"]["extraction_rate"] == 1.0
    assert {v["products"][0] for v in report["values"]} == {"cotton", "wheat"}  # ürün belge adından
    assert all(v["status"] == "aday" for v in report["values"])
    body, needed = cd.render(report)
    assert needed and "Adaydır" in body and "kapali" in body


def test_robots_disallow_respected(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC]}))
    report = cd.run(tmp_path, sources, opener=lambda url: b"User-agent: *\nDisallow: /\n" if url.endswith("robots.txt") else HTML)
    assert "robots" in report["sources"][0]["errors"][0] and report["values"] == []


def test_persist_and_attach_economics_evidence(tmp_path):
    pytest.importorskip("duckdb")
    from app import knowledge
    archive = tmp_path / "research.duckdb"
    report = {"retrieved": "2026-12-08T05:00", "values": [
        {"source": "https://www.ers.usda.gov/media/4978/wheat.csv", "institution": "USDA ERS", "region": "ABD", "products": ["wheat"],
         "item": "fertilizer", "label": "Fertilizer", "period": "2024", "value": "58.1", "unit": "dollars per planted acre", "record": "r"},
        {"source": "https://arastirma.tarimorman.gov.tr/x.pdf", "institution": "TEPGE", "region": "Türkiye", "products": ["wheat"],
         "item": "support", "label": "Mazot desteği (TL/da)", "period": "2024", "value": "103", "unit": "TL/da", "record": "r"}]}
    assert cd.persist(report, archive)["new"] == 2 and cd.persist(report, archive)["new"] == 0
    knowledge.store(archive, [knowledge.entry("production_cost", "wheat|Çukurova|2024",
                                              {"subject": "wheat", "region": "Çukurova", "period": "2024", "value": "5083", "unit": "TL/da",
                                               "currency": "TRY"}, ["https://kaynak.example/maliyet"], origin="curated")], "2026-12-08")
    out = tmp_path / "out"
    out.mkdir()
    (out / "gaps-report.json").write_text(json.dumps({"gaps": [{"id": "g1", "subjects": ["wheat"]}]}))
    (out / "recommendations.json").write_text(json.dumps({"cards": [{"gap_id": "g1"}]}))
    assert cd.attach(out, archive) == 1
    ev = json.loads((out / "recommendations.json").read_text())["cards"][0]["economics_evidence"]
    # 2024 değeri tarihsel (güncel: içinde bulunulan ve önceki yıl); destek maliyet sayılmaz
    assert ev["approved_costs"][0]["value"] == "5083" and ev["cost_candidates_total"] + ev["historical_total"] == 1
    cand = (ev["cost_candidates"] + ev["historical_candidates"])[0]
    assert cand["status"] == "aday" and cand["vintage"] == cd.vintage("2024")[0] and "onaylı" in ev["rule"] and "Tarihsel" in ev["rule"]


def test_time_budget_reports_skipped_documents(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC]}))
    opener = lambda url: b"User-agent: *\nAllow: /\n" if url.endswith("robots.txt") else (HTML if url == SEED else b"%PDF-1.4")
    report = cd.run(tmp_path, sources, opener=opener, tables_of=lambda p: [TABLE], budget=-1)
    s = report["sources"][0]
    assert s["extraction"]["read"] == 0 and all("süre bütçesi" in e for e in s["errors"]) and len(s["errors"]) == 2


TZOB_HTML = """<html><head><title>Buğdayda hasada sayılı günler kaldı - TZOB</title>
<meta property="article:published_time" content="2025-06-02T10:00:00+03:00"></head><body><nav>maliyet 1 TL/kg menü</nav>
<p>TZOB Genel Başkanı açıklamasında, buğdayın kilogram maliyetinin 13 lira 25 kuruşa ulaştığını belirtti.
Kuru tarımda dekar başına maliyet 9.850 TL oldu. Üreticiler hasada hazırlanıyor.</p>
<p>Mazot fiyatı 52 TL oldu.</p><p>Geçen yıl 2024 yılında kilogram maliyeti 9,75 TL idi.</p></body></html>""".encode()


def test_text_adapter_needs_cost_word_and_unit():
    vals = cd.from_text(TZOB_HTML, {"url": "https://www.tzob.org.tr/bugdayda-hasada-sayili-gunler-kaldi/"})
    got = [(v["value"], v["unit"], v["period"]) for v in vals]
    assert got == [("13.25", "TL/kg", "2025"), ("9850", "TL/da", "2025"), ("9.75", "TL/kg", "2024")]  # menü ve mazot fiyatı yok
    assert all("yöntem" in v["method"] for v in vals)


def test_html_extract_products_from_title():
    vals = cd.extract({"url": "https://www.tzob.org.tr/x/", "format": "html"}, TZOB_HTML)
    assert vals and all(v["products"] == ["wheat"] for v in vals) and all("product_hint_text" not in v for v in vals)


def test_vintage_separates_historical():
    from datetime import date
    today = date(2026, 12, 7)
    assert cd.vintage("2025", today) == ("güncel", 2025) and cd.vintage("2019", today) == ("tarihsel", 2019)
    assert cd.vintage("belirtilmedi", today) == ("belirsiz", None)


@pytest.mark.parametrize("year", [2026, 2027, 2028])
def test_vintage_year_boundary_keeps_current_and_previous_year(year):
    """1 Ocak'ta içinde bulunulan yıl ve önceki yıl güncel kalır; iki yıl öncesi tarihsel olur."""
    from datetime import date
    jan1 = date(year, 1, 1)
    assert cd.vintage(str(year), jan1) == ("güncel", year)
    assert cd.vintage(str(year - 1), jan1) == ("güncel", year - 1)
    assert cd.vintage(str(year - 2), jan1) == ("tarihsel", year - 2)
    assert cd.vintage(f"{year - 1}-06", jan1) == ("güncel", year - 1)


def test_provinces_rotate_through_all():
    from datetime import date, timedelta
    spec = {"id": "il", "kind": "provinces", "institution": "İl", "region": "il", "host_template": "{slug}.tarimorman.gov.tr",
            "seed_template": "https://{slug}.tarimorman.gov.tr/", "link_pattern": "x", "formats": ["pdf"], "max_documents": 1,
            "provinces": ["a", "b", "c", "d", "e"], "provinces_per_run": 2, "method": "m"}
    seen = set()
    for k in range(0, 30, 3):
        out = cd.expand([spec], date(2026, 12, 1) + timedelta(days=k))
        assert len(out) == 2 and out[0]["hosts"] == [out[0]["seed"][8:-1]] and out[0]["region"].endswith("(il)")
        seen |= {o["id"] for o in out}
    assert seen == {f"il:{x}" for x in "abcde"}


def test_login_system_never_requested(tmp_path):
    sources = tmp_path / "s.json"
    spec = {"id": "tamsis", "institution": "TAMSİS", "region": "Türkiye", "access": "giriş-gerektirir", "seed": "https://tbs.tarim.gov.tr/login.aspx",
            "hosts": ["tbs.tarim.gov.tr"], "link_pattern": "-", "formats": ["html"], "max_documents": 1, "method": "m"}
    sources.write_text(json.dumps({"note": "", "sources": [spec]}))
    calls = []
    report = cd.run(tmp_path, sources, opener=lambda u: calls.append(u) or b"")
    assert calls == [] and report["sources"][0]["access"]["skipped"] and report["totals"]["access_attempted"] == 0


def test_dergipark_via_openalex_and_known_article(tmp_path):
    sources = tmp_path / "s.json"
    known = "https://dergipark.org.tr/en/pub/tarekoder/article/1640889"
    spec = {"id": "dergipark", "kind": "openalex", "institution": "DergiPark", "region": "makaledeki bölge", "seed": "https://dergipark.org.tr/",
            "hosts": ["dergipark.org.tr"], "link_pattern": "-", "formats": ["pdf"], "max_documents": 1, "queries": ["maliyet"],
            "known_articles": [known], "method": "makale"}
    sources.write_text(json.dumps({"note": "", "sources": [spec]}))
    other = "https://dergipark.org.tr/tr/pub/x/article/2"

    def opener(url):
        if url.startswith("https://api.openalex.org/"):
            return json.dumps({"results": [{"primary_location": {"landing_page_url": other}},
                                           {"primary_location": {"landing_page_url": "https://evil.example/a"}}]}).encode()
        if url.endswith("robots.txt"):
            return b"User-agent: *\nAllow: /\n"
        if url in (known, other):
            return f'<a href="/en/download/article-file/{url[-1]}">PDF</a>'.encode()
        return b"%PDF-1.4"
    table = {"page": 3, "index": 1, "caption": "Buğday üretim maliyeti", "rows": [["", "2024"], ["Birim maliyet (TL/kg)", "8,40"]]}
    report = cd.run(tmp_path, sources, opener=opener, tables_of=lambda p: [table])
    s = report["sources"][0]
    assert s["access"]["ok"] == 3 and s["extraction"] == {"read": 2, "with_values": 2, "values": 2}
    assert {v["article"] for v in report["values"]} == {known, other}
    assert all(v["method"] == "makale" and v["data_year"] == 2024 and v["source"].startswith("https://dergipark.org.tr/en/download/")
               for v in report["values"])


def test_known_documents_survive_seed_failure(tmp_path):
    sources = tmp_path / "s.json"
    spec = {"id": "tzob", "institution": "TZOB", "region": "Türkiye", "seed": "https://www.tzob.org.tr/", "hosts": ["www.tzob.org.tr"],
            "link_pattern": "maliyet", "formats": ["html"], "max_documents": 1, "method": "basın açıklaması",
            "known_documents": ["https://www.tzob.org.tr/bugdayda-hasada-sayili-gunler-kaldi/"]}
    sources.write_text(json.dumps({"note": "", "sources": [spec]}))

    def opener(url):
        if url == "https://www.tzob.org.tr/":
            raise OSError("zaman aşımı")
        if url.endswith("robots.txt"):  # RFC 9309: 404 → robots yok, serbest
            import urllib.error
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
        return TZOB_HTML
    report = cd.run(tmp_path, sources, opener=opener)
    s = report["sources"][0]
    assert any("keşif sayfası" in e for e in s["errors"]) and s["extraction"]["values"] == 3  # erişim ve çıkarım ayrı
    assert report["by_vintage"]["tarihsel"] + report["by_vintage"]["güncel"] == 3


def test_persist_migrates_old_table(tmp_path):
    from datetime import datetime, timezone
    duckdb = pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    con = duckdb.connect(str(archive))
    con.execute("CREATE TABLE cost_observations (source VARCHAR, institution VARCHAR, region VARCHAR, product VARCHAR, item VARCHAR, "
                "label VARCHAR, period VARCHAR, value VARCHAR, unit VARCHAR, record VARCHAR, status VARCHAR, first_seen VARCHAR, "
                "last_seen VARCHAR, PRIMARY KEY (source, product, label, period, unit))")
    con.execute("INSERT INTO cost_observations VALUES ('https://a/x.pdf','TEPGE','Türkiye','wheat','total_cost','Birim maliyet',"
                "'2019','5','TL/kg','r','aday','t','t')")
    con.close()
    # summary_for dönem türünü okuma anında yeniden hesaplar (içinde bulunulan yıl ve önceki yıl güncel).
    # Sabit 2025, 1 Ocak 2027'de tarihsel olur; güncel dönem bugünün yılından türetilir.
    today = datetime.now(timezone.utc).date()
    current = str(today.year)
    report = {"values": [{"source": "https://b/y.pdf", "institution": "TZOB", "region": "Türkiye", "products": ["wheat"], "item": "total_cost",
                          "label": "kg maliyeti", "period": current, "value": "13.25", "unit": "TL/kg", "record": "r", "method": "basın",
                          "vintage": "güncel", "data_year": today.year}]}
    assert cd.persist(report, archive)["total"] == 2
    rows = cd.summary_for(archive, ["wheat"])
    assert {(r["period"], r["method"]) for r in rows} == {(current, "basın"), ("2019", "belirtilmedi")}
    assert {r["vintage"] for r in rows} == {"güncel", "tarihsel"}
    assert next(r["vintage"] for r in rows if r["period"] == current) == "güncel"
    assert next(r["vintage"] for r in rows if r["period"] == "2019") == "tarihsel"


def test_product_column_table_from_article():
    """Yozgat makalesi (tarekoder 1640889) Çizelge 3/4 biçimi: ürünler sütunda, yıl başlıkta, birim satırda."""
    table = {"page": 6, "index": 3, "caption": "Çizelge 3. Önemli tarla bitkilerinin 2023 yılı masraf ve maliyet analizi", "rows": [
        ["Masraf unsurları", "Buğday", "Arpa", "Nohut"],
        ["Toprak hazırlığı (tohum, işçilik, enerji, akaryakıt) TL/da", "811,50", "760,00", "900,00"],
        ["Toplam üretim maliyeti TL/da", "1.814,58", "1.700,00", "2.100,00"],
        ["Birim maliyet TL/kg", "5,39", "5,90", "14,00"],
        ["Sıra", "1", "2", "3"]]}
    vals = cd.from_tables([table], {})
    got = {(cd.product_of(v["product_hint"])[0], v["item"], v["value"], v["unit"], v["period"]) for v in vals}
    assert ("wheat", "total_cost", "1814.58", "TL/da", "2023") in got and ("wheat", "total_cost", "5.39", "TL/kg", "2023") in got
    assert ("wheat", "composite_cost", "811.5", "TL/da", "2023") in got  # tohuma ya da yakıta yazılmaz
    assert len(vals) == 9  # Nohut sözlükte (chickpea); sözlükte olmayan ürün sütunu alınmaz


def test_unit_in_own_cell_and_header_below_title():
    table = {"page": 6, "index": 3, "caption": None, "rows": [
        ["Çizelge 3. 2023 yılı masraf ve maliyet analizi", "", "", ""],
        ["Masraf unsurları", "Birim", "Buğday", "Arpa"],
        ["Toplam üretim maliyeti", "TL/da", "1.814,58", "1.700,00"],
        ["Birim maliyet", "TL/kg", "5,39", "5,90"],
        ["Verim", "", "318", "300"]]}  # birim yok: alınmaz
    got = {(v["product_hint"], v["value"], v["unit"]) for v in cd.from_tables([table], {})}
    assert got == {("Buğday", "1814.58", "TL/da"), ("Arpa", "1700", "TL/da"), ("Buğday", "5.39", "TL/kg"), ("Arpa", "5.9", "TL/kg")}


def test_depth_two_discovery_and_https_upgrade():
    spec = {"id": "il", "institution": "İl", "region": "il", "seed": "https://kilis.tarimorman.gov.tr/", "hosts": ["kilis.tarimorman.gov.tr"],
            "link_pattern": "(maliyet|faaliyet raporu)", "formats": ["pdf"], "max_documents": 3, "depth": 2, "method": "m"}
    pages = {"https://kilis.tarimorman.gov.tr/": b'<a href="/Menu/12/Faaliyet-Raporlari">Faaliyet Raporlar\xc4\xb1</a><a href="/iletisim">x</a>',
             "https://kilis.tarimorman.gov.tr/Menu/12/Faaliyet-Raporlari":
                 b'<a href="http://kilis.tarimorman.gov.tr/Belgeler/Faaliyet Raporu.pdf">2025</a><a href="https://evil.example/maliyet.pdf">d</a>'}
    docs = cd.discover(spec, opener=lambda u: pages[u])
    assert [d["url"] for d in docs] == ["https://kilis.tarimorman.gov.tr/Belgeler/Faaliyet%20Raporu.pdf"]


def test_transposed_article_table_real_layout():
    """Gerçek Docling çıktısı (dergipark 4614292, s.6–7): ürünler satırda, kalem ve birim sütun başlığında."""
    t6 = {"page": 6, "index": 2, "caption": "", "rows": [
        ["Ürün Adı", "Toprak hazırlığı (tohum, işgücü, enerji, akaryakıt ve yağ) 1", "Bakım (gübre, ilaç) 2",
         "Hasat-harman (hasat, taşıma) 3", "Döner sermaye faizi 4 (1+2+3) · %4.87", "Değişken masraflar toplamı (TL/da) 5"],
        ["Buğday", "811.50", "497.00", "57.50", "66.52", "1,432.52"]]}
    t7 = {"page": 7, "index": 3, "caption": "", "rows": [
        ["Ürün Adı", "Birim fiyat (TL/kg) 1", "Verim (kg/da) 2", "Yan ürün geliri (TL/da) 3", "Toplam üretim değeri (TL/da) 4",
         "Toplam üretim masrafları (TL/da) 5"],
        ["Buğday", "7.48", "318", "100", "2,478.64", "1,814.58"], ["Bakla", "30", "100", "0", "3000", "2500"]]}  # sözlükte yok
    vals = cd.from_tables([t6, t7], {})
    got = {(v["product_hint"], v["item"], v["value"], v["unit"]) for v in vals}
    assert got == {("Buğday", "operating_cost", "1432.52", "TL/da"), ("Buğday", "price", "7.48", "TL/kg"),
                   ("Buğday", "yield", "318", "kg/da"), ("Buğday", "total_cost", "1814.58", "TL/da")}
    assert all(v["period"] == "belirtilmedi" for v in vals)  # yıl tablo başlığında yok: uydurulmaz


def test_usk_raw_milk_label_value_tables():
    """Ulusal Süt Konseyi OCAK-2026-MALIYET.pdf yapısı (Docling tanı çıktısı ve belge): rasyon tablosu ve gider tablosu."""
    doc = {"url": "https://ulusalsutkonseyi.org.tr/wp-content/uploads/OCAK-2026-MALIYET.pdf", "text": "", "format": "pdf"}
    ration = {"page": 1, "index": 0, "caption": "", "rows": [
        ["YEMİN ADI", "YEM MİKTARI (kg/gün)", "BİRİM FİYAT (TL/kg)", "YEM MALİYETİ (TL/gün)"],
        ["KARMA YEM", "8", "16,34", "130,72"], ["MISIR SİLAJI", "20", "4,48", "89,60"], ["TOPLAM", "", "", "298,25"]]}
    costs = {"page": 1, "index": 3, "caption": "EGE BÖLGESİ 1 LİTRE ÇİĞ SÜT MALİYETİ", "rows": [
        ["", "%", "TL"],
        ["1- YEM(KABA-KESİF) GİDERİ +%3 FİRE", "63,35", "298,25"],   # birim "TL": neye göre belirsiz, alınmaz
        ["TOPLAM", "100", "470,79"],
        ["MALİYET (TL/lt)", "", "20,04"]]}
    vals = cd.from_tables([ration, costs], doc)
    got = {(v["item"], v["value"], v["unit"], v["period"], v["region"]) for v in vals}
    assert ("total_cost", "20.04", "TL/lt", "2026-01", "Ege Bölgesi") in got
    assert ("feed", "16.34", "TL/kg", "2026-01", "belirtilmedi") in got and ("feed", "4.48", "TL/kg", "2026-01", "belirtilmedi") in got
    # plain "TL" sütunu ayrı tabloda (gün/litre bağlamı yok): değer alınmaz; rasyon tablosunun TOPLAM'ı belgedeki TL/gün birimiyle
    assert not any(v["unit"] == "TL" or v["value"] in ("470.79", "130.72") for v in vals)
    assert [(v["item"], v["value"], v["unit"]) for v in vals if v["value"] == "298.25"] == [("daily_account", "298.25", "TL/gün")]
    milk = next(v for v in vals if v["unit"] == "TL/lt")
    assert cd.product_of(milk["product_hint"]) == ["dairy"] and "Ege Bölgesi" in milk["label"]
    assert not any("maize" in cd.product_of(v["product_hint"]) and v["unit"] == "TL/kg" and v["value"] == "4.48" and v["item"] != "feed"
                   for v in vals)  # "MISIR SİLAJI" mısır fiyatı sayılmaz


def test_period_of_text_months():
    assert cd.period_of_text("https://x/OCAK-2026-MALIYET.pdf") == "2026-01"
    assert cd.period_of_text("Kasım 2025 raporu") == "2025-11" and cd.period_of_text("rapor-2024.pdf") == "2024"
    assert cd.period_of_text("rapor.pdf") == "belirtilmedi"


def test_uppercase_turkish_labels_match():
    """'MALİYET', 'GÜBRE GİDERİ', 'TOPLAM ÜRETİM MALİYETİ' gibi büyük harfli etiketler (PDF tablolarında yaygın)."""
    assert cd.item_of("MALİYET (TL/lt)") == "total_cost" and cd.item_of("GÜBRE GİDERİ") == "fertilizer"
    assert cd.low("MALİYET") == "maliyet" and cd.low("ISPARTA") == "isparta"


def test_transient_errors_retried_once_permanent_not():
    import ssl
    import urllib.error
    hosts = ["a.gov.tr"]
    calls, waits = [], []

    def flaky(url):
        calls.append(url)
        if len(calls) == 1:
            raise urllib.error.URLError(ConnectionResetError(104, "Connection reset by peer"))
        return b"ok"
    assert cd.get("https://a.gov.tr/x.pdf", hosts, flaky, sleep=waits.append) == b"ok" and len(calls) == 2 and waits == [cd.RETRY_WAIT_S]

    for permanent in (urllib.error.URLError(ssl.SSLCertVerificationError("CERTIFICATE_VERIFY_FAILED")),
                      urllib.error.HTTPError("https://a.gov.tr/x", 404, "nf", {}, None), PermissionError("robots")):
        calls.clear()

        def fail(url, e=permanent):
            calls.append(url)
            raise e
        with pytest.raises(Exception):
            cd.get("https://a.gov.tr/x.pdf", hosts, fail, sleep=waits.append)
        assert len(calls) == 1  # kalıcı hata: tek istek

    calls.clear()

    def always_timeout(url):
        calls.append(url)
        raise TimeoutError("The read operation timed out")
    with pytest.raises(TimeoutError):
        cd.get("https://a.gov.tr/x.pdf", hosts, always_timeout, sleep=waits.append)
    assert len(calls) == 2  # en çok bir yeniden deneme
    assert cd.transient(urllib.error.HTTPError("u", 503, "x", {}, None)) and not cd.transient(ValueError("İzinli olmayan adres"))


def test_approved_value_change_returns_to_candidate_and_rejected_hidden(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    archive = tmp_path / "a.duckdb"
    rep = {"values": [{"source": "https://a.gov.tr/x", "institution": "TEPGE", "region": "Türkiye", "products": ["wheat"], "item": "total_cost",
                       "label": "Maliyet", "period": "2025", "value": "9", "unit": "TL/kg", "record": "r", "method": "m"}]}
    cd.persist(rep, archive)
    with duckdb.connect(str(archive)) as db:
        db.execute("UPDATE cost_observations SET status = 'onaylı'")
    cd.persist(rep, archive)  # aynı değer: onay korunur
    assert cd.summary_for(archive, ["wheat"])[0]["status"] == "onaylı"
    rep["values"][0]["value"] = "10"
    cd.persist(rep, archive)  # değer değişti: yeniden aday
    assert cd.summary_for(archive, ["wheat"])[0]["status"] == "aday"
    with duckdb.connect(str(archive)) as db:
        db.execute("UPDATE cost_observations SET status = 'reddedildi'")
    assert cd.summary_for(archive, ["wheat"]) == []


ALLOW = b"User-agent: *\nAllow: /\n"
PRESS = __import__("pathlib").Path(__file__).parent / "fixtures/cost/ciftciler_birligi.html"


def test_press_release_adapter_value_unit_period_method(tmp_path):
    """Birlik/oda açıklaması: yalnız 'maliyet' cümlesindeki TL tutarı + birim + yıl; birimsiz tutar alınmaz; yöntem kaynaktan."""
    url = "https://www.bloomberght.com/ciftci-2026-bugday"
    spec = {"id": "adana-ciftciler-birligi", "institution": "Adana Çiftçiler Birliği", "region": "Adana (il)", "seed": url,
            "hosts": ["www.bloomberght.com"], "link_pattern": "-", "formats": ["html"], "max_documents": 1,
            "known_documents": [url], "method": "birlik/oda hesabı, resmî değil"}
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "t", "sources": [spec]}))
    rep = cd.run(tmp_path, sources, opener=lambda u: ALLOW if u.endswith("robots.txt") else PRESS.read_bytes())
    got = [(v["value"], v["unit"], v["period"], v["products"], v["region"]) for v in rep["values"]]
    assert got == [("7093.08", "TL/da", "2026", ["wheat"], "Adana (il)")]  # 5.867,08 (TL yok) ve 450 TL (birim yok) alınmaz
    assert rep["values"][0]["method"] == "birlik/oda hesabı, resmî değil" and rep["values"][0]["status"] == "aday"
    line = cd.knowledge_line(rep["values"][0], "wheat")
    entry = json.loads(line)
    assert entry["kind"] == "production_cost" and entry["payload"]["currency"] == "TRY" and entry["sources"] == [url]
    from app.knowledge import entry as validate
    validate(entry["kind"], entry["key"], entry["payload"], entry["sources"], origin="editor")
    body, needed = cd.render(rep)
    assert needed and "Onay için hazır satırlar" in body and '"kind": "production_cost"' in body and "7093.08 TL/da" in body
    assert rep["values"][0]["item"] == "total_cost"  # "dekar" içindeki "kar" kâr sayılmaz


def test_report_without_cost_table_is_recorded_not_error(tmp_path):
    seed = "https://arastirma.tarimorman.gov.tr/tepge/Menu/27/Tarim-Urunleri-Piyasa-Raporlari"
    page = ('<a href="/tepge/Belgeler/Pamuk Tarım Ürünleri Piyasaları Raporu Temmuz-2026.pdf">p</a>'
            '<a href="/tepge/Belgeler/Mısır Tarım Ürünleri Piyasaları Raporu Temmuz-2026.pdf">m</a>').encode()
    spec = {"id": "tepge-piyasa-raporlari", "institution": "TEPGE", "region": "Türkiye", "seed": seed,
            "hosts": ["arastirma.tarimorman.gov.tr"], "link_pattern": "(Mısır|Pamuk).*Piyasaları Raporu.*\\.pdf$",
            "formats": ["pdf"], "max_documents": 6, "record_table_presence": True, "method": "TEPGE piyasa raporu"}
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "t", "sources": [spec]}))
    price_only = {"page": 3, "caption": "Mısır üretici fiyatı", "rows": [["", "2025", "2026"], ["Üretici fiyatı (TL/kg)", "9,1", "11,2"]]}

    def opener(u):
        return ALLOW if u.endswith("robots.txt") else (page if u == seed else b"%PDF-1.4")

    def tables(path):
        return [TABLE] if "pamuk" in tables.next.pop(0) else [price_only]
    tables.next = []
    real_extract = cd.extract

    def extract(doc, raw, tables_of=None):
        tables.next.append(cd.low(__import__("urllib.parse").parse.unquote(doc["url"])))
        return real_extract(doc, raw, tables)
    cd.extract, saved = extract, cd.extract
    try:
        rep = cd.run(tmp_path, sources, opener=opener)
    finally:
        cd.extract = saved
    presence = {t["products"][0]: t["cost_table"] for t in rep["table_presence"]}
    assert presence == {"cotton": "var", "maize": "maliyet tablosu yok"}
    assert rep["sources"][0]["errors"] == []  # maliyet tablosu yok hata değildir
    assert "maliyet tablosu yok" in cd.render(rep)[0]
    assert json.loads((tmp_path / "cost-discovery.json").read_text())["table_presence"]


def test_price_and_index_not_counted_as_cost():
    v = {"source": "https://a.gov.tr/x", "source_id": "tepge", "region": "Türkiye", "item": "price", "period": "2026", "value": "11",
         "unit": "TL/kg", "label": "Üretici fiyatı", "products": ["maize"]}
    assert cd.knowledge_line(v, "maize") is None
    assert cd.knowledge_line({**v, "item": cd.INDEX_ITEM, "unit": "endeks"}, "maize") is None
    assert cd.knowledge_line({**v, "item": "total_cost", "unit": "birim yok"}, "maize") is None  # para birimi çıkarılamıyor


def test_index_series_keeps_only_non_monetary_values(tmp_path):
    seed = "https://data.tuik.gov.tr/Kategori/GetKategori?p=Tarim-111"
    spec = {"id": "tuik-tarim-gfe", "institution": "TÜİK", "region": "Türkiye", "series": "index", "seed": seed,
            "hosts": ["data.tuik.gov.tr"], "link_pattern": "Girdi-Fiyat-Endeksi", "formats": ["pdf"], "max_documents": 1,
            "known_documents": ["https://data.tuik.gov.tr/Bulten/Tarim-Urunleri-Girdi-Fiyat-Endeksi-2026.pdf"], "method": "Tarım-GFE"}
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "t", "sources": [spec]}))
    table = {"page": 1, "caption": "Tarım-GFE", "rows": [["", "2025", "2026"], ["Gübre maliyet endeksi (2020=100)", "410,2", "455,9"],
                                                          ["Gübre maliyeti (TL/da)", "900", "1000"]]}
    rep = cd.run(tmp_path, sources, opener=lambda u: ALLOW if u.endswith("robots.txt") else (b"" if u == seed else b"%PDF-1.4"),
                 tables_of=lambda p: [table])
    assert all(v["item"] == cd.INDEX_ITEM and v["unit"] == "endeks" for v in rep["values"])
    assert not [v for v in rep["values"] if "TL" in v["unit"]]


def test_priority_provinces_always_first():
    from datetime import date, timedelta
    spec = {"id": "il", "kind": "provinces", "institution": "İl", "region": "il", "host_template": "{slug}.tarimorman.gov.tr",
            "seed_template": "https://{slug}.tarimorman.gov.tr/", "link_pattern": "x", "formats": ["pdf"], "max_documents": 1,
            "provinces": ["adana", "b", "c", "hatay", "e", "mersin"], "provinces_per_run": 1, "method": "m",
            "priority": ["adana", "mersin", "hatay"]}
    for k in range(0, 12, 3):
        out = cd.expand([spec], date(2026, 12, 1) + timedelta(days=k))
        assert [o["id"] for o in out][:3] == ["il:adana", "il:mersin", "il:hatay"] and len(out) == 4
        assert "priority" not in out[0]


def test_config_has_cukurova_and_new_sources():
    cfg = json.loads((cd.SOURCES).read_text())
    by = {s["id"]: s for s in cfg["sources"]}
    assert by["il-mudurlukleri"]["priority"] == ["adana", "mersin", "hatay"]
    assert {"Adana", "Çukurova", "Tarsus"} <= {w for q in by["dergipark"]["queries"] for w in q.split()}
    assert by["tepge-piyasa-raporlari"]["record_table_presence"] and by["tuik-tarim-gfe"]["series"] == "index"
    assert "resmî değil" in by["adana-ciftciler-birligi"]["method"]


# ---- Maliyet hattı talimatı (Zeynep, 9 Aralık 2026): Adım 1, 2, 4 ----
def _slow_tables(path):
    """Modül düzeyinde (spawn ile ayrı sürece gidebilsin). 'yavas' içeren belge uyur."""
    import time
    with open(path, "rb") as f:
        if b"yavas" in f.read():
            time.sleep(10)
    return [TABLE]


def _two_doc_sources(tmp_path):
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC]}))
    return sources


def test_t1_discovery_capped_and_total_budget_measured_from_start(tmp_path):
    """Keşif en çok discovery_budget sürer; kalan kaynak sonraki çalışmaya kalır. Toplam bütçe işin başından ölçülür
    (iş akışının 45 dk sınırı aşılmasın): keşif 500 sn sürse de çıkarım toplam 2100 sn içinde devam eder."""
    now = [0.0]
    second = dict(SPEC, id="ikinci")
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [SPEC, second]}))

    def opener(url):
        if url == SEED:
            now[0] += 500  # ilk kaynağın keşfi 500 sn
        return ALLOW if url.endswith("robots.txt") else (HTML if url == SEED else b"%PDF-1.4")
    rep = cd.run(tmp_path, sources, opener=opener, tables_of=lambda p: [TABLE], budget=2100, discovery_budget=400,
                 clock=lambda: now[0])
    src = {s["source_id"]: s for s in rep["sources"]}
    assert rep["totals"]["discovery_s"] == 500
    assert "keşif süresi doldu" in src["ikinci"]["access"]["skipped"]
    assert src["tepge"]["extraction"]["read"] == 2  # 500 < 2100: çıkarım sürdü


def test_t2_slow_document_killed_next_one_processed(tmp_path):
    def opener(url):
        if url.endswith("robots.txt"):
            return ALLOW
        if url == SEED:
            return HTML
        return b"%PDF-1.4 yavas" if "Pamuk" in url else b"%PDF-1.4 hizli"
    rep = cd.run(tmp_path, _two_doc_sources(tmp_path), opener=opener, tables_of=_slow_tables, doc_limit=1)
    s = rep["sources"][0]
    assert any("belge süre sınırı aşıldı" in e for e in s["errors"])
    assert s["extraction"]["read"] == 1 and s["extraction"]["values"] > 0  # ikinci belge işlendi
    assert {t.get("status") for t in s["document_times"]} >= {"belge süre sınırı aşıldı"}


def test_t6_no_cost_word_or_no_text_layer_skips_docling(tmp_path, monkeypatch):
    calls = []
    pages = {"Pamuk": ["İl müdürlüğü bina, araç ve başvuru sayıları"], "Bugday": ["", ""]}

    def fake_text(raw):
        return pages["Pamuk" if b"Pamuk" in raw else "Bugday"]
    monkeypatch.setattr(cd, "pdf_pages_text", fake_text)

    def opener(url):
        if url.endswith("robots.txt"):
            return ALLOW
        return HTML if url == SEED else b"%PDF-1.4 " + (b"Pamuk" if "Pamuk" in url else b"Bugday")
    rep = cd.run(tmp_path, _two_doc_sources(tmp_path), opener=opener, tables_of=lambda p: calls.append(p) or [TABLE])
    s = rep["sources"][0]
    assert calls == [] and s["errors"] == []  # Docling hiç çağrılmadı; ön eleme hata değil
    assert sorted(x["result"] for x in s["prefiltered"]) == ["maliyet sözcüğü yok",
                                                           "metin katmanı yok (taranmış olabilir; OCR açılmaz)"]
    assert rep["totals"]["prefiltered"] == 2


def test_cost_pages_and_neighbours_go_to_docling(monkeypatch):
    seen = {}
    monkeypatch.setattr(cd, "pdf_pages_text", lambda raw: ["kapak", "içindekiler", "Üretim MALİYETİ (TL/da)", "ek", "son"])
    import app.pdf_tables as pt
    monkeypatch.setattr(pt, "docling_tables", lambda path, page_range=None: seen.setdefault("range", page_range) and [TABLE])
    cd.extract({"url": "https://x.gov.tr/Pamuk.pdf", "format": "pdf", "text": ""}, b"%PDF-1.4", None)
    assert seen["range"] == (2, 4)  # 3. sayfa ve komşuları (1 tabanlı)


def test_t5_turkey_first_in_processing_and_issue_table(tmp_path):
    usda = {"id": "usda-ers", "institution": "USDA ERS", "region": "ABD", "seed": "https://www.ers.usda.gov/x",
            "hosts": ["www.ers.usda.gov"], "link_pattern": "\\.csv$", "formats": ["csv"], "max_documents": 1,
            "known_documents": ["https://www.ers.usda.gov/data/wheat.csv"]}
    sources = tmp_path / "s.json"
    sources.write_text(json.dumps({"note": "", "sources": [usda, SPEC]}))
    fetched = []

    def opener(url):
        if url.endswith("robots.txt"):
            return ALLOW
        if url == SEED:
            return HTML
        if url == usda["seed"]:
            return b"<html></html>"
        fetched.append(url)
        return ERS if url.endswith(".csv") else b"%PDF-1.4"
    rep = cd.run(tmp_path, sources, opener=opener, tables_of=lambda p: [TABLE], today=__import__("datetime").date(2026, 12, 9))
    assert not fetched[0].endswith(".csv")  # Türkiye PDF'i ABD CSV'sinden önce (ağır olsa da)
    body = cd.render(rep)[0].splitlines()
    head = next(i for i, ln in enumerate(body) if ln.startswith("| Ürün | Kalem"))
    rows = [ln for ln in body[head + 2:] if ln.startswith("| ")]
    assert rows and "Türkiye" in rows[0]  # issue değer tablosunun ilk satırı Türkiye
    # ERS 2024 değerleri 2026'da tarihsel: tabloda yok, yalnız sayısı yazılır
    assert not any("dollars" in ln for ln in rows)
    assert any(ln.startswith("Yurt dışı tarihsel değer: ") for ln in body)


def test_worker_warmup_reports_problem_without_docling():
    """Isınma Docling'i ayrı süreçte yükler; burada Docling yoksa hata metni döner, süreç düşmez."""
    w = cd.DocWorker()
    try:
        problem = w.warm(60)
    finally:
        w.close()
    try:
        import docling  # noqa: F401
        assert problem is None
    except ImportError:
        assert problem and "docling" in problem.lower()

# ---- Maliyet hattı talimatı (Zeynep, 9 Aralık 2026): Adım 5, 8, 9, 10, 11 ----
class _Resp:
    def __init__(self, url, body=b"ok"):
        self.url, self.body = url, body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self, n=-1):
        return self.body


@pytest.mark.parametrize("final,ok", [("https://veriportali.tuik.gov.tr/x", True), ("https://evil.example/x", False)])
def test_t9_tuik_alias_redirect_allowed_other_hosts_rejected(monkeypatch, final, ok):
    import app.tls as tls
    monkeypatch.setattr(tls, "urlopen", lambda req, timeout=60: _Resp(final))
    if ok:
        assert cd.get("https://data.tuik.gov.tr/Bulten", ["data.tuik.gov.tr"]) == b"ok"
    else:
        with pytest.raises(ValueError, match="yönlendirme"):
            cd.get("https://data.tuik.gov.tr/Bulten", ["data.tuik.gov.tr"])


def test_t10_usk_region_rows_become_separate_values():
    """USK aylık PDF'inin sonundaki 'BÖLGELER / MALİYET(TL/LT)' tablosu: her bölge ayrı kayıt."""
    t = {"page": 1, "index": 3, "caption": "", "rows": [
        ["BÖLGELER", "MALİYET(TL/LT)"], ["MARMARA BÖLGESİ", "20,04"], ["EGE BÖLGESİ", "20,04"],
        ["İÇ ANADOLU BÖLGESİ", "20,04"], ["AKDENİZ BÖLGESİ", "20,04"], ["TÜRKİYE ORTALAMASI", "20,04"]]}
    doc = {"url": "https://ulusalsutkonseyi.org.tr/wp-content/uploads/OCAK-2026-MALIYET.pdf", "text": "çiğ süt", "format": "pdf"}
    vals = cd.from_tables([t], doc)
    assert len(vals) == 5 and {v["unit"].lower().replace(" ", "") for v in vals} == {"tl/lt"}
    assert {v["region"] for v in vals} == {"Marmara", "Ege", "İç Anadolu", "Akdeniz", "Türkiye Ortalaması"}
    assert all(v["period"].startswith("2026-01") and v["item"] == "total_cost" for v in vals)


def test_retired_document_not_retried_and_fragments_deduplicated(tmp_path):
    spec = dict(SPEC, known_documents=["https://arastirma.tarimorman.gov.tr/tepge/Belgeler/Eski.pdf"],
                retired_documents=[{"url": "https://arastirma.tarimorman.gov.tr/tepge/Belgeler/Eski.pdf", "status": "404",
                                    "checked": "2026-12-08", "note": "kaldırıldı"}])
    html = HTML.replace(b"Bugday Durum Tahmin 2025.pdf", b"Bugday Durum Tahmin 2025.pdf#language")
    opener = lambda u: ALLOW if u.endswith("robots.txt") else (html if u == SEED else b"%PDF-1.4")
    docs = cd.documents_for(dict(spec), opener)
    urls = [d["url"] for d in docs]
    assert not any(u.endswith("Eski.pdf") for u in urls) and not any("#" in u for u in urls)


def test_province_pattern_rejects_activity_reports():
    spec = next(s for s in json.load(open(cd.SOURCES, encoding="utf-8"))["sources"] if s["id"] == "il-mudurlukleri")
    import re
    pat = re.compile(spec["link_pattern"], re.I)
    assert not pat.search("/Belgeler/2025 Faaliyet Raporu.pdf")
    assert pat.search("/Belgeler/2024 Ürün Maliyet Çizelgesi.xlsx") and pat.search("/Belgeler/MALİYET 2025.pdf")


def test_feed_rows_get_feed_type_and_only_explicit_products():
    t = {"page": 4, "index": 1, "caption": "Yem fiyatları", "rows": [
        ["Kalem", "2025"], ["Etlik piliç yemi (TL/kg)", "17,5"], ["Besi yemi (TL/kg)", "12,1"]]}
    vals = cd.extract({"url": "https://arastirma.tarimorman.gov.tr/tepge/Belgeler/Yem-Fiyatlari.pdf", "format": "pdf", "text": ""},
                      b"%PDF-1.4", lambda p: [t])
    by = {v["feed_type"]: v for v in vals if v.get("feed_type")}
    assert by["etlik piliç yemi"]["products"] == ["poultry"]
    assert by["besi yemi"]["products"] == ["belirlenmedi"]  # emin olunamayan eşleme yapılmaz


# ---------------------------------------------------------------- ayrıştırıcı düzeltmeleri (docs/COST_DOC_VERIFICATION.md'deki metinlerle)
def _text(sentence):
    return ("<html><body><p>" + sentence + "</p></body></html>").encode()


def test_tzob_misir_6_bin_140_lira_is_6140_total_cost():
    """TZOB mısır sayfası: eskiden 140 TL/ton ve 'fiyat' okunuyordu; doğrusu 6.140 TL/ton maliyet."""
    v = cd.from_text(_text("Girdi fiyatlarındaki artışlarla mısır maliyeti son bir yılda yüzde 43 oranında artarak ton başına "
                           "6 bin 140 lira olarak gerçekleşti."), {})
    assert [(x["item"], x["value"], x["unit"]) for x in v] == [("total_cost", "6140", "TL/ton")]


def test_x_bin_y_forms_and_kurus():
    def vals(s):
        return [float(x["value"]) for x in cd.from_text(_text(s), {})]
    assert vals("Mısır maliyeti ton başına 15 bin lira oldu.") == [15000.0]
    assert vals("Buğday maliyeti ton başına 12 bin 450 TL oldu.") == [12450.0]
    assert vals("Arpa maliyeti ton başına 9 bin 5 lira oldu.") == [9005.0]
    assert vals("Pamuk maliyeti ton başına 2 milyon 500 bin lira oldu.") == [2500000.0]
    assert vals("2024 yılı 1 kilogram buğday üretim maliyeti 10 lira 87 kuruş olarak hesaplandı.") == [10.87]
    assert vals("Buğday maliyeti kilogram başına 7.093,08 TL oldu.") == [7093.08]


def test_profit_share_4_28_is_not_total_cost():
    """Adana Çiftçiler Birliği cümlesi: 4,28 TL kâr payıdır (net_return), toplam maliyet değil; 16,50 TL fiyattır."""
    v = cd.from_text(_text("Söz konusu maliyet hesabına çiftçinin yüzde 35 kârına denk gelen 4,28 TL de eklendiğinde buğday fiyatı "
                           "kilogram başına 16,50 TL olarak açıklandı."), {})
    got = {x["value"]: x["item"] for x in v}
    assert got == {"4.28": "net_return", "16.5": "price"}
    assert not any(x["item"] == "total_cost" for x in v)


def test_usk_expense_rows_get_their_own_units_not_header_units():
    """USK OCAK-2026 PDF'i: gider/gelir tablosu rasyon sütunlarıyla aynı tabloda gelince 'TL/kg' ve 'feed' yazılıyordu.
    Belgede bu satırlar yalnız 'TL' (günlük hesap); MALİYET satırı litre başınadır (TL/lt)."""
    doc = {"url": "https://ulusalsutkonseyi.org.tr/wp-content/uploads/OCAK-2026-MALIYET.pdf", "text": "", "format": "pdf"}
    t = {"page": 1, "index": 0, "caption": "MARMARA BÖLGESİ 1 LİTRE ÇİĞ SÜT MALİYETİ", "rows": [
        ["YEMİN ADI", "YEM MİKTARI (kg/gün)", "BİRİM FİYAT (TL/kg)", "YEM MALİYETİ (TL/gün)"],
        ["KARMA YEM", "8", "16,34", "130,72"], ["MISIR SİLAJI", "20", "4,48", "89,60"], ["YONCA", "4", "14,12", "56,48"],
        ["SAMAN", "2", "6,38", "12,76"], ["TOPLAM", "", "", "298,25"],
        ["GİDERLER", "%", "TL", ""],
        ["1- YEM (KABA-KESİF) GİDERİ +%3 FİRE", "63,35", "298,25", ""], ["2- DİĞER GİDERLER", "36,65", "172,55", ""],
        ["TOPLAM", "100", "470,79", ""], ["BUZAĞI GELİRİ(BUZAĞI FİYATI/450)*0,9", "", "70", ""],
        ["GÜBRE GELİRİ(14 TON*FİYAT/365)", "", "0,00", ""], ["GELİR TOPLAM", "", "70,00", ""],
        ["FARK", "", "400,79", ""], ["MALİYET", "", "20,04", ""]]}
    vals = cd.from_tables([t], doc)
    by = {(v["item"], v["value"]): v["unit"] for v in vals}
    assert by[("feed", "16.34")] == "TL/kg" and by[("feed", "4.48")] == "TL/kg"  # rasyon birim fiyatları aynen
    assert by[("total_cost", "20.04")] == "TL/lt"
    for money in ("298.25", "172.55", "470.79", "70", "70.00", "400.79"):
        got = [v for v in vals if v["value"] in (money, money.rstrip("0").rstrip("."))]
        assert got and all(v["unit"] == "TL/gün" and v["item"] == "daily_account" for v in got), money
    assert not any(v["unit"] == "TL/kg" and v["value"] in ("298.25", "172.55", "470.79", "70", "400.79", "20.04") for v in vals)
    assert "daily_account" in cd.NOT_COST  # günlük hesap satırları maliyet özetine girmez
    assert not any(v["item"] == "total_cost" and v["unit"] != "TL/lt" for v in vals)


# ---------------------------------------------------------------- devam ve önbellek
def _pages_monkey(monkeypatch, n=25):
    monkeypatch.setattr(cd, "pdf_pages_text", lambda raw: ["Birim maliyet (TL/kg) tablosu"] * n)


def _opener(body=lambda url: b"%PDF-1.4 " + url.encode()):
    return lambda url: ALLOW if url.endswith("robots.txt") else (HTML if url == SEED else body(url))


def _fake_tables(calls, fail_on=None):
    fired = []

    def tables_of(path, page_range):
        calls.append(tuple(page_range))
        if fail_on and tuple(page_range) == fail_on and not fired:  # yalnız bir belgede, bir kez
            fired.append(1)
            raise cd.DocTimeout("belge süre sınırı aşıldı (300 sn)")
        return [dict(TABLE, page=page_range[0])]
    return tables_of


def _progress(rep):
    return {r["url"]: r for r in rep["document_progress"]}


def test_timeout_keeps_finished_chunks_and_resumes_on_next_page(tmp_path, monkeypatch):
    _pages_monkey(monkeypatch)
    srcs = _two_doc_sources(tmp_path)
    calls = []
    first = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables(calls, fail_on=(11, 20)), progress={})
    prog = _progress(first)
    part = [r for r in prog.values() if r["status"] == "yarım"]
    assert len(part) == 1 and part[0]["pages_done"] == 10 and part[0]["sha256"] and part[0]["page_range"] == [1, 25]
    assert any(v["source"] == part[0]["url"] for v in first["values"])  # biten parçanın değerleri kaybolmadı
    # ikinci çalışma: yarım belge önce gelir ve 11. sayfadan devam eder; 1-10 yeniden okunmaz
    calls2 = []
    second = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables(calls2), progress=prog)
    assert calls2[0] == (11, 20) and (1, 10) not in calls2[:3] and second["totals"]["resumed"] == 1
    assert _progress(second)[part[0]["url"]]["status"] == "tamamlandı" and _progress(second)[part[0]["url"]]["pages_done"] == 25
    assert second["totals"]["unfinished"] == 0
    # devam edilen belge baştan sona okunmuş sayılmaz (eski satırları sürümlemez); ilk çalışmada biten belge sayılır
    assert not _progress(second)[part[0]["url"]].get("full_read")
    assert [r.get("full_read") for r in prog.values() if r["status"] == "tamamlandı"] == [True]
    # üçüncü çalışma: hepsi tamamlandı ve değişmedi: hiç okunmaz
    calls3 = []
    prog3 = {**prog, **_progress(second)}
    third = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables(calls3), progress=prog3)
    assert calls3 == [] and third["totals"]["skipped_unchanged"] == 2 and third["values"] == []
    assert all("yeniden okunmadı" in t["status"] for t in third["sources"][0]["document_times"])


def test_changed_document_is_read_again_from_start(tmp_path, monkeypatch):
    _pages_monkey(monkeypatch)
    srcs = _two_doc_sources(tmp_path)
    first = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables([]), progress={})
    assert {r["status"] for r in first["document_progress"]} == {"tamamlandı"}
    calls = []
    cd.run(tmp_path, srcs, opener=_opener(lambda u: b"%PDF-1.4 DEGISTI " + u.encode()), tables_of=_fake_tables(calls),
           progress=_progress(first))
    assert calls.count((1, 10)) == 2 and len(calls) == 6  # iki belge de baştan (sha256 değişti)


def test_budget_skipped_documents_go_first_next_run(tmp_path, monkeypatch):
    _pages_monkey(monkeypatch)
    srcs = _two_doc_sources(tmp_path)
    skipped = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables([]), progress={}, budget=-1)
    prog = _progress(skipped)
    assert {r["status"] for r in prog.values()} == {"atlandı"} and skipped["totals"]["unfinished"] == 2
    # normalde Pamuk önce gelir; yalnızca Buğday atlanmış olsun: sıradaki çalışmada Buğday önce okunur
    bugday = next(u for u in prog if "Bugday" in u)
    only = {bugday: dict(prog[bugday])}
    seen = []

    def tables_of(path, page_range):
        seen.append(open(path, "rb").read().decode("latin-1"))
        return [dict(TABLE, page=page_range[0])]
    cd.run(tmp_path, srcs, opener=_opener(), tables_of=tables_of, progress=only)
    docs = list(dict.fromkeys("Bugday" if "Bugday" in x else "Pamuk" for x in seen))  # okunma sırası (parçalar tekilleştirilir)
    assert docs == ["Bugday", "Pamuk"]  # atlanan belge ilk okunan


def test_robots_block_is_recorded_not_retried_first(tmp_path):
    srcs = _two_doc_sources(tmp_path)
    opener = lambda u: b"User-agent: *\nDisallow: /tepge/Belgeler/\n" if u.endswith("robots.txt") else HTML  # noqa: E731
    rep = cd.run(tmp_path, srcs, opener=opener, tables_of=lambda p: [TABLE], progress={})
    assert {r["status"] for r in rep["document_progress"]} == {"engelli"}
    assert rep["totals"]["unfinished"] == 0  # engelli belge "önce işlenecek" sayılmaz; baypas edilmez


def test_progress_persists_in_archive_and_loads_back(tmp_path, monkeypatch):
    _pages_monkey(monkeypatch)
    srcs = _two_doc_sources(tmp_path)
    rep = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables([], fail_on=(11, 20)), progress={})
    db = tmp_path / "research.duckdb"
    out = cd.persist(rep, str(db))
    assert out["progress_docs"] == 2
    cd.persist(rep, str(db))  # tekrar yazmak çoğaltmaz
    loaded = cd.load_progress(str(db))
    assert set(loaded) == set(_progress(rep)) and {r["status"] for r in loaded.values()} == {"yarım", "tamamlandı"}
    part = next(r for r in loaded.values() if r["status"] == "yarım")
    assert part["pages_done"] == 10 and part["page_range"] == [1, 25] and len(part["sha256"]) == 64
    assert cd.load_progress(str(tmp_path / "yok.duckdb")) == {}
    # arşivden okuyan run() aynı kaydı kullanır
    calls = []
    rep2 = cd.run(tmp_path, srcs, opener=_opener(), tables_of=_fake_tables(calls), archive=str(db))
    assert calls[0] == (11, 20) and rep2["totals"]["resumed"] == 1


# ---------------------------------------------------------------- kaynak kimliği: önbellek kırıcı parametre mükerrer üretmez
def test_canonical_source_drops_only_cache_buster():
    assert cd.canonical_source("https://www.ers.usda.gov/media/4962/corn.csv?v=22759") == "https://www.ers.usda.gov/media/4962/corn.csv"
    assert cd.canonical_source("https://www.ers.usda.gov/x.csv?v=1&year=2025") == "https://www.ers.usda.gov/x.csv?year=2025"
    other = "https://arastirma.tarimorman.gov.tr/x.pdf?v=3"
    assert cd.canonical_source(other) == other  # başka alan adına dokunulmaz


def test_new_cache_buster_does_not_duplicate_and_old_rows_untouched(tmp_path):
    """Geriye dönük işlem yok: eski parametreli satırın kimliği değişmez; aynı bilgi yeni ?v= ile gelince eklenmez, güncellenir."""
    pytest.importorskip("duckdb")
    import duckdb
    archive = tmp_path / "research.duckdb"
    row = {"institution": "USDA ERS", "region": "ABD", "products": ["maize"], "item": "seed", "label": "Seed",
           "period": "2025", "value": "117.49", "unit": "dollars per planted acre", "record": "r"}
    old_src = "https://www.ers.usda.gov/media/4962/corn.csv?v=55745"
    with duckdb.connect(str(archive)) as db:  # eski kod parametreli adresi yazmıştı
        db.execute(cd.DDL)
        db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, "
                   "record, status, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   [old_src, "USDA ERS", "ABD", "maize", "seed", "Seed", "2025", "117.49", "dollars per planted acre", "r",
                    "onaylı", "2026-12-08", "2026-12-08"])
    out = cd.persist({"retrieved": "2026-12-11", "values": [dict(row, source="https://www.ers.usda.gov/media/4962/corn.csv?v=22759")]},
                     archive)
    assert out["new"] == 0 and out["matched"] == 1 and out["total"] == 1
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT source, status, last_seen FROM cost_observations").fetchall() == [
            (old_src, "onaylı", "2026-12-11")]  # kimlik aynı, onay korundu (değer aynı), görülme güncellendi
    # yeni bir değer (yeni yıl) kanonik adresle eklenir
    out = cd.persist({"values": [dict(row, period="2026", source="https://www.ers.usda.gov/media/4962/corn.csv?v=1")]}, archive)
    assert out["new"] == 1
    with duckdb.connect(str(archive), read_only=True) as db:
        assert db.execute("SELECT source FROM cost_observations WHERE period='2026'").fetchone()[0] == \
            "https://www.ers.usda.gov/media/4962/corn.csv"


def test_label_and_unit_case_variants_are_one_record():
    """Yeni bilgide yalnız harf/boşluk farkı olan etiket ve birim (TL/LT, TL/lt) yeni kayıt açmaz; aynı rapor içinde de."""
    pytest.importorskip("duckdb")
    import tempfile
    from pathlib import Path
    archive = Path(tempfile.mkdtemp()) / "research.duckdb"
    base = {"source": "https://dergipark.org.tr/x.pdf", "institution": "DergiPark", "region": "Türkiye", "products": ["wheat"],
            "item": "total_cost", "period": "2025", "value": "1814.58", "record": "r"}
    out = cd.persist({"values": [dict(base, label="Toplam Üretim Masrafları (TL/da)", unit="TL/da"),
                                 dict(base, label="Toplam  üretim masrafları (TL/da)", unit="tl/da")]}, archive)
    assert out["new"] == 1 and out["matched"] == 1 and out["total"] == 1
    assert cd.persist({"values": [dict(base, label="TOPLAM ÜRETİM MASRAFLARI (TL/DA)", unit="TL / DA")]}, archive)["new"] == 0
    # farklı dönem ya da ürün ayrı kayıttır
    assert cd.persist({"values": [dict(base, label="Toplam Üretim Masrafları (TL/da)", unit="TL/da", period="2024")]},
                      archive)["new"] == 1


# ---------------------------------------------------------------- yeniden ayrıştırma: eski satırlar silinmez, sürümlenir
USK = "https://ulusalsutkonseyi.org.tr/wp-content/uploads/OCAK-2026-MALIYET.pdf"


def _val(label, value, unit, item, products=("belirlenmedi",), source=USK):
    return {"source": source, "institution": "Ulusal Süt Konseyi", "region": "Türkiye", "products": list(products),
            "item": item, "label": label, "period": "2026-01", "value": value, "unit": unit, "record": "r"}


def _statuses(archive):
    import duckdb
    with duckdb.connect(str(archive), read_only=True) as db:
        return {(p, lab, u): (st, it) for p, lab, u, st, it in
                db.execute("SELECT product, label, unit, status, item FROM cost_observations").fetchall()}


def test_full_reread_supersedes_stale_rows_without_deleting(tmp_path):
    """Ayrıştırıcı düzeldikten sonra belge baştan sona okununca eski yanlış satırlar silinmez, 'eski ayrıştırma' olur."""
    pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    old = {"retrieved": "2026-12-08T05:00", "values": [
        _val("FARK — BİRİM FİYAT (TL/kg)", "400.79", "TL/kg", "feed"),
        _val("TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "20.04", "TL/LT", "total_cost")]}
    assert cd.persist(old, archive)["new"] == 2
    new = {"retrieved": "2026-12-11T05:00",
           "document_progress": [{"url": USK, "status": cd.DONE, "full_read": True}],
           "values": [_val("FARK", "400.79", "TL/gün", "daily_account", ["dairy"]),
                      _val("TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "20.04", "TL/LT", "total_cost", ["dairy"])]}
    out = cd.persist(new, archive)
    assert out["new"] == 2 and out["superseded"] == 2 and out["total"] == 4  # hiçbir satır silinmedi
    st = _statuses(archive)
    assert st[("belirlenmedi", "FARK — BİRİM FİYAT (TL/kg)", "TL/kg")][0] == cd.SUPERSEDED
    assert st[("dairy", "TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "TL/LT")] == ("aday", "total_cost")
    assert cd.persist(new, archive) == {"new": 0, "matched": 2, "superseded": 0, "total": 4, "progress_docs": 1}  # tekrar: değişiklik yok


def test_partial_or_resumed_read_never_supersedes(tmp_path):
    pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    cd.persist({"values": [_val("A", "1", "TL/kg", "feed"), _val("B", "2", "TL/kg", "feed")]}, archive)
    for progress in ([{"url": USK, "status": cd.PART}], [{"url": USK, "status": cd.DONE}],  # yarım / devam (full_read yok)
                     [{"url": "https://baska.example/x.pdf", "status": cd.DONE, "full_read": True}]):
        out = cd.persist({"document_progress": progress, "values": [_val("A", "1", "TL/kg", "feed")]}, archive)
        assert out["superseded"] == 0
    assert all(s == ("aday", "feed") for s in _statuses(archive).values())


def test_approved_and_rejected_rows_untouched_and_item_change_reopens(tmp_path):
    """Onaylı/reddedilmiş satır sürümlenmez. Aynı anahtarda kalem türü düzelirse (fiyat → maliyet değil) satır yeniden aday olur."""
    import duckdb
    archive = tmp_path / "research.duckdb"
    src = "https://www.bloomberght.com/ciftci-2026-bugday"
    cd.persist({"values": [_val("16,50 TL buğday fiyatı", "16.5", "TL/kg", "total_cost", ["wheat"], src),
                           _val("onaylı satır", "7", "TL/kg", "total_cost", ["wheat"], src),
                           _val("ret satırı", "8", "TL/kg", "total_cost", ["wheat"], src)]}, archive)
    with duckdb.connect(str(archive)) as db:
        db.execute("UPDATE cost_observations SET status='onaylı' WHERE label='onaylı satır'")
        db.execute("UPDATE cost_observations SET status='reddedildi' WHERE label IN ('ret satırı', '16,50 TL buğday fiyatı')")
    out = cd.persist({"document_progress": [{"url": src, "status": cd.DONE, "full_read": True}],
                      "values": [_val("16,50 TL buğday fiyatı", "16.5", "TL/kg", "price", ["wheat"], src)]}, archive)
    st = _statuses(archive)
    assert out["superseded"] == 0
    assert st[("wheat", "16,50 TL buğday fiyatı", "TL/kg")] == ("aday", "price")  # kalem düzeldi: yeniden aday
    assert st[("wheat", "onaylı satır", "TL/kg")][0] == "onaylı" and st[("wheat", "ret satırı", "TL/kg")][0] == "reddedildi"


def test_superseded_rows_excluded_from_counts_and_summary(tmp_path):
    from datetime import date

    import duckdb

    from app import kayit, target_progress as tp
    archive = tmp_path / "research.duckdb"
    cd.persist({"values": [_val("TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "20.04", "TL/LT", "total_cost", ["dairy"]),
                           _val("eski", "9", "TL/kg", "total_cost", ["wheat"])]}, archive)
    with duckdb.connect(str(archive)) as db:
        db.execute("UPDATE cost_observations SET status=? WHERE label='eski'", [cd.SUPERSEDED])
        m = tp.measure(db, date(2026, 12, 10))["metrics"]
        assert m["cost_products"] == 1 and kayit.summarize(db)["tablo_bazında"]["cost_observations"]["satır"] == 1
    assert {r["product"] for r in cd.summary_for(archive, ["dairy", "wheat"])} == {"dairy"}


def test_default_products_used_only_when_document_names_none():
    t = {"page": 1, "index": 3, "caption": "", "rows": [["BÖLGELER", "MALİYET(TL/LT)"], ["TÜRKİYE ORTALAMASI", "20,04"]]}
    doc = {"url": USK, "text": "", "format": "pdf", "default_products": ["dairy"]}
    vals = cd.extract(doc, b"%PDF-1.4", lambda p: [t])
    assert vals and all(v["products"] == ["dairy"] for v in vals)
    doc = {"url": "https://x.example/bugday-maliyet.pdf", "text": "buğday", "format": "pdf", "default_products": ["dairy"]}
    assert all(v["products"] == ["wheat"] for v in cd.extract(doc, b"%PDF-1.4", lambda p: [t]))
    usk = next(s for s in json.load(open(cd.SOURCES, encoding="utf-8"))["sources"] if s["id"] == "usk")
    assert usk["default_products"] == ["dairy"]


def test_case_variant_match_is_not_superseded_on_full_reread(tmp_path):
    """Harf farkıyla eşleşen satır bu çalışmada üretilmiş sayılır: eski ayrıştırma olarak işaretlenmez, yeni satır açılmaz."""
    pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    first = {"retrieved": "2026-12-08T05:00",
             "values": [_val("TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "20.04", "TL/LT", "total_cost", ["dairy"])]}
    assert cd.persist(first, archive)["new"] == 1
    again = {"retrieved": "2026-12-11T05:00",
             "document_progress": [{"url": USK, "status": cd.DONE, "full_read": True}],
             "values": [_val("Türkiye Ortalaması — Maliyet(TL/lt)", "20.04", "TL/lt", "total_cost", ["dairy"])]}
    out = cd.persist(again, archive)
    assert out == {"new": 0, "matched": 1, "superseded": 0, "total": 1, "progress_docs": 1}
    assert _statuses(archive)[("dairy", "TÜRKİYE ORTALAMASI — MALİYET(TL/LT)", "TL/LT")] == ("aday", "total_cost")


def test_number_bosluklu_sayi_yalniz_kati_binlik():
    from app.pdf_tables import number
    assert number("1 234") == "1234" and number("12 345,6") == "12345.6" and number("1\xa0234") == "1234"
    assert number("1 2 3 4 5") is None and number("812 356 12") is None and number("14.7 22.7") is None
