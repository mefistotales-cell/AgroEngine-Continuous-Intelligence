import re,sys,json,statistics
NUM=re.compile(r'(?<![\w.,])(-|\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(?![\w.,%])')
YR=re.compile(r'(?<!\d)((?:19|20)\d\d)(?:\*|\(\d\))?(?!\d)')
CODE=re.compile(r'^\d{1,6}( ?/ ?\d)?$')
def tnum(s):
    if s=='-': return None
    return float(s.replace('.','').replace(',','.'))
def tablo(lines,start,end=None,hdr=None):
    i=start; title=lines[i].strip()
    j=i+1
    while j<len(lines) and not lines[j].strip().startswith('Kaynak') and (end is None or j<end): j+=1
    body=[l for l in lines[i+1:j] if 'Sektör Politika Belgesi' not in l and not re.fullmatch(r'\s*\d{1,3}\s*',l)]
    hi=None
    for k,l in enumerate(body):
        if len(YR.findall(l))>=(hdr or 3): hi=k; break
    if hi is None: return title,None,[],body
    hl=body[hi]; ys=[(int(m.group(1)),m.start(1),m.end(1)) for m in YR.finditer(hl)]
    years=[y for y,_,_ in ys]; n=len(years); first_start=ys[0][1]
    parsed=[]
    for l in body[hi+1:]:
        if not l.strip(): continue
        toks=[(m.group(1),m.start(1),m.end(1)) for m in NUM.finditer(l)]
        code=None
        if toks and len(toks)>=n+1 and CODE.match(toks[0][0]) and len(toks)==n+1:
            code=toks[0][0]; toks=toks[1:]
        elif toks and len(toks)<=n and CODE.match(toks[0][0]) and toks[0][2] < first_start-4 and len(toks)>1:
            code=toks[0][0]; toks=toks[1:]
        vt=[t for t in toks if t[2]>=first_start-6] if code is None else toks
        if code is None and toks and not vt: vt=[]
        if vt:
            lab=l[:(toks[0][1] if code is None else l.find(code))].strip() if toks else l.strip()
            parsed.append(['row',lab,code,vt]+([ [t for t in NUM.finditer(l) if t.group(1)==code][0].end(1) ] if code else []))
        else: parsed.append(['txt',l.strip()])
    # sütun konumları: tam satırlardan
    cols=[[] for _ in range(n)]
    for p in parsed:
        if p[0]=='row' and len(p[3])==n:
            for q,t in enumerate(p[3]): cols[q].append(t[2])
    ends=[statistics.median(c) if c else ys[q][2] for q,c in enumerate(cols)]
    cpos=[l_.find(p[2])+len(p[2]) for p in parsed if p[0]=='row' and p[2] for l_ in [None] if False]
    cpos=[p[4] for p in parsed if p[0]=='row' and p[2] and len(p)>4]
    if cpos:
        ce=statistics.median(cpos)
        for p in parsed:
            if p[0]=='row' and not p[2] and len(p[3])<n and CODE.match(p[3][0][0]) and abs(p[3][0][2]-ce)<=3 and abs(p[3][0][2]-ends[0])>3:
                p[2]=p[3][0][0]; p[3]=p[3][1:]
        parsed=[p if not (p[0]=='row' and not p[3]) else ['txt',p[1]] for p in parsed]
    rows=[];pend=[];last=None
    for p in parsed:
        if p[0]=='txt':
            t=p[1]
            if last is not None and (t[:1].islower() or t[:1] in '(-') and not pend: last[0]=(last[0]+' '+t).strip()
            else: pend.append(t)
            continue
        lab,code,vt=p[1],p[2],p[3]; d={}
        if len(vt)==n:
            for y,t in zip(years,vt): d[y]=tnum(t[0])
        else:
            d['_konum']=1
            for s,a,b in vt:
                k=min(range(n),key=lambda q:abs(ends[q]-b))
                if years[k] in d: d.setdefault('_çakışma',[]).append((years[k],s))
                d[years[k]]=tnum(s)
        rows.append([' '.join(pend+[lab]).strip().replace('- ',''),code,d]); pend=[]; last=rows[-1]
    return title,years,rows,body
if __name__=='__main__':
    L=open(sys.argv[1],encoding='utf-8').read().split('\n')
    for a in sys.argv[2:]:
        t,ys,rows,_=tablo(L,int(a)-1)
        print('##',a,t,ys)
        for r in rows: print('  ',r[0],'|',r[1],'|',r[2])

def tablo_satir(lines, start, ncol, ilk=r'^\s*((?:19|20)\d\d)\b', bitis=('Kaynak', 'Ek Tablo', 'Not:', '/1')):
    """Her satırı ilk alanı (yıl ya da ad) + ncol sayı olan tablolar. Eksik hücreler sütun konumuyla atanır."""
    rx = re.compile(ilk); P = []
    i = start
    while i < len(lines):
        l = lines[i]
        if i > start and any(l.strip().startswith(b) for b in bitis): break
        if 'Sektör Politika Belgesi' in l: i += 1; continue
        m = rx.match(l)
        if m:
            rest_start = m.end(1)
            toks = [(t.group(1), t.start(1), t.end(1)) for t in NUM.finditer(l) if t.start(1) >= rest_start]
            if toks: P.append((m.group(1).strip(), toks))
        i += 1
    cols = [[] for _ in range(ncol)]
    for lab, toks in P:
        if len(toks) == ncol:
            for q, t in enumerate(toks): cols[q].append(t[2])
    ends = [statistics.median(c) if c else None for c in cols]
    out = []
    for lab, toks in P:
        v = [None] * ncol; ok = True
        if len(toks) == ncol: v = [tnum(t[0]) for t in toks]
        elif len(toks) > ncol: ok = False
        else:
            used = set()
            for s, a, b in toks:
                k = min((q for q in range(ncol) if ends[q] is not None), key=lambda q: abs(ends[q] - b))
                if k in used or abs(ends[k] - b) > 6: ok = False
                used.add(k); v[k] = tnum(s)
        out.append([lab, v, ok, len(toks) != ncol])
    return out
