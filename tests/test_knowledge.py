import json

import pytest

from app import knowledge as k


def test_entry_requires_fields_and_sources():
    with pytest.raises(ValueError):
        k.entry("technology", "x", {"name": "Damla sulama"}, ["https://a.example/1"])  # eksik alan
    with pytest.raises(ValueError):
        k.entry("research", "x", {"title": "t", "subjects": ["wheat"], "finding": "f", "location": "l", "design": "d"})
    with pytest.raises(ValueError):
        k.entry("investment", "x", {"name": "n", "country": "TR", "outcome": "harika", "lessons": "l"}, ["https://a.example"])
    with pytest.raises(ValueError):
        k.entry("unknown", "x", {})
    ok = k.entry("source_reliability", "s|2026-12-06", {"source": "s", "observed": "2026-12-06"})
    assert ok["sources"] == [] and ok["origin"] == "system"


def test_versions_change_only_when_content_changes():
    a = k.entry("production_cost", "bugday-adana-2025", {"subject": "wheat", "region": "Adana", "period": "2025",
                                                          "value": "100", "unit": "TL/da", "currency": "TRY"}, ["https://a.example"])
    b = k.entry("production_cost", "bugday-adana-2025", dict(a["payload"]), ["https://a.example"])
    c = k.entry("production_cost", "bugday-adana-2025", dict(a["payload"], value="120"), ["https://a.example"])
    assert a["digest"] == b["digest"] != c["digest"]


def test_curated_seed_is_valid_and_sourced():
    entries = k.from_curated("config/knowledge_entries.json")
    assert len(entries) >= 5 and all(e["sources"] for e in entries)
    assert {e["kind"] for e in entries} == {"research"}


def test_feeds_from_pipeline_outputs(tmp_path):
    gaps = {"gaps": [{"id": "g1", "title": "Buğday verimi geride", "type": "indicator_behind", "subjects": ["wheat"],
                      "evidence": ["https://www.fao.org/a", "https://arastirma.tarimorman.gov.tr/b"],
                      "turkey_corroboration": [{"source": "https://arastirma.tarimorman.gov.tr/b", "consistency": "tutarlı"}]}]}
    cards = {"cards": [{"gap_id": "g1", "status": "taslak_öneri", "gap_title": "Buğday", "what": "w", "who": ["TAGEM"],
                        "pilot": {"success_target": {"target": "3691.7"}}}]}
    intake = {"sources": [{"name": "TEPGE", "status": "ok", "items": [1, 2]}, {"name": "X", "status": "failed", "items": []}]}
    rev = tmp_path / "rev"
    rev.mkdir()
    (rev / "g1.json").write_text(json.dumps({"review_status": "reviewed", "sources": [{"url": "https://www.fao.org/a", "excerpt": "e"}]}))
    (rev / "g2.json").write_text(json.dumps({"review_status": "prepared", "sources": []}))
    kinds = [e["kind"] for e in k.from_gaps(gaps) + k.from_cards(cards) + k.from_sources(intake, gaps, "2026-12-06")
             + k.from_reviewed(rev)]
    assert kinds.count("institutional_gap") == 1 and kinds.count("recommendation_outcome") == 1
    assert kinds.count("source_reliability") == 3 and kinds.count("editor_correction") == 1


def test_context_selects_related_history_and_track_record():
    entries = [
        {"kind": "research", "key": "r1", "payload": {"subjects": ["wheat"], "title": "t"}, "sources": ["https://a"], "recorded": "2026-12-01"},
        {"kind": "research", "key": "r2", "payload": {"subjects": ["cotton"]}, "sources": [], "recorded": "2026-12-01"},
        {"kind": "recommendation_outcome", "key": "g1", "payload": {"subject": "wheat", "outcome": "başarısız"}, "sources": [], "recorded": "2026-12-02"},
        {"kind": "source_reliability", "key": "p|1", "payload": {"source": "tarimorman.gov.tr", "consistency": {"tutarlı": 2}}, "sources": [], "recorded": "2026-12-01"},
        {"kind": "source_reliability", "key": "p|2", "payload": {"source": "tarimorman.gov.tr", "consistency": {"tutarlı": 1, "tutarsız": 1}}, "sources": [], "recorded": "2026-12-02"},
    ]
    ctx = k.context(entries, ["wheat"], {"tarimorman.gov.tr"})
    assert [r["kind"] for r in ctx["related"]] == ["öneri ve sonucu", "araştırma / saha denemesi"]
    assert ctx["source_track_record"] == {"tarimorman.gov.tr": {"tutarlı": 3, "tutarsız": 1}}


