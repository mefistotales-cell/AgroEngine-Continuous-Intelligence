"""Deterministic research dossier draft; not an autonomous editorial writer."""
import json
from pathlib import Path
from html import escape

def text(value):
    return " ".join(str(value or "").split()).replace("|","/")

def build(base,news,discovery,evidence):
    lines=["# Türkiye tarım ekonomisi: araştırma dosyası","",
           "Durum: İNCELEME TASLAĞI — yayınlanamaz.","",
           "## Ekonomik göstergeler","",
           "| Gösterge | Dönem | Değer | Kaynak |","|---|---|---:|---|"]
    claims=[]
    for key,label,unit in [("worldbank_fertilizer","Gübre tüketimi","kg/ha"),("worldbank_agriculture","Tarım, ormancılık ve balıkçılık katma değer payı","%")]:
        s=base["sources"].get(key,{})
        if s.get("status")!="ok" or not s.get("observations"):continue
        row=max(s["observations"],key=lambda r:r["year"])
        claims.append({"indicator":key,"value":row["value"],"year":row["year"],"unit":unit,"source":s["url"],"status":"provider_observation_review_required"})
        lines.append(f'| {label} | {text(row["year"])} | {float(row["value"]):.2f} {unit} | {text(s["url"])} |')
    lines+=["","## Güncel haber adayları","", "Başlıklar keşif kaydıdır; olaylar doğrulanmış değildir.",""]
    for item in news.get("candidates",[])[:12]:
        lines.append("- "+text(item.get("title"))+" — "+text(item.get("published"))+" — "+text(item.get("url")))
    lines+=["","## Bilimsel araştırma kapsamı",""]
    for name,s in evidence.get("dossiers",{}).items():
        lines.append("- "+text(name)+": "+str(s.get("dossier",{}).get("distinct_records",0))+" özet kaydı. Bulgular doğrulanmadı.")
    lines+=["","## Görsel planı","", "Fotoğraf adayları: "+str(discovery.get("sources",{}).get("openverse",{}).get("count",0))+". Kaynak, lisans ve bağlam incelemesi zorunlu.","",
            "Grafikler: Dünya Bankası gözlemlerinden üretilen SVG dosyaları, varsa.","",
            "## Türkiye için inceleme soruları","",
            "- Bölgesel üretim ve girdi maliyeti nasıl değişiyor?",
            "- Teknoloji kullanımının gerçek maliyeti ve ölçülebilir faydası nedir?",
            "- İklim, su, toprak ve işletme ölçeği uygulamayı sınırlandırıyor mu?","",
            "## Yayın öncesi eksikler","","Bağımsız kaynak karşılaştırması, yerel veriler, bilimsel etki incelemesi, görsel izinleri ve editoryal onay tamamlanmadı."]
    return "\n".join(lines)+"\n",{"claims":claims,"publishable":False,"status":"review_draft","editorial_verified":False}

def run(output):
    p=Path(output)
    def load(name):return json.loads((p/(name+".json")).read_text())
    draft,report=build(load("report"),load("news-report"),load("discovery-report"),load("evidence-report"))
    (p/"article-draft.md").write_text(draft)
    (p/"article-draft.html").write_text('<!doctype html><html lang="tr"><meta charset="utf-8"><title>İnceleme taslağı</title><main style="max-width:850px;margin:auto;padding:20px;white-space:pre-wrap;font:16px system-ui">'+escape(draft)+'</main></html>')
    (p/"article-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({"draft_created":True,"source_observations":len(report["claims"]),"publishable":False}))
    return report
if __name__=="__main__":
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
