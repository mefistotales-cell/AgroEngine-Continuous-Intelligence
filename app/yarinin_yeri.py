"""Yarının yeri: bir ilin iklimi nereye gidiyor, o iklimi bugün hangi iller yaşıyor ve bu benzerlik geçmişte ürünü gerçekten önceden gösterdi mi? Yapay zekâ kullanmaz.

Editör yönü (24 Aralık 2026): "Bir bölgenin tarımının nereye evrileceğini, bugün o geleceğe benzeyen başka bir bölgede deneyerek tahmin etmek … Mantık bu olmalı her
konuda." İklim benzeri yer düşüncesi yeni değildir (CCAFS, 2011: "Finding tomorrow's agriculture today"); burada eklenen, tahminin geçmişle sınanıp hangi üründe tuttuğunun
hafızaya yazılmasıdır.

  1 ikizler : ilin mevsimlik yağışı, sıcaklığı, uç sıcaklıkları ve don günü kendi gidişiyle ileri taşınır; bugün o iklime en yakın beş il bulunur.
  2 sina    : motor eski bir yıldaymış gibi yalnız o güne kadarki iklimle ikizleri bulur. Ürünün ekili alan payı, o yıldan sonra ikizlerdeki paya doğru mu kaydı?
              İki ayrı dönemde ayrı ayrı bakılır; ilin kendi payı ve bugünkü benzerlerinin payı çıkarılır (yalnız ortalamaya dönüş tahmin sayılmasın).
              Sahte sınama iklimi ters yöne taşır. Komşu iller birlikte değiştiği için sonuç, ülkenin her parçası sırayla çıkarılınca da sürmelidir.

Bütün ürünler birlikte alınınca benzerlik geçmişi önceden göstermedi; bu yüzden ikiz listesi bilgi ya da kanıt değildir, aranacak yeri gösterir.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
import hashlib
from itertools import pairwise
import json
from pathlib import Path
import random
import statistics

from app import hipotez_kesfi as hk
from app.consistency import open_archive_db

V2_KATMAN = "Uzman araştırma motorları"
ILLER = Path(__file__).resolve().parents[1] / "config" / "il_merkezleri.json"
MEVSIM = ((12, 1, 2), (3, 4, 5), (6, 7, 8), (9, 10, 11))
KOMSU, ILERI, PENCERE, EN_AZ_YILLIK = 5, 30, 15, 20   # ikiz sayısı; gidişin taşındığı yıl; "bugünkü" iklimin yılı; gidişin çıkarıldığı en az yıl
DONEM, ORTALAMA, EN_AZ_IL = 9, 3, 20                  # öngörünün süresi; payın ortalandığı yıl; ürünün ekildiği en az il
KARISTIRMA, YETER, PARCA, DONEM_PAYI = 4000, 20, 4, 0.25  # şans payı; bu kadar aşılınca durulur; enlem ve boylam dilimi; zayıf dönemin bağdaki en az payı


def vektorler(iklim: dict) -> dict[tuple[str, int], list[float]]:
    """{(il, yıl): iklim}. Bir ayı bile eksik yıl alınmaz."""
    out = {}
    for il, yil in {(k[1], k[2]) for k in iklim}:
        v = {o: [iklim.get((o, il, yil, a)) for a in range(1, 13)] for o in ("yağış", "sıcaklık", "en düşük sıcaklık", "en yüksek sıcaklık", "don günü")}
        if any(x is None for d in v.values() for x in d):
            continue
        out[il, yil] = ([sum(v["yağış"][a - 1] for a in m) ** 0.5 for m in MEVSIM] + [statistics.mean(v["sıcaklık"][a - 1] for a in m) for m in MEVSIM]
                        + [min(v["en düşük sıcaklık"]), max(v["en yüksek sıcaklık"]), sum(v["don günü"])])
    return out


def ikizler(vektor: dict, yil: int, yon: int = 1) -> dict[str, list[str]]:
    """{il: iklimi, ilin ILERI yıl sonraki gidişine bugün en yakın iller}. Yalnız `yil` ve öncesi görülür. yon: 0 bugünkü benzerler, -1 sahte (ters) gidiş."""
    yillar = defaultdict(list)
    for il, y in vektor:
        if y <= yil:
            yillar[il].append(y)
    simdi, hedef = {}, {}
    for il, ys in yillar.items():
        if len(ys) < EN_AZ_YILLIK:
            continue
        ys.sort()
        orta = statistics.mean(ys)
        kare = sum((y - orta) ** 2 for y in ys)
        simdi[il] = [statistics.mean(x) for x in zip(*(vektor[il, y] for y in ys[-PENCERE:]))]
        egim = [sum((y - orta) * x for y, x in zip(ys, sutun)) / kare for sutun in zip(*(vektor[il, y] for y in ys))]
        hedef[il] = [a + yon * ILERI * e for a, e in zip(simdi[il], egim)]
    olcek = [statistics.pstdev(x) or 1.0 for x in zip(*simdi.values())]
    uzak = lambda a, b: sum(((x - y) / s) ** 2 for x, y, s in zip(a, b, olcek))
    return {il: sorted((o for o in simdi if o != il), key=lambda o: (uzak(hedef[il], simdi[o]), o))[:KOMSU] for il in sorted(simdi)}


def alan_oku(tuik_db) -> dict[tuple[str, str], dict[int, float]]:
    """{(ürün, il): {yıl: ekili ya da dikili alan}}"""
    out = defaultdict(lambda: defaultdict(float))
    with open_archive_db(str(tuik_db), read_only=True) as db:
        for ad, il, yil, deger in db.execute("SELECT product_name, province, year, value FROM regional_statistics WHERE metric IN ('sown_area', 'orchard_area') ORDER BY ALL").fetchall():
            if deger not in (None, ""):
                out[ad, il][int(yil)] += float(deger)
    return out


def _artik(y: list[float], cikan: list[list[float]]) -> list[float]:
    """y'den verilen sütunların doğrusal payı çıkar; birim uzunlukta döner (iki artığın çarpımı bağdır). Geriye değişim kalmazsa boş."""
    orta = lambda v: [x - statistics.fmean(v) for x in v]
    taban, y = [], orta(y)
    for x in map(orta, cikan):
        for b in taban:
            t = sum(p * q for p, q in zip(x, b))
            x = [p - t * q for p, q in zip(x, b)]
        if (u := sum(p * p for p in x) ** 0.5) > 1e-9:
            taban.append([p / u for p in x])
    for b in taban:
        t = sum(p * q for p, q in zip(y, b))
        y = [p - t * q for p, q in zip(y, b)]
    u = sum(p * p for p in y) ** 0.5
    return [p / u for p in y] if u > 1e-9 else []


