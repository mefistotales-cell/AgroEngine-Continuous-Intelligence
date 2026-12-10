"""Yem besin değerleri (kaynaklı) ve besin başına maliyet örnek hesabı.

Besin değerleri `datasets/hayvancilik/yem_besin_degerleri.csv`: her satır yem × parametre, kaynağın tablosundan
birebir; DOI, sayfa/tablo, temel (yas / km / belirtilmemis), ölçüm ya da hesap ve lisans yazılı. Temeli
`belirtilmemis` satırlarla protein ve enerji maliyeti hesaplanmaz. Enerji sistemleri (NRC 2001 Mcal, TSE 1991 kcal)
birbirine çevrilmez; yalnız kcal → MJ tanım çarpanı (4,184 kJ) kullanılır.

Maliyet: USK 2026-09 yem fiyatı (`kayitlar.jsonl`) ile `besin_maliyeti`. Fiyat Türkiye ortalaması, besin değeri tek
işletme ya da tek deneme; sonuç örnek hesaptır, Türkiye temsili değildir. Reçete ya da rasyon önerisi yok.

    python -m app.yem_besin uret   ->  datasets/hayvancilik/yem_besin_basina_maliyet.csv
"""
import csv
import io
import json
import sys
from decimal import Decimal
from pathlib import Path

from app.hayvancilik_hesap import besin_maliyeti

ROOT = Path(__file__).resolve().parents[1]
HV = ROOT / "datasets" / "hayvancilik"
BESIN = HV / "yem_besin_degerleri.csv"
MALIYET = HV / "yem_besin_basina_maliyet.csv"
KAYITLAR = HV / "kayitlar.jsonl"
KCAL_MJ = Decimal("0.004184")  # termokimyasal kalori: 1 kcal = 4,184 kJ
S1, S2 = "10.34108/eujhs.460877", "10.30910/turkjans.1583364"
TEMELLER = {"yas", "km", "om", "belirtilmemis"}  # om: organik madde başına (Çelik ve ark. 2003 ME)
U4 = "https://dergipark.org.tr/tr/download/article-file/18266"  # Çelik, Ertürk, Ersoy 2003 (DOI yok)
U5 = "https://dergipark.org.tr/tr/download/article-file/874081"  # Özkan ve ark. 2020 (DOI yok)
ALANLAR = ("senaryo", "fiyat_kalemi", "fiyat_tl_kg_yas", "fiyat_donemi", "fiyat_kaynagi", "fiyat_kayit_id", "km_yuzde",
           "hp_yuzde_km", "me_kcal_kg_km", "tl_kg_km", "tl_mj_me", "tl_kg_hp", "neden_bos", "besin_kayit_idleri", "uyari")


