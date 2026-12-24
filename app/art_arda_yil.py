"""Art arda gelen kötü yıl: ikinci kurak ya da sıcak yıl, tek başına gelen kötü yıldan daha mı ağırdır? Yapay zekâ kullanmaz.

"Geçen yılın sonucunu bu yılın seçimine kat" düşüncesi (config/dusunme_yollari.json) ancak geçen yılın etkisi gerçekten sürüyorsa tutar. Her ürün
için TÜİK il verimiyle il iklim kayıtlarına şu sorulur: önceki yıl da kötüyken gelen kötü yıldaki verim, tek kötü yıldakinden düşük mü?

  - İller aynı yıl birlikte kurur; belirsizlik bu yüzden yılların bütün olarak yeniden örneklenmesiyle bulunur, il sayısı kanıtı şişirmez.
  - Bütün ürünler bir ailedir: sınır, sınanan soru sayısına bölünür.
  - Sahte sınama: aynı fark gelecek yılın havasıyla da çıkıyorsa neden geçen yıl değildir.
  - Fark iki ayrı dönemde aynı yönde olmalıdır.

Sonuç ilişkidir, neden-sonuç değildir; yalnız tarla verimini söyler, yem ya da su stoğunun tükenmesini ölçmez. Hükümler öğrenme defterine girer.
"""
from __future__ import annotations

import hashlib
import random
import statistics

from app import hipotez_kesfi as hk, kesif_motoru as km

V2_KATMAN = "Uzman araştırma motorları"
AYLAR = list(range(10, 22))  # önceki yılın ekiminden hasat yılının eylülüne
OLCULER = {"yağış": (-1, "kurak"), "sıcaklık": (1, "sıcak")}  # kötü yılın yönü ve adı
ESIK, EN_AZ_YIL, EN_AZ_IL, EN_AZ_KUME, KARISTIRMA = 0.5, 16, 5, 5, 4000  # ESIK: standart sapma; EN_AZ_KUME: her iki grupta en az bu kadar ayrı yıl
SAHTE_PAY = 0.5  # sahte fark asıl farkın bu payını geçerse sonuç sayılmaz


def _z(v: dict) -> dict:
    m, s = statistics.mean(v.values()), statistics.pstdev(v.values())
    return {y: (x - m) / s if s else 0.0 for y, x in v.items()}


def _satirlar(seri, hava, urun, yon) -> list[tuple]:
    """(yıl, önceki yıl kötü mü, sonraki yıl kötü mü, verimin eğilimden sapması): yalnız kötü yıllar."""
    out, iller = [], 0
    kotu = lambda d, y: None if y not in d else yon * d[y] > ESIK
    for (u, il), s in seri.items():
        d = hava.get(il)
        ys = sorted(y for y in s if d and y in d)
        if u != urun or len(ys) < EN_AZ_YIL:
            continue
        iller += 1
        sapma = _z(dict(zip(ys, km._sapma(ys, [s[y] for y in ys]))))
        out += [(y, kotu(d, y - 1), kotu(d, y + 1), sapma[y]) for y in ys if kotu(d, y)]
    return out if iller >= EN_AZ_IL else []


def fark(satirlar: list[tuple], sutun: int) -> float | None:
    """İkinci kötü yılın ortalama sapması eksi tek kötü yılınki; bir grupta yeterli ayrı yıl yoksa None."""
    g = {k: [(r[0], r[3]) for r in satirlar if r[sutun] is k] for k in (True, False)}
    if min(len({y for y, _ in v}) for v in g.values()) < EN_AZ_KUME:
        return None
    return statistics.mean(x for _, x in g[True]) - statistics.mean(x for _, x in g[False])


def aralik(satirlar: list[tuple], sutun: int, pay: float, tohum: str, n: int = KARISTIRMA) -> tuple[float, float]:
    """Yıllar bütün olarak yeniden örneklenir; farkın iki uçta pay/2 bırakan aralığı."""
    yil: dict[int, list[float]] = {}
    for r in satirlar:
        if r[sutun] is not None:
            t = yil.setdefault(r[0], [0.0, 0, 0.0, 0])
            i = 0 if r[sutun] else 2
            t[i] += r[3]
            t[i + 1] += 1
    rnd, kume, out = random.Random(tohum), list(yil.values()), []
    while len(out) < n:
        a, an, b, bn = map(sum, zip(*rnd.choices(kume, k=len(kume))))
        if an and bn:
            out.append(a / an - b / bn)
    out.sort()
    k = min(int(n * pay / 2), n // 2 - 1)
    return out[k], out[n - 1 - k]


def sina(seri: dict, iklim: dict, karistirma: int = KARISTIRMA) -> list[dict]:
    """Bütün ürünlerin sorusu ve hükmü; ogrenme_defteri.kesif_kayitlari biçiminde. Aynı veri aynı sonucu verir."""
    yillar = sorted({y for s in seri.values() for y in s})
    sorular = []
    for olcu, (yon, ad) in OLCULER.items():
        hava = {}
        for il in sorted({il for _, il in seri}):
            v = {y: x for y in yillar if (x := hk.deger(iklim, olcu, il, y, -1, AYLAR)) is not None}
            if len(v) >= EN_AZ_YIL:
                hava[il] = _z(v)
        for urun in sorted({u for u, _ in seri}):
            r = _satirlar(seri, hava, urun, yon)
            if (f := fark(r, 1)) is not None:
                sorular.append((urun, olcu, ad, r, f))
    out = []
    for urun, olcu, ad, r, f in sorular:
        kimlik = "artarda-" + hashlib.sha256(f"{urun}|{olcu}".encode()).hexdigest()[:12]
        alt, ust = aralik(r, 1, hk.P_ESIK / len(sorular), kimlik, karistirma)
        ys = sorted({x[0] for x in r})
        yari = [[x for x in r if (x[0] < ys[len(ys) // 2]) is ilk and x[1] is not None] for ilk in (True, False)]
        donem = [statistics.mean(a) - statistics.mean(b) if (a := [x[3] for x in y if x[1]]) and (b := [x[3] for x in y if not x[1]]) else None for y in yari]
        sahte = fark(r, 2)
        if alt <= 0 <= ust:
            durum, neden = hk.YETERSIZ, f"ikinci {ad} yıl tek {ad} yıldan ayırt edilemedi"
        elif sahte is None or abs(sahte) > SAHTE_PAY * abs(f):
            durum, neden = hk.YETERSIZ, "gelecek yılın havasıyla yapılan sahte sınamada da benzer fark çıktı; neden geçen yıl olmayabilir"
        elif None in donem or donem[0] * f <= 0 or donem[1] * f <= 0:
            durum, neden = hk.YETERSIZ, "fark iki ayrı dönemde aynı yönde tekrarlanmadı"
        elif f < 0:
            durum, neden = hk.DOGRU, "fark sahte sınamada görülmedi ve iki ayrı dönemde aynı yönde çıktı"
        else:
            durum, neden = hk.CURUK, f"ikinci {ad} yılda verim beklenenin tersine daha yüksek çıktı"
        out.append({"kimlik": kimlik, "durum": durum, "sinama": True, "hipotez": f"{urun[:1].upper()}{urun[1:]}: art arda gelen ikinci {ad} yılda verim, tek başına gelen {ad} yıldakinden düşük olur",
                    "sonuc": {"neden": neden, "yillar": [ys[0], ys[-1]], "fark": round(f, 2), "aralik": [round(alt, 2), round(ust, 2)], "sahte_fark": None if sahte is None else round(sahte, 2), "yil": len(ys)}})
    return out
