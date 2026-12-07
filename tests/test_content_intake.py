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

def test_screen_html_path_does_not_call_fallback():
    raw=('<html><title>Farm</title><article>'+('farm research data '*40)+'</article></html>').encode()
    def boom(_):raise AssertionError("fallback should not run")
    assert screen(raw,extractor=boom)["extractor"]=="html"
def test_screen_trafilatura_fallback_for_untagged_page():
    raw=('<html><title>Farm</title><div class="post"><p>'+('wheat yield trial '*40)+'</p></div></html>').encode()
    r=screen(raw,extractor=lambda html:" ".join(["wheat yield trial"]*40))
    assert (r["extractor"],r["word_count"])==("trafilatura",120) and not r["publishable"]
def test_screen_fallback_missing_or_short_still_rejects():
    raw=b'<html><div>Short page</div></html>'
    for fake in (lambda html:None,lambda html:"too short"):
        with pytest.raises(ValueError):screen(raw,extractor=fake)
