import json

from app.comparison import events as ev
from app.comparison.gaps import practice_gaps
from app.site_memory import similarity


def item(url, title, published="2026-12-05", summary=""):
    return {"url": url, "title": title, "summary": summary, "published": published, "publisher": url.split("/")[2], "region": "Avrupa"}


PRODUCTS = lambda it: {"wheat"} if "wheat" in it["title"].lower() or "trigo" in it["title"].lower() or "blé" in it["title"].lower() else set()
PUB = lambda u: u.split("/")[2]


def test_entities_multilingual():
    assert ev.countries("Brasil amplía crédito") == {"Brezilya"} and "AB" in ev.countries("La Unión Europea aprueba")
    assert ev.institutions("USDA and the EPA announce") == {"USDA", "EPA"}


def test_candidate_pairs_rules():
    a = item("https://a.example/1", "EU approves new wheat seed rules", "2026-12-05")
    b = item("https://b.example/2", "La Unión Europea aprueba nuevas normas de semillas de trigo", "2026-12-06")
    far = item("https://c.example/3", "EU wheat seed rules debate", "2026-11-20")
    same_pub = item("https://a.example/4", "EU wheat seed rules explained", "2026-12-05")
    other = item("https://d.example/5", "Wheat prices in Kansas", "2026-12-05")
    pairs = ev.candidate_pairs([a, b, far, same_pub, other], PRODUCTS, PUB, similarity)
    urls = {frozenset((x["url"], y["url"])) for x, y in pairs}
    assert frozenset((a["url"], b["url"])) in urls
    assert not any(far["url"] in p for p in urls) and frozenset((a["url"], same_pub["url"])) not in urls


def test_judge_uses_model_and_fails_safe():
    a, b = item("https://a.example/1", "x"), item("https://b.example/2", "y")
    seen = {}

    def router(payload, system=None, validate=None):
        seen["system"] = system
        out = json.dumps({"same": ["p0"]})
        assert validate(out) and not validate("nope")
        return out

    assert ev.judge([(a, b)], router)[0] == [(a["url"], b["url"])] and "SAME" in seen["system"]

    def broken(payload, system=None, validate=None):
        raise RuntimeError("Tüm sağlayıcılar başarısız")

    confirmed, method = ev.judge([(a, b)], broken)
    assert confirmed == [] and "alınamadı" in method
    assert ev.judge([], broken) == ([], "aday çift yok")


def test_confirmed_links_merge_development_across_languages():
    comps = [{"world_url": "https://a.example/1", "topic": "policy", "products": ["wheat"], "matches": []},
             {"world_url": "https://b.example/2", "topic": "policy", "products": ["wheat"], "matches": []}]
    cands = [item("https://a.example/1", "EU approves new wheat seed rules"),
             item("https://b.example/2", "La Unión Europea aprueba nuevas normas de semillas de trigo", "2026-12-06")]
    assert len(practice_gaps(comps, cands)) == 2
    merged = practice_gaps(comps, cands, [("https://a.example/1", "https://b.example/2")])
    assert len(merged) == 1 and merged[0]["evidence_domains"] == 2 and merged[0]["confidence"] == "orta"
