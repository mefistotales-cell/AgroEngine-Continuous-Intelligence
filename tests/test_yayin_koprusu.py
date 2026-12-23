"""Yayın köprüsü: yalnız onaylı yazı, yalnız taslak istek; kapalıyken hiçbir istek yok."""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path
import urllib.error

import pytest

from app import panel_rbac, yayin_koprusu as yk

KOK = Path(__file__).resolve().parents[1]
ACIK = {"PUBLISH_BRIDGE": "on", "SITE_TASLAK_TOKEN": "gizli-deger"}
METIN = ("Tarla kurudu. Üretici suyu geç verdi.\n\nDamla sulama suyu azalttı.\n\nKaynaklar\n"
         "1. Drip irrigation and yield, Field Crops, 2024. https://doi.org/10.1/x\n2. Su raporu. https://www.fao.org/a")


@pytest.fixture(autouse=True)
def _panel(tmp_path, monkeypatch):
    monkeypatch.setenv("PANEL_RBAC_DB", str(tmp_path / "panel.sqlite3"))


def _ekle(n, durum="onaylandi", metin=METIN, baslik="Şeftali ağacı neden kuruyor?", otomatik=True, onay=True):
    kimlik = f"oto_{n:020x}"
    with panel_rbac.rbac_db() as con:
        con.execute("CREATE TABLE IF NOT EXISTS otomatik_besleme (icerik_id TEXT PRIMARY KEY)")
        sutun = {r["name"]: r for r in con.execute("PRAGMA table_info(contents)")}
        deger = {"id": kimlik, "title": baslik, "summary": metin, "status": durum}
        for ad, r in sutun.items():
            if ad not in deger and r["notnull"] and r["dflt_value"] is None:
                deger[ad] = "2026-12-23T10:00:00+00:00" if ad.endswith("_at") else 0 if "INT" in r["type"] else "x"
        con.commit()
        con.execute("PRAGMA foreign_keys = OFF")
        con.execute(f"INSERT INTO contents ({', '.join(deger)}) VALUES ({', '.join('?' * len(deger))})", list(deger.values()))
        if otomatik:
            con.execute("INSERT INTO otomatik_besleme (icerik_id) VALUES (?)", (kimlik,))
        if onay:
            a = {r["name"]: r for r in con.execute("PRAGMA table_info(audit_log)")}
            d = {"content_id": kimlik, "action_type": "content_approve", "created_at": f"2026-12-23T11:{n:02d}:00+00:00"}
            for ad, r in a.items():
                if ad not in d and r["notnull"] and r["dflt_value"] is None and not r["pk"]:
                    d[ad] = "x"
            if a.get("id") and "INT" not in a["id"]["type"]:
                d["id"] = f"a{n}"
            con.execute(f"INSERT INTO audit_log ({', '.join(d)}) VALUES ({', '.join('?' * len(d))})", list(d.values()))
    return kimlik


def _durum(kimlik, durum):
    with panel_rbac.rbac_db() as con:
        con.execute("UPDATE contents SET status = ? WHERE id = ?", (durum, kimlik))


def test_yazinin_yeri_ulkesidir_degismesi_acik_taslagi_yeniden_yazdirmaz():
    yazi = {"title": "Buğdayda pas", "summary": METIN}
    yer = lambda ulke: yk.yazi_kaydi({**yazi, "country": ulke}, "2026-12-23")["yer"]
    assert (yer("CZ"), yer("Mısır"), yer("")) == ("Çekya", "Mısır", "Uluslararası")


