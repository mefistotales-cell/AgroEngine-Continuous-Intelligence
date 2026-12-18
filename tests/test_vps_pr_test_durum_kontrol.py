"""Salt okunur durum-kontrol senaryosu: erken çıkış, yasak komutlar, workflow, maskeleme ve DB/WAL karşılaştırması."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
BETIK = KOK / "scripts" / "server" / "pr_vps_test.sh"
YML = (KOK / ".github" / "workflows" / "pr-vps-test.yml").read_text(encoding="utf-8")
KAYNAK = BETIK.read_text(encoding="utf-8")


def _blok():
    satirlar = KAYNAK.split("\n")
    bas = next(i for i, l in enumerate(satirlar) if l == 'if [ "$SENARYO" = "durum-kontrol" ]; then')
    son = next(i for i in range(bas + 1, len(satirlar)) if satirlar[i] == "fi")
    return bas, son, "\n".join(satirlar[bas:son + 1])


def _py_bloklari(metin):
    sonuc, aktif = [], None
    for l in metin.split("\n"):
        if aktif is None and l.rstrip().endswith("<<'PY'"):
            aktif = []
        elif aktif is not None and l == "PY":
            sonuc.append("\n".join(aktif))
            aktif = None
        elif aktif is not None:
            aktif.append(l)
    return sonuc


def _ns(isaret, kes):
    m = [b for b in _py_bloklari(_blok()[2]) if isaret in b][0]
    ns = {}
    eski = sys.argv
    sys.argv = ["x", "/nonexistent"]
    try:
        exec(m.split(kes)[0], ns)
    finally:
        sys.argv = eski
    return ns


def _maskeleme_ns():
    return _ns("def maskele", "\ndef oku(yol):")


def _ikinci_tara(ns, metin):
    kalan = []
    for ad, k in ns["KALIPLAR"]:
        for x in k.finditer(metin):
            if ad == "atama" and x.group(3) == "***":
                continue
            if ad == "baglanti_dizgesi" and x.group(0).endswith("://***:***@"):
                continue
            kalan.append(ad)
    return kalan


YASAK = [
    r"(^|[\s;&|(])rm\s", r"(^|[\s;&|(])kill\s", r"pkill", r"killall",
    r"systemctl\s+(stop|restart|kill|reset-failed|disable|enable|start|mask)",
    r"(^|[\s;&|(])chown\s", r"(^|[\s;&|(])chmod\s", r"(^|[\s;&|(])install\s",
    r"(^|[\s;&|(])git\s", r"(^|[\s;&|(])cp\s", r"(^|[\s;&|(])mv\s", r"(^|[\s;&|(])ln\s",
    r"(^|[\s;&|(])truncate\s", r"(^|[\s;&|(])dd\s", r"(^|[\s;&|(])tee\s", r"useradd", r"runuser",
    r"(^|[\s;&|(])systemd-run\s", r"(^|[\s;&|(])duckdb\s", r"rsync",
]


def test_yasak_komutlar_durum_kontrol_dalinda_yok():
    _, _, blok = _blok()
    kod = "\n".join(l for l in blok.split("\n") if not l.lstrip().startswith("#"))
    bulunan = [k for k in YASAK if re.search(k, kod, re.M)]
    assert bulunan == [], bulunan


def test_yazma_yonlendirmeleri_yalniz_gecici_dizine():
    _, _, blok = _blok()
    for l in blok.split("\n"):
        if l.lstrip().startswith("#"):
            continue
        for m in re.finditer(r"(?<![0-9<>])>>?\s*(\"[^\"]+\"|\S+)", l):
            hedef = m.group(1).strip('"')
            if hedef.rstrip(";") in ("&1", "&2", "/dev/null"):
                continue
            assert hedef.startswith("$DK_HAM/") or hedef.startswith("$DK_TMP") or hedef == "$DK_OLCUM", (l, hedef)
    assert 'mktemp -d "${TMPDIR:-/tmp}/agroengine-durum-kontrol.XXXXXXXX"' in blok


def test_erken_cikis_dizin_kullanici_ve_chown_adimlarindan_once():
    bas, son, blok = _blok()
    satirlar = KAYNAK.split("\n")
    assert "exit 0" in blok
    for desen in ('install -d -m 755 "$APP"', "useradd --system", 'chown agroengine-test:agroengine-test "$STATE"'):
        i = next(j for j, l in enumerate(satirlar) if l.strip().startswith(desen))
        assert son < i, desen
    assert satirlar.index(': "${REPO_URL:?REPO_URL yok}"') < bas


def _adim(ad):
    i = YML.index(ad)
    return YML[YML.rindex("\n      - ", 0, i):YML.index("\n      - ", i)]


def test_workflow_secenegi_ve_rapor_dali_atlanir():
    secenekler = YML[YML.index("        options:"):YML.index("  pull_request:")]
    assert "\n          - durum-kontrol\n" in secenekler + "\n"
    assert "\n          - kimlik-v2\n" in secenekler
    assert "default: hepsi" in YML
    kosul = "if: inputs.senaryo != 'kimlik-v2' && inputs.senaryo != 'durum-kontrol'"
    assert kosul in _adim("- name: test/pr-vps-test dalına yaz")
    i = YML.index("path: rapor-dal")
    assert kosul in YML[YML.rindex("      - uses:", 0, i):i]
    assert "pr-vps-test-durum-kontrol-{0}-{1}" in _adim("- name: Yapıt")


def test_timeout_degerleri_degismedi():
    assert re.findall(r"timeout-minutes:\s*(\d+)", YML) == ["5", "45"]


def test_bash_sozdizimi():
    assert subprocess.run(["bash", "-n", str(BETIK)], capture_output=True).returncode == 0


@pytest.mark.parametrize("ornek,gizli", [
    ("Authorization: Bearer abcdefgh12345678", "abcdefgh12345678"),
    ("GROQ_API_KEY=gsk_abcdefgh12345", "gsk_abcdefgh12345"),
    ("password=hunter2", "hunter2"),
    ("DB_SECRET: s3cr3tvalue", "s3cr3tvalue"),
    ("key=abc123", "abc123"),
    ('token: "tok-xyz-987"', "tok-xyz-987"),
    ("postgres://ali:gizli@db/x", "gizli"),
    ("sunucu 203.0.113.5:22", "203.0.113.5:22"),
    ("-----BEGIN OPENSSH PRIVATE KEY-----\nQUJDRAAA\n-----END OPENSSH PRIVATE KEY-----", "QUJDRAAA"),
    ("ghp_abcdefghijklmnop", "ghp_abcdefghijklmnop"),
])
def test_maskeleme_ornek_sirlari_maskeler_ve_ikinci_tarama_temiz(ornek, gizli):
    ns = _maskeleme_ns()
    m, n = ns["maskele"](ornek)
    assert gizli not in m
    assert n >= 1
    assert _ikinci_tara(ns, m) == []


def test_maskeleme_sir_icermeyen_metni_degistirmez():
    ns = _maskeleme_ns()
    metin = "boyut=4.0K mtime=2026-12-18 publish_enabled=false ActiveState=inactive"
    assert ns["maskele"](metin) == (metin, 0)


@pytest.mark.parametrize("ham", [
    "Bearer abcdefgh12345678", "password=hunter2", "postgres://ali:gizli@db/x", "10.0.0.1:5432",
    "API_KEY=abc", "-----BEGIN RSA PRIVATE KEY-----\nx\n-----END RSA PRIVATE KEY-----",
])
def test_ikinci_tarama_maskelenmemis_sirri_yakalar(ham):
    assert _ikinci_tara(_maskeleme_ns(), ham)


def _kimlik(yol):
    s = os.stat(yol)
    return f"{s.st_size} {s.st_ino} {s.st_mtime_ns} {s.st_ctime_ns}"


def _sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def _ortam(tmp_path, wal=False):
    state = tmp_path / "state"
    kosu = state / "runs" / "20261218T115859Z-88032ff"
    kosu.mkdir(parents=True)
    prod = tmp_path / "prod"
    prod.mkdir()
    (prod / "research.duckdb").write_bytes(b"db-icerik")
    if wal:
        (prod / "research.duckdb.wal").write_bytes(b"wal-icerik")
    tmp = tmp_path / "tmp"
    tmp.mkdir()
    return state, kosu, prod, tmp


def _once_yaz(kosu, prod, wal_once=False):
    db = prod / "research.duckdb"
    r = {"asama": "once", "zaman": "2026-12-18T11:59:00Z", "db_sha256": _sha(db), "db_kimlik": _kimlik(db),
         "wal_var": False, "wal_sha256": None, "wal_kimlik": None}
    w = prod / "research.duckdb.wal"
    if wal_once:
        r.update(wal_var=True, wal_sha256=_sha(w), wal_kimlik=_kimlik(w))
    (kosu / "uretim-db-once.json").write_text(json.dumps(r), encoding="utf-8")


def _calistir(betik, state, prod, tmp):
    env = dict(os.environ, REF="x", REPO_URL="x", SENARYO="durum-kontrol", DK_STATE=str(state),
               DK_PROD_STATE=str(prod), DK_PROD_APP=str(KOK), TMPDIR=str(tmp))
    p = subprocess.run(["bash", str(betik)], env=env, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    kosu = [l[5:] for l in p.stdout.splitlines() if l.startswith("kosu=")][-1]
    return Path(kosu), p.stdout


def _sonuc(cikti, ad):
    satir = [l for l in (cikti / "31-uretim-db-karsilastirma.txt").read_text(encoding="utf-8").splitlines()
             if l.startswith(f"{ad}_karsilastirma=")]
    return json.loads(satir[0].split("=", 1)[1])["sonuc"]


def _agac(d):
    return sorted((str(p.relative_to(d)), p.stat().st_mtime_ns, p.stat().st_size) for p in Path(d).rglob("*"))


def test_db_wal_esit_ve_wal_yok_ve_hicbir_sey_degismez(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _once_yaz(kosu, prod)
    once = (_agac(state), _agac(prod))
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "db") == "esit"
    assert _sonuc(cikti, "wal") == "wal_yok"
    assert (_agac(state), _agac(prod)) == once
    assert json.loads((cikti / "vps-test.json").read_text())["publish_enabled"] is False


def test_db_farkli_kesin_hukum_vermez(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _once_yaz(kosu, prod)
    (prod / "research.duckdb").write_bytes(b"db-icerik-degisti")
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "db") == "farkli"
    metin = (cikti / "31-uretim-db-karsilastirma.txt").read_text(encoding="utf-8")
    assert "kesin hukum degildir" in metin and "uretim yazicilari" in metin


def test_wal_esit_ve_wal_farkli(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path, wal=True)
    _once_yaz(kosu, prod, wal_once=True)
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "wal") == "esit"
    (prod / "research.duckdb.wal").write_bytes(b"wal-icerik-degisti")
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "wal") == "farkli"
    assert _sonuc(cikti, "db") == "esit"


def test_wal_sonradan_olusursa_farkli(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _once_yaz(kosu, prod)
    (prod / "research.duckdb.wal").write_bytes(b"yeni-wal")
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "wal") == "farkli"


def test_once_kaydi_yoksa_karsilastirilamadi(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    assert _sonuc(cikti, "db") == "karsilastirilamadi"
    assert _sonuc(cikti, "wal") == "karsilastirilamadi"
    assert "once_kaydi=yok" in (cikti / "31-uretim-db-karsilastirma.txt").read_text(encoding="utf-8")


def test_toplanan_ciktilardaki_sirlar_yapitta_maskelenir(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    (kosu / "python.log").write_text("GROQ_API_KEY=gsk_gizliAnahtar123\nAuthorization: Bearer tokentokentoken\n"
                                     "db postgres://u:parola@host/db\n", encoding="utf-8")
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    hepsi = "".join(p.read_text(encoding="utf-8") for p in cikti.iterdir())
    for g in ("gsk_gizliAnahtar123", "tokentokentoken", "parola"):
        assert g not in hepsi
    m = (cikti / "maskeleme.txt").read_text(encoding="utf-8")
    assert "maskeleme_durumu=tamam" in m
    assert int(re.search(r"maskelenen_oge_sayisi=(\d+)", m).group(1)) >= 3


def test_maskeleme_basarisizsa_ham_cikti_yuklenmez(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    (kosu / "python.log").write_text("password=cokgizli\n", encoding="utf-8")
    bozuk = tmp_path / "bozuk.sh"
    s = KAYNAK.replace("        metin = kalip.sub(d, metin)\n", "        pass  # maskeleme bilerek devre disi\n", 1)
    assert s != KAYNAK
    bozuk.write_text(s, encoding="utf-8")
    cikti, _ = _calistir(bozuk, state, prod, tmp)
    adlar = sorted(p.name for p in cikti.iterdir())
    assert "MASKELEME_BASARISIZ.txt" in adlar
    assert "21-kosu-88032ff.txt" not in adlar
    hepsi = "".join(p.read_text(encoding="utf-8") for p in cikti.iterdir())
    assert "cokgizli" not in hepsi
    d = json.loads((cikti / "vps-test.json").read_text())
    assert d["durum"] == "basarisiz" and d["tutar"] is False
    from app import vps_pr_test as v
    assert v.kapi_nedenleri(d)


def test_kapi_basarili_durum_kontrol_ciktisini_gecirir(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    from app import vps_pr_test as v
    assert v.kapi_nedenleri(json.loads((cikti / "vps-test.json").read_text())) == []


def test_shellcheck_varsa():
    sc = shutil.which("shellcheck")
    if not sc:
        pytest.skip("shellcheck yok")
    assert subprocess.run([sc, "-S", "warning", str(BETIK)], capture_output=True).returncode == 0

# ---- 16:22 düzeltmeleri: set -e, publish_enabled kaynağı, özet alanları ----

SAHTE_SYSTEMCTL = """#!/bin/bash
durum=${FAKE_DURUM:-inactive}
case "$1" in
  list-units) case "$*" in *pr-test*) echo "agroengine-pr-test-x.service loaded $durum dead Fake";; *) echo "agroengine-cycle.service loaded active running Cycle";; esac; exit 0;;
  status) echo "x agroengine-pr-test-x.service - Fake"; echo "   Active: $durum (dead)"; exit 3;;
  show)
    if [[ "$*" == *"--value"* ]]; then echo "/dk-test/agroengine-pr-test-x.service"; exit 0; fi
    echo "Id=agroengine-pr-test-x.service"; echo "ActiveState=$durum"; echo "SubState=dead"; echo "Result=timeout"
    echo "ExecMainPID=999999"; echo "ControlGroup=/dk-test/agroengine-pr-test-x.service"; exit 0;;
  is-active) echo "$durum"; exit 3;;
  list-timers) echo "NEXT LEFT LAST PASSED UNIT ACTIVATES"; exit 0;;
