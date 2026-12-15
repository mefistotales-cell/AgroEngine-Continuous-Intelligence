"""24 saatlik sunucu testi yürütücüsü: karar işlevleri, kısa gerçek koşu ve raporlar (ağ yok)."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import stres_yurutucu as sy


ESIK = {"bellek_bos_min_pct": 15, "bellek_kritik_pct": 6, "swap_max_mb": 1024, "disk_max_pct": 85,
        "psi_avg10_max": 20, "cgroup_bos_min_mb": 700, "cgroup_kritik_mb": 200}


def olcum(**k):
    o = {"toplam_mb": 4000, "bos_mb": 2000, "swap_mb": 0, "disk_pct": 40, "psi": 0.0, "cgroup": None}
    o.update(k)
    return o


def test_test_olcumu_uc_gb_de_kritik_yirmi_gb_de_serbest():
    # 14-15 Aralık: cgroup kullanımı en çok 2923 MB. 3 GB sınırda boş yer 200 MB altında (baskı 3);
    # 20 GB sınırda aynı kullanım 700 MB boş eşiğinin üstünde kalır (baskı 0). Konak eşiği ayrı.
    assert sy.baski(olcum(bos_mb=853, cgroup={"kullanim_mb": 2923, "sinir_mb": 3072}), ESIK) == 3
    assert sy.baski(olcum(bos_mb=853, cgroup={"kullanim_mb": 2923, "sinir_mb": 20480}), ESIK) == 0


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
    assert sy.kapasite_ayarla(4, 0, 50, esz) == 5
    assert sy.kapasite_ayarla(4, 1, 50, esz) == 3
    assert sy.kapasite_ayarla(12, 0, 90, esz) == 12
    assert sy.kapasite_ayarla(2, 2, 90, esz) == 2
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


def test_hata_ozeti_anahtari_silmez_gosterir():
    assert sy.hata_ozeti("satir\nHTTP 429 erişim veya kota engeli api_key=GIZLI123") == "HTTP 429 erişim veya kota engeli api_key=***"
    assert "GIZLI123" not in sy.hata_ozeti("api_key=GIZLI123")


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
    assert (tmp_path / "stres" / "reports" / "HOURLY_REPORTS" / "saat-01.md").exists()
    gor = sy.csv_oku(tmp_path / "stres" / "gorevler.csv")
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
    assert "HTTP 429" in (rap / "ERROR_REPORT.md").read_text()


def test_bilim_gaps_dosyasi_yokken_baslamaz(tmp_path):
    y = sy.Yurutucu(sy.yukle(), tmp_path)
    bilim = next(g for g in y.gorevler if g["ad"] == "bilim")
    assert bilim["kosul_dosya"].endswith("gaps-report.json") and "{OUT}" not in bilim["kosul_dosya"]
    durum = {bilim["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0}}
    assert sy.adaylar([bilim], durum, set(), 10, []) == []
    Path(bilim["kosul_dosya"]).parent.mkdir(parents=True, exist_ok=True)
    Path(bilim["kosul_dosya"]).write_text("{}", encoding="utf-8")
    assert sy.adaylar([bilim], durum, set(), 10, []) == ["bilim"]
    tam = next(g for g in y.gorevler if g["ad"] == "tam_metin")
    assert tam["zaman_asimi_sn"] == 900


def test_cikti_ozeti_hata_metnini_gosterir(tmp_path):
    p = tmp_path / "discovery.json"
    p.write_text(json.dumps({"errors": [[1, "HTTP 429 erişim veya kota engeli"]], "records": []}), encoding="utf-8")
    metin = sy.cikti_ozeti(p)
    assert "errors: 1" in metin and "HTTP 429" in metin and "records: 0" in metin


def test_yeniden_baslamada_ayni_pencere(tmp_path):
    y = sy.Yurutucu(kisa_cfg(), tmp_path)
    o1 = y.oturum()
    o2 = sy.Yurutucu(kisa_cfg(), tmp_path).oturum()
    assert o1["baslangic"] == o2["baslangic"] and o1["publish_enabled"] is False


def test_yapilandirma_motorlari_kapsar():
    cfg = sy.yukle()
    motorlar = {m for g in cfg["gorevler"] for m in g["motorlar"]}
    assert motorlar == set(sy.MOTORLAR)
    assert cfg["publish_enabled"] is False and cfg["eszamanlilik"]["agir_max"] == 1
    for g in cfg["gorevler"]:
        if g["tur"] == "agir":
            assert "docling" in g["kilitler"]
        komut = " ".join(g.get("komut") or [x for k in g["komutlar"] for x in k])
        assert "data/archive" not in komut and "publish" not in komut


def test_sinav_raporu_puan_uydurmaz(tmp_path):
    md = sy.sinav_raporu(tmp_path)
    assert "ölçülemedi" in md and "kanıt incelemesi bekliyor" in md


def test_motor_sarmalayicilari_agsiz(tmp_path):
    for ad in ("toprak_sulama", "iklim", "hayvancilik"):
        r = sy.SARMALAYICILAR[ad](tmp_path / "m")
        assert isinstance(r, dict)
    assert (tmp_path / "m" / "iklim.json").exists()
    g = sy.motor_grafik(tmp_path / "m", state=tmp_path)
    assert g["durum"] == "girdi_yok"