def besin_degerleri():
    with open(BESIN, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def usk_fiyatlari(donem="2026-09"):
    out = {}
    with open(KAYITLAR, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("koken_id") == "usk" and r.get("gosterge") in ("yem_fiyati", "sut_yemi_fiyati") and r["donem"] == donem:
                out[r["kalem"]] = r
    return out


def _bul(rows, doi, yem, parametre):
    return next(r for r in rows if r["doi"] == doi and r["yem_adi"].startswith(yem) and r["parametre"] == parametre)


def senaryolar():
    rows, fiyat = besin_degerleri(), usk_fiyatlari()
    out = []

    def ekle(kalem, ad, km=None, hp_km=None, me_kcal_km=None, kaynak=(), uyari=""):
        f = fiyat.get(kalem)
        km_o = Decimal(km) / 100 if km else None
        prot = Decimal(hp_km) / 100 * km_o if (hp_km and km_o) else None
        en = Decimal(me_kcal_km) * KCAL_MJ if me_kcal_km else None
        k = besin_maliyeti(f["deger"] if f else None, km_orani=km_o, enerji_mj_kg=en,
                           enerji_temeli="km" if en else None, protein_orani=prot)["kalemler"]
        out.append({
            "senaryo": ad, "fiyat_kalemi": kalem, "fiyat_tl_kg_yas": f["deger"] if f else "",
            "fiyat_donemi": f["donem"] if f else "", "fiyat_kaynagi": f["kaynak_url"] if f else "",
            "fiyat_kayit_id": f["kayit_id"] if f else "", "km_yuzde": km or "", "hp_yuzde_km": hp_km or "",
            "me_kcal_kg_km": me_kcal_km or "",
            "tl_kg_km": k.get("km", {}).get("deger") or k.get("km", {}).get("durum") or k.get("fiyat", {}).get("durum"),
            "tl_mj_me": k.get("enerji", {}).get("deger") or k.get("enerji", {}).get("durum", ""),
            "tl_kg_hp": k.get("protein", {}).get("deger") or k.get("protein", {}).get("durum", ""),
            "neden_bos": "; ".join(f"{a}: {b['neden']}" for a, b in k.items() if b.get("neden")),
            "besin_kayit_idleri": " ".join(r["kayit_id"] for r in kaynak), "uyari": uyari})

    uy1 = ("Fiyat Türkiye ortalaması 2026-09; besin değeri tek işletme, Kayseri 2014-15. Zaman ve yer farklı; "
           "temsil iddiası yok.")
    ms = _bul(rows, S1, "Mısır silajı", "KM")
    ekle("Mısır Silajı", "Mısır silajı, KM ortalaması", ms["ortalama"], kaynak=[ms],
         uyari=uy1 + " Protein/enerji: kaynak temel yazmadığı için hesaplanmadı.")
    ekle("Mısır Silajı", "Mısır silajı, KM en düşük örnek", ms["min"], kaynak=[ms], uyari=uy1)
    ekle("Mısır Silajı", "Mısır silajı, KM en yüksek örnek", ms["maks"], kaynak=[ms], uyari=uy1)
    yk = _bul(rows, S1, "Yonca (kuru ot)", "KM")
    ekle("Yonca Kuru Otu", "Yonca kuru otu, kaynak 1 KM", yk["ortalama"], kaynak=[yk], uyari=uy1)
    y2 = [_bul(rows, S2, "Yonca", p) for p in ("KM", "HP", "ME")]
    ekle("Yonca Kuru Otu", "Yonca kuru otu, kaynak 2 (KM, HP %KM, ME TSE 1991)", y2[0]["ortalama"], y2[1]["ortalama"],
         y2[2]["ortalama"], kaynak=y2,
         uyari="Fiyat Türkiye ortalaması 2026-09; besin değeri tek örnek, Bursa 2023 kuzu denemesi. ME hesaplanmış "
               "(TSE 1991), ölçüm değil; kcal→MJ 4,184 ile. Protein TL'si kg yaş yemdeki HP'ye göre (HP%KM × KM).")
    for bolge in ("Marmara", "Trakya"):
        km = next(r for r in rows if r["url"] == U4 and r["yem_adi"].startswith("Süt sığırı yemi") and r["parametre"] == "KM"
                  and r["yer"].startswith(bolge))
        ekle("Süt Yemi", f"Süt yemi, Çelik ve ark. 2003, {bolge} fabrikaları KM", km["ortalama"], kaynak=[km],
             uyari="Fiyat Türkiye ortalaması 2026-09; besin değeri 2003 yayını, Marmara'daki 5 fabrika. 20 yılı aşkın fark var; "
                   "temsil iddiası yok. HP temeli yazılı değil, ME kg organik madde başına: protein ve enerji maliyeti hesaplanmadı.")
    sm = next(r for r in rows if r["url"] == U5 and r["yem_adi"] == "Buğday samanı" and r["parametre"] == "KM")
    ekle("Saman", "Buğday samanı, Özkan ve ark. 2020 KM", sm["ortalama"], kaynak=[sm],
         uyari="USK 'Saman' kalemi türünü yazmıyor; kaynak buğday samanı. Tek laboratuvar ölçümü, Kahramanmaraş 2020. "
               "Protein temeli yazılı değil, hesaplanmadı.")
    return out


def yaz(rows, yol=MALIYET):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ALANLAR, lineterminator="\r\n")
    w.writeheader()
    w.writerows(rows)
    Path(yol).write_bytes(buf.getvalue().encode("utf-8"))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["uret"]:
        s = senaryolar()
        yaz(s)
        print(json.dumps({"senaryo": len(s)}, ensure_ascii=False))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
