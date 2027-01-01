"""Yerel model: yalnız ücretli sağlayıcılar kapalıyken yazar, dışarı istek atmaz, kurulumu sabit sürümle yapılır (ağ ve model yok)."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import threading

import pytest

from app import model_draft as md, model_router as mr, yerel_model as ym
from app.engine_registry import LAYERS

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sunucu(monkeypatch):
    istekler, cevap = [], {"metin": '{"x": 1}', "bitis": "stop"}

    class Yanit(BaseHTTPRequestHandler):
        def _yaz(self, o):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(json.dumps(o).encode())

        def do_GET(self):
            self._yaz({"status": "ok"})

        def do_POST(self):
            istekler.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            if cevap.get("kod"):
                self.send_response(cevap["kod"])
                self.end_headers()
                self.wfile.write(b'{"error": {"message": "request exceeds the available context size"}}')
                return
            self._yaz({"choices": [{"message": {"content": cevap["metin"]}, "finish_reason": cevap["bitis"]}]})

        def log_message(self, *a):
            pass
    s = HTTPServer(("127.0.0.1", 0), Yanit)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    monkeypatch.setattr(ym, "ADRES", f"http://127.0.0.1:{s.server_port}")
    yield istekler, cevap
    s.shutdown()
    s.server_close()


def test_yonlendirici_yerel_modeli_yalniz_istenince_cagirir(sunucu, monkeypatch):
    istekler, cevap = sunucu
    monkeypatch.setattr(mr, "cooling", lambda ad, now=None: None)
    for ad in ("DEEPSEEK_API_KEY", "NANOGPT_API_KEY", "MODEL_PROVIDER", "YEREL_MODEL", "MODEL_USAGE_DB"):
        monkeypatch.delenv(ad, raising=False)
    monkeypatch.setenv("MODEL_ORDER", "yerel")
    assert mr.order() == [], "bayrak yoksa sırada yok"
    monkeypatch.setenv("YEREL_MODEL", "1")
    assert mr.order() == ["yerel"] and "yerel" not in mr.BILLABLE
    assert mr.route({"a": 1}, system="kural", validate=lambda m: True) == '{"x": 1}' and mr.last_provider() == "yerel"
    assert istekler[0]["messages"][0]["content"] == "kural" and istekler[0]["chat_template_kwargs"] == {"enable_thinking": False}
    cevap["bitis"] = "length"
    with pytest.raises(RuntimeError, match="sınırında kesildi"):
        ym.sor("{}")
    cevap.update(bitis="stop", metin="düz yazı")
    with pytest.raises(RuntimeError, match="geçersiz JSON"):
        ym.sor("{}")
    cevap["kod"] = 400
    with pytest.raises(RuntimeError, match="HTTP 400.*context size"):
        ym.sor("{}")


def test_ucretli_saglayici_acikken_devreye_girmez(sunucu, monkeypatch):
    bekleyen, bakiye = {"nanogpt"}, {"usd": 1.95}
    monkeypatch.setattr(mr, "order", lambda env=None: ["nanogpt", "deepseek"])
    monkeypatch.setattr(mr, "cooling", lambda ad, now=None: ("sonra", "HTTP 402") if ad in bekleyen else None)
    monkeypatch.setattr(md, "deepseek_balance", lambda key, get=None: bakiye["usd"])
    monkeypatch.delenv("DEEPSEEK_MIN_BALANCE_USD", raising=False)
    assert ym.gerek() and ym.main(["--gerek"]) == 0, "24 Aralık 2026: paket dolu, bakiye 1,95 USD"
    bakiye["usd"] = 5.0
    assert not ym.gerek() and ym.main(["--gerek"]) == 3
    bakiye["usd"] = 1.0
    bekleyen.clear()
    assert not ym.gerek(), "paket açılınca sıra ona döner"
    bekleyen.add("nanogpt")
    monkeypatch.setattr(ym, "ADRES", "http://127.0.0.1:9")
    assert not ym.gerek(), "model kurulu değilse döngü eskisi gibi sürer"


def test_kurulum_sabit_surum_ve_saglama_ister(tmp_path):
    betik = (ROOT / "scripts/server/yerel_model_kur.sh").read_text(encoding="utf-8")
    assert len(re.findall(r"^\w*_SHA=[0-9a-f]{64}\b", betik, re.M)) == 3 and "/resolve/main/" not in betik
    b = tmp_path / "bin"
    b.mkdir()
    (b / "curl").write_text('#!/bin/bash\nwhile [ $# -gt 0 ]; do [ "$1" = -o ] && echo bozuk > "$2"; shift; done\n')
    (b / "df").write_text("#!/bin/bash\nprintf 'Avail\\n200G\\n'\n")
    for ad in ("curl", "df"):
        (b / ad).chmod(0o755)
    k = tmp_path / "model"
    s = subprocess.run(["bash", str(ROOT / "scripts/server/yerel_model_kur.sh"), str(k)], env={**os.environ, "PATH": f"{b}:{os.environ['PATH']}"}, capture_output=True, text=True, timeout=60)
    assert s.returncode != 0 and "sağlama tutmadı" in s.stdout and list(k.iterdir()) == []


def test_servis_disariya_kapali_ve_dongu_baglantisi():
    birim = (ROOT / "deploy/systemd/agroengine-yerel-model.service").read_text(encoding="utf-8")
    assert "--host 127.0.0.1" in birim and "IPAddressDeny=any" in birim and "EnvironmentFile" not in birim, "anahtarlar modele geçmez"
    assert " --cache-ram 0 " in birim and "MemorySwapMax=0" in birim, "eski istekler 8 GB'a kadar bellekte birikmesin, takas dolmasın"
    assert "OOMScoreAdjust=800" in birim and "InaccessiblePaths=-/etc/agroengine" in birim
    kur = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    assert "systemd-run --unit=agroengine-yerel-kur" in kur and "yerel model kurulumu başlatılamadı; döngü modelsiz sürer" in kur
    assert (ROOT / "deploy/server/yerel-model-enabled").read_text(encoding="utf-8").startswith("Editör kararı")
    dongu = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert dongu.count("if yerel_gerek; then") == 2 and dongu.index("yerel_gerek() {") < dongu.index("periyot talep_masasi")
    assert ym.V2_KATMAN in LAYERS


@pytest.mark.parametrize("cikis, yazi, cozum, kisa", [(0, "yerel 1 5400 --en-cok 3 --butce-sn 3600 --isci 1", "2700 --en-cok 1 --butce-sn 1500 --isci 1", "1800 MODEL_ORDER=yerel YEREL_MODEL=1"),
                                                      (3, "nanogpt,deepseek  800", "800", "300")])
def test_dongu_secimi_kabukta(tmp_path, cikis, yazi, cozum, kisa):
    """cycle.sh içindeki seçim satırları gerçek kabukta, sahte `python` ile çalıştırılır."""
    dongu = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    bir = dongu[dongu.index('YAZI_SIRASI="${YAZI_SIRASI'):dongu.index("# Talep masası (22 Aralık 2026; her")]
    iki = dongu[dongu.index("COZUM_YEREL=()"):dongu.index("# Çözüm üretici (22 Aralık 2026 editör")]
    py = tmp_path / "py"
    py.write_text(f"#!/bin/sh\nexit {cikis}\n")
    py.chmod(0o755)
    son = ('\necho $YAZI_SIRASI "$YEREL_BAYRAK" "$YAZI_SURE" "${YAZI_YEREL[@]}"\necho "$COZUM_SURE" "${COZUM_YEREL[@]}"\necho "$KISA_SURE" "${KISA_ORTAM[@]}"\n')
    s = subprocess.run(["bash", "-c", f"set -uo pipefail\nPY={py} OUT={tmp_path} RUN={tmp_path}\n" + bir + iki + son], capture_output=True, text=True, timeout=30,
                       env={"PATH": os.environ["PATH"]})
    assert s.returncode == 0 and s.stdout.splitlines() == [yazi, cozum, kisa], s.stderr


@pytest.mark.skipif(shutil.which("perl") is None, reason="perl yok")
def test_otomatik_guncelleme_donguyu_yeniden_baslatmaz():
    """needrestart ayarı gerçek perl ile okunur: döngü ve model korunur, diğer servisler güncellemeden sonra yenilenir."""
    betik = """our %nrconf = (override_rc => {qr(^dbus) => 0}); open(my $f, '<', $ARGV[0]) or die; local $/; my $m = <$f>; eval $m; die $@ if $@;
    for my $u (@ARGV[1..$#ARGV]) { my $s = 1; for my $re (keys %{$nrconf{override_rc}}) { $s = $nrconf{override_rc}{$re} if $u =~ /$re/; } print "$s"; }"""
    birimler = [f"agroengine-{a}.service" for a in ("cycle", "yerel-model", "bekleyen-kurulum", "yerel-kur", "panel", "watch")] + ["ssh.service"]
    s = subprocess.run(["perl", "-e", betik, str(ROOT / "deploy/needrestart/agroengine.conf"), *birimler], capture_output=True, text=True, timeout=30)
    assert s.returncode == 0 and s.stdout == "0000111", s.stderr
    kur = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    assert "deploy/needrestart/agroengine.conf /etc/needrestart/conf.d/agroengine.conf" in kur


def test_kurulum_paket_kilidini_bekler():
    """25 Aralık 2026: otomatik güncelleme kilidi bırakmadan başlayan bekleyen kurulum düştü, v0.7.24 kurulamadı."""
    kur = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    satirlar = [x for x in kur.splitlines() if re.search(r"^\s*apt-get .*\b(install|upgrade)\b", x)]
    assert len(satirlar) >= 6 and all("-o DPkg::Lock::Timeout=600 " in x for x in satirlar)


@pytest.mark.parametrize("cikis, beklenen", [
    (0, ["1800 MODEL_ORDER=yerel YEREL_MODEL=1", "2400 MODEL_ORDER=yerel YEREL_MODEL=1", "2400 1 MODEL_ORDER=yerel YEREL_MODEL=1"]),
    (3, ["600", "800", "900 5"]),
])
def test_kota_dolunca_bekci_havuz_yenilik_yerel_modele_gecer(tmp_path, cikis, beklenen):
    """1 Ocak 2027: DeepSeek taban altında ve NanoGPT haftalık sınırı doluyken bilgi bekçisi, araştırma havuzu ve yenilik takibi
    de yerel modele geçer; ücretli sağlayıcı açıkken süreler ve işçi sayısı eskisi gibi kalır."""
    dongu = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    bir = dongu[dongu.index('YAZI_SIRASI="${YAZI_SIRASI'):dongu.index("# Talep masası (22 Aralık 2026; her")]
    satirlar = [x for x in dongu.splitlines() if x.startswith(("step bilgi_bekcisi ", "step arastirma_havuzu ", "step yenilik_takibi "))]
    assert len(satirlar) == 3 and all('"${KISA_ORTAM[@]}"' in x for x in satirlar), satirlar
    assert '--isci "$YENILIK_ISCI"' in dongu
    py = tmp_path / "py"
    py.write_text(f"#!/bin/sh\nexit {cikis}\n")
    py.chmod(0o755)
    son = ('\necho "$BEKCI_SURE" "${KISA_ORTAM[@]}"\necho "$HAVUZ_SURE" "${KISA_ORTAM[@]}"\n'
           'echo "$YENILIK_SURE" "$YENILIK_ISCI" "${KISA_ORTAM[@]}"\n')
    s = subprocess.run(["bash", "-c", f"set -uo pipefail\nPY={py} OUT={tmp_path} RUN={tmp_path}\n" + bir + son],
                       capture_output=True, text=True, timeout=30, env={"PATH": os.environ["PATH"]})
    assert s.returncode == 0, s.stderr
    assert [" ".join(x.split()) for x in s.stdout.splitlines()] == beklenen, s.stdout
