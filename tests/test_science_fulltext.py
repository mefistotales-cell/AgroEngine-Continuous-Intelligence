"""Bilimsel tam metin kanıt katmanı: aday seçimi, erişim engeli, bölümleme, kanıt çıkarımı, tablo eşleşmesi, düzey, hazine."""
import json
import urllib.error

import duckdb
import pytest

from app import knowledge, robots_gate
from app.comparison import science_fulltext as f

CFG = f.config()
PDF_URL = "https://www.mdpi.com/2077-0472/1/1/1/pdf"


@pytest.fixture(autouse=True)
def _robots_cache(monkeypatch):
    monkeypatch.setattr(f.time, "sleep", lambda s: None)  # Crawl-Delay beklemesi testte atlanır (Polite ayrıca sınanır)
    robots_gate.clear()
    yield
    robots_gate.clear()


def payload(doi="10.1/x", url=PDF_URL, processable=True, retracted=False, **extra):
    return {"title": "Nitrogen rates and wheat yield", "subjects": ["wheat"], "finding": "künye", "location": "belirtilmedi",
            "design": "hakemli makale (Crossref doğrulandı)", "doi": doi, "venue": "Agriculture", "year": 2024,
            "authors": ["Yılmaz, A"], "science_level": "B1",
            "fulltext": {"is_oa": True, "license": "cc-by", "pdf_url": url, "processable": processable, "retracted": retracted,
                         "reuse": "işlenebilir"}, **extra}


def archive(tmp_path, payloads):
    path = tmp_path / "research.duckdb"
    entries = [knowledge.entry("research", f"doi:{p['doi']}|g", p, [f"https://doi.org/{p['doi']}"], origin="science") for p in payloads]
    knowledge.store(path, entries, "2026-12-01")
    return path


BLOCKS = [
    {"kind": "heading", "text": "Effect of nitrogen on wheat", "page": 1},
    {"kind": "heading", "text": "Abstract", "page": 1},
    {"kind": "text", "text": "Nitrogen fertilisation increased grain yield by 18.4% compared with the control.", "page": 1},
    {"kind": "heading", "text": "1. Introduction", "page": 1},
    {"kind": "text", "text": "Wheat is the main cereal crop in the region and nitrogen management matters.", "page": 1},
    {"kind": "heading", "text": "2. Materials and Methods", "page": 2},
    {"kind": "heading", "text": "2.1. Study Site", "page": 2},
    {"kind": "text", "text": "The field experiment was conducted in Adana during the 2021-2022 growing seasons on a clay loam soil. "
                             "A randomized complete block design with four replicates was used.", "page": 2},
    {"kind": "text", "text": "Unfertilized plots served as the control treatment in every block.", "page": 2},
    {"kind": "text", "text": "Data were subjected to analysis of variance and means were separated by Tukey test at p < 0.05.", "page": 3},
    {"kind": "heading", "text": "3. Results", "page": 3},
    {"kind": "text", "text": "Grain yield increased from 4.25 t/ha in the control to 5.03 t/ha at 160 kg N/ha.", "page": 4},
    {"kind": "text", "text": "Protein content was higher at 12.7% under the highest rate.", "page": 4},
    {"kind": "heading", "text": "4. Discussion", "page": 5},
    {"kind": "text", "text": "The study was limited to one site, so results should be validated in other regions.", "page": 5},
    {"kind": "heading", "text": "References", "page": 6},
    {"kind": "text", "text": "Smith, J. (2019) Yield increased by 45.2% in Kansas. Field Crops Res. 12, 1-10.", "page": 6},
]
TABLES = [{"index": 1, "page": 4, "rows": [["Treatment", "Yield (t/ha)"], ["Control", "4.25"], ["N160", "5.03 a"]]}]


def epmc_none(url):
    return json.dumps({"resultList": {"result": []}}).encode()


def ok_robots(url):
    return b"User-agent: *\nAllow: /\n"


def pdf_opener(body=b"%PDF-1.7 test"):
    return lambda url, headers: (200, {"Content-Type": "application/pdf"}, body)


def test_config_designs_compile():
    assert CFG["allowed_hosts"] and all(p.pattern for p in CFG["_designs"].values())