def _parcalar(iller: list[str]) -> list[set[int]]:
    """Ülkenin enlem ve boylam dilimleri: her biri sırayla çıkarılıp sonuç yeniden bakılır."""
    yer = {x["ad"]: x for x in json.loads(ILLER.read_text(encoding="utf-8"))["iller"]}
    out = []
    for eksen in ("enlem", "boylam"):
        sira = sorted((i for i, il in enumerate(iller) if il in yer), key=lambda i: yer[iller[i]][eksen])
        out += [set(sira[len(sira) * k // PARCA:len(sira) * (k + 1) // PARCA]) for k in range(PARCA)] if sira else []
    return out


def sina(alan: dict, iklim: dict, karistirma: int = KARISTIRMA) -> list[dict]:
    """Her ürün için geçmişe dönük öngörü sınavı; ogrenme_defteri.kesif_kayitlari biçiminde. Aynı veri aynı sonucu verir."""
    v = vektorler(iklim)
    yillar = sorted({y for s in alan.values() for y in s})
    if not v or not yillar:
        return []
    son = yillar[-1]
    duraklar = [y for y in (son - 2 * DONEM, son - DONEM, son) if y - ORTALAMA + 1 >= yillar[0]]
    donemler = list(pairwise(duraklar))
    if len(donemler) < 2:
        return []
    iz = {(a, yon): ikizler(v, a, yon) for a, _ in donemler for yon in (1, 0, -1)}
    iller = sorted(set.intersection(*(set(x) for x in iz.values())))
    toplam = defaultdict(float)
    for (_, il), s in alan.items():
        for y, x in s.items():
            toplam[il, y] += x
    # Karekök: birkaç ilin çok büyük payı ötekileri ezmesin.
    pay = lambda s, il, yil: statistics.mean(s[il].get(y, 0) / (toplam[il, y] or 1) for y in range(yil - ORTALAMA + 1, yil + 1)) ** 0.5
    parca, sorular = _parcalar(iller), []
    for urun in sorted({u for u, _ in alan}):
        s = defaultdict(dict, {il: x for (u, il), x in alan.items() if u == urun})
        if sum(any(x.get(y) for y in range(duraklar[0] - ORTALAMA + 1, duraklar[0] + 1)) for x in s.values()) < EN_AZ_IL:
            continue
        cift = {1: [], -1: []}
        for a, b in donemler:
            once, sonra = ({il: pay(s, il, y) for il in {*iller, *(o for z in iz.values() for x in z.values() for o in x)}} for y in (a, b))
            ikiz = {yon: [statistics.mean(once[o] for o in iz[a, yon][il]) for il in iller] for yon in (1, 0, -1)}
            cikan = [[once[il] for il in iller], ikiz[0]]
            degisen = _artik([sonra[il] - once[il] for il in iller], cikan)
            for yon in cift:
                cift[yon].append((_artik([p - q for p, q in zip(ikiz[yon], ikiz[0])], cikan), degisen))
        if all(x and d for k in cift.values() for x, d in k):
            sorular.append((urun, cift))
    out = []
    for urun, cift in sorular:
        bag = {yon: [sum(p * q for p, q in zip(x, d)) for x, d in k] for yon, k in cift.items()}
        kimlik = "yarin-" + hashlib.sha256(urun.encode()).hexdigest()[:12]
        rnd, asan, n = random.Random(kimlik), 0, 0
        while n < karistirma and asan < YETER:
            sira = rnd.sample(range(len(iller)), len(iller))
            asan += sum(sum(x[i] * q for i, q in zip(sira, d)) for x, d in cift[1]) >= sum(bag[1])
            n += 1
        p = (asan + 1) / (n + 1)
        parcasiz = min((sum(p * q for i, (p, q) in enumerate(zip(x, d)) if i not in cik) for x, d in cift[1] for cik in parca), default=0)
        if min(bag[1]) <= 0:
            durum, neden = hk.YETERSIZ, "iki ayrı dönemin ikisinde birden ikiz illere doğru kayma görülmedi"
        elif p >= hk.P_ESIK / len(sorular):
            durum, neden = hk.YETERSIZ, "kayma şanstan ayırt edilemedi"
        elif min(bag[1]) < DONEM_PAYI * sum(bag[1]):
            durum, neden = hk.YETERSIZ, "kayma neredeyse yalnız bir dönemden geliyor"
        elif min(bag[-1]) > 0 and sum(bag[-1]) > 0.5 * sum(bag[1]):
            durum, neden = hk.YETERSIZ, "iklimi ters yöne taşıyan sahte sınama da aynı kaymayı gösterdi"
        elif parcasiz <= 0:
            durum, neden = hk.YETERSIZ, "kayma ülkenin tek bir parçasından geliyor; o parça çıkınca kalmıyor"
        else:
            durum, neden = hk.DOGRU, "iki ayrı dönemde, ülkenin her parçası sırayla çıkarılınca da sürdü; ters yöndeki sahte sınamada görülmedi"
        out.append({"kimlik": kimlik, "durum": durum, "sinama": True, "sonuc": {"neden": neden, "yillar": [duraklar[0], son], "bag": [round(x, 2) for x in bag[1]], "sahte_bag": [round(x, 2) for x in bag[-1]], "p": round(p, 4)},
                    "hipotez": f"{urun}: ekili alan payı, ilin gelecekteki iklimini bugün yaşayan illerdeki paya doğru kayar"})
    return out


@lru_cache(maxsize=1)
def bugunku_ikizler() -> dict[str, list[str]]:
    """Depodaki iklim kayıtlarının son yılıyla; döngüde bir kez okunur."""
    v = vektorler(hk.iklim_oku()[0])
    return ikizler(v, max(y for _, y in v)) if v else {}
