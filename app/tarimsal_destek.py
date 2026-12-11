"""Bitkisel üretim destek tutarları (TL/da), birincil kaynaktan: 8859 sayılı Karar ve değişiklikleri (Resmî Gazete).

Tutar = destek katsayısı × o yılın destek katsayı değeri. Değerler `config/tarimsal_destekler.json`'dan okunur; bir yılın
birden çok değeri varsa yerine geçmemiş (son) olan kullanılır. Ürün tabloda yoksa temel destekte "Diğer ürünler"
satırına düşer (kararın kendi kuralı), diğer desteklerde tutar yoktur. Bu bir gelir kalemidir; maliyet motoruna
bağlanmaz. Havza, kayıt ve sertifika koşulları burada denetlenmez.

TEPGE raporlarındaki tutarlar ikincil aktarımdır (`config/tepge_raporlari.json`); `capraz_kontrol` her birini
birincil kaynakla karşılaştırır.

    python -m app.tarimsal_destek            ->  çapraz kontrol özeti (JSON)
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTEK = ROOT / "config" / "tarimsal_destekler.json"
TEPGE = ROOT / "config" / "tepge_raporlari.json"
DIGER = "Diğer ürünler"


def yukle(yol=DESTEK):
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def katsayi_degeri(yil, veri=None):
    """(TL/da, kaynak) ya da None. Yerine geçilmiş değer kullanılmaz."""
    veri = veri or yukle()
    adaylar = [k for k in veri["katsayi_degeri"] if k["yil"] == yil and not k.get("yerine_gecen")]
    if not adaylar:
        return None
    k = adaylar[-1]
    return Decimal(str(k["tl_da"])), k["kaynak"]


def katsayi(urun, yil, destek, veri=None):
    """(katsayı, kategori, kaynak, tablo) ya da None."""
    veri = veri or yukle()
    for t in veri["tablolar"]:
        if t["destek"] != destek or yil not in t["yillar"]:
            continue
        for s in t["satirlar"]:
            if urun in s["urunler"]:
                return Decimal(str(s["katsayi"])), s["kategori"], t["kaynak"], t["tablo"]
        if destek == "temel":
            for s in t["satirlar"]:
                if DIGER in s["urunler"]:
                    return Decimal(str(s["katsayi"])), s["kategori"] + " (diğer ürünler)", t["kaynak"], t["tablo"]
    return None


def tutar(urun, yil, destek="temel", veri=None):
    veri = veri or yukle()
    kd, k = katsayi_degeri(yil, veri), katsayi(urun, yil, destek, veri)
    if not kd or not k:
        return {"urun": urun, "yil": yil, "destek": destek, "tl_da": None,
                "neden": "katsayı değeri yok" if not kd else "bu destekte ürün yok"}
    return {"urun": urun, "yil": yil, "destek": destek, "tl_da": float(k[0] * kd[0]), "katsayi": float(k[0]),
            "katsayi_degeri": float(kd[0]), "kategori": k[1], "kaynaklar": sorted({kd[1], k[2]}), "tablo": k[3]}


def capraz_kontrol(tepge_yol=TEPGE, veri=None):
    """TEPGE aktarımlarının birincil kaynakla karşılaştırması. Durum: uyumlu / eski değer / farklı / hesaplanamadı."""
    veri = veri or yukle()
    with open(tepge_yol, encoding="utf-8") as f:
        aktarim = json.load(f)["destek_aktarimlari"]
    eski = {k["yil"]: Decimal(str(k["tl_da"])) for k in veri["katsayi_degeri"] if k.get("yerine_gecen")}
    out = []
    for a in aktarim:
        t = tutar(a["urun"], a["yil"], a["destek"], veri)
        r = {**a, "birincil_tl_da": t["tl_da"]}
        if t["tl_da"] is None:
            r["durum"] = "hesaplanamadı: " + t["neden"]
        elif abs(t["tl_da"] - a["tl_da"]) < 0.005:
            r["durum"] = "uyumlu"
        elif a["yil"] in eski and abs(float(Decimal(str(t["katsayi"])) * eski[a["yil"]]) - a["tl_da"]) < 0.005:
            r["durum"] = f"eski değer ({eski[a['yil']]} TL/da katsayı değeriyle; yerine geçen karar sonrası güncel değil)"
        else:
            r["durum"] = "farklı"
        out.append(r)
    return out


def main(argv=None):
    rows = capraz_kontrol()
    say = {}
    for r in rows:
        k = r["durum"].split(" (")[0].split(":")[0]
        say[k] = say.get(k, 0) + 1
    print(json.dumps({"aktarim": len(rows), "durum": say,
                      "farkli": [r for r in rows if r["durum"] == "farklı"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
