"""bootstrap.sh panel_env_denetle: panel.env izin listesi ve isteğe bağlı Service Token istemci kimliği.

Tüm değerler uydurmadır (test-... / sıfırlardan oluşan örnek kimlik); gerçek sır veya kişisel veri içermez.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")

TEMEL = "PANEL_PUBLIC_ORIGIN=https://panel.test-ornek.invalid\n"
CF = (
    "PANEL_CF_ACCESS_ENABLED=1\n"
    "PANEL_CF_ACCESS_TEAM_DOMAIN=test-takim.cloudflareaccess.com\n"
    "PANEL_CF_ACCESS_AUD=testaud0123456789\n"
    "PANEL_CF_ACCESS_ADMIN_EMAIL=test-yonetici@example.invalid\n"
)
ORNEK_ID = "0" * 32 + ".access"


def _denetleyici() -> str:
    bas = SCRIPT.index("panel_env_denetle() {")
    blok = SCRIPT[bas:SCRIPT.index("\nPY\n", bas)]
    govde = blok[blok.index("<<'PY'\n") + len("<<'PY'\n"):]
    return govde


def _calistir(tmp_path: Path, icerik: str) -> subprocess.CompletedProcess:
    dosya = tmp_path / "panel.env"
    dosya.write_text(icerik, encoding="utf-8")
    return subprocess.run([sys.executable, "-", str(dosya)], input=_denetleyici(),
                          capture_output=True, text=True, check=False)


def test_service_client_id_izin_listesinde():
    assert '"PANEL_CF_ACCESS_SERVICE_CLIENT_ID"' in _denetleyici()


def test_anahtar_yoksa_mevcut_kurulum_bozulmaz(tmp_path):
    for icerik in (TEMEL, TEMEL + "PANEL_CF_ACCESS_ENABLED=0\n", TEMEL + CF):
        sonuc = _calistir(tmp_path, icerik)
        assert sonuc.returncode == 0, sonuc.stderr
        assert "panel.env uygun" in sonuc.stdout


def test_gecerli_service_client_id_kabul_edilir(tmp_path):
    for deger in (ORNEK_ID, ORNEK_ID.upper(), ""):
        sonuc = _calistir(tmp_path, TEMEL + CF + f"PANEL_CF_ACCESS_SERVICE_CLIENT_ID={deger}\n")
        assert sonuc.returncode == 0, (deger, sonuc.stderr)
    # Access kapalıyken de satırın kendisi biçim olarak geçerlidir (uygulama kullanmaz).
    sonuc = _calistir(tmp_path, TEMEL + "PANEL_CF_ACCESS_ENABLED=0\n" + f"PANEL_CF_ACCESS_SERVICE_CLIENT_ID={ORNEK_ID}\n")
    assert sonuc.returncode == 0, sonuc.stderr


def test_gecersiz_service_client_id_reddedilir(tmp_path):
    kotu = [
        "0" * 31 + ".access",          # kısa
        "0" * 33 + ".access",          # uzun
        "g" * 32 + ".access",          # onaltılık değil
        "0" * 32,                        # .access soneki yok
        "test-" + "0" * 27 + ".access",  # geçersiz karakter
        " " + ORNEK_ID,                  # baştaki boşluk
        ORNEK_ID + " ",                  # sondaki boşluk
        '"' + ORNEK_ID + '"',            # tırnak
    ]
    for deger in kotu:
        sonuc = _calistir(tmp_path, TEMEL + CF + f"PANEL_CF_ACCESS_SERVICE_CLIENT_ID={deger}\n")
        assert sonuc.returncode == 1, deger
        assert "PANEL_CF_ACCESS_SERVICE_CLIENT_ID biçimi geçersiz" in sonuc.stderr


def test_yinelenen_service_client_id_reddedilir(tmp_path):
    satir = f"PANEL_CF_ACCESS_SERVICE_CLIENT_ID={ORNEK_ID}\n"
    sonuc = _calistir(tmp_path, TEMEL + CF + satir + satir)
    assert sonuc.returncode == 1
    assert "PANEL_CF_ACCESS_SERVICE_CLIENT_ID yinelenmiş" in sonuc.stderr


def test_service_client_secret_ve_bilinmeyen_anahtar_hala_reddedilir(tmp_path):
    for anahtar in ("PANEL_CF_ACCESS_SERVICE_CLIENT_SECRET", "PANEL_CF_ACCESS_BILINMEYEN"):
        sonuc = _calistir(tmp_path, TEMEL + CF + f"{anahtar}=test-deger\n")
        assert sonuc.returncode == 1
        assert "izin verilmeyen anahtar" in sonuc.stderr


def test_zorunlu_cf_alanlari_kurali_korunur(tmp_path):
    eksik = TEMEL + "PANEL_CF_ACCESS_ENABLED=1\n" + f"PANEL_CF_ACCESS_SERVICE_CLIENT_ID={ORNEK_ID}\n"
    sonuc = _calistir(tmp_path, eksik)
    assert sonuc.returncode == 1
    assert "PANEL_CF_ACCESS_ENABLED=1 ama PANEL_CF_ACCESS_TEAM_DOMAIN yok" in sonuc.stderr
