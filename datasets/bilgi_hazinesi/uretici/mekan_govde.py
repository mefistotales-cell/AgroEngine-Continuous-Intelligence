import sys,re,json
L=open(sys.argv[1],encoding='utf-8').read().split('\n')
def blok(bas,son,ncol):
    out={}
    for l in L[bas-1:son]:
        m=re.match(r'^\s*((?:19|20)\d\d)\s+(.*)$',l)
        if not m: continue
        t=m.group(2).split()
        if len(t)==ncol+1 and re.fullmatch(r'\d{1,3}',t[-2]) and re.fullmatch(r'\d{3}',t[-1]):
            print('BOŞLUK-BİRLEŞTİR',bas,m.group(1),t[-2:],file=sys.stderr); t=t[:-2]+[t[-2]+'.'+t[-1]]
        if len(t)!=ncol: print('UYARI',bas,m.group(1),t,file=sys.stderr); continue
        out[m.group(1)]=t
    return out
D={}
def bul(baslik):
    for i,l in enumerate(L):
        if l.strip().startswith(baslik) and '....' not in l: return i+1
    raise SystemExit('yok '+baslik)
spec={'T1':('Tablo 1. Dünya',6),'T2':('Tablo 2. Ülkeler',8),'T3':('Tablo 3. Ülkeler',8),'T4':('Tablo 4. Ülkeler',8),'T5':('Tablo 5. Ülkeler',8),
'T6':('Tablo 6. Traktör',2),'T8':('Tablo 8.',2),'T9':('Tablo 9.',6),'T10':('Tablo 10.',2),'T11':('Tablo 11.',6),'T12':('Tablo 12.',1),
'T13':('Tablo 13.',6),'T14':('Tablo 14.',1),'T15':('Tablo 15.',6),'T16':('Tablo 16.',1),'T17':('Tablo 17.',2),'T22':('Tablo 22.',6),'T23':('Tablo 23.',6),'T24':('Tablo 24.',6)}
for k,(b,n) in spec.items():
    s=bul(b); e=next(i for i in range(s,len(L)) if L[i].strip().startswith('Kaynak'))
    if k=='T1': D[k]=dict(zip(L[s].split(),L[s+2].split())); continue
    D[k]=blok(s,e+1,n)
# T24 2010 "6 986" fix detection
json.dump(D,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
for k,v in D.items(): print(k,len(v),list(v.items())[:2])
