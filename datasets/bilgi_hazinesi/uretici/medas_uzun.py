import sys,json,re,os,collections
# kullanım: out.json dosya... ; çıktı: [dosya, konu, onek, kod, ad, birim, yil, sutun, deger]
RX=re.compile(r'^(?:(.+) ve )?(\d[\d.]*)\s*\((.*)\)(?:\s+ve\s+(.+)|\s+-\s+(.+))?$')
out=[];hata=collections.Counter();seen={}
for f in sys.argv[2:]:
    L=open(f,encoding='utf-8-sig').read().split('\n')
    s1=L[1].split('|'); s2=L[2].split('|')
    aylik=any(x.strip() for x in s2[3:])
    cols=[]
    il0=None
    for i in range(3,len(s1)):
        if s1[i].strip(): il0=s1[i].rsplit('-',1)[0]
        if aylik: cols.append((il0, s2[i] if i<len(s2) else ''))
        else: cols.append((s1[i].rsplit('-',1)[0] if s1[i].strip() else None, None))
    konu=kal=None
    for l in L[4:]:
        c=l.split('|')
        if len(c)<4: continue
        if c[0]: konu=c[0].strip()
        if c[1]: kal=c[1].strip()
        if not c[2].strip(): continue
        m=RX.match(kal)
        if m: on,kod,ad,b1,b2=m.groups(); bir=b1 or b2
        else: on,kod,ad,bir=None,None,kal,None; hata[(os.path.basename(f),kal)]+=1
        y=int(c[2])
        for (il,ay),v in zip(cols,c[3:]):
            if not v.strip() or il is None: continue
            k=(konu,on,kod and kod.rstrip('.'),ad,bir,y,il,ay)
            fv=float(v)
            if k in seen and seen[k]!=fv: hata[('ÇAKIŞMA',)+k]+=1
            seen[k]=fv
            out.append([os.path.basename(os.path.dirname(f))+'/'+os.path.basename(f),konu,on,kod and kod.rstrip('.'),ad,bir,y,il,ay,fv])
# tekilleştir
u={};[u.__setitem__(tuple(r[1:9]),r) for r in out]
print('ham',len(out),'tekil',len(u)); print('eşleşmeyen kalem',[k for k in hata if k[0]!='ÇAKIŞMA'][:20]); print('çakışma',[k for k in hata if k[0]=='ÇAKIŞMA'][:5])
json.dump(list(u.values()),open(sys.argv[1],'w'),ensure_ascii=False)
