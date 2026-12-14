"""Vektörel bilimsel grafiklerden veri okuma (acil düzeltme 4, 14 Aralık 2026).

PDF'de çizim komutlarıyla (vektörel) çizilmiş çubuk ve nokta/çizgi grafiklerinde eksen tik etiketlerinden doğrusal
ölçek kurulur; çubuk yükseklikleri ve işaretçi konumları değere çevrilir. Resim olarak gömülü (raster) grafikler
okunmaz: "raster: okunamadı" diye raporlanır, tahmin üretilmez. Logaritmik eksen, kırık eksen ve 3B grafik
desteklenmez; eksen doğrusal uyum sınavını geçemeyen grafik "eksen doğrusal değil" diye bırakılır.

Okunan değerler ŞEKİLDEN OKUNMUŞTUR: çizim çözünürlüğüyle sınırlıdır, yazarın verdiği sayı değildir ve doğrulanmış
bilgi hazinesine yazılmaz. Ağ ve dosya yazımı yok; yalnız pdfplumber (requirements-server.txt) kullanılır.
"""
from __future__ import annotations

import re
from collections import Counter

V2_KATMAN = "Veri temizleme ve doğrulama"
SAYI = re.compile(r"^[−–-]?\d+(?:[.,]\d+)?%?$")
BASLIK = re.compile(r"^(?:Şekil|Sekil|Figure|Fig\.?|Grafik|Abbildung|Figura)$", re.I)
UYARI = "Şekilden okunmuştur: çizim çözünürlüğüyle sınırlı, yazarın verdiği sayı değildir; doğrulanmadı."
R2_ESIK = 0.9995
EN_AZ_TIK = 3


def sayi(metin):
    m = (metin or "").strip().replace("−", "-").replace("–", "-")
    if not SAYI.match(m):
        return None
    return float(m.rstrip("%").replace(",", "."))


