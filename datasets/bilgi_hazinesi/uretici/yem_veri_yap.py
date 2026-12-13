import sys,json,re
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from pdf_tablo import tablo,tablo_satir,tnum,NUM
P='up_yem/belge.txt'; L=open(P,encoding='utf-8').read().split('\n'); D={}
D['E6']=[[int(a),v] for a,v,ok,k in tablo_satir(L,6663,4)]
L7=[l for l in L]
R=tablo_satir(L[:6791],6740,4,r'^\s*([A-ZÇŞĞÜÖİ][^\d]+?)\s{2,}',bitis=('Kaynak',))+tablo_satir(L,6791,4,r'^\s*([A-ZÇŞĞÜÖİ][^\d]+?)\s{2,}',bitis=('Kaynak',))
D['E7']=[[a,v] for a,v,ok,k in R if ok and a not in ('İl Adı',)]
print('E7 il',len(D['E7']),D['E7'][-2:], 'hatalı',[a for a,v,ok,k in R if not ok])
def yil_tablo(ln):
    t,ys,rows,_=tablo(L,ln-1); return dict(baslik=t,yillar=ys,satirlar=[[a,{str(y):v for y,v in d.items() if isinstance(y,int)}] for a,c,d in rows if '_çakışma' not in d])
for k,ln in (('E8',6833),('E9',6852),('E10',6865),('E12',7045),('E13',7109),('E14',7193),('E15',7247),('E18',7463)): D[k]=yil_tablo(ln)
D['E8']['satirlar']=[r for r in D['E8']['satirlar']]
# E13: etiketler E12 sırasıyla
ad12=[r[0] for r in D['E12']['satirlar']]
assert len(D['E13']['satirlar'])==len(ad12),(len(D['E13']['satirlar']),len(ad12))
for r,a in zip(D['E13']['satirlar'],ad12): r[0]=a
ad14=[r[0] for r in D['E14']['satirlar']]; print('E14 n',len(ad14),'E15 n',len(D['E15']['satirlar']))
for k in ('E12','E14','E15'):
    for r in D[k]['satirlar']: r[0]=r[0].replace('- ','').replace('Bitksel','Bitkisel')
for r in D['E13']['satirlar']: r[0]=r[0].replace('Bitksel','Bitkisel')
# grup toplam denetimi
for k in ('E12','E13','E14','E15'):
    S={r[0]:r[1] for r in D[k]['satirlar']}
    for y in D[k]['yillar']:
        y=str(y); g=sum((S.get(n,{}).get(y) or 0) for n in ('Hammaddeler','Hazır yemler','Katkı maddeleri')); t=S['Genel Toplam'].get(y)
        if abs(g-t)>2: print('  GRUP FARKI',k,y,g,t)
# E18 ATK düzelt
E18=[]; atk=iter(['ATK (%28 protein)','ATK (%36 protein)'])
for a,d in D['E18']['satirlar']:
    if a.startswith('ATK ('): continue
    if a=='protein)': a=next(atk)
    E18.append([a,d])
D['E18']['satirlar']=E18; print('E18',[a for a,d in E18])
# E16
D['E16']=[[int(a.split()[0]),v] for a,v,ok,k in tablo_satir(L,7292,6) if ok]
# E17 aylık: 4 blok
R=tablo_satir(L,7379,12); ad=['Etlik piliç yemi','Yumurta yemi','Süt yemi','Besi yemi']; E17=[]; b=-1; prev=9999
for a,v,ok,k in R:
    y=int(a)
    if y<prev: b+=1
    prev=y; E17.append([ad[b],y,v,ok])
D['E17']=E17; print('E17',len(E17),set(r[0] for r in E17),[r for r in E17 if not r[3]])
# E5 fabrika
E5=[[a,v] for a,v,ok,k in tablo_satir(L,6610,5) if ok and not k and int(a)<2017]
E5+= [[ '2017',[1323,None,28001,None,80]],['2018',[1364,3,29114,4,83]],['2019',[1414,4,29669,2,84]]]
D['E5']=E5
# T15, T14, T30
D['T15']=[[int(a),v] for a,v,ok,k in tablo_satir(L,2302,7)]
T14=[]
for l in L[2160:2175]:
    toks=list(NUM.finditer(l))
    if len(toks)>=4 and not re.match(r'\s*(19|20)\d\d',l.strip()[:4]):
        ad_=l[:toks[0].start()].strip()
        if ad_: T14.append([ad_,[tnum(t.group(1)) for t in toks]])
D['T14']=T14
T30=[]
for l in L[3722:3745]:
    if l.strip().startswith('Kaynak'): break
    toks=list(NUM.finditer(l))
    if len(toks)==3: T30.append([l[:toks[0].start()].strip()]+[tnum(t.group(1)) for t in toks])
D['T30']=T30
# T39: yalnız çiftçi, destek tutarı, toplam alan
T39=[]
for l in L[4539:4560]:
    m=re.match(r'\s*((?:19|20)\d\d)\s',l)
    if m:
        toks=[tnum(t.group(1)) for t in NUM.finditer(l)][1:]
        T39.append([int(m.group(1)),toks[0],toks[1],toks[-1]])
D['T39']=T39
json.dump(D,open('xl_kod/yem_veri.json','w'),ensure_ascii=False)
print('E6',len(D['E6']),'E16',len(D['E16']),D['E16'][-1],'E5',len(E5),'T15',D['T15'][-1],'T14',T14,'T30',len(T30),'T39',T39)
# E6 denetimi
print('E6 toplam farkı',[(y,v) for y,v in D['E6'] if None not in v and abs(sum(v[:3])-v[3])>2][:5])
print('E7 toplam farkı',[(a,v) for a,v in D['E7'] if abs(sum(x or 0 for x in v[:3])-(v[3] or 0))>2][:5], 'il toplamı', sum(v[3] or 0 for a,v in D['E7'] if a not in ('Toplam','Genel Toplam')))
