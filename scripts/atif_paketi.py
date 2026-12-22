"""Kaynak gösterilebilir veri seti: Çukurova'da mısır (editör yönü, 22 Aralık 2026: başvuru kurumu olmak).

Bilgi hazinesindeki ölçülmüş kayıtları tek pakette toplar: CSV tablolar, `datapackage.json` (kaynak, lisans, sütun, SHA-256).
Yöntem belgesi elle yazılır (README.md). Yalnız yeniden kullanım koşulu belli kaynaklar girer. Ağa çıkmaz, yayımlamaz; DOI
editör Zenodo'ya yükleyince yazılır.

    python scripts/atif_paketi.py --hazine <data dalının archive/hazine dizini>
    python scripts/atif_paketi.py --denetle
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
PAKET = KOK / "datasets" / "atif" / "misir-cukurova"
SURUM = "0.1.0"
ILLER = {"1": "Adana", "31": "Hatay", "33": "Mersin", "80": "Osmaniye"}
URUNLER = {"01.11.20.00.00": "dane", "01.19.10.20.00": "silaj", "01.19.10.19.00": "hasil"}
OLCULER = {"sown_area": "ekilen_alan_da", "harvested_area": "hasat_alani_da", "crop_production": "uretim_t", "crop_yield": "verim_kg_da"}
SULAMA_AYLARI = range(4, 10)
KAYNAKLAR = [
    {"ad": "TÜİK MEDAS bitkisel üretim istatistikleri", "url": "https://biruni.tuik.gov.tr/medas/",
     "lisans": "TÜİK Yasal Uyarı: kaynak gösterilerek izin gerekmeksizin yeniden kullanım", "tablolar": ["uretim.csv", "capraz_dogrulama.csv"]},
    {"ad": "FAOSTAT QCL", "url": "https://www.fao.org/faostat/en/#data/QCL", "lisans": "CC BY 4.0 (FAO İstatistik Veri Tabanı Kullanım Şartları)",
     "tablolar": ["capraz_dogrulama.csv"]},
    {"ad": "USDA FAS PSD Online", "url": "https://apps.fas.usda.gov/psdonline/", "lisans": "ABD federal kurum verisi; sürüm 1.0 öncesi koşul sayfası yeniden okunacak",
     "tablolar": ["capraz_dogrulama.csv"]},
    {"ad": "Copernicus C3S AgERA5 v2.0 referans buharlaşma", "url": "https://doi.org/10.24381/cds.6c68c9bb", "lisans": "CC BY (CDS lisansı)",
     "tablolar": ["su_dengesi.csv"]},
    {"ad": "CHIRPS v3.0 yağış", "url": "https://www.chc.ucsb.edu/data/chirps3", "lisans": "CC BY 4.0", "tablolar": ["su_dengesi.csv"]},
]


def _sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def _yaz(ad, basliklar, satirlar, hedef):
    with open(hedef / ad, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(basliklar)
        w.writerows(satirlar)
    return {"dosya": ad, "satir": len(satirlar), "sutunlar": list(basliklar), "sha256": _sha(hedef / ad)}


def uretim(hazine):
    """İl × yıl × ürün. TÜİK değerleri değiştirilmez; verim_hesap = üretim / hasat alanı, tutarlılık denetimi içindir."""
    import duckdb
    satir = {}
    for kod, il, yil, olcu, deger in duckdb.sql(
            f"SELECT product_code, province_code, year, metric, value FROM '{hazine}/tuik/regional_statistics.parquet' "
            f"WHERE product_code IN {tuple(URUNLER)} AND province_code IN {tuple(ILLER)} AND metric IN {tuple(OLCULER)}").fetchall():
        d = satir.setdefault((int(il), int(yil), URUNLER[kod]), {})
        if olcu in d and d[olcu] != deger:
            raise ValueError(f"aynı hücrede iki değer: {il} {yil} {kod} {olcu}")
        d[olcu] = deger
    out = []
    for (il, yil, urun), d in sorted(satir.items()):
        u, a, v = (float(d[k]) if d.get(k) not in (None, "") else None for k in ("crop_production", "harvested_area", "crop_yield"))
        hesap = round(u * 1000 / a) if u is not None and a else None
        # TÜİK verimi tam sayıya, üretimi tona yuvarlar; pay buna göre.
        pay = 1 + (500 / a if a else 0)
        tutarli = "" if hesap is None or v is None else "evet" if abs(u * 1000 / a - v) <= pay else "hayır"
        out.append([ILLER[str(il)], il, yil, urun, *(d.get(k, "") for k in OLCULER), "" if hesap is None else hesap, tutarli])
    return out


def su_dengesi():
    """Nisan–eylül aylık yağış ve referans buharlaşma (tarım alanı ağırlıklı). Fark mısırın su ihtiyacı değildir."""
    et0, yagis = {}, {}
    with gzip.open(KOK / "datasets/iklim/agera5_et0_il_aylik.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["plaka"] in ILLER and r["gosterge"] == "et0_toplam_mm" and r["yontem"] == "tarim_agirlikli" and int(r["ay"]) in SULAMA_AYLARI:
                et0[int(r["plaka"]), int(r["yil"]), int(r["ay"])] = float(r["deger"])
    with gzip.open(KOK / "datasets/iklim/chirps_il_aylik.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["plaka"] in ILLER and r["eksik_gun_tarim"] == "0":
                yagis[int(r["plaka"]), int(r["yil"]), int(r["ay"])] = float(r["yagis_mm_tarim"])
    return [[ILLER[str(k[0])], *k, yagis[k], e, round(e - yagis[k], 2)] for k, e in sorted(et0.items()) if k in yagis]


def capraz(hazine):
    import duckdb
    out = []
    for o, y, b, d, deger, p, k, s, t, n, nn in duckdb.sql(
            f"SELECT metric, period, unit, status, value, publishers, origins, spread_pct, tolerance_pct, notes, neden "
            f"FROM '{hazine}/research/cross_verifications.parquet' WHERE subject = 'maize' ORDER BY metric, period").fetchall():
        liste = lambda v: " | ".join(sorted(json.loads(v or "[]")))
        out.append([o, y, b, d, "" if deger is None else deger, liste(p), liste(k), "" if s is None else round(s, 3),
                    "" if t is None else t, liste(n), nn or ""])
    return out


def uret(hazine, hedef=PAKET):
    hedef.mkdir(parents=True, exist_ok=True)
    tablolar = [
        _yaz("uretim.csv", ["il", "plaka", "yil", "urun", *OLCULER.values(), "verim_hesap_kg_da", "verim_tutarli"], uretim(hazine), hedef),
        _yaz("su_dengesi.csv", ["il", "plaka", "yil", "ay", "yagis_mm", "et0_mm", "et0_eksi_yagis_mm"], su_dengesi(), hedef),
        _yaz("capraz_dogrulama.csv", ["olcu", "yil", "birim", "durum", "uyusan_deger", "yayincilar", "kokenler", "sapma_yuzde", "tolerans_yuzde", "aciklama", "neden"],
             capraz(hazine), hedef)]
    paket = {"ad": "Çukurova'da mısır: üretim, su dengesi ve kaynak doğrulama", "surum": SURUM, "durum": "taslak",
             "doi": None, "yazarlar": [], "uzman_onayi": None, "lisans": None, "publish_enabled": False,
             "eksikler": ["yazar adları", "uzman onayı", "paket lisansı (editör kararı)", "DOI"],
             "kaynaklar": KAYNAKLAR, "tablolar": tablolar}
    (hedef / "datapackage.json").write_text(json.dumps(paket, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return paket


def denetle(hedef=PAKET) -> list[str]:
    """Paketin kendi içinde tutarlı olduğunu denetler; sorun listesi (boş = sağlam)."""
    p = json.loads((hedef / "datapackage.json").read_text(encoding="utf-8"))
    out = [f"SHA-256 tutmuyor: {t['dosya']}" for t in p["tablolar"] if _sha(hedef / t["dosya"]) != t["sha256"]]
    kaynakli = {x for k in p["kaynaklar"] for x in k["tablolar"]}
    out += [f"kaynağı yazılmamış tablo: {t['dosya']}" for t in p["tablolar"] if t["dosya"] not in kaynakli]
    if p["durum"] == "yayimlandi" and p["eksikler"]:
        out.append("eksikleri olan paket yayımlanmış sayılamaz")
    return out


def main(argv=None):
    a = argparse.ArgumentParser(description="Atıf verilebilir mısır veri seti (yayın yok)")
    a.add_argument("--hazine")
    a.add_argument("--denetle", action="store_true")
    a = a.parse_args(argv)
    if a.hazine:
        print(json.dumps([{k: t[k] for k in ("dosya", "satir")} for t in uret(a.hazine)["tablolar"]], ensure_ascii=False))
    sorun = denetle()
    print("\n".join(sorun) or "paket sağlam")
    return 1 if sorun else 0


if __name__ == "__main__":
    raise SystemExit(main())
