import sys, json, re
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
NUM = r"(?:\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?|•)"
def tn(s):
    if s == "•": return None
    return float(s.replace(".", "").replace(",", ".")) if "," in s else int(s.replace(".", ""))
def blok(st):
    out = []
    for i in range(st, st + 120):
        if re.match(r"^\s*Kaynak", L[i]): return out, L[i].strip()
        out.append(L[i])
    raise SystemExit(f"Kaynak yok {st}")
def yil_satir(st, n):
    b, k = blok(st); R = []
    for s in b:
        if "Sektör Politika Belgesi" in s: continue
        m = re.match(r"^\s*(\d{4})(\*?)\s+(.*)$", s)
        if not m: continue
        t = re.findall(NUM, m.group(3))
        if len(t) != n: raise SystemExit(f"{st}: {s!r} -> {t}")
        R.append([int(m.group(1)), m.group(2) == "*", [tn(x) for x in t]])
    return R, k
def ad_satir(st, n, birlestir=True):
    b, k = blok(st); R = []; on = ""
    for s in b[1:]:
        if "Sektör Politika Belgesi" in s or not s.strip(): continue
        m = re.match(r"^\s*(.*?)\s{2,}((?:" + NUM + r"\s*)+)$", s)
        if m and len(re.findall(NUM, m.group(2))) == n:
            R.append([(on + " " + m.group(1)).strip() if on else m.group(1).strip(), [tn(x) for x in re.findall(NUM, m.group(2))]]); on = ""
        elif re.fullmatch(r"\s*\d{1,3}\s*", s): continue
        elif birlestir and R and s.strip() and not on:
            R[-1][0] += " " + s.strip()
    return R, k
D = {}
for key, st, n in (("T6", 2084, 3), ("T9", 2409, 1), ("T12", 2690, 6), ("T13", 2749, 6), ("T14", 2811, 5), ("T15", 2858, 5), ("T16", 2919, 5),
                   ("T24", 4185, 1), ("T26", 4288, 1), ("T27", 4340, 2), ("T29", 4513, 2), ("T31", 4706, 2), ("T32", 4742, 2), ("T39", 5936, 3)):
    D[key] = yil_satir(st, n)
for key, st, n in (("T10", 2447, 2), ("T25", 4243, 4), ("T28", 4402, 2), ("T41", 6109, 2), ("T33", 4767, 3), ("T35", 4934, 3)):
    D[key] = ad_satir(st, n)
# T17: hastalık + tür + 5 yıl; ikinci satır ad devamı
b, k = blok(3750); R = []
for s in b[1:]:
    m = re.match(r"^\s{1,4}(\S.*?)\s{2,}(\S.*?)\s{2,}((?:" + NUM + r"\s*){5})$", s)
    if m: R.append([m.group(1).strip(), m.group(2).strip(), [tn(x) for x in re.findall(NUM, m.group(3))]])
    elif s.strip() and R:
        p = re.split(r"\s{2,}", s.strip())
        if s.startswith("  ") and len(s) - len(s.lstrip()) > 15: R[-1][1] += p[0]
        else: R[-1][0] += " " + p[0]
D["T17"] = (R, k)
# T8: OIE M/V/Ö 2008-2019
b, k = blok(2261); R = []; ad = []; cur = None
for s in b[3:]:
    m = re.match(r"^\s*(\S.*?)?\s+([MVÖ])\s+(.*)$", s)
    if m:
        t = re.findall(r"\d+|•", m.group(3))
        # birleşik sayılar (ör. '11763 11038') zaten ayrık; uzunluk 12 olmalı
        if len(t) != 12: raise SystemExit(f"T8 {s!r} {t}")
        if m.group(1): ad.append(m.group(1).strip())
        R.append([m.group(2), [None if x == "•" else int(x) for x in t], len(R)])
    elif s.strip(): ad.append(s.strip())
# Hastalık adları sırası: her 3 satır bir hastalık
H = ["Şarbon", "Mavidil", "Sığır Tüberküloz", "Sığır Bruselloz", "Koyun keçi Bruselloz", "Şap", "Sığırların nodüler ekzantemi (Lumpy skin)", "Newcastle (Yalancı Tavuk Vebası)", "Arıların Amerikan yavru çürüklüğü", "Koyun keçi vebası", "Kuduz", "Koyun keçi çiçek"]
D["T8"] = ([[H[i // 3], r[0], r[1]] for i, r in enumerate(R)], k)
assert len(R) == 36 and [r[0] for r in R] == list('MVÖ')*12, len(R)
json.dump(D, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
for k_, (r, kk) in D.items(): print(k_, len(r), kk, r[:2] if k_ in ("T10","T25","T28","T41","T33","T35","T17","T8") else r[0])
