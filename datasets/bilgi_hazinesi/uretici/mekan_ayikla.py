import re, sys, json
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
NUM = r"(?:\d{1,3}(?:\.\d{3})*|-)"
def isnum(t): return re.fullmatch(NUM, t) is not None
# Ek Tablo 1
ek1 = {}; years = None; i = 2246; pre = ""
while i < 2568:
    s = L[i].rstrip(); t = s.strip(); i += 1
    if not t: continue
    m = re.match(r"^Tarımsal Alet\s+((?:(?:19|20)\d\d\s*){13})$", t)
    if m: years = [int(x) for x in m.group(1).split()]; pre = ""; continue
    if t.startswith(("Ek Tablo", "Makine")) or re.fullmatch(r"\d{1,3}", t) or "Sektör Politika" in t: pre = ""; continue
    toks = t.split()
    k = 0
    while k < len(toks) and not isnum(toks[k]): k += 1
    name, nums = " ".join(toks[:k]), toks[k:]
    if nums and all(isnum(x) for x in nums) and len(nums) == 13:
        if not name:
            # numbers-only: name = pre + next text line
            j = i
            while j < len(L) and not L[j].strip(): j += 1
            post = L[j].strip() if j < len(L) and not re.search(r"\d", L[j]) and not L[j].strip().startswith(("Ek Tablo",)) else ""
            if post: i = j + 1
            name = (pre + " " + post).strip()
        else:
            name = (pre + " " + name).strip() if pre else name
        ek1.setdefault(name, {}).update(dict(zip(years, nums))); pre = ""
    elif not nums:
        pre = (pre + " " + t).strip() if pre else t
    else:
        print("ATLANDI:", t[:120])
# Ek Tablo 2 (traktör) ve 3 (biçerdöver)
ek2 = {}
for s in L[2814:2895]:
    m = re.match(r"^\s+((?:19|20)\d\d)\s+(.*)$", s)
    if m:
        toks = re.sub(r"(\d) (\d{3})\b", r"\1.\2", m.group(2)).split()
        if len(toks) == 11: ek2[int(m.group(1))] = toks
# kırık 2007/2008 satırları
ek2[2007] = ["1.056.128", "3.852", "13.156", "4.352", "19.260", "76.514", "469.201", "-", "399.528", "70.029", "236"]
ek2[2008] = ["1.070.746", "4.096", "13.675", "6.027", "19.635", "76.670", "471.817", "-", "401.791", "76.817", "218"]
ek3 = {}
for s in L[2894:2962]:
    m = re.match(r"^\s+((?:19|20)\d\d)(?:\s*\(1\))?\s+(.*)$", s)
    if m:
        toks = re.sub(r"(\d)\s*\.+\s*(\d)", r"\1.\2", m.group(2)).split()
        ek3[int(m.group(1))] = toks
ek4 = {}
for s in L[2962:3071]:
    for y, v in re.findall(r"((?:19|20)\d\d)\s+([\d.]+)", s): ek4[int(y)] = v
json.dump(dict(ek1=ek1, ek2=ek2, ek3=ek3, ek4=ek4), open(sys.argv[2], "w"), ensure_ascii=False)
print(len(ek1), "alet;", sorted(ek1)[:60]); print({k: len(v) for k, v in list(ek1.items())[:5]}); print(len(ek2), ek2.get(2016)); print(len(ek3), ek3.get(2008), ek3.get(2000)); print(len(ek4))
