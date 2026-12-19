"""ERA5-Land saatlik: ham veri main'e girmez; manifest Release ekini, betik indirme ve SHA-256 denetimini tanımlar."""
import hashlib
import io
import subprocess
from pathlib import Path

import yaml

from scripts import era5land_saatlik_getir as g

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github/workflows/era5-land-saatlik-release.yml"


def test_manifest_release_eki_ve_ozetleri():
    m = g.manifest()
    assert m["lisans"] == "CC BY 4.0" and "10.24381/cds.e2161bac" in m["atif"]
    assert m["depolama"]["etiket"] == "veri-era5-land-saatlik" and "{ek}" in m["depolama"]["url_sablonu"]
    ekler = [k["ek"] for k in m["dosyalar"]]
    assert len(ekler) == len(set(ekler)) == m["kapsam"]["dosya"] == 132
    assert sum(k["bayt"] for k in m["dosyalar"]) == m["kapsam"]["bayt"]
    for k in m["dosyalar"]:
        assert len(k["sha256"]) == 64 and int(k["sha256"], 16) >= 0
        assert k["dosya"].endswith("/" + k["ek"]) and k["dosya"].split("/")[0] == k["ek"][12:16]


def test_ham_zip_depoda_yok():
    import pytest

    try:
        kok = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=ROOT, capture_output=True,
                             text=True, check=False)
    except FileNotFoundError:
        pytest.skip("git komutu bulunamadı; Git çalışma ağacı önkoşulu doğrulanamadığı için atlandı")
    if kok.returncode != 0:
        pytest.skip(f"Git deposu değil (git rev-parse --show-toplevel çıkış kodu {kok.returncode}); "
                    "Git çalışma ağacı önkoşulu sağlanmadığı için atlandı")
    git_koku = Path(kok.stdout.strip()).resolve()
    if git_koku != ROOT.resolve():
        pytest.skip(f"Git kökü ({git_koku}) proje köküyle ({ROOT.resolve()}) aynı değil; "
                    "üst Git deposuna bağlı ortamda kontrol atlandı")
    izli = subprocess.run(["git", "ls-files", "datasets/iklim/era5land_saatlik"], cwd=ROOT, capture_output=True,
                          text=True, check=True).stdout.split()
    assert not [p for p in izli if p.endswith((".zip", ".nc"))]


def _mini(tmp_path, veri=b"netcdf-zip"):
    m = {"depolama": {"url_sablonu": "https://ornek/{ek}"},
         "dosyalar": [{"dosya": "2015/era5land_tr_2015_01.zip", "ek": "era5land_tr_2015_01.zip", "bayt": len(veri),
                       "sha256": hashlib.sha256(veri).hexdigest()}]}
    return m, veri


class _Yanit(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


def test_getir_ozet_denetler_yeniden_indirmez_ve_bozugu_reddeder(tmp_path):
    m, veri = _mini(tmp_path)
    istenen = []

    def acici(url, timeout):
        istenen.append(url)
        return _Yanit(veri)

    assert g.getir(tmp_path, m=m, acici=acici) == {"indirilen": 1, "zaten_var": 0, "hatali": []}
    assert istenen == ["https://ornek/era5land_tr_2015_01.zip"]
    assert g.getir(tmp_path, m=m, acici=acici)["zaten_var"] == 1 and len(istenen) == 1
    assert g.dogrula(tmp_path, m=m) == ([str(tmp_path / "2015/era5land_tr_2015_01.zip")], [])

    bozuk = tmp_path / "b"
    s = g.getir(bozuk, m=m, acici=lambda url, timeout: _Yanit(b"bozuk"), deneme=1)
    assert s["hatali"] == ["era5land_tr_2015_01.zip"] and not list(bozuk.rglob("*.zip")) and not list(bozuk.rglob("*.part"))
    assert g.dogrula(bozuk, m=m)[1]


def test_release_is_akisi_yalniz_elle_ve_once_dogrular():
    wf = yaml.safe_load(WF.read_text(encoding="utf-8"))
    on = wf.get("on", wf.get(True))
    assert list(on) == ["workflow_dispatch"]
    adimlar = [s.get("name", "") for s in wf["jobs"]["release"]["steps"]]
    assert adimlar.index("Manifestle doğrula") < adimlar.index("Release oluştur ve ekleri yükle")
    metin = WF.read_text(encoding="utf-8")
    assert "--latest=false" in metin and "git push" not in metin
    assert "ref: data" not in metin
