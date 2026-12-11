"""Türetilmiş iklim göstergeleri. Kaynaksız il sayısı üretmez.

ETc, FAO-56 Denklem 58: ETc = Kc × ET₀. Kc aralıksa tek sayı seçilmez.
SPI, gama dağılımı ve standart normal (WMO SPI kullanıcı kılavuzu adresi 2026-12-09'da PDF olarak açıldı).
SPEI, Vicente-Serrano, Beguería ve López-Moreno (2010), Journal of Climate 23: 1696-1718,
https://doi.org/10.1175/2009JCLI2909.1 (sayfa 2026-12-09'da açıldı). Dağılım genelleştirilmiş lojistik (L-moment).
Toprak suyu, FAO-56 Denklem 85: https://www.fao.org/4/x0490e/x0490e0e.htm (2026-12-09).
GDD ve don: ürün tabanı ve çim minimumu kaynakta yoksa alan boş kalır.
"""
import math

SPI_KAYNAK = "https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf"
SPEI_KAYNAK = "https://doi.org/10.1175/2009JCLI2909.1"
SU_KAYNAK = "https://www.fao.org/4/x0490e/x0490e0e.htm"
EN_AZ_YIL = 30  # SPI/SPEI kalibrasyonu; daha kısa dizide indeks yazılmaz


def kc_sayi(deger):
    """Tek sayıya çevrilir. Aralık, boş veya metin ise None."""
    if deger is None or deger == "":
        return None
    if isinstance(deger, bool):
        return None
    if isinstance(deger, (int, float)):
        return float(deger)
    metin = str(deger).strip()
    if any(isaret in metin for isaret in ("-", "–", "—")):
        return None
    try:
        return float(metin)
    except ValueError:
        return None


def kc_egrisi(kc_ini, kc_mid, kc_end, sureler):
    """FAO-56 tek katsayı eğrisi. sureler: (ini, gelisme, orta, son) gün.

    Aralık olan katsayıda eğri üretilmez. Sürelerden biri 0'dan küçükse veya
    gelişme/son evre 0 ise doğrusal parça tanımsızdır; None döner.
    """
    ini, dev, mid, late = (int(s) for s in sureler)
    if min(ini, dev, mid, late) < 0 or dev == 0 or late == 0:
        return None
    a, b, c = kc_sayi(kc_ini), kc_sayi(kc_mid), kc_sayi(kc_end)
    if a is None or b is None or c is None:
        return None
    gun = []
    for d in range(1, ini + dev + mid + late + 1):
        if d <= ini:
            k = a
        elif d <= ini + dev:
            k = a + (b - a) * (d - ini) / dev
        elif d <= ini + dev + mid:
            k = b
        else:
            k = b + (c - b) * (d - ini - dev - mid) / late
        gun.append(round(k, 4))
    return gun


def etc_seri(et0, kc):
    """Günlük ETc (mm). Uzunluklar eşit değilse veya ET₀ boşsa o gün None."""
    if kc is None or len(et0) != len(kc):
        return None
    out = []
    for e, k in zip(et0, kc):
        if e is None or e == "":
            out.append(None)
        else:
            out.append(round(float(e) * k, 3))
    return out


def etc_urun(et0, kc_ini, kc_mid, kc_end, sureler, ekim_tarihi):
    """Ekim tarihi veya sayısal Kc yoksa hesap yapılmaz."""
    if not ekim_tarihi:
        return {"durum": "kanıt gerekli", "neden": "ekim tarihi yok", "etc": None, "kaynak": SU_KAYNAK}
    kc = kc_egrisi(kc_ini, kc_mid, kc_end, sureler)
    if kc is None:
        return {"durum": "kanıt gerekli", "neden": "Kc aralık ya da evre süresi yok", "etc": None, "kaynak": SU_KAYNAK}
    seri = etc_seri(et0, kc)
    if seri is None:
        return {"durum": "kanıt gerekli", "neden": "ET₀ uzunluğu evre toplamına uymuyor", "etc": None, "kaynak": SU_KAYNAK}
    return {"durum": "hesaplandi", "neden": "", "etc": seri, "kc": kc, "kaynak": SU_KAYNAK}


def _ln_gamma(z):
    """Lanczos ln Γ(z), z > 0."""
    cof = (
        76.18009172947146, -86.50532032941677, 24.01409824083091,
        -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5,
    )
    x = float(z)
    y = x
    tmp = x + 5.5
    tmp -= (x + 0.5) * math.log(tmp)
    ser = 1.000000000190015
    for c in cof:
        y += 1
        ser += c / y
    return -tmp + math.log(2.5066282746310005 * ser / x)


