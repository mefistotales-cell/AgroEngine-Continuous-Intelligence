import json,sys
p='xl_kod/ek2.py'; s=open(p,encoding='utf-8').read()
BAS="# ===== TÜİK MEDAS: İL BAZINDA TARLA BİTKİLERİ"
i=s.index("\n"+BAS); j=s.index("\n# ===== ",i+5); blk=s[i:j]
d=json.load(open('xl_kod/tuik_ilurun.json'))
rows=[[il,y,kod,ad,x.get('Ekilen Alan'),x.get('Hasat Edilen Alan'),x.get('Üretim Miktarı'),x.get('Verim')] for il,y,kod,ad,x in d]
ys=sorted({r[1] for r in rows}); y0,y1=ys[0],ys[-1]; nf=len(sys.argv)>1 and sys.argv[1]
a=blk.index("TIU = "); b=blk.index("\n",a); blk=blk[:a]+"TIU = "+repr(rows)+blk[b:]
import re
blk=re.sub(r" \d{4}-2025 \(editör yüklemesi",f" {y0}-{y1} (editör yüklemesi",blk)
blk=re.sub(r"il düzeyi, \d{4}-2025\"",f"il düzeyi, {y0}-{y1}\"",blk)
blk=re.sub(r"\d+ MEDAS pivot CSV",f"{nf} MEDAS pivot CSV",blk)
blk=re.sub(r"\d{4}-2024 il toplamları FAOSTAT ile",f"{y0}-2024 il toplamları FAOSTAT ile",blk)
blk=re.sub(r"81 il, \d{4}-2025, ",f"81 il, {y0}-{y1}, ",blk)
s=s[:i]+blk+s[j:]; open(p,'w',encoding='utf-8').write(s); print('blok yenilendi',len(rows),y0,y1)
