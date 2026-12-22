"""Editör yönü: sistem maliyet rakamı değil, sorunların nedenini ve çözümünü arar."""
from __future__ import annotations

from datetime import datetime, timezone
import json

from app import arastirma_kuyrugu as aq, cozum_kesfi, knowledge, yenilik_takibi as yt

T0 = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
SORUNLAR = json.loads(aq.SORUN_DOSYASI.read_text(encoding="utf-8"))["sorunlar"]


def _maliyet(kaynak="envanter"):
    return {"gorev_id": "eks-eko-01", "kaynak": kaynak, "kaynak_kimligi": "eko-01", "konu": "ekonomi", "urun": None,
            "kapsam": "Türkiye", "eksik": "biber girdi maliyeti", "gerekce": "g", "oncelik": "P0", "eksiklik": "baslanmadi",
            "onerilen_kaynaklar": [], "basari_olcutu": "b", "talep_eden": "envanter"}


def test_sorunlar_neden_sorusudur_ve_ayri_aramadir():
    t = cozum_kesfi.terimler()
    assert {"biber-para-etmiyor", "biber-pahali-satiliyor"} <= {s["id"] for s in SORUNLAR}
    assert len({s["id"] for s in SORUNLAR}) == len({(s["konu"], s["urun"]) for s in SORUNLAR}) == len(SORUNLAR)
    for s in SORUNLAR:
        assert (s["urun"] is None or s["urun"] in t["urunler"]) and cozum_kesfi.sorun_anahtari(s["konu"], t), s["id"]
        assert len({q for _, q in cozum_kesfi.sorgular(s["konu"], s["urun"], t)}) >= 5, s["id"]


def test_sorun_maliyet_verisinden_once_arastirilir(tmp_path):
    db = tmp_path / "k.sqlite"
    aq.uret(db, [_maliyet()] + aq.sorun_gorevleri(T0), T0)
    alinan = [aq.al(db, f"s{i}", T0)["gorev_id"] for i in range(len(SORUNLAR) + 1)]
    assert all(g.startswith("sor-") for g in alinan[:-1]) and alinan[-1] == "eks-eko-01"  # maliyet silinmez, sona kalır
    assert aq.uret(db, aq.sorun_gorevleri(T0), T0)["yeni"] == 0
    assert aq.uret(db, aq.sorun_gorevleri(T0.replace(year=2027, month=1)), T0)["yeni"] == len(SORUNLAR)


def test_eski_maliyet_puani_bir_kez_yenilenir(tmp_path):
    db = tmp_path / "k.sqlite"
    aq.uret(db, [_maliyet()], T0)
    with aq.baglan(db) as c:
        c.execute("UPDATE gorevler SET puan=60, puan_bilesenleri=?", (json.dumps(
            {"envanter_onceligi": 40, "veri_eksikligi": 10, "talep": 0, "ekonomik_onem": 10}),))
    aq.uret(db, [], T0)
    with aq.baglan(db) as c:
        assert c.execute("SELECT puan FROM gorevler").fetchone()[0] == 30


def test_sorun_icin_bulunan_yayin_yenilige_once_girer(tmp_path):
    d = tmp_path / "kuyruk-kesfi" / "sor-biber-para-etmiyor-202612"
    d.mkdir(parents=True)
    (d / "cozum-kesfi.json").write_text(json.dumps({"sorun": "Biber çiftçide neden para etmiyor?", "konu": "fiyat_dususu", "urun": "pepper",
        "adaylar": [{"doi": "10.1234/biber", "baslik": "Pepper prices", "cozumler": [{"cumle": "Farmers should store pepper to sell it at higher prices.", "tur": "oneri"}]}]}))
    bulunan = knowledge.from_cozum_kesfi(tmp_path)
    genel = knowledge.entry("research", "doi:z", {"title": "Z", "subjects": ["x"], "finding": "f", "location": "-", "design": "d",
                                                  "doi": "10.1234/z"}, ["https://doi.org/10.1234/z"], "test")
    ayni = knowledge.entry("research", "doi:b", {**genel["payload"], "doi": "10.1234/BIBER"}, ["https://doi.org/10.1234/biber"], "test")
    db = tmp_path / "h.duckdb"
    knowledge.store(db, bulunan + [genel, ayni], "2026-12-22")
    secilen = yt.adaylar(db, set(), 10)
    assert secilen[0]["payload"]["sorun"].startswith("Biber") and len(secilen) == 2  # aynı DOI bir kez
    assert yt.adaylar(db, {secilen[0]["key"]}, 10) == [secilen[1]]