def test_candidates_select_processable_allowed_unreviewed(tmp_path):
    db = archive(tmp_path, [payload("10.1/a"), payload("10.1/b", processable=False), payload("10.1/c", retracted=True),
                            payload("10.1/d", url="https://example.org/x.pdf"), payload("10.1/e", evidence={"status": "incelendi"})])
    todo, other = f.candidates(db, CFG, today="2026-12-10")
    # Kanal çalışma sırasında seçilir: PDF'i izinli alan adı dışında olan kayıt da Europe PMC için adaydır.
    assert [p["doi"] for _, p, _ in todo] == ["10.1/a", "10.1/d"] and other == 1


def test_blocked_record_retried_after_30_days(tmp_path):
    db = archive(tmp_path, [payload("10.1/a", evidence={"status": "erişilemedi", "checked": "2026-12-01"})])
    assert f.candidates(db, CFG, today="2026-12-10")[0] == []
    assert len(f.candidates(db, CFG, today="2027-01-05")[0]) == 1


def test_download_respects_robots_and_hosts():
    deny = lambda url: b"User-agent: *\nDisallow: /\n"
    assert f.download(PDF_URL, CFG, fetch=deny, opener=pdf_opener())["reason"] == "robots.txt izin vermiyor"
    assert f.download("https://example.org/a.pdf", CFG, fetch=ok_robots, opener=pdf_opener())["reason"] == "izinli alan adı değil"
    assert f.download("http://www.mdpi.com/a.pdf", CFG, fetch=ok_robots, opener=pdf_opener())["reason"] == "HTTPS değil"


def test_download_html_instead_of_pdf_is_blocked_not_bypassed():
    got = f.download(PDF_URL, CFG, fetch=ok_robots, opener=pdf_opener(b"<!doctype html><title>Just a moment</title>"))
    assert not got["ok"] and "engel" in got["reason"]


def test_download_http_error_is_reported():
    def refuse(url, headers):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    got = f.download(PDF_URL, CFG, fetch=ok_robots, opener=refuse)
    assert not got["ok"] and "403" in got["reason"]


def test_download_ok_has_sha256():
    got = f.download(PDF_URL, CFG, fetch=ok_robots, opener=pdf_opener())
    assert got["ok"] and len(got["sha256"]) == 64 and got["bytes"] == len(b"%PDF-1.7 test")


def test_heading_sections():
    assert f.heading_section("2. Materials and Methods", CFG) == "methods"
    assert f.heading_section("3 RESULTS AND DISCUSSION", CFG) == "results"
    assert f.heading_section("2.1. Study Site", CFG) is None
    assert f.heading_section("Materyal ve Yöntem", CFG) == "methods"
    assert f.heading_section("Conclusions", CFG) == "conclusion"


def test_numbers_skip_years_and_single_digits():
    assert f.numbers("In 2021 yield rose 18.4% from 4.25 to 5 t at 160 kg") == ["18.4%", "4.25", "160"]


def test_analyse_extracts_methods_results_limitations():
    ev = f.analyse(BLOCKS, TABLES, CFG)
    m = ev["methods"]
    assert m["section_found"] and {d["label"] for d in m["design"]} >= {"tesadüf blokları", "tarla denemesi"}
    assert m["sample"] and m["control"] and m["conditions"] and m["statistics"]
    assert all(x["page"] for x in m["design"])
    assert ev["abstract"]["page"] == 1
    top = ev["results"][0]
    assert top["match"] == "tabloyla eşleşti" and {t["value"] for t in top["table_match"]} >= {"4.25", "5.03"}
    assert top["table_match"][0]["table"] == 1 and top["table_match"][0]["page"] == 4
    assert any(r["match"] == "yalnız metinde" for r in ev["results"])  # 12.7% tabloda yok
    assert ev["limitations"] and "one site" in ev["limitations"][0]["text"]
    # Kaynakçadaki sayılar sonuç sayılmaz.
    assert not any("45.2" in r["text"] for r in ev["results"])
    assert ev["level"] == "B3" and ev["b4_candidate"] is True


