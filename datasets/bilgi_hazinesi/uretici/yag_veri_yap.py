import sys, json, re
sys.path.insert(0, sys.argv[3]); from yag_coz import etiket
L = open(sys.argv[1], encoding="utf-8").read().split("\n")
TOK = re.compile(r"(?<!\S)(-|_|\d[\d.,]*)(?!\S)")
def num(t, dec):
    if t in ("-", "_"): return None
    if dec: return float(t.replace(",", ".")) if ("." in t or "," in t) else int(t)
    if "," in t: return float(t.replace(".", "").replace(",", "."))
    return int(t.replace(".", ""))
def _hdr(st, n):
    for i in range(st + 1, st + 8):
        ms = list(re.finditer(r"(?<!\d)((?:19|20)\d{2})\*?(?!\d)", L[i]))
        if len(ms) >= n: return [m.end() for m in ms[:n]], i
    return None, None
def yt(st, n, dec=False, ilk=None):
    """Etiket + n değer. Etiketsiz değer satırı: üstündeki etiket parçası önek; altındaki parça (sonraki satır yeni değer satırı değilse) ek olur.
    Eksik değerli satırlar başlıktaki yıl sütunlarına sağ kenar konumuyla yerleştirilir."""
    ends, hi = _hdr(st, n)
    lines = []
    kaynak = None
    for i in range(st + 1, st + 120):
        s = L[i]
        if re.match(r"^\s*(Kaynak|haynak)", s): kaynak = s.strip(); break
        if not s.strip() or re.fullmatch(r"\s*\d{1,3}\s*", s) or "Sektör Politika Belgesi" in s or i == hi: continue
        lines.append(s)
    rows = []; on = []
    def isval(s): return len(TOK.findall(s)) >= 1 and (s[:list(TOK.finditer(s))[0].start()].strip() == "" or len(TOK.findall(s)) >= n - 3)
    for j, s in enumerate(lines):
        toks = list(TOK.finditer(s))
        lab = s[:toks[0].start()].strip() if toks else s.strip()
        if toks and (len(toks) >= n or (ends and len(toks) >= 2)):
            vt = toks[-n:] if len(toks) >= n else toks
            if len(toks) > n:
                # fazla belirteç: sondaki pay sütunu (ör. 100) ya da etiketteki sayı
                if toks[-1].group(1) in ("100", "100.0") and len(toks) == n + 1: vt = toks[:n]
                lab = s[:vt[0].start()].strip()
            raw = [num(m.group(1), dec) for m in vt]
            if len(vt) == n: vals = raw; poz = False
            else:
                vals = [None] * n; poz = True
                for m, v in zip(vt, raw):
                    k = min(range(n), key=lambda c: abs(ends[c] - m.end()))
                    if vals[k] is not None: raise SystemExit(f"çakışma {st}: {s!r}")
                    vals[k] = v
            lab_raw = " ".join(on + ([lab] if lab else [])); on = []
            rows.append([lab_raw, vals, poz])
        else:
            nxt = lines[j + 1] if j + 1 < len(lines) else ""
            nt = list(TOK.finditer(nxt))
            nxt_valonly = bool(nt) and nxt[:nt[0].start()].strip() == ""
            if nxt_valonly or not rows or rows[-1][0] and not (rows[-1][0] and not on and lines[j - 1] and not TOK.search(lines[j - 1]) is None and nxt_valonly):
                if nxt_valonly or not rows: on.append(lab)
                else: rows[-1][0] += " " + lab
            else: rows[-1][0] += " " + lab
    out = []
    for lab_raw, vals, poz in rows:
        parts = lab_raw.split()
        if parts and re.fullmatch(r"(19|20)\d{2}\*?", parts[-1]): lab = parts[-1]
        elif parts and re.fullmatch(r"(19|20)\d{2}\*?", parts[0]) and not ends: lab = parts[0]
        else: lab = " ".join(etiket(x) for x in parts)
        out.append([lab, vals, poz])
    return out, kaynak
def years_hdr(st, n):
    for i in range(st + 1, st + 8):
        ys = re.findall(r"(?<!\d)((?:19|20)\d{2})\*?(?!\d)", L[i])
        if len(ys) >= n: return [int(y) for y in ys[:n]]
    raise SystemExit(f"yıl başlığı yok {st}")
D = {}
# Yıl satırlı Türkiye tabloları
SP = {"T52": (2577, 9, False), "T53": (2608, 9, False), "T54": (2637, 7, False), "T76": (3934, 4, True), "T94": (4683, 7, True), "T95": (4771, 2, True)}
for k, (st, n, dec) in SP.items():
    r, kk = yt(st, n, dec); D[k] = [[x[0], x[1], x[2]] for x in r if re.fullmatch(r"(19|20)\d{2}\*?", x[0])]; D[k + "_k"] = kk
# Yıl sütunlu tablolar (ülke/ürün satırları)
for k, st, n, dec in (("T77", 3962, 11, False), ("T78", 4013, 11, False), ("T79", 4049, 11, False), ("T80", 4092, 11, False), ("T81", 4116, 11, False), ("T82", 4148, 11, False),
                      ("T83", 4191, 11, False), ("T84", 4238, 11, False), ("T85", 4269, 11, False), ("T86", 4310, 11, False), ("T87", 4339, 11, False), ("T88", 4360, 11, False),
                      ("T89", 4408, 11, False), ("T90", 4454, 11, False), ("T91", 4504, 11, False), ("T92", 4533, 11, False), ("T98", 4892, 9, True)):
    ys = years_hdr(st, n); r, kk = yt(st, n, dec); D[k] = {"yillar": ys, "satirlar": r, "kaynak": kk}
json.dump(D, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)
for k, v in D.items():
    if k.endswith("_k"): continue
    if isinstance(v, dict): print(k, v["yillar"][0], v["yillar"][-1], [(a, b[0], b[-1], z) for a, b, z in v["satirlar"]], v["kaynak"])
    else: print(k, len(v), v[0], v[-1], sum(x[2] for x in v))
