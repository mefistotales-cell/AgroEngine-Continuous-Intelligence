import sys, json, ast, collections, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
src=open(sys.argv[1]).read(); tree=ast.parse(src)
M=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='M')
T=collections.defaultdict(dict)
for prov,prod,metric,unit,val,_,_ in json.load(open(sys.argv[2])): T[(prov,prod)][(metric,unit)]=float(val)
cos=json.load(open(sys.argv[3]))
eski=collections.defaultdict(list)
CK={"buğday":["Buğday (ekmeklik)"],"arpa":["Arpa"],"nohut":["Nohut"],"yeşil mercimek":["Yeşil mercimek"],"kuru soğan":["Kuru soğan"],"şeker pancarı":["Şeker pancarı"],
    "patates":["Patates"],"pamuk":["Pamuk"],"mısır":["Mısır (dane)"],"zeytin":["Zeytin (yağlık)"],"limon":["Limon"],"fındık":["Fındık"],"domates (salçalık)":["Domates"]}
docs={d['id']:d for d in cos['documents']}
for v in cos['values']:
    if v['period']!='2026' and v['province']!='Türkiye':
        for u in CK.get(v['crop'],[]): eski[(v['province'],u)].append(f"{v['period']} {docs[v['document']]['publisher'][:40]}")
rows=[]
for (il,p),d in T.items(): pass
il_set={k[0] for k in T}
for il in il_set:
    for urun,subs in M.items():
        alan=sum(T.get((il,s),{}).get(("sown_area","Dekar"),0)+T.get((il,s),{}).get(("orchard_area","Dekar"),0) for s in subs)
        ton=sum(T.get((il,s),{}).get(("crop_production","Ton"),0) for s in subs)
        if alan>0: rows.append((il,urun,alan,ton))
rows.sort(key=lambda x:-x[2]); top=sum(r[2] for r in rows)
dolu={("Adana","Buğday (ekmeklik)"),("Konya","Şeker pancarı"),("Bursa","Zeytin (yağlık)"),("Düzce","Fındık"),("Bursa","Domates"),("Şanlıurfa","Pamuk")}
wb=openpyxl.Workbook(); ws=wb.active; ws.title="Aranacak belgeler"
H=["Sıra","İl","Ürün","TÜİK 2025 alan (da)","TÜİK 2025 üretim (ton)","Alan payı birikimli (%)","Elimizde 2026 kaynaklı değer","Elimizde eski dönem değer (kullanılmadı)","Aranacak belge 1","Aranacak belge 2","Aranacak belge 3","Bulunan belge / bağlantı (siz doldurun)"]
ws.append(H); cum=0
for i,(il,urun,alan,ton) in enumerate(rows[:300],1):
    cum+=alan
    ws.append([i,il,urun,round(alan),round(ton),round(100*cum/top,1),
      "var (kısmi)" if (il,urun) in dolu else "yok",
      "; ".join(dict.fromkeys(eski.get((il,urun),[]))) or "",
      f"{il} İl Tarım ve Orman Müdürlüğü — 2026 {urun.lower()} üretim maliyeti çizelgesi (TL/da, kalem kalem)",
      f"{il} Ziraat Odası / Çiftçiler Birliği — 2026 {urun.lower()} maliyet açıklaması",
      f"TEPGE Durum ve Tahmin {urun} 2025/2026 ya da ürün borsası / kooperatif maliyet raporu", ""])
for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="2F5233"); c.alignment=Alignment(wrap_text=True)
for col,w in zip("ABCDEFGHIJKL",[6,14,20,14,14,12,14,30,55,50,50,40]): ws.column_dimensions[col].width=w
ws.freeze_panes="A2"
k=wb.create_sheet("Açıklama")
for r in [("Amaç","81 il ürün maliyeti şablonundaki maliyet kalemlerini doldurmak için bulunması gereken belgeler; ekim/meyvelik alanı en büyük il × ürün önce."),
 ("Sıralama","TÜİK MEDAS 2025 ekilen alan + meyvelik alanı (alt ürünler yalnız sıralama için toplandı; şablona yazılmadı)."),
 ("İlk 300 satır",f"Türkiye'deki şablon ürünlerinin toplam alanının %{round(100*cum/top,1)}'i."),
 ("Kabul edilen belge","Kalem kalem TL/da (tohum, gübre, ilaç, mazot, işçilik, sulama, kira, makine, hasat) ya da toplam maliyet; dönemi 2026 (ya da 2025/26 sezonu); il ya da ilçe belirtilmiş. PDF, resmî sayfa, ziraat odası açıklaması, hakemli makale."),
 ("Kabul edilmeyen","Kaynağı belirsiz tablo, yapay zekâ çıktısı, 'ulusal ortalama × katsayı' türü türetilmiş değer."),
 ("Bu ortamın erişemediği siteler","İl tarım müdürlüklerinin çoğu (TLS zaman aşımı), ziraat odaları, TÜİK veri portalı. Bağlantı ya da PDF verirseniz okuyup birebir değerle işlerim.")]: k.append(r)
wb.save(sys.argv[4]); print(len(rows), "il×ürün alanlı; ilk 300 kapsamı %", round(100*cum/top,1)); print(rows[:15])
