import csv
import gzip
import hashlib
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "datasets/iklim"


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_chirps_1981_2025_manifest_ve_kapsam():
    m = json.loads((D / "chirps_manifest.json").read_text(encoding="utf-8"))
    assert m["eksik_yil"] == [] and len(m["yillar"]) == 45 and m["gunluk_satir"] == 81 * 16436
    for ad in ("chirps_il_aylik.csv.gz", "chirps_il_normal_1991_2020.csv.gz"):
        assert m["ciktilar"][ad] == _sha(D / ad)
    with gzip.open(D / "chirps_il_aylik.csv.gz", "rt", encoding="utf-8") as f:
        satir = list(csv.DictReader(f))
    assert len(satir) == 45 * 12 * 81
    assert all(r["eksik_gun_alan"] == "0" and float(r["yagis_mm_alan"]) >= 0 for r in satir)
