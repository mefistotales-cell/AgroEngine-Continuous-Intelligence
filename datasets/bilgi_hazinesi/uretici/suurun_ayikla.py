import re, sys, json
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
def yrows(a, b, n):
    out = {}
    for s in L[a-1:b]:
        m = re.match(r"^\s+(20\d\d)\s+(.*)$", s)
        if not m: continue
        v = m.group(2).split()
        if not all(re.fullmatch(r"[\d.,]+", x) for x in v): continue
        out[int(m.group(1))] = v
    return out
D = {}
D["t5"] = yrows(939, 990, 7); D["t6"] = yrows(992, 1043, 7); D["t7"] = yrows(1045, 1094, 6)
D["t8"] = yrows(1096, 1140, 6); D["t9"] = yrows(1157, 1230, 5); D["t10"] = yrows(1232, 1280, 5)
D["t11"] = yrows(1281, 1350, 4); D["t12"] = yrows(1352, 1412, 5); D["t13"] = yrows(1414, 1498, 5)
D["t14"] = yrows(1499, 1560, 6); D["t15"] = yrows(1582, 1630, 7); D["t17"] = yrows(1746, 1790, 3)
D["t19"] = yrows(1866, 1910, 4); D["t20"] = yrows(1920, 1960, 6)
u = yrows(2134, 2200, 6); ks = sorted(u)
# balık unu ve yağı: two blocks with same years -> parse sequentially
bu, by = {}, {}
cur = bu
for s in L[2133:2200]:
    m = re.match(r"^\s+(?:BALIK \w+\s+)?(20\d\d)\s+([\d.,\s]+)$", s)
    if not m: continue
    y = int(m.group(1)); 
    if y in cur and cur is bu: cur = by
    cur[y] = m.group(2).split()
D["t23u"], D["t23y"] = bu, by
# Tablo 24
t24 = {}; pend = None
for s in L[2233:2310]:
    m = re.match(r"^\s{10,}([A-ZÇĞİÖŞÜ][^\d]*?)\s{2,}([\d,]+(?:\s+[\d,]+)*)\s*$", s)
    m2 = re.match(r"^\s{20,}([\d,]+(?:\s+[\d,]+)+)\s*$", s)
    nm = re.match(r"^\s{10,}([A-ZÇĞİÖŞÜ(][^\d]*?)\s*$", s)
    if m:
        t24[m.group(1).strip()] = m.group(2).split(); pend = None
    elif m2 and pend:
        t24[pend] = m2.group(1).split(); last = pend
    elif nm and s.strip() not in ("(TÜİK, 2019b)",):
        nmv = nm.group(1).strip()
        if nmv.startswith("(") or nmv.startswith("-"):
            # continuation of previous name
            if pend is None:  # name suffix after values
                t24[last + " " + nmv] = t24.pop(last); last = last + " " + nmv
            else: pend += " " + nmv
        else: pend = nmv
D["t24"] = t24
# İl tabloları
def il(a, b):
    out = {}; carry = None
    for s in L[a-1:b]:
        s2 = s.replace("Kahraman-", "Kahramanmaraş").replace("Afyonkara-", "Afyonkarahisar")
        for m in re.finditer(r"([A-ZÇĞİÖŞÜ][a-zçğıöşüA-ZÇĞİÖŞÜ]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", s2):
            out[m.group(1)] = [m.group(2), m.group(3), m.group(4)]
        # rows without names (broken names)
        if re.match(r"^\s+[\d.]+\s+[\d.]+\s+[\d.]+", s2):
            nums = re.findall(r"[\d.]+", s2)
            carry = nums
        if re.match(r"^\s*Kahramanmaraş\s*$", s2.strip()) or "Kahramanmaraş" in s2 and not re.search(r"\d", s2): pass
    return out
def il2(a, b):
    # handle broken-name lines explicitly
    out = il(a, b)
    lines = L[a-1:b]
    for i, s in enumerate(lines):
        if s.strip() == "maraş" or s.strip().endswith("maraş") and not re.search(r"\d", s):
            nums = re.findall(r"[\d.]+", lines[i-1]); out["Kahramanmaraş"] = nums[-3:]
            if len(nums) >= 6: out[re.findall(r"[A-ZÇĞİÖŞÜ][a-zçğıöşü]+", lines[i-1])[0]] = nums[:3]
        if s.strip() == "hisar":
            nums = re.findall(r"[\d.]+", lines[i-1]); out["Afyonkarahisar"] = nums[:3]
    out.pop("TOPLAM", None); out.pop("Kahramanmaraş" if False else "__", None)
    return out
D["ek12"] = il2(5946, 6050); D["ek13"] = il2(6054, 6160)
json.dump(D, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
for k, v in D.items(): print(k, len(v))