def _gamma_seri(a, x):
    """Alt tamamlanmamış gama, düzenli, x < a+1."""
    gln = _ln_gamma(a)
    ap, toplam, delta = a, 1.0 / a, 1.0 / a
    for _ in range(200):
        ap += 1
        delta *= x / ap
        toplam += delta
        if abs(delta) < abs(toplam) * 1e-12:
            break
    return toplam * math.exp(-x + a * math.log(x) - gln)


def _gamma_surekli(a, x):
    """Üst tamamlanmamış gama, Lentz; P = 1 - Q."""
    gln = _ln_gamma(a)
    b, c, d = x + 1 - a, 1e30, 1.0 / (x + 1 - a)
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        if abs(d) < 1e-30:
            d = 1e-30
        c = b + an / c
        if abs(c) < 1e-30:
            c = 1e-30
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-12:
            break
    return 1 - math.exp(-x + a * math.log(x) - gln) * h


def gamma_cdf(x, shape, scale):
    """Gama CDF. shape ve scale > 0. x <= 0 ise 0."""
    if x <= 0:
        return 0.0
    y = x / scale
    if y < shape + 1:
        return _gamma_seri(shape, y)
    return _gamma_surekli(shape, y)


def _norm_ters(p):
    """Standart normal tersi, Acklam yaklaşımı. p (0,1) içinde olmalı."""
    if not 0 < p < 1:
        raise ValueError("olasılık (0,1) aralığında olmalı")
    a = (-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00)
    b = (-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00)
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


def _yetersiz(neden, kaynak):
    return {"durum": "yetersiz", "neden": neden, "indeks": None, "kaynak": kaynak}


def spi(degerler, en_az=EN_AZ_YIL, kal=None):
    """Tek takvim ayının yıllar boyu yağış dizisi için SPI.

    Sıfırlar ayrı olasılık. Gama, Thom kestiricisiyle yalnız pozitif değerlere oturtulur.
    30 yıldan kısa, boş değerli veya varyansı olmayan dizide indeks üretilmez.
    kal: her değer için True/False; verilirse dağılım yalnız True olan (kalibrasyon) yıllarla kurulur, bütün yıllar dönüştürülür.
    """
    if kal is not None and sum(bool(k) for k in kal) < en_az:
        return _yetersiz(f"kalibrasyon dönemi için en az {en_az} yıl gerekir", SPI_KAYNAK)
    if len(degerler) < en_az:
        return _yetersiz(f"kalibrasyon için en az {en_az} yıl gerekir", SPI_KAYNAK)
    if any(v is None or v == "" for v in degerler):
        return _yetersiz("boş değer var; doldurulmadı", SPI_KAYNAK)
    xs = [float(v) for v in degerler]
    if any(v < 0 for v in xs):
        return _yetersiz("yağış negatif olamaz", SPI_KAYNAK)
    ks = xs if kal is None else [v for v, k in zip(xs, kal) if k]
    n = len(ks)
    pozitif = [v for v in ks if v > 0]
    q = (n - len(pozitif)) / n
    if len(pozitif) < 3:
        return _yetersiz("gama için yeterli yağışlı yıl yok", SPI_KAYNAK)
    ortalama = sum(pozitif) / len(pozitif)
    log_ort = sum(math.log(v) for v in pozitif) / len(pozitif)
    A = math.log(ortalama) - log_ort
    if A <= 1e-12:
        return _yetersiz("yağışlı yıllar birbirine çok yakın; gama oturmuyor", SPI_KAYNAK)
    shape = (1 + math.sqrt(1 + 4 * A / 3)) / (4 * A)
    scale = ortalama / shape
    indeks = []
    for v in xs:
        if v == 0 and q == 0:  # kalibrasyon döneminde hiç sıfır yok, bu yıl sıfır: olasılık tanımsız, uydurulmaz
            indeks.append(None)
            continue
        if v == 0:
            p = min(max(q, 1e-10), 1 - 1e-10)
        else:
            p = q + (1 - q) * gamma_cdf(v, shape, scale)
            p = min(max(p, 1e-10), 1 - 1e-10)
        indeks.append(round(_norm_ters(p), 3))
    return {"durum": "hesaplandi", "neden": "", "indeks": indeks, "kaynak": SPI_KAYNAK,
            "sekil": round(shape, 4), "olcek": round(scale, 4), "sifir_olasiligi": round(q, 4)}