def test_level_without_methods_is_only_b2():
    blocks = [b for b in BLOCKS if b["page"] in (1, 4, 5) or b["text"] == "3. Results"]
    ev = f.analyse(blocks, TABLES, CFG)
    assert ev["level"] == "B2" and not ev["b4_candidate"] and "yöntem bölümü bulunamadı" in ev["level_reason"]


def test_no_abstract_no_methods_no_level():
    ev = f.analyse([{"kind": "text", "text": "Some unrelated page text that is long enough to count.", "page": 1}], [], CFG)
    assert ev["level"] == "" and f.raise_level("B1", ev["level"]) == "B1"


def test_raise_level_never_lowers():
    assert f.raise_level("B3", "B2") == "B3" and f.raise_level("B1", "B3") == "B3"


def test_quotes_are_short_and_original():
    long = {"kind": "text", "text": "A randomized complete block design was used " + "with many words " * 60 + ".", "page": 2}
    ev = f.analyse([{"kind": "heading", "text": "Methods", "page": 2}, long], [], CFG)
    assert len(ev["methods"]["design"][0]["text"]) <= CFG["quote_chars"]


def test_run_versions_into_knowledge(tmp_path):
    db = archive(tmp_path, [payload("10.1/a"), payload("10.1/b", url="https://www.mdpi.com/b/pdf")])
    calls = []

    def opener(url, headers):
        calls.append(url)
        if url.endswith("/b/pdf"):
            raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
        return 200, {}, b"%PDF-1.7 x"

    out = tmp_path / "out"
    r = f.run(out, db, fetch=ok_robots, opener=opener, extract=lambda data, cfg: (BLOCKS, TABLES), pause=0, today="2026-12-10",
              epmc_get=epmc_none)
    assert r["processed"] == 1 and r["blocked"] == 1 and r["levels"] == {"B3": 1} and r["publish_enabled"] is False
    doc = json.loads((out / "science-fulltext.json").read_text())
    by = {e["payload"]["doi"]: e["payload"] for e in doc["entries"]}
    assert by["10.1/a"]["science_level"] == "B3" and by["10.1/a"]["evidence"]["status"] == "incelendi"
    assert by["10.1/a"]["evidence"]["sha256"] and "rows" not in json.dumps(by["10.1/a"]["evidence"])  # tablo içeriği yazılmaz
    assert by["10.1/b"]["science_level"] == "B1" and by["10.1/b"]["evidence"]["status"] == "erişilemedi"
    # knowledge: aynı anahtarın yeni sürümü; eski sürüm silinmez.
    added = knowledge.store(db, knowledge.from_citations(knowledge.merge_science(None, doc)), "2026-12-10")
    with duckdb.connect(str(db), read_only=True) as c:
        assert c.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'doi:10.1/a|g'").fetchone()[0] == 2
    assert added
    assert f.candidates(db, f.config(), today="2026-12-10")[0] == []  # ikinci çalışma aynı belgeleri yeniden indirmez
    found = f.bulgular(db, subject="wheat", min_level="B3")
    assert [x["doi"] for x in found] == ["10.1/a"] and found[0]["results"][0]["match"] == "tabloyla eşleşti"
    assert f.bulgular(db, subject="soy") == []


def test_parse_failure_does_not_version(tmp_path):
    db = archive(tmp_path, [payload("10.1/a")])

    def boom(data, cfg):
        raise RuntimeError("bozuk pdf")
    r = f.run(tmp_path / "o", db, fetch=ok_robots, opener=pdf_opener(), extract=boom, pause=0, epmc_get=epmc_none)
    assert r["failed"] == 1 and r["entries"] == []


def test_merge_science_prefers_fulltext_version():
    cit = {"entries": [{"key": "k", "payload": {"a": 1}}, {"key": "j", "payload": {}}]}
    ft = {"entries": [{"key": "k", "payload": {"a": 1, "evidence": {}}}]}
    merged = {e["key"]: e for e in knowledge.merge_science(cit, ft)["entries"]}
    assert "evidence" in merged["k"]["payload"] and "j" in merged
    assert knowledge.merge_science(None, None) == {"entries": []}


