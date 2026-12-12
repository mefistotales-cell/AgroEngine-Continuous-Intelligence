import sys, csv, io, zipfile, collections, pycountry
z, name = sys.argv[1], sys.argv[2]
YS = [str(y) for y in range(2015, 2025)]
C = collections.Counter(); E = collections.Counter(); bilinmeyen = collections.Counter()
with zipfile.ZipFile(z) as zf:
    with zf.open(name) as fh:
        for x in csv.DictReader(io.TextIOWrapper(fh, encoding="latin-1")):
            m = x["Area Code (M49)"].strip("'")
            c = pycountry.countries.get(numeric=m)
            if not c: bilinmeyen[x["Area"]] += 1; continue
            for y in YS:
                v = x.get("Y" + y); f = x.get("Y" + y + "F")
                if v in (None, ""): continue
                C[f] += 1; E[(x["Element"], f)] += 1
print(C.most_common()); print(E.most_common(30)); print(len(bilinmeyen), list(bilinmeyen)[:40])
