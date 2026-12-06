import pytest
from app.content_intake import screen,inspect_item

def test_screen():
    raw=('<html><title>Farm</title><main><script>secret fixture</script><article>'+('farm research data '*40)+'</article></main></html>').encode()
    r=screen(raw)
    assert r["word_count"]==120 and "secret" not in r["preview"]
    assert len(r["preview"].split())==20 and not r["publishable"]
def test_insufficient():
    with pytest.raises(ValueError):screen(b'<html><main>Short page</main></html>')
def test_external_host():
    with pytest.raises(ValueError):inspect_item({"url":"https://other.example/news"},{"name":"Fixture","homepage":"https://example.org"})