def _pwm(xs):
    """Yansız olasılık ağırlıklı momentler b0, b1, b2 (Hosking 1990; Hosking ve Wallis 1997, Denk. 2.4).

    Önceki sürüm (1 − (i − 0,35)/n) çizim konumlu α-PWM kullanıyordu. Bu kestirici konumdan bağımsız değildir: ağırlıkların
    toplamı sıfır değil, n'ye bölünmüş 0,3'tür; denge (P − ET₀) sıfırdan uzak olduğunda (kurak aylarda −170 mm gibi) λ2
    sistematik olarak sapıyor, dağılım fazla dar kuruluyor ve indeksin standart sapması 1'in üstüne çıkıyordu.
    Yansız kestirici kaydırmadan etkilenmez; SPEI R paketinin varsayılanı da budur ('ub-pwm')."""
    n = len(xs)
    s = sorted(xs)
    b0 = sum(s) / n
    b1 = sum((i - 1) / (n - 1) * v for i, v in enumerate(s, 1)) / n
    b2 = sum((i - 1) * (i - 2) / ((n - 1) * (n - 2)) * v for i, v in enumerate(s, 1)) / n
    return b0, b1, b2


def _lmom(xs):
    """İlk üç L-moment (λ1, λ2, λ3) yansız PWM'lerden."""
    b0, b1, b2 = _pwm(xs)
    return b0, 2 * b1 - b0, 6 * b2 - 6 * b1 + b0


def glo_param(xs):
    """Genelleştirilmiş lojistik (ξ, α, k). α <= 0 ise None."""
    l1, l2, l3 = _lmom(xs)
    if l2 <= 0:
        return None
    k = -l3 / l2
    if abs(k) < 1e-6:
        return l1, l2, 0.0
    if abs(k) >= 1:
        return None
    alpha = l2 * math.sin(k * math.pi) / (k * math.pi)
    xi = l1 - alpha * ((1 / k) - math.pi / math.sin(k * math.pi))
    if alpha <= 0:
        return None
    return xi, alpha, k


def glo_cdf(x, xi, alpha, k):
    if abs(k) < 1e-6:
        return 1 / (1 + math.exp(-(x - xi) / alpha))
    y = k * (x - xi) / alpha
    if y >= 1:
        return 0.0 if k > 0 else 1.0
    return 1 / (1 + (1 - y) ** (1 / k))


def pe3_param(xs):
    """Pearson III (μ, σ, γ), L-momentlerden (Hosking ve Wallis 1997, A.8 yaklaşımı). Oturmazsa None."""
    l1, l2, l3 = _lmom(xs)
    if l2 <= 0:
        return None
    t3 = l3 / l2
    if abs(t3) >= 1:
        return None
    if abs(t3) < 1 / 3:
        z = 3 * math.pi * t3 * t3
        a = (1 + 0.2906 * z) / (z + 0.1882 * z * z + 0.0442 * z ** 3) if z > 0 else float("inf")
    else:
        z = 1 - abs(t3)
        a = (0.36067 * z - 0.59567 * z * z + 0.25361 * z ** 3) / (1 - 2.78861 * z + 2.56096 * z * z - 0.77045 * z ** 3)
    if not a > 0:
        return None
    if a > 1e4:  # çarpıklık sıfıra yakın: normal dağılım
        return l1, l2 * math.sqrt(math.pi), 0.0
    sigma = l2 * math.sqrt(math.pi) * math.sqrt(a) * math.exp(math.lgamma(a) - math.lgamma(a + 0.5))
    return l1, sigma, math.copysign(2 / math.sqrt(a), t3)


def pe3_cdf(x, mu, sigma, g):
    if g == 0:
        return 0.5 * math.erfc(-(x - mu) / (sigma * math.sqrt(2)))
    a = 4 / (g * g)
    beta = 0.5 * sigma * abs(g)
    xi = mu - 2 * sigma / g
    if g > 0:
        return gamma_cdf(x - xi, a, beta) if x > xi else 0.0
    return 1 - gamma_cdf(xi - x, a, beta) if x < xi else 1.0


def gev_param(xs):
    """GEV (ξ, α, k), L-momentlerden (Hosking, Wallis ve Wood 1985). Oturmazsa None."""
    l1, l2, l3 = _lmom(xs)
    if l2 <= 0:
        return None
    t3 = l3 / l2
    c = 2 / (3 + t3) - math.log(2) / math.log(3)
    k = 7.8590 * c + 2.9554 * c * c
    if abs(k) < 1e-6:
        alpha = l2 / math.log(2)
        return l1 - 0.5772156649 * alpha, alpha, 0.0
    if k <= -1:
        return None
    alpha = l2 * k / ((1 - 2 ** (-k)) * math.gamma(1 + k))
    if alpha <= 0:
        return None
    return l1 - alpha * (1 - math.gamma(1 + k)) / k, alpha, k


def gev_cdf(x, xi, alpha, k):
    if k == 0:
        return math.exp(-math.exp(-(x - xi) / alpha))
    y = 1 - k * (x - xi) / alpha
    if y <= 0:
        return 1.0 if k > 0 else 0.0
    return math.exp(-(y ** (1 / k)))


