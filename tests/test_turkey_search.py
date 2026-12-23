import json
import subprocess
import sys
from pathlib import Path

import pytest

from app import turkey_search as ts

GAP = {"id": "g1", "type": "practice_absent", "status": "open", "subjects": ["tomato"], "topic": "technology",
       "title": "Robot domates hasadı", "development_title": "Japanese farms start robotic tomato harvesting",
       "cukurova_priority": True, "evidence_domains": 2}
PAYLOAD = {"results": [
    {"url": "https://example.com/a", "title": "Global robots", "content": "x", "engines": ["bing"]},
    {"url": "https://www.tarimorman.gov.tr/haber/domates-robot", "title": "Domates hasadında robot", "content": "y", "engines": ["google"]},
    {"url": "https://www.tarimorman.gov.tr/haber/ikinci", "title": "aynı alan adı", "content": "z"},
    {"url": "javascript:alert(1)", "title": "geçersiz"},
]}


def test_only_local_searxng():
    with pytest.raises(ValueError):
        ts.endpoint("https://searx.example.org")
    with pytest.raises(ValueError):
        ts.endpoint("http://10.0.0.5:8888")
    assert ts.endpoint("http://127.0.0.1:8888") == "http://127.0.0.1:8888/search"


def test_candidates_turkish_first_one_per_domain():
    rows = ts.candidates(PAYLOAD)
    assert [r["domain"] for r in rows] == ["tarimorman.gov.tr", "example.com"]
    assert rows[0]["turkish_domain"] and not rows[1]["turkish_domain"]


def test_run_writes_candidates_with_turkish_query(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP, dict(GAP, id="closed", status="closed"),
                                                                    dict(GAP, id="ind", type="indicator_behind")]}))
    seen = []

    def fetcher(url):
        seen.append(url)
        return PAYLOAD
    report = ts.run(tmp_path, fetcher=fetcher)
    assert report["status"] == "ok" and report["searched"] == 1 and report["candidates"] == 2
    assert "language=tr" in seen[0] and "domates" in report["items"][0]["query"] and "Türkiye" in report["items"][0]["query"]
    assert report["publish_enabled"] is False and "kanıtı değildir" in report["note"]


def test_unavailable_is_not_reported_as_no_counterpart(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def down(url):
        raise OSError("Connection refused")
    report = ts.run(tmp_path, fetcher=down)
    assert report["status"] == "unavailable" and "Connection refused" in report["error"] and report["searched"] == 0


def test_summary_runs_as_plain_script(tmp_path):
    """Sunucu durum adımı modülü doğrudan betik olarak çalıştırır (app paketi yolda değil)."""
    f = tmp_path / "turkey-search.json"
    f.write_text(json.dumps({"status": "ok", "searched": 1, "with_candidates": 1, "candidates": 1,
                             "items": [{"query": "domates tarım teknolojisi Türkiye", "results": [{"domain": "tarimorman.gov.tr"}]}]}))
    script = Path(ts.__file__)
    out = subprocess.run([sys.executable, str(script), "--summary", str(f)], capture_output=True, text=True, cwd=tmp_path, check=True)
    assert "tarimorman.gov.tr" in out.stdout and '"status": "ok"' in out.stdout


def test_query_specific_to_development():
    assert ts.query_for(GAP) == "domates robotik hasat Türkiye"
    tela = dict(GAP, subjects=["maize"], development_title="Farmers Testify to TELA Maize's Yield Advantage")
    assert ts.query_for(tela) == "mısır TELA Türkiye"
    generic = dict(GAP, development_title="Strong El Niño may boost prices")
    assert ts.query_for(generic) == "domates tarım teknolojisi Türkiye"  # özgü terim yoksa eski ifade


def test_recently_searched_gaps_skipped(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import datetime, timezone
    # Tablo biçimi app/server_sync.py ile aynı (turkey_candidates).
    CAND_DDL = ("CREATE TABLE IF NOT EXISTS turkey_candidates (gap_id VARCHAR, url VARCHAR, domain VARCHAR, title VARCHAR, "
                "query VARCHAR, turkish_domain BOOLEAN, first_seen VARCHAR, last_seen VARCHAR, PRIMARY KEY (gap_id, url))")
    archive = tmp_path / "research.duckdb"
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    con = duckdb.connect(str(archive))
    con.execute(CAND_DDL)
    con.execute("INSERT INTO turkey_candidates VALUES ('g1','https://a.tr/x','a.tr','t','q',true,?,?)", [now, now])
    con.close()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP, dict(GAP, id="g2")]}))
    seen = []
    report = ts.run(tmp_path, fetcher=lambda url: seen.append(url) or PAYLOAD, archive=archive)
    assert report["reused"] == 1 and report["searched"] == 1 and report["items"][0]["gap_id"] == "g2"


