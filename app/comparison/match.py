"""Conservative topic + product matching over supplied evidence; no absence claims."""
from app.consistency import open_archive_db
import json
import re
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit
from app.category_map import normalize, classify_topic
from app.site_memory import BASE, canonical, read_inventory

# Explicit multilingual aliases; expand only with tests.
PRODUCTS = {
    "wheat": ("buğday","wheat","trigo","blé","weizen","frumento"),
    "maize": ("mısır","maize","corn","milho","maïs","mais"),
    "cotton": ("pamuk","cotton","algodón","algodão","coton"),
    "soy": ("soya","soybean","soja"),
    "cattle": ("sığır","büyükbaş","cattle","bovine","ganado bovino","rind","bovins"),
    "dairy": ("süt","dairy","milk","leite","lait","milch","leche"),
    "sheep": ("koyun","sheep","ovinos","mouton","schaf"),
    "poultry": ("kanatlı","tavuk","poultry","chicken","aves","volaille"),
    "citrus": ("narenciye","citrus","cítricos","agrumes"),
    "rice": ("pirinç","çeltik","rice","arroz","riz"),
    "barley": ("arpa","barley","cebada","orge","gerste"),
    "sunflower": ("ayçiçeği","sunflower","girasol","tournesol"),
    # Çukurova priority products.
    "tomato": ("domates","tomato","tomate"),
    "pepper": ("biber","pepper","pimiento","pimentão","poivron","paprika"),
    "watermelon": ("karpuz","watermelon","sandía","melancia","pastèque","wassermelone"),
    "potato": ("patates","potato","patata","batata","pomme de terre","pommes de terre","kartoffel"),
    "peanut": ("yer fıstığı","yerfıstığı","peanut","groundnut","cacahuete","amendoim","arachide","erdnuss"),
    "olive": ("zeytin","zeytinyağı","olive","aceituna","azeitona","olivo","oliva"),
    "grape": ("üzüm","bağcılık","grape","uva","raisin","vigne","viticulture","viticultura","weintraube"),
    "banana": ("muz","banana","banane","plátano"),
    "avocado": ("avokado","avocado","aguacate","abacate"),
    "goat": ("keçi","goat","cabra","caprino","chèvre","ziege"),
    "honey": ("arıcılık","arı yetiştiriciliği","bal üretimi","bal üreticileri","honey","beekeeping","apicultura","apiculture","miel"),
    # Maliyet kaynaklarında (TEPGE ürün raporları, il maliyet çizelgeleri, DergiPark makaleleri) geçen ürünler.
    "chickpea": ("nohut","chickpea","chickpeas","garbanzo","pois chiche","kichererbse"),
    "lentil": ("mercimek","lentil","lentils","lenteja","lentille","linse"),
    "dry_bean": ("kuru fasulye","dry bean","dry beans","frijol","haricot sec"),
    "onion": ("soğan","kuru soğan","onion","onions","cebolla","oignon","zwiebel"),
    # "çay" tek başına dere/akarsu da demek: yalnızca çok sözcüklü adlar
    "tea": ("çay ürün","yaş çay","çay tarımı","çay üretimi","çay bitkisi","çay yaprağı","tea plantation","tea production","green tea leaf"),
    "hazelnut": ("fındık","hazelnut","hazelnuts","avellana","noisette","haselnuss"),
    "apricot": ("kayısı","apricot","apricots","albaricoque","abricot","aprikose"),
    "sugar_beet": ("şeker pancarı","sugar beet","sugar beets","remolacha azucarera","betterave sucrière","zuckerrübe"),
    "oats": ("yulaf","oats","avena","avoine","hafer"),
}
# AGROVOC (FAO çok dilli tarım sözlüğü, config/agrovoc_concepts.json) adları elle yazılmış adlara eklenir.
# Başlıkta başka anlama gelen ya da çok genel adlar dışlanır (yanlış eşleşme kanıt üretir):
AGROVOC_EXCLUDE = {
    "ekin",      # tr: her ekin, yalnızca buğday değil
    "bal",       # tr: "Bali" ve özel adlarla karışır; elle yazılmış "bal üretimi" vb. kalır
    "latte",     # it: kahve
    "avocat",    # fr: avukat
    "papa",      # es: Papa
    "reis",      # de pirinç; pt "krallar"
    "costero", "bellaco", "cambur", "manano", "plantino", "mirasol", "colorau", "grand soleil",  # genel sözcük/yerel ad
    # 10 Aralık 2026, 9 yeni kavram (nohut, mercimek, kuru fasulye, soğan, çay, fındık, kayısı, şeker pancarı, yulaf):
    "ceci",       # fr: "bu"
    "linse", "lentille",  # de/fr: optik mercek
    "damasco",    # pt/es: Şam
    "chabacano",  # es: Filipin kreol dili
    "tea", "te", "the", "cha", "tee",  # çay: fr "thé" → "the"; tek başına sağlık/içecek yazılarına taşar; elle yazılmış çok sözcüklü adlar kalır
}
AGROVOC_FILE = Path(__file__).resolve().parents[2] / "config/agrovoc_concepts.json"