DAGILIMLAR = {"genelleştirilmiş lojistik": (glo_param, glo_cdf), "Pearson III": (pe3_param, pe3_cdf), "GEV": (gev_param, gev_cdf)}


def _donustur(D, cdf, param):
    indeks, sinir = [], 0
    for d in D:
        ham = cdf(d, *param)
        if ham <= 0.0 or ham >= 1.0:  # değer, oturtulan sınırlı dağılımın dışında: ±6,4'e kırpılıp uydurulmaz
            indeks.append(None)
            sinir += 1
            continue
        indeks.append(round(_norm_ters(min(max(ham, 1e-10), 1 - 1e-10)), 3))
    return indeks, sinir


def _sapma(indeks, kal):
    xs = [v for v, k in zip(indeks, kal) if k and v is not None]
    if len(xs) < 2:
        return float("inf")
    m = sum(xs) / len(xs)
    return abs(m) + abs((sum((v - m) ** 2 for v in xs) / len(xs)) ** 0.5 - 1)


def spei(yagis, et0, en_az=EN_AZ_YIL, kal=None, yedek=False):
    """Aynı takvim ayının P ve ET₀ dizilerinden SPEI. D = P − ET₀. Eksik değer doldurulmaz.

    kal: verilirse dağılım yalnız kalibrasyon yıllarıyla kurulur, bütün yıllar dönüştürülür.
    yedek: genelleştirilmiş lojistik zayıf oturursa (kalibrasyon indekslerinin ortalaması/ss'si 0/1'den uzak) ya da bir
    değer dağılımın sınırı dışında kalırsa Pearson III ve GEV de denenir; bütün değerleri kapsayanlar arasından kalibrasyon
    indeksleri 0/1'e en yakın olan seçilir ve `dagilim` alanına yazılır. Hiçbiri kapsamıyorsa sınır dışı değer boş kalır."""
    if len(yagis) != len(et0):
        return _yetersiz("yağış ve ET₀ uzunluğu eşit değil", SPEI_KAYNAK)
    if kal is not None and sum(bool(k) for k in kal) < en_az:
        return _yetersiz(f"kalibrasyon dönemi için en az {en_az} yıl gerekir", SPEI_KAYNAK)
    if len(yagis) < en_az:
        return _yetersiz(f"kalibrasyon için en az {en_az} yıl gerekir", SPEI_KAYNAK)
    if any(v is None or v == "" for v in list(yagis) + list(et0)):
        return _yetersiz("boş değer var; doldurulmadı", SPEI_KAYNAK)
    D = [float(p) - float(e) for p, e in zip(yagis, et0)]
    kal = [True] * len(D) if kal is None else [bool(k) for k in kal]
    fit = [d for d, k in zip(D, kal) if k]
    adaylar = []
    for ad, (par_f, cdf) in DAGILIMLAR.items():
        if ad != "genelleştirilmiş lojistik" and not yedek:
            continue
        par = par_f(fit)
        if par is None:
            continue
        indeks, sinir = _donustur(D, cdf, par)
        adaylar.append({"dagilim": ad, "indeks": indeks, "sinir_disi": sinir, "sapma": _sapma(indeks, kal)})
        if ad == "genelleştirilmiş lojistik" and sinir == 0 and adaylar[0]["sapma"] <= 0.25:
            break  # lojistik iyi oturdu: yedek denenmez
    if not adaylar:
        return _yetersiz("lojistik dağılım oturmadı", SPEI_KAYNAK)
    if yedek:
        kapsayan = [a for a in adaylar if a["sinir_disi"] == 0] or adaylar
        sec = min(kapsayan, key=lambda a: (a["sinir_disi"], a["sapma"]))
    else:
        sec = adaylar[0]
    return {"durum": "hesaplandi", "neden": "", "indeks": sec["indeks"], "denge": [round(d, 3) for d in D],
            "sinir_disi": sec["sinir_disi"], "dagilim": sec["dagilim"], "kaynak": SPEI_KAYNAK}


