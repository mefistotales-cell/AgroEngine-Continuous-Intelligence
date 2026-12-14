import sys,json,re,collections
# kullanım: out.json dosya...
out=collections.defaultdict(dict); birim={}; cak=[]
for f in sys.argv[2:]:
    L=open(f,encoding='utf-8-sig').read().split('\n')
    iller=[x.rsplit('-',1)[0] for x in L[1].split('|')[3:] if x]
    konu=None
    for l in L[4:]:
        c=l.split('|')
        if len(c)<4: continue
        if c[0]: konu=c[0]
        if c[1]: ol_raw=c[1]
        if not c[2].strip(): continue
        m=re.match(r'(.+?) ve (\d[\d.]*)\s+\((.*)\) - (.+)$',ol_raw); ol,kod,ad,bir=m.groups(); birim[ol]=bir; y=int(c[2])
        for il,v in zip(iller,c[3:]):
            if v.strip():
                k=(konu,il,y,kod.rstrip('.'),ad)
                if ol in out[k] and out[k][ol]!=float(v): cak.append((k,ol,out[k][ol],float(v)))
                out[k][ol]=float(v)
print('kayıt',len(out),'yıllar',sorted({k[2] for k in out}),'çakışma',len(cak),cak[:3]); print('birimler',birim)
json.dump({'birim':birim,'v':[list(k)+[d] for k,d in out.items()]},open(sys.argv[1],'w'),ensure_ascii=False)
