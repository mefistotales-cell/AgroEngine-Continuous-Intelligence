import sys,re,json
L=open(sys.argv[1],encoding='utf-8').read().split('\n')
def bul(b):
    for i,l in enumerate(L):
        if re.match(r'^\s*'+b,l) and '....' not in l: return i
def n(x):
    x=x.strip()
    if x in('-',''):return 0.0
    return float(x.replace('.','').replace(',','.'))
def satirlar(b,ny):
    i=bul(b);out={}
    for l in L[i+1:i+80]:
        if l.strip().startswith('Kaynak'):break
        m=re.match(r'^\s*([A-Za-zÇÖŞÜİçğıöşüÂâ. ()/]+?)\s+((?:[\d.,-]+\s+){%d}[\d.,-]+)\s*$'%(ny-1),l)
        if m and m.group(1).strip() not in('','Ürünler'): out[m.group(1).strip()]=m.group(2).split()
    return out
def yilsatir(b,nc):
    i=bul(b);out={}
    for l in L[i+1:i+60]:
        if l.strip().startswith('Kaynak'):break
        m=re.match(r'^\s*((?:19|20)\d\d)\s+(.*)$',l)
        if m and len(m.group(2).split())==nc: out[m.group(1)]=m.group(2).split()
    return out
D={}
D['t1']=yilsatir(r'Tablo 1\. Dünya Kesilen',5); D['t2']=yilsatir(r'Tablo 2\. Dünya Kırmızı',5)
for k,b in(('t3',r'Tablo 3\. Ülkelere'),('t4',r'Tablo 4\. Ülkelere'),('t5',r'Tablo 5\. Ülkelere')): D[k]=satirlar(b,11)
D['t9']=satirlar(r'Tablo 9\. Türkiye',10); D['t10']=yilsatir(r'Tablo 10\. Türkiye',5); D['t12']=satirlar(r'Tablo 12\. Ortalama',10)
D['t13']=yilsatir(r'Tablo 13\.Türkiye',6); D['t18']=satirlar(r'Tablo 18\. Türkiye',10); D['t19']=satirlar(r'Tablo 19\. Dana',7); D['t20']=satirlar(r'Tablo 20\. Koyun',7)
D['t21']=satirlar(r'Tablo 21\. Kırmızı',10); D['t22']=satirlar(r'Tablo 22\.Türkiye',9)
D['t14']=satirlar(r'Tablo 14\. Türkiye',9)
for k,v in D.items(): print(k,len(v),list(v)[:20])
json.dump(D,open(sys.argv[2],'w'),ensure_ascii=False)
# kontroller
print('--- kontrol')
for y,v in D['t10'].items():
    a=[n(x) for x in v]
    if abs(sum(a[:4])-a[4])>1: print('T10',y,sum(a[:4]),a[4])
t9=D['t9']
for i in range(10):
    s=sum(n(t9[k][i]) for k in('Sığır','Koyun','Keçi','Manda'))
    if abs(s-n(t9['Toplam'][i]))>1.5: print('T9',i,s,t9['Toplam'][i])
for k in('t3','t4','t5'):
    v=D[k]
    for i in range(11):
        s=sum(n(x[i]) for kk,x in v.items() if kk!='Toplam')
        if abs(s-n(v['Toplam'][i]))>3: print(k.upper(),i,round(s),v['Toplam'][i])
for k in('t1','t2'):
    for y,v in D[k].items():
        a=[n(x) for x in v]
        if abs(sum(a[:4])-a[4])>2: print(k.upper(),y,sum(a[:4]),a[4])
t21=D['t21']; ks=list(t21)
for i in range(10):
    a,b,c=(n(t21[k][i]) for k in ks[:3])
    if abs(a/b-c)>0.15: print('T21',i,a,b,round(a/b,1),c)