def test_engines_measured_independently_and_fallback_skips_unresponsive():
    """V3 §4: her arama motorunun bağımsız başarı ölçümü ve sonuçsuz sorguda otomatik alternatif motor."""
    istekler = []

    def fetcher(url):
        istekler.append(url)
        if len(istekler) == 1:  # ilk istek: google cse cevap vermedi, bing zaman aşımı, sonuç yok
            return {"results": [], "unresponsive_engines": [["google cse", "CAPTCHA"], ["bing", "timeout"], ["<kötü>", "x"]]}
        return {"results": [{"url": "https://dergipark.org.tr/a", "title": "Domates tarım", "content": "hasat",
                             "engines": ["bing", "google cse"]},
                            {"url": "https://tarimorman.gov.tr/b", "title": "Domates hasadı", "content": "tarım",
                             "engines": ["bing"]}]}
    stats = {}
    payload, path = ts.search_measured("domates robot hasat Türkiye", stats, fetcher=fetcher, base="http://127.0.0.1:8888")
    # İki izinli motor da cevapsızsa yedek motor kalmaz; ikinci istek boşa gitmez.
    assert len(istekler) == 1 and path == "ilk (yedek motor kalmadı)" and not payload["results"]
    assert "engines=" in istekler[0]
    ilk = istekler[0].split("engines=")[1]
    assert "bing" in ilk and "google" in ilk
    assert "brave" not in ilk and "duckduckgo" not in ilk and "qwant" not in ilk
    assert set(stats) == {"google cse", "bing"}  # geçersiz motor adı alınmaz
    assert stats["google cse"]["cevapsiz"] == 1 and stats["google cse"]["nedenler"] == {"CAPTCHA": 1}
    ozet = ts.engine_summary(stats, 1)
    assert ozet["bing"]["basari_orani"] == 0.0 and ozet["google cse"]["basari_orani"] == 0.0

    # Yalnız bing düşerse yedek google cse olur; engelli motor yine istenmez.
    istekler.clear()

    def fetcher_kismi(url):
        istekler.append(url)
        if len(istekler) == 1:
            return {"results": [], "unresponsive_engines": [["bing", "timeout"]]}
        return {"results": [{"url": "https://www.tarimorman.gov.tr/b", "title": "Domates hasadı", "content": "tarım",
                             "engines": ["google cse"]}]}
    stats = {}
    payload, path = ts.search_measured("domates robot hasat Türkiye", stats, fetcher=fetcher_kismi,
                                       base="http://127.0.0.1:8888")
    assert len(istekler) == 2 and path.startswith("yedek") and payload["results"]
    yedek = istekler[1].split("engines=")[1]
    assert "bing" not in yedek and "google" in yedek
    assert "duckduckgo" not in yedek and "brave" not in yedek and "qwant" not in yedek
    assert stats["google cse"] == {"sonuc": 1, "sorgu_yaniti": 1, "cevapsiz": 0, "nedenler": {}}
    assert ts.engine_summary(stats, 1)["google cse"]["basari_orani"] == 1.0


