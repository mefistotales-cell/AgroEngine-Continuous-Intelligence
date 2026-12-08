import json

import pytest

from app import sample_audit as sa

def cost(i):
    return sa._item("cost_observations", f"c{i}", f"maliyet {i}", [f"https://a.gov.tr/{i}"])


def kunye(i, gap=None, doi=None):
    return sa._item("knowledge_entries", f"k{i}", f"künye {i}", ["https://doi.org/x"], gap=gap, doi=doi, title=f"T{i}")


POOLS = {"cost_observations": [cost(i) for i in range(30)], "knowledge_entries": [kunye(i) for i in range(30)],
         "comparisons": [sa._item("comparisons", "g1|d", "Türkiye buğday verimi 3219.9 kg/ha", ["https://www.fao.org/x"], gap="g1")]}


def test_deterministic_and_weekly_varied():
    a, b = sa.select(POOLS, "2026-W50"), sa.select(POOLS, "2026-W50")
    assert a == b and len(a) == 20 and sa.select(POOLS, "2026-W51") != a
    assert [i["table"] for i in a].count("comparisons") == 1  # küçük sayısal tablo dışarıda kalmaz


def test_numeric_at_least_60_percent_biblio_at_most_40():
    a = sa.select(POOLS, "2026-W50")
    biblio = sum(i["table"] == "knowledge_entries" for i in a)
    assert biblio == 8 and len(a) - biblio == 12  # %40 / %60
    few = {"comparisons": POOLS["comparisons"] * 1, "knowledge_entries": POOLS["knowledge_entries"]}
    few["comparisons"] = [sa._item("comparisons", f"g{i}|d", "x", [], gap=f"g{i}") for i in range(6)]
    b = sa.select(few, "2026-W50")
    nb = sum(i["table"] == "knowledge_entries" for i in b)
    assert nb == 4 and len(b) == 10 and nb / len(b) <= 0.4  # sayısal az: örnek küçülür, oran korunur


def test_same_gap_or_doi_never_twice_in_a_week():
    """W50: 2. ve 17. madde aynı eksik kaydına (033f344de45cc8fb) bağlıydı."""
    gap = "033f344de45cc8fb"
    pools = {"comparisons": [sa._item("comparisons", f"{gap}|d", "x", [], gap=gap)] + [sa._item("comparisons", f"h{i}|d", "x", [], gap=f"h{i}") for i in range(12)],
             "knowledge_entries": [kunye(1, gap=gap), kunye(2, gap=gap), kunye(3, doi="10.1/a"), kunye(4, doi="10.1/A"), kunye(5)]}
    a = sa.select(pools, "2026-W50")
    gaps = [i["gap"] for i in a if i.get("gap")]
    dois = [i["doi"].lower() for i in a if i.get("doi")]
    assert len(gaps) == len(set(gaps)) and gaps.count(gap) == 1 and len(dois) == len(set(dois))


def test_all_sources_labelled_with_country_and_year():
    payload = {"period": "2023", "comparison_world_region": "İtalya",
               "evidence": ["https://www.fao.org/faostat/en/#data/QCL?area=106&item=15&year=2022",
                            "https://www.fao.org/faostat/en/#data/QCL?area=106&item=15&year=2023",
                            "https://www.fao.org/faostat/en/#data/QCL?area=223&item=15&year=2023",
                            "https://www.fao.org/faostat/en/#data/QCL?area=59&item=15&year=2023",
                            "https://www.fao.org/faostat/en/#data/QCL?area=68&item=15&year=2023"],
               "comparisons": [{"region": "Mısır", "period": "2023", "sources": []}, {"region": "Fransa", "period": "2023", "sources": []}],
               "turkey_corroboration": [{"period": "2022/23", "source": "https://arastirma.tarimorman.gov.tr/tepge/x/Temmuz-2025.pdf"}]}
    it = sa.comparison_item("6500564cb7308b64", "d", "Bitkisel verim (buğday, 2023)", payload)
    labels = [s["label"] for s in it["labelled"]]
    assert len(labels) == 6  # ilk 3 ile sınırlı değil
    assert "FAOSTAT – Türkiye 2023" in labels and "FAOSTAT – İtalya 2022" in labels and "Tarım ve Orman Bakanlığı – Türkiye 2022/23" in labels
    assert it["warnings"] == []
    body = sa.render("2026-W50", [it])
    assert body.count("- FAOSTAT – ") == 5 and "Kaynaklar:" in body


