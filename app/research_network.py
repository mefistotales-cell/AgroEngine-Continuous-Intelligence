"""Deterministic, read-only planning and evidence intake; no implicit web or publish calls."""
import json, re, hashlib
from pathlib import Path
from datetime import date, timedelta
from collections import Counter
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
TOPICS=('crops','livestock','feed','inputs','finance','market','machinery','technology','production','consumption','trade','economics','policy','science')
REGIONS=('ABD','Güney Amerika','Avrupa','Türkiye','Kanada','Asya','Afrika','Okyanusya','Dünya')
TERMS={
'en': ['crop farming','livestock dairy beef poultry','animal feed forage','fertilizer crop protection sector regulation','farm credit agricultural finance','farm market prices supply demand','farm machinery equipment','precision agriculture robotics','agricultural production yield','food consumption demand','agricultural trade','farm costs profitability','agricultural policy support','agricultural scientific research'],
'pt': ['produção agrícola','pecuária leite carne','ração forragem','fertilizantes defensivos regulamentação','crédito rural','mercado preços agrícolas','máquinas agrícolas','tecnologia agrícola','produção produtividade','consumo de alimentos','exportações agrícolas','custos rentabilidade rural','política agrícola','pesquisa agropecuária'],
'es': ['cultivos agrícolas','ganadería leche carne','alimentación animal forraje','fertilizantes fitosanitarios regulación','crédito agrícola','mercados precios agrícolas','maquinaria agrícola','tecnología agropecuaria','producción rendimiento','consumo alimentario','exportaciones agrícolas','costos rentabilidad agrícola','política agraria','investigación agropecuaria'],
'de': ['Pflanzenbau','Tierhaltung Milch Fleisch','Futtermittel','Düngemittel Pflanzenschutz Regulierung','Agrarfinanzierung','Agrarmarkt Preise','Landmaschinen','Agrartechnik Digitalisierung','Agrarproduktion Ertrag','Lebensmittelverbrauch','Agrarhandel','Produktionskosten Landwirtschaft','Agrarpolitik','Agrarforschung'],
'fr': ['grandes cultures','élevage lait viande','alimentation animale','engrais réglementation phytosanitaire','financement agricole','marchés agricoles prix','machinisme agricole','technologie agricole','production rendement agricole','consommation alimentaire','commerce agricole','coûts rentabilité agricole','politique agricole','recherche agricole'],
'nl': ['akkerbouw','veehouderij melk vlees','veevoer','meststoffen regelgeving','landbouwfinanciering','landbouwmarkt prijzen','landbouwmachines','landbouwtechnologie','landbouwproductie','voedselconsumptie','landbouwhandel','landbouwkosten','landbouwbeleid','landbouwonderzoek'],
'it': ['coltivazioni','allevamento latte carne','mangimi','fertilizzanti normativa fitosanitaria','credito agricolo','mercati agricoli prezzi','macchine agricole','tecnologia agricola','produzione agricola','consumi alimentari','commercio agricolo','costi redditività agricola','politica agricola','ricerca agricola'],
'tr': ['bitkisel üretim','hayvancılık süt et kanatlı','yem kaba yem','gübre zirai ilaç sektörü mevzuatı','tarımsal kredi finansman','tarım pazar fiyat arz talep','tarım makineleri ekipman','akıllı tarım robotik','tarımsal üretim verim','gıda tüketimi talep','tarım dış ticaret','tarım maliyet kârlılık','tarım politikası destek','tarımsal bilimsel araştırma'],
'el': ['καλλιέργειες','κτηνοτροφία γάλα κρέας','ζωοτροφές','λιπάσματα φυτοπροστατευτικά νομοθεσία','αγροτική χρηματοδότηση','αγροτική αγορά τιμές','γεωργικά μηχανήματα','γεωργική τεχνολογία','αγροτική παραγωγή απόδοση','κατανάλωση τροφίμων','αγροτικό εμπόριο','κόστος παραγωγής','αγροτική πολιτική','γεωργική έρευνα'],
'da': ['planteavl','husdyrbrug mælk kød','foder','gødning plantebeskyttelse regler','landbrugsfinansiering','landbrugsmarked priser','landbrugsmaskiner','landbrugsteknologi','landbrugsproduktion udbytte','fødevareforbrug','landbrugshandel','produktionsomkostninger landbrug','landbrugspolitik','landbrugsforskning'],
'sv': ['växtodling','djurhållning mjölk kött','foder','gödsel växtskydd regler','lantbruksfinansiering','jordbruksmarknad priser','lantbruksmaskiner','lantbruksteknik','jordbruksproduktion skörd','livsmedelskonsumtion','jordbrukshandel','produktionskostnader lantbruk','jordbrukspolitik','lantbruksforskning'],
'no': ['planteproduksjon','husdyrhold melk kjøtt','fôr','gjødsel plantevern regelverk','landbruksfinansiering','landbruksmarked priser','landbruksmaskiner','landbruksteknologi','landbruksproduksjon avling','matforbruk','landbrukshandel','produksjonskostnader landbruk','landbrukspolitikk','landbruksforskning'],
'fi': ['kasvinviljely','kotieläintalous maito liha','rehu','lannoitteet kasvinsuojelu sääntely','maatalouden rahoitus','maatalousmarkkinat hinnat','maatalouskoneet','maatalousteknologia','maataloustuotanto sato','elintarvikkeiden kulutus','maatalouskauppa','tuotantokustannukset maatalous','maatalouspolitiikka','maatalouden tutkimus'],
'pl': ['uprawy rolne','hodowla mleko mięso','pasze','nawozy środki ochrony roślin przepisy','kredyty rolnicze','rynek rolny ceny','maszyny rolnicze','technologie rolnicze','produkcja rolna plony','konsumpcja żywności','handel rolny','koszty produkcji rolnej','polityka rolna','badania rolnicze'],
'ru': ['растениеводство','животноводство молоко мясо','корма','удобрения средства защиты растений регулирование','агрокредитование','аграрный рынок цены','сельхозтехника','агротехнологии','сельхозпроизводство урожайность','потребление продовольствия','агроэкспорт','себестоимость сельхозпродукции','аграрная политика','аграрная наука'],
'zh': ['农业种植','畜牧奶牛','饲料','化肥农药法规','农业金融','农产品市场价格','农业机械','智慧农业','农业生产','食品消费','农产品贸易','农业成本收益','农业政策','农业科研'],
'ja': ['農業栽培','畜産酪農','飼料','肥料農薬規制','農業金融','農産物市場価格','農業機械','スマート農業','農業生産','食品消費','農産物貿易','農業経営費用','農業政策','農業研究']}
def registry(): return json.loads((ROOT/'config/global_sources.json').read_text())
def plan(day, topics=TOPICS, regions=REGIONS, history=None, per_cell=2):
    """Rotate candidate publishers; each region/topic also gets an unrestricted discovery query."""
    d=date.fromisoformat(day); history=history or {}; used=Counter(); out=[]
    if not 1<=per_cell<=5: raise ValueError('per_cell 1..5')
    for r in regions:
        if r not in REGIONS: raise ValueError('Unknown region')
        for t in topics:
            if t not in TOPICS: raise ValueError('Unknown topic')
            candidates=[s for s in registry() if s['region']==r and t in s['topics']]
            key=lambda s:(used[s['name']],history.get(s['name'],0),hashlib.sha256((day+s['name']+t).encode()).hexdigest())
            selected=sorted(candidates,key=key)[:per_cell]
            for s in selected:
                used[s['name']]+=1; out.append(dict(region=r,topic=t,source=s['name'],query=TERMS[s['language']][TOPICS.index(t)]+' site:'+urlsplit(s['homepage']).hostname,language=s['language'],since=(d-timedelta(days=29)).isoformat(),until=day,kind='seed'))
            langs=list(dict.fromkeys(s['language'] for s in candidates)) or {'Türkiye':['tr'],'Güney Amerika':['pt','es'],'Asya':['zh','ja','en'],'Avrupa':['en','de','fr','es']}.get(r,['en'])
            for lang in langs:
                out.append(dict(region=r,topic=t,source=None,query=TERMS[lang][TOPICS.index(t)],language=lang,since=(d-timedelta(days=29)).isoformat(),until=day,kind='discovery'))
    return out

def intake(item, asof, days=30):
    """Reject ambiguous or stale candidates. Evidence verification remains an editorial step."""
    for k in ('url','publisher','title','published','region','topic'):
        if not isinstance(item.get(k),str) or not item[k].strip(): raise ValueError('Missing '+k)
    u=urlsplit(item['url']); d=date.fromisoformat(item['published']); end=date.fromisoformat(asof)
    if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError('HTTPS required')
    if not end-timedelta(days=days-1)<=d<=end: raise ValueError('Outside date window')
    if item['region'] not in REGIONS or item['topic'] not in TOPICS: raise ValueError('Unknown coverage')
    return {**item,'status':'unverified','publishable':False}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--date',required=True); parser.add_argument('--output',required=True); args=parser.parse_args()
    jobs=plan(args.date); Path(args.output).write_text(json.dumps(jobs,ensure_ascii=False,indent=2)+'\n'); print(f'{len(jobs)} query tasks; no network or publishing performed')
