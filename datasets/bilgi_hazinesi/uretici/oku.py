import sys, openpyxl
wb=openpyxl.load_workbook(sys.argv[1],data_only=True,read_only=True)
for ws in wb.worksheets:
    rows=list(ws.iter_rows(values_only=True))
    print("=== SAYFA",ws.title,len(rows),"satır")
    for r in rows[:int(sys.argv[2])]:
        print([c for c in r])
