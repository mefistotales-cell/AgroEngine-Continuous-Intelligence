"""Art arda kötü yıl sınaması: gerçek etkiyi bulur, etki yoksa ya da sahte sınama da aynı şeyi gösteriyorsa sonuç vermez."""
import random

from app import art_arda_yil as aa, hipotez_kesfi as hk, ogrenme_defteri as od

YILLAR = range(1960, 2026)
ILLER = [f"il{i}" for i in range(8)]


def _veri(etki, sonraki=0.0):
    """Hava bütün illerde aynı yıl kurur; etki: ikinci kurak yılın ek kaybı, sonraki: gelecek yıl kuraksa ek kayıp (nedeni geçen yıl olmayan fark)."""
    r = random.Random(3)
    kurak = {y: r.random() < 0.5 for y in range(1958, 2028)}
    iklim = {("yağış", il, y, a): (20 if kurak[y + (a >= 10)] else 60) + r.random() for il in ILLER for y in range(1958, 2027) for a in range(1, 13)}
    seri = {("arpa", il): {y: 1 - kurak[y] * (0.2 + etki * kurak[y - 1] + sonraki * kurak[y + 1]) + r.gauss(0, 0.03) for y in YILLAR} for il in ILLER}
    return seri, iklim


def _sonuc(*a):
    seri, iklim = _veri(*a)
    (h,) = aa.sina(seri, iklim, 1000)
    return h


def test_gercek_etki_bulunur_ve_yinelenebilir():
    h = _sonuc(0.3)
    assert h["durum"] == hk.DOGRU and h["sonuc"]["fark"] < 0 and h == _sonuc(0.3)


def test_etki_yoksa_sonuc_verilmez():
    h = _sonuc(0.0)
    assert h["durum"] == hk.YETERSIZ and "ayırt edilemedi" in h["sonuc"]["neden"]


def test_sahte_sinamada_da_cikan_fark_sonuc_sayilmaz():
    h = _sonuc(0.3, 0.3)
    assert h["durum"] == hk.YETERSIZ and "sahte" in h["sonuc"]["neden"]


def test_beklenenin_tersi_curutur():
    assert _sonuc(-0.15)["durum"] == hk.CURUK


def test_az_il_ya_da_az_yil_soru_olmaz():
    seri, iklim = _veri(0.3)
    assert aa.sina(dict(list(seri.items())[:4]), iklim) == [] and aa.sina({k: dict(list(v.items())[:10]) for k, v in seri.items()}, iklim) == []


def test_hukum_deftere_iki_kez_yazilmaz(tmp_path):
    k = od.kesif_kayitlari([_sonuc(0.3)])
    assert k[0]["hukum"] == od.TUTTU and k[0]["kosul"]["urun"] == ["arpa"]
    assert [od.ekle(tmp_path / "d.sqlite3", k)["yeni"] for _ in range(2)] == [1, 0]
