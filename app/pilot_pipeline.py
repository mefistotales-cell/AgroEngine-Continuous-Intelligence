"""Auditable pilot runner with dependency gates and bounded subprocesses."""
import json,subprocess,sys,time
from pathlib import Path
STEPS=[
("live_pilot",(),120),
("news_pilot",("live_pilot",),90),
("pilot_outputs",("live_pilot","news_pilot"),60),
("discovery_pilot",(),70),
("extended_discovery",(),110),
("evidence_pilot",(),110),
("fulltext_pilot",(),220),
("article_pilot",("live_pilot","news_pilot","discovery_pilot","evidence_pilot"),45),
("quality_pilot",("article_pilot","fulltext_pilot"),45),
("multilingual_pilot",(),170),
("web_pilot",(),60),
("pilot_health",("pilot_outputs","discovery_pilot","extended_discovery"),45)]
def execute(output,runner=None,steps=STEPS):
    p=Path(output);p.mkdir(parents=True,exist_ok=True);states={}
    if runner is None:
        def runner(name,timeout):
            return subprocess.run([sys.executable,"-m","app."+name,str(p)],timeout=timeout,check=True)
    for name,deps,timeout in steps:
        missing=[d for d in deps if states.get(d,{}).get("status")!="completed"]
        start=time.monotonic()
        if missing:states[name]={"status":"blocked","dependencies":missing}
        else:
            try:
                runner(name,timeout);states[name]={"status":"completed","seconds":round(time.monotonic()-start,2)}
            except Exception as e:states[name]={"status":"failed","error":type(e).__name__,"seconds":round(time.monotonic()-start,2)}
        (p/"pipeline-report.json").write_text(json.dumps({"stages":states,"publish_enabled":False,"production_ready":False},indent=2))
    return states
if __name__=="__main__":
    states=execute(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
    print(json.dumps(states))
    if any(s["status"]!="completed" for s in states.values()):sys.exit(1)