def test_missing_country_year_source_warns():
    payload = {"period": "2023", "comparison_world_region": "İtalya",
               "evidence": ["https://www.fao.org/faostat/en/#data/QCL?area=223&item=15&year=2023"],
               "comparisons": [{"region": "Fransa", "period": "2023", "sources": []}]}
    it = sa.comparison_item("g", "d", "x", payload)
    assert it["warnings"] == ["kaynak eksik: Fransa 2023, İtalya 2023"]
    assert "⚠️ **kaynak eksik: Fransa 2023, İtalya 2023**" in sa.render("2026-W50", [it])


def test_dead_link_marked_with_wayback_and_network_error_not_dead():
    dead = "https://arastirma.tarimorman.gov.tr/tepge/Buğday Temmuz-2025.pdf"
    snap = "http://web.archive.org/web/2025/https://arastirma.tarimorman.gov.tr/x.pdf"

    def opener(url):
        if url.startswith("https://archive.org/wayback/available"):
            return 200, json.dumps({"archived_snapshots": {"closest": {"available": True, "url": snap}}}).encode()
        if url == dead:
            return 404, b""
        if "timeout" in url:
            return None, b"timed out"
        return 200, b"ok"
    items = [sa._item("comparisons", "a|d", "x", [dead, "https://www.fao.org/faostat/en/#data/QCL?area=223", "https://x.org/timeout"])]
    sa.check_links(items, opener)
    assert items[0]["dead"] == {dead: snap} and any("ölü bağlantı" in w for w in items[0]["warnings"])
    body = sa.render("2026-W50", items)
    assert "⚠️ açılmıyor · arşiv: " + snap in body and body.count("açılmıyor") == 1


def test_title_check_crossref_and_curated():
    def opener(url):
        assert url.startswith("https://api.crossref.org/works/")
        return 200, json.dumps({"message": {"title": ["Determination and Assessments the Yield Gap Between the Wheat Yield and Potential Yield in Turkey"]}}).encode()
    good = sa._item("knowledge_entries", "k1", "x", [], doi="10.24925/turjaf.v6i10.1339-1346.1825",
                    title="Determination and assessments the yield gap between the wheat yield and potential yield in Turkey")
    bad = sa._item("knowledge_entries", "k2", "x", [], doi="10.1/x", title="Türkiye'de buğday verim açığı (Atar, 2018)")
    verified = sa._item("knowledge_entries", "k3", "x", [], curated=True, title="Çukurova'da İkinci Ürün …",
                        title_verified={"method": "pdf", "source": "https://dergipark.org.tr/x", "checked": "2026-12-08"})
    unverified = sa._item("knowledge_entries", "k4", "x", [], curated=True, title="kısaltılmış başlık")
    sa.check_titles([good, bad, verified, unverified], opener)
    assert good["warnings"] == [] and good["title_check"] == "Crossref"
    assert bad["warnings"][0].startswith("başlık Crossref ile uyuşmuyor")
    assert verified["title_check"] == "PDF (2026-12-08)" and unverified["warnings"][0].startswith("elle girilen künye")


def test_curated_research_titles_are_verified_and_full():
    """Elle girilen künyeler: başlık PDF/Crossref'ten doğrulanmış ve kısaltılmamış (IJEMAR düzeltmesi)."""
    from pathlib import Path
    data = json.loads((Path(__file__).resolve().parents[1] / "config/knowledge_entries.json").read_text(encoding="utf-8"))
    research = {e["key"]: e["payload"] for e in data["entries"] if e["kind"] == "research"}
    assert research["ijemar-2019-ikinci-urun-misir"]["title"] == \
        "Çukurova'da İkinci Ürün Koşullarında Bazı Tanelik Mısır Çeşitlerinin Verim Performansının Belirlenmesi"
    assert research["akgun-ijemar-ana-urun-misir"]["title"] == \
        "Çukurova'da Ana Ürün Koşullarında Bazı Tanelik Mısır Çeşitlerinin Verim Performansının Belirlenmesi"
    for key, p in research.items():
        assert p["title_verified"]["method"] in ("pdf", "crossref") and p["title_verified"]["source"].startswith("https://"), key
        assert "(" not in p["title"] or p["title"].count("(") == p["title"].count(")"), key