class Sahte:
    """Site deposunun küçük kopyası; izin denetimi gerçek sınıfta kalır."""

    def __init__(self):
        self.dosya, self.dal, self.istek, self.kayit = {}, set(), [], []
        self.gh = yk.GitHub("gizli-deger", ac=self.ac)

    def ac(self, r, timeout):
        yol, g = r.full_url.removeprefix(yk.KOK), json.loads(r.data) if r.data else None
        self.kayit.append((r.method, yol, g))
        y = self.yanit(r.method, yol, g)
        if isinstance(y, int):
            raise urllib.error.HTTPError(r.full_url, y, "gizli-deger", {}, io.BytesIO(b"gizli-deger"))
        return io.BytesIO(json.dumps(y).encode())

    def yanit(self, m, yol, g):
        if m == "GET" and yol.startswith("/pulls"):
            return [i for i in self.istek if yol.endswith(":" + i["dal"])]
        if m == "GET" and yol.startswith("/git/ref"):
            return {"object": {"sha": "a" * 40}}
        if yol == "/git/refs":
            if g["ref"] in self.dal:
                return 422
            self.dal.add(g["ref"])
            return {}
        if m == "GET":
            return {"sha": "b"} if yol.split("?")[0] in self.dosya else 404
        if m == "PUT":
            self.dosya[yol] = json.loads(base64.b64decode(g["content"]))
            return {}
        if m == "POST":
            self.istek.append({"number": len(self.istek) + 1, "state": "open", "merged_at": None, "dal": g["head"], **{k: g[k] for k in ("draft", "body", "title", "base")}})
            return self.istek[-1]
        self.istek[int(yol.rsplit("/", 1)[1]) - 1].update(g)
        return {"state": "closed"}

    def yazan(self):
        return [k for k in self.kayit if k[0] != "GET"]


def test_kapaliyken_hic_istek_yok(tmp_path):
    _ekle(1)
    s = Sahte()
    for ortam in ({}, {"PUBLISH_BRIDGE": "off", "SITE_TASLAK_TOKEN": "x"}, {"SITE_TASLAK_TOKEN": "x"}):
        r = yk.calistir(tmp_path / "d.json", ortam, s.gh)
        assert not r["acik"] and r["bekleyen"] == 1
    assert not yk.calistir(tmp_path / "d.json", {"PUBLISH_BRIDGE": "on"})["acik"], "anahtar yoksa kapalı"
    assert not s.kayit and not (tmp_path / "d.json").exists()


def test_yalniz_onayli_otomatik_yazi_bir_kez_taslak_gider(tmp_path):
    a = _ekle(1)
    _ekle(2, durum="onay_bekliyor", onay=False)
    _ekle(3, durum="duzeltme_istendi")
    _ekle(4, otomatik=False)
    _ekle(5, metin="Kaynakçası olmayan yazı.")
    s = Sahte()
    r = yk.calistir(tmp_path / "d.json", ACIK, s.gh)
    assert (r["onayli"], r["gonderilen"], r["eksik"], r["hata"], r["publish_enabled"]) == (2, 1, 1, 0, False)
    (i,), ((yol, d),) = s.istek, s.dosya.items()
    assert i["draft"] is True and i["base"] == "main" and i["dal"] == f"agroengine/{a}"
    assert yol == f"/contents/taslaklar/{a.replace('_', '-')}.json"
    y = d["yazilar"][0]
    assert y["baslik"] == "Şeftali ağacı neden kuruyor?" and y["id"].endswith("-seftali-agaci-neden-kuruyor")
    assert y["govde"] == ["Tarla kurudu. Üretici suyu geç verdi.", "Damla sulama suyu azalttı."]
    assert y["kaynaklar"] == [{"ad": "Drip irrigation and yield, Field Crops, 2024", "url": "https://doi.org/10.1/x"},
                              {"ad": "Su raporu", "url": "https://www.fao.org/a"}]
    once = len(s.yazan())
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["gonderilen"] == 0
    assert len(s.yazan()) == once, "değişmeyen yazı için ikinci yazım yok"
    (tmp_path / "d.json").unlink()  # durum dosyası kaybolsa da ikinci istek açılmaz
    yk.calistir(tmp_path / "d.json", ACIK, s.gh)
    assert len(s.istek) == 1


def test_onay_geri_alininca_kapanir_editorun_kapattigi_acilmaz(tmp_path):
    a, b = _ekle(1), _ekle(2, baslik="İkinci yazı")
    s = Sahte()
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["gonderilen"] == 2
    _durum(a, "duzeltme_istendi")
    s.istek[1].update(state="closed")
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["kapatilan"] == 1
    assert [i["state"] for i in s.istek] == ["closed", "closed"]
    yk.calistir(tmp_path / "d.json", ACIK, s.gh)
    assert len(s.istek) == 2 and json.loads((tmp_path / "d.json").read_text())[b]["durum"] == "kapali"


def test_panelde_degisen_metin_acik_taslagi_gunceller(tmp_path):
    a = _ekle(1)
    s = Sahte()
    yk.calistir(tmp_path / "d.json", ACIK, s.gh)
    with panel_rbac.rbac_db() as con:
        con.execute("UPDATE contents SET summary = replace(summary, 'geç', 'erken') WHERE id = ?", (a,))
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["guncellenen"] == 1
    assert "erken" in next(iter(s.dosya.values()))["yazilar"][0]["govde"][0] and len(s.istek) == 1


