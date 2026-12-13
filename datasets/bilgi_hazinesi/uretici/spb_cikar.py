import sys,json,re
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from pdf_tablo import tablo,tnum,NUM
def cek(path, specs):
    """specs: {anahtar: satır_no}; döner {anahtar: {başlık, yıllar, satırlar[[ad,kod,{yıl:değer}]] , uyarı}}"""
    L=open(path,encoding='utf-8').read().split('\n'); out={}
    for k,ln in specs.items():
        t,ys,rows,_=tablo(L,ln-1)
        uy=[]
        R=[]
        for ad,kod,d in rows:
            if '_çakışma' in d: uy.append(f"{ad}: konum çakışması, satır alınmadı"); continue
            kon=d.pop('_konum',None)
            R.append([ad,kod,{str(y):v for y,v in d.items()},bool(kon)])
        out[k]=dict(baslik=t,yillar=ys,satirlar=R,uyari=uy)
    return out
def basit(path, ln, n, bitis='Kaynak'):
    """ad + n sayı (satır sonu) biçimli tablolar"""
    L=open(path,encoding='utf-8').read().split('\n'); R=[]; i=ln
    while i<len(L) and not L[i].strip().startswith(bitis):
        l=L[i]; toks=list(NUM.finditer(l))
        if len(toks)>=n and 'Sektör Politika' not in l:
            vs=toks[-n:]; ad=l[:vs[0].start()].strip()
            if ad: R.append([ad,[tnum(t.group(1)) for t in vs]])
        i+=1
    return R
if __name__=='__main__':
    p=sys.argv[1]; specs=json.loads(sys.argv[2])
    o=cek(p,specs)
    for k,v in o.items():
        print('##',k,v['baslik'][:90],v['yillar'],'satır',len(v['satirlar']),'uyarı',v['uyari'])
