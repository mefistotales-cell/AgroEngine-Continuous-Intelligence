"""Türkiye don takvimi (Karaoğlu 2014, 81 il istasyonu, 1978–2012) ve ekim tarihiyle karşılaştırma.

Kaynak tablo (Tab. 1) her istasyon için eşik tarihlerinin dönemdeki en erken ve en geç değerini verir: hava minimumu
−4, −2, 0 °C (2 m, siper), çim minimumu 0 °C (10 cm, açık hava; "gizli don") ve günlük ortalama 5 °C. Bunlar 35 yılın
uç tarihleridir; olasılık ya da ortalama değildir. Kaynak tarihleri yazıldığı gibi tutulur (GG/AA); kaynakta
çelişkili basılan değerler `kaynak_notu` sütununda işaretlidir ve hesaba katılmaz.

Ekim karşılaştırması yalnız bilgi verir: kışlık ürünlerde don beklenen durumdur; burada yazlık, dona duyarlı
ürünlerin rehber (TAGEM–DSİ 2017) ekim gününün ilkbahar son don penceresine göre yeri gösterilir.

    python -m app.don_takvimi uret   ->  datasets/iklim/don_rehber_ekim_karsilastirma.csv
"""
import csv
import datetime as dt
import io
import json
import sys
from pathlib import Path

from app.ekim_dikim import _rehber_uyar, il_tablosu

ROOT = Path(__file__).resolve().parents[1]
DOSYA = ROOT / "datasets" / "iklim" / "don_takvimi_karaoglu2014.csv"
KARSILASTIRMA = ROOT / "datasets" / "iklim" / "don_rehber_ekim_karsilastirma.csv"
KAYNAK = ("Karaoğlu, M. (2014). Frost Calendar of Turkey. Italian Journal of Agrometeorology 2/2014: 61–67. "
          "Tab. 1 (1978–2012, 81 il istasyonu, MGM verisi).")
KAYNAK_URL = "https://agrometeorologia.it/wp-content/uploads/2024/06/2014_02_Nota-tecnica-2_FrostCalendarofTurkey.pdf"
DUYARLI_URUNLER = ("mısır (dane)", "pamuk", "domates (yer)", "karpuz")
# Ekim günü, 1978–2012'de ilkbaharda eşiğin görüldüğü son günlere göre: hiçbir yıl sonrasında görülmedi /
# bazı yıllarda sonrasında görüldü / her yıl sonrasında görüldü (ekim günü en erken son tarihten de önce).
DURUMLAR = ("hic_bir_yil_sonrasinda_don_yok", "bazi_yillarda_sonrasinda_don", "her_yil_sonrasinda_don")
KARSILASTIRMA_ALANLARI = ("il", "plaka", "urun", "rehber_ekim_gunu", "bolge_kodu", "son_don_en_erken", "son_don_en_gec",
                          "gizli_don_son_en_gec", "durum", "gizli_don_durumu")


def gun(gg_aa):
    """'GG/AA' ya da 'GG-AA' -> artık olmayan yılın gün sırası; boşsa None."""
    if not gg_aa:
        return None
    g, a = int(gg_aa[:2]), int(gg_aa[3:5])
    return dt.date(2001, a, g).timetuple().tm_yday


def _gecersiz(satir):
    """kaynak_notu'nda işaretli sütunlar."""
    return {p.split(":")[0].strip() for p in satir["kaynak_notu"].split(";") if p.strip()}


def tablo():
    with open(DOSYA, encoding="utf-8") as f:
        return {r["il"]: r for r in csv.DictReader(f)}


def takvim(il):
    """İl için eşik tarihleri; kaynakta çelişkili işaretli alanlar None döner."""
    r = tablo().get(il)
    if r is None:
        return None
    bozuk = _gecersiz(r)
    out = {k: (None if k in bozuk or not v else v) for k, v in r.items() if k.startswith(("ilkbahar", "sonbahar"))}
    son_ilk, ilk_son = gun(out["ilkbahar_hava_0_son"]), gun(out["sonbahar_hava_0_ilk"])
    return {
        "il": il, "kaynak": KAYNAK, "kaynak_url": KAYNAK_URL, "donem": "1978–2012", "tarihler": out,
        "son_ilkbahar_donu": {"en_erken": out["ilkbahar_hava_0_ilk"], "en_gec": out["ilkbahar_hava_0_son"]},
        "ilk_sonbahar_donu": {"en_erken": out["sonbahar_hava_0_ilk"], "en_gec": out["sonbahar_hava_0_son"]},
        "gizli_don_ilkbahar": {"en_erken": out["ilkbahar_cim_0_ilk"], "en_gec": out["ilkbahar_cim_0_son"]},
        "gizli_don_sonbahar": {"en_erken": out["sonbahar_cim_0_ilk"], "en_gec": out["sonbahar_cim_0_son"]},
        "en_guvenli_gun": (ilk_son - son_ilk) if (son_ilk and ilk_son) else None,
        "not": "35 yılın uç tarihleri; olasılık değildir. En güvenli dönem: ilkbaharda 0 °C'nin görüldüğü en geç "
               "tarihten sonbaharda görüldüğü en erken tarihe.",
        "kaynak_notu": r["kaynak_notu"],
    }


def ekim_don_kontrolu(il, ekim_gunu):
    """'GG-AA' ekim gününün ilkbahar son don penceresine göre yeri (hava 0 °C ve çim 0 °C)."""
    t = takvim(il)
    if t is None:
        return {"durum": "kanit_gerekli", "neden": "ilin don takvimi kaydı yok"}
    g = gun(ekim_gunu)

    def yer(pencere):
        ilk, son = gun(pencere["en_erken"]), gun(pencere["en_gec"])
        if son is None:
            return "kanit_gerekli"
        if g > son:
            return DURUMLAR[0]
        if ilk is not None and g < ilk:
            return DURUMLAR[2]
        return DURUMLAR[1]

    return {"il": il, "ekim_gunu": ekim_gunu, "durum": yer(t["son_ilkbahar_donu"]),
            "gizli_don_durumu": yer(t["gizli_don_ilkbahar"]), "son_don_en_gec": t["son_ilkbahar_donu"]["en_gec"],
            "gizli_don_son_en_gec": t["gizli_don_ilkbahar"]["en_gec"], "donem": t["donem"]}


def karsilastirma():
    plaka = il_tablosu()
    out = []
    for il in plaka:
        t = takvim(il)
        for urun in DUYARLI_URUNLER:
            for r in _rehber_uyar(il, urun, "ana"):
                if not r["merkez_bolgesi"]:
                    continue
                k = ekim_don_kontrolu(il, r["rehber_ekim_gunu"])
                out.append({"il": il, "plaka": plaka[il], "urun": r["urun"], "rehber_ekim_gunu": r["rehber_ekim_gunu"],
                            "bolge_kodu": r["bolge_kodu"], "son_don_en_erken": t["son_ilkbahar_donu"]["en_erken"] or "",
                            "son_don_en_gec": k["son_don_en_gec"] or "", "gizli_don_son_en_gec": k["gizli_don_son_en_gec"] or "",
                            "durum": k["durum"], "gizli_don_durumu": k["gizli_don_durumu"]})
    return out


def yaz(rows, yol=KARSILASTIRMA):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=KARSILASTIRMA_ALANLARI, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    Path(yol).write_text(buf.getvalue(), encoding="utf-8")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["uret"]:
        rows = karsilastirma()
        yaz(rows)
        say = {}
        for r in rows:
            say[r["durum"]] = say.get(r["durum"], 0) + 1
        print(json.dumps({"satir": len(rows), **say}, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