def test_store_appends_versions_and_latest(tmp_path):
    pytest.importorskip("duckdb")
    db = tmp_path / "r.duckdb"
    base = k.from_curated("config/knowledge_entries.json")
    first = k.store(db, base, "2026-12-06")
    again = k.store(db, base, "2026-12-07")
    assert first["added_versions"] == len(base) and again["added_versions"] == 0
    changed = dict(base[0], payload=dict(base[0]["payload"], finding="güncellendi"))
    changed = k.entry(changed["kind"], changed["key"], changed["payload"], changed["sources"])
    assert k.store(db, [changed], "2026-12-08")["added_versions"] == 1
    latest = {e["key"]: e for e in k.latest(db)}
    assert latest[changed["key"]]["payload"]["finding"] == "güncellendi" and len(latest) == len(base)


def test_every_agri_news_item_becomes_themed_development():
    intake = {"candidates": [
        {"url": "https://a.example/1", "title": "New wheat harvesting machinery cuts losses", "region": "ABD", "publisher": "A"},
        {"url": "https://b.example/2", "title": "Süt sığırcılığında yem fiyatları ve kredi faizleri", "region": "Türkiye", "publisher": "B"},
        {"url": "http://insecure.example/3", "title": "x", "region": "ABD"}]}
    comparison = {"matches": [{"world_url": "https://a.example/1", "matches": []}]}
    dev = {e["key"]: e for e in k.from_intake(intake, comparison)}
    assert set(dev) == {"https://a.example/1", "https://b.example/2"}
    w = dev["https://a.example/1"]["payload"]
    assert "hububat" in w["themes"] and "wheat" in w["subjects"] and w["turkey_counterpart"] == "bulunamadı"
    t = dev["https://b.example/2"]["payload"]
    assert "hayvancılık" in t["themes"] and "turkey_counterpart" not in t
    assert dev["https://a.example/1"]["sources"] == ["https://a.example/1"]


def test_scientific_papers_become_research_citations():
    from app.knowledge import from_science
    gap = {"id": "g1", "subjects": ["wheat"], "agrovoc": ["c_8373"], "scientific_evidence": [
        {"doi": "10.1/x", "url": "https://doi.org/10.1/x", "title": "Zinc wheat trial", "venue": "Field Crops Research", "year": 2023}]}
    entries = from_science({"gaps": [gap, {"id": "g2", "scientific_evidence": [{"doi": "10.1/y", "title": None, "url": None}]}]})
    assert len(entries) == 1
    e = entries[0]
    assert e["kind"] == "research" and e["sources"] == ["https://doi.org/10.1/x"] and e["origin"] == "science"
    assert e["payload"]["verification"] == "künye" and e["payload"]["agrovoc"] == ["c_8373"] and "okunmadı" in e["payload"]["finding"]


def test_crossref_authors_complete_research_citation():
    """Crossref'te doğrulanan yazarlar kayda girer: yazar + dergi tam atıftır; yazarsız kayıt eksik künye kalır (kural gevşemez)."""
    from app.knowledge import from_science
    from app.kayit import kunye_durumu
    paper = {"doi": "10.1/x", "url": "https://doi.org/10.1/x", "title": "Zinc wheat trial", "venue": "Field Crops Research",
             "year": 2023}
    full, bare = (from_science({"gaps": [{"id": "g1", "subjects": ["wheat"], "scientific_evidence": [p]}]})[0]
                  for p in ({**paper, "authors": ["Yılmaz, Ayşe"]}, paper))
    assert full["payload"]["authors"] == ["Yılmaz, Ayşe"]
    assert kunye_durumu("research", full["payload"], full["sources"]) == (True, [])
    assert bare["payload"]["authors"] == []
    assert kunye_durumu("research", bare["payload"], bare["sources"]) == (False, ["atıf"])


