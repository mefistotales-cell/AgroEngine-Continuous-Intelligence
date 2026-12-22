"""Daily editorial queue. No publication. Durable history is written by persist-memory."""
from app.consistency import open_archive_db
import json, os, re, urllib.request, urllib.error, urllib.parse
from collections import Counter
from contextlib import closing
from datetime import datetime, date
from pathlib import Path
from zoneinfo import ZoneInfo
import duckdb
from app.site_memory import canonical, BASE
from app.research_scoring import technical_notice
from app.fairs import detect as detect_fair, upcoming as upcoming_fairs
from app.comparison import queue_context

LABEL="inceleme-kuyrugu"
PREFIX="İnceleme kuyruğu — "
COLUMNS=["Sıra","Puan","Kaynak başlığı","Türkçe özet başlık","Yayıncı","Bölge","Tarih","Önerilen kategori","Kategori gerekçesi","Mükerrer uyarısı","Başka yayıncı doğrulaması","Türkiye karşılığı","Eksik / öneri potansiyeli"]
def table(with_summary):
    cols=[c for c in COLUMNS if with_summary or c!="Türkçe özet başlık"]
    return "| "+" | ".join(cols)+" |\n"+"| --- "*len(cols)+"|"
HEADER=table(True).split("\n")[0]
TABLE=table(True)
CATS={"dunyadan":"Dünyadan","teknoloji":"Teknoloji","arastirma":"Araştırma","sorunlar":"Sorunlar","yapilmasi-gerekenler":"Yapılması gerekenler","destekler-ve-mevzuat":"Destekler ve mevzuat","hava-ve-iklim":"Hava ve iklim","muhasebe-ve-vergi":"Muhasebe ve vergi","b-recete":"B-Reçete"}
EDITOR_CHOICE_LABEL="Editör seçsin"
REASON_LABELS={"region_fallback":"Bölgeye göre varsayılan kategori","editor_choice":"Kural tutmadı; editör seçsin",
               "market":"konu: piyasa (market)","trade":"konu: ticaret (trade)"}
def category_label(value):
    return EDITOR_CHOICE_LABEL if value is None else CATS.get(value,value)
def esc(value):
    s=" ".join(str(value or "—").split())
    return re.sub(r"([\\|<>\[\]@*_])",r"\\\1",s).replace("<","&lt;").replace(">","&gt;")
def link(title,url):
    p=urllib.parse.urlsplit(url)
    if p.scheme not in ("https","http") or not p.hostname or p.username or p.password:return esc(title)
    safe=urllib.parse.quote(url,safe=":/?&=%#;+,-._~")
    return "["+esc(title)+"]("+safe+")"
def issue_title(day):
    return PREFIX+date.fromisoformat(day).strftime("%d.%m.%Y")
def history(db_path,day):
    with open_archive_db(str(db_path),read_only=True) as db:
        if "review_queue_listings" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:return set()
        return {r[0] for r in db.execute("SELECT identity FROM review_queue_listings WHERE listed_on < ?",[day]).fetchall()}
