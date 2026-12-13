import sys, re, json
# args: txt, start_marker, end_marker('Kaynak'), ncols, occurrence(last)
txt, start, ncol = sys.argv[1], sys.argv[2], int(sys.argv[3])
L = open(txt, encoding="utf-8").read().split("\n")
idx = [i for i, l in enumerate(L) if l.strip().startswith(start)][-1]
num = r"(-|\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?)"
pat = re.compile(r"^\s*(.*?)\s+" + r"\s+".join([num] * ncol) + r"\s*$")
rows, prev = [], ""
i = idx + 1
while i < len(L) and not L[i].strip().startswith("Kaynak"):
    s = L[i]
    m = pat.match(s)
    if m and not re.match(r"^\s*(GÜBRE|Ülke|Yıllar|Ürün)", s):
        name = m.group(1).strip()
        vals = list(m.groups()[1:])
        if not name or len(name) < 2:
            nxt = L[i + 1].strip() if i + 1 < len(L) and not pat.match(L[i + 1]) else ""
            name = (prev + " " + nxt).strip()
            if nxt: i += 1
        rows.append((name, vals))
        prev = ""
    elif s.strip():
        prev = s.strip()
    i += 1
print(json.dumps(rows, ensure_ascii=False))
