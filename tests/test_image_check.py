from app import image_check as ic
from app.comparison.draft_issues import image_lines

GOOD = {"id": "a1", "title": "Corn field in summer", "tags": [{"name": "maize"}], "license": "by", "license_version": "2.0",
        "license_url": "https://creativecommons.org/licenses/by/2.0/", "creator": "Ayşe", "attribution": "\"Corn\" by Ayşe is licensed under CC BY 2.0.",
        "foreign_landing_url": "https://www.flickr.com/photos/x/1", "provider": "flickr", "width": 2000, "mature": False}
TERMS = {"maize", "corn", "cornfield"}


def test_good_candidate_passes():
    r = ic.check(GOOD, GOOD, TERMS)
    assert r["status"] == "uygun aday" and r["reasons"] == [] and r["publishable"] is False
    assert r["label"] == ic.REPRESENTATIVE


def test_rejections():
    nc = GOOD | {"license": "by-nc"}
    assert "lisans uygun değil" in ic.check(nc, nc, TERMS)["reasons"][0]
    assert "arama ve ayrıntı lisansı farklı" in ic.check(GOOD | {"license": "cc0"}, GOOD, TERMS)["reasons"]
    no_attr = GOOD | {"attribution": None}
    assert any("atıf" in x for x in ic.check(no_attr, no_attr, TERMS)["reasons"])
    bad_url = GOOD | {"license_url": "https://example.org/license"}
    assert "lisans bağlantısı doğrulanamadı" in ic.check(bad_url, bad_url, TERMS)["reasons"]
    off = GOOD | {"title": "Sunset beach", "tags": []}
    assert any("bağlam uyumsuz" in x for x in ic.check(off, off, TERMS)["reasons"])
    mature = GOOD | {"mature": True}
    assert "uygunsuz içerik işaretli" in ic.check(mature, mature, TERMS)["reasons"]


def test_people_and_resolution_are_notes():
    rec = GOOD | {"title": "Farmer in corn field", "width": 640}
    r = ic.check(rec, rec, TERMS)
    assert r["status"] == "uygun aday"
    assert any("kişi" in n for n in r["notes"]) and any("çözünürlük" in n for n in r["notes"])


def test_query_from_subjects_and_topic():
    q, terms = ic.query_for({"subjects": ["maize"]})
    assert q == "maize field" and "corn" in terms
    q, terms = ic.query_for({"topic": "livestock"})
    assert q == "livestock farm" and terms == {"livestock"}


def test_run_annotates_drafts_without_download(tmp_path):
    import json
    (tmp_path / "drafts").mkdir()
    (tmp_path / "gaps-report.json").write_text(json.dumps({"gaps": [{"id": "6eb8f8b6d6911011", "subjects": ["maize"]}]}))
    (tmp_path / "drafts" / "6eb8f8b6d6911011.json").write_text(json.dumps({"brief": {}, "draft": {}}))
    calls = []

    def fetch(url, params=None):
        calls.append(url)
        return {"results": [GOOD]} if params else GOOD

    out = ic.run(tmp_path, fetch, pause=0)
    assert out["downloads"] == 0 and out["publish_enabled"] is False
    assert all(u.startswith(ic.API) for u in calls)
    doc = json.loads((tmp_path / "drafts" / "6eb8f8b6d6911011.json").read_text())
    assert doc["images"][0]["id"] == "a1"
    lines = image_lines(doc["images"])
    assert "flickr.com" in lines[1] and "CC BY 2.0" in lines[1]
