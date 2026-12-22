"""Hazine temizliği: bilgi olmayan satır silinir; editörün kaydı, kaynaklı bilgi ve ham kayıt kalır."""
import json
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

from app import hazine_temizligi as ht, knowledge
from app.consistency import open_archive_db

KOK = Path(__file__).resolve().parents[1]
GUN = "2026-12-22"
BAGLANTI = "https://a.example/"


def _haber(baslik, yayinci="The Hindu BusinessLine", urun=()):
    return ("development", BAGLANTI + baslik.replace(" ", "-"), {"title": baslik, "region": "Asya", "themes": ["genel tarım"],
                                                                 "subjects": list(urun), "publisher": yayinci}, "intake")


def _eksik(kimlik, tur="practice_absent", origin="system"):
    return ("institutional_gap", kimlik, {"title": "Türkiye karşılığı bulunamadı", "type": tur}, origin)


def _oneri(kimlik, durum="öneri için kanıt yetersiz", origin="system"):
    return ("recommendation_outcome", kimlik, {"gap_id": kimlik, "status": durum}, origin)


OKUMA = {"source": "TEPGE", "observed": GUN, "fetch": "ok", "items": 0}
SILINECEK = [
    ("source_reliability", f"TEPGE|{GUN}", OKUMA, "system"),
    _eksik("basliktan"), _oneri("basliktan", "sayısal hedef eksik"), _oneri("zayif"),
    _haber("Gold rebounds from two-week low"), _haber("Clima hoy en Neuquén el pronóstico del tiempo", "Infocampo"),
]
KALACAK = [
    # Kaynağın ulusal veriyle tutarlılığı ve AGRIS ölçümü okuma kaydı değildir.
    ("source_reliability", f"fao.org|tutarlılık|{GUN}", {"source": "fao.org", "observed": GUN, "consistency": {"tutarlı": 2}}, "system"),
    ("source_reliability", f"AGRIS pilotu|{GUN}", {**OKUMA, "source": "AGRIS pilotu", "kunye": 40}, "system"),
    # Ölçülmüş eksik ve kanıtlı öneri kalır.
    _eksik("olculmus", "indicator_behind"), _oneri("olculmus", "taslak_öneri"),
    # Editörün karar verdiği konunun sistem kayıtları da kalır.
    _eksik("kararli"), _oneri("kararli"), _oneri("draft-kararli", "uygulandı", "editor"),
    _haber("India opens raw sugar import"), _haber("Speciaal team moet sierteelt weerbaar maken", "Nieuwe Oogst"),
    # Ürün bulunmuş yayın, başlığı başka alana benzese de kalır.
    _haber("Three new species of Dictyota from Japan", "Phytotaxa", urun=["wheat"]),
    ("research", "doi:10.1/a", {"title": "Drip irrigation of cotton", "finding": "Su tüketimi azaldı."}, "science"),
]


def _hazine(yol, *kayitlar):
    with open_archive_db(str(yol)) as db:
        db.execute(knowledge.DDL)
        for i, (kind, key, payload, origin) in enumerate(kayitlar):
            db.execute("INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)", [kind, key, f"d{i}", json.dumps(payload), "[]", origin, GUN])
        db.execute("CREATE TABLE intake_versions (url VARCHAR, payload JSON)")
        db.execute("INSERT INTO intake_versions VALUES ('u', '{}')")
        db.execute("CREATE TABLE open_data_records (source VARCHAR, id VARCHAR)")
        db.execute("INSERT INTO open_data_records VALUES ('Adana Ticaret Borsası', '1'), ('TÜİK', '2')")
    return yol


def _anahtarlar(yol):
    with duckdb.connect(str(yol), read_only=True) as db:
        return {(k, a) for k, a in db.execute("SELECT kind, key FROM knowledge_entries").fetchall()}


def _kayit(yol):
    with duckdb.connect(str(yol), read_only=True) as db:
        return {(t, s): (n, d) for t, s, n, d in db.execute("SELECT tablo, sinif, satir, durum FROM temizlik_kaydi").fetchall()}


@pytest.fixture
def yol(tmp_path):
    return _hazine(tmp_path / "research.duckdb", *SILINECEK, *KALACAK)


def test_yalniz_bilgi_olmayan_satir_silinir(yol):
    r = ht.temizle(yol, GUN)
    assert _anahtarlar(yol) == {k[:2] for k in KALACAK}
    assert r["silinen"] == {"okuma_kaydi": 1, "kanitsiz_oneri": 2, "karsiligi_bulunamadi": 1, "borsa_fiyati": 1, "konu_disi_haber": 2}
    assert r["durdurulan"] == {} and r["kalan"] == len(KALACAK)
    with duckdb.connect(str(yol), read_only=True) as db:
        assert db.execute("SELECT source FROM open_data_records").fetchall() == [("TÜİK",)]
        assert db.execute("SELECT count(*) FROM intake_versions").fetchone() == (1,)  # ham haber kaydına dokunulmaz