def test_render_and_parse_editor_verdicts():
    items = sa.select(POOLS, "2026-W50", size=5)[:4]
    body = sa.render("2026-W50", items)
    assert body.count("- [ ] Doğru") == 4 and "https://" in body
    blocks = body.split("### ")
    blocks[1] = blocks[1].replace("- [ ] Doğru", "- [x] Doğru")
    blocks[2] = blocks[2].replace("- [ ] Yanlış", "- [X] Yanlış") + "\nNot: birim TL/da değil TL/kg.\n"
    blocks[3] = blocks[3].replace("- [ ] Doğru", "- [x] Doğru").replace("- [ ] Yanlış", "- [x] Yanlış")  # iki kutu: sayılmaz
    verdicts = [v for _, _, v in sa.parse("### ".join(blocks))]
    assert verdicts == ["doğru", "yanlış", "yanıtsız", "yanıtsız"]
    assert sa.parse(body)[0][0] == items[0]["key"]


def OFFLINE(url):
    return 200, b"{}"  # testlerde ağ yok


class FakeIssues:
    def __init__(self, closed=()):
        self.closed, self.created = list(closed), []

    def audits(self, state):
        return self.closed + ([{"number": 9, "title": c[0], "body": c[1]} for c in self.created] if state == "all" else [])

    def ensure_label(self):
        pass

    def create(self, title, body):
        self.created.append((title, body))
        return {"number": 9}


def test_sync_creates_weekly_issue_once_and_records_closed(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import datetime, timezone
    from app.cost_discovery import DDL as CDDL
    path = tmp_path / "a.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(CDDL)
        db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, "
                   "status, first_seen, last_seen) VALUES ('https://a.gov.tr/x','TEPGE','Türkiye','wheat','total_cost','Maliyet',"
                   "'2025','9','TL/kg','s3','aday','t','t')")
    now = datetime(2026, 12, 8, tzinfo=timezone.utc)
    api = FakeIssues()
    assert sa.sync(api, path, now, opener=OFFLINE)["created"] == 9 and len(api.created) == 1
    assert sa.sync(api, path, now, opener=OFFLINE)["created"] is None  # aynı hafta ikinci issue açılmaz
    body = api.created[0][1].replace("- [ ] Doğru", "- [x] Doğru")
    api.closed = [{"number": 7, "title": "Örneklem denetimi: 2026-W49", "body": body}]
    assert sa.sync(api, path, now, opener=OFFLINE)["recorded"] == 1
    assert sa.sync(api, path, now, opener=OFFLINE)["recorded"] == 0  # kapanan issue bir kez işlenir
    with duckdb.connect(str(path)) as db:
        assert sa.accuracy(db) == (100.0, 1)


def test_turkish_render_and_names():
    items = [sa._item("cost_observations", "k1", f"{sa.tr('wheat')}, {sa.tr('total_cost')}, Türkiye, 2025: 9 TL/kg", ["https://a.gov.tr/x"]),
             sa._item("knowledge_entries", "k2", "Makale (özgün başlığıyla): «Wheat yield»", ["https://doi.org/x"])]
    body = sa.render("2026-W50", items)
    assert sa.FORMAT in body and "### 1. Maliyet adayı" in body and "buğday, toplam maliyet" in body
    assert "Neye bakılacak:" in body and "Bilimsel künye" in body and "`cost_observations`" not in body
    assert sa.tr("crop_yield") == "Bitkisel verim" and sa.tr("bilinmeyen") == "bilinmeyen"
    assert [k for k, _, _ in sa.parse(body)] == ["k1", "k2"]  # gizli anahtarlar korunur


