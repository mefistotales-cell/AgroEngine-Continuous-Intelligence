"""Hafıza raporu: haber ve künye bilgi sayılmaz, ölçülmeyen alan boş kalır, biten hafta bir kez saklanır."""
from datetime import date
import json

import duckdb
import pytest

from app import hafiza_raporu as hr, panel_backend, panel_besleme


def _arsiv(tmp_path):
    db = tmp_path / "r.duckdb"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, origin VARCHAR, recorded DATE)")

    def ekle(tur, anahtar, gun, payload, kaynak, surum="1"):
        c.execute("INSERT INTO knowledge_entries VALUES (?, ?, ?, ?, ?, 'x', ?)",
                  [tur, anahtar, surum, json.dumps(payload), json.dumps(kaynak), gun])
    ekle("research", "eski", "2026-12-08", {"finding": "Verim %10 arttı", "subjects": ["Buğday"]}, ["https://a.org/1"])
    ekle("research", "yeni", "2026-12-16", {"finding": "Su %20 azaldı", "subjects": ["buğday"]}, ["https://doi.org/10.1/x"])
    ekle("research", "yeni", "2026-12-17", {"finding": "Su %21 azaldı", "subjects": ["buğday"]}, ["https://doi.org/10.1/x"], "2")
    ekle("research", "kunye", "2026-12-16", {"finding": "künye: bulgu metni okunmadı", "subjects": ["buğday"]}, ["https://doi.org/10.1/y"])
    ekle("research", "cekilen", "2026-12-16", {"finding": "Yanlış", "subjects": [], "geri_cekildi": True}, ["https://doi.org/10.1/z"])
    ekle("technology", "t1", "2026-12-17", {"name": "Sensör", "onceki_ile_iliski": {"ilgili": ["eski"]}}, ["https://a.org/1", "https://www.a.org/2"])
    ekle("development", "haber", "2026-12-16", {"title": "Haber"}, ["https://b.org"])
    c.execute("CREATE TABLE server_runs (ts VARCHAR, status VARCHAR)")
    c.executemany("INSERT INTO server_runs VALUES (?, ?)", [("20261216T000000Z", "ok"), ("20261216T010000Z", "degraded"),
                                                          ("20261216T060000Z", "ok"), ("20261220T060000Z", "degraded")])
    c.execute("CREATE TABLE server_source_status (ts VARCHAR, name VARCHAR, status VARCHAR)")
    c.executemany("INSERT INTO server_source_status VALUES (?, ?, ?)", [
        ("20261213T000000Z", "A", "ok"), ("20261216T000000Z", "A", "ok"), ("20261216T000000Z", "B", "ok"), ("20261216T000000Z", "C", "failed")])
    c.close()
    return db


def test_alti_soru_kayittan_cevaplanir(tmp_path):
    h = hr.rapor(_arsiv(tmp_path), date(2026, 12, 21))["hafta"]
    assert (h["bas"], h["son"], h["olculen_gun"]) == ("2026-12-14", "2026-12-20", 7)
    assert h["kaynak"] == {"okunan": 2, "ilk_kez": 1, "yeni_belge": 0}
    assert h["bilgi"] == {"yeni": 2, "kendi_bulgusu": 0, "haber": 1, "olculmus": 1, "oneri": 0, "kunye": 1, "geri_cekilen": 1}, "sürüm ikinci kez sayılmaz"
    assert h["destek"] == {"doi": 1, "cok_kaynak": 0, "destekli": 1, "dogrulanan_toplam": None, "dogrulanan_artis": None}
    assert h["iliski"] == {"konu_bagi": 1, "yazili": 1}
    assert h["sureklilik"] == {"dongu": 4, "hatasiz": 2, "hatali": 2, "hatadan_donus": 1, "en_uzun_ara_saat": 96.0}
    assert h["buyume"] == {"once": 1, "sonra": 3} and h["sonuc"] == "destekli bilgi eklendi"
    assert list(h["uretim"]) == list(hr.CIKTILAR) and h["uretim"]["tahmin"] is None


