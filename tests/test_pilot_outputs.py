import json
from app.pilot_outputs import run
def test_outputs(tmp_path):
    src={"status":"ok","url":"https://example.org","observations":[{"year":"2020","value":10},{"year":"2021","value":12}]}
    (tmp_path/"report.json").write_text(json.dumps({"sources":{"worldbank_fertilizer":src,"worldbank_agriculture":src}}))
    (tmp_path/"news-report.json").write_text(json.dumps({"candidates":[{"url":"https://example.org/a","title":"Test"}]}))
    assert run(tmp_path)["archived_news_versions"]==1
    assert run(tmp_path)["archived_news_versions"]==1
    assert (tmp_path/"worldbank_fertilizer.svg").exists()
