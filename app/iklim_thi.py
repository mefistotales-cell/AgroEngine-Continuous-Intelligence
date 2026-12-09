"""Sıcaklık-nem indeksi (THI), 81 il, aylık yaklaşım, 2015–2025.

Formül (NRC 1971): THI = (1,8·T + 32) − (0,55 − 0,0055·RH)·(1,8·T − 26); T °C, RH %.
Girdi: `datasets/iklim/agera5_il_aylik.csv.gz` (AgERA5 v2, il merkezindeki tek 0,1° hücre). T = aylık ortalama günlük en
yüksek sıcaklık, RH = aylık ortalama 12.00 bağıl nemi. Sonuç öğle THI'sinin AYLIK YAKLAŞIMIDIR: günlük THI'lerin
ortalaması değildir, stres günü sayısı vermez. Eşik ve sınıf yazılmaz (hayvan türü ve ırka göre değişir; kaynaksız eşik yok).
Hayvancılık için nedensel kanıttır; G3/K1 değildir. Bu modül ağ kullanmaz.
"""
import csv
import gzip
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIRDI = ROOT / "datasets/iklim/agera5_il_aylik.csv.gz"
CIKTI = ROOT / "datasets/iklim/thi_il_aylik.csv.gz"
KAYNAK_ID = "copernicus-agera5"
ALANLAR = ("il", "plaka", "yil", "ay", "gosterge", "yontem", "deger", "tmax_ort_c", "nem12_ort_yuzde", "kaynak_id",
           "kaynak_turu")


def thi(t, rh):
    """NRC (1971) THI; t °C, rh %."""
    return (1.8 * t + 32) - (0.55 - 0.0055 * rh) * (1.8 * t - 26)


def uret(girdi=GIRDI):
    satirlar, bos = [], 0
    with gzip.open(girdi, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["tmax_ort_c"] or not r["nem12_ort_yuzde"]:
                bos += 1
                continue
            t, rh = float(r["tmax_ort_c"]), float(r["nem12_ort_yuzde"])
            satirlar.append({"il": r["il"], "plaka": r["plaka"], "yil": r["yil"], "ay": r["ay"],
                             "gosterge": "thi_ogle_aylik_yaklasik", "yontem": "tek_hucre", "deger": round(thi(t, rh), 1),
                             "tmax_ort_c": r["tmax_ort_c"], "nem12_ort_yuzde": r["nem12_ort_yuzde"],
                             "kaynak_id": KAYNAK_ID, "kaynak_turu": "model_yeniden_analiz_turevi"})
    return satirlar, bos


def yaz(satirlar, path=CIKTI):
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = csv.DictWriter(f, fieldnames=ALANLAR, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
        f.flush()
        f.detach()


def kayit_sayisi(satirlar):
    return len({(r["kaynak_id"], r["il"], r["yil"], r["ay"], r["gosterge"]) for r in satirlar})


def main(argv=None):
    """python -m app.iklim_thi uret"""
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["uret"]:
        s, bos = uret()
        yaz(s)
        print(f"satir {len(s)} kayit {kayit_sayisi(s)} bos {bos}")
        return 0
    print(main.__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
