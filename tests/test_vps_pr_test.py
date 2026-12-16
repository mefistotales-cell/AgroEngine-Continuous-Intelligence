"""PR 502 VPS koşturucusu: üretim yolu yasak, atlanan yok, ölçülemedi geçmez."""
import json

import pytest

from app import vps_pr_test as v


def test_uretim_yolu_yasak(tmp_path):
    with pytest.raises(ValueError):
        v.yol_guvenli("/opt/agroengine/app/cikti")
    with pytest.raises(ValueError):
        v.yol_guvenli("/var/lib/agroengine/runs/x")
    assert v.yol_guvenli(tmp_path) == tmp_path.resolve()


def test_il_listesi_81():
    assert len(v.il_listesi()) == 81


def test_motor_tek_bir_il_raporu(tmp_path):
    govde = v.kos(tmp_path / "kosu", "motor-tek", iller=["Adana"], butce_sn=20, run_id="t1")
    assert govde["tutar"] is True and govde["atlanan_sayi"] == 0
    assert len(govde["gorevler"]) == 5
    assert {g["motor"] for g in govde["gorevler"]} == {
        "ortak_muhakeme", "agtech_arastirma", "hayvancilik_arastirmasi", "ekonomik_veri", "bolgesel_urun_takvimleri",
    }
    ez = govde["eszaman"]
    assert ez["calisan_tepe"] >= 1
    metin = (tmp_path / "kosu" / "FINAL_REPORT.md").read_text(encoding="utf-8")
    assert "Atlananlar" in metin and "yok, 0" in metin
    assert "24 saatlik stres dosyası değildir" in metin
    durum = json.loads((tmp_path / "kosu" / "LIVE_STATUS.json").read_text(encoding="utf-8"))
    assert durum["run_id"] == "t1" and durum["stres_24s"] is False and durum["publish_enabled"] is False
    csv_metin = (tmp_path / "kosu" / "SERVER_METRICS.csv").read_text(encoding="utf-8")
    assert csv_metin.startswith("run_id,") and "t1" in csv_metin


def test_sinav_80_olculemedi_gecmez(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="s1")
    sinav = govde["sinav"]
    assert sinav["gecti"] + sinav["kaldi"] + sinav["olculemedi"] == 80
    assert sinav["giren"] == 80
    assert all(s["durum"] in ("gecti", "kaldi", "olculemedi") for s in govde["sinav_satirlari"])
    assert sum(s["durum"] == "olculemedi" for s in govde["sinav_satirlari"]) == sinav["olculemedi"]
    assert not any(s["durum"] == "gecti" and "olculemedi" in s["durum"] for s in govde["sinav_satirlari"])


def test_yeniden_baslatma_kayip_ve_kopya_yok(tmp_path):
    sonuc = v.senaryo_yeniden(tmp_path)
    assert sonuc["durum"] == "gecti"
    assert sonuc["satir"] == 20 and sonuc["benzersiz"] == 20


def test_karisim_ve_kilit(tmp_path):
    kar = v.senaryo_karisim(tmp_path)
    assert kar["durum"] == "gecti" and kar["yabanci"] == 0
    kilit = v.senaryo_kilit(tmp_path)
    assert kilit["sonra_kilit_hata"] == 0 and kilit["kayip"] == 0


def test_temizle_silmez(tmp_path):
    kok = tmp_path / "runs"
    bir = kok / "20260101T000000Z-aaaaaaa"
    iki = kok / "20260101T000100Z-bbbbbbb"
    bir.mkdir(parents=True)
    iki.mkdir(parents=True)
    (bir / "FINAL_REPORT.md").write_text("eski\n", encoding="utf-8")
    govde = v.kos(iki, "temizle-degil", iller=["Adana"], run_id="t")
    assert govde["temizle"]["silinen"] == 0
    assert (bir / "FINAL_REPORT.md").read_text(encoding="utf-8") == "eski\n"
    assert iki.is_dir()


def test_eksik_ve_siniflandirma_kopya_yoksa_olculemedi(tmp_path, monkeypatch):
    monkeypatch.delenv("HAZINE_KOPYA", raising=False)
    assert v.eksik(tmp_path)["durum"] == "olculemedi"
    assert v.siniflandirma(tmp_path)["durum"] == "olculemedi"


def test_eksik_kopya_uzerinde_olculur(tmp_path, monkeypatch):
    duckdb = pytest.importorskip("duckdb")
    db = tmp_path / "kopya.duckdb"
    c = duckdb.connect(str(db))
    c.execute("CREATE TABLE intake_versions(identity VARCHAR, digest VARCHAR, payload VARCHAR, first_seen VARCHAR)")
    c.execute("INSERT INTO intake_versions VALUES ('h1','d1',?, '2026-12-01')",
              [json.dumps({"title": "Buğday pası Adana'da fungisit", "url": "https://n.example/1", "status": "unverified"})])
    c.close()
    monkeypatch.setenv("HAZINE_KOPYA", str(db))
    r = v.eksik(tmp_path)
    assert r["durum"] == "olculdu" and r["tutar"] is True and r["teknik_hata"] == 0
    assert r["kayit"] >= 1 and (tmp_path / "eksik" / "kuyruk.sqlite").exists()