def test_cited_sentences_are_not_own_methods():
    blocks = [{"kind": "heading", "text": "Materials and Methods", "page": 2},
              {"kind": "text", "text": "Earlier field trials showed high efficacy against the pest [50-53].", "page": 2},
              {"kind": "text", "text": "A split-plot design was reported by Yilmaz and Kaya (Yilmaz and Kaya, 2020).", "page": 2}]
    assert f.analyse(blocks, [], CFG)["methods"]["design"] == []


def test_same_day_versions_pick_highest_revision(tmp_path):
    """recorded gün tutar: aynı gün yazılan inceleme sürümü, digest sırasından bağımsız olarak en son sürüm sayılır."""
    db = archive(tmp_path, [payload("10.1/a")])
    base = knowledge.latest(db)[0]["payload"]
    newer = {**base, "evidence": {"status": "incelendi"}, "revision": knowledge.revision(base)}
    knowledge.store(db, [knowledge.entry("research", "doi:10.1/a|g", newer, ["https://doi.org/10.1/a"], origin="science")],
                    "2026-12-01")
    assert knowledge.latest(db)[0]["payload"].get("evidence") == {"status": "incelendi"}
    assert f.candidates(db, CFG, today="2026-12-01")[0] == []
    assert knowledge.revision({"revision": "x"}) == 1 and knowledge.revision({"revision": 2}) == 3


def test_short_numbers_are_not_table_evidence():
    tables = [{"index": 1, "page": 2, "rows": [["a", "5", "11", "17.25"]]}]
    assert f.table_matches(["5%", "11", "17"], tables) == []
    assert [m["value"] for m in f.table_matches(["17.25"], tables)] == ["17.25"]
    assert f.significant("0.6187") == 4 and f.significant("18.4%") == 3


def test_stats_pattern_needs_whole_word():
    assert not f.STATS.search("Desertification Research Centre, University of Sassari, Italy")
    assert f.STATS.search("Data were analysed with SAS 9.4.") and f.STATS.search("significant at p < 0.05.")


def test_methods_found_without_design_reason():
    ev = f.analyse([{"kind": "heading", "text": "Methods", "page": 2},
                    {"kind": "text", "text": "Samples were dried and weighed before the analysis took place.", "page": 2}], [], CFG)
    assert ev["level"] == "" and ev["level_reason"].startswith("yöntem bölümü bulundu")


JATS = b"""<?xml version="1.0" encoding="UTF-8"?>
<article><front><article-meta><abstract><p>Nitrogen fertilisation increased grain yield by 18.4% compared with the control.</p>
</abstract><abstract abstract-type="graphical"><p>Graphical abstract text that must be ignored here.</p></abstract></article-meta></front>
<body><sec id="s1"><title>Introduction</title><p>Wheat is the main cereal crop and earlier work used split-plot designs [3].</p></sec>
<sec id="s2" sec-type="materials|methods"><title>Materials and Methods</title>
<sec id="s2.1"><title>Study site</title><p>A randomized complete block design with four replicates was used in Adana.
<table-wrap id="T9"><table><tr><td>ignored 9.999</td></tr></table></table-wrap></p>
<p>Unfertilized plots served as the control treatment in every block.</p></sec>
<sec id="s2.2"><title>Statistics</title><p>Data were subjected to analysis of variance and Tukey test at p &lt; 0.05.</p></sec></sec>
<sec id="s3"><title>Results</title><p>Grain yield increased from 4.25 t/ha in the control to 5.03 t/ha at 160 kg N/ha.</p>
<table-wrap id="T1"><label>Table 1</label><table><tr><th>Treatment</th><th>Yield</th></tr><tr><td>Control</td><td>4.25</td></tr>
<tr><td>N160</td><td>5.03<sup>a</sup></td></tr></table></table-wrap></sec>
<sec sec-type="ref-list"><title>References</title><p>Smith (2019) yield increased by 45.2% in Kansas.</p></sec></body></article>"""


def test_blocks_from_jats_structure():
    blocks, tables = f.blocks_from_jats(JATS)
    heads = [b["text"] for b in blocks if b["kind"] == "heading"]
    assert heads[:3] == ["Abstract", "Introduction", "Methods"] and "Graphical" not in json.dumps(blocks)
    assert not any("45.2" in b["text"] for b in blocks)  # kaynakça atlanır
    assert not any("9.999" in b["text"] for b in blocks)  # paragraf içindeki tablo metne karışmaz
    t1 = next(t for t in tables if t["anchor"] == "T1")
    assert t1["label"] == "Table 1" and t1["rows"][2] == ["N160", "5.03a"] and t1["page"] is None


