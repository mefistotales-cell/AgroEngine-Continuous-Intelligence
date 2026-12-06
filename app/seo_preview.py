"""Editorial metadata preview, not publication or search ranking assurance."""
import json,re
from pathlib import Path
from urllib.parse import urlsplit
from app.category_map import CATEGORIES
def preview(item):
    title=" ".join(item["title"].split())
    if not title or item["suggested_category"] not in CATEGORIES:raise ValueError("Invalid metadata")
    u=urlsplit(item["url"])
    if u.scheme!="https" or not u.hostname:raise ValueError("Invalid source")
    return {"source_url":item["url"],"source_title":title,"title_suggestion":title[:70].rstrip(),"category":item["suggested_category"],"language":item.get("language"),"description":None,"canonical_url":None,"schema_type_suggestion":"Article","missing":["original Turkish editorial title","verified description","author","publication URL","editorial evidence"],"publishable":False}
def run(output):
    p=Path(output)
    data=json.loads((p/"source-intake.json").read_text())
    result={"previews":[preview(i) for i in data["candidates"]],"publish_enabled":False,"indexing_requested":False}
    (p/"seo-preview.json").write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps({"metadata_previews":len(result["previews"]),"publish_enabled":False}))
    return result
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
