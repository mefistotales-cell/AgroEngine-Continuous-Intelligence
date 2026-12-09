"""AgERA5 v2 FAO-56 referans evapotranspirasyon (ET₀): 81 il, 2015–2025, aylık ve yıllık toplamlar.

Girdi: `scripts/agera5_et0.py` iş akışının (PR #230, çalışma 48306875070) ürettiği günlük il tablosu
(`AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz`; 81 il × 4.018 gün). Günlük tablo ve ham NetCDF ızgaraları depoya girmez;
SHA-256'ları manifesttedir. Bu modül ağ kullanmaz.

İki yöntem yan yana (editör kararı 9 Aralık 2026):
- tek_hucre: il merkezi noktasına en yakın 0,1° hücre (iklim katmanıyla aynı nokta).
- il_ortalamasi: il sınırı (geoBoundaries, basitleştirilmiş) ile kesişen hücrelerin eşit alanlı (EPSG:6933) alan ağırlıklı
  ortalaması.
ET₀ model türevidir (ölçüm değil), referans çim yüzeyi içindir; gerçek buharlaşma ya da bitki su ihtiyacı değildir
(bitki katsayısı Kc ile çarpılmadan ürün su ihtiyacı sayılmaz).
Aylık ve yıllık toplam yalnız ayın / yılın bütün günleri varsa hesaplanır; eksik gün doldurulmaz.
"""
import calendar
import csv
import gzip
import hashlib
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AYLIK = ROOT / "datasets/iklim/agera5_et0_il_aylik.csv.gz"
YILLIK = ROOT / "datasets/iklim/agera5_et0_il_yillik.csv.gz"
MANIFEST = ROOT / "datasets/iklim/agera5_et0_manifest.json"
KAYNAK_ID = "copernicus-agera5"
KAYNAK_TURU = "model_yeniden_analiz_turevi"
YONTEM = {"et0_nokta_mm_gun": "tek_hucre", "et0_il_alan_agirlikli_mm_gun": "il_ortalamasi"}
ALANLAR = ("il", "plaka", "yil", "ay", "gosterge", "yontem", "deger", "birim", "gun", "kaynak_id", "kaynak_turu")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _yaz(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = csv.DictWriter(f, fieldnames=ALANLAR, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        f.flush()
        f.detach()


def ozet(gunluk):
    """Günlük il tablosu → (aylık satırlar, yıllık satırlar, denetim). Toplamlar 2 ondalık (mm)."""
    ay_t, ay_n, yil_t, yil_n, plaka, pay_min = (defaultdict(float), defaultdict(int), defaultdict(float),
                                                 defaultdict(int), {}, 1.0)
    satir, gunler = 0, set()
    with gzip.open(gunluk, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            satir += 1
            gunler.add(r["tarih"])
            plaka[r["il"]] = int(r["il_plaka"])
            pay_min = min(pay_min, float(r["il_gecerli_grid_alan_payi"] or 0))
            y, a = int(r["tarih"][:4]), int(r["tarih"][5:7])
            for sutun, yontem in YONTEM.items():
                if r[sutun] == "":
                    continue
                v = float(r[sutun])
                ay_t[(r["il"], y, a, yontem)] += v
                ay_n[(r["il"], y, a, yontem)] += 1
                yil_t[(r["il"], y, yontem)] += v
                yil_n[(r["il"], y, yontem)] += 1
    ortak = {"birim": "mm", "kaynak_id": KAYNAK_ID, "kaynak_turu": KAYNAK_TURU}
    aylik = [{"il": il, "plaka": plaka[il], "yil": y, "ay": a, "gosterge": "et0_toplam_mm", "yontem": yon,
              "deger": round(t, 2), "gun": ay_n[(il, y, a, yon)], **ortak}
             for (il, y, a, yon), t in sorted(ay_t.items(), key=lambda k: (plaka[k[0][0]], k[0][1:]))
             if ay_n[(il, y, a, yon)] == calendar.monthrange(y, a)[1]]
    yillik = [{"il": il, "plaka": plaka[il], "yil": y, "ay": "", "gosterge": "et0_toplam_mm", "yontem": yon,
               "deger": round(t, 2), "gun": yil_n[(il, y, yon)], **ortak}
              for (il, y, yon), t in sorted(yil_t.items(), key=lambda k: (plaka[k[0][0]], k[0][1:]))
              if yil_n[(il, y, yon)] == (366 if calendar.isleap(y) else 365)]
    denetim = {"gunluk_satir": satir, "gun": len(gunler), "il": len(plaka), "en_dusuk_gecerli_alan_payi": pay_min,
               "aylik_satir": len(aylik), "yillik_satir": len(yillik)}
    return aylik, yillik, denetim


def kayit_sayisi(rows):
    """Kayıt: kaynak × il × dönem × gösterge; tek hücre ve il ortalaması aynı ölçünün iki okumasıdır, tek kayıt sayılır."""
    return len({(r["kaynak_id"], r["il"], r["yil"], r["ay"], r["gosterge"]) for r in rows})


def isle(paket):
    """Paket: zip açılmış dizin (OKU.txt, AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz, Yillik_Tablolar/, Ham_NetCDF/)."""
    paket = Path(paket)
    gunluk = paket / "AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz"
    aylik, yillik, denetim = ozet(gunluk)
    if denetim["gunluk_satir"] != 81 * 4018 or denetim["il"] != 81:
        raise ValueError(f"Beklenen 81 il × 4018 gün değil: {denetim}")
    _yaz(aylik, AYLIK)
    _yaz(yillik, YILLIK)
    ham = sorted([*(paket / "Ham_NetCDF").glob("*.zip"), *(paket / "Yillik_Tablolar").glob("*")])
    MANIFEST.write_text(json.dumps({
        "kaynak": "Copernicus C3S AgERA5 v2.0 (sis-agrometeorological-indicators), reference_evapotranspiration (FAO-56 Penman–Monteith)",
        "doi": "https://doi.org/10.24381/cds.6c68c9bb", "lisans": "CC BY (CDS lisansı)",
        "editor_karari": "lisanslı CDS API kullanımı onaylı (9 Aralık 2026 11.11, AgERA5)",
        "uretim": "GitHub Actions 'Copernicus AgERA5 erişim testi', çalışma 48306875070 (PR #230, Codex); paket editörce indirildi",
        "il_siniri": "geoBoundaries gbOpen TUR ADM1, basitleştirilmiş (SHA-256 config/il_merkezleri.json'daki kaynak_sha256)",
        "denetimler": {
            **denetim,
            "bagimsiz_il_ortalamasi": "2024 için ham ızgaradan, tam çözünürlüklü geoBoundaries sınırında hücre merkezi yöntemiyle "
                                      "yeniden hesaplandı: Mersin 1251 / 1250, Van 1027 / 1028, Adana 1255 / 1255 mm (bağımsız / iş akışı).",
            "tarsus_open_meteo": "Tarsus hücresi (36,9 K 34,9 D) 2024 günlük ET₀, Open-Meteo ERA5 serisiyle r 0,986, yanlılık −0,18 mm/gün.",
        },
        "gunluk_dosya": gunluk.name, "gunluk_sha256": sha256_file(gunluk),
        "ham_dosyalar": [{"dosya": f"{p.parent.name}/{p.name}", "bayt": p.stat().st_size, "sha256": sha256_file(p)} for p in ham],
        "aylik_sha256": sha256_file(AYLIK), "yillik_sha256": sha256_file(YILLIK),
        "kayit": {"aylik": kayit_sayisi(aylik), "yillik": kayit_sayisi(yillik)},
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {**denetim, "kayit_aylik": kayit_sayisi(aylik), "kayit_yillik": kayit_sayisi(yillik)}


def main(argv=None):
    """python -m app.iklim_et0 isle <açılmış paket dizini>"""
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["isle"] and len(argv) == 2:
        print(json.dumps(isle(argv[1]), ensure_ascii=False))
        return 0
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