def test_jats_analysis_reaches_b3_with_table_anchor():
    ev = f.analyse(*f.blocks_from_jats(JATS), CFG)
    assert ev["level"] == "B3" and ev["abstract"]["anchor"] == "abstract"
    assert ev["methods"]["design"][0]["anchor"] == "s2.1"
    top = ev["results"][0]
    assert top["match"] == "tabloyla eşleşti" and top["table_match"][0]["label"] == "Table 1"


def test_jats_rejects_entities():
    bomb = b'<?xml version="1.0"?><!DOCTYPE a [<!ENTITY x "xx">]><article><body><p>&x;</p></body></article>'
    with pytest.raises(Exception):
        f.blocks_from_jats(bomb)


def epmc_with(records, xml=JATS):
    calls = []

    def get(url):
        calls.append(url)
        if "/search?" in url:
            return json.dumps({"resultList": {"result": records}}).encode()
        return xml
    get.calls = calls
    return get


def test_run_prefers_europe_pmc_then_pdf_then_no_channel(tmp_path):
    db = archive(tmp_path, [payload("10.1/a", url="https://onlinelibrary.wiley.com/a.pdf"), payload("10.1/b"),
                            payload("10.1/c", url="https://example.org/c.pdf")])
    rec = {"doi": "10.1/A", "pmcid": "PMC1", "isOpenAccess": "Y", "inPMC": "Y", "license": "cc by"}
    get = epmc_with([rec])
    pdf_calls = []

    def opener(url, headers):
        pdf_calls.append(url)
        return 200, {}, b"%PDF-1.7 x"
    r = f.run(tmp_path / "o", db, fetch=ok_robots, opener=opener, extract=lambda d, c: (BLOCKS, TABLES), pause=0,
              epmc_get=get, today="2026-12-10")
    by = {e["payload"]["doi"]: e["payload"]["evidence"] for e in r["entries"]}
    assert by["10.1/a"]["channel"] == f.CHANNEL_JATS and by["10.1/a"]["pmcid"] == "PMC1" and by["10.1/a"]["pages"] is None
    assert by["10.1/b"]["channel"] == f.CHANNEL_PDF and pdf_calls == [PDF_URL]  # Wiley PDF'i hiç istenmedi
    assert by["10.1/c"]["status"] == "erişilemedi" and by["10.1/c"]["reason"] == f.NO_CHANNEL
    assert r["channels"] == {f.CHANNEL_JATS: 1, f.CHANNEL_PDF: 1} and len(get.calls) == 2  # 1 toplu arama + 1 tam metin


def test_europe_pmc_lookup_error_does_not_write_no_channel(tmp_path):
    db = archive(tmp_path, [payload("10.1/c", url="https://example.org/c.pdf")])

    def down(url):
        raise OSError("bağlantı yok")
    r = f.run(tmp_path / "o", db, fetch=ok_robots, opener=pdf_opener(), extract=lambda d, c: (BLOCKS, TABLES), pause=0,
              epmc_get=down)
    assert r["entries"] == [] and "OSError" in r["epmc_error"]


def test_europe_pmc_html_falls_back_to_pdf(tmp_path):
    db = archive(tmp_path, [payload("10.1/a")])
    rec = {"doi": "10.1/a", "pmcid": "PMC1", "isOpenAccess": "Y", "inPMC": "Y", "license": "cc by"}
    r = f.run(tmp_path / "o", db, fetch=ok_robots, opener=pdf_opener(), extract=lambda d, c: (BLOCKS, TABLES), pause=0,
              epmc_get=epmc_with([rec], xml=b"<!doctype html><html></html>"))
    assert r["entries"][0]["payload"]["evidence"]["channel"] == f.CHANNEL_PDF


