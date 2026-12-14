"""`veri-nasa-power` Release'inde manifestin göstermediği eski günlük dosyaları siler (mükerrer önleme).

Aylık iş akışı her yıl yeni adla yükler (`nasa_power_gunluk_1981_2026.csv.gz`, sonra `_1981_2027`); eski ek
kalırsa aynı nokta ve gün iki dosyada bulunur. Yalnız 1981'den başlayan tam seride, yükleme başarılıysa ve Release'teki yeni ek manifestteki
ad ve bayt sayısıyla eşleşiyorsa silinir; eşleşmiyorsa hiçbir şey silinmez (veri kaybı yok).

    python -m scripts.nasa_power_ek_temizle --manifest nasa_power/nasa_power_manifest.json --repo OWNER/REPO
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ETIKET = "veri-nasa-power"
DESEN = re.compile(r"^nasa_power_gunluk_\d{4}_\d{4}\.csv\.gz$")


def _gh(*args):
    return subprocess.run(["gh", "api", *args], check=True, capture_output=True, text=True).stdout


def ekler(repo, gh=_gh):
    return json.loads(gh(f"repos/{repo}/releases/tags/{ETIKET}"))["assets"]


def silinecekler(manifest, assets):
    """Silinecek ekler; yeni ek doğrulanmazsa ValueError (hiçbiri silinmez)."""
    yeni = [a for a in assets if a["name"] == manifest["dosya"]]
    if not yeni or yeni[0]["size"] != manifest["bayt"] or yeni[0].get("state", "uploaded") != "uploaded":
        raise ValueError(f"Yeni ek doğrulanmadı ({manifest['dosya']}, {manifest['bayt']} bayt); eski ekler silinmedi")
    if (manifest.get("donem") or [None])[0] != 1981:
        raise ValueError(f"Tam seri değil (dönem {manifest.get('donem')}); eski ekler silinmedi")
    if manifest.get("basarili") != manifest.get("nokta"):
        raise ValueError(f"Eksik nokta var ({manifest.get('basarili')}/{manifest.get('nokta')}); eski ekler silinmedi")
    return [a for a in assets if DESEN.match(a["name"]) and a["name"] != manifest["dosya"]]


def main(argv=None, gh=_gh):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--manifest", required=True)
    p.add_argument("--repo", required=True)
    a = p.parse_args(argv)
    man = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    try:
        sil = silinecekler(man, ekler(a.repo, gh))
    except ValueError as e:
        print(f"::warning::{e}")
        return 0
    for ek in sil:
        gh("-X", "DELETE", f"repos/{a.repo}/releases/assets/{ek['id']}")
        print(f"silindi: {ek['name']} ({ek['size']} bayt); geçerli ek {man['dosya']}")
    if not sil:
        print(f"eski ek yok; geçerli ek {man['dosya']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
