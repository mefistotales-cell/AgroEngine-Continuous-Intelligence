"""Hafıza için çok dilli AGROVOC sözlüğü üretir (yapay zekâ kullanmaz): config/agrovoc_hafiza.json.

`app.hafiza` sorguyu bu sözlükle genişletir: bir kavramın herhangi bir dildeki adı, o kavramın bütün dillerdeki adlarıyla
aranır ("pamuk" → cotton, algodón, algodão, Baumwolle, coton, cotone, katoen, bawełna, ...). Kaynak FAO AGROVOC
(Skosmos REST, CC BY 4.0). Ürün kavramları `scripts/agrovoc_build.py` ile aynıdır; buna konu kavramları (sulama, yem,
gübre, kuraklık, hastalık, verim, maliyet ...) eklenir. Karşılaştırma eşleştiricisinin kullandığı
config/agrovoc_concepts.json DEĞİŞMEZ (ayrı dosya). Bulunamayan kavram ve dil tahmin edilmez, raporlanır.

Kullanım: python scripts/agrovoc_hafiza_build.py --out config/agrovoc_hafiza.json
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import agrovoc_build as ab  # noqa: E402

# Sunucunun okuduğu 17 dil (21 Aralık 2026 ölçümü) + AGROVOC'un kapsadığı başlıca diller.
DILLER = ("tr", "en", "es", "pt", "de", "fr", "it", "nl", "pl", "da", "el", "nb", "sv", "fi", "ja", "zh", "ru",
          "ar", "fa", "uk", "ro", "hu", "cs", "sk", "bg", "sr", "ko", "hi", "th", "vi")

# Konu kavramları: anahtar → AGROVOC'ta aranacak İngilizce tercihli adlar (sırayla; ilk tam eşleşen alınır).
KONULAR = {
    "irrigation": ["irrigation"], "drip_irrigation": ["drip irrigation", "trickle irrigation"],
    "water_use_efficiency": ["water use efficiency"], "fertilizers": ["fertilizers"], "feeds": ["feeds"],
    "rations": ["rations"], "forage": ["forage"], "silage": ["silage"], "pastures": ["pastures"],
    "greenhouses": ["greenhouses"], "drought": ["drought"], "salinity": ["salinity", "soil salinity"],
    "plant_diseases": ["plant diseases"], "pests": ["pests"], "biological_control": ["biological control"],
    "yields": ["yields"], "production_costs": ["production costs"], "prices": ["prices"], "soil": ["soil"],
    "seeds": ["seeds"], "plant_breeding": ["plant breeding"], "milk": ["milk"], "dairy_cattle": ["dairy cattle"],
    "beef_cattle": ["beef cattle"], "broiler_chickens": ["broiler chickens", "broilers"], "eggs": ["eggs"],
    "honey_bees": ["honey bees"], "aquaculture": ["aquaculture"], "climate_change": ["climate change"],
    "frost": ["frost"], "heat_stress": ["heat stress"], "agricultural_machinery": ["agricultural machinery"],
    "drones": ["unmanned aerial vehicles", "drones"], "remote_sensing": ["remote sensing"], "sensors": ["sensors"],
    "artificial_intelligence": ["artificial intelligence"], "robots": ["robots"], "organic_farming": ["organic farming"],
    "food_consumption": ["food consumption"], "exports": ["exports"], "imports": ["imports"],
    "crop_rotation": ["crop rotation"], "mulching": ["mulching"], "precision_agriculture": ["precision agriculture"],
    "livestock": ["livestock"], "animal_feeding": ["animal feeding"], "animal_diseases": ["animal diseases"],
    "animal_welfare": ["animal welfare"], "veterinary_medicine": ["veterinary medicine"],
    "food_security": ["food security"], "agricultural_policies": ["agricultural policies"],
}


def build(opener=None, today=None):
    ab.LANGS = DILLER  # ab.labels yalnız ab.LANGS içindeki dilleri alır
    terimler = {**ab.TERMS, **KONULAR}
    kavramlar, bulunamayan = {}, []
    for anahtar, adlar in terimler.items():
        uri = next((u for u in (ab.find(t, opener) for t in adlar) if u), None)
        if not uri:
            bulunamayan.append(anahtar)
            continue
        kavramlar[anahtar] = {"uri": uri, "id": uri.rsplit("/", 1)[1], "labels": ab.labels(uri, opener)}
    kapsam = {d: sum(1 for k in kavramlar.values() if k["labels"][d]["pref"]) for d in DILLER}
    return {
        "note": "Hafıza (app/hafiza.py) sorgu genişletme sözlüğü. scripts/agrovoc_hafiza_build.py ile üretilir; elle "
                "değiştirilmez. Karşılaştırma eşleştiricisi bu dosyayı kullanmaz. Lisans: CC BY 4.0 (FAO AGROVOC).",
        "source": ab.API, "license": "CC BY 4.0, FAO AGROVOC",
        "retrieved": today or datetime.now(timezone.utc).date().isoformat(),
        "languages": list(DILLER), "dil_kapsami": kapsam, "concepts": kavramlar, "not_found": bulunamayan,
    }


def main(argv=None):
    a = argparse.ArgumentParser(description="Hafıza için çok dilli AGROVOC sözlüğü üret")
    a.add_argument("--out", required=True)
    args = a.parse_args(argv)
    doc = build()
    Path(args.out).write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"kavram": len(doc["concepts"]), "bulunamayan": doc["not_found"], "dil_kapsami": doc["dil_kapsami"]},
                     ensure_ascii=False))
    return 0 if doc["concepts"] else 1


if __name__ == "__main__":
    sys.exit(main())
