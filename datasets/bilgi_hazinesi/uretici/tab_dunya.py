import sys, re, json
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
T = {14: ("İhracat", "Kahve, kahve kabuk ve kapçıkları vb.", "milyar"), 15: ("İhracat", "Çay", "milyar"), 16: ("İhracat", "Piper, capsicum ve pimenta cinsi biberler", "milyar"),
     17: ("İhracat", "Zencefil, safran, kekik, defne vb.", "milyon"), 18: ("İhracat", "Bitkisel özsuyu ve özleri vb.", "milyar"), 19: ("İhracat", "Uçucu yağlar", "milyar"),
     21: ("İthalat", "Kahve, kahve kabuk ve kapçıkları vb.", "milyar"), 22: ("İthalat", "Çay vb.", "milyar"), 23: ("İthalat", "Piper, capsicum ve pimenta cinsi biberler", "milyar"),
     24: ("İthalat", "Bitki ve bitki kısımları", "milyar"), 25: ("İthalat", "Uçucu yağlar vb.", "milyar")}
out = {}
for i, s in enumerate(L):
    m = re.match(r"^\s*Tablo (\d+)\. Dünyada ülkelere göre", s)
    if not m or int(m.group(1)) not in T or "...." in s: continue
    kay = None
    t = int(m.group(1)); ys = None; rows = []
    for j in range(i + 1, i + 40):
        x = L[j]
        if re.match(r"^\s*Kaynak", x): kay = x.strip(); break
        yy = re.findall(r"\b(20\d\d)\b", x)
        if len(yy) >= 8 and ys is None: ys = [int(y) for y in yy]; continue
        mm = re.match(r"^\s*(\D+?)\s{2,}((?:-?[\d.,]+\s*)+)$", x)
        if mm and ys:
            v = mm.group(2).split()
            if len(v) != len(ys): print("UYARI", t, x); continue
            rows.append([mm.group(1).strip().replace("Kong", "Hong Kong"), [float(a.replace(".", "").replace(",", ".")) for a in v]])
    # kontrol: ülkeler + Diğer = Dünya
    d = {a: b for a, b in rows}
    if "Dünya" in d:
        fark = [round(sum(r[1][k] for r in rows if r[0] != "Dünya") - d["Dünya"][k], 2) for k in range(len(ys))]
        print(t, len(rows), ys[0], ys[-1], "toplam farkı", fark)
    out[t] = dict(akis=T[t][0], urun=T[t][1], olcek=T[t][2], yillar=ys, satirlar=rows, kaynak=kay)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
print(sorted({r[0] for v in out.values() for r in v["satirlar"]}))
