import zipfile,csv,io,sys,json,collections
z=zipfile.ZipFile(sys.argv[1]); out_=sys.argv[2]; ymin=int(sys.argv[3])
n=[i.filename for i in z.infolist() if i.filename.endswith('All_Data.csv')][0]
r=csv.DictReader(io.TextIOWrapper(z.open(n),encoding='latin-1'))
yc=[f for f in r.fieldnames if f.startswith('Y') and f[1:].isdigit()]
out=[];c=collections.Counter();el=collections.Counter()
for x in r:
    a=x['Area']
    if a.startswith('T') and 'rkiye' in a:
        for f in yc:
            if int(f[1:])<ymin: continue
            v=x.get(f); fl=x.get(f+'F')
            if v not in(None,''): out.append([x['Item']+' [FAO kod '+x['Item Code']+']',x['Element'],x['Unit'],f[1:],float(v),fl]); c[fl]+=1; el[(x['Element'],x['Unit'])]+=1
print(n,len(out),c); print(el.most_common())
print(len(set(o[0] for o in out)),'kalem')
json.dump(out,open(out_,'w'),ensure_ascii=False)