def test_epmc_open_requires_cc_and_pmc():
    good = {"pmcid": "PMC1", "isOpenAccess": "Y", "inPMC": "Y", "license": "cc by-nc-nd"}
    assert f.epmc_open(good)
    assert not f.epmc_open({**good, "license": "other"}) and not f.epmc_open({**good, "inPMC": "N"}) and not f.epmc_open(None)


def test_polite_waits_crawl_delay():
    slept, now = [], [100.0]
    get = f.Polite(lambda u: u, 10, sleep=lambda s: slept.append(s), clock=lambda: now[0])
    get("a")
    now[0] += 3
    get("b")
    assert slept == [7.0]


def test_is_jats_accepts_doctype_and_rejects_html():
    assert f.is_jats(b'<!DOCTYPE article PUBLIC "-//NLM//DTD JATS" "x.dtd"><article><body/></article>')
    assert f.is_jats(b'<?xml version="1.0"?><article/>') and not f.is_jats(b"<!doctype html><html><article></article></html>")


def test_jats_fetch_retries_once_after_server_error():
    calls = []

    def flaky(url):
        calls.append(url)
        if len(calls) == 1:
            raise urllib.error.HTTPError(url, 500, "Server Error", {}, None)
        return JATS
    assert f.jats_fetch("PMC1", CFG, flaky)[1] == JATS and len(calls) == 2
    with pytest.raises(ValueError):
        f.jats_fetch("PMC1", CFG, lambda u: b"<!doctype html><html></html>")


def test_open_channel_failure_with_blocked_pdf_is_not_locked(tmp_path):
    db = archive(tmp_path, [payload("10.1/a")])
    rec = {"doi": "10.1/a", "pmcid": "PMC1", "isOpenAccess": "Y", "inPMC": "Y", "license": "cc by"}

    def refuse(url, headers):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    r = f.run(tmp_path / "o", db, fetch=ok_robots, opener=refuse, extract=lambda d, c: (BLOCKS, TABLES), pause=0,
              epmc_get=epmc_with([rec], xml=b"<!doctype html><html></html>"))
    assert r["entries"] == [] and r["blocked"] == 0  # 30 gün kilitlenmez; sonraki çalışmada Europe PMC yeniden denenir


# --- Hazineyi büyütme: kanıt talepleri → Europe PMC künyeleri ---

def _epmc_search_response(n=2, lic="cc by"):
    return json.dumps({"resultList": {"result": [
        {"pmcid": f"PMC{i}", "doi": f"10.1/S{i}", "title": f"Drip irrigation of maize {i}", "isOpenAccess": "Y", "inPMC": "Y",
         "license": lic, "pubYear": "2024", "authorString": "A B, C D", "journalInfo": {"journal": {"title": "J"}}}
        for i in range(n)] + [{"pmcid": "PMC9", "doi": "10.1/closed", "title": "x", "isOpenAccess": "N", "inPMC": "Y",
                              "license": ""}]}}).encode()


def test_seed_builds_citation_entries_that_fulltext_picks_up(tmp_path):
    from app import knowledge
    urls = []
    get = lambda u: (urls.append(u), _epmc_search_response())[1]
    req = [{"gap_id": "g1", "query": "(maize) AND (drip*)", "subjects": ["maize"], "why": "test"}]
    res = f.seed(req, get=get, robots=lambda u: b"", per_request=5, today="2026-12-10", known={"doi:10.1/s1|g1"})
    assert [e["key"] for e in res["entries"]] == ["doi:10.1/s0|g1"]  # kapalı kayıt alınmaz; hazinedeki anahtar yazılmaz
    assert "OPEN_ACCESS%3Ay" in urls[0] and "LICENSE" in urls[0]
    e = res["entries"][0]
    assert e["payload"]["fulltext"]["processable"] is True and e["payload"]["science_level"] == "B1"
    assert e["payload"]["finding"].startswith("künye")
    db = tmp_path / "r.duckdb"
    knowledge.store(db, knowledge.from_citations(res), "2026-12-10")
    todo, _ = f.candidates(db, f.config(), today="2026-12-10")
    assert [k for k, _, _ in todo] == ["doi:10.1/s0|g1"]


