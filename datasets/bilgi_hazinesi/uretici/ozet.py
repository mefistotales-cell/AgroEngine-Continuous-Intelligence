import sys, openpyxl, collections
wb=openpyxl.load_workbook(sys.argv[1],data_only=True,read_only=True)
tot=0
for ws in wb.worksheets:
    rows=[r for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
    h=rows[0]; d=rows[1:]; tot+=len(d)
    print(f"== {ws.title}: {len(d)} satır, {len(h)} sütun")
    if 'Doğrulama' in h:
        i=h.index('Doğrulama'); print('   doğrulama:',dict(collections.Counter(r[i] for r in d)))
        j=h.index('Kanıt türü'); print('   kanıt:',dict(collections.Counter(r[j] for r in d)))
        u=h.index('Kaynak URL'); print('   alanlar:',dict(collections.Counter((str(r[u]).split('/')[2] if r[u] and '//' in str(r[u]) else r[u]) for r in d)))
    else:
        for r in d[:15]: print('  ',[c for c in r if c is not None])
print("toplam",tot)
