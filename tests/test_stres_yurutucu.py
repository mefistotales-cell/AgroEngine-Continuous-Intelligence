"""24 saatlik sunucu testi yürütücüsü: karar işlevleri, kısa gerçek koşu ve raporlar (ağ yok)."""
import json
import sys
import time
from datetime import datetime, timedelta, timezone

from app import stres_yurutucu as sy


ESIK = {"bellek_bos_min_pct": 15, "bellek_kritik_pct": 6, "swap_max_mb": 1024, "disk_max_pct": 85,
        "psi_avg10_max": 20, "cgroup_bos_min_mb": 700, "cgroup_kritik_mb": 200}


def olcum(**k):
    o = {"toplam_mb": 4000, "bos_mb": 2000, "swap_mb": 0, "disk_pct": 40, "psi": 0.0, "cgroup": None}
    o.update(k)
    return o


def test_baski_seviyeleri():
    assert sy.baski(olcum(), ESIK) == 0
    assert sy.baski(olcum(bos_mb=500), ESIK) == 1          # %12,5 boş
    assert sy.baski(olcum(bos_mb=200), ESIK) == 3          # %5 boş: kritik
    assert sy.baski(olcum(disk_pct=86), ESIK) == 2         # disk %85 üstü: yeni görev yok
    assert sy.baski(olcum(swap_mb=2000), ESIK) == 2
    assert sy.baski(olcum(cgroup={"kullanim_mb": 2500, "sinir_mb": 3072}), ESIK) == 1
    assert sy.baski(olcum(cgroup={"kullanim_mb": 2950, "sinir_mb": 3072}), ESIK) == 3


