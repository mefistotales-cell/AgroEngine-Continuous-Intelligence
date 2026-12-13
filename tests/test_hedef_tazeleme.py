"""Haftalık hedef tazeleme (ağ yok): TZOB oda listesi farkı, TOBB borsa adresi karşılaştırması, haftalık damga, pakete aktarım."""
import json
import urllib.parse
from datetime import datetime, timedelta, timezone

from app import hedef_tazeleme as ht
from app import robots_gate
from app import server_sync as ss


def _oda(il, ilce):
    return (f'<tr><td rowspan="5" height="105">{il}</td><td rowspan="5">{ilce}</td><td>Telefon</td><td>(322) 1</td></tr>'
            f'<tr><td>E-Posta</td><td>{ilce.lower()}@ornek</td></tr>')


def test_oda_listesi_farki_ve_iletisim_bilgisi_alinmaz():
    robots_gate.clear()
    odalar = [("Adana", f"İlçe{i}") for i in range(520)] + [("Mardin", "Kızıltepe")]
    govde = json.dumps([{"modified": "2026-03-02T09:57:34", "content": {"rendered": "".join(_oda(*o) for o in odalar)}}])

    def opener(url):
        return b"" if url.endswith("robots.txt") else govde.encode()
    liste = {"odalar": [{"il": il, "ilce": ilce} for il, ilce in odalar[:520]] + [{"il": "Van", "ilce": "Kapanan"}]}
    r = ht.ziraat_odalari(liste, opener)
    assert r["oda"] == 521 and r["yeni"] == ["Mardin Kızıltepe"] and r["kaldirilan"] == ["Van Kapanan"]
    assert "@" not in json.dumps(r, ensure_ascii=False)


def test_az_oda_gelirse_hata_damga_yazilmaz(tmp_path, monkeypatch):
    monkeypatch.setattr(ht, "_get", lambda url, hosts, opener=None: json.dumps([{"content": {"rendered": _oda("A", "B")}}]).encode())
    monkeypatch.setattr(ht, "borsalar", lambda *a, **k: {"borsalar": {}, "hatalar": {}})
    son = tmp_path / "son.json"
    r = ht.main([str(tmp_path / "o"), "--son", str(son)])
    assert "hata" in r["ziraat_odalari"] and not son.exists()                      # biçim değişti: yeniden denenir


def test_borsa_adresi_tobbdan_karsilastirilir():
    sayfa = {"ADANA": ("<td><strong>ADANA TİCARET BORSASI</strong></td><td>WEB :</td><td>"
                       "<a href='x'>http://www.adanatb.org.tr</a></td>"),
             "MARDİN": "<td>KIZILTEPE TİCARET BORSASI</td><td>WEB :</td><td>http://www.kiziltepetb.org.tr/</td>",
             "BURSA": "<td>BURSA TİCARET BORSASI</td><td>WEB :</td><td>http://www.btb.org.tr/</td>"
                      "<td>GEMLİK TİCARET BORSASI</td><td>WEB :</td><td>http:/www./gemlik.org.tr/</td>"}
    istek = []

    def get(url, hosts, opener=None):
        istek.append(url)
        acik = urllib.parse.unquote_plus(url)
        il = [k for k in sayfa if k in acik]
        if "VAN" in acik:
            raise OSError("bağlantı kesildi")
        return sayfa[il[0]].encode() if il else b""
    hedef = {"kaynaklar": [{"ad": a, "kategori": "borsa"} for a in
                           ("Adana Ticaret Borsası", "Kızıltepe Ticaret Borsası", "Bursa Ticaret Borsası", "Yok Ticaret Borsası",
                            "Gemlik Ticaret Borsası")]}
    adaylar = {"adaylar": [{"name": "Kızıltepe Ticaret Borsası", "kategori": "borsa", "homepage": "https://www.kiziltepetb.org.tr/"},
                           {"name": "Bursa Ticaret Borsası", "kategori": "borsa", "homepage": "https://www.bursatb.org.tr/"}]}
    orig = ht._get
    ht._get = get
    try:
        r = ht.borsalar(hedef, adaylar, ["Adana", "Mardin", "Bursa", "Mardin"], bekle=0)
        r2 = ht.borsalar(hedef, adaylar, ["Adana", "Van"], bekle=0)
    finally:
        ht._get = orig
    d = {k: v["durum"] for k, v in r["borsalar"].items()}
    assert d == {"Adana Ticaret Borsası": "aday_yok", "Kızıltepe Ticaret Borsası": "uyusuyor",
                 "Bursa Ticaret Borsası": "aday_farkli", "Yok Ticaret Borsası": "tobb_listesinde_yok",
                 "Gemlik Ticaret Borsası": "web_yok"}
    assert r["borsalar"]["Gemlik Ticaret Borsası"]["tobb_web"] == "http:/www./gemlik.org.tr/"            # ham değer görünür
    assert r["il"] == 3 and r["hatalar"] == {}
    assert "Van" in r2["hatalar"] and r2["borsalar"]["Yok Ticaret Borsası"]["durum"] == "eksik_okuma"   # yanlış "yok" denmez


def test_haftada_bir_calisir_ve_pakete_girer(tmp_path, monkeypatch):
    cagri = []
    monkeypatch.setattr(ht, "run", lambda cikti, simdi=None: cagri.append(cikti) or {"ziraat_odalari": {"oda": 754}})
    son = tmp_path / "state" / "hedef-tazeleme-son.json"
    t0 = datetime(2026, 12, 13, 8, tzinfo=timezone.utc)
    assert ht.main([str(tmp_path / "o1"), "--son", str(son)], simdi=t0) is not None
    assert ht.main([str(tmp_path / "o2"), "--son", str(son)], simdi=t0 + timedelta(days=6, hours=23)) is None
    assert ht.main([str(tmp_path / "o3"), "--son", str(son)], simdi=t0 + timedelta(days=7)) is not None and len(cagri) == 2
    state = tmp_path / "state"
    run = state / "runs" / "20261213T060000Z"
    (run / "pilot-output").mkdir(parents=True)
    (run / "pilot-output" / "hedef-tazeleme.json").write_text(json.dumps({"ziraat_odalari": {"oda": 754, "yeni": []}}))
    (run / "steps.txt").write_text("ok hedef_tazeleme\n")
    hb = {"ts": "20261213T060000Z", "status": "ok", "run": str(run)}
    (state / "uptime.log").write_text(json.dumps(hb) + "\n")
    (state / "heartbeat.json").write_text(json.dumps(hb))
    b = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    assert b["hedef_tazeleme"]["ziraat_odalari"]["oda"] == 754
    st = tmp_path / "server-status.json"
    ss.ingest(b, tmp_path / "h.duckdb", st)
    ss.ingest({**b, "hedef_tazeleme": None}, tmp_path / "h.duckdb", st)            # atlanan hafta: önceki korunur
    assert json.loads(st.read_text())["hedef_tazeleme"]["ts"] == "20261213T060000Z"
