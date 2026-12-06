import pytest
from app.web_pilot import parse,inspect
def test_parser():
    r=parse(b"<html><title>Farm</title><body><script>hidden words</script><p>Public data</p></body></html>")
    assert r["title"]=="Farm" and r["word_count"]==3
    assert not r["publishable"]
def test_allowlist():
    with pytest.raises(ValueError):inspect("https://example.org/")
    with pytest.raises(ValueError):parse(b"x"*2000001)