def agrovoc(path=AGROVOC_FILE):
    """{ürün: (AGROVOC kimliği, (adlar...))}. Parantezli, rakamlı, 3 harften kısa ve dışlanan adlar alınmaz."""
    if not Path(path).exists():
        return {}
    out = {}
    for key, c in json.loads(Path(path).read_text(encoding="utf-8"))["concepts"].items():
        names = []
        for lang in c["labels"].values():
            for label in [lang.get("pref")] + list(lang.get("alt", [])):
                if not label or "(" in label or any(ch.isdigit() for ch in label):
                    continue
                n = normalize(label)
                if len(n) >= 3 and n not in AGROVOC_EXCLUDE and n not in names:
                    names.append(n)
        out[key] = (c["id"], tuple(names))
    return out


AGROVOC = agrovoc()
AGROVOC_IDS = {k: v[0] for k, v in AGROVOC.items()}
# Eşleştiricinin kullandığı adlar: elle yazılmış adlar önce, ardından AGROVOC adları.
ALIASES = {k: tuple(dict.fromkeys(PRODUCTS.get(k, ()) + AGROVOC.get(k, ("", ()))[1])) for k in dict.fromkeys([*PRODUCTS, *AGROVOC])}
SUFFIXES = ("","s","es","lar","ler","i","u","in","un","da","de","dan","den","lari","leri","inin","inde","unda","nin","nun")

def products(row):
    text=normalize(row.get("title") or row.get("baslik") or "")
    words=text.split()
    found=set()
    for key,aliases in ALIASES.items():
        for alias in aliases:
            parts=normalize(alias).split()
            if len(parts)>1:
                hit=bool(re.search(r"\b"+re.escape(" ".join(parts))+r"\b",text))
            else:
                p=parts[0]
                hit=any(w.startswith(p) and w[len(p):] in SUFFIXES for w in words)
            if hit:
                found.add(key)
                break
    return found

def verified_topic(row):
    if row.get("topic") and row.get("topic_reason") and "publisher_fallback" not in row["topic_reason"]:
        return row["topic"]
    result=classify_topic(row.get("title") or row.get("baslik") or "",row.get("summary",""))
    return result["topic"] if "publisher_fallback" not in result["topic_reason"] else None

def safe_url(url):
    try:
        p=urlsplit(url)
        return p.scheme=="https" and bool(p.hostname) and not p.username and not p.password
    except (ValueError,TypeError):
        return False