def test_no_fallback_when_first_search_has_results():
    istekler = []

    def fetcher(url):
        istekler.append(url)
        return PAYLOAD
    stats = {}
    _, path = ts.search_measured("q", stats, fetcher=fetcher, base="http://127.0.0.1:8888")
    assert path == "ilk" and len(istekler) == 1 and stats["google"]["sorgu_yaniti"] == 1
    assert "engines=" in istekler[0]
    assert "brave" not in istekler[0] and "duckduckgo" not in istekler[0] and "qwant" not in istekler[0]


def test_run_report_carries_engine_stats(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    rep = ts.run(tmp_path, fetcher=lambda url: PAYLOAD, base="http://127.0.0.1:8888", langs=[])
    assert rep["engines"]["bing"]["sorgu"] == 1 and rep["engines"]["bing"]["sorgu_yaniti"] == 1
    assert rep["fallback_used"] == 0 and rep["items"][0]["path"] == "ilk"


def test_world_query_uses_agrovoc_label_and_english_terms_only():
    """Çok dilli sorgu: ürün adı o dilde AGROVOC'tan, teknik terim başlıktaki İngilizce terim; çeviri uydurulmaz."""
    labels = {("tomato", "es"): "tomate", ("tomato", "en"): "tomato"}
    assert ts.world_query(GAP, "es", labels) == "tomate robotic harvesting"
    assert ts.world_query(GAP, "en", labels) == "tomato robotic harvesting"
    assert ts.world_query(GAP, "de", labels) is None  # AGROVOC adı yoksa aranmaz
    sade = dict(GAP, development_title="Farm news of the week")
    assert ts.world_query(sade, "en", labels) is None  # sözlük eşleşmesi yoksa rastgele kelime alınmaz
    assert ts.world_query(sade, "es", labels) is None  # İngilizce dışında terim yoksa aranmaz
    assert ts.world_query(dict(GAP, development_title="GROWING TOGETHER: POTATOES"), "es", labels) is None  # büyük harf kısaltma değil
    gercek = ts._labels()
    assert gercek[("wheat", "de")] == "weizen" and ("wheat", "it") not in gercek  # parantezli ad alınmaz


def test_langs_rotate_and_always_include_english():
    from datetime import datetime, timedelta, timezone
    t0 = datetime(2026, 12, 11, 0, 0, tzinfo=timezone.utc)
    seen = {ts.langs_for(t0 + timedelta(hours=4 * i))[1] for i in range(5)}
    assert seen == set(ts.WORLD_LANGS) and all(ts.langs_for(t0 + timedelta(hours=h))[0] == "en" for h in range(24))


def test_world_results_exclude_turkish_domains_and_are_separate(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    istekler = []

    def fetcher(url):
        istekler.append(url)
        if "language=tr" in url:
            return PAYLOAD
        return {"results": [{"url": "https://www.hortoinfo.es/robot", "title": "robot tomate", "engines": ["brave"]},
                            {"url": "https://tarimorman.gov.tr/x", "title": "tr", "engines": ["brave"]},
                            {"url": "https://example.com/y", "title": "tomato greenhouse harvest", "engines": ["brave"]}]}
    rep = ts.run(tmp_path, fetcher=fetcher, base="http://127.0.0.1:8888", langs=["en", "es"])
    assert [w["lang"] for w in rep["world"]] == ["en", "es"]
    es = rep["world"][1]
    assert [r["domain"] for r in es["results"]] == ["hortoinfo.es", "example.com"]
    assert es["results"][0]["country_tld"] == "es" and es["results"][1]["country_tld"] is None
    assert [r["domain"] for r in rep["items"][0]["results"]] == ["tarimorman.gov.tr", "example.com"]  # Türkiye araması aynı
    assert rep["engines"]["brave"]["sorgu"] == 3 and "language=es" in istekler[-1]


def test_world_search_failure_keeps_turkish_results(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def fetcher(url):
        if "language=tr" in url:
            return PAYLOAD
        raise OSError("bağlantı koptu")
    rep = ts.run(tmp_path, fetcher=fetcher, base="http://127.0.0.1:8888", langs=["en"])
    assert rep["status"] == "ok" and rep["items"][0]["results"] and rep["world"] == []
    assert rep["world_error"].startswith("OSError")

def test_blocklist_rejects_off_topic_domains_and_subdomains():
    """Kara liste: hastane, market, yemek tarifi, harita, viki, video ve sosyal medya elenir."""
    blocked_urls = [
        "https://www.medicalpark.com.tr/domates-faydalari",
        "https://randevu.medicalpark.com.tr/randevu",
        "https://yemek.com/tarif/domates-corbasi",
        "https://www.migros.com.tr/domates-c-420",
        "https://tr.wikipedia.org/wiki/Domates",
        "https://www.youtube.com/watch?v=abc123",
        "https://m.youtube.com/watch?v=xyz",
        "https://www.instagram.com/tarim/",
        "https://maps.google.com/?q=tarsus",
        "https://yandex.com.tr/maps/103833/tarsus/",
    ]
    payload = {
        "results": [
            {"url": u, "title": "Domates tarım hasat sulama", "content": "tarım teknolojisi", "engines": ["bing"]}
            for u in blocked_urls
        ]
    }
    assert ts.candidates(payload) == []
    for u in blocked_urls:
        assert ts.is_blocked(u), u


def test_agricultural_institutions_accepted():
    """Tarım kurumları ve ilgili üniversite ziraat fakülteleri geçer."""
    good_results = [
        {"url": "https://www.tarimorman.gov.tr/Haber/1", "title": "Bitkisel üretim", "content": "", "engines": ["bing"]},
        {"url": "https://www.tigem.gov.tr/Sayfalar/Tohumluk", "title": "Tohumluk üretimi", "content": "", "engines": ["bing"]},
        {"url": "https://www.dsi.gov.tr/Sayfa/Sulama", "title": "Sulama projeleri", "content": "", "engines": ["bing"]},
        {"url": "https://data.tuik.gov.tr/Bulten/1", "title": "Bitkisel üretim istatistikleri", "content": "", "engines": ["bing"]},
        {"url": "https://www.tmo.gov.tr/hububat", "title": "Hububat raporu", "content": "", "engines": ["bing"]},
        {"url": "https://tarimkutuphanesi.tarimorman.gov.tr/x", "title": "Rapor", "content": "", "engines": ["bing"]},
        {"url": "https://dergipark.org.tr/tr/pub/tarim", "title": "Domates verimi", "content": "", "engines": ["bing"]},
        {"url": "https://www.fao.org/publications/card", "title": "Crop production", "content": "", "engines": ["bing"]},
        {"url": "https://ziraat.cu.edu.tr/arastirma/sera", "title": "Çukurova Ziraat Fakültesi sera domates hasadı", "content": "", "engines": ["bing"]},
    ]
    rows = ts.candidates({"results": good_results}, limit=20)
    domains = {r["domain"] for r in rows}
    assert {
        "tarimorman.gov.tr", "tigem.gov.tr", "dsi.gov.tr", "data.tuik.gov.tr",
        "tmo.gov.tr", "tarimkutuphanesi.tarimorman.gov.tr", "dergipark.org.tr",
        "fao.org", "ziraat.cu.edu.tr",
    } <= domains


def test_tr_boost_runs_after_blocklist_and_relevance():
    """.tr önceliği kara liste ve konu ilgililiği elemesinden SONRA uygulanır."""
    payload = {"results": [
        {"url": "https://www.fao.org/agtech/tomato-harvest", "title": "Tomato robotic harvest", "content": "crop", "engines": ["brave"]},
        {"url": "https://www.medicalpark.com.tr/saglik-rehberi", "title": "Sağlıklı beslenme domates", "content": "hastane", "engines": ["bing"]},
        {"url": "https://www.migros.com.tr/sanal-market", "title": "Taze domates fiyatları", "content": "market", "engines": ["bing"]},
        {"url": "https://ornek-magazin.com.tr/spor/mac-ozeti", "title": "Derbi maç özeti ve skor", "content": "futbol", "engines": ["bing"]},
        {"url": "https://www.tagem.gov.tr/arastirma/sera-robot", "title": "Sera hasat robotu", "content": "tarım", "engines": ["brave"]},
    ]}
    rows = ts.candidates(payload, limit=5)
    assert [r["domain"] for r in rows] == ["tagem.gov.tr", "fao.org"]


def test_world_query_returns_none_without_glossary_match():
    """Sözlük/kısaltma eşleşmesi yoksa İngilizce dahil hiçbir dilde rastgele başlık kelimesiyle sorgu üretilmez."""
    labels = {("tomato", "en"): "tomato", ("tomato", "es"): "tomate"}
    for title in (
        "Farm news of the week",
        "Local festival brings people together",
        "Strong El Nino may boost prices",
        "GROWING TOGETHER: POTATOES",
    ):
        gap = dict(GAP, development_title=title)
        assert ts.world_query(gap, "en", labels) is None
        assert ts.world_query(gap, "es", labels) is None


def test_engine_circuit_breaker_trips_via_oz_onarim_and_skips_in_cooldown():
    """CAPTCHA / access denied / too many requests alan motor app/oz_onarim.py üzerinden soğuma boyunca atlanır."""
    istekler = []

    def fetcher(url):
        istekler.append(url)
        if len(istekler) == 1:
            return {"results": [], "unresponsive_engines": [
                ["bing", "access denied"],
                ["google cse", "429 Too Many Requests"],
            ]}
        return {"results": [{"url": "https://www.tarimorman.gov.tr/x", "title": "Domates hasadı",
                             "content": "tarım", "engines": ["google cse"]}]}

    stats, breaker = {}, {}
    payload, path = ts.search_measured("domates hasat Türkiye", stats, fetcher=fetcher,
                                       base="http://127.0.0.1:8888", breaker_state=breaker, now=1000.0)
    # İkisi de engel verdi: yedek izinli motor kalmadı, ikinci SearXNG isteği yok.
    assert path == "ilk (yedek motor kalmadı)" and not payload["results"]
    assert len(istekler) == 1
    assert "brave" not in istekler[0] and "duckduckgo" not in istekler[0] and "qwant" not in istekler[0]

    # Soğuma penceresi içinde ikinci sorguda devresi açık motorlar baştan atlanır; izinli motor kalmazsa istek yok.
    payload2, path2 = ts.search_measured("buğday sulama Türkiye", stats, fetcher=fetcher,
                                         base="http://127.0.0.1:8888", breaker_state=breaker, now=1100.0)
    assert path2 == "ilk (izinli motor kalmadı)" and not payload2["results"]
    assert len(istekler) == 1

    # Soğuma süresi (900 sn) dolunca izinli motorlar yeniden denenir; engelli motor yine istenmez.
    ts.search_measured("mısır tohum Türkiye", stats, fetcher=fetcher,
                       base="http://127.0.0.1:8888", breaker_state=breaker, now=2000.0)
    assert len(istekler) >= 2 and "engines=" in istekler[1]
    assert "bing" in istekler[1] and "google" in istekler[1]
    assert "brave" not in istekler[1] and "duckduckgo" not in istekler[1] and "qwant" not in istekler[1]


def test_blocked_engines_never_requested_even_if_listed(monkeypatch):
    """Yapılandırmada yanlışlıkla izinli yazılsa bile engelli motora istek gitmez."""
    monkeypatch.setattr(ts, "load_engines", lambda path=None: {
        "blocked": ("brave", "duckduckgo", "qwant"),
        "allowed": ("bing", "google cse", "brave", "duckduckgo", "qwant"),
        "apis": ("crossref",),
        "esik": 5,
    })
    assert ts.izinli_motorlar() == ["bing", "google cse"]
    istekler = []
    ts.search_measured("domates Türkiye", {}, fetcher=lambda url: istekler.append(url) or PAYLOAD,
                       base="http://127.0.0.1:8888")
    assert istekler and all(m not in istekler[0] for m in ("brave", "duckduckgo", "qwant"))


def test_api_fallback_fills_when_searx_candidates_are_few(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    gorulen = []

    def api_ara(query, lang):
        gorulen.append((query, lang))
        return {"results": [
            {"url": "https://doi.org/10.1234/domates-robot", "title": "Domates robotik hasat denemesi",
             "content": "tarım teknolojisi Türkiye sera", "engines": ["crossref"]},
            {"url": "https://dergipark.org.tr/tr/pub/domates-hasat", "title": "Domates hasat robotu",
             "content": "tarım", "engines": ["crossref"]},
        ]}, []

    report = ts.run(tmp_path, fetcher=lambda url: PAYLOAD, base="http://127.0.0.1:8888", langs=[], api_ara=api_ara)
    assert report["status"] == "ok" and report["publish_enabled"] is False
    assert gorulen and gorulen[0][1] == "tr"
    domains = [r["domain"] for r in report["items"][0]["results"]]
    assert "tarimorman.gov.tr" in domains and "dergipark.org.tr" in domains
    assert report["items"][0]["path"].endswith("+ api") and report["api_yedek_used"] == 1
    assert "brave" not in json.dumps(report["izinli_motorlar"])
    assert set(report["engelli_motorlar"]) == {"brave", "duckduckgo", "qwant"}


def test_api_fallback_not_used_when_searx_fills_quota(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))
    dolu = {"results": [
        {"url": "https://www.tarimorman.gov.tr/domates", "title": "Domates hasat", "content": "tarım", "engines": ["bing"]},
        {"url": "https://www.tigem.gov.tr/domates", "title": "Domates tohum", "content": "tarım", "engines": ["bing"]},
        {"url": "https://www.dsi.gov.tr/domates", "title": "Domates sulama", "content": "tarım", "engines": ["bing"]},
        {"url": "https://www.tmo.gov.tr/domates", "title": "Domates üretim", "content": "tarım", "engines": ["bing"]},
        {"url": "https://dergipark.org.tr/domates", "title": "Domates verimi", "content": "tarım", "engines": ["bing"]},
    ]}
    cagrildi = []
    report = ts.run(tmp_path, fetcher=lambda url: dolu, langs=[],
                    api_ara=lambda q, lang: cagrildi.append(q) or ({"results": []}, []))
    assert report["candidates"] == 5 and report["api_yedek_used"] == 0 and cagrildi == []


def test_api_fallback_error_does_not_drop_searx_results(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def api_ara(query, lang):
        raise OSError("Crossref zaman aşımı")

    report = ts.run(tmp_path, fetcher=lambda url: PAYLOAD, langs=[], api_ara=api_ara)
    assert report["status"] == "ok" and report["items"][0]["results"]
    assert report["api_yedek_used"] == 0
    assert report["api_yedek_hatalar"] and "Crossref zaman aşımı" in report["api_yedek_hatalar"][0]


def test_api_doi_results_deduped_by_doi_not_domain():
    """Farklı DOI'ler doi.org altında ayrı adaydır; aynı DOI (büyük harf / dx.doi.org) tek kayıt kalır."""
    payload = {"results": [
        {"url": "https://doi.org/10.1234/domates-aaa", "title": "Domates robotik hasat denemesi",
         "content": "tarım teknolojisi", "engines": ["crossref"]},
        {"url": "https://doi.org/10.1234/domates-bbb", "title": "Domates sulama ve verim",
         "content": "tarım", "engines": ["crossref"]},
        {"url": "https://doi.org/10.1234/DOMATES-AAA", "title": "Domates robotik hasat tekrar",
         "content": "tarım", "engines": ["crossref"]},
        {"url": "https://dx.doi.org/10.1234/domates-aaa", "title": "Domates robotik hasat dx",
         "content": "tarım", "engines": ["europepmc"]},
        {"url": "https://doi.org/10.1234/domates-ccc", "title": "Domates sera hastalık tarımı",
         "content": "tarım", "engines": ["doaj"]},
    ]}
    rows = ts.candidates(payload, limit=5)
    assert [ts.doi_kimlik(r["url"]) for r in rows] == [
        "10.1234/domates-aaa", "10.1234/domates-bbb", "10.1234/domates-ccc"]
    assert all(r["domain"] in {"doi.org", "dx.doi.org"} for r in rows)

    birlesik = ts._birlestir(
        [{"url": "https://doi.org/10.1234/domates-aaa", "domain": "doi.org"}],
        [{"url": "https://doi.org/10.1234/domates-bbb", "domain": "doi.org"},
         {"url": "https://dx.doi.org/10.1234/domates-aaa", "domain": "dx.doi.org"}],
        5)
    assert [ts.doi_kimlik(r["url"]) for r in birlesik] == ["10.1234/domates-aaa", "10.1234/domates-bbb"]


def test_api_fallback_keeps_distinct_dois(tmp_path):
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [GAP]}))

    def api_ara(query, lang):
        return {"results": [
            {"url": "https://doi.org/10.5555/domates-bir", "title": "Domates robotik hasat bir",
             "content": "tarım", "engines": ["crossref"]},
            {"url": "https://doi.org/10.5555/domates-iki", "title": "Domates robotik hasat iki",
             "content": "tarım", "engines": ["crossref"]},
            {"url": "https://doi.org/10.5555/domates-bir", "title": "Domates robotik hasat bir tekrar",
             "content": "tarım", "engines": ["crossref"]},
        ]}, []

    report = ts.run(tmp_path, fetcher=lambda url: {"results": []}, langs=[], api_ara=api_ara)
    dois = [ts.doi_kimlik(r["url"]) for r in report["items"][0]["results"]]
    assert dois == ["10.5555/domates-bir", "10.5555/domates-iki"]
    assert report["candidates"] == 2 and report["publish_enabled"] is False


def test_api_payload_uses_doi_when_landing_missing_and_skips_failed_provider():
    def ara(ad, sorgu, dil):
        if ad == "crossref":
            raise RuntimeError("HTTP 429")
        if ad == "europepmc":
            return [{"baslik": "Tomato harvest robot", "ozet": "greenhouse agriculture", "doi": "10.1000/xyz", "url": None}]
        raise AssertionError("sonraki sağlayıcı, sonuç varken çağrılmamalı")

    payload, hatalar = ts.api_payload("tomato harvest", ara=ara)
    assert payload["results"][0]["url"] == "https://doi.org/10.1000/xyz"
    assert payload["results"][0]["engines"] == ["europepmc"]
    assert hatalar and hatalar[0].startswith("crossref:")


def test_searxng_compose_image_is_pinned_with_version_and_sha256():
    """deploy/searxng/compose.yaml :latest kullanmaz; sürüm etiketi ve @sha256 özeti ile sabitlidir."""
    import re
    compose = (Path(__file__).resolve().parents[1] / "deploy" / "searxng" / "compose.yaml").read_text(encoding="utf-8")
    assert ":latest" not in compose
    m = re.search(r"docker\.io/searxng/searxng:([0-9][0-9A-Za-z._-]+)@sha256:([0-9a-f]{64})", compose)
    assert m is not None, "SearXNG imajı sürüm etiketi ve 64 karakterlik sha256 özeti taşımalı"