def test_agtech_cards_reach_shared_archive_once_and_never_block(tmp_path, monkeypatch):
    """Teknoloji pilot kartları bilgi adımıyla hazineye girer, tam künyedir; tekrar çalışmada yeni sürüm yok; kart hatası adımı durdurmaz."""
    pytest.importorskip("duckdb")
    import duckdb
    from app import knowledge as kn
    from app.kayit import kunye_sayimi
    out = tmp_path / "out"
    out.mkdir()
    db = tmp_path / "research.duckdb"
    first = kn.run(out, db, curated=None, reviewed=None, day="2026-12-10")
    assert first["by_kind"]["teknoloji"]["subjects"] == 20
    with duckdb.connect(str(db), read_only=True) as c:
        assert kunye_sayimi(c)["technology"] == {"sayılan": 20, "eksik künye": 0, "eksik nedenleri": {}}
    assert kn.run(out, db, curated=None, reviewed=None, day="2026-12-11")["added_versions"] == 0
    import app.agtech
    monkeypatch.setattr(app.agtech, "cards", lambda: (_ for _ in ()).throw(ValueError("bozuk veri")))
    assert kn.from_agtech() == []


def _closure(gap="bil-10", status="devam_ediyor", by="", result="otomatik_kontrol_gecti", cls="bilimsel_deney", **kw):
    return {"gap_id": gap, "status": status, "evidence_class": cls, "engine": "science_fulltext",
            "verification": {"result": result, "method": "tam metin bölümleri", **({"by": by} if by else {})},
            "sources": ["https://europepmc.org/article/PMC/PMC1"], **kw}


def test_gap_closure_rules_engine_cannot_close_alone():
    ok, rej = k.from_closures({"closures": [
        _closure(),                                                       # motor: kısmi, kabul
        _closure(status="kapandi"),                                       # motor kendi başına kapatamaz
        _closure(status="kapandi", by="claude", result="dogrulandi"),     # yapay zekâ doğrulayan sayılmaz
        _closure(gap="xx-99"),                                            # envanterde yok
        _closure(gap="eko-01", status="kapandi", by="Editör", result="dogrulandi", cls="tahmin"),  # sınıf uymuyor
        {**_closure(), "sources": []},                                    # kanıt bağlantısı yok
    ]})
    assert [e["key"] for e in ok] == ["bil-10"]
    assert len(rej) == 5 and all(r["neden"] for r in rej)
    ok, rej = k.from_closures({"closures": [_closure(status="kapandi", by="Editör", result="dogrulandi")]})
    assert ok and not rej


def test_coverage_and_queue_follow_inventory_and_versions(tmp_path):
    inv = k.inventory()
    db = tmp_path / "r.duckdb"
    assert k.queue(inv)[0]["oncelik"] == "P0" and k.queue(inv)[0]["hazine"] == "ekonomi"
    base = k.coverage(inv)
    assert base["durum"]["kapandi"] == 0 and base["eksik"] == len(k.queue(inv))
    k.store(db, k.from_closures({"closures": [_closure()]})[0], "2026-12-10")
    k.store(db, k.from_closures({"closures": [_closure(status="kapandi", by="Editör", result="dogrulandi")]})[0], "2026-12-11")
    last = k.latest(db, ["gap_closure"])
    cov = k.coverage(inv, last)
    assert cov["durum"]["kapandi"] == 1 and cov["hazineler"]["bilim"]["kapanislar"][0]["kanit"]
    assert "bil-10" not in {g["id"] for g in k.queue(inv, last)}
    import duckdb
    with duckdb.connect(str(db)) as c:  # eski sürüm silinmedi
        assert c.execute("SELECT count(*) FROM knowledge_entries WHERE kind='gap_closure'").fetchone()[0] == 2


def test_run_writes_coverage_and_rejects_without_failing(tmp_path, monkeypatch):
    out = tmp_path / "out"
    out.mkdir()
    (out / "gap-closures.json").write_text(json.dumps({"closures": [_closure(), _closure(status="kapandi")]}))
    monkeypatch.setattr(k, "from_agtech", lambda: [])
    monkeypatch.setattr(k, "from_feed", lambda *a: [])
    k.run(out, tmp_path / "r.duckdb", curated=None, reviewed=None, day="2026-12-10")
    cov = json.loads((out / "bilgi-kapsami.json").read_text())
    assert cov["hazineler"]["bilim"]["kapanislar"] and len(cov["reddedilen_kapanislar"]) == 1
    assert json.loads((out / "eksik-sirasi.json").read_text())[0]["oncelik"] == "P0"