@pytest.mark.parametrize("yontem,yol,govde", [
    ("PUT", "/pulls/3/merge", {}), ("DELETE", "/git/refs/heads/main", None), ("PATCH", "/git/refs/heads/main", {"sha": "a"}),
    ("POST", "/git/refs", {"ref": "refs/heads/main", "sha": "a"}), ("PUT", "/contents/yayin/site/index.html", {"branch": "main"}),
    ("PUT", "/contents/taslaklar/oto-" + "a" * 20 + ".json", {"branch": "main"}), ("POST", "/pulls", {"draft": False}),
    ("PATCH", "/pulls/3", {"state": "open"}), ("POST", "/pulls/3/reviews", {}), ("POST", "/actions/workflows/x/dispatches", {})])
def test_izinsiz_istek_aga_cikmaz(yontem, yol, govde):
    s = Sahte()
    with pytest.raises(yk.KopruHatasi):
        s.gh(yontem, yol, govde)
    assert not s.kayit


def test_hata_anahtari_yazmaz_ve_israr_etmez(tmp_path, capsys):
    for n in range(1, 7):
        _ekle(n, baslik=f"Yazı {n}")
    s = Sahte()
    s.yanit = lambda *a: 401
    r = yk.calistir(tmp_path / "d.json", ACIK, s.gh)
    assert r["hata"] == 3 and r["gonderilen"] == 0 and r["bekleyen"] == 6 and len(s.kayit) == 3
    assert "gizli-deger" not in capsys.readouterr().out + json.dumps(r)


def test_kurulum_kapali_dogar_ve_anahtar_loga_dusmez():
    birim = (KOK / "deploy/systemd/agroengine-yayin-koprusu.service").read_text(encoding="utf-8")
    assert birim.index("Environment=PUBLISH_BRIDGE=off") < birim.index("EnvironmentFile=-/etc/agroengine/yayin-koprusu.env")
    assert "User=agroengine-panel" in birim and "CLOUDFLARE" not in birim
    akis = (KOK / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")
    adim = akis[akis.index("Yayın köprüsü ayarını"):akis.index("İş başlatma anahtarını")]
    assert "durum=off" in adim and "chmod 600" in adim and "refs/heads/main" in adim
    assert not [s for s in adim.splitlines() if "echo" in s and "SITE_TASLAK_TOKEN" in s]
    betik = (KOK / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    assert "if id agroengine-panel" in betik and "agroengine-yayin-koprusu.timer" in betik


def test_gercek_panel_onayindan_gecen_yazi_gider(tmp_path):
    """Kuyruk → panel → onay → köprü: gerçek tablolar ve gerçek onay çağrısıyla."""
    from app import makale, panel_besleme
    from app.analysis_queue import Queue

    k = Queue.load(tmp_path / "research.duckdb")
    k.done("yazi", "yenilik|1", "g1", {"status": "editor_review", "bicim": makale.BICIM, "baslik": "Damla sulama neden tıkanıyor?", "govde": METIN,
                                       "turkiye": "Su azalır.", "kaynaklar": ["https://doi.org/10.1/x"], "ulke": "Türkiye", "yil": "2026",
                                       "denetim": {"verdict": "uygun", "issues": []}, "bolum_kaynaklari": []})
    k.save()
    assert panel_besleme.besle(tmp_path / "research.duckdb")["eklenen"] == 1
    s = Sahte()
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["gonderilen"] == 0, "onaysız yazı gitmez"
    yonetici = panel_rbac.Actor("u1", "mustafa", "Yönetici", "yonetici", "session")
    (y,) = panel_rbac.get_approval_queue(yonetici)
    panel_rbac.approve_content(yonetici, y["id"], note="gizli not", source_verification="dogrulandi")
    assert yk.calistir(tmp_path / "d.json", ACIK, s.gh)["gonderilen"] == 1
    giden = json.dumps([s.kayit, s.dosya], ensure_ascii=False)
    assert "gizli not" not in giden and "mustafa" not in giden
    (d,) = s.dosya.values()
    assert d["yazilar"][0]["govde"][-1] == "Damla sulama suyu azalttı."
