import sys,json,re
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from spb_cikar import cek,basit
from pdf_tablo import tnum,NUM
P='up_tab/belge.txt'
D=cek(P,{"T26":1613,"T27":1694,"T32":2142,"T33":2219,"T34":2252,"T36":2435,"T39":2693,"E7":5162,"E8":5239,"E9":5304,"E10":5435,"E11":5551,"E13":5704})
FIX={"Ege Ser.":"Ege Serbest Bölge","Böl. ABD":"ABD","Birleşik":"Birleşik Krallık","Krallık Almanya":"Almanya","Tavşan Me.(":"Tavşan memesi (herba)",
     "Kodu Yenilen sebze, bazı kök ve yumrular":"Yenilen sebze, bazı kök ve yumrular","Hint yağı  tohumu Susam tohumu":"Susam tohumu"}
for k,v in D.items():
    for r in v['satirlar']:
        r[0]=FIX.get(r[0],r[0]).replace('çi- çekleri','çiçekleri').replace('kapçık- ları','kapçıkları').replace('reçine- ler','reçineler').replace('reçi- neler','reçineler').replace('re- zene','rezene')
    v['satirlar']=[r for r in v['satirlar'] if r[0] not in ('herba)',)]
L=open(P,encoding='utf-8').read().split('\n')
# T37: iki sütunlu ad-sayı
T37=[]
for l in L[2513:2552]:
    if l.strip().startswith('Kaynak'): break
    for m in re.finditer(r'([A-Za-zÇŞĞÜÖİçşğüöı][^\d]*?)\s+(\d+)(?=\s|$)',l):
        T37.append([m.group(1).strip(),int(m.group(2))])
D['T37']=T37
# T38 maliyet
T38=[]; pend=''
for l in L[2596:2640]:
    if l.strip().startswith('Kaynak'): break
    toks=list(NUM.finditer(l))
    if len(toks)==7:
        ad=(pend+' '+l[:toks[0].start()].strip()).strip(); pend=''
        T38.append([ad]+[tnum(t.group(1)) for t in toks])
    elif l.strip() and not toks and T38 and l.strip()[0].islower(): T38[-1][0]+=' '+l.strip()
    elif l.strip() and not toks and 'Masraf' not in l and 'Ürün' not in l and '(TL' not in l and 'da)' not in l and 'kg)' not in l: pend+=' '+l.strip()
D['T38']=T38
D['E12']=basit(P,5630,3)
json.dump(D,open('xl_kod/tab_veri.json','w'),ensure_ascii=False,indent=0)
print('T37',len(T37),T37[:3],T37[-3:]); print('T38',T38); print('E12',len(D['E12']),D['E12'][:2],D['E12'][-2:])
for k in ('T32','T33','E9','E11'): print(k,[r[0] for r in D[k]['satirlar']])
# El ile (PDF'ten birebir): T37 ve T38
T37s="""Kekik 5608; Anason 5314; Gül 3411; Haşhaş kapsül (güzlük) 3059; Kimyon 3046; Çörekotu 933; Lavanta 812; Rezene 754; Keçiboynuzu (harnup) 713; Hünnap (Ünnap) 364; Adaçayı 267; Defne 257; Şerbetçi otu 224; Kişniş 194; Karabuğday 187; Kuşburnu 166; Yabanmersini 140; Biberiye (kuşdili otu) 128; Sumak 111; Goji berry (kurt üzümü) 93; Kinoa 88; Ihlamur 83; Reyhan 68; Alıç 65; Salep 62; Melissa (oğul otu-arı otu) 41; Gilaburu (viburnum opulus) 38;
Isırgan otu 35; Safran 30; Kantaron 25; Kudret narı 25; Stevia (şeker otu) 22; Şevketi bostan 22; Ebegümeci 20; Ekinezya 20; Kapari 17; Papatya 17; Mahlep 15; Radika 15; Hindiba 13; Hardal otu 11; Tarhun bitkisi 11; Buy (çemen) 9; Passiflora 8; Sakız ağacı (pistacia lentiscus) 8; Civanperçemi 7; Hatmi çiçeği 6; Karabaş otu 6; Çöven 5; Mercanköşk 4; Mersin 4; Çuha çiçeği (primula) 3; Zencefil 2; Karakafes otu 1"""
D['T37']=[[x.rsplit(' ',1)[0].strip(),int(x.rsplit(' ',1)[1])] for x in T37s.replace('\n',' ').split(';') if x.strip()]
T38s="""Adaçayı|1.158,38|114,75|1.273,13|400|4,25|3,18
Anason|396,96|89,67|486,63|80|15,58|6,01
Buy (Çemenotu)|180,65|44,34|224,99|90|2,96|2,51
Çörekotu|294,25|56,90|351,15|96|6,31|3,67
Gül (Yağlık)|1.981,20|287,38|2.268,58|502|7,83|4,52
Haşhaş (Kapsül)|763,44|169,87|933,31|93|7,97|2,97
Kekik|501,64|139,64|641,28|109|8,34|5,90
Kimyon|270,07|74,16|344,23|58|9,95|5,91
Kırmızıbiber (Baharatlık) (Yaş Verim)|1.698,18|557,48|2.255,66|1.896|2,45|1,19
Lavanta|616,42|77,08|693,49|146|11,04|4,76
Rezene|754,77|163,63|918,40|176|9,09|5,22
Susam|481,24|103,11|584,34|74|13,54|7,92
Şerbetçiotu|3.188,85|235,67|3.424,52|575|11,50|5,96
Kuşkonmaz|2.865,45|1.273,46|4.138,91|750|15,00|5,52
Nane|1.545,45|472,24|2.017,68|1.964|2,37|1,03
Hünnap (Çiğde)|2.501,84|1.700,06|4.201,89|2.200|4,50|1,91
Mavi Yemiş (Likapa)|4.547,57|1.431,67|5.979,25|604|23,54|9,89"""
D['T38']=[[r.split('|')[0]]+[tnum(x) for x in r.split('|')[1:]] for r in T38s.split('\n')]
json.dump(D,open('xl_kod/tab_veri.json','w'),ensure_ascii=False,indent=0)
print('T37',len(D['T37']),'T38',len(D['T38']))
bad=[r for r in D['T38'] if abs(r[1]+r[2]-r[3])>0.02 or abs(r[3]/r[4]-r[6])>0.02]
print('T38 aritmetik uyumsuz:',bad)
