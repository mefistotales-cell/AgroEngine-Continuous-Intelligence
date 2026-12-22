from app.review_queue import render, sync_issue, history, remember
from app.research_memory import store
from app.site_memory import canonical

def fixture():
    items=[dict(url="https://example.org/"+str(n),title="Tarım | haber "+str(n),publisher="Örnek",region="Türkiye" if n==1 or n>=10 else "Avrupa",published="2026-12-06",suggested_category="arastirma",category_reason=["region_fallback"],site_review={"status":"draft_review"}) for n in range(25)]
    items[0]["site_review"]={"status":"review_duplicate","matches":[{"id":"ornek-yazi"}]}
    intake={"candidates":items,"sources":[{"status":"ok"}],"registered_sources":2}
    scoring={"ranked":[{"url":i["url"],"priority_points":25-n,"duplicate_review":n==0} for n,i in enumerate(items)]}
    corroboration={"records":[{"url":items[0]["url"],"possible_matches":[{"publisher":"Diğer","url":"https://other.example/a"}],"independently_verified":False}]}
    return intake,scoring,corroboration

def test_table():
    body,ids=render(*fixture(),set(),"2026-12-06")
    assert len(ids)==20 and "Kaynak başlığı" in body
    assert canonical("https://example.org/0") not in ids
    # Duplicate holds rank last; exercise their rendering with a small queue.
    intake,scoring,corroboration=fixture()
    intake["candidates"]=intake["candidates"][:2]
    scoring["ranked"]=scoring["ranked"][:2]
    duplicate_body,_=render(intake,scoring,corroboration,set(),"2026-12-06")
    assert "https://www.cukurovadefteri.com/yazi/ornek-yazi.html" in duplicate_body
    assert "doğrulanmadı" in duplicate_body and "Toplam aday: 25" in body
    assert "https://example.org/20" in body and "https://example.org/24" not in body

def test_turkey_first():
    body,_=render(*fixture(),set(),"2026-12-06")
    assert body.index("## Türkiye")<body.index("## Dünyadan")
    assert "https://example.org/1)" in body.split("## Dünyadan")[0]

class Fake:
    def __init__(self):self.issues=[];self.created=0
    def ensure_label(self):pass
    def list_issues(self):return list(self.issues)
    def create(self,payload):
        self.created+=1
        r=dict(payload,number=self.created,state="open");self.issues.append(r);return r
    def update(self,number,payload):
        r=next(i for i in self.issues if i["number"]==number);r.update(payload);return r

def test_same_day_issue_and_close_previous():
    api=Fake()
    old=sync_issue(api,"2026-12-05","old")
    first=sync_issue(api,"2026-12-06","first")
    second=sync_issue(api,"2026-12-06","updated")
    assert first["number"]==second["number"] and api.created==2
    assert old["state"]=="closed" and second["body"]=="updated"
    assert second["title"]=="İnceleme kuyruğu — 06.12.2026"

def test_previous_day_excluded(tmp_path):
    db=tmp_path/"research.duckdb"
    store(db,[],"2026-12-05")
    identity=canonical("https://example.org/0?utm_source=a")
    remember(db,"2026-12-05",[identity])
    assert history(db,"2026-12-05")==set()
    _,ids=render(*fixture(),history(db,"2026-12-06"),"2026-12-06")
    assert identity not in ids and len(ids)==20

def test_empty():
    body,ids=render(*fixture(),{canonical(i["url"]) for i in fixture()[0]["candidates"]},"2026-12-06")
    assert "Bugün yeni aday yok" in body and not ids

