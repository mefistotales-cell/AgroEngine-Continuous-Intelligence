"""Conservative comparison of structured, human-reviewed research observations."""
from decimal import Decimal
from collections import defaultdict
from app.visual_intelligence import number,https,required,savings

KEYS=("outcome","unit","population","intervention","comparator","duration","effect_measure")
def compare(observations):
    groups=defaultdict(list); rejected=[]; seen=set()
    for row in observations:
        try:
            key=tuple(required(row[k]).casefold() for k in KEYS)
            source=https(row["source"]); study=required(row["study_id"]).casefold()
            value=number(row["effect"]); low=number(row["ci_low"]); high=number(row["ci_high"])
            if not low<=value<=high:raise ValueError("Invalid confidence interval")
            if row.get("review_status")!="reviewed":raise ValueError("Human evidence review required")
            if (key,study) in seen:raise ValueError("Duplicate study")
            seen.add((key,study));groups[key].append((study,source,value,low,high))
        except (ValueError,KeyError,TypeError) as e:rejected.append({"study_id":row.get("study_id"),"reason":str(e)})
    out=[]
    for key,items in groups.items():
        positive=[x[0] for x in items if x[3]>0];negative=[x[0] for x in items if x[4]<0]
        out.append({"comparison":dict(zip(KEYS,key)),"studies":len(items),"sources":[x[1] for x in items],"positive":positive,"negative":negative,"inconclusive":len(items)-len(positive)-len(negative),"conflicting_directions":bool(positive and negative),"effect_range":[str(min(x[2] for x in items)),str(max(x[2] for x in items))],"pooled_effect":None,"independence_verified":False})
    return {"groups":out,"rejected":rejected,"publishable":False,"note":"Comparable labels are not proof of methodological comparability or independent samples; no meta-analysis performed."}

def turkey_screen(context):
    factors=("climate","soil","water","farm_scale","local_prices","infrastructure","regulation","animal_welfare_or_crop_health")
    states={k:context.get(k,"unknown") for k in factors}
    if any(v not in ("supported","constraint","unknown","not_applicable") for v in states.values()):raise ValueError("Invalid applicability status")
    return {"factors":states,"constraints":[k for k,v in states.items() if v=="constraint"],"missing":[k for k,v in states.items() if v=="unknown"],"recommendation":"local_pilot_and_expert_review_required","publishable":False}
def economic_scenario(quantity,baseline,new_cost,extra_cost=0):
    return {**savings(quantity,baseline,new_cost,extra_cost),"verified_local_prices":False,"publishable":False}