def test_eksik_ay_ve_bos_gun_acikca_yazilir(tmp_path):
    r = hr.rapor(_arsiv(tmp_path), date(2026, 12, 21))
    assert (r["ay"]["gun"], r["ay"]["olculen_gun"]) == (30, 13)
    assert r["gun"]["sonuc"] == "büyüme yok" and r["gun"]["bilgi"]["yeni"] == 0
    bos = tmp_path / "bos.duckdb"
    duckdb.connect(str(bos)).close()
    b = hr.rapor(bos, date(2026, 12, 21))["ay"]
    assert b["olculen_gun"] == 0 and b["kaynak"]["okunan"] is None and b["sureklilik"] is None


def test_biten_hafta_bir_kez_saklanir(tmp_path):
    db, gecmis = _arsiv(tmp_path), tmp_path / "gecmis.json"
    for gun in (21, 22, 23):
        r = hr.yaz(db, tmp_path, gecmis, date(2026, 12, gun))
    assert [h["bas"] for h in r["haftalar"]] == ["2026-12-14"] == [h["bas"] for h in json.loads(gecmis.read_text())]
    assert [h["bas"] for h in hr.yaz(db, tmp_path, gecmis, date(2026, 12, 28))["haftalar"]] == ["2026-12-14", "2026-12-21"]
    assert json.loads((tmp_path / "hafiza-raporu.json").read_text())["publish_enabled"] is False


def test_bozuk_hafta_kaydi_raporu_dusurmez(tmp_path):
    db, gecmis = _arsiv(tmp_path), tmp_path / "gecmis.json"
    gecmis.write_text('[null, 1, "x", {"olculen_gun": 7}]', encoding="utf-8")
    assert [h["bas"] for h in hr.yaz(db, tmp_path, gecmis, date(2026, 12, 23))["haftalar"]] == ["2026-12-14"]


def test_panel_raporu_gosterir_bozuk_arsivde_dusmez(tmp_path, monkeypatch):
    db = _arsiv(tmp_path)
    monkeypatch.setattr(panel_backend, "_research_db_path", lambda: db)
    assert set(panel_besleme.hafiza()) >= {"gun", "hafta", "ay", "biten_hafta"}
    bozuk = tmp_path / "bozuk.duckdb"
    bozuk.write_bytes(b"x" * 100)
    monkeypatch.setattr(panel_backend, "_research_db_path", lambda: bozuk)
    assert panel_besleme.hafiza() is None
    monkeypatch.setattr(panel_backend, "_research_db_path", lambda: tmp_path / "yok.duckdb")
    assert panel_besleme.hafiza() is None


def _bilgi(tmp_path, *satirlar):
    db = tmp_path / "b.duckdb"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, origin VARCHAR, recorded DATE)")
    for i, (anahtar, gun, payload) in enumerate(satirlar):
        c.execute("INSERT INTO knowledge_entries VALUES ('research', ?, ?, ?, ?, 'science', ?)",
                  [anahtar, str(i), json.dumps({"revision": i, **payload}), json.dumps(["https://doi.org/" + payload.get("doi", "10.1/a")]), gun])
    c.close()
    return db


def test_sonradan_okunan_kunye_okundugu_gun_yeni_bilgidir(tmp_path):
    db = _bilgi(tmp_path, ("k", "2026-12-10", {"doi": "10.1/A", "finding": "künye: okunmadı"}),
                ("k", "2026-12-20", {"doi": "10.1/A", "finding": "Verim %12 arttı"}),
                ("baska-soru", "2026-12-20", {"doi": "10.1/a", "finding": "Verim %12 arttı"}))
    r = hr.rapor(db, date(2026, 12, 21))
    assert r["gun"]["bilgi"]["yeni"] == 1 and r["okunmayi_bekleyen"] == 0, "aynı DOI tek yayındır"
    assert hr.rapor(db, date(2026, 12, 11))["gun"]["bilgi"]["kunye"] == 0, "okunan yayın artık künye değildir"


def test_oneri_cumlesi_bilgi_sayilmaz(tmp_path):
    db = _bilgi(tmp_path, ("k", "2026-12-20", {"finding": "Farmers should apply compost.", "finding_type": "oneri"}))
    assert {k: v for k, v in hr.rapor(db, date(2026, 12, 21))["gun"]["bilgi"].items() if v} == {"oneri": 1}


