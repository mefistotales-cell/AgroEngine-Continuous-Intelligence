"""Her kayıt tek tek sınıflanır; atlanan yoksa sayım tutar; ilgisiz silinmez."""
import json

import duckdb

from app import hazine_duzen as hz
from app import motor_hatti as mh
from app.stres_yurutucu import yukle as stres_yukle


def _cfg():
    cfg = hz.yukle()
    cfg["dosyalar"] = []
    return cfg


def _db(yol, satirlar):
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, origin VARCHAR, recorded DATE)")
        for kind, key, payload in satirlar:
            db.execute("INSERT INTO knowledge_entries VALUES (?, ?, ?, ?, ?, ?, ?)",
                       [kind, key, key, json.dumps(payload), json.dumps(["https://ornek.example/k"]), "test", "2026-12-16"])


def test_her_kayit_islenir_ve_sayim_tutar(tmp_path):
    db = tmp_path / "a.duckdb"
    _db(db, [
        ("technology", "t1", {"name": "Sulama", "description": "d", "countries": ["TR"], "stage": "pilot"}),
        ("research", "r1", {"title": "Süt", "subjects": ["dairy"], "finding": "x", "location": "Adana", "design": "gözlem", "themes": ["hayvancılık"]}),
        ("production_cost", "c1", {"subject": "buğday", "region": "Adana", "period": "2024", "value": "1", "unit": "TL/da", "currency": "TRY"}),
    ])
    rapor = hz.tara(db, _cfg(), kosu="k1", kok=tmp_path)
    assert rapor["giren"] == 3
    assert rapor["islenen"] == 3
    assert rapor["atlanan_sayi"] == 0
    assert rapor["tutar"] is True
    assert rapor["atlanan"] == []
    motorlar = {s["anahtar"].split(":")[1]: s["motor"] for s in rapor["indeks"]}
    assert motorlar["t1"] == "agtech_arastirma"
    assert motorlar["r1"] == "hayvancilik_arastirmasi"
    assert motorlar["c1"] == "ekonomik_veri"
    ozet = hz.yaz(db, rapor, tmp_path)
    assert "yok, 0" in (tmp_path / "hazine-duzen.md").read_text(encoding="utf-8")
    with duckdb.connect(str(db)) as con:
        assert con.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0] == 3
        assert con.execute("SELECT count(*) FROM hazine_indeks").fetchone()[0] == 3
    devir = mh.kos(ozet["indeks"], cfg=hz.yukle(), es_zamanli=2, butce_sn=5, kosu="k1")
    assert devir["tutar"] is True and devir["atlanan_sayi"] == 0
    assert devir["giren"] == devir["islenen"]
    tuketen = {s["motor"] for s in devir["sonuclar"] if s["sinif"] == "uretim_maliyeti"}
    assert tuketen == {"ortak_muhakeme", "agtech_arastirma"}


def test_konu_disi_karantina_silinmez(tmp_path):
    db = tmp_path / "b.duckdb"
    _db(db, [("technology", "kotu", {"name": "cancer study", "description": "d", "countries": ["TR"], "stage": "pilot"})])
    rapor = hz.tara(db, _cfg(), kok=tmp_path)
    assert rapor["karantina"] and rapor["karantina"][0]["neden"] == "konu_disi"
    assert rapor["atlanan_sayi"] == 0 and rapor["tutar"]
    with duckdb.connect(str(db)) as con:
        hz.yaz(db, rapor, tmp_path)
        assert con.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0] == 1
        assert con.execute("SELECT count(*) FROM hazine_karantina").fetchone()[0] == 1


def test_veritabani_yok_atlananlarda(tmp_path):
    rapor = hz.tara(tmp_path / "yok.duckdb", _cfg(), kok=tmp_path)
    assert rapor["atlanan"][0]["neden"] == "veritabani_yok"
    assert rapor["tutar"] is True
    assert rapor["giren"] == rapor["islenen"] + rapor["atlanan_sayi"]


def test_stres_gorevleri_bes_motorda(tmp_path):
    harita = mh.gorev_haritasi()
    for g in stres_yukle()["gorevler"]:
        assert g["ad"] in harita, g["ad"]
        assert harita[g["ad"]]["motor"] in {m["id"] for m in hz.yukle()["motorlar"]}
    say = mh.bes_sayim([
        {"gorev": "agtech", "durum": "ok", "cikti_olcum": "olculdu", "cikti_sayisi": "2", "dogrulama_olcum": "olculemedi"},
        {"gorev": "yem", "durum": "hata", "cikti_olcum": "olculemedi", "dogrulama_olcum": "olculemedi"},
    ])
    assert say["motorlar"]["agtech_arastirma"]["cikti"] == 2
    assert say["motorlar"]["hayvancilik_arastirmasi"]["hata"] == 1
    assert say["eslesmeyen"] == []


def test_toplu_yazma_satirlari_oldugu_gibi_yazar_ve_yeniden_yazilabilir(tmp_path, monkeypatch):
    """Parça sınırı, boş değer, tırnak ve Türkçe harf bozulmaz; ikinci döngü aynı dizini yeniden yazar."""
    monkeypatch.setattr(hz, "PARCA", 2)
    db = tmp_path / "a.duckdb"
    _db(db, [("technology", f"t{i} \"ğış\" \\ [x], 'y'", {"name": "Sulama", "description": "d", "countries": ["TR"], "stage": "pilot"}) for i in range(5)])
    for kosu in ("k1", "k2"):
        rapor = hz.tara(db, _cfg(), kosu=kosu, kok=tmp_path)
        rapor["indeks"][0]["kaynak"] = None
        hz.yaz(db, rapor, tmp_path)
        with duckdb.connect(str(db), read_only=True) as c:
            yazilan = c.execute(f"SELECT {', '.join(hz.INDEKS)} FROM hazine_indeks ORDER BY anahtar").fetchall()
        assert yazilan == [tuple(s[k] for k in hz.INDEKS) for s in sorted(rapor["indeks"], key=lambda s: s["anahtar"])]
        assert len(yazilan) == 5 and {s[-1] for s in yazilan} == {kosu}
