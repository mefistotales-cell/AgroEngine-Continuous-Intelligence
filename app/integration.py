"""Shared local integration. External providers and publication fail closed."""
import json
from pathlib import Path
from app import master_orchestrator as master, research_network, visual_intelligence, engine_evolution
from app import site_memory

ROOT=Path(__file__).resolve().parents[1]
def build_plan(db,run,topic,day):
    master.start(db,run,topic)
    queries=research_network.plan(day)
    coverage={(q["region"],q["topic"]) for q in queries if q["kind"]=="discovery"}
    expected={(r,t) for r in research_network.REGIONS for t in research_network.TOPICS}
    state=master.report(db,run)["states"]["coverage"]
    if state not in ("done","not_applicable"):
        master.record(db,run,"coverage","done" if coverage==expected else "blocked",json.dumps({"planned":len(coverage),"expected":len(expected),"missing":sorted(expected-coverage)}),"local_planner")
    # A query plan is not evidence of actual discovery.
    if "source_discovery" in master.report(db,run)["ready"]:
        master.record(db,run,"source_discovery","blocked","Query plan prepared; live discovery provider not connected","local_planner")
    return {"queries":queries,"coverage_planned":len(coverage),"coverage_expected":len(expected),"workflow":master.report(db,run)}

def inspect_site(db,run,inventory):
    rows=site_memory.read_inventory(inventory)
    if master.report(db,run)["states"]["site_inventory"] not in ("done","not_applicable"):
        site_memory.archive(inventory,db)
        master.record(db,run,"site_inventory","done",json.dumps({"local_inventory":str(inventory),"count":len(rows),"live_verified":False}),"local_inventory")
    return len(rows)

def visual_preview(category,paragraphs,points=None,unit=None,title=None,margin=None):
    out={"plan":visual_intelligence.plan(category,paragraphs,bool(points)),"publishable":False}
    if points:out["chart"]=visual_intelligence.chart(points,title,unit)
    if margin is not None:out["margin"]=visual_intelligence.farm_margin(**margin)
    return out

def status(db,run,context="tr",suite="editorial-v1"):
    # Registry reads only approved, benchmarked engines. Candidate catalog is not installation.
    caps=["crawl","browser","agents","workflow","model_router","memory","analytics","documents","evaluation","maintenance","photo_discovery","illustration","chart","diagram","video"]
    catalogs={}
    for name in ("engine_candidates","visual_engine_candidates"):
        catalogs[name]=len(json.loads((ROOT/"config"/(name+".json")).read_text())["candidates"])
    return {"workflow":master.report(db,run),"candidate_counts":catalogs,"approved_routes":{cap:engine_evolution.route(db,cap,context,suite) for cap in caps},"live_providers_connected":False,"publish_enabled":False}