def remember(db_path,day,identities):
    with open_archive_db(str(db_path)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS review_queue_listings(identity VARCHAR, listed_on DATE, PRIMARY KEY(identity,listed_on))")
        for identity in identities:db.execute("INSERT OR IGNORE INTO review_queue_listings VALUES (?,?)",[identity,day])
def editorial_relevance(item):
    """Conservative title-only exclusion; ambiguous agricultural stories remain."""
    from app.category_map import normalize
    title=normalize(item.get("title",""))
    strong=r"\b(?:tarim\w*|ciftci\w*|hayvancilik\w*|zirai\w*|agricultur\w*|agro\w*|farm(?:er|ing|s)?|crop\w*|livestock|cattle|dairy|wheat|maize|harvest|fertili\w*|cultiv\w*|ganader\w*|agricol\w*|recolt\w*|soja|trigo|milho|safra|pecuaria|lavoura|gel agricole|producteur\w*)\b"
    if re.search(strong,title):return True
    noise=r"\b(?:dolar blue|dolar hoy|cotizan hoy|exchange rate|kur bugun|doviz kuru|clima hoy|pronostico del tiempo|weather forecast|previsao do tempo|hava durumu|hotel|cottages?|accommodation|konaklama|resort|escape at|(?:dolar|euro|real|peso) (?:blue|oficial|hoy|mep|cripto)|(?:precio y )?cotizacion (?:de|del) (?:dolar|euro)|cotacao do (?:dolar|euro)|doviz kur\w*|altin fiyat\w*|bitcoin|michelin|gastronomi\w*|restoran\w*|sef(?:i|ler|leri|imiz)?|tatil\w*|turizm\w*|kahve\w*|yemek tarif\w*)\b"
    return not bool(re.search(noise,title))

TOTAL_SLOTS=20
TURKEY_SLOTS=12
WORLD_SLOTS=8
FAIR_SLOTS=8

def title_words(item):
    from app.category_map import normalize
    return set(w for w in normalize(item.get("title","")).split() if len(w)>2 or w.isdigit())

def same_story(a,b):
    """Same headline from two publishers; Jaccard over title words."""
    return same_words(title_words(a),title_words(b))

def same_words(x,y):
    # Boyları çok ayrı iki küme 0,8'e ulaşamaz: kesişim hesaplanmadan elenir.
    if not x or not y or min(len(x),len(y))<0.8*max(len(x),len(y)):return False
    ortak=len(x&y)
    return ortak/(len(x)+len(y)-ortak)>=0.8

def select(ordered,items,excluded):
    """Türkiye gets at least 12 of 20 slots, world at most 8; same story from other publishers is folded."""
    candidates=[]; seen=set(); merged={}; folded_ids=[]; fairs=[]
    sozcukler=[]  # candidates ile aynı sırada; başlık bir kez bölünür (22 Aralık 2026: her çiftte yeniden bölmek 132 sn sürüyordu)
    for rank in ordered:
        item=items[rank["url"]]; identity=canonical(item["url"])
        if identity in excluded or identity in seen or not editorial_relevance(item) or technical_notice(item):continue
        seen.add(identity)
        if detect_fair(item):
            fairs.append((rank,item,identity)); continue
        soz=title_words(item)
        twin=next((c for c,s in zip(candidates,sozcukler) if same_words(s,soz)),None)
        if twin:
            merged.setdefault(twin[2],[]).append(item); folded_ids.append(identity); continue
        candidates.append((rank,item,identity)); sozcukler.append(soz)
    turkey=[c for c in candidates if c[1]["region"]=="Türkiye"]
    world=[c for c in candidates if c[1]["region"]!="Türkiye"]
    # World news never exceeds its 8 slots; unused world slots go to Türkiye.
    chosen=world[:WORLD_SLOTS]
    chosen+=turkey[:TOTAL_SLOTS-len(chosen)]
    position={c[2]:n for n,c in enumerate(candidates)}
    chosen.sort(key=lambda c:position[c[2]])
    kept={c[2] for c in chosen}
    merged={k:v for k,v in merged.items() if k in kept}
    folded=[canonical(i["url"]) for v in merged.values() for i in v]
    return chosen,merged,folded,fairs[:FAIR_SLOTS]

def render(intake,scoring,corroboration,excluded,day,decision=None):
    ctx=queue_context.index(**(decision or {}))
    items={i["url"]:i for i in intake["candidates"]}
    corroborated={i["url"]:i for i in corroboration["records"]}
    filtered=sum(not editorial_relevance(i) for i in items.values())
    # Preserve research_scoring priority order, including duplicate holds.
    ordered=sorted(scoring["ranked"],key=lambda r:(r["duplicate_review"],-r["priority_points"],-date.fromisoformat(items[r["url"]]["published"]).toordinal(),r["url"]))
    rows,twins_by_id,folded,fair_rows=select(ordered,items,excluded)
    lines=["**Editör incelemesi — otomatik yayın kapalı.**","Puan kısmi öncelik puanıdır. Başka yayıncıdaki benzer başlık bağımsız doğrulama değildir.",""]
    if not rows:lines.append("Bugün yeni aday yok")
    # The Turkish summary column appears only when a model actually supplied one.
    with_summary=any((i.get("turkish_title") or "").strip() for _,i,_ in rows)
    for region,heading in [(True,"Türkiye"),(False,"Dünyadan")]:
        group=[(r,i) for r,i,_ in rows if (i["region"]=="Türkiye")==region]
        if not group:continue
        lines.extend(["","## "+heading,table(with_summary)])
        for idx,(r,i) in enumerate(group,1):
            review=i.get("site_review") or {}
            dup="Yok" if review else "Kontrol edilemedi"
            if review.get("status")=="review_duplicate":
                matched=[m for m in review.get("matches",[]) if re.fullmatch(r"[a-z0-9-]+",m["id"])]
                dup="İnceleme gerekli"+("; "+", ".join(link(m["id"],BASE+"/yazi/"+m["id"]+".html") for m in matched[:3]) if matched else "")
            cr=corroborated.get(i["url"],{})
            matches=cr.get("possible_matches",[])
            verify="Evet" if cr.get("independently_verified") else ("Olası eşleşme; doğrulanmadı: "+link(matches[0]["publisher"],matches[0]["url"]) if matches else ("Hayır" if cr else "İncelenmedi"))
            twins=twins_by_id.get(canonical(i["url"]),[])
            if twins:verify="Aynı haber: "+", ".join(link(x["publisher"],x["url"]) for x in twins[:3])+"; "+verify
            reasons=", ".join(REASON_LABELS.get(s,s) for s in i.get("category_reason",[]))
            summary=[esc(i["turkish_title"]) if (i.get("turkish_title") or "").strip() else "—"] if with_summary else []
            cp=queue_context.counterpart(i,ctx)
            cp_cell=(link(cp["text"]+": "+cp["title"],cp["url"]) if isinstance(cp,dict) else esc(cp))
            level,why=queue_context.potential(i,ctx)
            cells=[str(idx),str(r["priority_points"]),link(i["title"],i["url"])]+summary+[esc(i["publisher"]),esc(i["region"]),esc(i["published"]),esc(category_label(i["suggested_category"])),esc(reasons),dup,verify,cp_cell,esc(level+" — "+why)]
            lines.append("| "+" | ".join(cells)+" |")
    if fair_rows:
        lines.extend(["","## Fuarlar","| Sıra | Kaynak başlığı | Fuar | Yayıncı | Bölge | Tarih |","| --- | --- | --- | --- | --- | --- |"])
        for idx,(r,i,_) in enumerate(fair_rows,1):
            fair=detect_fair(i) or {}
            lines.append("| "+" | ".join([str(idx),link(i["title"],i["url"]),esc(fair.get("name") or "Fuar haberi"),esc(i["publisher"]),esc(i["region"]),esc(i["published"])])+" |")
    soon=upcoming_fairs(day)
    if soon:
        lines.extend(["","## Yaklaşan fuarlar (90 gün)"])
        for f in soon:
            note="" if f["date_status"]=="verified" else " — tarih fuar takvim sitesinden, organizatörden teyit edilmeli"
            when=f"{f['days_until']} gün sonra" if f["days_until"]>0 else "şu anda sürüyor"
            lines.append(f"- {esc(f['name'])} ({esc(f['city'])}, {esc(f['country'])}): {f['next_start']} – {f['next_end']}, {when}{note}")
    lines.extend(queue_context.gaps_section(ctx))
    counts=Counter(category_label(i["suggested_category"]) for i in items.values())
    lines.extend(["","## Özet",f"- Çalışan kaynak: {sum(s['status']=='ok' for s in intake['sources'])}/{intake['registered_sources']}",f"- Toplam aday: {len(items)}",f"- Tarım dışı olduğu düşünülen ve elenen aday: {filtered}",f"- Elenen teknik duyuru: {sum(technical_notice(i) for i in items.values())}",f"- Mükerrer inceleme uyarısı: {sum(bool(r['duplicate_review']) for r in scoring['ranked'])}",f"- Listelenen yeni aday: {len(rows)}",f"- Başka yayıncıdan gelen aynı haber (birleştirildi): {len(folded)}","- Kategori dağılımı (tüm adaylar): "+(", ".join(f"{k}: {v}" for k,v in sorted(counts.items())) or "Yok")])
    # Folded twins are remembered too, so they do not resurface tomorrow as "new".
    return "\n".join(lines)+"\n",[identity for _,_,identity in rows]+folded+[identity for _,_,identity in fair_rows]

def sync_issue(api,day,body):
    title=issue_title(day)
    api.ensure_label()
    issues=api.list_issues()
    today=[i for i in issues if i["title"]==title]
    if today:
        selected=min(today,key=lambda i:i["number"])
        result=api.update(selected["number"],{"body":body,"state":"open"})
    else:result=api.create({"title":title,"body":body,"labels":[LABEL]})
    for i in issues:
        if i["number"]==result["number"] or i["state"]!="open":continue
        if i["title"].startswith(PREFIX):
            try:old=datetime.strptime(i["title"][len(PREFIX):],"%d.%m.%Y").date()
            except ValueError:continue
            if old<=date.fromisoformat(day):api.update(i["number"],{"state":"closed"})
    return result

class GitHub:
    def __init__(self,token,repo):
        if repo!="mefistotales-cell/AgroEngine-Continuous-Intelligence" or not token:raise ValueError("Invalid repository or token")
        self.base="https://api.github.com/repos/"+repo;self.token=token
    def request(self,method,path,payload=None):
        req=urllib.request.Request(self.base+path,data=json.dumps(payload).encode() if payload is not None else None,headers={"Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json","Content-Type":"application/json","User-Agent":"AgroEngine-review-queue","X-GitHub-Api-Version":"2022-11-28"},method=method)
        with urllib.request.urlopen(req,timeout=25) as r:return json.loads(r.read(8_000_000))
    def ensure_label(self):
        try:self.request("GET","/labels/"+LABEL)
        except urllib.error.HTTPError as e:
            if e.code!=404:raise
            self.request("POST","/labels",{"name":LABEL,"color":"57606a","description":"Günlük editör aday kuyruğu"})
    def list_issues(self):
        result=[]
        for page in range(1,101):
            rows=self.request("GET",f"/issues?state=all&labels={LABEL}&per_page=100&page={page}")
            result.extend(i for i in rows if "pull_request" not in i)
            if len(rows)<100:return result
        raise RuntimeError("Issue pagination limit reached")
    def create(self,payload):return self.request("POST","/issues",payload)
    def update(self,number,payload):return self.request("PATCH",f"/issues/{int(number)}",payload)

def run(output,apply=False):
    p=Path(output);day=datetime.now(ZoneInfo("Europe/Istanbul")).date().isoformat()
    load=lambda name:json.loads((p/name).read_text())
    optional=lambda name:json.loads((p/name).read_text()) if (p/name).exists() else None
    decision={"comparison":optional("comparison-report.json"),"gaps":optional("gaps-report.json"),"cards":optional("recommendations.json")}
    body,ids=render(load("source-intake.json"),load("research-scoring.json"),load("corroboration-report.json"),history(p/"research.duckdb",day),day,decision)
    (p/"review-queue.md").write_text(body)
    if apply:
        if os.environ.get("GITHUB_REF")!="refs/heads/main" or os.environ.get("GITHUB_EVENT_NAME") not in ("push","schedule","workflow_dispatch"):raise RuntimeError("Issue writes restricted to trusted main runs")
        result=sync_issue(GitHub(os.environ.get("GH_TOKEN"),os.environ["GITHUB_REPOSITORY"]),day,body)
        remember(p/"research.duckdb",day,ids)
        print(json.dumps({"issue_number":result["number"],"listed":len(ids),"date":day,"publish_enabled":False}))
    return body

if __name__=="__main__":
    import sys
    run(sys.argv[1], "--apply" in sys.argv[2:])
