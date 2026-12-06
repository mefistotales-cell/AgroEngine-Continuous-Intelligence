"""Offline SDK contract checks; no real credentials or network export."""
import json,sys
from pathlib import Path
from importlib.metadata import version
def firecrawl_test():
    from firecrawl import Firecrawl
    app=Firecrawl(api_key="fc-fixture-not-real")
    assert callable(app.scrape) and callable(app.search)
    return {"version":version("firecrawl-py"),"sdk_contract":True,"live_api":False}
def langfuse_test():
    from langfuse import Langfuse
    client=Langfuse(public_key="pk-lf-fixture",secret_key="sk-lf-fixture",tracing_enabled=False)
    try:
        with client.start_as_current_observation(name="agro-fixture",as_type="span") as span:
            span.update(input={"fixture":True},output={"status":"ok"})
    finally:client.shutdown()
    return {"version":version("langfuse"),"local_sdk":True,"remote_ingestion":False}
if __name__=="__main__":
    name=sys.argv[1];report={"engine":name,"production_approved":False}
    try:report.update({"firecrawl":firecrawl_test,"langfuse":langfuse_test}[name]());report["status"]="passed"
    except Exception as e:report.update(status="failed",error=str(e)[:300]);raise
    finally:Path(name+"-smoke.json").write_text(json.dumps(report,indent=2))