def su_dengesi(gunler, taw_mm, kapiler_mm=None):
    """FAO-56 Denklem 85. Kapiler yükseliş çağıran vermediyse hesaplanmaz.

    gunler: {yagis_mm, yuzey_akisi_mm, sulama_mm, etc_mm}. Dr, 0 ile TAW arasında.
    Derine sızma, Denklem 88: fazlalık varsa Dr o gün 0 olur.
    ETc, kök bölgesi stresiyle (RAW) burada kısılmaz; çağıran kısılmış ETc vermelidir.
    """
    if kapiler_mm is None:
        return {"durum": "kanıt gerekli", "neden": "kapiler yükseliş verilmedi", "dr": None, "kaynak": SU_KAYNAK}
    if taw_mm is None or float(taw_mm) <= 0:
        return {"durum": "kanıt gerekli", "neden": "toplam kullanılabilir su (TAW) verilmedi", "dr": None, "kaynak": SU_KAYNAK}
    taw = float(taw_mm)
    cr = float(kapiler_mm)
    dr_once = 0.0
    dr, dp = [], []
    for g in gunler:
        if any(g.get(k) is None or g.get(k) == "" for k in ("yagis_mm", "yuzey_akisi_mm", "sulama_mm", "etc_mm")):
            return {"durum": "kanıt gerekli", "neden": "günlük yağış, akış, sulama veya ETc boş", "dr": None, "kaynak": SU_KAYNAK}
        p, ro, sulama, etc = (float(g["yagis_mm"]), float(g["yuzey_akisi_mm"]), float(g["sulama_mm"]), float(g["etc_mm"]))
        fazla = (p - ro) + sulama - etc - dr_once
        sizma = fazla if fazla > 0 else 0.0
        bugun = dr_once - (p - ro) - sulama - cr + etc + sizma
        bugun = min(taw, max(0.0, bugun))
        dr.append(round(bugun, 3))
        dp.append(round(sizma, 3))
        dr_once = bugun
    return {"durum": "hesaplandi", "neden": "", "dr": dr, "derine_sizma": dp, "kaynak": SU_KAYNAK}


def gdd_gun(tmax, tmin, taban, tavan=None, yontem="ortalama"):
    """Büyüme derece günü. Ürün tabanı bu fonksiyonun içinde yoktur; çağıran verir.

    yontem ortalama: max(0, (Tmax+Tmin)/2 − taban). İklim katmanındaki gdd_taban10 ile aynı biçim.
    yontem kirpma: uçlar [taban, tavan] aralığına çekilir, sonra ortalama.
    """
    if tmax is None or tmin is None or taban is None or tmax == "" or tmin == "":
        return None
    tx, tn, taban = float(tmax), float(tmin), float(taban)
    if yontem == "kirpma":
        if tavan is None:
            return None
        tavan = float(tavan)
        tx = min(max(tx, taban), tavan)
        tn = min(max(tn, taban), tavan)
        return round(max(0.0, (tx + tn) / 2 - taban), 3)
    if yontem != "ortalama":
        raise ValueError("yontem ortalama veya kirpma olmalı")
    return round(max(0.0, (tx + tn) / 2 - taban), 3)


def gdd_toplam(sicaklik, taban, tavan=None, yontem="ortalama"):
    """(tmax, tmin) listesi. Boş gün toplama girmez ve sayılır."""
    if taban is None:
        return {"durum": "kanıt gerekli", "neden": "taban sıcaklığı kaynaklı değil", "toplam": None, "eksik_gun": None}
    toplam, eksik = 0.0, 0
    for tmax, tmin in sicaklik:
        g = gdd_gun(tmax, tmin, taban, tavan, yontem)
        if g is None:
            eksik += 1
        else:
            toplam += g
    return {"durum": "hesaplandi", "neden": "", "toplam": round(toplam, 3), "eksik_gun": eksik}


def don_gunu(sicaklik, esik=0.0):
    """Hava sıcaklığı eşiğinin altındaki gün sayısı. None günler sayılmaz, eksik olarak yazılır.

    Çim (yer) minimumu yoksa zirai don ayrı alanda üretilmez.
    """
    if sicaklik is None:
        return {"durum": "kanıt gerekli", "neden": "çim veya yer minimum sıcaklığı yok", "gun": None, "eksik": None}
    gun, eksik = 0, 0
    for v in sicaklik:
        if v is None or v == "":
            eksik += 1
        elif float(v) < esik:
            gun += 1
    return {"durum": "hesaplandi", "neden": "", "gun": gun, "eksik": eksik, "esik": esik}


# --- İl kuraklık arşivi: SPI ve SPEI (1981–2025) -------------------------------------------------------------------
# Yağış: CHIRPS il alanı ortalaması (datasets/iklim/chirps_il_aylik.csv.gz, yagis_mm_alan).
# ET₀: AgERA5 FAO-56 il ortalaması (1981–2014 ve 2015–2025 dosyaları, yontem=il_ortalamasi).
# İki kaynak farklıdır (CHIRPS uydu+istasyon, AgERA5 yeniden analiz); il alanı ortalamaları aynı il sınırına dayanır.
# Kalibrasyon: her takvim ayı için seçilen dönemin bütün yılları (eksiksizse); dönem dışı değer üretilmez.
OLCEKLER = (1, 3, 6, 12)


