import sys, html.parser
class P(html.parser.HTMLParser):
    def __init__(s): super().__init__(); s.o=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in("script","style","noscript"): s.skip+=1
        if t in("tr","p","br","h1","h2","h3","li","div"): s.o.append("\n")
        if t in("td","th"): s.o.append(" | ")
    def handle_endtag(s,t):
        if t in("script","style","noscript"): s.skip-=1
    def handle_data(s,d):
        if not s.skip: s.o.append(d.strip()+" " if d.strip() else "")
p=P(); p.feed(open(sys.argv[1],encoding="utf-8",errors="replace").read())
import re; t=re.sub(r"\n\s*\n+","\n","".join(p.o)); print(t)
