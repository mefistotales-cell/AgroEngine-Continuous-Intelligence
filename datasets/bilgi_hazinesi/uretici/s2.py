import sys, openpyxl, collections
wb=openpyxl.load_workbook(sys.argv[1],data_only=True,read_only=True)
names=wb.sheetnames; print(names)
for ws in wb.worksheets[13:]:
    rows=[r for r in ws.iter_rows(values_only=True) if any(c is not None for c in r)]
    print("==",ws.title,len(rows)-1); print(rows[0])
    for r in rows[1:14]: print('  ',r)
    if len(rows)>14:
        h=rows[0]
        for k in range(len(h)):
            vs=collections.Counter(r[k] for r in rows[1:])
            if len(vs)<15: print('  col',h[k],dict(vs))
