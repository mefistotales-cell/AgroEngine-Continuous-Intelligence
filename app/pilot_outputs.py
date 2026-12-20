"""Render and archive pilot evidence without marking editorial checks complete."""
import json, hashlib, html
from pathlib import Path
import duckdb
from app.visual_intelligence import chart, percent_change

def run(output):
    p=Path(output); data=json.loads((p/"report.json").read_text()); news=json.loads((p/"news-report.json").read_text())
    from app.consistency import connect_archive_db
    db=connect_archive_db(p/"research.duckdb")
    db.execute("CREATE TABLE IF NOT EXISTS news(url VARCHAR, digest VARCHAR, payload JSON, PRIMARY KEY(url,digest))")
    db.execute("CREATE TABLE IF NOT EXISTS observations(indicator VARCHAR, year VARCHAR, value DOUBLE, source VARCHAR, PRIMARY KEY(indicator,year,value))")
    for item in news["candidates"]:
        payload=json.dumps(item,sort_keys=True,ensure_ascii=False)
        db.execute("INSERT OR IGNORE INTO news VALUES (?,?,?)",[item["url"],hashlib.sha256(payload.encode()).hexdigest(),payload])
    charts=[]
    for key,title,unit in [("worldbank_fertilizer","Türkiye gübre tüketimi","kg/ha"),("worldbank_agriculture","Tarım, ormancılık ve balıkçılığın GSYH payı","%")]:
        s=data["sources"][key]
        if s["status"]!="ok":continue
        rows=sorted(s["observations"],key=lambda r:r["year"])
        for r in rows:db.execute("INSERT OR IGNORE INTO observations VALUES (?,?,?,?)",[key,r["year"],r["value"],s["url"]])
        if len(rows)<2:continue
        model=chart([dict(label=r["year"],value=r["value"],unit=unit,date=r["year"]+"-01-01",source=s["url"]) for r in rows],title,unit)
        charts.append(model)
        vals=[float(r["value"]) for r in rows];lo=min(0,min(vals));hi=max(vals);span=hi-lo or 1
        xy=[(65+i*470/(len(rows)-1),240-(v-lo)*180/span) for i,v in enumerate(vals)]
        esc=html.escape
        svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 320" role="img"><title>'+esc(title)+'</title><rect width="600" height="320" fill="white"/><g fill="#193c32" font-family="sans-serif"><text x="20" y="25" font-size="16">'+esc(title)+'</text><text x="20" y="45" font-size="12">'+esc(unit)+'</text><path d="M65 55V240H550" fill="none" stroke="#999"/><polyline fill="none" stroke="#187b61" stroke-width="3" points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in xy)+'"/>'
        for i,(x,y) in enumerate(xy):
            svg+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3"/><text x="{x:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="10">{vals[i]:.1f}</text><text x="{x:.1f}" y="258" text-anchor="middle" font-size="10">{esc(rows[i]["year"])}</text>'
        svg+='<text x="20" y="295" font-size="12">Kaynak: Dünya Bankası | 0 tabanlı ölçek</text></g></svg>'
        (p/(key+".svg")).write_text(svg)
    count=db.execute("SELECT count(*) FROM news").fetchone()[0]; db.close()
    result={"archived_news_versions":count,"charts":charts,"publication_enabled":False,"editorial_verified":False}
    (p/"outputs-report.json").write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({"archived_news_versions":count,"charts":len(charts),"publication_enabled":False}))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