def test_tasinan_fiyat_silinir_oteki_fiyat_kalir(tmp_path):
    cekilen = next(k for t, k in knowledge.geri_cekilenler() if t == "market_price")
    fiyat = {"product": "buğday", "value": 10, "unit": "TL/kg", "period": "2026-12"}
    yol = _hazine(tmp_path / "a.duckdb", ("market_price", cekilen, fiyat, "curated"), ("market_price", "FAO|wheat", fiyat, "curated"))
    ht.temizle(yol, GUN)
    assert _anahtarlar(yol) == {("market_price", "FAO|wheat")}


def test_yinelenince_bir_sey_silmez_ve_kayit_birikir(yol):
    ht.temizle(yol, GUN)
    once = _kayit(yol)
    assert once[("knowledge_entries", "okuma_kaydi")] == (1, "tamam") and once[("open_data_records", "borsa_fiyati")] == (1, "tamam")
    assert ht.temizle(yol, GUN)["silinen"] == {} and _kayit(yol) == once
    # Eski sürümlü sunucunun yeniden gönderdiği satır bir sonraki yazımda yine silinir, aynı günün sayısına eklenir.
    with open_archive_db(str(yol)) as db:
        db.execute("INSERT INTO knowledge_entries VALUES (?,?,?,?,?,?,?)", ["source_reliability", f"X|{GUN}", "y", json.dumps(OKUMA), "[]", "system", GUN])
    ht.temizle(yol, GUN)
    assert _kayit(yol)[("knowledge_entries", "okuma_kaydi")] == (2, "tamam")
    with duckdb.connect(str(yol), read_only=True) as db:
        assert ht.temizlenen(db) == {"knowledge_entries": 7, "open_data_records": 1}


def test_haber_kurali_bozulursa_haber_silinmez(tmp_path, monkeypatch):
    yol = _hazine(tmp_path / "a.duckdb", *[_haber(f"Haber {i}", "Nieuwe Oogst") for i in range(200)], SILINECEK[0])
    monkeypatch.setattr(ht.konu_kapisi, "haber_disi", lambda *a: "bozuk kural")
    r = ht.temizle(yol, GUN)
    assert r["silinen"] == {"okuma_kaydi": 1, "borsa_fiyati": 1} and "200 haberin 200 tanesi" in r["durdurulan"]["konu_disi_haber"]
    assert len(_anahtarlar(yol)) == 200 and _kayit(yol)[("knowledge_entries", "konu_disi_haber")] == (0, "durduruldu")


def test_temizlik_hatasi_arsiv_yazimini_durdurmaz(yol, monkeypatch):
    monkeypatch.setattr(ht, "konu_disi_haberler", lambda db: 1 / 0)
    r = ht.dene(yol, GUN)
    assert r["silinen"] == {} and r["hata"].startswith("ZeroDivisionError")
    assert _anahtarlar(yol) == {k[:2] for k in SILINECEK + KALACAK}  # yarım temizlik geri alınır
    assert _kayit(yol) == {("knowledge_entries", "temizlik"): (0, "hata")}


def test_bilgi_tablosu_olmayan_arsive_dokunulmaz(tmp_path):
    with duckdb.connect(str(tmp_path / "a.duckdb")) as db:
        db.execute("CREATE TABLE baska (i INTEGER)")
    assert ht.temizle(tmp_path / "a.duckdb", GUN)["silinen"] == {}
    with duckdb.connect(str(tmp_path / "a.duckdb"), read_only=True) as db:
        assert db.execute("SHOW TABLES").fetchall() == [("baska",)] and ht.temizlenen(db) == {}


def test_kalici_arsiv_yazilirken_temizlenir(tmp_path):
    """GitHub'daki arşiv işleri `parquet-yaz` komutunu çağırır: temizlenen satır Parquet'e de çalışma kopyasına da girmez."""
    d = tmp_path / "archive"
    d.mkdir()
    _hazine(d / "research.duckdb", *SILINECEK, *KALACAK)
    cli = lambda *a: subprocess.run([sys.executable, "-m", "app.hazine_store", *a], cwd=KOK, capture_output=True, text=True, timeout=120)
    r = cli("parquet-yaz", str(d))
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout.split("HAZINE_TEMIZLIK ", 1)[1].splitlines()[0])["silinen"]["konu_disi_haber"] == 2
    r = cli("gecis-dogrula", str(d), "--ad", "research")
    assert r.returncode == 0 and '"AYNI"' in r.stdout
    with duckdb.connect() as db:
        assert db.execute(f"SELECT count(*) FROM '{d}/hazine/research/knowledge_entries.parquet'").fetchone() == (len(KALACAK),)


def test_temizlenen_satir_yeniden_yazilmaz():
    """Yazan motorlar aynı kuralı uygular; temizlik bir daha gerekmesin."""
    bosluk = {"gaps": [{"id": "g", "title": "t", "type": "practice_absent", "evidence": [BAGLANTI]}]}
    kart = {"gap_id": "g", "status": "taslak_öneri", "gap_title": "t", "what": "w", "who": ["TAGEM"]}
    assert knowledge.from_gaps(bosluk) == []
    assert knowledge.from_cards({"cards": [{**kart, "gap_type": "practice_absent"}, {**kart, "status": "öneri için kanıt yetersiz"}]}) == []
    assert [e["key"] for e in knowledge.from_cards({"cards": [{**kart, "gap_type": "indicator_behind"}]})] == ["g"]