def test_kapasite_ve_adaylar():
    esz = {"hafif_min": 2, "hafif_max": 12, "cpu_bos_artir_pct": 15}
    assert sy.kapasite_ayarla(4, 0, 50, esz) == (5, "is_bekliyor")
    assert sy.kapasite_ayarla(4, 1, 50, esz) == (3, "baski")
    assert sy.kapasite_ayarla(12, 0, 90, esz) == (12, "tavanda")
    assert sy.kapasite_ayarla(2, 2, 90, esz) == (2, "baski")
    assert sy.kapasite_ayarla(6, 0, 90, esz, hazir=0) == (5, "is_yok")
    hizli = {**esz, "artir_adim": 4}
    assert sy.kapasite_ayarla(4, 0, 50, hizli, hazir=10) == (8, "is_bekliyor")
    assert sy.kapasite_ayarla(10, 1, 50, hizli, hazir=10) == (9, "baski")
    gorevler = [{"ad": "a", "motorlar": ["bilimsel"], "kilitler": ["db"]},
                {"ad": "b", "motorlar": ["iklim"], "kilitler": []},
                {"ad": "c", "motorlar": ["patent"], "kilitler": [], "kosul_dosya": "/yok/boyle/dosya"}]
    durum = {g["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0} for g in gorevler}
    assert sy.adaylar(gorevler, durum, set(), 10, ["iklim"]) == ["b", "a"]   # öncelik önce, koşulsuz dosya atlanır
    assert sy.adaylar(gorevler, durum, {"db"}, 10, []) == ["b"]              # kilit doluysa başlamaz
    durum["b"]["askida"] = True
    assert sy.adaylar(gorevler, durum, set(), 10, []) == ["a"]


def test_hata_sinifi():
    assert sy.hata_sinifi("HTTP 429 Too Many Requests", 1) == "429"
    assert sy.hata_sinifi("", 124) == "zaman_asimi"
    assert sy.hata_sinifi("robots.txt izin vermiyor", 1) == "robots"
    assert sy.hata_sinifi("bilinmeyen", 1) == "diger"


def test_istatistik_ve_yer_tutucu():
    st = sy.ozet_istatistik(["10", "20", "30", "", "x"])
    assert st == {"ort": 20.0, "min": 10.0, "max": 30.0, "p95": 30.0, "n": 3}
    assert sy.yer_tut(["{PY}", "-m", "{OUT}/a"], {"PY": "p", "OUT": "/o"}) == ["p", "-m", "/o/a"]


def kisa_cfg():
    py = sys.executable
    return {"aciklama": "deneme", "publish_enabled": False, "sure_saat": 0.004, "ornekleme_sn": 1, "deneme_max": 2,
            "esikler": {**ESIK, "bellek_bos_min_pct": 0, "bellek_kritik_pct": 0, "swap_max_mb": 10 ** 9, "disk_max_pct": 100,
                        "psi_avg10_max": 1000, "cgroup_bos_min_mb": 0, "cgroup_kritik_mb": 0},
            "eszamanlilik": {"hafif_bas": 4, "hafif_min": 1, "hafif_max": 4, "agir_max": 1, "cpu_bos_artir_pct": 15},
            "asamalar": [{"ad": "tek", "bas_saat": 0, "bit_saat": 1, "oncelik": []}],
            "gorevler": [
                {"ad": "iyi", "motorlar": ["iklim"], "tur": "cpu", "kilitler": ["db"], "aralik_dk": 1, "zaman_asimi_sn": 30,
                 "komut": [py, "-c", "print('tamam')"]},
                {"ad": "zincir", "motorlar": ["bilimsel"], "tur": "ag", "kilitler": [], "aralik_dk": 1, "zaman_asimi_sn": 30,
                 "komutlar": [[py, "-c", "print(1)"], [py, "-c", "import sys; sys.exit(3)"]]},
                {"ad": "kotu", "motorlar": ["patent"], "tur": "agir", "kilitler": ["docling"], "aralik_dk": 1, "zaman_asimi_sn": 30,
                 "komut": [py, "-c", "import sys; print('HTTP 429'); sys.exit(1)"]},
            ]}


def test_kisa_gercek_kosu_ve_raporlar(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    assert y.kos() == 0
    gor = sy.csv_oku(tmp_path / "stres" / "reports" / "gorevler.csv")
    durum = {(r["gorev"], r["durum"]) for r in gor}
    assert ("iyi", "ok") in durum
    assert ("zincir", "hata") in durum          # zincirde bir adım başarısızsa zincir başarısız
    assert any(r["gorev"] == "kotu" and r["hata_sinifi"] == "429" for r in gor)
    rap = tmp_path / "stres" / "reports"
    for ad in ("BASELINE.md", "LIVE_STATUS.json", "FINAL_REPORT.md", "MOTOR_PERFORMANCE.csv", "ERROR_REPORT.md",
               "SCIENCE_REPORT.md", "PATENT_REPORT.md", "LIVESTOCK_REPORT.md", "COST_REPORT.md", "TECHNOLOGY_REPORT.md",
               "LEARNING_REPORT.md", "IMPROVEMENT_PLAN.md"):
        assert (rap / ad).exists(), ad
    assert json.loads((rap / "LIVE_STATUS.json").read_text())["publish_enabled"] is False
    mp = {r["motor"]: r["durum"] for r in sy.csv_oku(rap / "MOTOR_PERFORMANCE.csv")}
    assert mp["iklim"] == "gercek_gorev" and mp["patent"] == "baslatildi_basarisiz" and mp["hayvancilik"] == "gorev_yok"
    assert len(mp) == 23
    # saatlik rapor: 11 soru
    bas = datetime.now(timezone.utc) - timedelta(hours=1)
    sy.saatlik_rapor(y, bas, 1)
    md = (rap / "HOURLY_REPORTS" / "saat-01.md").read_text()
    for i in range(1, 12):
        assert f"{i}. **" in md
    assert "Başarısız ve ölçülemeyen hiçbir şey başarılı sayılmadı" in (rap / "FINAL_REPORT.md").read_text()


def test_kalici_gorev_hemen_tekrarlanmaz(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    assert y.kos() == 0
    y2 = sy.Yurutucu(kisa_cfg(), tmp_path)
    assert y2.durum["iyi"]["sonraki"] > time.time()
    assert "iyi" not in sy.adaylar(y2.gorevler, y2.durum, set(), time.time(), [])
    assert all(r.get("tekrar") and r.get("sonraki") for r in sy.csv_oku(tmp_path / "stres" / "reports" / "gorevler.csv"))
    assert json.loads((tmp_path / "stres" / "durum" / "oturum.json").read_text())["asama"] == "tek"


def test_yeniden_baslamada_ayni_pencere(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    o1 = y.oturum()
    (y.rap / "FINAL_REPORT.md").write_text("bu kosu", encoding="utf-8")
    o2 = sy.Yurutucu(kisa_cfg(), tmp_path).oturum()
    assert o1["baslangic"] == o2["baslangic"] and o1["publish_enabled"] is False
    assert (y.rap / "FINAL_REPORT.md").read_text(encoding="utf-8") == "bu kosu"


def test_yeni_kosu_rapor_klasoru_bu_kosuya_ait(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    o1 = y.oturum()
    (y.rap / "FINAL_REPORT.md").write_text("eski kosu", encoding="utf-8")
    (y.s / "gorevler.csv").write_text("bitis,gorev\n", encoding="utf-8")
    (y.dur / "oturum.json").unlink()
    time.sleep(1.1)
    y2 = sy.Yurutucu(kisa_cfg(), tmp_path)
    o2 = y2.oturum()
    assert o2["baslangic"] != o1["baslangic"]
    final = (y2.rap / "FINAL_REPORT.md").read_text(encoding="utf-8")
    assert "eski kosu" not in final and o2["baslangic"] in final
    saat = (y2.rap / "HOURLY_REPORTS" / "saat-23.md").read_text(encoding="utf-8")
    assert o2["baslangic"] in saat and "henüz dolmadı" in saat
    bu = (y2.rap / "BU_KOSU.md").read_text(encoding="utf-8")
    assert "önceki testten" not in bu and "gorevler.csv" in bu
    assert (y2.rap / "gorevler.csv").exists() and not (y2.s / "gorevler.csv").exists()
    kosu = json.loads((y2.rap / "KOSU.json").read_text(encoding="utf-8"))
    assert kosu["baslangic"] == o2["baslangic"] and kosu["publish_enabled"] is False


def test_yapilandirma_motorlari_kapsar():
    cfg = sy.yukle()
    motorlar = {m for g in cfg["gorevler"] for m in g["motorlar"]}
    assert motorlar == set(sy.MOTORLAR)
    assert cfg["publish_enabled"] is False and cfg["eszamanlilik"]["agir_max"] == 4
    assert cfg["eszamanlilik"]["hafif_max"] == 20
    ad = {g["ad"]: g for g in cfg["gorevler"]}
    assert ad["kaynak_kesfi"]["aralik_dk"] == 24 * 60
    assert ad["kuresel_kesif"]["aralik_dk"] == 24 * 60
    assert "borsa" not in ad  # borsa bültenleri Çukurova Defteri deposunda okunur
    assert ad["piyasa"]["aralik_dk"] == 7 * 24 * 60
    assert ad["derin_arastirma"]["aralik_dk"] == 24 * 60 and ad["derin_arastirma"]["kilitler"] == []
    assert ad["agris"]["aralik_dk"] == 7 * 24 * 60
    assert ad["tob_erisim"]["aralik_dk"] == 60 and ad["tob_belge"]["aralik_dk"] == 60
    assert ad["tam_metin"]["atlandi_dk"] == 30 and ad["grafik"]["atlandi_dk"] == 120
    assert ad["tam_metin"]["kilitler"] == ["db_oku", "docling"]
    assert ad["tam_metin"]["zaman_asimi_sn"] == 900
    assert ad["tam_metin"]["komut"][ad["tam_metin"]["komut"].index("--limit") + 1] == "4"
    assert ad["maliyet_kesif"]["tur"] == "ag" and "--asama" in ad["maliyet_kesif"]["komut"]
    assert ad["maliyet_belge"]["tur"] == "agir" and "docling" in ad["maliyet_belge"]["kilitler"]
    assert ad["kuyruk_kesfi"]["kilitler"] == ["kuyruk_kesif"]
    assert ad["kuyruk_kesfi"]["komut"][ad["kuyruk_kesfi"]["komut"].index("--butce-sn") + 1] == "240"
    for g in cfg["gorevler"]:
        for alan in ("gundem_alani", "gundem_neden", "kaynak", "kapsam", "il_kapsami"):
            assert str(g.get(alan) or "").strip(), (g["ad"], alan)
    assert ad["haber_zinciri"]["kilitler"] == []
    assert ad["haber_db"]["kilitler"] == ["db", "yz"]
    assert ad["haber_db"]["kosul_dosya"].endswith("gaps-registry.json")
    assert ad["tob_erisim"]["komut"][ad["tob_erisim"]["komut"].index("--parti") + 1] == "30"
    for g in cfg["gorevler"]:
        if g["tur"] == "agir":
            assert "docling" in g["kilitler"]
        komut = " ".join(g.get("komut") or [x for k in g["komutlar"] for x in k])
        assert "data/archive" not in komut and "publish" not in komut


def test_sinav_raporu_puan_uydurmaz(tmp_path):
    md = sy.sinav_raporu(tmp_path)
    assert "ölçülemedi" in md and "kanıt incelemesi bekliyor" in md
    assert "puan uydurmaz" in md
    (tmp_path / "sinav-kabul.json").write_text(json.dumps({
        "publish_enabled": False, "puan": None,
        "sayim": {"basarili": 3, "basarisiz": 1, "atlandi": 2, "engel": 4},
    }), encoding="utf-8")
    md = sy.sinav_raporu(tmp_path)
    assert "basarili: 3" in md and "engel: 4" in md
    assert "katalog puanı değildir" in md or "puanı değildir" in md


def test_gorev_sonucu_atlandi_ve_cikti():
    assert sy.gorev_sonucu('{"atlandi": "saat dolmadi"}') == ("atlandi", 0)
    assert sy.gorev_sonucu("DERIN_ARASTIRMA atlandı: bugün çalıştı") == ("atlandi", 0)
    assert sy.gorev_sonucu("[]") == ("atlandi", 0)
    assert sy.gorev_sonucu('SCIENCE_EVIDENCE {"selected": 0, "processed": 0}') == ("atlandi", 0)
    assert sy.gorev_sonucu('{"durum": "girdi_yok", "islenen": 0}') == ("atlandi", 0)
    assert sy.gorev_sonucu('{"calisti": false}') == ("atlandi", 0)
    assert sy.gorev_sonucu('KUYRUK {"yeni": 0, "talep_artti": 0, "ayni": 4}') == ("atlandi", 0)
    assert sy.gorev_sonucu('KURESEL_ACIK_VERI {"psd": {"durum": "atlandi"}, "fao": {"durum": "atlandi"}}') == ("atlandi", 0)
    durum, sayi = sy.gorev_sonucu('{"selected": 2, "processed": 1}')
    assert durum is None and sayi == 1
    assert sy.gorev_sonucu("tamam") == (None, None)
    assert sy.gorev_sonucu('KUYRUK {"yeni": 0, "talep_artti": 0}\nDENEYIM {"yeni_kosu": 2, "veri_yok": 0, "hata": 0}')[0] is None


def test_docling_kilidi_sayilir_ve_bekleyen_yazilir():
    assert sy.dolu_kilitler({"docling": 3, "db": 1}, 4) == {"db", "db_oku"}
    assert "docling" in sy.dolu_kilitler({"docling": 4}, 4)
    assert sy.dolu_kilitler({"db_oku": 3}, 4) == {"db"}
    assert "db_oku" not in sy.dolu_kilitler({"db_oku": 3}, 4)
    gorevler = [
        {"ad": "a", "motorlar": ["pdf_belge"], "kilitler": ["docling"]},
        {"ad": "b", "motorlar": ["bilimsel"], "kilitler": ["db"]},
    ]
    durum = {g["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0} for g in gorevler}
    assert sy.kilit_bekleyen(gorevler, durum, {"db": 1}, 10, 4) == [{"gorev": "b", "kilit": "db"}]
    assert sy.adaylar(gorevler, durum, sy.dolu_kilitler({"db": 1}, 4), 10, []) == ["a"]


def test_atlandi_basari_sayilmaz(tmp_path):
    cfg = kisa_cfg()
    cfg["gorevler"] = [{
        "ad": "bos", "motorlar": ["iklim"], "tur": "cpu", "kilitler": [], "gundem_alani": "diger",
        "aralik_dk": 1, "atlandi_dk": 50, "zaman_asimi_sn": 30,
        "komut": [sys.executable, "-c", "print('{{\"atlandi\": \"saat dolmadi\"}}')"],
    }]
    cfg["sure_saat"] = 0.003
    y = sy.Yurutucu(cfg, tmp_path)
    assert y.kos() == 0
    gor = sy.csv_oku(tmp_path / "stres" / "reports" / "gorevler.csv")
    assert gor and all(r["durum"] == "atlandi" and r["cikti_sayisi"] == "0" for r in gor)
    assert gor[0]["kosu"]
    mp = {r["motor"]: r for r in sy.csv_oku(tmp_path / "stres" / "reports" / "MOTOR_PERFORMANCE.csv")}
    assert mp["iklim"]["durum"] == "atlandi" and mp["iklim"]["basarili"] == "0"
    metin = (tmp_path / "stres" / "reports" / "FINAL_REPORT.md").read_text(encoding="utf-8")
    assert "atlandı" in metin
    o = json.loads((tmp_path / "stres" / "durum" / "oturum.json").read_text(encoding="utf-8"))
    sy.nihai_rapor(y, o, erken=True)
    assert "erken durduruldu" in (tmp_path / "stres" / "reports" / "FINAL_REPORT.md").read_text(encoding="utf-8")
    sonraki = datetime.strptime(gor[-1]["sonraki"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    assert sonraki > datetime.now(timezone.utc) + timedelta(minutes=40)


def test_motor_sarmalayicilari_agsiz(tmp_path):
    for ad in ("toprak_sulama", "iklim", "hayvancilik"):
        r = sy.SARMALAYICILAR[ad](tmp_path / "m")
        assert isinstance(r, dict)
    assert (tmp_path / "m" / "iklim.json").exists()
    g = sy.motor_grafik(tmp_path / "m", state=tmp_path)
    assert g["durum"] == "girdi_yok"


def test_tanimli_alan_bos_kalmaz(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    assert y.kos() == 0
    gor = sy.csv_oku(tmp_path / "stres" / "reports" / "gorevler.csv")
    assert gor
    for r in gor:
        assert sy.stres_olcu.bos_alanlar(r) == [], r
    mp = sy.csv_oku(tmp_path / "stres" / "reports" / "MOTOR_PERFORMANCE.csv")
    assert len(mp) == 23
    for r in mp:
        assert sy.stres_olcu.bos_alanlar(r, sy.stres_olcu.MOTOR_ALANLARI) == [], r
    assert sy.stres_olcu.bos_alanlar({"gorev": "", "bitis": "x"}, ("gorev", "bitis")) == ["gorev"]


def test_zaman_asimi_ayri_sinif_ve_olculemeyen_sifir_degil():
    assert sy.stres_olcu.sonuc_durumu(124, None, None, "", False) == ("zaman_asimi", "zaman_asimi")
    assert sy.stres_olcu.sonuc_durumu(1, None, None, "429", False) == ("hata", "")
    assert sy.stres_olcu.olcum_hucre(None) == ("olculemedi", "olculemedi")
    assert sy.stres_olcu.olcum_hucre(0) == (0, "olculdu")
    olcum = sy.gorev_olcum('{"dogrulanan": 2, "processed": 1, "devam": true}')
    assert olcum["dogrulama"] == 2 and olcum["devam"] is True and olcum["cikti"] == 1
    satirlar = sy.stres_olcu.motor_olculeri(
        [{"motorlar": "bilimsel|pdf_belge", "durum": "ok", "cikti_sayisi": "3", "cikti_olcum": "olculdu",
          "dogrulama": "olculemedi", "dogrulama_olcum": "olculemedi", "sure_sn": "4", "tepe_rss_mb": "10", "cpu_sn": "1"}],
        ["bilimsel"], sy.ozet_istatistik)
    assert satirlar[0]["cikti"] == 3 and satirlar[0]["dogrulama"] == "olculemedi" and satirlar[0]["paylasilan"] == "evet"


def test_bellek_kurbani_en_yuksek_rss(tmp_path):
    def gorev(ad, tur, pid, bas):
        class P:
            pass
        p = P()
        p.pid = pid
        return {"g": {"ad": ad, "tur": tur}, "p": p, "bas": bas}
    hafif = gorev("tuik", "ag", 1, 10)
    agir = gorev("tam_metin", "agir", 2, 1)
    sec = sy.stres_olcu.kurban_sec([hafif, agir], lambda pid: 100 if pid == 2 else 5)
    assert sec["g"]["ad"] == "tam_metin"
    assert sy.stres_olcu.bellek_durdur_gerekli(0, 10, 60) is False
    assert sy.stres_olcu.bellek_durdur_gerekli(0, 61, 60) is True
