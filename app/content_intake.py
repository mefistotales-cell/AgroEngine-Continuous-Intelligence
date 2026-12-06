"""Read-only bounded article screening. No paywall bypass or automatic evidence approval."""
import json,hashlib,re,urllib.robotparser
from pathlib import Path
from urllib.parse import urlsplit
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
from app.source_intake import allowed,fetch,AGENT,KNOWN
from app.research_network import registry

class Article(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.stack=[];self.parts=[];self.title=[];self.in_title=False;self.date=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="meta" and a.get("property")=="article:published_time":self.date=a.get("content")
        if tag=="title":self.in_title=True
        if tag in ("article","main","script","style","nav","footer","aside","noscript"):self.stack.append(tag)
    def handle_endtag(self,tag):
        if tag=="title":self.in_title=False
        if tag in self.stack:
            i=len(self.stack)-1-self.stack[::-1].index(tag);self.stack=self.stack[:i]
    def handle_data(self,data):
        if self.in_title:self.title.append(data)
        if any(t in self.stack for t in ("article","main")) and not any(t in self.stack for t in ("script","style","nav","footer","aside","noscript")):self.parts.append(data)
def screen(raw):
    if len(raw)>2_000_000:raise ValueError("Article too large")
    p=Article();p.feed(raw.decode("utf-8",errors="replace"))
    body=re.sub(r"\s+"," "," ".join(p.parts)).strip()
    if len(body.split())<80:raise ValueError("Insufficient accessible article content")
    # Store only a short preview, not a copy of the article.
    return {"title":" ".join(p.title).strip()[:250],"article_date_metadata":p.date,"word_count":len(body.split()),"content_sha256":hashlib.sha256(body.encode()).hexdigest(),"preview":" ".join(body.split()[:20]),"review_status":"unreviewed","publishable":False}
def inspect_item(item,source):
    url=item["url"];home=urlsplit(source["homepage"]).hostname
    hosts={home,home.removeprefix("www."),"www."+home.removeprefix("www.")}
    known=source.get("feed_url") or KNOWN.get(source["name"])
    if known:hosts.add(urlsplit(known).hostname)
    if not allowed(url,hosts):raise ValueError("Article host not approved")
    host=urlsplit(url).hostname
    # Check exact host robots before requesting an article. Redirects across hosts
    # are rejected for article requests.
    exact={host}
    raw,_=fetch("https://"+host+"/robots.txt",exact)
    rp=urllib.robotparser.RobotFileParser();rp.parse(raw.decode("utf-8",errors="replace").splitlines())
    if not rp.can_fetch(AGENT,url):raise ValueError("robots disallows article")
    raw,final=fetch(url,exact)
    if not rp.can_fetch(AGENT,final):raise ValueError("robots disallows final URL")
    return {"url":url,"publisher":source["name"],"category":item["suggested_category"],"feed_published":item["published"],**screen(raw)}
def run(output):
    p=Path(output);data=json.loads((p/"source-intake.json").read_text());sources={s["name"]:s for s in registry()}
    # Bounded pilot: at most two articles per publisher, twenty overall.
    picked=[];counts={}
    for item in data["candidates"]:
        name=item["publisher"]
        if name not in sources or counts.get(name,0)>=2:continue
        if (item.get("site_review") or {}).get("status")=="review_duplicate":continue
        picked.append(item);counts[name]=counts.get(name,0)+1
        if len(picked)>=20:break
    def job(item):
        try:return {"status":"ok",**inspect_item(item,sources[item["publisher"]])}
        except Exception as e:return {"status":"failed","url":item["url"],"publisher":item["publisher"],"error":str(e)[:180]}
    with ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(job,picked))
    report={"attempted":len(picked),"readable":sum(r["status"]=="ok" for r in records),"records":records,"independent_confirmation":False,"review_status":"unreviewed","publishable":False}
    (p/"content-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({"attempted":report["attempted"],"readable":report["readable"],"publishable":False}))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