def test_geri_cekilen_bilgi_dusulur(tmp_path):
    db = _bilgi(tmp_path, ("k", "2026-12-18", {"finding": "Yanlış cümle"}), ("k", "2026-12-20", {"finding": "Yanlış cümle", "geri_cekildi": True}))
    g = hr.rapor(db, date(2026, 12, 21))["gun"]
    assert g["bilgi"]["geri_cekilen"] == 1 and g["buyume"] == {"once": 0, "sonra": 0}


def test_ayni_gun_ayni_revizyonda_son_surum_kucuk_digesttir(tmp_path):
    """İkinci sayım knowledge.latest gibi küçük digest'i seçer; ters sıra 7.901/7.909 farkını üretiyordu."""
    db = tmp_path / "c.duckdb"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE knowledge_entries (kind VARCHAR, key VARCHAR, digest VARCHAR, payload JSON, sources JSON, origin VARCHAR, recorded DATE)")
    kaynak = json.dumps(["https://doi.org/10.1/tie"])
    c.execute("INSERT INTO knowledge_entries VALUES ('research', 'k', 'aaa', ?, ?, 'science', DATE '2026-12-22')",
              [json.dumps({"revision": 1, "doi": "10.1/tie", "finding": "Verim %12 arttı"}), kaynak])
    c.execute("INSERT INTO knowledge_entries VALUES ('research', 'k', 'zzz', ?, ?, 'science', DATE '2026-12-22')",
              [json.dumps({"revision": 1, "doi": "10.1/tie", "finding": "Verim %12 arttı", "geri_cekildi": True}), kaynak])
    c.close()
    r = hr.rapor(db, date(2026, 12, 23))
    assert r["gun"]["buyume"]["sonra"] == 1, "küçük digest canlı bulgudur; büyük digest geri çekmedir"


@pytest.mark.parametrize("onceki, bugunku, sonuc", [
    ([1, 1, 1], (2, 2), "ilerledi"), ([1, 1, 1], (2, 0), "çoğaldı, ölçülmüş oranı düştü"), ([3, 3, 3], (1, 1), "geriledi"),
    ([1, 1, 1], (1, 1), "değişmedi"), ([0, 9, 0], (1, 1), "ilerledi"), ([0, 0, 0], (0, 0), "üretim yok"), ([], (4, 4), "kıyaslanacak dönem yok")])
def test_gun_onceki_gunlerle_kiyaslanir(onceki, bugunku, sonuc):
    d = lambda n, olc: {"gun": 1, "olculen_gun": 1, "bilgi": {"yeni": n, "olculmus": olc}, "destek": {"destekli": n}, "bulgu": {"dogrulanmis": 0}}
    assert hr.kiyasla(d(*bugunku), [d(n, n) for n in onceki])["sonuc"] == sonuc


def test_dogrulanmis_bulgu_dogrulandigi_gun_sayilir_dusen_sayilmaz(tmp_path):
    """Asıl ölçü: okunan makale değil, bağımsız sınavdan geçen kendi bulgumuz."""
    db = _bilgi(tmp_path, ("makale", "2026-12-16", {"doi": "10.1/m", "finding": "Verim %12 arttı"}),
                ("neden:1", "2026-12-16", {"doi": "10.1/n", "finding": "Kiraz don nedeniyle azaldı", "verification": "resmî kaynakta yazılı"}))
    c = duckdb.connect(str(db))
    for i, (anahtar, gun, hukum) in enumerate([("a", "2026-12-10", "sınanamadı"), ("a", "2026-12-17", "doğrulandı"), ("a", "2026-12-18", "doğrulandı"),
                                               ("b", "2026-12-15", "doğrulandı"), ("b", "2026-12-19", "doğrulanamadı"),
                                               ("c", "2026-12-08", "doğrulandı"), ("d", "2026-12-20", "sınanamadı")]):
        c.execute("INSERT INTO knowledge_entries VALUES ('verification', ?, ?, ?, '[]', 'bulgu_dogrulama', ?)",
                  [anahtar, f"v{i}", json.dumps({"verdict": hukum, "revision": i}), gun])
    c.close()
    h = hr.rapor(db, date(2026, 12, 21))["hafta"]
    assert h["bulgu"] == {"dogrulanmis": 1, "resmi_aciklama": 1, "dogrulanamayan": 1, "sinanamayan": 1, "havuz_sonucu": 0, "ongoru_tuttu": 0, "ongoru_tutmadi": 0, "yanlislanan": 1}
    assert h["sonuc"] == "doğrulanmış bulgu üretildi" and h["bilgi"]["yeni"] == 2, "doğrulama kaydı ayrı bilgi sayılmaz"