def test_engine_closures_never_raise_status_and_need_reviewed_fulltext():
    inv = k.inventory()
    ents = [{"key": "doi:10.1/a|yem-06", "payload": {"science_level": "B2"}, "sources": ["https://doi.org/10.1/a"]},
            {"key": "doi:10.1/b|yem-06", "payload": {"science_level": "B1"}, "sources": ["https://doi.org/10.1/b"]},
            {"key": "doi:10.1/c|eko-01", "payload": {"science_level": "B1"}, "sources": ["https://doi.org/10.1/c"]},
            {"key": "doi:10.1/d|bil-10", "payload": {"science_level": "B3"}, "sources": ["https://doi.org/10.1/d"]}]
    c = {x["gap_id"]: x for x in k.closures_from_research(ents, inv)["closures"]}
    assert set(c) == {"yem-06", "bil-10"}            # yalnız künyesi olan (B1) sayılmaz
    assert c["yem-06"]["status"] == "devam_ediyor"     # başlanmadı → devam ediyor, kısmi değil
    assert c["bil-10"]["status"] == "kismi"            # envanterde zaten kısmi: düşürülmez, yükseltilmez
    assert c["yem-06"]["sources"] == ["https://doi.org/10.1/a"]
    ok, rej = k.from_closures({"closures": list(c.values())}, inv)
    assert {e["key"] for e in ok} == {"yem-06", "bil-10"} and not rej
    ok, rej = k.from_closures({"closures": [{**c["yem-06"], "status": "kismi"}]}, inv)
    assert not ok and rej  # motor başlanmamış eksiği 'kismi'ye çıkaramaz


def test_research_requests_follow_priority_and_skip_closed():
    inv = k.inventory()
    r = k.research_requests(inv)
    ids = [x["gap_id"] for x in r["requests"]]
    order = {g["id"]: i for i, g in enumerate(k.queue(inv))}
    assert ids == sorted(ids, key=order.get) and ids[0].startswith("eko-")
    assert all(x["affiliation"] == ["Turkey", "Türkiye"] and x["query"] for x in r["requests"])
    assert set(ids).isdisjoint(r["sorgusuz"])
    closed = [{"key": ids[0], "payload": {"status": "kapandi"}}]
    assert ids[0] not in [x["gap_id"] for x in k.research_requests(inv, closed)["requests"]]


def test_editor_withdrawal_hides_record_keeps_history_and_blocks_reentry(tmp_path):
    """Editör kararı (11 Aralık 2026): diş hekimliği ve insan tıbbı makaleleri hazineden geri çekilir.
    Kayıt silinmez; geri çekme bir sürümdür. Okuyucular görmez, aynı kayıt tekrar gelirse yazılmaz."""
    duckdb = pytest.importorskip("duckdb")
    db, karar = tmp_path / "r.duckdb", tmp_path / "geri.json"
    gap = {"id": "bil-07", "subjects": ["genel"], "scientific_evidence": [
        {"doi": "10.1186/dis", "url": "https://doi.org/10.1186/dis", "title": "Root canal irrigation", "venue": "BMC Oral Health", "year": 2026},
        {"doi": "10.1/tarla", "url": "https://doi.org/10.1/tarla", "title": "Drip irrigation of maize", "venue": "Field Crops", "year": 2025}]}
    k.store(db, k.from_science({"gaps": [gap]}), "2026-12-10")
    karar.write_text(json.dumps({"aciklama": "x", "kayitlar": [
        {"kind": "research", "key": "doi:10.1186/dis|bil-07", "neden": "tarım dışı: diş hekimliği", "kanit": "Crossref",
         "karar": {"editor": "editör", "tarih": "2026-12-11", "yer": "test"}}]}))
    tomb = k.from_withdrawals(db, karar)
    assert len(tomb) == 1 and tomb[0]["payload"]["geri_cekildi"] and tomb[0]["origin"] == "science"
    k.store(db, tomb, "2026-12-11")
    assert [e["key"] for e in k.latest(db, ["research"])] == ["doi:10.1/tarla|bil-07"]
    assert len(k.latest(db, ["research"], include_withdrawn=True)) == 2
    with duckdb.connect(str(db), read_only=True) as c:  # eski sürüm silinmedi
        assert c.execute("SELECT count(*) FROM knowledge_entries WHERE key = 'doi:10.1186/dis|bil-07'").fetchone()[0] == 2
    assert k.from_withdrawals(db, karar) == []  # ikinci çalışmada yeni sürüm yok
    # doğrudan SQL ile en son sürümü okuyan denetim de görmez
    with duckdb.connect(str(db), read_only=True) as c:
        anahtarlar = [r[1] for r in c.execute(
            "SELECT kind, key FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, "
            "TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries) "
            "WHERE rn = 1 AND COALESCE(payload->>'geri_cekildi', '') <> 'true'").fetchall()]
    assert anahtarlar == ["doi:10.1/tarla|bil-07"]