def dogru_uydur(xs, ys):
    """En küçük kareler y = a·x + b ve R²."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    a = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    b = my - a * mx
    syy = sum((y - my) ** 2 for y in ys)
    r2 = 1 - sum((y - (a * x + b)) ** 2 for x, y in zip(xs, ys)) / syy if syy else 0
    return a, b, r2


def _eksen(kelimeler, anahtar, konum):
    """Aynı hizadaki (anahtar ±2 pt) en az 3 sayısal etiketten doğrusal eksen: [(a, b, r2, etiketler)]."""
    gruplar = {}
    for w in kelimeler:
        v = sayi(w["text"])
        if v is None:
            continue
        k = round(anahtar(w) / 2)
        gruplar.setdefault(k, []).append((konum(w), v, w))
    out = []
    for g in gruplar.values():
        g = sorted({(round(p, 1), v): (p, v, w) for p, v, w in g}.values(), key=lambda x: x[0])
        for parca in _bol(g):  # aynı hizadaki iki grafiğin etiketleri (üst üste grafikler) ayrı eksendir
            if len(parca) < 3 or len({v for _, v, _ in parca}) < 3:
                continue
            u = dogru_uydur([p for p, _, _ in parca], [v for _, v, _ in parca])
            if u:
                out.append({"a": u[0], "b": u[1], "r2": u[2], "etiketler": [w for _, _, w in parca]})
    return out


def _bol(g):
    """Ardışık etiket aralığı ortanca aralığın 2 katını aşınca dizi bölünür."""
    if len(g) < 4:
        return [g]
    ara = sorted(b[0] - a[0] for a, b in zip(g, g[1:]))
    orta = ara[len(ara) // 2]
    out, cur = [], [g[0]]
    for a, b in zip(g, g[1:]):
        if orta > 0 and b[0] - a[0] > 2 * orta:
            out.append(cur)
            cur = []
        cur.append(b)
    return out + [cur]


def _tikler(sayfa):
    """Eksen tik ve ızgara çizgileri: (yatay: [(y, x0, x1)], dikey: [(x, top, bottom)])."""
    yat, dik = [], []
    for o in list(sayfa.lines) + list(sayfa.curves) + list(sayfa.rects):
        w, h = o["x1"] - o["x0"], o["bottom"] - o["top"]
        if w > 1 and h <= 0.6:
            yat.append(((o["top"] + o["bottom"]) / 2, o["x0"], o["x1"]))
        elif h > 1 and w <= 0.6:
            dik.append(((o["x0"] + o["x1"]) / 2, o["top"], o["bottom"]))
    return yat, dik


def y_eksenleri(kelimeler, tikler=()):
    """Etiket konumu sağındaki tik ya da ızgara çizgisine kenetlenir (metin kutusu ortası tikle hizalı değildir). En az
    EN_AZ_TIK etiketi çizgiye kenetlenmeyen sayı sütunu eksen sayılmaz (tablodaki yıl sütunu grafik değildir)."""
    kenet = {}

    def konum(w):
        c = (w["top"] + w["bottom"]) / 2
        yakin = [t[0] for t in tikler if abs(t[0] - c) <= (w["bottom"] - w["top"]) and w["x1"] - 1 <= t[1] <= w["x1"] + 10]
        kenet[id(w)] = bool(yakin)
        return min(yakin, key=lambda y: abs(y - c)) if yakin else c
    return [e for e in _eksen(kelimeler, lambda w: w["x1"], konum)
            if e["a"] < 0 and sum(kenet.get(id(w), False) for w in e["etiketler"]) >= EN_AZ_TIK]


def x_eksenleri(kelimeler, tikler=()):
    kenet = {}

    def konum(w):
        c = (w["x0"] + w["x1"]) / 2
        yakin = [t[0] for t in tikler if abs(t[0] - c) <= (w["x1"] - w["x0"]) / 2 + 2 and w["top"] - 10 <= t[2] <= w["top"] + 1]
        kenet[id(w)] = bool(yakin)
        return min(yakin, key=lambda x: abs(x - c)) if yakin else c
    # x ekseni yalnız geçerli (tike kenetli) bir y ekseninin hemen altında aranır; Excel ızgarası kategori sınırında,
    # etiketi kategori ortasında olduğundan kenet şartı yerine en az 4 etiket istenir.
    return [e for e in _eksen(kelimeler, lambda w: w["top"], konum)
            if e["a"] > 0 and (sum(kenet.get(id(w), False) for w in e["etiketler"]) >= EN_AZ_TIK or len(e["etiketler"]) >= 4)]


def _renk(o):
    c = o.get("non_stroking_color")
    if isinstance(c, (list, tuple)):
        return tuple(round(float(x), 3) for x in c)
    return c if c is None else round(float(c), 3)


def _beyaz(c):
    return c is None or c == 1.0 or c == (1.0,) or c == (1.0, 1.0, 1.0) or c == (0.0, 0.0, 0.0, 0.0)


def _altyazi(satirlar, ust, alt):
    """Grafik bölgesine en yakın şekil başlığı (altta 80 pt ya da üstte 60 pt içinde)."""
    # Bilimsel yayında şekil başlığı çoğunlukla altta: üstteki başlık 30 pt cezayla yarışır.
    aday = [(abs(s["top"] - alt), s) for s in satirlar if alt - 5 <= s["top"] <= alt + 80] + \
           [(abs(ust - s["bottom"]) + 30, s) for s in satirlar if ust - 60 <= s["bottom"] <= ust + 5]
    return min(aday, key=lambda x: x[0])[1]["metin"] if aday else None


def _satirlar(kelimeler):
    sat = {}
    for w in sorted(kelimeler, key=lambda w: (round(w["top"]), w["x0"])):
        sat.setdefault(round(w["top"]), []).append(w)
    out = []
    for ws in sat.values():
        if BASLIK.match(ws[0]["text"]) and len(ws) > 1 and re.match(r"^\d+", ws[1]["text"]):
            out.append({"top": ws[0]["top"], "bottom": max(w["bottom"] for w in ws), "metin": " ".join(w["text"] for w in ws)[:200]})
    return out


def _kapali(pts):
    """Kapalı şekil (çerçeve, lejant kutusu) ya da x'i geri dönen çizim veri serisi değildir."""
    if len(pts) >= 3 and abs(pts[0][0] - pts[-1][0]) < 0.5 and abs(pts[0][1] - pts[-1][1]) < 0.5:
        return True
    return any(b[0] < a[0] - 0.5 for a, b in zip(pts, pts[1:]))


