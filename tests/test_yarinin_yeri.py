"""Yarının yeri: ikizler yalnız geçmişe bakar; geçmişle sınav gerçek kaymayı bulur, rastgele değişimi ve tek yönlü sahteyi tutmuş saymaz."""
import json
import random

from app import hipotez_kesfi as hk, ogrenme_defteri as od, yarinin_yeri as yy

ILLER = sorted(x["ad"] for x in json.loads(yy.ILLER.read_text(encoding="utf-8"))["iller"])
YILLAR = range(1981, 2026)


def _iklim():
    """Her ilin ayrı sıcaklığı ve ayrı ısınma hızı vardır; konumla ilgisi yoktur."""
    r = random.Random(5)
    taban, hiz = {il: r.uniform(0, 20) for il in ILLER}, {il: r.uniform(0, 0.2) for il in ILLER}
    t = lambda il, y: taban[il] + hiz[il] * (y - 1981)
    iklim = {(o, il, y, a): x for il in ILLER for y in YILLAR for a in range(1, 13)
             for o, x in (("yağış", 50.0), ("sıcaklık", t(il, y)), ("en düşük sıcaklık", t(il, y) - 10), ("en yüksek sıcaklık", t(il, y) + 10), ("don günü", 0.0))}
    return iklim, t


def _alan(pay):
    out = {}
    for il in ILLER:
        for y in range(2004, 2026):
            p = pay(il, y)
            out.setdefault(("deneme", il), {})[y] = 1000 * p
            out.setdefault(("öteki", il), {})[y] = 1000 * (1 - p)
    return out


def test_ikizler_sonraki_yillari_gormez_ve_ilin_kendisi_degildir():
    iklim, _ = _iklim()
    v = yy.vektorler(iklim)
    a = yy.ikizler(v, 2010)
    assert a == yy.ikizler({k: x for k, x in v.items() if k[1] <= 2010}, 2010) and all(il not in x and len(x) == yy.KOMSU for il, x in a.items())
    assert a != yy.ikizler(v, 2010, 0), "gidiş, bugünkü benzerlerden başka yeri gösterir"
    assert yy.ikizler(v, 1990) == {}, "kısa kayıttan gidiş çıkarılmaz"


def test_iklimi_izleyen_urun_bulunur_deftere_girer(tmp_path):
    iklim, t = _iklim()
    r = random.Random(1)
    urun = {h["hipotez"].split(":")[0]: h for h in yy.sina(_alan(lambda il, y: min(max((t(il, y) / 32) ** 2 + r.gauss(0, 0.002), 0.001), 0.95)), iklim, 800)}
    assert urun["deneme"]["durum"] == hk.DOGRU and min(urun["deneme"]["sonuc"]["bag"]) > 0.2
    k = od.kesif_kayitlari([urun["deneme"]])
    assert k[0]["hukum"] == od.TUTTU and [od.ekle(tmp_path / "d.sqlite3", k)["yeni"] for _ in range(2)] == [1, 0]


def test_rastgele_degisim_tutmus_sayilmaz():
    iklim, _ = _iklim()
    r = random.Random(2)
    ilk, hiz = {il: r.uniform(0.1, 0.5) for il in ILLER}, {il: r.uniform(-0.01, 0.01) for il in ILLER}
    o = yy.sina(_alan(lambda il, y: min(max(ilk[il] + hiz[il] * (y - 2004), 0.01), 0.9)), iklim, 800)
    assert o and all(h["durum"] == hk.YETERSIZ for h in o)


def test_kisa_ya_da_bos_kayit_soru_olmaz():
    iklim, _ = _iklim()
    assert yy.sina({}, iklim) == [] and yy.sina(_alan(lambda il, y: 0.2), {}) == []
    assert yy.sina({k: {y: x for y, x in v.items() if y > 2015} for k, v in _alan(lambda il, y: 0.2).items()}, iklim) == []
