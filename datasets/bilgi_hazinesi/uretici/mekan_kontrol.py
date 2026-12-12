import sys,json
G=json.load(open(sys.argv[1]));M=json.load(open(sys.argv[2]));E1=json.load(open(sys.argv[3]))
def n(x):
    x=x.strip()
    if x in('-',''): return 0
    if '#' in x: return None
    return int(x.replace('.','').replace(' ',''))
out=[]
def f(*a): out.append(a); print(*a)
for k in['T2','T3','T4','T5']:
    for y,v in G[k].items():
        s=sum(n(x) for x in v[:-1]); t=n(v[-1])
        if abs(s-t)>3: f(k,y,'bileşen',s,'toplam',t,'fark',t-s)
pairs=[('T9','T8',1),('T11','T10',1),('T13','T12',0),('T15','T14',0)]
for a,b,col in pairs:
    for y,v in G[a].items():
        s=sum(n(x) for x in v); t=n(G[b][y][col])
        if s!=t: f(a,y,'ülke toplamı',s,b,t,'fark',t-s)
for k in['T22']:
    for y,v in G[k].items():
        s=sum(n(x) for x in v[:-1]); t=n(v[-1])
        if s!=t: f(k,y,s,t,t-s)
for k in['T23','T24']:
    for y,v in G[k].items():
        a=[n(x) for x in v]
        if a[1]+a[2]!=a[0]: f(k,y,'cari',a[0],a[1]+a[2])
        if a[4]+a[5]!=a[3]: f(k,y,'yatırım',a[3],a[4]+a[5])
# Ek2
for y,v in M['ek2'].items():
    a=[n(x) for x in v]
    if sum(a[1:])!=a[0]: f('Ek2',y,'bileşen',sum(a[1:]),'toplam',a[0],'fark',a[0]-sum(a[1:]))
    if y in G['T17'] and n(G['T17'][y][0])!=a[0]: f('Ek2-T17',y,a[0],G['T17'][y][0])
for y,v in M['ek3'].items():
    a=[n(x) for x in v]
    if a[1] and sum(a[1:])!=a[0]: f('Ek3',y,sum(a[1:]),a[0])
for y,v in G['T16'].items():
    if n(v[0])!=n(M['ek4'][y]): f('T16-Ek4',y,v,M['ek4'][y])
# Ek1 traktör vs Ek2 (1991-2001)
mp={'Traktör - El Traktörü (1-5 Bg)':1,'Traktör - El Traktörü (5 Bg’Den Fazla)':2,'Traktör - Dört Teker (1-10 Bg)':3,'Traktör - Dört Teker (11-24 Bg)':4,'Traktör - Dört Teker (25-34 Bg)':5,'Traktör - Dört Teker (35-50 Bg)':6,'Traktör - Dört Teker (50 Bg’Den Fazla)':7}
for nm,i in mp.items():
    for y,v in E1[nm].items():
        if n(v)!=n(M['ek2'][y][i]): f('Ek1-Ek2',nm,y,v,M['ek2'][y][i])
pal=['Traktör - Tırtıllı (1-25 Bg)','Traktör - Tırtıllı (26-40 Bg)','Traktör - Tırtıllı (41-60 Bg)','Traktör - Tırtıllı (60 Bg’Den Fazla)']
for y in M['ek2']:
    if y in E1[pal[0]]:
        s=sum(n(E1[p][y]) for p in pal)
        if s!=n(M['ek2'][y][10]): f('Ek1tırtıllı-Ek2paletli',y,s,M['ek2'][y][10])
bic=E1['Biçerdöver (Kendi Yürür Biçerdöver)']
for y,v in bic.items():
    if y in M['ek3'] and n(v)!=n(M['ek3'][y][0]): f('Ek1-Ek3 biçerdöver',y,v,M['ek3'][y][0])
for y,v in M['ek2'].items():
    if y in G['T6']: pass
# yıl içi sıçramalar Ek4
json.dump(out,open(sys.argv[4],'w'),ensure_ascii=False)
