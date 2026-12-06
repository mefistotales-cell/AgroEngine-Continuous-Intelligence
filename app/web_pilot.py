"""Bounded read-only inspection of explicitly approved public institutional pages."""
import json, urllib.request, urllib.parse, re, hashlib
from html.parser import HTMLParser
from pathlib import Path
PAGES={"fao":"https://www.fao.org/newsroom/en","usda":"https://www.nass.usda.gov/Newsroom/","worldbank":"https://www.worldbank.org/en/topic/agriculture"}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.skip=0;self.parts=[];self.title=[];self.in_title=False
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","noscript","template"):self.skip+=1
        if tag=="title":self.in_title=True
    def handle_endtag(self,tag):
        if tag in ("script","style","noscript","template"):self.skip=max(0,self.skip-1)
        if tag=="title":self.in_title=False
    def handle_data(self,data):
        if not self.skip:
            self.parts.append(data)
            if self.in_title:self.title.append(data)
def parse(raw):
    if len(raw)>2_000_000:raise ValueError("Page too large")
    p=Page();p.feed(raw.decode("utf-8",errors="replace"))
    text=re.sub(r"\s+"," "," ".join(p.parts)).strip()
    return {"title":" ".join(p.title).strip()[:250],"word_count":len(text.split()),"content_hash":hashlib.sha256(text.encode()).hexdigest(),"claims_verified":False,"publishable":False}
def inspect(url):
    if url not in PAGES.values():raise ValueError("Unapproved URL")
    req=urllib.request.Request(url,headers={"User-Agent":"AgroEngine research pilot/1.0","Accept":"text/html"})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=15) as r:
        if r.headers.get_content_type()!="text/html":raise ValueError("Not HTML")
        return {"url":url,**parse(r.read(2_000_001))}
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);report={"sources":{},"publish_enabled":False}
    for name,url in PAGES.items():
        try:report["sources"][name]={"status":"ok",**inspect(url)}
        except Exception as e:report["sources"][name]={"status":"failed","url":url,"error":str(e)[:180]}
    (p/"web-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
