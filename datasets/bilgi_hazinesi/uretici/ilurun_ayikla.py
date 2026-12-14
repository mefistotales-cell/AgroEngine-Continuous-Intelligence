import sys,json,re,collections
out=collections.defaultdict(dict)
for f in sys.argv[2:]:
    L=open(f,encoding='utf-8-sig').read().split('\n')
    iller=[x.rsplit('-',1)[0] for x in L[1].split('|')[3:] if x]
    for l in L[4:]:
        c=l.split('|')
        if len(c)<4 or not c[1]: continue
        m=re.match(r'(Ekilen Alan|Hasat Edilen Alan|Verim|Üretim Miktarı) ve (\S+)\s+\((.*)\) - (.+)$',c[1]); ol,kod,ad,bir=m.groups(); y=int(c[2])
        for il,v in zip(iller,c[3:]):
            if v.strip():
                k=(il,y,kod.rstrip('.'),ad)
                assert ol not in out[k] or out[k][ol]==float(v), ('çakışma',k,ol)
                out[k][ol]=float(v)
bad=sum(1 for d in out.values() if all(x in d for x in ('Verim','Üretim Miktarı','Hasat Edilen Alan')) and d['Hasat Edilen Alan']>0 and abs(d['Üretim Miktarı']*1000/d['Hasat Edilen Alan']-d['Verim'])>max(2,0.02*d['Verim']))
S=lambda y,kods: sum(d.get('Üretim Miktarı',0) for (il,yy,kod,ad),d in out.items() if yy==y and kod in kods)
print('anahtar',len(out),'yıllar',sorted({k[1] for k in out}),'verim uyumsuz',bad)
for y in sorted({k[1] for k in out}): print(y,'buğday',S(y,('01.11.11.00.00','01.11.12.00.00')),'arpa',S(y,('01.11.31.00.01','01.11.31.00.02')),'mısır',S(y,('01.11.20.00.00',)))
json.dump([[k[0],k[1],k[2],k[3],d] for k,d in out.items()],open(sys.argv[1],'w'),ensure_ascii=False)
