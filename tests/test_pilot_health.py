import json
from app.pilot_health import run
def test_health(tmp_path):
    reports={"report":{"sources":{"api":{"status":"ok","observations":[1]}}},"news-report":{"sources":[{"name":"feed","status":"failed"}]},"outputs-report":{"archived_news_versions":1,"charts":[1]},"discovery-report":{"sources":{"openverse":{"status":"ok","count":1,"candidates":[{"id":"a"}]}}}}
    for name,data in reports.items():(tmp_path/(name+".json")).write_text(json.dumps(data))
    assert run(tmp_path)["archived_discovery_versions"]=={"openverse":1}
    result=run(tmp_path)
    assert result["archived_discovery_versions"]=={"openverse":1}
    assert result["failed"]==["rss:feed"]
    assert not result["production_ready"] and not result["publish_enabled"]

def test_extended_archive(tmp_path):
    reports={"report":{"sources":{}},"news-report":{"sources":[]},"outputs-report":{"archived_news_versions":0,"charts":[]},"discovery-report":{"sources":{}},"extended-discovery":{"sources":{"europe_pmc":{"status":"ok","count":1,"candidates":[{"id":"paper-1"}]},"github_crawl":{"status":"failed","count":0}}}}
    for name,data in reports.items():(tmp_path/(name+".json")).write_text(json.dumps(data))
    result=run(tmp_path)
    assert result["archived_discovery_versions"]=={"europe_pmc":1}
    assert "github_crawl" in result["failed"]
    assert not result["publish_enabled"]
