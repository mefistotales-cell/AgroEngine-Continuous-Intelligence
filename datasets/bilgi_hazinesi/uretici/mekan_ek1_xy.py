import sys,re,json,pdfplumber
pdf,out=sys.argv[1],sys.argv[2]
NUM=re.compile(r'^(?:\d{1,3}(?:\.\d{3})*|-|#+)$')
res={};log=[]
with pdfplumber.open(pdf) as p:
  for pn in range(58,64):
    pg=p.pages[pn-1]
    W=pg.extract_words(keep_blank_chars=False,use_text_flow=False)
    # header lines: words that are years at same top
    hdrs=[w for w in W if re.fullmatch(r'(19|20)\d\d',w['text'])]
    tops=sorted(set(round(w['top']) for w in hdrs))
    # group header rows (>=10 years same top)
    sections=[]
    for t in tops:
      ys=[w for w in hdrs if abs(round(w['top'])-t)<=1]
      if len(ys)>=10: sections.append((t,sorted(ys,key=lambda w:w['x0'])))
    sections.sort()
    for si,(t,ys) in enumerate(sections):
      end=sections[si+1][0] if si+1<len(sections) else 1e9
      cols=[(w['text'],w['x1']) for w in ys]
      xfirst=ys[0]['x0']-25
      body=[w for w in W if t+12<w['top']<end-2 and not w['text'].startswith('Kaynak')]
      # stop at "Kaynak" line
      kay=[w['top'] for w in W if w['text'].startswith('Kaynak') and t<w['top']<end]
      if kay: body=[w for w in body if w['top']<min(kay)-1]
      # footer
      body=[w for w in body if w['top']<pg.height-45]
      lines={}
      for w in body: lines.setdefault(round(w['top']/2),[]).append(w)
      vlines=[];nlines=[]
      for k,ws in sorted(lines.items()):
        nums=[w for w in ws if NUM.match(w['text']) and w['x0']>xfirst]
        txt=[w for w in ws if w not in nums]
        top=min(w['top'] for w in ws)
        if len(nums)>=5: vlines.append((top,nums,txt))
        elif txt: nlines.append((top,' '.join(w['text'] for w in sorted(txt,key=lambda w:w['x0']))))
        # name-only lines with Makine header etc
      rows=[]
      for top,nums,txt in vlines:
        vals={}
        for w in nums:
          y=min(cols,key=lambda c:abs(c[1]-w['x1']))
          if abs(y[1]-w['x1'])>12: log.append(('KAYMA',pn,w['text'],w['x1']))
          if y[0] in vals: log.append(('ÇAKIŞMA',pn,y[0]))
          vals[y[0]]=w['text']
        rows.append([top,[ ' '.join(x['text'] for x in sorted(txt,key=lambda w:w['x0']))] if txt else [],vals])
      # assign name lines to nearest value line
      for top,s in nlines:
        if s in('Makine',): continue
        r=min(rows,key=lambda r:abs(r[0]-top))
        r[1].append((top,s)) if False else r[1].append(s)
      for r in rows:
        # order name pieces by top: rebuild
        pass
      # redo with ordering
      items=[(top,'V',i) for i,(top,_,_) in enumerate(vlines)]
      for r,(top,nums,txt) in zip(rows,vlines): pass
      for top,nums,txt in vlines: pass
      # final: name pieces ordered by top
      pieces={i:[] for i in range(len(rows))}
      for i,(top,nums,txt) in enumerate(vlines):
        if txt: pieces[i].append((top,' '.join(w['text'] for w in sorted(txt,key=lambda w:w['x0']))))
      for top,s in nlines:
        if s=='Makine': continue
        i=min(range(len(rows)),key=lambda i:abs(rows[i][0]-top))
        pieces[i].append((top,s))
      for i,r in enumerate(rows):
        nm=' '.join(s for _,s in sorted(pieces[i]))
        if nm in res and set(res[nm])&set(r[2]): log.append(('TEKRAR',pn,nm))
        res.setdefault(nm,{}).update(r[2])
json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
for l in log: print(l)
for k,v in res.items(): print(len(v),k)
