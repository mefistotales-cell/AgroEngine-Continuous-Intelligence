"""Repeatable local extraction benchmark; never grants engine approval."""
import json,time,statistics,re
from pathlib import Path
from html.parser import HTMLParser
from app.web_pilot import parse

FIXTURES=[(b"<html><title>Farm</title><body><script>hidden</script><p>Water efficiency improved.</p></body></html>",4),(b"<html><title>Soil</title><body><style>hidden</style><p>Soil moisture data.</p></body></html>",4),(b"<html><title>Yield</title><body><p>Crop yield increased.</p><p>Field trial results.</p></body></html>",7)]
class Reference(HTMLParser):
    def __init__(self):
        super().__init__();self.skip=0;self.words=[]
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","noscript","template"):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ("script","style","noscript","template"):self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip:self.words.extend(data.split())
def reference(raw):
    p=Reference();p.feed(raw.decode("utf-8"));return {"word_count":len(p.words)}
def benchmark(fn,fixtures=FIXTURES,repeats=20):
    if not fixtures or not 1<=repeats<=100:raise ValueError("Invalid benchmark limits")
    times=[];correct=0;errors=0
    for raw,expected in fixtures:
        for _ in range(repeats):
            start=time.perf_counter_ns()
            try:
                result=fn(raw);correct+=int(result["word_count"]==expected)
            except Exception:errors+=1
            finally:times.append((time.perf_counter_ns()-start)/1e6)
    return {"samples":len(times),"correct":correct,"errors":errors,"accuracy_pct":100*correct/len(times),"median_ms":statistics.median(times),"max_ms":max(times),"cost_usd":None,"scope":"synthetic HTML word count only"}
def run(output):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    report={"suite":"html-extraction-fixture-v1","results":{"web_pilot":benchmark(parse),"reference_parser":benchmark(reference)},"production_approved":False,"automatic_promotion":False,"unmeasured":["research_depth","source_diversity","live_cost","semantic_accuracy"]}
    (p/"benchmark-report.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report));return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
