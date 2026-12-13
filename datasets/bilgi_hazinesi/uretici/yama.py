p='urun_doldur.py'; s=open(p).read()
start=s.index('# 2026 açık kaynak değerleri'); end=s.index("V={v['id']:v for v in cos['values']}")
new='''# açık kaynak değerleri (tüm dönemler) -> (il, ilçe, şablon ürünü, yıl, sütun)
CROP={"buğday":"Buğday (tür belirtilmemiş)","arpa":"Arpa","nohut":"Nohut","yeşil mercimek":"Yeşil mercimek","kuru soğan":"Kuru soğan",
 "şeker pancarı":"Şeker pancarı","patates":"Patates","pamuk":"Pamuk","mısır":"Mısır (dane)","limon":"Limon","fındık":"Fındık","domates (salçalık)":"Domates"}
ITEM={"seed":"Tohum / fide TL/da","fertilizer":"Gübre TL/da","pesticide":"Zirai mücadele TL/da","diesel":"Mazot TL/da","land_rent":"Kira TL/da",
 "machinery_rent":"Makine TL/da","harvest":"Hasat TL/da","harvest_haul":"Hasat TL/da","harvest_transport":"Hasat TL/da","water_fee":"Sulama TL/da",
 "total_cost":"Toplam TL/da","total_cost_gross":"Toplam TL/da","unit_cost":"Birim maliyet TL/kg"}
COS=[]; NOTX=collections.defaultdict(list)
for v in cos['values']:
    il=v['province']
    if il=="Türkiye": continue
    if v['crop']=="zeytin": urun="Zeytin (yağlık)" if v['document'].startswith("agronews-2026-gemlik") else "Zeytin (tür belirtilmemiş)"
    else: urun=CROP.get(v['crop'])
    if not urun: continue
    yil=v['period'] if v['period']!="belirtilmedi" else "dönem belirtilmemiş"
    key=(il,v.get('district') or "İl geneli",urun,yil)
    col=ITEM.get(v['item'])
    if col and ((col.endswith("TL/da") and v['unit']=="TL/da") or (col.endswith("TL/kg") and v['unit']=="TL/kg")):
        COS.append((v['id'],key,col))
    elif v['unit'] in ("TL/da","TL/kg"):
        NOTX[key].append(f"{v['item_label']}: {v['value_text']} {v['unit']}")
    else:
        NOTX[key].append(f"{v['item_label']}: {v['value_text']} {v['unit']} (birim şablonla uyuşmuyor)")
'''
s=s[:start]+new+s[end:]
a=s.index('# ilçe satırları için şablon satırını kopyala'); b=s.index('for r in range(2,ws.max_row+1):')
s=s[:a]+'''# şablonda olmayan (il, ilçe, ürün, yıl) için satır ekle
keys=dict.fromkeys([k for _,k,_ in COS]+list(NOTX))
idx={(ws.cell(r,ci["İl"]).value,ws.cell(r,ci["İlçe"]).value,ws.cell(r,ci["Ürün"]).value,str(ws.cell(r,ci["Yıl"]).value)):r for r in range(2,nrow+1)}
GRP={"Buğday (tür belirtilmemiş)":"Tahıl","Zeytin (tür belirtilmemiş)":"Meyve"}
for il,ilce,urun,yil in keys:
    if (il,ilce,urun,yil) in idx: continue
    base=next((r for r in range(2,nrow+1) if ws.cell(r,ci["İl"]).value==il),2)
    row=[None]*len(H); row[ci["Plaka"]-1]=ws.cell(base,ci["Plaka"]).value; row[ci["İl"]-1]=il
    gr=next((ws.cell(r,ci["Ürün grubu"]).value for r in range(2,nrow+1) if ws.cell(r,ci["Ürün"]).value==urun),GRP.get(urun))
    row[ci["Ürün grubu"]-1]=gr; row[ci["Ürün"]-1]=urun; row[ci["İlçe"]-1]=ilce; row[ci["Yıl"]-1]=int(yil) if yil.isdigit() else yil
    ws.append(row); idx[(il,ilce,urun,yil)]=ws.max_row
'''+s[b:]
a=s.index('    for vid,cil,cilce,curun,col,note in COS:'); b=s.index('    if ilce=="Gemlik" and urun=="Zeytin (yağlık)":')
s=s[:a]+'''    rk=(ws.cell(r,ci["İl"]).value,ilce,urun,str(ws.cell(r,ci["Yıl"]).value))
    for vid,key,col in COS:
        if key==rk:
            v=V[vid]; dd=docs[v['document']]
            setc(r,col,v['value'],f"{dd['publisher']} ({dd['published']}), dönem {v['period']}: {v['item_label']} = «{v['value_text']}» {v['unit']}. Resmî değil (ara kaynak).")
            if dd['url'] not in urls: urls.append(dd['url'])
            notlar.append(f"{col}: {v['item_label']} ({dd['publisher'][:40]}, {v['period']})")
    if rk in NOTX:
        notlar.append("Şablonda sütunu olmayan kalemler (kaynakta birebir): "+"; ".join(NOTX[rk]))
    if rk[3]!="2026" and (rk in NOTX or any(k==rk for _,k,_ in COS)):
        notlar.insert(0,f"DİKKAT: {rk[3]} dönemi değerleri, 2026 değil.")
'''+s[b:]
g=s.index('    if ilce=="Gemlik" and urun=="Zeytin (yağlık)":'); g2=s.index('\n',s.index('notlar.append("Şablonda sütunu olmayan kalemler (AgroNews',g))
s=s[:g]+s[g2+1:]
s=s.replace("for vid in dict.fromkeys(V[c[0]]['document'] for c in COS):","for vid in dict.fromkeys([V[c[0]]['document'] for c in COS]):")
old=[l for l in s.split('\n') if '("Eklenen satırlar"' in l][0]
s=s.replace(old,' ("Eklenen satırlar","Kaynağın ilçe ya da 2026 dışı dönem verdiği değerler ayrı satırda, kendi İlçe ve Yıl değeriyle; 2026 dışı satırların notu DİKKAT ile başlar. Ürün türü belirtilmeyen kaynaklar (buğday, Artvin zeytini) «tür belirtilmemiş» satırında."),\n ("Eski dönem","Editör kararı (12 Aralık 2026): 2026 dışı kaynaklı değerler de girildi; enflasyon ya da endeksle güncellenmedi."),')
open(p,'w').write(s)
