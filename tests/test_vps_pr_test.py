"""PR 502 VPS koşturucusu: üretim yolu yasak, atlanan yok, ölçülemedi geçmez."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from app import vps_pr_test as v
from app import sinav_kanit as sk

KOK = Path(__file__).resolve().parents[1]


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
    satirlar = govde["sinav_satirlari"]
    assert sum(sinav[d] for d in v.SINAV_DURUMLARI) == 80
    assert sinav["giren"] == 80 and sinav["satir"] == len(satirlar) == 80
    assert all(s["durum"] in v.SINAV_DURUMLARI for s in satirlar)
    for d in v.SINAV_DURUMLARI:
        assert sum(s["durum"] == d for s in satirlar) == sinav[d]
    # Ölçülemeyen ya da ölçülmüş ama hükümsüz görev gecti satırlarında yer almaz.
    gecen = {s["no"] for s in satirlar if s["durum"] == "gecti"}
    assert not any(s["no"] in gecen for s in satirlar if s["durum"] in ("olculemedi", "olculdu", "kaldi"))
    assert all("olculemedi" not in (s.get("neden") or "") for s in satirlar if s["durum"] == "gecti")


def _satir(govde, no):
    return next(s for s in govde["sinav_satirlari"] if s["no"] == no)


def test_sinav_gorev_8_davranis_kanitiyla_hukum_alir(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="s8")
    s = _satir(govde, 8)
    kosul = s["olcum"]["kosullar"]
    assert "hafiza_secimde" not in s["olcum"]
    assert len(kosul) == 7
    assert s["durum"] == ("gecti" if all(x is True for x in kosul.values()) else "kaldi")


def test_sinav_sinanamaz_gorev_36_olculemedi(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="s36")
    s = _satir(govde, 36)
    assert s["olcum"]["sekil_blogu"] is False
    assert s["durum"] == "olculemedi"


def test_sinav_sayim_gorev_3_olculdu_gecti_degil(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="s3")
    assert _satir(govde, 3)["durum"] == "olculdu"


def test_sinav_gorev_82_denetim_tutunca_gecti(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="s82")
    assert _satir(govde, 82)["durum"] == "gecti"


def test_sinav_hukmu_tanimsiz_gorev_gecti_olmaz():
    assert v.sinav_hukmu(99, {"herhangi": 1})[0] == "olculdu"
    assert v.sinav_hukmu(8, {})[0] != "gecti"
    assert v.sinav_hukmu(36, {})[0] != "gecti"
    assert v.sinav_hukmu(82, {"kesici": False})[0] == "kaldi"


def test_sinav_dagilimi_ve_kanit_dosyalari(tmp_path):
    govde = v.kos(tmp_path / "s", "sinav-80", iller=["Adana"], run_id="sd")
    say = {d: sum(s["durum"] == d for s in govde["sinav_satirlari"]) for d in v.SINAV_DURUMLARI}
    assert say == {"gecti": 2, "kaldi": 0, "olculdu": 1, "olculemedi": 77}


ONBES = [61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 83, 89, 98, 99, 100]
KIRKDOKUZ = [1, 4, 5, 6, 7, 9, 10, 13, 14, 15, 16, 17, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 33, 34, 35,
             37, 38, 39, 40, 71, 72, 73, 74, 75, 80, 85, 86, 87, 88, 90, 91, 92, 93, 94, 95, 96, 97]


def test_onbes_mevcut_kanit_dogru_konumda_bulunur():
    satir = {s["no"]: s for s in v.sinav_80()}
    for no in ONBES:
        neden = satir[no]["neden"]
        assert "Depodaki kanıt dosyası" in neden, (no, neden)
        assert "reports/agroengine-benchmark-100/" in neden or "scripts/" in neden, (no, neden)
        assert satir[no]["durum"] == "olculemedi"  # dosya varlığı puan ya da geçiş değildir
    assert sk.kanit_yolu("YENI_HIPOTEZLER.md") == "reports/agroengine-benchmark-100/YENI_HIPOTEZLER.md"
    assert sk.kanit_yolu("backup_verify.py") == "scripts/backup_verify.py"


def test_kirkdokuz_gecici_dosya_eksik_kalir():
    satir = {s["no"]: s for s in v.sinav_80()}
    assert len(KIRKDOKUZ) == 49
    for no in KIRKDOKUZ:
        neden = satir[no]["neden"]
        assert "Depoda olmayan kanıt" in neden, (no, neden)
        assert satir[no]["durum"] == "olculemedi"
    assert "topla1.json" in satir[83]["neden"].split("Depoda olmayan kanıt", 1)[1]
    for ad in ("topla1.json", "analiz/hafiza_olc.py", "olcum/OLCUM.json", "scratchpad/b100/docling"):
        assert sk.kanit_yolu(ad) is None


def test_giren_bagimsiz_kaynaktan_ve_gorev_kaybi_tutar_false(tmp_path, monkeypatch):
    govde = v.kos(tmp_path / "a", "sinav-80", iller=["Adana"], run_id="k0")
    assert govde["giren"] == 80 and govde["islenen"] == 80 and govde["tutar"] is True
    asil = v.sinav_80
    monkeypatch.setattr(v, "sinav_80", lambda: asil()[:-1])  # bir sınav satırı kaybolur
    kayip = v.kos(tmp_path / "b", "sinav-80", iller=["Adana"], run_id="k1")
    assert kayip["giren"] == 80 and kayip["islenen"] == 79
    assert kayip["tutar"] is False
    assert v.kapi_nedenleri(kayip)


def test_motor_gorev_kaybi_tutar_false(tmp_path, monkeypatch):
    asil = v.motor_tek
    monkeypatch.setattr(v, "motor_tek", lambda iller, butce_sn=30: asil(iller, butce_sn)[:-1])
    kayip = v.kos(tmp_path / "m", "motor-tek", iller=["Adana", "Konya"], butce_sn=20, run_id="k2")
    assert kayip["giren"] == 10 and kayip["islenen"] == 9
    assert kayip["tutar"] is False


def test_kaynak_olc_ve_durum_olculdu(tmp_path):
    import time
    o = v.kaynak_olc(time.time())
    assert set(o) == {"tepe_rss_mb", "cocuk_tepe_rss_mb", "cpu_kullanici_sn", "cpu_sistem_sn", "duvar_sn", "kaynak"}
    assert o["tepe_rss_mb"] > 0 and o["kaynak"] == "resource.getrusage"
    govde = v.kos(tmp_path / "d", "sinav-80", iller=["Adana"], run_id="kd")
    assert govde["durum"] == "olculdu"
    assert json.loads((tmp_path / "d" / "vps-test.json").read_text(encoding="utf-8"))["durum"] == "olculdu"


def _kapi(dizin):
    return subprocess.run([sys.executable, "-m", "app.vps_pr_test", "--kapi", str(dizin)],
                          cwd=str(KOK), capture_output=True, text=True)


def _temiz():
    return {
        "durum": "olculdu", "tutar": True, "giren": 5, "islenen": 5, "atlanan_sayi": 0,
        "motorlar": {"ortak_muhakeme": {"hata": 0, "zaman_asimi": 0}},
        "kilit": {"durum": "gecti"}, "yeniden": {"durum": "gecti"}, "karisim": {"durum": "gecti"},
        "devir": {"tutar": True, "kilit_hata": 0},
        "sinav": {"gecti": 1, "kaldi": 0, "olculdu": 1, "olculemedi": 78},
        "sinav_satirlari": [{"no": 82, "durum": "gecti"}, {"no": 3, "durum": "olculdu"}, {"no": 1, "durum": "olculemedi"}],
    }


def _yaz(tmp_path, d):
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "vps-test.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_kapi_temiz_sonuc_yesil(tmp_path):
    r = _kapi(_yaz(tmp_path / "t", _temiz()))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "kapi=yesil" in r.stdout


def _boz(alan, deger):
    def f(d):
        hedef = d
        for a in alan[:-1]:
            hedef = hedef[a]
        hedef[alan[-1]] = deger
    return f


@pytest.mark.parametrize("ad,boz", [
    ("durum_olculemedi", _boz(["durum"], "olculemedi")),
    ("durum_basarisiz", _boz(["durum"], "basarisiz")),
    ("tutar_false", _boz(["tutar"], False)),
    ("motor_hata", _boz(["motorlar", "ortak_muhakeme", "hata"], 1)),
    ("motor_zaman_asimi", _boz(["motorlar", "ortak_muhakeme", "zaman_asimi"], 1)),
    ("senaryo_kilit_kaldi", _boz(["kilit", "durum"], "kaldi")),
    ("senaryo_yeniden_kaldi", _boz(["yeniden", "durum"], "kaldi")),
    ("senaryo_karisim_kaldi", _boz(["karisim", "durum"], "kaldi")),
    ("atlanan", _boz(["atlanan_sayi"], 1)),
    ("sinav_kaldi", _boz(["sinav", "kaldi"], 1)),
    ("devir_tutmadi", _boz(["devir", "tutar"], False)),
])
def test_kapi_negatif_kirmizi(tmp_path, ad, boz):
    d = _temiz()
    boz(d)
    r = _kapi(_yaz(tmp_path / ad, d))
    assert r.returncode != 0, (ad, r.stdout, r.stderr)
    assert "::error::" in r.stdout


def test_kapi_dosya_yok_kirmizi(tmp_path):
    tmp_path.mkdir(exist_ok=True)
    r = _kapi(tmp_path / "yok")
    assert r.returncode != 0


def test_kapi_gercek_sinav_kosusu_gorev_8_gecerse_yesil(tmp_path):
    govde = v.kos(tmp_path / "g", "sinav-80", iller=["Adana"], run_id="kg")
    r = _kapi(tmp_path / "g")
    if govde["sinav"]["kaldi"] == 0:
        assert r.returncode == 0, r.stdout
    else:
        assert r.returncode != 0


def test_kapi_gorev_8_davranis_bozulursa_kirmizi(tmp_path, monkeypatch):
    from app import sinav_kanit as sk
    asil = sk._sabit_secim_bir_kez

    def bozuk():
        kosul, olcum = asil()
        kosul = {**kosul, "2_yeterli_gecmis_verimsiz_atlanir": False}
        return kosul, olcum

    monkeypatch.setattr(sk, "_sabit_secim_bir_kez", bozuk)
    govde = v.kos(tmp_path / "g", "sinav-80", iller=["Adana"], run_id="kb")
    assert _satir(govde, 8)["durum"] == "kaldi" and govde["sinav"]["kaldi"] == 1
    r = _kapi(tmp_path / "g")
    assert r.returncode == 1 and "sınav kaldı 1" in r.stdout


def test_workflow_kapi_cagirir():
    yml = (KOK / ".github" / "workflows" / "pr-vps-test.yml").read_text(encoding="utf-8")
    assert "python3 -m app.vps_pr_test --kapi cikti" in yml


def test_kabuk_ornekleyici_trap():
    sh = (KOK / "scripts" / "server" / "pr_vps_test.sh").read_text(encoding="utf-8")
    assert "trap ornekleyici_durdur EXIT" in sh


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


@pytest.mark.parametrize("ad,boz", [
    ("siniflandirma_olculemedi", lambda d: d.update({"senaryo": "siniflandirma", "siniflandirma": {"durum": "olculemedi", "neden": "hazine kopyası yok"}})),
    ("siniflandirma_basarisiz", lambda d: d.update({"senaryo": "siniflandirma", "siniflandirma": {"durum": "basarisiz", "neden": "hata", "tutar": False}})),
    ("siniflandirma_tutar_false", lambda d: d.update({"senaryo": "siniflandirma", "siniflandirma": {"durum": "olculdu", "tutar": False, "giren": 5, "islenen": 4, "atlanan_sayi": 0}})),
    ("siniflandirma_eksik", lambda d: d.update({"senaryo": "siniflandirma"})),
])
def test_kapi_siniflandirma_negatif_kirmizi(tmp_path, ad, boz):
    d = _temiz()
    boz(d)
    r = _kapi(_yaz(tmp_path / ad, d))
    assert r.returncode != 0, (ad, r.stdout, r.stderr)
    assert "::error::" in r.stdout


def test_kapi_siniflandirma_basarili_yesil(tmp_path):
    d = _temiz()
    d["senaryo"] = "siniflandirma"
    d["siniflandirma"] = {"durum": "olculdu", "tutar": True, "giren": 10, "islenen": 10, "atlanan_sayi": 0}
    r = _kapi(_yaz(tmp_path / "sf_ok", d))
    assert r.returncode == 0 and "kapi=yesil" in r.stdout


def test_siniflandirma_hazine_yoksa_sessiz_yesil_olmaz(tmp_path, monkeypatch):
    monkeypatch.delenv("HAZINE_KOPYA", raising=False)
    monkeypatch.delenv("HAZINE_JSONL_DIZIN", raising=False)
    monkeypatch.delenv("HAZINE_JSONL_HATA", raising=False)
    kod = v.main(["--cikti", str(tmp_path / "s"), "--senaryo", "siniflandirma", "--run-id", "sf-yok"])
    assert kod == 1
    d = json.loads((tmp_path / "s" / "vps-test.json").read_text(encoding="utf-8"))
    assert d["durum"] == "olculemedi"
    assert d["siniflandirma"]["durum"] == "olculemedi"
    assert d["giren"] == 1 and d["islenen"] == 0 and d["atlanan_sayi"] == 1
    r = _kapi(tmp_path / "s")
    assert r.returncode == 1 and "::error::" in r.stdout


def test_siniflandirma_pc_import_hatasi_sessiz_sifir_olmaz(tmp_path, monkeypatch):
    sahte_db = tmp_path / "h.duckdb"
    sahte_db.write_bytes(b"")
    monkeypatch.setenv("HAZINE_KOPYA", str(sahte_db))
    monkeypatch.setenv("HAZINE_JSONL_HATA", "pc_import kopyalanamadi")
    r1 = v.siniflandirma(tmp_path / "c1")
    assert r1["durum"] == "olculemedi" and "pc_import" in r1["neden"]
    monkeypatch.delenv("HAZINE_JSONL_HATA", raising=False)
    monkeypatch.setenv("HAZINE_JSONL_DIZIN", str(tmp_path / "yok_dizin"))
    r2 = v.siniflandirma(tmp_path / "c2")
    assert r2["durum"] == "olculemedi" and "pc_import" in r2["neden"]


def test_kabuk_hazine_tutarli_ve_pc_import_kopyadan():
    sh = (KOK / "scripts" / "server" / "pr_vps_test.sh").read_text(encoding="utf-8")
    assert "hazine_tutarli_kopyala" in sh
    assert 'HAZINE_JSONL_DIZIN="$PROD_STATE/pc_import"' not in sh
    assert 'PC_KOPYA="$RUN/pc_import_kopya"' in sh


# ---------------------------------------------------------------- KRO eksik senaryosu

def _eksik_db(yol):
    duckdb = pytest.importorskip("duckdb")
    c = duckdb.connect(str(yol))
    c.execute("CREATE TABLE intake_versions(identity VARCHAR, digest VARCHAR, payload VARCHAR, first_seen VARCHAR)")
    c.execute("INSERT INTO intake_versions VALUES ('h1','d1',?, '2026-12-01')",
              [json.dumps({"title": "Buğday pası Adana'da fungisit", "url": "https://n.example/1", "status": "unverified"})])
    c.close()
    return yol


def test_eksik_ve_siniflandirma_kopya_yoksa_olculemedi(tmp_path, monkeypatch):
    monkeypatch.delenv("HAZINE_KOPYA", raising=False)
    assert v.eksik(tmp_path)["durum"] == "olculemedi"
    assert v.siniflandirma(tmp_path)["durum"] == "olculemedi"


def test_eksik_kopya_uzerinde_olculur_ve_kapi_yesil(tmp_path, monkeypatch):
    monkeypatch.setenv("HAZINE_KOPYA", str(_eksik_db(tmp_path / "kopya.duckdb")))
    r = v.eksik(tmp_path)
    assert r["durum"] == "olculdu" and r["tutar"] is True and r["teknik_hata"] == 0
    assert r["kayit"] >= 1 and (tmp_path / "eksik" / "kuyruk.sqlite").exists()
    kod = v.main(["--cikti", str(tmp_path / "kosu"), "--senaryo", "eksik", "--run-id", "e-ok"])
    d = json.loads((tmp_path / "kosu" / "vps-test.json").read_text(encoding="utf-8"))
    assert kod == 0 and d["durum"] == "olculdu"
    assert d["giren"] == 1 and d["islenen"] == 1 and d["atlanan_sayi"] == 0 and d["tutar"] is True
    k = _kapi(tmp_path / "kosu")
    assert k.returncode == 0 and "kapi=yesil" in k.stdout


def test_eksik_kopya_yoksa_kosu_ve_kapi_kirmizi(tmp_path, monkeypatch):
    monkeypatch.delenv("HAZINE_KOPYA", raising=False)
    kod = v.main(["--cikti", str(tmp_path / "kosu"), "--senaryo", "eksik", "--run-id", "e-yok"])
    d = json.loads((tmp_path / "kosu" / "vps-test.json").read_text(encoding="utf-8"))
    assert kod == 1 and d["durum"] == "olculemedi" and d["eksik"]["durum"] == "olculemedi"
    # Başarısız eksik koşusu atlanan sayılır: giren 1 = işlenen 0 + atlanan 1 (siniflandirma ile aynı muhasebe).
    assert d["giren"] == 1 and d["islenen"] == 0 and d["atlanan_sayi"] == 1
    k = _kapi(tmp_path / "kosu")
    assert k.returncode == 1 and "::error::" in k.stdout and "kapi=yesil" not in k.stdout
    assert "durum=olculemedi" in k.stdout and "atlanan_sayi=1" in k.stdout


def _eksik_temiz():
    d = _temiz()
    d.update({"senaryo": "eksik", "giren": 1, "islenen": 1, "atlanan_sayi": 0})
    d["eksik"] = {"durum": "olculdu", "tutar": True, "teknik_hata": 0, "kayit": 10}
    return d


def test_kapi_eksik_temiz_yesil(tmp_path):
    r = _kapi(_yaz(tmp_path / "e_ok", _eksik_temiz()))
    assert r.returncode == 0 and "kapi=yesil" in r.stdout


TEMEL_YESIL = {"durum": "olculdu", "tutar": True, "giren": 1, "islenen": 1, "atlanan_sayi": 0}


@pytest.mark.parametrize("ad,boz,beklenen", [
    ("eksik_sonucu_yok", lambda d: d.pop("eksik"), "eksik sonucu eksik"),
    ("eksik_olculemedi", lambda d: d.update({"eksik": {"durum": "olculemedi", "neden": "hazine kopyası yok"}}),
     "hazine kopyası yok"),
    ("eksik_basarisiz", lambda d: d["eksik"].update({"durum": "basarisiz", "neden": "hata"}), "eksik: hata"),
    ("eksik_tutar_false", lambda d: d["eksik"].update({"tutar": False}), "eksik tutar=False"),
    ("eksik_teknik_hata", lambda d: d["eksik"].update({"teknik_hata": 2}), "eksik teknik_hata=2"),
    ("eksik_teknik_hata_yok", lambda d: d["eksik"].pop("teknik_hata"), "eksik teknik_hata=None"),
    ("eksik_nesne_degil", lambda d: d.update({"eksik": "bozuk"}), "nesne değil"),
])
def test_kapi_eksik_negatif_kirmizi(tmp_path, ad, boz, beklenen):
    # Üst düzey durum/tutar/atlanan temiz bırakılır: kırmızı yalnız eksik denetiminden gelmeli.
    d = _eksik_temiz()
    d.update(TEMEL_YESIL)
    boz(d)
    assert v.kapi_nedenleri(d) == [n for n in v.kapi_nedenleri(d) if n.startswith("eksik")]
    assert any(beklenen in n for n in v.kapi_nedenleri(d)), (ad, v.kapi_nedenleri(d))
    r = _kapi(_yaz(tmp_path / ad, d))
    assert r.returncode != 0, (ad, r.stdout, r.stderr)
    assert "::error::" in r.stdout and "kapi=yesil" not in r.stdout


def test_kabuk_eksik_senaryosu_tutarli_kopya_kullanir():
    sh = (KOK / "scripts" / "server" / "pr_vps_test.sh").read_text(encoding="utf-8")
    assert 'if [ "$SENARYO" = "siniflandirma" ] || [ "$SENARYO" = "eksik" ] || [ "$SENARYO" = "kimlik-v2" ]; then' in sh
    assert "hazine_tutarli_kopyala" in sh
    assert 'cp "$PROD_STATE/research.duckdb"' not in sh
