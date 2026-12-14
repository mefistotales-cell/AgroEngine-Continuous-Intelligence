"""AGROVOC kavram dosyasını üretir (yapay zekâ kullanmaz): config/agrovoc_concepts.json.

Her ürün anahtarı için AGROVOC (FAO çok dilli tarım sözlüğü) Skosmos REST API'sinde İngilizce tercihli adı tam
eşleşen kavram bulunur; kavramın tercihli ve diğer adları seçili dillerde alınır. Sonuç kaynak adresi ve çekim
tarihiyle yazılır. Eşleşme bulunamayan ürün "bulunamadı" olarak raporlanır, tahmin edilmez.

Kullanım: python scripts/agrovoc_build.py --out config/agrovoc_concepts.json
"""
import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://agrovoc.fao.org/browse/rest/v1"
LANGS = ("tr", "en", "es", "pt", "fr", "de", "it")
AGENT = "AgroEngine research (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
# Ürün anahtarı (app/comparison/match.py PRODUCTS) → AGROVOC'ta aranacak İngilizce tercihli adlar (sırayla).
TERMS = {
    "wheat": ["wheat"], "maize": ["maize"], "cotton": ["cotton"], "soy": ["soybeans", "soybean"],
    "cattle": ["cattle"], "dairy": ["milk"], "sheep": ["sheep"], "poultry": ["poultry"],
    "citrus": ["citrus fruits", "citrus"], "rice": ["rice"], "barley": ["barley"], "sunflower": ["sunflower", "sunflowers"],
    "tomato": ["tomatoes"], "pepper": ["sweet peppers", "chillies", "peppers"], "watermelon": ["watermelons"],
    "potato": ["potatoes"], "peanut": ["groundnuts"], "olive": ["olives"], "grape": ["grapes"],
    "banana": ["bananas"], "avocado": ["avocados"], "goat": ["goats"], "honey": ["honey"],
    "chickpea": ["chickpeas"], "lentil": ["lentils"], "dry_bean": ["dry beans", "beans"], "onion": ["onions"],
    "tea": ["tea"], "hazelnut": ["hazelnuts"], "apricot": ["apricots"], "sugar_beet": ["sugar beet"], "oats": ["oats"],
    # V7 maliyet listesi (config/v7_gelistirme.json maliyet_urunleri), 13 Aralık 2026. Bulunamayan terim not_found'a düşer.
    "silage_maize": ["silage maize", "forage maize", "fodder maize"], "cucumber": ["cucumbers"], "apple": ["apples"],
    "cherry": ["sweet cherries", "cherries"], "alfalfa": ["lucerne", "alfalfa"],
}


def get(path, params, opener=None):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params)
    if opener:
        return opener(url)
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read(5_000_000))
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def find(term, opener=None):
    """İngilizce tercihli adı tam eşleşen kavram adresi; yoksa None."""
    data = get("agrovoc/search", {"query": term, "lang": "en", "type": "skos:Concept"}, opener)
    for r in data.get("results", []):
        if (r.get("prefLabel") or "").strip().lower() == term.lower() and r.get("uri", "").startswith("http://aims.fao.org/aos/agrovoc/c_"):
            return r["uri"]
    return None


def labels(uri, opener=None):
    """Kavramın seçili dillerdeki tercihli ve diğer adları (Skosmos data, JSON-LD)."""
    data = get("agrovoc/data", {"uri": uri, "format": "application/ld+json"}, opener)
    node = next((n for n in data.get("graph", data.get("@graph", [])) if n.get("uri", n.get("@id")) == uri), None)
    out = {lang: {"pref": None, "alt": []} for lang in LANGS}
    if node is None:
        return out

    def values(v):
        return v if isinstance(v, list) else ([v] if v else [])
    for kind, field in (("pref", "prefLabel"), ("alt", "altLabel")):
        for v in values(node.get(field) or node.get("skos:" + field)):
            lang, text = v.get("lang") or v.get("@language"), (v.get("value") or v.get("@value") or "").strip()
            if lang in out and text:
                if kind == "pref":
                    out[lang]["pref"] = text
                elif text not in out[lang]["alt"]:
                    out[lang]["alt"].append(text)
    return out


def build(opener=None, today=None):
    concepts, missing = {}, []
    for key, terms in TERMS.items():
        uri = next((u for u in (find(t, opener) for t in terms) if u), None)
        if not uri:
            missing.append(key)
            continue
        concepts[key] = {"uri": uri, "id": uri.rsplit("/", 1)[1], "labels": labels(uri, opener)}
    return {
        "note": "AGROVOC (FAO) kavramları ve çok dilli adları. scripts/agrovoc_build.py ile üretilir; elle değiştirilmez. "
                "Eşleştirici bu adları elle yazılmış ürün adlarına ekler. Lisans: CC BY 4.0 (FAO).",
        "source": API, "license": "CC BY 4.0, FAO AGROVOC", "retrieved": today or datetime.now(timezone.utc).date().isoformat(),
        "languages": list(LANGS), "concepts": concepts, "not_found": missing,
    }


def main(argv=None):
    a = argparse.ArgumentParser(description="AGROVOC kavram dosyası üret")
    a.add_argument("--out", required=True)
    args = a.parse_args(argv)
    doc = build()
    text = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(json.dumps({"concepts": len(doc["concepts"]), "not_found": doc["not_found"]}, ensure_ascii=False))
    print("AGROVOC_FILE_BEGIN")
    print(text)
    print("AGROVOC_FILE_END")
    return 0 if doc["concepts"] else 1


if __name__ == "__main__":
    sys.exit(main())
