"""Son denetçi: yerel model okur, itirazını hakem kaynağa bakarak teyit eder; teyitsiz itiraz yazıyı geri çevirmez (ağ ve model yok)."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from app import cozum_uretici, makale, motor_bekcisi, motor_sayim, panel_besleme as pb, server_sync, son_denetci as sd, yerel_model as ym
from app.analysis_queue import Queue
from app.engine_registry import LAYERS
from tests.ornek_yazi import UYGUN, yazi

ROOT = Path(__file__).resolve().parents[1]
KAYNAK = [{"no": 1, "tur": "ana araştırma", "baslik": "Drip irrigation in cotton", "yil": 2026, "metin": "Water use fell by 38 percent.", "kaynak": "https://doi.org/10.1/a"},
          {"no": 2, "tur": "Türkiye üretimi", "baslik": "TÜİK pamuk", "yil": 2025, "metin": "Şanlıurfa yüzde 42.", "kaynak": "https://data.tuik.gov.tr"}]
EK_CUMLE = "Toprak nemi her parselde aynı düzeyde ölçüldü."


@pytest.fixture
def kurulu(tmp_path, monkeypatch):
    k = tmp_path / "yerel-model"
    k.mkdir()
    (k / "hazir").write_text("x")
    monkeypatch.setenv(ym.KLASOR, str(k))
    return k


def _kuyruk(tmp_path, n=1, tur="yazi", saat=None):
    db = tmp_path / "research.duckdb"
    q = Queue.load(db, **({"clock": lambda: saat} if saat else {}))
    y = makale.coz(json.dumps(yazi(ek=EK_CUMLE)))
    for i in range(n):
        ek = {"ek": {"cozumleme": {"proje": "deneme"}}} if tur == "cozum" else {}
        q.done(tur, f"konu|{i}", "g1", makale.sonuc_kaydi({"yazi": y, "denetim": {**UYGUN, "writer": "deepseek", "bagimsiz": False}, "tur": 1}, KAYNAK,
                                                          {"plan": "arastirma", "notlar": {}, **ek}, kategori="Araştırma yazısı"))
    q.save()
    return db


def _model(verdict="uygun", issues=(), cumleler=()):
    cagri = []

    def sor(yuk, system):
        cagri.append(yuk)
        return json.dumps({"verdict": verdict, "issues": list(issues), "sentences": list(cumleler)}, ensure_ascii=False)

    @contextmanager
    def ac():
        yield sor
    return ac, cagri


def _hakem(*kararlar):
    cagri = []

    def rota(yuk, system=None, validate=None, **ek):
        cagri.append((yuk, ek))
        metin = json.dumps({"kararlar": [{"no": i, "hakli": h, "neden": "kaynağa bakıldı", "cumle": c} for i, (h, c) in enumerate(kararlar, 1)]}, ensure_ascii=False)
        assert validate(metin)
        return metin
    return rota, cagri


def _gorev(db, tur="yazi"):
    return Queue.load(db).get(tur, "konu|0")


def test_itirazsiz_yazi_hakeme_gitmez_ve_kopya_silinir(tmp_path, kurulu):
    db = _kuyruk(tmp_path)
    once = _gorev(db)["result"]
    ac, okunan = _model()
    r = sd.calistir(tmp_path / "out", db, ac=ac, rota=lambda *a, **k: pytest.fail("itiraz yokken hakem çağrıldı"))
    s = _gorev(db)["result"]
    assert r["sonuc"] == {"uygun": 1} and r["bekleyen"] == 0 and len(okunan) == 1 and r["publish_enabled"] is False
    assert sd.GIRDI in once and sd.GIRDI not in s and s["son_denetim"]["karar"] == "uygun" and s["govde"] == once["govde"]
    assert json.loads((tmp_path / "out/son-denetci.json").read_text())["okunan"] == 1
    assert sd.calistir(None, db, ac=ac)["aday"] == 0, "okunan yazı ikinci kez okunmaz"


def test_teyit_edilmeyen_itiraz_yaziyi_geri_cevirmez_editore_yazilir(tmp_path, kurulu):
    db = _kuyruk(tmp_path)
    ac, _ = _model("düzeltilmeli", ["Yuvarlama hatalı"], [EK_CUMLE])
    rota, sorulan = _hakem((False, ""))
    assert sd.calistir(None, db, ac=ac, rota=rota)["sonuc"] == {"itiraz teyit edilmedi": 1}
    g = _gorev(db)
    assert g["status"] == "done" and EK_CUMLE in g["result"]["govde"] and sorulan[0][0]["objections"] == [{"no": 1, "text": "Yuvarlama hatalı"}]
    not_ = pb.yazi_icerigi("konu|0", "g1", g["result"], "2026-12-23")["source_verification_note"]
    assert "itiraz teyit edilmedi" in not_ and "Yuvarlama hatalı" in not_


def test_teyit_edilen_hata_tek_cumleyse_yazidan_cikar(tmp_path, kurulu):
    db = _kuyruk(tmp_path)
    ac, _ = _model("düzeltilmeli", ["Kaynakta yok"], [EK_CUMLE])
    rota, _ = _hakem((True, EK_CUMLE))
    assert sd.calistir(None, db, ac=ac, rota=rota)["sonuc"] == {"hatalı cümle çıkarıldı": 1}
    g = _gorev(db)
    assert g["status"] == "done" and EK_CUMLE not in g["result"]["govde"] and len(g["result"]["cikarilan_cumleler"]) == 1
    assert g["result"]["govde"].count("Kaynaklar\n") == 1 and g["result"]["son_denetim"]["teyit"]


@pytest.mark.parametrize("tur", ["yazi", "cozum"])
def test_cumlesi_bulunamayan_hata_yazara_doner(tmp_path, kurulu, tur):
    db = _kuyruk(tmp_path, tur=tur)
    ac, _ = _model("düzeltilmeli", ["Sonuç yanlış parsele bağlandı"])
    rota, _ = _hakem((True, "Bu cümle yazıda hiç geçmiyor ve bulunamaz."))
    assert sd.calistir(None, db, ac=ac, rota=rota)["sonuc"] == {"yazara döndü": 1}
    g = _gorev(db, tur)
    kalan = makale.kalan_yazi(g, "g1")
    assert g["status"] == "pending" and "parsele" in kalan["duzeltmeler"][0] and kalan["kaynaklar"] == KAYNAK and kalan["yazar"] == "deepseek"
    assert ("cozumleme" in kalan) is (tur == "cozum")
    assert pb.adaylar(db) == [], "düzeltilmeyi bekleyen yazı panele girmez"


def test_yazara_donen_duzeltme_istegi_kaybolmaz(tmp_path, kurulu):
    db = _kuyruk(tmp_path)
    q = Queue.load(db)
    q.done("yazi", "konu|0", "g1", {**q.get("yazi", "konu|0")["result"], "temel_girdi": "t1"})
    q.save()
    ac, _ = _model("düzeltilmeli", ["Sonuç yanlış parsele bağlandı"])
    rota, _ = _hakem((True, "Bu cümle yazıda hiç geçmiyor ve bulunamaz."))
    sd.calistir(None, db, ac=ac, rota=rota)
    assert _gorev(db)["result"]["temel_girdi"] == "t1" and _gorev(db)["result"]["kalan"]


def test_cumle_cikinca_son_kapidan_gecmeyen_yazi_yazara_doner(tmp_path, kurulu, monkeypatch):
    """Çıkarılan cümle yazıyı kopuk ya da sayısız bıraktıysa yazı editöre gitmez (makale.teslim)."""
    def geri(cikti, bitis=None):
        raise makale.YaziReddi({"yazi": cikti["yazi"], "duzeltmeler": ["Yazıda ölçülmüş hiçbir sayı kalmadı"]})
    monkeypatch.setattr(makale, "teslim", geri)
    ac, _ = _model("düzeltilmeli", ["Kaynakta yok"], [EK_CUMLE])
    rota, _ = _hakem((True, EK_CUMLE))
    assert sd.calistir(None, _kuyruk(tmp_path), ac=ac, rota=rota)["sonuc"] == {"yazara döndü": 1}


def test_cevap_alinamazsa_yazi_bekler_iki_hatada_durur(tmp_path, kurulu):
    db = _kuyruk(tmp_path, 4)

    @contextmanager
    def bozuk():
        def sor(yuk, system):
            raise RuntimeError("yerel model: TimeoutError")
        yield sor
    r = sd.calistir(None, db, ac=bozuk)
    assert (r["durum"], r["denenen"], r["okunan"], r["bekleyen"], len(r["hatalar"])) == ("yerel model cevap vermedi", 2, 0, 4, 2)
    assert sd.GIRDI in _gorev(db)["result"]


def test_eksik_hakem_karari_itirazi_dusurmez():
    ac, _ = _model("düzeltilmeli", ["bir", "iki"])
    with ac() as sor, pytest.raises(RuntimeError, match="hakem"):
        sd.incele("metin", [], None, sor, lambda *a: json.dumps({"kararlar": [{"no": 1, "hakli": False}]}))


def test_panel_kisa_sure_bekler_sonra_yaziyi_bekletmez(tmp_path, kurulu):
    db = _kuyruk(tmp_path)
    assert pb.adaylar(db) == [], "son denetimi bekleyen yazı panele girmez"
    eski = tmp_path / "eski"
    eski.mkdir()
    simdi = datetime(2026, 12, 25, 12)
    db = _kuyruk(eski, saat=simdi - timedelta(hours=makale.BEKLEME_SAAT + 1))
    r = sd.calistir(None, db, ac=lambda: pytest.fail("süresi dolan yazı için model açılmaz"), simdi=simdi)
    s = _gorev(db)["result"]
    assert r["suresi_dolan"] == 1 and s["son_denetim"]["karar"] == "yapılmadı" and sd.GIRDI not in s
    assert "son denetimi yapılamadı" in pb.adaylar(db)[0]["source_verification_note"]


def test_model_kurulu_degilse_hicbir_sey_degismez(tmp_path, monkeypatch):
    monkeypatch.setenv(ym.KLASOR, str(tmp_path / "yok"))
    db = _kuyruk(tmp_path)
    assert sd.GIRDI not in _gorev(db)["result"] and len(pb.adaylar(db)) == 1
    assert sd.calistir(None, db)["durum"] == "bekleyen yazı yok"
    with pytest.raises(RuntimeError, match="kurulu değil"), ym.ac():
        pass


SAHTE = """#!{py}
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
open({iz!r}, "w").write(json.dumps([sys.argv[1:], sorted(os.environ)]))
class H(BaseHTTPRequestHandler):
    def _y(self, d):
        self.send_response(200); self.end_headers(); self.wfile.write(json.dumps(d).encode())
    def do_GET(self): self._y({{}})
    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"])); self._y({{"choices": [{{"message": {{"content": "tamam"}}}}]}})
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", int(sys.argv[sys.argv.index("--port") + 1])), H).serve_forever()
"""


def _sahte_sunucu(k, metin):
    (k / "llama").mkdir()
    y = k / "llama" / "llama-server"
    y.write_text(metin)
    y.chmod(0o755)


def test_model_yalniz_is_sirasinda_acik_ve_anahtarlari_gormez(kurulu, monkeypatch):
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        monkeypatch.setattr(ym, "PORT", s.getsockname()[1])
    monkeypatch.setenv("DEEPSEEK_API_KEY", "gizli")
    _sahte_sunucu(kurulu, SAHTE.format(py=sys.executable, iz=str(kurulu / "iz.json")))
    with ym.ac() as sor:
        assert sor({"a": 1}, "yönerge") == "tamam"
        with pytest.raises(RuntimeError, match="kapısı dolu"), ym.ac():
            pass
    assert not ym._hazir_mi(), "iş bitince model kapanır"
    arg, ortam = json.loads((kurulu / "iz.json").read_text())
    assert arg[arg.index("--host") + 1] == "127.0.0.1" and "DEEPSEEK_API_KEY" not in ortam


def test_acilmayan_model_raporlanir(tmp_path, kurulu, monkeypatch):
    monkeypatch.setattr(ym, "PORT", 1)
    _sahte_sunucu(kurulu, "#!/bin/sh\necho 'bellek yetmedi'\nexit 3\n")
    r = sd.calistir(None, _kuyruk(tmp_path))
    assert r["durum"] == "yerel model açılmadı" and "bellek yetmedi" in r["hatalar"][0] and r["bekleyen"] == 1


def test_kurulum_sabit_surum_ve_saglama_ister(tmp_path):
    betik = (ROOT / "scripts/server/yerel_model_kur.sh").read_text(encoding="utf-8")
    assert len([x for x in betik.splitlines() if "_SHA=" in x and len(x.split("=")[1]) == 64]) == 2 and "/resolve/main/" not in betik
    b = tmp_path / "bin"
    b.mkdir()
    (b / "curl").write_text('#!/bin/bash\nwhile [ $# -gt 0 ]; do [ "$1" = -o ] && echo bozuk > "$2"; shift; done\n')
    (b / "curl").chmod(0o755)
    (b / "df").write_text("#!/bin/bash\nprintf 'Avail\\n200G\\n'\n")
    (b / "df").chmod(0o755)
    k = tmp_path / "model"
    s = subprocess.run(["bash", str(ROOT / "scripts/server/yerel_model_kur.sh"), str(k)], env={**os.environ, "PATH": f"{b}:{os.environ['PATH']}"}, capture_output=True, text=True, timeout=60)
    assert s.returncode != 0 and "sağlama tutmadı" in s.stdout and list(k.iterdir()) == []


def test_dongu_ve_kurulum_baglantisi():
    dongu = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert dongu.index("step yazi_masasi") < dongu.index("step son_denetci") < dongu.index("step analysis_queue")
    kur = (ROOT / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    assert (ROOT / "deploy/server/yerel-model-enabled").read_text(encoding="utf-8").startswith("Editör kararı")
    assert "systemd-run --unit=agroengine-yerel-model" in kur and "yerel_model_kur.sh || echo" in kur, "indirme kurulumu bekletmez ve durdurmaz"
    assert {sd.V2_KATMAN, ym.V2_KATMAN} <= set(LAYERS)
    assert "son_denetci" in motor_sayim.ADIM_ADI and motor_bekcisi.URETIM["son_denetci"][0] == "son-denetci.json"
    assert "son-denetci.json" in Path(server_sync.__file__).read_text(encoding="utf-8")


def test_cozum_yazisi_duzeltilebilsin_diye_cozumlemeyi_tasir(kurulu, monkeypatch):
    monkeypatch.setattr(cozum_uretici, "notlar", lambda sorun, y: {"n": 1})
    y = {"cozumler": [], "bilinmeyenler": [], **{k: [] for k in cozum_uretici.LISTELER}}
    s = cozum_uretici.sonuc_kaydi({"id": "s1"}, {"cozumleme": y, "kaynaklar": KAYNAK, "yazi": makale.coz(json.dumps(yazi("sorun"))), "denetim": UYGUN, "tur": 1}, "202612")
    assert s[makale.SON_DENETIM]["plan"] == "sorun" and s[makale.SON_DENETIM]["ek"] == {"cozumleme": y}
