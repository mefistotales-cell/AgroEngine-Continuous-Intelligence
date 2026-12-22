"""Bounded discovery of dated news entries in publisher-declared sitemaps."""
from defusedxml import ElementTree as ET
from urllib.parse import urljoin
from app.research_network import intake
from app.category_map import classify,classify_topic
from app.konu_kapisi import tarim_basligi

def local(tag):return tag.split("}")[-1]
def value(node,key):
    for child in node:
        if local(child.tag)==key:return (child.text or "").strip()
    return ""
def parse(raw,source,day,date_value):
    root=ET.fromstring(raw);items=[];children=[]
    for node in root:
        if local(node.tag)=="sitemap":
            loc=value(node,"loc")
            if loc:children.append(loc)
        if local(node.tag)!="url":continue
        loc=value(node,"loc")
        # Only explicit Google News sitemap publication date, never lastmod.
        news=next((c for c in node if c.tag=="{http://www.google.com/schemas/sitemap-news/0.9}news"),None)
        if news is None:continue
        # Genel haber sitesinde yalnız başlığında tarım terimi geçenler (akış ve liste yollarıyla aynı süzgeç).
        if source.get("filter")=="agri_only" and not tarim_basligi(value(news,"title")):continue
        try:
            stamp=date_value(value(news,"publication_date"))
            classification=classify_topic(value(news,"title"),"",source.get("topics",[]))
            topic=classification["topic"]
            item=intake(dict(url=loc,publisher=source["name"],title=value(news,"title"),published=stamp,region=source["region"],topic=topic,language=source["language"],topic_review_required=True),day)
            items.append({**item,**classification,**classify(item["title"],"",source["region"],source.get("topics",[])),"discovery_method":"news_sitemap"})
        except (ValueError,TypeError,AttributeError,IndexError):continue
        if len(items)>=30:break
    return items,children

def discover(source,day,robots,hosts,fetch,allowed,date_value,agent):
    declared=source.get("sitemap_urls") or ([source["sitemap_url"]] if source.get("sitemap_url") else robots.site_maps() or [])
    queue=list(dict.fromkeys(declared))[:3];seen=set();items=[];successful=[]
    while queue and len(seen)<4 and len(items)<30:
        url=queue.pop(0)
        if url in seen or not allowed(url,hosts) or not robots.can_fetch(agent,url):continue
        seen.add(url)
        try:
            raw,_=fetch(url,hosts)
            found,children=parse(raw,source,day,date_value)
            items.extend(x for x in found if allowed(x["url"],hosts) and robots.can_fetch(agent,x["url"]))
            successful.append(url)
            # News-specific indexes first; bounded requests regardless of index size.
            queue.extend(sorted(children,key=lambda x:("news" not in x.lower(),x))[:2])
        except Exception:continue
    return {"name":source["name"],"status":"ok" if items else ("sitemap_no_dated_news" if successful else "no_feed_discovered"),"method":"news_sitemap","sitemaps_read":successful,"items":items[:30]}