def turkey_index(turkey_sources=(), site_rows=(), previous_articles=()):
    """Türkiye satırlarının ürün ve konu sınıflaması bir kez hesaplanır: [(köken, satır, ürünler, konu)].
    match() her dünya haberi için bunu yeniden hesaplamaz (hazine büyüdükçe süre karesel artıyordu)."""
    out=[]
    for origin,rows in (("turkey_source",turkey_sources),("site_archive",site_rows),("previous_article",previous_articles)):
        for row in rows:
            if row.get("region",row.get("bolge"))!="Türkiye":
                continue
            subj=products(row)
            out.append((origin,row,subj,verified_topic(row) if subj else None))
    return out

def match(world, turkey_sources=(), site_rows=(), previous_articles=(), index=None):
    """Inputs are evidence candidates, not verified claims; all site rows need explicit region.
    index: turkey_index() çıktısı (verilmezse burada kurulur; sonuç aynıdır)."""
    topic=verified_topic(world)
    subjects=products(world)
    matches={}
    if index is None:
        index=turkey_index(turkey_sources,site_rows,previous_articles)
    for origin,row,row_products,row_topic in index:
            shared=subjects & row_products
            if not topic or topic!=row_topic or not shared:
                continue
            url=row.get("url")
            if not url and origin=="site_archive" and re.fullmatch(r"[a-z0-9-]+",row.get("id","")):
                url=BASE+"/yazi/"+row["id"]+".html"
            if not safe_url(url) or canonical(url)==canonical(world.get("url","")):
                continue
            key=canonical(url)
            if key not in matches:
                matches[key]={"url":url,"title":row.get("title") or row.get("baslik"),"origin":origin,"reason":{"topic":topic,"shared_products":sorted(shared)}}
    ordered=sorted(matches.values(),key=lambda m:(-len(m["reason"]["shared_products"]),m["url"]))
    return {"world_url":world.get("url"),"topic":topic,"products":sorted(subjects),
            "agrovoc":sorted(AGROVOC_IDS[s] for s in subjects if s in AGROVOC_IDS),"matches":ordered,
            "status":"Türkiye karşılığı bulundu" if ordered else "Türkiye karşılığı bulunamadı",
            "absence_signal_only":not bool(ordered),"publishable":False}

def archive_rows(db_path):
    """Read all stored evidence versions, newest sightings first; never mutate DuckDB."""
    import duckdb
    with open_archive_db(str(db_path),read_only=True) as db:
        if "intake_versions" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return []
        return [json.loads(r[0]) for r in db.execute("SELECT v.payload FROM intake_versions v LEFT JOIN (SELECT identity,digest,max(observed) AS latest FROM intake_sightings GROUP BY identity,digest) s ON v.identity=s.identity AND v.digest=s.digest ORDER BY s.latest DESC NULLS LAST,v.first_seen DESC,v.digest").fetchall()]

def run(output, archive_path=None):
    p=Path(output)
    intake=json.loads((p/"source-intake.json").read_text())
    inventory=read_inventory(p/"inventory.json") if (p/"inventory.json").exists() else []
    previous=archive_rows(archive_path) if archive_path else []
    index=turkey_index(intake["candidates"],inventory,previous)
    rows=[match(w,index=index) for w in intake["candidates"] if w["region"]!="Türkiye"]
    report={"matches":rows,"coverage":{"site_inventory":(p/"inventory.json").exists(),"previous_archive":archive_path is not None},"publish_enabled":False}
    world=[w for w in intake["candidates"] if w["region"]!="Türkiye"]
    report["funnel"]={"world_items":len(world),"with_topic":sum(1 for r in rows if r["topic"]),
                      "with_product":sum(1 for r in rows if r["products"]),
                      "topic_and_product":sum(1 for r in rows if r["topic"] and r["products"]),
                      "turkey_match":sum(1 for r in rows if r["matches"]),
                      "topics":{t:sum(1 for r in rows if r["topic"]==t) for t in sorted({r["topic"] for r in rows if r["topic"]})}}
    (p/"comparison-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({"funnel":report["funnel"]},ensure_ascii=False))
    return report

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--archive")
    args=parser.parse_args()
    run(args.output,args.archive)
