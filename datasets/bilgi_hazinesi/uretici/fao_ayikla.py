import csv,sys,json,collections
qcl,asti,out=sys.argv[1:4]
def tr(a): return 'Türkiye' if ('rkiye' in a and a.startswith('T')) else a
T=[];W={}
YS=[str(y) for y in range(2015,2025)]
with open(qcl,encoding='latin-1') as fh:
    for x in csv.DictReader(fh):
        a=x['Area']
        if 'rkiye' in a and a.startswith('T'):
            for y in YS:
                v=x.get('Y'+y); f=x.get('Y'+y+'F')
                if v not in(None,''): T.append(dict(item=x['Item'],cpc=x['Item Code (CPC)'].strip("'"),el=x['Element'],unit=x['Unit'],y=y,v=float(v),f=f))
        elif a=='World' and x['Element']=='Production':
            W[x['Item']]={y:(x.get('Y'+y),x.get('Y'+y+'F')) for y in ('2023','2022')}
A=[]
with open(asti,encoding='latin-1') as fh:
    for x in csv.DictReader(fh):
        A.append({k:x[k] for k in x})
ast=[r for r in A if tr(r['Area'])=='Türkiye']
cmp_=[r for r in A if r['Degree']=='Total' and r['Sex']=='Total' and r['Institution'].startswith('Government, Higher') and r['Area'] in('World','Europe','Greece','Italy','Bulgaria','Romania','Hungary','Iran (Islamic Republic of)','Azerbaijan','Georgia','Egypt','Morocco','Brazil','India','China','Southern Europe','Western Asia')]
print(len(T),collections.Counter(t['f'] for t in T),len(ast),len(cmp_))
print(list(A[0].keys()))
json.dump(dict(T=T,W=W,ast=ast,cmp=cmp_),open(out,'w'),ensure_ascii=False)
