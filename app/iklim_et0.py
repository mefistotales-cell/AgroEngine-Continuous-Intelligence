"""AgERA5 v2 FAO-56 referans evapotranspirasyon (ET₀): 81 il, 2015–2025, aylık ve yıllık toplamlar.

Girdi: `scripts/agera5_et0.py` iş akışının (PR #230, çalışma 48306875070) ürettiği günlük il tablosu
(`AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz`; 81 il × 4.018 gün). Günlük tablo ve ham NetCDF ızgaraları depoya girmez;
SHA-256'ları manifesttedir. Bu modül ağ kullanmaz.

Üç yöntem yan yana (editör kararı 9 Aralık 2026: tek hücre ve il ortalaması birlikte):
- tek_hucre: il merkezi noktasına en yakın 0,1° hücre (iklim katmanıyla aynı nokta).
- il_ortalamasi: il sınırı (geoBoundaries, basitleştirilmiş) ile kesişen hücrelerin eşit alanlı (EPSG:6933) alan ağırlıklı
  ortalaması.
- tarim_agirlikli: aynı hücrelerin ESA WorldCover 2021 "Cropland" (sınıf 40) alanıyla ağırlıklı ortalaması
  (`datasets/iklim/worldcover_agera5_hucre_agirlik.csv.gz`). Cropland yalnız tek yıllık ekili alandır: bağ, bahçe, zeytin,
  çay, fındık ağaç/çalı; seralar yapılaşmış alan sınıfındadır. Bahçe ve sera illerinde (Rize, Mersin, Antalya) bu ağırlık
  tarım alanını eksik temsil eder. 2021 haritası bütün yıllara uygulanır.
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
import re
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
TARIM_GUNLUK = "et0_il_tarim_agirlikli_gunluk_2015_2025.csv.gz"
TARIM_AGIRLIK = ROOT / "datasets/iklim/worldcover_agera5_hucre_agirlik.csv.gz"
TARIM_ALANI = ROOT / "datasets/iklim/worldcover_il_tarim_alani.csv"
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


def _gunler(gunluk, tarim=None):
    """(il, plaka, tarih, {yontem: değer}) akışı; tarım ağırlıklı günlük tablo verilirse üçüncü yöntem eklenir."""
    with gzip.open(gunluk, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yield r["il"], int(r["il_plaka"]), r["tarih"], {y: r[s] for s, y in YONTEM.items()}, \
                float(r["il_gecerli_grid_alan_payi"] or 0)
    if tarim:
        with gzip.open(tarim, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                yield r["il"], int(r["plaka"]), r["tarih"], {"tarim_agirlikli": r["et0_tarim_agirlikli_mm_gun"]}, None


def ozet(gunluk, tarim=None):
    """Günlük il tablosu (+ isteğe bağlı tarım ağırlıklı tablo) → (aylık, yıllık, denetim). Toplamlar 2 ondalık (mm)."""
    ay_t, ay_n, yil_t, yil_n, plaka, pay_min = (defaultdict(float), defaultdict(int), defaultdict(float),
                                                 defaultdict(int), {}, 1.0)
    satir, gunler, tarim_satir = 0, set(), 0
    for il, pl, tarih, degerler, pay in _gunler(gunluk, tarim):
        if pay is None:
            tarim_satir += 1
            if plaka.get(il, pl) != pl:
                raise ValueError(f"Plaka uyuşmuyor: {il} {pl}")
        else:
            satir += 1
            gunler.add(tarih)
            pay_min = min(pay_min, pay)
        plaka[il] = pl
        y, a = int(tarih[:4]), int(tarih[5:7])
        for yontem, deger in degerler.items():
            if deger == "":
                continue
            v = float(deger)
            ay_t[(il, y, a, yontem)] += v
            ay_n[(il, y, a, yontem)] += 1
            yil_t[(il, y, yontem)] += v
            yil_n[(il, y, yontem)] += 1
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
    if tarim:
        denetim["tarim_gunluk_satir"] = tarim_satir
    return aylik, yillik, denetim


def kayit_sayisi(rows):
    """Kayıt: kaynak × il × dönem × gösterge; tek hücre ve il ortalaması aynı ölçünün iki okumasıdır, tek kayıt sayılır."""
    return len({(r["kaynak_id"], r["il"], r["yil"], r["ay"], r["gosterge"]) for r in rows})


def tarim_agirlik_denetle(agirlik=TARIM_AGIRLIK, alan=TARIM_ALANI):
    """Hücre ağırlıklarının il toplamı il tablosuyla tutmalı (0,1 km² içinde); 81 il."""
    t = defaultdict(lambda: [0.0, 0.0])
    with gzip.open(agirlik, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t[int(r["plaka"])][0] += float(r["il_hucre_alani_km2"])
            t[int(r["plaka"])][1] += float(r["tarim_alani_km2"])
    with open(alan, encoding="utf-8") as f:
        il = list(csv.DictReader(f))
    fark = max(max(abs(t[int(r["plaka"])][0] - float(r["il_alani_km2"])),
                   abs(t[int(r["plaka"])][1] - float(r["tarim_alani_km2"]))) for r in il)
    if len(il) != 81 or len(t) != 81 or fark > 0.1:
        raise ValueError(f"WorldCover ağırlıkları tutmuyor: il {len(il)}, hücre ili {len(t)}, fark {fark:.3f} km²")
    return {"il": len(il), "azami_fark_km2": round(fark, 3),
            "il_alani_km2": round(sum(float(r["il_alani_km2"]) for r in il), 1),
            "tarim_alani_km2": round(sum(float(r["tarim_alani_km2"]) for r in il), 1)}


def isle(paket, tarim=None):
    """Paket: zip açılmış dizin (OKU.txt, AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz, Yillik_Tablolar/, Ham_NetCDF/).
    tarim: WorldCover tarım ağırlıklı günlük ET₀ tablosu (isteğe bağlı; yoksa üçüncü yöntem yazılmaz)."""
    paket = Path(paket)
    gunluk = paket / "AgERA5_ET0_81_Il_Gunluk_2015-2025.csv.gz"
    aylik, yillik, denetim = ozet(gunluk, tarim)
    if denetim["gunluk_satir"] != 81 * 4018 or denetim["il"] != 81:
        raise ValueError(f"Beklenen 81 il × 4018 gün değil: {denetim}")
    if tarim and denetim["tarim_gunluk_satir"] != 81 * 4018:
        raise ValueError(f"Tarım ağırlıklı tablo 81 il × 4018 gün değil: {denetim}")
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
        **({"tarim_agirlikli": {
            "gunluk_dosya": Path(tarim).name, "gunluk_sha256": sha256_file(tarim),
            "agirlik": tarim_agirlik_denetle(),
            "agirlik_sha256": sha256_file(TARIM_AGIRLIK), "il_tarim_alani_sha256": sha256_file(TARIM_ALANI),
            "kaynak": "ESA WorldCover 10 m 2021 v200, sınıf 40 (Cropland). Zanaga ve ark. (2022), "
                      "https://doi.org/10.5281/zenodo.7254221, lisans CC BY 4.0; 19 karo, esa-worldcover.s3.eu-central-1.amazonaws.com",
            "yontem": "10 m karolar 0,002° bloklara (24×24 piksel) toplandı, il sınırı aynı ızgaraya merkez kuralıyla "
                      "rasterleştirildi, bloklar AgERA5 0,1° hücrelerine toplandı; hücre alanı küresel yaklaşım.",
            "denetim": "2024 (29.646 il-gün) ham ızgaradan ve ağırlık tablosundan yeniden hesaplandı: tarım ağırlıklı ve "
                       "alan ağırlıklı değerde azami fark 0,0005 mm/gün (yuvarlama). Alan ağırlıklı aylık toplamlar "
                       "il_ortalamasi ile 10.692 ayda azami 0,05 mm farkla aynı.",
            "uyari": "Cropland yalnız tek yıllık ekili alan; bağ-bahçe ve seralar dışarıda. Rize tarım payı %0,01.",
        }} if tarim else {}),
        "ham_dosyalar": [{"dosya": f"{p.parent.name}/{p.name}", "bayt": p.stat().st_size, "sha256": sha256_file(p)} for p in ham],
        "aylik_sha256": sha256_file(AYLIK), "yillik_sha256": sha256_file(YILLIK),
        "kayit": {"aylik": kayit_sayisi(aylik), "yillik": kayit_sayisi(yillik)},
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {**denetim, "kayit_aylik": kayit_sayisi(aylik), "kayit_yillik": kayit_sayisi(yillik)}


def ozet_yaz(gunluk, cikti_dizini, tarim=None):
    """Günlük il tablosundan aylık ve yıllık özet. 4.018 gün şartı aranmaz; eksik ayın toplamı yazılmaz.

    Çıktı verilen dizine yazılır. Depodaki 2015–2025 özetlerinin üzerine yazılmaz.
    """
    cikti = Path(cikti_dizini)
    if cikti.resolve() == AYLIK.parent.resolve():
        raise ValueError("Bu komut datasets/iklim altındaki 2015–2025 özetlerinin üzerine yazmaz.")
    aylik, yillik, denetim = ozet(gunluk, tarim)
    cikti.mkdir(parents=True, exist_ok=True)
    _yaz(aylik, cikti / "agera5_et0_il_aylik.csv.gz")
    _yaz(yillik, cikti / "agera5_et0_il_yillik.csv.gz")
    return denetim


DONEM_AYLIK = ROOT / "datasets/iklim/agera5_et0_1981_2014_il_aylik.csv.gz"
DONEM_YILLIK = ROOT / "datasets/iklim/agera5_et0_1981_2014_il_yillik.csv.gz"
DONEM_MANIFEST = ROOT / "datasets/iklim/agera5_et0_1981_2014_manifest.json"


def donem_isle(dizin, gunluk_cikti, bas=1981, son=2014, aylik=DONEM_AYLIK, yillik=DONEM_YILLIK, manifest=DONEM_MANIFEST):
    """Yıllık iş akışı çıktılarını (agera5_et0_81il_YYYY.csv.gz, alt dizinlerde olabilir) birleştirir, özetler.

    Her yıl tam bir kez bulunmalı ve 81 il × yılın bütün günleri olmalı; yoksa hata. Günlük birleşik tablo depoya
    girmez (`gunluk_cikti`), SHA-256'sı manifeste yazılır. 2015–2025 özetlerine dokunmaz.
    """
    dizin = Path(dizin)
    yillar = {}
    for p in dizin.rglob("agera5_et0_81il_*.csv.gz"):
        y = int(p.name[-11:-7])
        if bas <= y <= son:
            if y in yillar:
                raise ValueError(f"{y} iki kez bulundu: {yillar[y]} ve {p}")
            yillar[y] = p
    eksik = [y for y in range(bas, son + 1) if y not in yillar]
    if eksik:
        raise ValueError(f"Eksik yıllar: {eksik}")
    gun_sayisi = sum(366 if calendar.isleap(y) else 365 for y in range(bas, son + 1))
    gunluk_cikti = Path(gunluk_cikti)
    gunluk_cikti.parent.mkdir(parents=True, exist_ok=True)
    with open(gunluk_cikti, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = None
        for y in sorted(yillar):
            with gzip.open(yillar[y], "rt", encoding="utf-8") as g:
                r = csv.DictReader(g)
                if w is None:
                    w = csv.DictWriter(f, fieldnames=r.fieldnames, lineterminator="\n")
                    w.writeheader()
                for row in r:
                    w.writerow(row)
        f.flush()
        f.detach()
    ay, yil, denetim = ozet(gunluk_cikti)
    if denetim["gunluk_satir"] != 81 * gun_sayisi or denetim["il"] != 81 or denetim["gun"] != gun_sayisi:
        raise ValueError(f"Beklenen 81 il × {gun_sayisi} gün değil: {denetim}")
    _yaz(ay, aylik)
    _yaz(yil, yillik)
    desen = re.compile(r"^agera5_et0_(?:turkiye_grid_|81il_)?(\d{4})(?:_metaveri)?\.(?:zip|csv\.gz|json)$")
    ham = sorted((p for p in dizin.rglob("*") if p.is_file() and (m := desen.match(p.name)) and bas <= int(m.group(1)) <= son),
                 key=lambda p: p.name)
    kayit = {"aylik": kayit_sayisi(ay), "yillik": kayit_sayisi(yil)}
    Path(manifest).write_text(json.dumps({
        "kaynak": "Copernicus C3S AgERA5 v2.0, reference_evapotranspiration (FAO-56 Penman–Monteith)",
        "doi": "https://doi.org/10.24381/cds.6c68c9bb", "lisans": "CC BY (CDS lisansı)",
        "donem": [bas, son],
        "uretim": "GitHub Actions 'AgERA5 ET₀ 1981–2014' yıllık çalışmaları; 'İklim arşivi topla' iş akışında birleştirildi",
        "yontem": "2015–2025 ile aynı (scripts/agera5_et0.py): tek_hucre ve il_ortalamasi; tarım ağırlığı bu dönemde yok",
        "denetimler": denetim,
        "gunluk_dosya": gunluk_cikti.name, "gunluk_sha256": sha256_file(gunluk_cikti),
        "ham_dosyalar": [{"dosya": p.name, "bayt": p.stat().st_size, "sha256": sha256_file(p)} for p in ham],
        "aylik_sha256": sha256_file(aylik), "yillik_sha256": sha256_file(yillik), "kayit": kayit,
        "not": "Ham ızgaralar ve günlük tablo Actions çıktısıdır (yıl çalışmaları 14 gün, birleşik 90 gün saklanır).",
    }, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {**denetim, "kayit": kayit}


def main(argv=None):
    """python -m app.iklim_et0 isle <paket> [tarım tablosu]
    python -m app.iklim_et0 ozet <günlük.csv.gz> <çıktı dizini>
    python -m app.iklim_et0 donem <yıl çıktıları dizini> <birleşik günlük.csv.gz>"""
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["isle"] and len(argv) in (2, 3):
        print(json.dumps(isle(argv[1], argv[2] if len(argv) == 3 else None), ensure_ascii=False))
        return 0
    if argv[:1] == ["donem"] and len(argv) == 3:
        print(json.dumps(donem_isle(argv[1], argv[2]), ensure_ascii=False))
        return 0
    if argv[:1] == ["ozet"] and len(argv) == 3:
        print(json.dumps(ozet_yaz(argv[1], argv[2]), ensure_ascii=False))
        return 0
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
