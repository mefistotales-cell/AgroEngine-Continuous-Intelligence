import csv

from app import yem_besin


def _f(s):
    return float(s) if s not in ("", None) else None


def test_besin_degerleri_kaynakli_ve_tutarli():
    rows = yem_besin.besin_degerleri()
    assert len(rows) == 603
    assert len({r["kayit_id"] for r in rows}) == 603
    for r in rows:
        assert r["temel"] in yem_besin.TEMELLER
        assert r["olcum_turu"] in ("olcum", "hesap")
        assert (r["doi"].startswith("10.") or r["url"] in (yem_besin.U4, yem_besin.U5)) and r["url"].startswith("https://")
        assert r["sayfa_tablo"] and r["lisans"] and r["kaynak_kunye"]
        o, lo, hi = _f(r["ortalama"]), _f(r["min"]), _f(r["maks"])
        assert o is not None
        if lo is not None:
            assert lo <= o <= hi, r["kayit_id"]
    # Kaynak tablosuyla karşılaştırılan satırlar (Sırakaya ve Küçük 2019 Tablo 1; Şengül ve Ak 2025 Tablo 1)
    arpa = yem_besin._bul(rows, yem_besin.S1, "Arpa", "KM")
    assert (arpa["ortalama"], arpa["std"], arpa["min"], arpa["maks"], arpa["n"]) == ("90.33", "1.79", "86.81", "94.01", "23")
    assert yem_besin._bul(rows, yem_besin.S2, "Yonca", "ME")["ortalama"] == "2249"


def test_maliyet_tablosu_guncel_ve_temel_kurali():
    with open(yem_besin.MALIYET, encoding="utf-8", newline="") as f:
        dosya = list(csv.DictReader(f))
    assert [{k: str(v) for k, v in s.items()} for s in yem_besin.senaryolar()] == dosya
    for s in dosya:
        if s["senaryo"].startswith("Mısır silajı") or s["senaryo"].endswith("kaynak 1 KM"):
            assert s["tl_kg_hp"] == "kanit_gerekli" and s["tl_mj_me"] == "kanit_gerekli"
    sut = {s["senaryo"]: s for s in dosya if s["senaryo"].startswith("Süt yemi")}
    assert [s["tl_kg_km"] for s in sut.values()] == ["22.91", "22.84"]
    assert all(s["tl_kg_hp"] == "kanit_gerekli" and s["tl_mj_me"] == "kanit_gerekli" for s in sut.values())  # temel yazılı değil
    assert next(s for s in dosya if s["senaryo"].startswith("Buğday samanı"))["tl_kg_km"] == "4.71"
    y2 = next(s for s in dosya if "kaynak 2" in s["senaryo"])
    assert (y2["tl_mj_me"], y2["tl_kg_hp"]) == ("1.51", "75.62")


def test_v3_paketi_eski_kimlikleri_korur_ve_dis_tablo_degeri_yayimlamaz():
    """Yem V3 (10 Aralık 2026): önceki 381 satır kimliğiyle ve değeriyle durur; 222 yeni satır; enerji sistemleri ayrı;
    lisansı yeniden yayına izin vermeyen INRAE-CIRAD-AFZ ve Feedipedia değerleri depoda yok, yalnız künye ve bağlantı dizini var."""
    rows = {r["kayit_id"]: r for r in yem_besin.besin_degerleri()}
    arpa, ms = rows["yem-86e6361e7523"], rows["yem-ceb22ce366b6"]
    assert (arpa["yem_adi"], arpa["parametre"], arpa["ortalama"]) == ("Arpa", "KM", "90.33")
    assert (ms["yem_adi"], ms["parametre"]) == ("Mısır silajı", "KM")
    assert all(r["enerji_sistemi"] for r in rows.values() if r["parametre"] == "TDN1x")
    assert {r["temel"] for r in rows.values() if r["birim"] == "kcal/kg OM"} == {"om"}
    with open(yem_besin.HV / "yem_dis_kaynak_dizini.csv", encoding="utf-8", newline="") as f:
        dizin = list(csv.DictReader(f))
    assert sum(int(r["parametre_sayisi"]) for r in dizin) == 8916
    assert not {"ortalama", "std", "min", "maks", "deger"} & set(dizin[0])
    assert all("AFZ izni" in r["lisans"] and r["url"].startswith("https://") for r in dizin)