esac
exit 0
"""
SAHTE_JOURNALCTL = """#!/bin/bash
echo "No journal files were opened due to insufficient permissions." >&2
exit 1
"""
SAHTE_CGLS = """#!/bin/bash
echo "Unit agroengine-pr-test-x.service could not be found."
exit 1
"""
SAHTE_PS = """#!/bin/bash
exit 1
"""


def _sahte_path(tmp_path):
    b = tmp_path / "fakebin"
    b.mkdir()
    for ad, icerik in (("systemctl", SAHTE_SYSTEMCTL), ("journalctl", SAHTE_JOURNALCTL),
                       ("systemd-cgls", SAHTE_CGLS), ("ps", SAHTE_PS)):
        f = b / ad
        f.write_text(icerik, encoding="utf-8")
        f.chmod(0o755)
    cg = tmp_path / "cgroup" / "dk-test" / "agroengine-pr-test-x.service"
    cg.mkdir(parents=True)
    (cg / "cgroup.procs").write_text("999999\n", encoding="utf-8")
    (tmp_path / "proc").mkdir()  # 999999 süreci yok: readlink başarısız olur
    return b


def _calistir_sahte(betik, state, prod, tmp, tmp_path, durum):
    b = _sahte_path(tmp_path)
    env = dict(os.environ, REF="x", REPO_URL="x", SENARYO="durum-kontrol", DK_STATE=str(state),
               DK_PROD_STATE=str(prod), DK_PROD_APP=str(KOK), TMPDIR=str(tmp), FAKE_DURUM=durum,
               DK_CGROUP_KOK=str(tmp_path / "cgroup"), DK_PROC_KOK=str(tmp_path / "proc"),
               PATH=f"{b}{os.pathsep}{os.environ.get('PATH', '')}")
    p = subprocess.run(["bash", str(betik)], env=env, capture_output=True, text=True, timeout=120)
    kosular = [l[5:] for l in p.stdout.splitlines() if l.startswith("kosu=")]
    return p, (Path(kosular[-1]) if kosular else None)


@pytest.mark.parametrize("durum", ["inactive", "failed"])
def test_sahte_systemctl_ile_kosu_basilir_ve_yapit_olusur(tmp_path, durum):
    state, kosu, prod, tmp = _ortam(tmp_path)
    p, cikti = _calistir_sahte(BETIK, state, prod, tmp, tmp_path, durum)
    assert p.returncode == 0, p.stderr
    assert cikti is not None, p.stdout + p.stderr
    adlar = {x.name for x in cikti.iterdir()}
    for gerekli in ("vps-test.json", "00-ozet.txt", "11-birim-ayrinti.txt", "maskeleme.txt"):
        assert gerekli in adlar, adlar
    ayrinti = (cikti / "11-birim-ayrinti.txt").read_text(encoding="utf-8")
    assert f"Active: {durum}" in ayrinti
    assert "olculemedi: journal agroengine-pr-test-x.service; neden=erisim reddedildi" in ayrinti
    assert "calisma_dizini=" in ayrinti and "olculemedi (surec olcum sirasinda bitmis olabilir)" in ayrinti
    assert json.loads((cikti / "vps-test.json").read_text())["durum"] == "olculdu"


def test_eski_kod_sahte_systemctl_ile_cokerdi(tmp_path):
    """Düzeltme öncesi betik (varsa) aynı sahte ortamda kosu= basmadan sonlanır."""
    eski = Path("/tmp/vps_kimlik_v2/dk2/once.sh")
    if not eski.exists():
        pytest.skip("düzeltme öncesi kopya yok")
    state, kosu, prod, tmp = _ortam(tmp_path)
    p, cikti = _calistir_sahte(eski, state, prod, tmp, tmp_path, "inactive")
    assert p.returncode != 0
    assert cikti is None


def test_maskeleme_pythonu_hata_verirse_yedek_basarisiz_ve_kosu_basilir(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    (kosu / "python.log").write_text("password=cokgizli\n", encoding="utf-8")
    bozuk = tmp_path / "bozuk_maske.sh"
    s = KAYNAK.replace('  python3 - "$DK_TMP" <<\'PY\'\n', '  python3 -c "import sys; sys.exit(7)" "$DK_TMP" <<\'PY\'\n', 1)
    assert s != KAYNAK
    bozuk.write_text(s, encoding="utf-8")
    cikti, _ = _calistir(bozuk, state, prod, tmp)
    adlar = sorted(x.name for x in cikti.iterdir())
    assert adlar == ["MASKELEME_BASARISIZ.txt", "vps-test.json"], adlar
    d = json.loads((cikti / "vps-test.json").read_text())
    assert d["durum"] == "basarisiz" and d["tutar"] is False
    assert "cokgizli" not in "".join(x.read_text(encoding="utf-8") for x in cikti.iterdir())


def _prod_app(tmp_path, icerik):
    app = tmp_path / "prodapp"
    (app / "config").mkdir(parents=True)
    if icerik is not None:
        (app / "config" / "research.json").write_text(icerik, encoding="utf-8")
    return app


def _calistir_app(state, prod, tmp, app):
    env = dict(os.environ, REF="x", REPO_URL="x", SENARYO="durum-kontrol", DK_STATE=str(state),
               DK_PROD_STATE=str(prod), DK_PROD_APP=str(app), TMPDIR=str(tmp))
    p = subprocess.run(["bash", str(BETIK)], env=env, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    return Path([l[5:] for l in p.stdout.splitlines() if l.startswith("kosu=")][-1])


@pytest.mark.parametrize("icerik,beklenen", [
    ('{"publish_enabled": false}', False),
    ('{"publish_enabled": true}', True),
    (None, "olculemedi"),
    ('{"baska": 1}', "olculemedi"),
    ('{bozuk', "olculemedi"),
])
def test_publish_enabled_gercek_kaynaktan_okunur(tmp_path, icerik, beklenen):
    state, kosu, prod, tmp = _ortam(tmp_path)
    app = _prod_app(tmp_path, icerik)
    cikti = _calistir_app(state, prod, tmp, app)
    d = json.loads((cikti / "vps-test.json").read_text())
    assert d["publish_enabled"] == beklenen
    assert d["publish_enabled_kaynak"] == str(app / "config" / "research.json")
    ozet = (cikti / "00-ozet.txt").read_text(encoding="utf-8")
    beklenen_metin = beklenen if isinstance(beklenen, bool) else "olculemedi"
    assert f"publish_enabled={json.dumps(beklenen) if isinstance(beklenen, bool) else beklenen_metin} kaynak={app / 'config' / 'research.json'}" in ozet
    if beklenen == "olculemedi":
        assert d["publish_enabled_neden"]


def test_ozet_alanlari_ve_salt_okunur_sabiti_kaldirildi(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _once_yaz(kosu, prod)
    cikti, _ = _calistir(BETIK, state, prod, tmp)
    d = json.loads((cikti / "vps-test.json").read_text())
    assert "salt_okunur" not in d
    assert d["uretim_mudahalesi"] == "yok (tasarım gereği; kanıt değildir)"
    assert d["gecici_yazma"] == str(cikti.parent)
    assert d["db_wal_karsilastirma"] == {"db": "esit", "wal": "wal_yok"}
    assert d["dosya_kimligi_siniri"] == "once kaydinda dev yok; boyut/inode/mtime_ns/ctime_ns karsilastirildi"
    ozet = (cikti / "00-ozet.txt").read_text(encoding="utf-8")
    assert "salt_okunur" not in ozet
    assert "db_karsilastirma=esit" in ozet and "wal_karsilastirma=wal_yok" in ozet
    assert 'dosya_kimligi_siniri: "once kaydinda dev yok; boyut/inode/mtime_ns/ctime_ns karsilastirildi"' in ozet
    _, _, blok = _blok()
    assert "salt_okunur" not in blok
    assert "set +e" in blok and "set +o pipefail" in blok


def test_workflow_aciklamasi_yeni_senaryolari_icerir():
    satir = [l for l in YML.splitlines() if l.strip().startswith("description: hepsi")][0]
    assert "kimlik-v2" in satir and "durum-kontrol" in satir


# ---- 16:25 kabul ölçütleri ----

def _arac_dizini(tmp_path, haric=(), degistir=None, ps_bos=False):
    """Sahte systemctl/journalctl/systemd-cgls/ps ve diğer gerekli komutlar için PATH dizini."""
    degistir = degistir or {}
    b = tmp_path / ("araclar_" + str(len(list(tmp_path.iterdir()))))
    b.mkdir()
    icerikler = {"systemctl": SAHTE_SYSTEMCTL, "journalctl": SAHTE_JOURNALCTL, "systemd-cgls": SAHTE_CGLS,
                 "ps": SAHTE_PS}
    if ps_bos:
        icerikler["ps"] = "#!/bin/bash\nexit 0\n"
    icerikler.update(degistir)
    for ad, icerik in icerikler.items():
        if ad in haric:
            continue
        f = b / ad
        f.write_text(icerik, encoding="utf-8")
        f.chmod(0o755)
    for ad in ("bash", "awk", "grep", "sed", "cat", "ls", "stat", "du", "tail", "head", "date", "mktemp",
               "mkdir", "readlink", "python3", "free", "df", "uptime", "nproc", "tr", "sha256sum", "sort",
               "cut", "wc", "dirname", "basename", "env", "id", "find", "dmesg", "swapon"):
        if ad in haric or (b / ad).exists():
            continue
        kaynak = shutil.which(ad)
        if kaynak:
            (b / ad).symlink_to(kaynak)
    cg = tmp_path / "cgroup" / "dk-test" / "agroengine-pr-test-x.service"
    cg.mkdir(parents=True, exist_ok=True)
    (cg / "cgroup.procs").write_text("999999\n", encoding="utf-8")
    (tmp_path / "proc").mkdir(exist_ok=True)
    return b


def _kos(state, prod, tmp, tmp_path, araclar, durum="inactive", prod_app=None):
    env = dict(os.environ, REF="x", REPO_URL="x", SENARYO="durum-kontrol", DK_STATE=str(state),
               DK_PROD_STATE=str(prod), DK_PROD_APP=str(prod_app or KOK), TMPDIR=str(tmp), FAKE_DURUM=durum,
               DK_CGROUP_KOK=str(tmp_path / "cgroup"), DK_PROC_KOK=str(tmp_path / "proc"), PATH=str(araclar))
    p = subprocess.run(["/bin/bash", str(BETIK)], env=env, capture_output=True, text=True, timeout=120)
    kosular = [l[5:] for l in p.stdout.splitlines() if l.startswith("kosu=")]
    return p, (Path(kosular[-1]) if kosular else None)


def _json(cikti):
    return json.loads((cikti / "vps-test.json").read_text(encoding="utf-8"))


def _olculemeyen(cikti):
    return {x["alan"]: x["neden"] for x in _json(cikti)["olculemeyen_alanlar"]}


RED_SYSTEMCTL = """#!/bin/bash
echo "Failed to list units: Access denied" >&2
exit 1
"""
RED_JOURNALCTL = """#!/bin/bash
echo "Failed to open journal: Access denied" >&2
exit 1
"""


@pytest.mark.parametrize("durum", ["inactive", "failed"])
def test_kabul_1_2_birim_inactive_veya_failed_ise_rapor_olusur(tmp_path, durum):
    state, kosu, prod, tmp = _ortam(tmp_path)
    p, cikti = _kos(state, prod, tmp, tmp_path, _arac_dizini(tmp_path), durum)
    assert p.returncode == 0
    assert cikti is not None and (cikti / "vps-test.json").is_file()
    assert "kosu=" in p.stdout
    assert f"Active: {durum}" in (cikti / "11-birim-ayrinti.txt").read_text(encoding="utf-8")


def test_kabul_3_surec_olcum_sirasinda_biterse_olculemedi_yazilir(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    p, cikti = _kos(state, prod, tmp, tmp_path, _arac_dizini(tmp_path, ps_bos=True))
    assert p.returncode == 0 and cikti is not None
    ayrinti = (cikti / "11-birim-ayrinti.txt").read_text(encoding="utf-8")
    assert "olculemedi: ps pid 999999; neden=surec olcum sirasinda bitmis olabilir" in ayrinti
    assert "calisma_dizini=olculemedi (surec olcum sirasinda bitmis olabilir)" in ayrinti
    olc = _olculemeyen(cikti)
    assert "surec:agroengine-pr-test-x.service:999999" in olc
    assert "calisma_dizini:agroengine-pr-test-x.service:999999" in olc


@pytest.mark.parametrize("kip", ["komut_yok", "erisim_reddedildi"])
def test_kabul_4_systemctl_erisilemezse_olculemedi_ve_neden(tmp_path, kip):
    state, kosu, prod, tmp = _ortam(tmp_path)
    if kip == "komut_yok":
        araclar = _arac_dizini(tmp_path, haric=("systemctl",))
        beklenen = "systemctl komutu PATH icinde yok"
    else:
        araclar = _arac_dizini(tmp_path, degistir={"systemctl": RED_SYSTEMCTL})
        beklenen = "erisim reddedildi (cikis 1)"
    p, cikti = _kos(state, prod, tmp, tmp_path, araclar)
    assert p.returncode == 0 and cikti is not None
    birimler = (cikti / "10-birimler.txt").read_text(encoding="utf-8")
    assert "olculemedi: pr-test birim listesi; neden=" + beklenen in birimler
    olc = _olculemeyen(cikti)
    assert olc.get("systemctl") == beklenen
    assert olc.get("pr_test_birimleri") == beklenen
    servis = (cikti / "40-servisler.txt").read_text(encoding="utf-8")
    assert "olculemedi: uretim servisleri; neden=" + beklenen in servis
    assert "is-active=olculemedi" in servis


@pytest.mark.parametrize("kip", ["komut_yok", "erisim_reddedildi"])
def test_kabul_5_journalctl_erisilemezse_olculemedi_ve_neden(tmp_path, kip):
    state, kosu, prod, tmp = _ortam(tmp_path)
    if kip == "komut_yok":
        araclar = _arac_dizini(tmp_path, haric=("journalctl",))
        beklenen = "journalctl komutu PATH icinde yok"
    else:
        araclar = _arac_dizini(tmp_path, degistir={"journalctl": RED_JOURNALCTL})
        beklenen = "erisim reddedildi (cikis 1)"
    p, cikti = _kos(state, prod, tmp, tmp_path, araclar)
    assert p.returncode == 0 and cikti is not None
    ayrinti = (cikti / "11-birim-ayrinti.txt").read_text(encoding="utf-8")
    assert "olculemedi: journal agroengine-pr-test-x.service; neden=" + beklenen in ayrinti
    assert _olculemeyen(cikti).get("journal:agroengine-pr-test-x.service") == beklenen
    servis = (cikti / "40-servisler.txt").read_text(encoding="utf-8")
    assert "olculemedi: journal agroengine-cycle.service; neden=" + beklenen in servis


def test_kabul_6_publish_enabled_okunamazsa_olculemedi_ve_neden(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    araclar = _arac_dizini(tmp_path)
    sonuclar = {}
    # dosya yok
    app = _prod_app(tmp_path / "a", None) if (tmp_path / "a").mkdir() is None else None
    _, c = _kos(state, prod, tmp, tmp_path, araclar, prod_app=app)
    sonuclar["yok"] = _json(c)
    # izin yok
    (tmp_path / "b").mkdir()
    app2 = _prod_app(tmp_path / "b", '{"publish_enabled": false}')
    hedef = app2 / "config" / "research.json"
    hedef.chmod(0)
    try:
        _, c = _kos(state, prod, tmp, tmp_path, araclar, prod_app=app2)
        sonuclar["izin"] = _json(c)
    finally:
        hedef.chmod(0o644)
    # ayrıştırılamadı
    (tmp_path / "c").mkdir()
    app3 = _prod_app(tmp_path / "c", "{bozuk")
    _, c = _kos(state, prod, tmp, tmp_path, araclar, prod_app=app3)
    sonuclar["bozuk"] = _json(c)
    assert sonuclar["yok"]["publish_enabled"] == "olculemedi" and sonuclar["yok"]["publish_enabled_neden"] == "dosya yok"
    if os.geteuid() != 0:
        assert sonuclar["izin"]["publish_enabled"] == "olculemedi" and sonuclar["izin"]["publish_enabled_neden"] == "izin yok"
    assert sonuclar["bozuk"]["publish_enabled"] == "olculemedi"
    assert sonuclar["bozuk"]["publish_enabled_neden"].startswith("ayristirilamadi")
    for d in sonuclar.values():
        if d["publish_enabled"] == "olculemedi":
            assert any(x["alan"] == "publish_enabled" and x["neden"] == d["publish_enabled_neden"]
                       for x in d["olculemeyen_alanlar"])


def test_kabul_7_once_sha_kaydi_yoksa_karsilastirilamadi(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _, cikti = _kos(state, prod, tmp, tmp_path, _arac_dizini(tmp_path))
    d = _json(cikti)
    assert d["db_wal_karsilastirma"] == {"db": "karsilastirilamadi", "wal": "karsilastirilamadi"}
    olc = _olculemeyen(cikti)
    assert "db_karsilastirma" in olc and "wal_karsilastirma" in olc


def test_kabul_8_tmp_yazimi_raporda_acikca_belirtilir(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    _, cikti = _kos(state, prod, tmp, tmp_path, _arac_dizini(tmp_path))
    d = _json(cikti)
    assert d["gecici_yazma"] == str(cikti.parent)
    assert "/tmp" in d["gecici_yazma_aciklama"]
    ozet = (cikti / "00-ozet.txt").read_text(encoding="utf-8")
    assert "gecici_yazma=" in ozet and "/tmp altinda gecici dizin" in ozet
    assert "yalniz /tmp altinda gecici dizin olusturur" in ozet


def test_kabul_9_sir_tespit_edilirse_ham_cikti_yuklenmez(tmp_path):
    state, kosu, prod, tmp = _ortam(tmp_path)
    (kosu / "python.log").write_text("password=cokgizli\n", encoding="utf-8")
    bozuk = tmp_path / "bozuk.sh"
    s = KAYNAK.replace("        metin = kalip.sub(d, metin)\n", "        pass  # maskeleme bilerek devre disi\n", 1)
    assert s != KAYNAK
    bozuk.write_text(s, encoding="utf-8")
    cikti, _ = _calistir(bozuk, state, prod, tmp)
    adlar = sorted(x.name for x in cikti.iterdir())
    assert "MASKELEME_BASARISIZ.txt" in adlar and "21-kosu-88032ff.txt" not in adlar
    assert "cokgizli" not in "".join(x.read_text(encoding="utf-8") for x in cikti.iterdir())
