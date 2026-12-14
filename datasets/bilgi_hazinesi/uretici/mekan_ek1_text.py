import sys,re,json,subprocess
pdf,out=sys.argv[1],sys.argv[2]
txt=subprocess.run(['pdftotext','-layout','-f','58','-l','63',pdf,'-'],capture_output=True,text=True).stdout
NUM=re.compile(r'^(?:\d{1,3}(?:\.\d{3})*|-)$')
res={};years=None;block=[]
def flush():
    global block
    if not block or years is None: block=[];return
    name=[];vals=None
    for l in block:
        toks=l.split()
        nums=[t for t in toks if NUM.match(t)]
        if len(nums)>=len(years)-2 and len(nums)>=10:
            # name tokens before first number
            i=0
            while i<len(toks) and not NUM.match(toks[i]): name.append(toks[i]); i+=1
            vals=toks[i:]
        else:
            name+=toks
    if vals:
        nm=' '.join(name)
        if len(vals)!=len(years): print('UYARI uzunluk',nm,len(vals),file=sys.stderr)
        res.setdefault(nm,{}).update({y:v for y,v in zip(years,vals)})
    elif name: print('ADSIZ/DEĞERSİZ',' '.join(name),file=sys.stderr)
    block=[]
for l in txt.split('\n'):
    s=l.strip()
    if s.startswith('Tarımsal Alet') and re.search(r'\b(1991|2004)\b',s):
        flush(); years=re.findall(r'\b(?:19|20)\d\d\b',s); continue
    if s in('Makine',) or s.startswith('Ek Tablo') or s=='' or re.fullmatch(r'\d{1,3}',s):
        flush(); continue
    block.append(s)
flush()
json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
print(len(res))
for k,v in res.items(): print(k,len(v))
