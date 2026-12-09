"""Actions çıktılarını (artifact) farklı çalışmalardan toplar: her ad için süresi dolmamış en yeni çıktı.

GitHub Actions içinde çalışır (gh CLI ve GH_TOKEN; actions: read). Ağ yalnız GitHub API'sidir.
    python -m scripts.iklim_arsiv_topla agera5-et0-1981-2014 <dizin>
    python -m scripts.iklim_arsiv_topla chirps <dizin>
Eksik ad varsa liste yazılır ve çıkış kodu 1 olur.
"""
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

KUMELER = {
    "agera5-et0-1981-2014": [f"agera5-et0-yil-{y}" for y in range(1981, 2015)],
    "chirps": [f"chirps-{y}" for y in range(1981, 2026)],
}


def sec(artifactler, adlar):
    """Her ad için süresi dolmamış en yeni artifact. Döner: ({ad: artifact}, [eksik adlar])."""
    secilen = {}
    for a in artifactler:
        if a["name"] in adlar and not a.get("expired"):
            if a["name"] not in secilen or a["created_at"] > secilen[a["name"]]["created_at"]:
                secilen[a["name"]] = a
    return secilen, [n for n in adlar if n not in secilen]


def _gh(*arg):
    return subprocess.run(["gh", "api", *arg], check=True, capture_output=True).stdout


def listele(repo):
    sayfalar = _gh("--paginate", f"repos/{repo}/actions/artifacts?per_page=100", "--jq", ".artifacts[]")
    return [json.loads(s) for s in sayfalar.decode().splitlines() if s.strip()]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] not in KUMELER:
        print(__doc__)
        return 2
    repo = os.environ["GITHUB_REPOSITORY"]
    secilen, eksik = sec(listele(repo), KUMELER[argv[0]])
    if eksik:
        print(f"::error::Eksik çıktı: {', '.join(eksik)}")
        return 1
    hedef = Path(argv[1])
    for ad, a in sorted(secilen.items()):
        zip_yol = hedef / f"{ad}.zip"
        hedef.mkdir(parents=True, exist_ok=True)
        zip_yol.write_bytes(_gh(f"repos/{repo}/actions/artifacts/{a['id']}/zip"))
        with zipfile.ZipFile(zip_yol) as z:
            z.extractall(hedef / ad)
        zip_yol.unlink()
        print(f"{ad}: artifact {a['id']}, çalışma {a.get('workflow_run', {}).get('id')}, {a['size_in_bytes']} bayt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