def test_withdrawal_config_cites_editor_decision_and_existing_keys_format():
    kararlar = k.geri_cekilenler()
    assert kararlar, "geri çekme kaydı boş"
    for (kind, key), r in kararlar.items():
        assert r["karar"]["editor"]
        if kind == "market_price":  # borsa fiyatları Çukurova Defteri deposuna taşındı
            assert r["neden"].startswith("kapsam dışı") and key in r["kanit"] and "yayin/veri/pazar/" in r["kanit"]
            continue
        assert kind == "research" and key.startswith("doi:" + r["doi"] + "|") and r["neden"].startswith("tarım dışı")


def test_bil07_query_excludes_dental_and_clinical_terms():
    """Kök neden: 'irrigation' diş hekimliğinde kök kanalı yıkamasıdır; sorgu tıbbi terimleri dışlar."""
    def bul(o):
        if isinstance(o, dict):
            if o.get("id") == "bil-07":
                return o
            o = list(o.values())
        if isinstance(o, list):
            return next((x for x in map(bul, o) if x), None)
        return None
    with open("config/bilgi_hazinesi_eksikleri.json") as f:
        sorgu = bul(json.load(f))["arama"]["sorgu"]
    assert "NOT (dental" in sorgu and '"root canal"' in sorgu and "surgery" in sorgu


def test_surumler_v7_alanlari_ayni_icerik_surum_acmaz_degisen_acar(tmp_path):
    """V7 §9 / CLC Aşama 3: sürüm görünümü mevcut tablodan türetilir; aynı bilgi yeni sürüm açmaz, değişen açar."""
    pytest.importorskip("duckdb")
    db = tmp_path / "r.duckdb"
    p = {"subject": "wheat", "region": "Adana", "period": "2025", "value": "100", "unit": "TL/da", "currency": "TRY"}
    a = k.entry("production_cost", "bugday-adana-2025", p, ["https://a.example"])
    k.store(db, [a], "2026-01-10")
    assert k.store(db, [k.entry("production_cost", "bugday-adana-2025", dict(p), ["https://a.example"])],
                   "2026-03-01")["added_versions"] == 0
    b = k.entry("production_cost", "bugday-adana-2025", dict(p, value="120", revision=1), ["https://a.example"])
    assert k.store(db, [b], "2026-06-01")["added_versions"] == 1
    v1, v2 = k.surumler(db, key="bugday-adana-2025")
    assert (v1["version"], v2["version"]) == (1, 2)
    assert v1["knowledge_id"] == v2["knowledge_id"] == "production_cost:bugday-adana-2025"
    assert v1["content_hash"] == a["digest"] and v2["previous_version_id"] == a["digest"] and v1["previous_version_id"] is None
    assert (v1["valid_from"], v1["valid_until"], v1["status"]) == ("2026-01-10", "2026-06-01", "yerine_gecildi")
    assert (v2["valid_until"], v2["status"]) == (None, "gecerli")
    assert v1["next_review_at"] is None and v2["next_review_at"] == "2027-06-01"  # üretim maliyeti: 365 gün
    assert v2["confidence_score"] is None  # kayıt taşımıyorsa uydurulmaz
    assert [v["key"] for v in k.gozden_gecirilecekler(db, "2027-06-01")] == ["bugday-adana-2025"]
    assert k.gozden_gecirilecekler(db, "2027-05-31") == []
    assert k.surumler(tmp_path / "yok.duckdb") == []
