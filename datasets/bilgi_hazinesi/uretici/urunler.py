import sys, openpyxl
wb=openpyxl.load_workbook(sys.argv[1],read_only=True)
ws=wb["Maliyet Girişi"]; seen=[]
for r in ws.iter_rows(min_row=2,values_only=True):
    if r[0]==1: seen.append(f"{r[2]}|{r[3]}")
print(len(seen)); print(" ; ".join(seen))
