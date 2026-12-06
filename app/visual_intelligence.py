"""Editorial visual plans and deterministic calculations; no downloading or publishing."""
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit
from datetime import date

def required(value):
    if not isinstance(value,str) or not value.strip(): raise ValueError("Missing text")
    return value.strip()

def https(value):
    u=urlsplit(required(value))
    if u.scheme!="https" or not u.hostname or u.username or u.password: raise ValueError("HTTPS source required")
    return value

def number(value):
    try: n=Decimal(str(value))
    except (InvalidOperation,ValueError): raise ValueError("Invalid number")
    if not n.is_finite(): raise ValueError("Finite number required")
    return n

def photo(item, used=()):
    """Metadata review only; the editor must actually verify rights and context."""
    kind=item.get("kind")
    if kind not in ("documentary","illustration"): raise ValueError("Unknown image kind")
    digest=required(item["digest"])
    if digest in used: raise ValueError("Repeated image")
    result={"kind":kind,"digest":digest,"alt":required(item["alt"]),"caption":required(item["caption"]),"status":"review","publishable":False}
    if kind=="documentary":
        for k in ("author","license","location","captured","rights_evidence"): result[k]=required(item[k])
        date.fromisoformat(result["captured"])
        result["source"]=https(item["source"])
        result["rights_evidence"]=https(result["rights_evidence"])
        result["label"]="Gerçek fotoğraf — kaynak ve bağlam doğrulaması gerekli"
    else:
        result["generator"]=required(item["generator"])
        result["label"]="Yapay zekâ ile üretilmiş temsili görsel"
    return result

def chart(points, title, unit, kind="line"):
    if kind not in ("line","bar"): raise ValueError("Unsupported chart")
    if not 2<=len(points)<=24: raise ValueError("2–24 points required")
    out=[]; seen=set()
    for p in points:
        label=required(p["label"])
        if label in seen: raise ValueError("Duplicate label")
        seen.add(label)
        if required(p["unit"])!=unit: raise ValueError("Mixed units")
        out.append({"label":label,"value":str(number(p["value"])),"source":https(p["source"]),"date":date.fromisoformat(p["date"]).isoformat()})
    if kind=="line" and any(a["date"]>=b["date"] for a,b in zip(out,out[1:])): raise ValueError("Dates must increase")
    return {"kind":kind,"title":required(title),"unit":required(unit),"points":out,"zero_baseline":kind=="bar","status":"review","publishable":False,"accessible_table":True}

def farm_margin(quantity, price, unit_cost):
    q,p,c=map(number,(quantity,price,unit_cost))
    if min(q,p,c)<0: raise ValueError("Nonnegative inputs required")
    return {"revenue":str(q*p),"cost":str(q*c),"margin":str(q*(p-c)),"unit_margin":str(p-c),"assumption":"Girdi fiyatları ve miktar sabit; birim maliyetin kapsamadığı giderler dahil değildir.","status":"scenario"}

def savings(quantity, baseline, new_cost, extra_cost=0):
    q,b,n,e=map(number,(quantity,baseline,new_cost,extra_cost))
    if min(q,b,n,e)<0: raise ValueError("Nonnegative inputs required")
    return {"gross_savings":str(q*(b-n)),"net_savings":str(q*(b-n)-e),"unit":"TL","status":"scenario","assumption":"Aynı üretim miktarı ve karşılaştırılabilir birim maliyetler."}

def percent_change(old,new):
    a,b=map(number,(old,new))
    if a<=0: raise ValueError("Positive baseline required")
    return (b-a)/a*100

def plan(category, paragraphs, has_numeric_data=False):
    required(category)
    if not paragraphs or any(not isinstance(x,str) or not x.strip() for x in paragraphs): raise ValueError("Paragraphs required")
    items=[{"type":"documentary_photo","after":0,"purpose":"Konuyu gerçek saha örneğiyle açıkla"}]
    if has_numeric_data:
        items.append({"type":"chart","after":min(1,len(paragraphs)-1),"purpose":"Doğrulanmış veriyi sade grafikle göster"})
    if category in ("Hayvancılık","Yem","Gübre","Tarım ekonomisi","Tarım makineleri","Tarımsal kredi ve finansman"):
        items.append({"type":"calculator","after":len(paragraphs)-1,"purpose":"Okuyucu kendi girdileriyle senaryo hesaplasın"})
    return {"category":category,"items":items,"publishable":False,"requires_editor":True}