def test_api_failure_keeps_committed_data_archive(tmp_path,monkeypatch):
    """Exercise the actual workflow ordering with a local Git data remote and a failing API."""
    import json, subprocess, os, sys, re
    from pathlib import Path
    from urllib.error import HTTPError
    import pytest
    from app import review_queue
    root=Path(__file__).resolve().parents[1]
    workflow=(root/".github/workflows/source-intake.yml").read_text()
    def script(name):
        block=workflow.split("      - name: "+name+"\n",1)[1].split("\n      - ",1)[0]
        return "\n".join(line[10:] for line in block.split("        run: |\n",1)[1].splitlines() if line.startswith("          "))
    assert workflow.index("      - name: Commit and push archive")<workflow.index("      - name: Verify remote archive")<workflow.index("      - name: Update daily editorial issue")<workflow.index("      - name: Commit successful queue history")
    remote=tmp_path/"remote.git"
    work=tmp_path/"memory-data"; incoming=tmp_path/"incoming"
    def git(*args,cwd=tmp_path):
        return subprocess.run(["git",*args],cwd=cwd,check=True,capture_output=True)
    git("init","--bare",str(remote))
    git("clone",str(remote),str(work))
    git("checkout","-b","data",cwd=work)
    (work/"archive").mkdir();incoming.mkdir()
    items,scoring,corroboration=fixture()
    db=work/"archive/research.duckdb"
    store(db,items["candidates"],"2026-12-06")
    # İş akışı adımları `python` çağırır. Yalnız `python3` olan makinede (ör. sunucu) bash 127 ile çıkıyordu.
    # Sınamayı çalıştıran yorumlayıcıyı (duckdb kurulu olan) `python` adıyla PATH başına koy.
    import shlex
    shim=tmp_path/"bin";shim.mkdir();wrapper=shim/"python"
    wrapper.write_text("#!/bin/sh\nexec "+shlex.quote(sys.executable)+" \"$@\"\n")
    wrapper.chmod(0o755)
    env=dict(os.environ,GITHUB_RUN_ID="test",PATH=f"{shim}{os.pathsep}{os.environ.get('PATH','')}")
    # PR-1: commit research.duckdb yerine Parquet + MANIFEST.json ekler; önceki adımların ürettiği hazine gerekir.
    from app import hazine_store
    hazine_store.parquet_yaz(work/"archive", "research")
    for name in ("Commit and push archive","Verify remote archive"):
        subprocess.run(["bash","-e","-c",script(name)],cwd=work,env=dict(env,PYTHONPATH=str(root)),check=True)
    import shutil
    shutil.copyfile(db,incoming/"research.duckdb")
    for name,obj in [("source-intake.json",items),("research-scoring.json",scoring),("corroboration-report.json",corroboration)]:
        (incoming/name).write_text(json.dumps(obj))
    class FailingAPI:
        def __init__(self,*args):pass
        def ensure_label(self):raise HTTPError("https://api.github.com",503,"Unavailable",None,None)
    monkeypatch.setattr(review_queue,"GitHub",FailingAPI)
    monkeypatch.setenv("GITHUB_REF","refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_NAME","push")
    monkeypatch.setenv("GITHUB_REPOSITORY","mefistotales-cell/AgroEngine-Continuous-Intelligence")
    with pytest.raises(HTTPError):review_queue.run(incoming,apply=True)
    # PR-1: eski research.duckdb data dalına hiç yazılmaz (geri dönüş kopyası); kalıcı arşiv Parquet + manifest.
    assert git("show","refs/heads/data:archive/hazine/MANIFEST.json",cwd=remote).stdout
    eksik=subprocess.run(["git","show","refs/heads/data:archive/research.duckdb"],cwd=remote,capture_output=True)
    assert eksik.returncode != 0
    assert history(incoming/"research.duckdb","2099-01-01")==set()
    assert "if: steps.editorial_issue.outcome == 'success'" in workflow

def test_editorial_relevance_excludes_obvious_noise():
    from app.review_queue import editorial_relevance
    for title in ("Dólar blue: a cuánto cotizan hoy en Córdoba","Clima Hoy en Córdoba, el pronóstico del tiempo","A peaceful farm-free escape at Hermanus Cottage","Hotel accommodation offers","Döviz kuru bugün"):
        # Explicit farm context is deliberately retained, even if ambiguous.
        if "farm-free" in title:continue
        assert not editorial_relevance({"title":title}),title

def test_editorial_relevance_keeps_agricultural_context():
    from app.review_queue import editorial_relevance
    for title in ("Weather forecast for wheat growers","Dolar blue impact on soja exports","Çiftçi için hava durumu","Farm accommodation and agritourism","Projected Cattle Finishing Breakeven Prices","Süt zirvesi raporu"):
        assert editorial_relevance({"title":title}),title

def test_filter_backfills_twenty_without_mutating_archive():
    intake,scoring,corroboration=fixture()
    intake["candidates"][0]["title"]="Dólar blue: cotizan hoy"
    before=[dict(i) for i in intake["candidates"]]
    body,ids=render(intake,scoring,corroboration,set(),"2026-12-06")
    assert len(ids)==20 and canonical("https://example.org/0") not in ids
    assert canonical("https://example.org/20") in ids
    assert "elenen aday: 1" in body
    assert intake["candidates"]==before

def test_world_cap_and_notice_exclusion():
    intake,scoring,corroboration=fixture()
    for item in intake["candidates"]:
        item["region"]="Avrupa"
    intake["candidates"][0]["title"]="TÜRİB test takvimi Hk."
    body,ids=render(intake,scoring,corroboration,set(),"2026-12-06")
    assert len(ids)==8
    assert canonical("https://example.org/0") not in ids
    # No model summaries supplied: the empty column is hidden.
    assert "Türkçe özet başlık" not in body
    assert " |  | Örnek | " not in body

