"""AgroEngine V7 — 100 görevli yeterlilik sınavı, E–F bölümleri (görev 41–60) için çekme sarmalayıcısı.

Yeni motor değildir: scripts/global_cozumler20.py'nin tara/ek komutlarını (8 dil, OpenAlex, Crossref, DOAJ,
Semantic Scholar, Europe PMC; etkin dersler, D06 süre sınırı, hafıza) sınav görevlerine uygular. Çıktı
reports/agroengine-benchmark-100/ham/. Ana hazineye yazılmaz, yayın yapılmaz.

  python3 scripts/agroengine_benchmark100.py tara [--yalniz 41,42] [--paralel 3] [--butce-sn 2400]
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SINAV = ROOT / "config" / "agroengine_benchmark100.json"
CIKTI = ROOT / "reports" / "agroengine-benchmark-100"


def motor():
    spec = importlib.util.spec_from_file_location("global_cozumler20", ROOT / "scripts" / "global_cozumler20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.GOREV, m.CIKTI = SINAV, CIKTI
    return m


def main(argv=None):
    motor().main(argv)


if __name__ == "__main__":
    main()
