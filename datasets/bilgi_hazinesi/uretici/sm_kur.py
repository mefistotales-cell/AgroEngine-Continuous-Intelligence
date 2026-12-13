import json,sys,ast
def tsb(d):
    out=[]
    for k,il,y,kod,ad,m in d['v']:
        ek=m.get('Ekilen Alan'); ur=m.get('Üretim Miktarı')
        if ek is None and ur is None: continue
        out.append([il,y,kod,ad,ek,ur])
    return out
def tmy(d):
    out=[]
    for k,il,y,kod,ad,m in d['v']:
        r=[m.get(x) for x in ('Toplu Meyveliklerin Alanı','Üretim Miktarı','Verim','Meyve Veren Yaşta Ağaç Sayısı','Meyve Vermeyen Yaşta Ağaç Sayısı')]
        if all(v is None for v in r): continue
        out.append([il,y,kod,ad]+r)
    return out
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='cmp':
        src=open('xl_kod/ek2.py',encoding='utf-8').read().split('\n')
        old={l[:3]:ast.literal_eval(l[6:]) for l in src if l.startswith(('TSB = ','TMY = '))}
        a=tsb(json.load(open('xl_kod/tuik_sebze.json'))); b=tmy(json.load(open('xl_kod/tuik_meyve.json')))
        print(len(a),len(old['TSB']),sorted(map(tuple,a))==sorted(map(tuple,old['TSB'])))
        print(len(b),len(old['TMY']),sorted(map(tuple,b))==sorted(map(tuple,old['TMY'])))