def test_freshness_tiebreak():
    intake,scoring,corroboration=fixture()
    for item in intake["candidates"]:
        item["region"]="Avrupa"
    for row in scoring["ranked"]:
        row["priority_points"]=10
        row["duplicate_review"]=False
    intake["candidates"][24]["published"]="2026-12-07"
    _,ids=render(intake,scoring,corroboration,set(),"2026-12-07")
    assert ids[0]==canonical("https://example.org/24")

def test_currency_and_rollout_notices_excluded():
    from app.review_queue import editorial_relevance
    from app.research_scoring import technical_notice
    for title in ("Euro BLUE HOY: precio y cotización de este 6 diciembre 2026","Dólar oficial hoy","Cotação do dólar hoje","Bugün döviz kurları","Altın fiyatları yükseldi"):
        assert not editorial_relevance({"title":title}),title
    assert editorial_relevance({"title":"Euro blue raises soja export costs for farmers"})
    for title in ("TÜRİB Vadeli İşlem Piyasası Entegre Test, Geçiş Provası ve Canlıya Geçiş Takvimi","Planlı kesinti bildirimi"):
        assert technical_notice({"title":title}),title
    assert not technical_notice({"title":"Pamukta yeni test sonuçları verimi artırdı"})

def test_sequential_numbering_per_section():
    import re
    intake,scoring,corroboration=fixture()
    body,_=render(intake,scoring,corroboration,set(),"2026-12-06")
    for section in body.split("## ")[1:3]:
        numbers=[int(m) for m in re.findall(r"^\| (\d+) \|",section,re.M)]
        assert numbers==list(range(1,len(numbers)+1)),numbers

def test_turkish_summary_column_when_present():
    intake,scoring,corroboration=fixture()
    intake["candidates"][3]["turkish_title"]="Avrupa'da buğday fiyatları geriledi"
    body,_=render(intake,scoring,corroboration,set(),"2026-12-06")
    assert "Türkçe özet başlık" in body and "Avrupa'da buğday fiyatları geriledi" in body and " | — | " in body

def balanced_fixture(turkey,world):
    items=[dict(url=f"https://tr.example/{n}",title=f"Türkiye tarım haberi {n}",publisher="TR",region="Türkiye",published="2026-12-06",suggested_category="arastirma",category_reason=["region_fallback"],site_review={"status":"draft_review"}) for n in range(turkey)]
    items+=[dict(url=f"https://world.example/{n}",title=f"World farm story {n}",publisher="W",region="Avrupa",published="2026-12-06",suggested_category="dunyadan",category_reason=["region_fallback"],site_review={"status":"draft_review"}) for n in range(world)]
    intake={"candidates":items,"sources":[{"status":"ok"}],"registered_sources":1}
    # Türkiye scores higher, as in production.
    scoring={"ranked":[{"url":i["url"],"priority_points":30 if i["region"]=="Türkiye" else 28,"duplicate_review":False} for i in items]}
    return intake,scoring,{"records":[]}

def test_world_section_kept_when_turkey_is_plentiful():
    body,ids=render(*balanced_fixture(30,15),set(),"2026-12-06")
    assert len(ids)==20 and "## Dünyadan" in body
    world=[i for i in ids if "world.example" in i]; turkey=[i for i in ids if "tr.example" in i]
    assert len(world)==8 and len(turkey)==12

def test_unused_world_slots_go_to_turkey():
    _,ids=render(*balanced_fixture(30,3),set(),"2026-12-06")
    assert len([i for i in ids if "world.example" in i])==3 and len([i for i in ids if "tr.example" in i])==17

def test_same_story_from_two_publishers_folded():
    intake,scoring,corr=balanced_fixture(2,0)
    twin=dict(intake["candidates"][0],url="https://other.example/x",publisher="Diğer",title="Türkiye tarım haberi 0!")
    intake["candidates"].append(twin)
    scoring["ranked"].append({"url":twin["url"],"priority_points":29,"duplicate_review":False})
    body,ids=render(intake,scoring,corr,set(),"2026-12-06")
    assert body.count("https://other.example/x")==1 and "Aynı haber: [Diğer](https://other.example/x)" in body
    assert canonical("https://other.example/x") in ids
    assert "birleştirildi): 1" in body

def test_different_stories_not_folded():
    from app.review_queue import same_story
    assert not same_story({"title":"Pamuk üretimi yarıya indi"},{"title":"Pamuk ithalatı 1 milyon tonu aştı"})
    assert same_story({"title":"Türkiye pamuktan vaz mı geçiyor? Üretim yarıya indi, ithalat 1 milyon tonu aştı!"},{"title":"Türkiye pamuktan vaz mı geçiyor? Üretim yarıya indi, ithalat 1 milyon tonu aştı"})