def test_yanlislanan_sinavdan_kalan_tutmayan_ongoru_ve_yanlis_kayittir_konu_disi_degildir(tmp_path):
    cek = lambda neden: {"finding": "x", "geri_cekildi": True, "geri_cekme": {"neden": neden}}
    db = _bilgi(tmp_path, ("a", "2026-12-16", {"doi": "10.1/a", **cek("yayın geri çekilmiş")}), ("b", "2026-12-16", {"doi": "10.1/b", **cek("tarım dışı konu")}))
    c = duckdb.connect(str(db))
    for anahtar, hukum in (("s", "doğrulanamadı"), ("o1", "öngörü tutmadı"), ("o2", "öngörü tuttu")):
        c.execute("INSERT INTO knowledge_entries VALUES ('verification', ?, 'v', ?, '[]', 'x', DATE '2026-12-17')", [anahtar, json.dumps({"verdict": hukum})])
    c.close()
    h = hr.rapor(db, date(2026, 12, 21))["hafta"]
    assert (h["bulgu"]["yanlislanan"], h["bulgu"]["ongoru_tuttu"], h["bulgu"]["dogrulanmis"], h["bilgi"]["geri_cekilen"]) == (3, 1, 0, 2)


@pytest.mark.parametrize("payload, kaynak, beklenen", [
    ({"science_level": "B3", "doi": "10.1/a"}, "https://doi.org/10.1/a", "tam_metin"),
    ({"verification": "resmî kaynakta yazılı"}, "https://x.org/a", "resmi"),
    ({}, "https://www.resmigazete.gov.tr/a", "resmi"), ({}, "https://apps.fas.usda.gov/a", "resmi"), ({}, "https://gov.example.com/a", "oteki"),
    ({"design": "hakemli makale (Crossref doğrulandı)", "doi": "10.1016/a"}, "https://doi.org/10.1016/a", "hakemli_ozet"),
    ({"doi": "10.1016/a"}, "https://doi.org/10.1016/a", "doi_ozet"), ({}, "https://doi.org/10.21203/rs.3.rs-1", "on_baski"),
    ({"doi": "10.1101/2026.01.02.123"}, "https://doi.org/10.1101/2026.01.02.123", "on_baski"), ({"doi": "10.1101/gr.1"}, "https://doi.org/10.1101/gr.1", "doi_ozet")])
def test_kaynak_basamagi(payload, kaynak, beklenen):
    assert hr._kalite(payload, [kaynak]) == beklenen


def test_kalite_dagilimi_yalniz_disaridan_okunani_sayar(tmp_path):
    db = _bilgi(tmp_path, ("a", "2026-12-16", {"doi": "10.1/a", "finding": "Verim %5 arttı", "design": "hakemli makale"}),
                ("b", "2026-12-16", {"doi": "10.1/b", "finding": "Verim %6 arttı"}))
    c = duckdb.connect(str(db))
    c.execute("INSERT INTO knowledge_entries VALUES ('discovery', 'k', 'v', ?, '[\"https://data.tuik.gov.tr\"]', 'kesif_motoru', DATE '2026-12-16')", [json.dumps({"finding": "f"})])
    c.close()
    k = hr.rapor(db, date(2026, 12, 21))["hafta"]["kalite"]
    assert k == {"tam_metin": 0, "resmi": 0, "hakemli_ozet": 1, "doi_ozet": 1, "on_baski": 0, "oteki": 0, "guclu_yuzde": 50.0}
