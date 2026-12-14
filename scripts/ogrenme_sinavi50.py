"""AgroEngine V7 — 50 görevli öğrenme sınavı (reports/learning-benchmark-50/).

Yeni motor değildir: scripts/ders_olcumu.py'nin çekme, kör örneklem ve K0/K1/K2 ölçümünü sınav görevlerine
(config/ogrenme_sinavi50.json, görev 21–30: önceki 60 araştırmada sorulmamış konular) uygular.

A grubu (öğrenme kapalı) = K1: kalite katmanı var, ders kaydı uygulanmaz.
B grubu (öğrenme açık)  = K2: config/arastirma_dersleri.json'daki yalnız `etkin` dersler (aday dersler uygulanmaz).
K0 ek referanstır (yayın düzeyinde ilgi denetimi yok).

Adaylar bir kez çekilir; iki grup aynı adaylara uygulanır, fark yalnız kurallardan gelir. Önbellek depo dışındadır
(özet metni depoya yazılmaz). Ana hazineye yazılmaz, yayın yapılmaz, ders kaydı değiştirilmez.

  python3 scripts/ogrenme_sinavi50.py cek --onbellek DIZIN [--yalniz 21,22] [--paralel 3]
  python3 scripts/ogrenme_sinavi50.py orneklem --onbellek DIZIN [--yayin 8] [--cumle 5]
  python3 scripts/ogrenme_sinavi50.py olc --onbellek DIZIN --etiket DOSYA
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SINAV = ROOT / "config" / "ogrenme_sinavi50.json"
CIKTI = ROOT / "reports" / "learning-benchmark-50"


def olcum_modulu():
    spec = importlib.util.spec_from_file_location("ders_olcumu", ROOT / "scripts" / "ders_olcumu.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.gc.GOREV = SINAV  # gc.ayar() sınav görevlerini okur; dersler aynı kayıttan uygulanır
    m.HAM_CFG = json.loads(SINAV.read_text(encoding="utf-8"))
    m.CIKTI = CIKTI
    return m


def main(argv=None):
    m = olcum_modulu()
    m.main(argv)
    if (argv or sys.argv[1:])[:1] == ["olc"]:
        (CIKTI / "OLCUM.json").rename(CIKTI / "OLCUM_K0_K1_K2.json")


if __name__ == "__main__":
    main()