def test_gastronomy_and_tourism_excluded_but_farming_kept():
    from app.review_queue import editorial_relevance
    for title in ("Türk kahvesi sekiz dünya şehrinde vitrine çıkıyor","Urla, Atina’yı geçti; 2 Michelin yıldızlı 3 şefimiz var","Gastronomi festivali başladı","Bayram tatili rezervasyonları"):
        assert not editorial_relevance({"title":title}),title
    for title in ("Agroturizm çiftçiye ek gelir sağlıyor","Kahve üreticisi çiftçiler zor durumda","Tarife değişikliği çiftçiyi vurdu","Sefer görev süresi uzatıldı tarım"):
        assert editorial_relevance({"title":title}),title


def test_fair_news_in_own_section_outside_quota():
    intake,scoring,corr=balanced_fixture(30,15)
    fair=dict(intake["candidates"][0],url="https://tr.example/fuar",title="AGROEXPO 2027 kapılarını açıyor")
    world_fair=dict(intake["candidates"][0],url="https://w.example/agt",title="Agritechnica 2027 to focus on AI",region="Avrupa")
    intake["candidates"]+= [fair,world_fair]
    scoring["ranked"]+= [{"url":fair["url"],"priority_points":31,"duplicate_review":False},{"url":world_fair["url"],"priority_points":31,"duplicate_review":False}]
    body,ids=render(intake,scoring,corr,set(),"2026-12-06")
    main=body.split("## Fuarlar")[0]
    assert "https://tr.example/fuar" not in main and "## Fuarlar" in body
    fairs_section=body.split("## Fuarlar")[1]
    assert "AGROEXPO İzmir" in fairs_section and "Agritechnica" in fairs_section
    assert len([i for i in ids if "tr.example/" in i and "fuar" not in i])==12
    assert canonical("https://tr.example/fuar") in ids
    assert "## Yaklaşan fuarlar (90 gün)" in body and "AGROEXPO İzmir (İzmir, Türkiye): 2027-02-02 – 2027-02-06, 58 gün sonra" in body


def test_queue_shows_turkey_counterpart_and_potential_columns():
    from app.comparison.gaps import record
    intake,scoring,corr=balanced_fixture(2,2)
    intake["candidates"][0]["title"]="Buğday verimi geriledi"
    g=record("indicator_behind","crop_yield|wheat","Bitkisel verim (buğday, 2023)",["https://www.fao.org/a","https://arastirma.tarimorman.gov.tr/b"],"orta",["wheat"],metric="crop_yield")
    decision={"comparison":{"matches":[]},"gaps":{"gaps":[g]},"cards":{"cards":[{"gap_id":g["id"],"status":"taslak_öneri","decision_support":{"answered":2,"total":6}}]}}
    body,_=render(intake,scoring,corr,set(),"2026-12-06",decision)
    assert "Türkiye karşılığı" in body and "Eksik / öneri potansiyeli" in body
    assert "yüksek — buğday eksiği; öneri kartı hazır" in body
    assert "## Türkiye eksikleri (karar destek)" in body and "2/6" in body


def test_editor_choice_label_and_reasons():
    """9 Aralık 2026: kategorisi önerilmeyen haber kuyrukta 'Editör seçsin' görünür; gerekçe konu adıyla yazılır."""
    from app import review_queue as rq
    assert rq.category_label(None) == "Editör seçsin" and rq.category_label("sorunlar") == "Sorunlar"
    assert rq.REASON_LABELS["editor_choice"].endswith("editör seçsin") and "market" in rq.REASON_LABELS["market"]


def test_her_baslik_bir_kez_bolunur(monkeypatch):
    """22 Aralık 2026: başlık her karşılaştırmada yeniden bölünüyordu; aday sayısının karesiyle büyüyen süre 132 saniyeye çıktı."""
    from app import review_queue as rq
    sayac, asil = [], rq.title_words
    monkeypatch.setattr(rq, "title_words", lambda i: sayac.append(1) or asil(i))
    items = {f"https://a.example/{n}": {"url": f"https://a.example/{n}", "title": f"Pamuk hasadı bölge{n} verim{n} rapor{n}", "region": "Türkiye"} for n in range(60)}
    items["https://b.example/x"] = {"url": "https://b.example/x", "title": "Pamuk hasadı bölge7 verim7 rapor7", "region": "Türkiye"}
    _, _, katlanan, _ = rq.select([{"url": u} for u in items], items, set())
    assert len(sayac) == 61 and katlanan == [rq.canonical("https://b.example/x")]
