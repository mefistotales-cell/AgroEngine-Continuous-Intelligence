import sys, re
src = open(sys.argv[1], encoding="utf-8").read()
ns = {}
for line in src.split("\n"):
    if re.match(r"^(SUD|KD|SUTD|TOD|MKD) = ", line): exec(line, ns)
def n(x):
    if x in ("-", None, ""): return 0
    return float(x.replace(".", "").replace(",", ".")) if isinstance(x, str) else x
bad = []
def chk(ad, parts, total, tol=1):
    s = sum(n(p) for p in parts); t = n(total)
    if abs(s - t) > tol: bad.append(f"{ad}: bileşen toplamı {s:g} ≠ tablo toplamı {t:g} (fark {s - t:g})")
if "SUD" in ns:
    D = ns["SUD"]
    for y, v in D["t5"].items():
        chk(f"SU T5 {y} avcılık", v[0:2], v[2]); chk(f"SU T5 {y} yetiştiricilik", v[3:5], v[5]); chk(f"SU T5 {y} toplam", [v[2], v[5]], v[6])
        chk(f"SU T5-T12 {y} yet.deniz", [v[3]], D["t12"][y][0]); chk(f"SU T5-T12 {y} yet.içsu", [v[4]], D["t12"][y][2])
    for y, v in D["t6"].items():
        chk(f"SU T6 {y} deniz", v[0:2], v[2]); chk(f"SU T6 {y} içsu", v[3:5], v[5]); chk(f"SU T6 {y} toplam", [v[2], v[5]], v[6]); chk(f"SU T6-T5 {y}", [v[6]], D["t5"][y][2])
    for y, v in D["t7"].items():
        chk(f"SU T7 {y} miktar", [v[0], v[2]], v[4]); chk(f"SU T7 {y} değer", [v[1], v[3]], v[5], tol=2)
    for y, v in D["t13"].items(): chk(f"SU T13 {y} alabalık", v[0:2], v[2])
    for y, v in D["t15"].items():
        chk(f"SU T15-T5 {y} üretim", [v[0]], D["t5"][y][6]); chk(f"SU T15-T14 {y} ihracat", [v[1]], D["t14"][y][0]); chk(f"SU T15-T14 {y} ithalat", [v[2]], D["t14"][y][3])
if "KD" in ns:
    D = ns["KD"]
    for y, v in D["t10"].items(): chk(f"KAN T10 {y}", v[0:5], v[5])
    for t in ("t13", "t14"):
        for y, v in D[t].items(): chk(f"KAN {t.upper()} {y}", v[0:6], v[6])
    for y, v in D["ek13"].items(): chk(f"KAN EK13 {y}", v[0:3], v[3])
    for y, v in D["ek14"].items(): chk(f"KAN EK14 {y}", v[0:3], v[3])
    for y, v in D["ek15"].items(): chk(f"KAN EK15 {y}", v[0:2], v[2])
    for y, v in D["t12"].items():
        if y in D["ek13"]: chk(f"KAN T12-EK13 {y} 0207", [v[0]], D["ek13"][y][3])
        if y in D["t14"]: chk(f"KAN T12-T14 {y} 0407", [v[1]], D["t14"][y][6])
        if y in D["t13"]: chk(f"KAN EK13-T13 {y} tavuk", [D["ek13"][y][0]], D["t13"][y][6])
    for y, v in D["t17"].items():
        chk(f"KAN T17 {y} işletme", v["İşletme"][0:4], v["İşletme"][4]); chk(f"KAN T17 {y} kümes", v["Kümes"][0:4], v["Kümes"][4])
    for y, v in D["t11"].items():
        if y in D["ek12"]: chk(f"KAN T11-EK12 {y}", [v[1]], D["ek12"][y][1])
if "SUTD" in ns:
    D = ns["SUTD"]
    for y, v in D["e4"].items(): chk(f"SÜT EK4 {y}", v[1:6], v[0])
if "TOD" in ns:
    D = ns["TOD"]
    for i, y in enumerate((2002, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016)):
        chk(f"TOH T3 {y}", [D["t3"][k][i] for k in D["t3"] if k != "Toplam"], D["t3"]["Toplam"][i])
    for i, y in enumerate(range(2012, 2018)): chk(f"TOH T5 {y}", [D["t5"][k][i] for k in D["t5"] if k != "Toplam"], D["t5"]["Toplam"][i])
    for i, y in enumerate((2000, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)): chk(f"TOH T6 {y}", [D["t6"][k][i] for k in D["t6"] if k != "Toplam"], D["t6"]["Toplam"][i])
    for t in ("t8", "t9"):
        for i, y in enumerate((2002, 2005, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)): chk(f"TOH {t.upper()} {y}", [D[t][k][i] for k in D[t] if k != "Toplam"], D[t]["Toplam"][i])
print("\n".join(bad) if bad else "tüm toplamlar tutuyor"); print("hatalı kontrol:", len(bad))