def test_yem_satirlari_ortak_hazinede_tekil_ve_aday(tmp_path):
    import pytest
    pytest.importorskip("duckdb")
    import duckdb
    from app import knowledge as kn
    from app.kayit import summarize
    from app.target_progress import measure
    entries = kn.from_feed()
    assert len(entries) == 603 and len({e["key"] for e in entries}) == 603
    db = tmp_path / "research.duckdb"
    kn.store(db, entries, "2026-12-10")
    assert kn.store(db, kn.from_feed(), "2026-12-11")["added_versions"] == 0
    with duckdb.connect(str(db), read_only=True) as c:
        assert summarize(c)["mükerrer"] == 0
        m = measure(c)["metrics"]
    assert (m["feed_nutrient_records"], m["feed_items"], m["feed_sources"]) == (603, 28, 5)
    bad = tmp_path / "bozuk.csv"
    bad.write_text("kayit_id\nx\n", encoding="utf-8")
    assert kn.from_feed(bad) == [] and kn.from_feed(tmp_path / "yok.csv") == []


def test_dis_tablolar_yalniz_yerel_ve_ozet_tutarsa(tmp_path, monkeypatch):
    """Dış tablolar (AFZ lisansı): dosya yoksa ya da SHA-256 tutmazsa okunmaz; tutarsa iç senaryolar hesaplanır.
    İç çıktı yerel yola yazılır; depodaki maliyet dosyası değişmez."""
    import hashlib
    monkeypatch.delenv(yem_besin.DIS_ORTAM, raising=False)
    assert yem_besin.dis_tablolar(tmp_path / "yok.csv")[1]["durum"] == "yok"
    alanlar = ["kayit_id", "yem_adi", "parametre", "ortalama"]
    satirlar = [("y1", "Yonca kuru otu (Alfalfa hay)", "KM", "89.4"), ("y2", "Yonca kuru otu (Alfalfa hay)", "HP", "18.2"),
                ("y3", "Yonca kuru otu (Alfalfa hay)", "ME", "8.4")]
    f = tmp_path / "dis.csv"
    f.write_text(",".join(alanlar) + "\n" + "".join(",".join(r) + "\n" for r in satirlar), encoding="utf-8")
    rows, durum = yem_besin.dis_tablolar(f)
    assert rows == [] and durum["durum"].startswith("özet tutmuyor")  # paketteki dosya değil: okunmaz
    monkeypatch.setattr(yem_besin, "DIS_SHA256", hashlib.sha256(f.read_bytes()).hexdigest())
    monkeypatch.setenv(yem_besin.DIS_ORTAM, str(f))
    rows, durum = yem_besin.dis_tablolar()
    assert durum["durum"] == "okundu" and len(rows) == 3
    ic = yem_besin.ic_senaryolar(rows)
    assert [(s["senaryo"], s["tl_kg_km"], s["tl_mj_me"], s["tl_kg_hp"]) for s in ic] == [
        ("Yonca kuru otu (Alfalfa hay), Feedipedia", "14.44", "1.72", "79.34")]  # Yem V3 paketindeki hesapla aynı
    assert "AFZ" in ic[0]["uyari"]
    once = yem_besin.MALIYET.read_bytes()
    monkeypatch.setattr(yem_besin, "IC_MALIYET", tmp_path / "ic" / "maliyet.csv")
    assert yem_besin.main(["ic"]) == 0
    with open(tmp_path / "ic" / "maliyet.csv", encoding="utf-8", newline="") as fh:
        ic_rows = list(csv.DictReader(fh))
    assert len(ic_rows) == len(yem_besin.senaryolar()) + 1 and ic_rows[-1]["me_mj_kg_km"] == "8.4"
    assert yem_besin.MALIYET.read_bytes() == once
    monkeypatch.setenv(yem_besin.DIS_ORTAM, str(tmp_path / "yok.csv"))
    assert yem_besin.main(["ic"]) == 1
