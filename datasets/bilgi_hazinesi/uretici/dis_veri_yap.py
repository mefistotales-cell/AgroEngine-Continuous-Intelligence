import sys, json, re
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
NUM = re.compile(r"-?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\d+(?:,\d+)?")
def tn(s): return float(s.replace(".", "").replace(",", ".")) if "," in s else int(s.replace(".", ""))
def fasil(st):
    R = []; cur = None
    for i in range(st + 1, st + 120):
        s = L[i]
        if re.match(r"^\s*Kaynak", s): break
        if not s.strip() or "TOPLAM" in s or re.fullmatch(r"\s*\d{1,3}\s*", s): continue
        m = re.match(r"^\s{0,4}(\d{2})\s{2,}(.*)$", s)
        if m:
            cur = [m.group(1), [], []]; R.append(cur); rest = m.group(2)
        elif cur is None: continue
        else: rest = s
        parts = re.split(r"\s{2,}", rest.strip())
        for p in parts:
            if NUM.fullmatch(p): cur[2].append(p)
            else: cur[1].append(p)
    out = []
    for kod, ad, nums in R:
        if len(nums) != 6: raise SystemExit(f"{st} {kod} {ad} {nums}")
        out.append([kod, " ".join(ad), [tn(x) for x in nums[:4]], [tn(x) for x in nums[4:]]])
    return out
def toplam(st):
    for i in range(st, st + 120):
        if "TOPLAM" in L[i]: return [tn(x) for x in NUM.findall(L[i])]
D = {"T5": fasil(1164), "T6": fasil(1431), "T5top": toplam(1164), "T6top": toplam(1431)}
R = []
for i in range(1513, 1575):
    if re.match(r"^\s*Kaynak", L[i]): break
    m = re.match(r"^\s*(\d{4})\s+(.*)$", L[i])
    if m:
        t = NUM.findall(m.group(2)); assert len(t) == 5, L[i]; R.append([int(m.group(1)), [tn(x) for x in t]])
D["T7"] = R
R = []
for i in range(2228, 2262):
    m = re.match(r"^\s*(\d{1,2})\s{2,}(.*?)\s{2,}(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", L[i])
    if m: R.append([int(m.group(1)), m.group(2).strip(), list(m.group(3, 4, 5, 6))])
assert len(R) == 24, len(R)
D["T8"] = R
json.dump(D, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
for t in ("T5", "T6"):
    s = [round(sum(r[2][j] for r in D[t]), 1) for j in range(4)]
    print(t, len(D[t]), "toplam hesap", s, "belge", D[t + "top"][:4])
    # artış kontrolü
    for kod, ad, v, a in D[t]:
        c = [round((v[3] / v[0] - 1) * 100) if v[0] else None, round((v[3] / v[2] - 1) * 100) if v[2] else None]
        if c[0] is not None and (abs(c[0] - a[0]) > 2 or abs(c[1] - a[1]) > 2): print("  artış farkı", t, kod, v, a, c)
print("T7", len(D["T7"]), [(y, v) for y, v in D["T7"] if y in (2005, 2010, 2015, 2020)])
for y, (ih, it, h, d, o) in D["T7"]:
    if abs(ih + it - h) > 2 or abs(ih - it - d) > 2 or abs(ih / it * 100 - o) > 0.2: print("  T7 tutarsız", y, ih, it, h, d, o, round(ih/it*100,1))
print(D["T5"][2], D["T8"][:2])