def _oku_gz(yol):
    import csv
    import gzip
    with gzip.open(yol, "rt", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def il_aylik_girdi(kok=None):
    """→ {plaka: {(yil, ay): (yagis_mm, et0_mm)}} ve {plaka: il adı}. Eksik ay boş (None) kalır."""
    from pathlib import Path
    kok = Path(kok or Path(__file__).resolve().parents[1] / "datasets/iklim")
    p, e, ad = {}, {}, {}
    for r in _oku_gz(kok / "chirps_il_aylik.csv.gz"):
        if r["yagis_mm_alan"] != "" and r["eksik_gun_alan"] in ("", "0"):
            p[(int(r["plaka"]), int(r["yil"]), int(r["ay"]))] = float(r["yagis_mm_alan"])
    for dosya in ("agera5_et0_1981_2014_il_aylik.csv.gz", "agera5_et0_il_aylik.csv.gz"):
        for r in _oku_gz(kok / dosya):
            if r["gosterge"] == "et0_toplam_mm" and r["yontem"] == "il_ortalamasi" and r["deger"] != "":
                e[(int(r["plaka"]), int(r["yil"]), int(r["ay"]))] = float(r["deger"])
                ad[int(r["plaka"])] = r["il"]
    out = {}
    for (pl, y, m) in set(p) | set(e):
        out.setdefault(pl, {})[(y, m)] = (p.get((pl, y, m)), e.get((pl, y, m)))
    return out, ad


def _birikimli(seri, olcek):
    """Aylık dizi → olcek aylık hareketli toplam; pencerede boş varsa boş."""
    out = []
    for i in range(len(seri)):
        pencere = seri[i - olcek + 1:i + 1] if i + 1 >= olcek else None
        out.append(None if pencere is None or any(v is None for v in pencere) else sum(pencere))
    return out


def uyum_durumu(sonuc, ort_esik=0.25, sd_aralik=(0.8, 1.25)):
    """Kalibrasyon dizisindeki indekslerin ortalaması ~0 ve standart sapması ~1 olmalı. Değilse dağılım veriye oturmamıştır
    (ör. kurak mevsimde neredeyse sabit yağış/denge): seri "zayıf" işaretlenir, değer silinmez ya da düzeltilmez."""
    xs = [v for v in (sonuc.get("indeks") or []) if v is not None]
    if sonuc.get("durum") != "hesaplandi" or len(xs) < 2:
        return ""
    m = sum(xs) / len(xs)
    sd = (sum((v - m) ** 2 for v in xs) / len(xs)) ** 0.5
    return "iyi" if abs(m) <= ort_esik and sd_aralik[0] <= sd <= sd_aralik[1] else f"zayıf (ort {m:.2f}, ss {sd:.2f})"


def il_kuraklik(girdi, yillar, olcekler=OLCEKLER, en_az=EN_AZ_YIL, kalibrasyon=None, yedek=False):
    """Bir ilin {(yil, ay): (P, ET₀)} girdisinden SPI ve SPEI satırları. Her ölçek ve takvim ayı ayrı kalibre edilir.
    Dizide boş değer varsa (o ay ve ölçek) indeks yazılmaz ve neden satıra girer; değer uydurulmaz."""
    aylar = [(y, m) for y in yillar for m in range(1, 13)]
    P = [girdi.get(k, (None, None))[0] for k in aylar]
    E = [girdi.get(k, (None, None))[1] for k in aylar]
    satirlar = []
    for olcek in olcekler:
        Pc, Ec = _birikimli(P, olcek), _birikimli(E, olcek)
        for ay in range(1, 13):
            idx = [i for i, (y, m) in enumerate(aylar) if m == ay]
            # İlk yılın ilk (olcek-1) ayı pencereyi dolduramaz: o yıl dışarıda kalır, kalibrasyon kalan yıllarla yapılır.
            idx = [i for i in idx if i + 1 >= olcek]
            p, e = [Pc[i] for i in idx], [Ec[i] for i in idx]
            kal = None if kalibrasyon is None else [kalibrasyon[0] <= aylar[i][0] <= kalibrasyon[1] for i in idx]
            s, d = spi(p, en_az, kal), spei(p, e, en_az, kal, yedek)
            # Uyum, dağılımın kurulduğu yıllarda ölçülür.
            sec = (lambda r: r) if kal is None else (lambda r: {**r, "indeks": [v for v, k in zip(r["indeks"] or [], kal) if k]})
            uyum = {"spi": uyum_durumu(sec(s)), "spei": uyum_durumu(sec(d))}
            for j, i in enumerate(idx):
                satirlar.append({"yil": aylar[i][0], "ay": ay, "olcek_ay": olcek,
                                 "yagis_mm": None if p[j] is None else round(p[j], 1),
                                 "et0_mm": None if e[j] is None else round(e[j], 1),
                                 "denge_mm": None if p[j] is None or e[j] is None else round(p[j] - e[j], 1),
                                 "spi": s["indeks"][j] if s["durum"] == "hesaplandi" else None,
                                 "spei": d["indeks"][j] if d["durum"] == "hesaplandi" else None,
                                 "spi_uyum": uyum["spi"], "spei_uyum": uyum["spei"], "spei_dagilim": d.get("dagilim", ""),
                                 "neden": "; ".join([x["neden"] for x in (s, d) if x["durum"] != "hesaplandi"]
                                                    + (["SPI: kalibrasyon döneminde sıfır yağış yok, bu yıl sıfır; indeks yazılmadı"]
                                                       if s["durum"] == "hesaplandi" and s["indeks"][j] is None else [])
                                                    + (["SPEI: değer oturtulan lojistik dağılımın sınırı dışında; indeks yazılmadı"]
                                                       if d["durum"] == "hesaplandi" and d["indeks"][j] is None else []))})
    return satirlar


def turkiye_yagis(kok=None):
    """CHIRPS il alanı ortalamalarından Türkiye yıllık yağışı → ({yıl: il alanıyla ağırlıklı mm}, {yıl: ağırlıksız il ortalaması}).
    MGM'nin alansal ortalamasıyla karşılaştırılabilir olan ağırlıklı değerdir; ağırlıksız ortalama küçük ve yağışlı illeri büyük
    illerle eş tutar (2025: 461 mm'ye karşı 424 mm; 1991–2020 normali 706'ya karşı 653 mm)."""
    from collections import defaultdict
    from pathlib import Path
    kok = Path(kok or Path(__file__).resolve().parents[1] / "datasets/iklim")
    alan = defaultdict(float)
    for r in _oku_gz(kok / "chirps_hucre_agirlik.csv.gz"):
        alan[int(r["plaka"])] += float(r["il_hucre_alani_km2"])
    yil = defaultdict(lambda: defaultdict(float))
    for r in _oku_gz(kok / "chirps_il_aylik.csv.gz"):
        if r["yagis_mm_alan"]:
            yil[int(r["yil"])][int(r["plaka"])] += float(r["yagis_mm_alan"])
    return ({y: sum(v * alan[p] for p, v in d.items()) / sum(alan[p] for p in d) for y, d in yil.items()},
            {y: sum(d.values()) / len(d) for y, d in yil.items()})


def resmi_dogrulama(kok=None, normal=(1991, 2020)):
    """MGM resmî Türkiye alansal yağışı (datasets/iklim/mgm_resmi_yagis.csv) ile CHIRPS'i yıl yıl karşılaştırır.
    Resmî ölçüm ile model/uydu türevi ayrı alanlarda kalır; biri ötekinin yerine yazılmaz. Mutlak mm ve yüzde için MGM esas
    alınır; CHIRPS türevi indeksler iller arası ve ay ay göreli izleme içindir."""
    import csv
    from pathlib import Path
    kok = Path(kok or Path(__file__).resolve().parents[1] / "datasets/iklim")
    ag, duz = turkiye_yagis(kok)
    n = sum(ag[y] for y in range(normal[0], normal[1] + 1)) / (normal[1] - normal[0] + 1)
    mgm = {}
    with open(kok / "mgm_resmi_yagis.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["olcu"] == "yillik_alansal_yagis" and r["alan"] == "Türkiye" and r["donem"].isdigit():
                mgm.setdefault(int(r["donem"]), r)
    out = []
    for y in sorted(set(mgm) | {k for k in ag if k >= min(mgm or [9999])}):
        m = mgm.get(y)
        if y not in ag:
            continue
        out.append({"yil": y, "mgm_mm": float(m["deger"]) if m else None, "mgm_rapor": m["rapor"] if m else None,
                    "mgm_sayfa": int(m["sayfa"]) if m else None, "chirps_mm": round(ag[y], 1),
                    "chirps_agirliksiz_mm": round(duz[y], 1), "chirps_normale_gore_yuzde": round(100 * (ag[y] / n - 1), 1),
                    "fark_yuzde": round(100 * (ag[y] / float(m["deger"]) - 1), 1) if m else None,
                    "resmi_kaynak_turu": "resmi_istasyon_alansal", "model_kaynak_turu": "model_uydu_turevi"})
    return {"satirlar": out, "chirps_normal_mm": round(n, 1), "normal_donemi": f"{normal[0]}-{normal[1]}"}


KALIBRASYON = (1991, 2020)  # WMO standart normal dönemi


def kuraklik_arsivi(cikti, yillar=range(1981, 2026), kok=None, kalibrasyon=KALIBRASYON, yedek=True, onceki=None):
    """81 il × ay × ölçek SPI/SPEI tablosu (gz CSV) ve manifest. Kaynak dosyaların SHA-256'sı manifestte."""
    import csv
    import gzip
    import hashlib
    import json
    from pathlib import Path
    kok = Path(kok or Path(__file__).resolve().parents[1] / "datasets/iklim")
    girdi, ad = il_aylik_girdi(kok)
    yillar = list(yillar)
    cikti = Path(cikti)
    sayac = {"satir": 0, "spi": 0, "spei": 0, "bos": 0, "spi_zayif_uyum": 0, "spei_zayif_uyum": 0}
    alanlar = ["il", "plaka", "yil", "ay", "olcek_ay", "yagis_mm", "et0_mm", "denge_mm", "spi", "spei", "spi_uyum", "spei_uyum",
               "spei_dagilim", "neden", "kaynak_turu"]
    with gzip.open(cikti, "wt", encoding="utf-8", newline="", compresslevel=9) as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        for pl in sorted(girdi):
            for s in il_kuraklik(girdi[pl], yillar, kalibrasyon=kalibrasyon, yedek=yedek):
                w.writerow({"il": ad.get(pl, ""), "plaka": pl, **s, "kaynak_turu": "model_yeniden_analiz_turevi"})
                sayac["satir"] += 1
                sayac["spi"] += s["spi"] is not None
                sayac["spei"] += s["spei"] is not None
                sayac["bos"] += s["spi"] is None or s["spei"] is None
                sayac["spi_zayif_uyum"] += s["spi_uyum"].startswith("zayıf")
                sayac["spei_zayif_uyum"] += s["spei_uyum"].startswith("zayıf")
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    dogrulama = None
    if (kok / "mgm_resmi_yagis.csv").exists():
        d = [r for r in resmi_dogrulama(kok)["satirlar"] if r["fark_yuzde"] is not None]
        dogrulama = {"kaynak": "datasets/iklim/mgm_resmi_yagis.csv (MGM yıllık raporları, sayfa referanslı)", "yil": len(d),
                     "chirps_mgm_fark_yuzde_aralik": [min(r["fark_yuzde"] for r in d), max(r["fark_yuzde"] for r in d)] if d else None,
                     "not": "CHIRPS Türkiye yağışını MGM'den genelde yüksek verir; 2025'te fark küçük, normal yüksek olduğu için "
                            "2025 açığı CHIRPS türevi indekslerde MGM'den büyük görünür. Mutlak mm için MGM kullanılır."}
    kaynaklar = ["chirps_il_aylik.csv.gz", "agera5_et0_1981_2014_il_aylik.csv.gz", "agera5_et0_il_aylik.csv.gz"]
    manifest = {"cikti": cikti.name, "sha256": sha(cikti), "donem": [yillar[0], yillar[-1]], "iller": len(girdi),
                "olcekler_ay": list(OLCEKLER), **sayac,
                "surum": 2,
                "kalibrasyon": (f"her ölçek ve takvim ayı için {kalibrasyon[0]}–{kalibrasyon[1]} (WMO standart normali); bütün yıllar bu "
                                "dağılımla dönüştürülür" if kalibrasyon else "her ölçek ve takvim ayı için dönemin bütün yılları"),
                "dagilim": ("SPI gama (WMO). SPEI genelleştirilmiş lojistik, yansız PWM/L-moment; " +
                            ("lojistik zayıf oturur ya da bir değeri kapsamazsa Pearson III ve GEV denenir, seçilen `spei_dagilim`de"
                             if yedek else "yedek dağılım yok")),
                "degisiklik": ("Sürüm 2 (2026-12-10): (1) L-moment kestiricisi yansız PWM'e çevrildi; çizim konumlu α-PWM konumdan "
                               "bağımsız değildi ve kurak aylarda SPEI dağılımını dar kuruyordu (sürüm 1'de 5.040 zayıf uyum). "
                               "(2) Kalibrasyon 1991–2020. (3) Yedek dağılımlar."),
                "onceki_surum_sha256": onceki, "resmi_dogrulama": dogrulama,
                "yagis": "CHIRPS v2.0 il alanı ortalaması", "et0": "AgERA5 FAO-56 il ortalaması",
                "kaynaklar": {k: sha(kok / k) for k in kaynaklar}, "spi_kaynak": SPI_KAYNAK, "spei_kaynak": SPEI_KAYNAK,
                "not": "Model ve uydu türevi; istasyon ölçümü değildir. Uygunluk ya da kuraklık ilanı değildir."}
    Path(str(cikti).replace(".csv.gz", "_manifest.json")).write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    return manifest


if __name__ == "__main__":
    import sys
    from pathlib import Path
    hedef = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1] / "datasets/iklim/kuraklik_spi_spei_il_aylik.csv.gz")
    import json as _j
    _m = Path(hedef.replace(".csv.gz", "_manifest.json"))
    print(kuraklik_arsivi(hedef, onceki=_j.loads(_m.read_text()).get("sha256") if _m.exists() else None))