def test_seed_respects_robots_and_errors():
    res = f.seed([{"gap_id": "g", "query": "x"}], get=lambda u: b"{}", robots=lambda u: b"User-agent: *\nDisallow: /\n")
    assert res["errors"] == ["Europe PMC robots.txt izin vermiyor"] and res["entries"] == []

    def boom(u):
        raise OSError("down")
    res = f.seed([{"gap_id": "g", "query": "x"}, {"gap_id": "h", "query": "y"}], get=boom, robots=lambda u: b"")
    assert res["errors"] == ["g: OSError", "h: OSError"]


def test_knowledge_merges_seed_before_citations(tmp_path):
    from app import knowledge
    seed = {"entries": [{"kind": "research", "key": "k", "payload": {"v": "seed"}}]}
    cit = {"entries": [{"kind": "research", "key": "k", "payload": {"v": "cit"}}]}
    assert knowledge.merge_science(seed, cit)["entries"][0]["payload"]["v"] == "cit"


def test_seed_passes_affiliation_and_year():
    urls = []
    get = lambda u: (urls.append(u), _epmc_search_response(1))[1]
    f.seed([{"gap_id": "maliyet-maize", "query": "(maize)", "affiliation": ["Turkey", "Türkiye"], "from_year": 2005}],
           get=get, robots=lambda u: b"")
    import urllib.parse
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(urls[0]).query)["query"][0]
    assert 'AFF:"Turkey" OR AFF:"Türkiye"' in q and "PUB_YEAR:[2005 TO" in q


def test_heading_numbering_keeps_roman_initial_of_word():
    """Regresyon: eski desen 'Introduction'un baştaki 'I'sını numara sanıp siliyordu."""
    cfg = f.config()
    assert f.heading_section("Introduction", cfg) == "introduction"
    assert f.heading_section("1.Introduction", cfg) == "introduction"
    assert f.heading_section("2.1. Materials and Methods", cfg) == "methods"
    assert f.heading_section("IV. Results", cfg) == "results"
    assert f.heading_section("Related work", cfg) == "introduction"
    assert f.heading_section("Data availability", cfg) == "references"
    assert f.heading_section("Vineyard description", cfg) is None


def test_lisans_kurali_cc_once_yalniz_bilgi_sonra(tmp_path):
    yb = payload("10.1/a")
    yb["fulltext"] = {**yb["fulltext"], "license": "", "usage": "yalniz_bilgi", "reuse": "lisans: belirtilmemiş; kullanım: yalnız bilgi"}
    cc = payload("10.1/b")
    cc["fulltext"] = {**cc["fulltext"], "usage": "cc"}
    todo, _ = f.candidates(archive(tmp_path, [yb, cc]), CFG, today="2026-12-10")
    assert [p["doi"] for _, p, _ in todo] == ["10.1/b", "10.1/a"]
    assert f.config()["lisans_kurali"]["oncelik"] == "cc_once"


def test_alintida_yazar_epostasi_maskelenir():
    q = f.quote("Corresponding author: ayse.yilmaz@ornek.edu.tr; yield rose by 12% (mAP@0.5 = 0.9).", 200)
    assert "@ornek" not in q and "[e-posta silindi]" in q and "mAP@0.5" in q


def test_bulgular_lisansla_alintisi_saklanmayan_kayitta_cokmez(tmp_path):
    """CC BY-ND kayıtlarında alıntılar hazineye yazılmaz ve alanlar boş metin olarak saklanır (gerçek arşiv: 25 kayıt).
    bulgular() bu kayıtları atlamadan ve çökmeden verir; inceleme düzeyi ve kaynak adresi korunur."""
    nd = payload("10.1/nd", science_level="B2", evidence={
        "status": "incelendi", "methods": "", "results": [], "limitations": [], "tables": "", "abstract": "",
        "license": "cc by-nd", "alinti_cikarildi": "lisans 'cc by-nd' yeniden dağıtıma kapalı; metin kaynağında okunur",
        "level_reason": "özet okundu", "source_url": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC1/fullTextXML"})
    db = archive(tmp_path, [nd])
    found = f.bulgular(db, min_level="B2")
    assert len(found) == 1 and found[0]["design"] == [] and found[0]["results"] == []
    assert found[0]["quotes_withheld"].startswith("lisans") and found[0]["source_url"].endswith("fullTextXML")