def test_old_format_unanswered_issue_is_refreshed(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    from datetime import datetime, timezone
    from app.cost_discovery import DDL as CDDL
    path = tmp_path / "a.duckdb"
    with duckdb.connect(str(path)) as db:
        db.execute(CDDL)
        db.execute("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, "
                   "status, first_seen, last_seen) VALUES ('https://a.gov.tr/x','TEPGE','Türkiye','wheat','total_cost','Maliyet',"
                   "'2025','9','TL/kg','s3','aday','t','t')")

    class Api(FakeIssues):
        def __init__(self):
            super().__init__()
            self.open = [{"number": 135, "title": "Örneklem denetimi: 2026-W50", "body": "eski biçim\n- [ ] Doğru"}]
            self.updated = []

        def audits(self, state):
            return self.open if state in ("open", "all") else []

        def update(self, number, body):
            self.updated.append((number, body))
    api = Api()
    rep = sa.sync(api, path, datetime(2026, 12, 8, tzinfo=timezone.utc), opener=OFFLINE)
    assert rep["refreshed"] == 135 and sa.FORMAT in api.updated[0][1] and rep["created"] is None
    api.open[0]["body"] = "eski biçim\n- [x] Doğru"  # editör başlamışsa dokunulmaz
    api.updated.clear()
    sa.sync(api, path, datetime(2026, 12, 8, tzinfo=timezone.utc), opener=OFFLINE)
    assert api.updated == []


def test_notes_from_wrong_items():
    items = [sa._item("cost_observations", "a|wheat|m|2025|TL/kg", "x", []), sa._item("comparisons", "g|d", "y", [])]
    body = sa.render("2026-W50", items).replace("- [ ] Yanlış", "- [x] Yanlış\nbirim TL/da olmalı", 1)
    assert sa.notes(body) == {"a|wheat|m|2025|TL/kg": "birim TL/da olmalı"}
    assert "editör notu: birim TL/da olmalı" in sa.render_corrections([("2026-W50", "cost_observations", "a|wheat|m|2025|TL/kg", "birim TL/da olmalı")])


def test_verdicts_update_cost_status_and_target(tmp_path):
    """'Doğru' maliyet adayı onaylı, 'Yanlış' reddedildi; karşılaştırma 'Doğru' editör onaylı sayılır; künye sayılmaz."""
    duckdb = pytest.importorskip("duckdb")
    from datetime import date, datetime, timezone
    from app.cost_discovery import DDL as CDDL
    from app import target_progress as tp
    path = tmp_path / "a.duckdb"
    ins = ("INSERT INTO cost_observations (source, institution, region, product, item, label, period, value, unit, record, "
           "status, first_seen, last_seen) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)")
    with duckdb.connect(str(path)) as db:
        db.execute(CDDL)
        db.execute(ins, ["https://a.gov.tr/x", "TEPGE", "Türkiye", "wheat", "total_cost", "Maliyet", "2025", "9", "TL/kg", "s", "aday", "t", "t"])
        db.execute(ins, ["https://a.gov.tr/y", "TEPGE", "Türkiye", "maize", "price", "Fiyat", "2025", "11", "TL/kg", "s", "aday", "t", "t"])
    good = sa._item("cost_observations", "https://a.gov.tr/x|wheat|Maliyet|2025|TL/kg", "x", [])
    bad = sa._item("cost_observations", "https://a.gov.tr/y|maize|Fiyat|2025|TL/kg", "y", [])
    cmp_ = sa._item("comparisons", "6500564cb7308b64|d", "z", [])
    kun = sa._item("knowledge_entries", "research|doi:10.1/x", "k", [])
    body = sa.render("2026-W50", [good, bad, cmp_, kun])
    blocks = body.split("### ")
    blocks[1] = blocks[1].replace("- [ ] Doğru", "- [x] Doğru")
    blocks[2] = blocks[2].replace("- [ ] Yanlış", "- [x] Yanlış\nfiyat değil maliyet satırı")
    blocks[3] = blocks[3].replace("- [ ] Doğru", "- [x] Doğru")
    blocks[4] = blocks[4].replace("- [ ] Doğru", "- [x] Doğru")

    class Api(FakeIssues):
        def __init__(self):
            super().__init__(closed=[{"number": 135, "title": "Örneklem denetimi: 2026-W50", "body": "### ".join(blocks)}])
            self.corrections = []

        def upsert_corrections(self, text):
            self.corrections.append(text)
            return 200
    api = Api()
    rep = sa.sync(api, path, datetime(2026, 12, 8, tzinfo=timezone.utc), opener=OFFLINE)
    assert rep["recorded"] == 4 and rep["applied"] == 2 and rep["corrections_issue"] == 200
    assert "fiyat değil maliyet satırı" in api.corrections[0]
    with duckdb.connect(str(path)) as db:
        st = dict(db.execute("SELECT product, status FROM cost_observations").fetchall())
        assert st == {"wheat": "onaylı", "maize": "reddedildi"}
        m = tp.measure(db, date(2026, 12, 8))
    assert m["metrics"]["verified_records"] == 2  # onaylı maliyet + onaylı karşılaştırma; künye ve reddedilen sayılmaz
    assert m["status_counts"]["editör onaylı"] == 2 and m["metrics"]["contract_compliance"] == 100.0
