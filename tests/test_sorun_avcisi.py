"""Sorun avcısı: haberden yeni sorun bulur, süzer, motorların listesine ekler (ağ ve model yok)."""
from __future__ import annotations

from datetime import datetime, timezone
import json

import duckdb
import pytest

from app import arastirma_kuyrugu as aq, sorun_avcisi as sa
from app.analysis_queue import NOT_CONFIGURED

T0 = datetime(2026, 12, 23, 6, 0, tzinfo=timezone.utc)
YENI = {"sorun": "Zeytinde verim bir yıl çok, bir yıl neden az?", "konu": "periyodisite", "urun": "olive",
        "neden_sorulari": ["Budama yetersiz mi?"], "cozum_yonleri": ["düzenli budama"], "haberler": [1, 2]}


def _hazine(tmp_path):
    db = tmp_path / "h.duckdb"
    with duckdb.connect(str(db)) as c:
        c.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE)")
        for i, (baslik, yayinci, dil, gun) in enumerate([
                ("Zeytinde bu yıl yok yılı yaşanıyor", "A", "tr", "2026-12-22"), ("Zeytin üreticisi rekolteden dertli", "B", "tr", "2026-12-21"),
                ("Olive harvest falls again this year", "C", "en", "2026-12-22"), ("Zeytinde verim kaybının genetik nedenleri", "Ege Üniversitesi", "tr", "2026-12-22"), ("Eski haber zeytin rekoltesi düştü", "D", "tr", "2026-11-01")]):
            c.execute("INSERT INTO intake_versions VALUES (?,?,?,?)", [str(i), str(i), json.dumps(
                {"title": baslik, "publisher": yayinci, "language": dil, "url": f"https://x.test/{i}"}), gun])
    return db


def _calis(tmp_path, *oneriler):
    return sa.calistir(tmp_path / "o", _hazine(tmp_path) if not (tmp_path / "h.duckdb").exists() else tmp_path / "h.duckdb",
                       tmp_path / "liste.json", rota=lambda p, system=None, validate=None: json.dumps({"sorunlar": list(oneriler)}), simdi=T0)


def test_yeni_sorun_motorlarin_listesine_girer_ve_tekrar_eklenmez(tmp_path, monkeypatch):
    r = _calis(tmp_path, YENI)
    assert r["haber"] == 2 and len(r["yeni"]) == 1 and r["yeni"][0]["id"].startswith("bulunan-")
    monkeypatch.setenv("BULUNAN_SORUNLAR", str(tmp_path / "liste.json"))
    assert len(aq.tum_sorunlar()) == 43
    assert any(g["eksik"] == YENI["sorun"] and g["konu"] == "periyodisite" for g in aq.sorun_gorevleri(T0))
    r = _calis(tmp_path, YENI)
    assert r["yeni"] == [] and r["elenen"][0]["neden"].startswith("bilinen sorun") and r["toplam"] == 1


def test_suzgec_zayif_oneriyi_almaz(tmp_path):
    r = _calis(tmp_path, {**YENI, "haberler": [1]}, {**YENI, "sorun": "Zeytin neden 40 lira oldu acaba?"}, {**YENI, "konu": "uydurma"},
               {**YENI, "sorun": "Buzağılar neden ölüyor bu kadar?", "konu": "hayvan_sagligi", "urun": "cattle"}, "metin", {**YENI, "haberler": [1, 99]})
    assert r["yeni"] == [] and [e["neden"] for e in r["elenen"]] == [
        "iki farklı yayıncı yok", "sayı içeriyor", "konu ya da ürün listede yok", "bilinen sorun: buzagi-kaybi", "biçim", "iki farklı yayıncı yok"]
    assert not (tmp_path / "liste.json").exists()


def test_yapay_zeka_yoksa_dongu_durmaz_baska_hata_gizlenmez(tmp_path):
    def rota(hata):
        def f(*a, **k):
            raise RuntimeError(hata)
        return f
    db = _hazine(tmp_path)
    r = sa.calistir(tmp_path / "o", db, tmp_path / "liste.json", rota=rota(NOT_CONFIGURED), simdi=T0)
    assert r["durum"] == "yapay zekâ tanımlı değil" and r["yeni"] == []
    with pytest.raises(RuntimeError):
        sa.calistir(tmp_path / "o", db, tmp_path / "liste.json", rota=rota("kota doldu"), simdi=T0)


def test_gunluk_sinir_calismalar_arasinda_da_gecerli(tmp_path):
    (tmp_path / "liste.json").write_text(json.dumps({"sorunlar": [
        {"id": f"bulunan-{i}", "sorun": f"{ad} neden?", "konu": "su", "urun": None, "bulundu": "2026-12-23"}
        for i, ad in enumerate(("Kuyular", "Barajlar", "Kanallar"))]}))
    assert _calis(tmp_path, YENI)["elenen"][0]["neden"] == "günlük sınır"