def _tike_bol(sayfa, kat, tikler):
    """Grafikte üst üste binen kategori etiketleri ("Damla0Damla1") x ekseni tiklerine göre bölünür: her harf en yakın
    tike verilir. En az 2 tik yoksa etiketler olduğu gibi kalır."""
    tikler = sorted(set(round(t, 1) for t in tikler))
    if len(tikler) < 2 or not kat:
        return kat
    ust, alt = min(w["top"] for w in kat) - 1, max(w["bottom"] for w in kat) + 1
    harf = [c for c in sayfa.chars if ust <= c["top"] and c["bottom"] <= alt and tikler[0] - 60 <= c["x0"] <= tikler[-1] + 60]
    out = {}
    for c in sorted(harf, key=lambda c: c["x0"]):
        t = min(tikler, key=lambda t: abs((c["x0"] + c["x1"]) / 2 - t))
        out.setdefault(t, []).append(c)
    return [{"text": "".join(c["text"] for c in cs).strip(), "x0": t - 0.5, "x1": t + 0.5, "top": cs[0]["top"], "bottom": cs[0]["bottom"]}
            for t, cs in out.items() if "".join(c["text"] for c in cs).strip()]


def sayfa_sekilleri(sayfa, no=None):
    """pdfplumber sayfasındaki vektörel grafikler: [{tur, sekil, eksen_r2, veriler|noktalar, durum, uyari}]."""
    kelimeler = sayfa.extract_words(keep_blank_chars=False, use_text_flow=False)
    satirlar = _satirlar(kelimeler)
    yat, dik = _tikler(sayfa)
    out = []
    for ye in y_eksenleri(kelimeler, yat):
        et = ye["etiketler"]
        ust, alt = min(w["top"] for w in et) - 8, max(w["bottom"] for w in et) + 8
        sol = max(w["x1"] for w in et)
        kayit = {"sayfa": no, "sekil": _altyazi(satirlar, ust, alt), "eksen_r2": round(ye["r2"], 6),
                 "eksen_etiketleri": [w["text"] for w in et], "uyari": UYARI}
        if ye["r2"] < R2_ESIK:
            out.append({**kayit, "tur": None, "durum": "eksen doğrusal değil (logaritmik ya da ayrıştırma hatası): okunmadı"})
            continue
        f = lambda y, e=ye: e["a"] * y + e["b"]  # noqa: E731
        # Çizim alanı en üst tikin üstüne taşabilir (otomatik kenar payı): nesne tabanı tik aralığında, tepesi
        # aralığın yarısı kadar yukarıya dek kabul edilir.
        pay = 0.5 * (alt - ust)
        # Eksen sıfırdan başlamıyorsa çubuk, kırpma yoluyla gizlenen kısmıyla eksenin altına taşar: taban alt sınırı geniştir.
        icerde = [o for o in sayfa.rects + sayfa.curves if o["x0"] >= sol - 1 and ust - 2 <= o["bottom"] <= alt + 2 * pay
                  and o["top"] >= ust - pay and o["top"] <= alt + 2]
        sag = max([o["x1"] for o in icerde] or [sol])
        cubuk = [r for r in sayfa.rects if r in icerde and r.get("fill") and not _beyaz(_renk(r)) and r["width"] > 2
                 and r["height"] > 0.5 and r["width"] < 0.6 * max(sag - sol, 1)]
        tabanlar = Counter(round(r["bottom"]) for r in cubuk) + Counter(round(r["top"]) for r in cubuk)
        if cubuk and tabanlar.most_common(1)[0][1] >= 2:
            taban = tabanlar.most_common(1)[0][0]
            bas_ust = {round(x["top"]) for x in satirlar}
            # Kırpılmış eksende etiketler tabanın değil çizim alanının altındadır; alanın alt kenarı sol dikey eksen
            # çizgisinin bittiği yerdir (yoksa en alt tik etiketi).
            omurga = [t[2] for t in dik if sol - 2 <= t[0] <= sol + 15 and t[2] - t[1] > 0.5 * (alt - ust)]
            ref = min(taban, max(omurga) if omurga else alt - 8)
            # Dar grafikte bitişik kategori etiketleri tek sözcük okunur: etiketler dar harf aralığıyla ayrıca okunur.
            kat = [w for w in sayfa.extract_words(x_tolerance=1) if ref < w["top"] <= ref + 25
                   and sol < (w["x0"] + w["x1"]) / 2 <= sag + 5 and round(w["top"]) not in bas_ust]
            if kat:  # yalnız tabanın altındaki ilk satır kategori etiketidir
                ilk = min(w["top"] for w in kat)
                kat = [w for w in kat if w["top"] <= ilk + 3]
                kat = _tike_bol(sayfa, kat, [t[0] for t in dik if t[2] - t[1] <= 10 and ref - 5 <= t[1] <= ref + 25
                                             and sol < t[0] <= sag + 5])
            veriler = []
            for r in sorted(cubuk, key=lambda r: r["x0"]):
                if abs(r["bottom"] - taban) <= 1.5:
                    deger = f(r["top"])
                elif abs(r["top"] - taban) <= 1.5:
                    deger = f(r["bottom"])
                else:
                    continue  # tabana değmeyen dolu kutu: açıklama (lejant) ya da yığılmış çubuk parçası
                orta = (r["x0"] + r["x1"]) / 2
                e = min(kat, key=lambda w: abs((w["x0"] + w["x1"]) / 2 - orta), default=None)
                veriler.append({"etiket": e["text"] if e else None, "deger": round(deger, 6), "renk": _renk(r),
                                "taban_degeri": round(f(taban), 6)})
            if veriler:
                out.append({**kayit, "tur": "çubuk", "durum": "okundu", "veriler": veriler})
                continue
        xe = [e for e in x_eksenleri(kelimeler, dik) if e["r2"] >= R2_ESIK and alt - 20 <= e["etiketler"][0]["top"] <= alt + 40]
        isaret = []
        if xe:  # işaretçi en alt/üst tikin dışına düşebilir: x ekseni etiketlerine kadar aranır
            alt_sinir = min(w["top"] for w in xe[0]["etiketler"])
            isaret = [o for o in sayfa.rects + sayfa.curves if o["x0"] >= sol - 1 and 1 < o["width"] <= 10 and 1 < o["height"] <= 10
                      and ust - pay <= (o["top"] + o["bottom"]) / 2 < alt_sinir]
        cizgi = []
        if xe and not isaret:  # işaretçisiz çizgi grafiği: çoklu çizginin köşeleri okunur
            alt_sinir = min(w["top"] for w in xe[0]["etiketler"])
            cizgi = [o for o in sayfa.curves if o["x0"] >= sol - 1 and o["width"] > 20 and len(o.get("pts") or []) >= 3
                     and ust - pay <= o["top"] and o["bottom"] < alt_sinir and not _kapali(o["pts"])]
        if xe and cizgi:
            g = xe[0]
            seriler = []
            for o in cizgi:
                nk = [{"x": round(g["a"] * x + g["b"], 4), "y": round(f(y), 4)} for x, y in o["pts"]]
                seriler.append({"renk": tuple(o["stroking_color"]) if isinstance(o.get("stroking_color"), (list, tuple))
                                else o.get("stroking_color"), "kesikli": bool(o.get("dash")), "noktalar": nk})
            out.append({**kayit, "tur": "çizgi", "durum": "okundu", "x_eksen_r2": round(g["r2"], 6), "seriler": seriler})
        elif xe and isaret:
            g = xe[0]
            noktalar = sorted({(round(g["a"] * (o["x0"] + o["x1"]) / 2 + g["b"], 4), round(f((o["top"] + o["bottom"]) / 2), 4))
                               for o in isaret})
            out.append({**kayit, "tur": "nokta", "durum": "okundu", "x_eksen_r2": round(g["r2"], 6),
                        "noktalar": [{"x": x, "y": y} for x, y in noktalar]})
        else:
            out.append({**kayit, "tur": None, "durum": "eksen var, çubuk ya da işaretçi bulunamadı: okunmadı"})
    eksenli = {o["sekil"] for o in out}
    for s in satirlar:  # başlığı olup ekseni bulunamayan şekil: büyük resim varsa raster
        if s["metin"] in eksenli:
            continue
        resim = [i for i in sayfa.images if i["width"] > 80 and i["height"] > 60 and
                 (s["top"] - 400 <= i["bottom"] <= s["top"] + 5 or s["bottom"] - 5 <= i["top"] <= s["bottom"] + 60)]
        if resim:
            out.append({"sayfa": no, "sekil": s["metin"], "tur": None, "durum": "raster: okunamadı", "uyari": UYARI})
    return out


def pdf_sekilleri(yol):
    import pdfplumber
    with pdfplumber.open(yol) as pdf:
        return [s for i, p in enumerate(pdf.pages, 1) for s in sayfa_sekilleri(p, i)]
