from app.comparison.match import match, run
from app.research_memory import store
import json

def row(title,url,region="Türkiye",topic="market"):
    return dict(title=title,url=url,region=region,topic=topic,topic_reason=["price"],published="2026-12-06")

def test_multilingual_same_topic_and_product():
    world=row("Wheat prices","https://world.example/w","Avrupa")
    good=row("Buğday fiyatları","https://tr.example/w")
    wrong=row("Mısır fiyatları","https://tr.example/m")
    other=row("Buğday üretimi","https://tr.example/p",topic="production")
    result=match(world,[good,wrong,other])
    assert [r["url"] for r in result["matches"]]==[good["url"]]
    assert result["matches"][0]["reason"]=={"topic":"market","shared_products":["wheat"]}
    assert result["publishable"] is False

def test_no_match_not_absence_proof():
    world=row("Wheat prices","https://world.example/w","Avrupa")
    unknown=row("Buğday fiyatları","https://tr.example/w",region="unknown")
    result=match(world,[unknown])
    assert result["status"]=="Türkiye karşılığı bulunamadı" and result["absence_signal_only"]

def test_archive_and_site_deduplication():
    world=row("Wheat prices","https://world.example/w","Avrupa")
    tr=row("Buğday fiyatları","https://tr.example/w")
    site=dict(id="bugday",baslik="Buğday fiyatları",region="Türkiye",topic="market",topic_reason=["fiyat"])
    result=match(world,[tr],[site],[dict(tr,url=tr["url"]+"?utm_source=x")])
    assert len(result["matches"])==2
    assert {r["origin"] for r in result["matches"]}=={"turkey_source","site_archive"}

def test_read_only_archive_run(tmp_path):
    world=row("Wheat prices","https://world.example/w","Avrupa")
    tr=row("Buğday fiyatları","https://tr.example/w")
    db=tmp_path/"research.duckdb"
    store(db,[tr],"2026-12-06")
    before=db.read_bytes()
    (tmp_path/"source-intake.json").write_text(json.dumps({"candidates":[world]}))
    report=run(tmp_path,db)
    assert report["matches"][0]["matches"][0]["origin"]=="previous_article"
    assert db.read_bytes()==before
    assert report["publish_enabled"] is False

def test_cukurova_products_turkish_inflections():
    from app.comparison.match import products
    cases={
        "Domates fiyatları düştü":"tomato","Biberde hastalık":"pepper","Karpuzun ihracatı":"watermelon",
        "Patates stokları":"potato","Yer fıstığı hasadı başladı":"peanut","Zeytinyağı ihracatı":"olive",
        "Zeytin rekoltesi":"olive","Üzüm bağlarında don":"grape","Muz üreticileri":"banana",
        "Avokado bahçeleri":"avocado","Keçi sütü":"goat","Arıcılık desteği":"honey",
    }
    for title,key in cases.items():
        assert key in products({"title":title}),title

def test_cukurova_products_multilingual():
    from app.comparison.match import products
    for title,key in {"Tomato prices fall":"tomato","Precio de la sandía":"watermelon","Kartoffel Ernte":"potato",
                      "Peanut exports":"peanut","Olive oil output":"olive","Récolte de pommes de terre":"potato",
                      "Banana growers":"banana","Goat milk":"goat","Honey imports":"honey","Viticulture et climat":"grape"}.items():
        assert key in products({"title":title}),title

def test_cukurova_products_avoid_false_positives():
    from app.comparison.match import products
    for title in ("Muzaffer Bey açıklama yaptı","Bali tatili","Biberon fiyatları","Patatesçi zinciri büyüdü","Balıkçılık sezonu açıldı"):
        found=products({"title":title})
        assert not ({"banana","honey","pepper"} & found),(title,found)

def test_world_tomato_matches_turkey_tomato():
    world=row("Tomato prices","https://world.example/t","Avrupa")
    tr=row("Domates fiyatları","https://tr.example/t")
    result=match(world,[tr])
    assert result["matches"][0]["reason"]["shared_products"]==["tomato"]


def test_agrovoc_labels_extend_products_with_ids():
    from app.comparison.match import AGROVOC, AGROVOC_IDS, products
    assert len(AGROVOC) >= 20 and AGROVOC_IDS["wheat"] == "c_8373"
    for title, key in [("Raccolto di granoturco record", "maize"), ("Kümes hayvanı sektörü büyüyor", "poultry"),
                       ("Jitomate en Sinaloa", "tomato"), ("Sojabohne Preise steigen", "soy"),
                       ("Prezzi del frumento in calo", "wheat"), ("Arroz paddy exportação", "rice")]:
        assert key in products({"title": title}), title
    result = match(row("Raccolto di granoturco record", "https://it.example/m", "Avrupa"), [])
    assert result["agrovoc"] == ["c_12332"]


def test_agrovoc_ambiguous_labels_excluded():
    from app.comparison.match import products
    for title in ("Le avocat du producteur", "Papa Francisco visita", "Bali turizm", "Ekin hasadı başladı",
                  "Latte macchiato prices", "Reis bekommt Hilfe"):
        assert products({"title": title}) == set(), title


def test_agrovoc_file_missing_keeps_hand_aliases(tmp_path):
    from app.comparison.match import agrovoc
    assert agrovoc(tmp_path / "yok.json") == {}


def test_cost_source_products_and_ambiguous_words():
    from app.comparison.match import products
    cases = {"Nohut": {"chickpea"}, "Yeşil Mercimek": {"lentil"}, "Kuru Fasulye": {"dry_bean"}, "Kuru Soğan Ürün Raporu": {"onion"},
             "Çay Ürün Raporu 2025": {"tea"}, "Fındık fiyatları": {"hazelnut"}, "Kayısı Ürün Raporu": {"apricot"},
             "Şeker pancarı alım fiyatı": {"sugar_beet"}, "Yulaf": {"oats"},
             # belirsiz sözcükler: dere anlamında "çay", ilçe adı "Fındıklı", taze fasulye kuru değil, soya fasulyesi soya
             "Çay kenarında piknik": set(), "Fındıklı ilçesi": set(), "Taze fasulye": set(), "Soya fasulyesi": {"soy"}}
    for title, want in cases.items():
        assert products({"title": title}) == want, title


def test_turkey_index_gives_identical_matches_and_classifies_once(monkeypatch):
    from app.comparison import match as M
    world = [{"title": "Wheat drought tolerance trial", "url": "https://w.example/1", "region": "Dünya", "topic": "technology",
              "topic_reason": "keyword"},
             {"title": "Tomato greenhouse energy", "url": "https://w.example/2", "region": "Dünya", "topic": "technology",
              "topic_reason": "keyword"}]
    tr = [{"title": f"Buğday kuraklık denemesi {i}", "url": f"https://t.example/{i}", "region": "Türkiye", "topic": "technology",
           "topic_reason": "keyword"} for i in range(20)] + [{"title": "Domates sera", "url": "https://t.example/x",
                                                             "region": "Dünya", "topic": "technology", "topic_reason": "k"}]
    plain = [M.match(w, tr, [], tr) for w in world]
    calls = {"n": 0}
    real = M.products

    def counting(row):
        calls["n"] += 1
        return real(row)
    monkeypatch.setattr(M, "products", counting)
    idx = M.turkey_index(tr, [], tr)
    fast = [M.match(w, index=idx) for w in world]
    assert fast == plain and fast[0]["matches"]  # gerçek eşleşme de sınanır
    assert calls["n"] == 40 + len(world)  # Türkiye satırları bir kez (iki köken × 20), dünya haberleri bir kez
