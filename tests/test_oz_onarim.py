"""Kendi kendini düzeltme (öz onarım) Seviye 1 ve 2 (editör onayı, 21 Aralık 2026).

Teşhis, 21 Aralık 2026'da gerçek CI ve iş akışı günlüklerinde görülen satırlarla sınanır. Devre kesici, aynı gün
Server sync'in 20'den fazla kez aynı 90 MB hatasıyla boşuna yeniden başlatılması senaryosuyla sınanır.
"""
import json
from datetime import datetime, timezone

from app import github_watch as gw
from app import oz_onarim as oz

NOW = datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc)


def kosu(conclusion, status="completed", event="workflow_dispatch", dal="main", n=1):
    return {"status": status, "conclusion": conclusion, "event": event, "head_branch": dal,
            "html_url": f"https://github.com/o/r/actions/runs/{n}"}


# --- Seviye 2: teşhis ---

def test_teshis_gercek_gunluk_satirlari():
    boyut = ("RuntimeError: Arşiv boyut/varlık denetimi başarısız (stage=server-sync:ingest-sonrasi): "
             "file=research.duckdb bytes=117977088 limit=90000000 status=SINIR_USTU")
    t = oz.teshis("önce\n" + boyut + "\nsonra")
    assert t["imza"] == "arsiv_boyut_siniri" and t["tur"] == "kalici" and t["alinti"] == boyut
    assert oz.teshis("The job has exceeded the maximum execution time of 20m0s")["imza"] == "is_zaman_asimi"
    assert oz.teshis("ModuleNotFoundError: No module named 'app'")["imza"] == "modul_bulunamadi"
    assert oz.teshis("HATA: SERVER_HOST_FINGERPRINT eksik")["imza"] == "parmak_izi"
    assert oz.teshis(" ! [rejected]        HEAD -> data (fetch first)")["tur"] == "gecici"
    assert oz.teshis("urllib.error.HTTPError: HTTP Error 503: Service Unavailable")["tur"] == "gecici"


def test_bilinmeyen_hata_gizlenmez_tahmin_yurutulmez():
    t = oz.teshis("beklenmeyen bir şey oldu")
    assert t["imza"] == "bilinmiyor" and t["tur"] == "bilinmiyor" and "elle" in t["oneri"]
    assert oz.teshis(None)["imza"] == "bilinmiyor"


# --- Seviye 1: devre kesici ---

AYAR = {"etkin": True, "devre_esigi": 3, "izlenen_olaylar": ["schedule", "workflow_dispatch"], "izlenen_dal": "main"}


def test_ust_uste_dusen_is_tetiklenmez():
    kosular = [kosu("failure", n=i) for i in range(5)]
    k = oz.karar(kosular, AYAR)
    assert k["eylem"] == "devre_kesik" and k["ardisik_hata"] == 5 and k["son"].endswith("/0")


def test_esigin_altinda_tetiklenir_basari_devreyi_sifirlar():
    assert oz.karar([kosu("failure"), kosu("failure"), kosu("success")], AYAR)["eylem"] == "tetikle"
    assert oz.karar([kosu("success"), kosu("failure"), kosu("failure"), kosu("failure")], AYAR)["ardisik_hata"] == 0


def test_zaman_asimi_iptali_de_hata_sayilir():
    k = oz.karar([kosu("cancelled"), kosu("cancelled"), kosu("cancelled")], AYAR)
    assert k["eylem"] == "devre_kesik"


def test_suren_kosu_varsa_beklenir_yigilma_olmaz():
    assert oz.karar([kosu(None, status="in_progress"), kosu("failure")], AYAR)["eylem"] == "bekle"
    assert oz.karar([kosu(None, status="queued")], AYAR)["eylem"] == "bekle"


def test_pr_ve_baska_dal_kosulari_sayilmaz():
    kosular = [kosu("failure", event="pull_request")] * 5 + [kosu("failure", dal="ozellik")] * 5
    assert oz.karar(kosular, AYAR)["eylem"] == "tetikle"


def test_anahtar_kapaliysa_eski_davranis():
    k = oz.karar([kosu("failure")] * 9, {**AYAR, "etkin": False})
    assert k["eylem"] == "tetikle" and "kapalı" in k["neden"]


def test_ayar_dosyasi_ve_bozuk_dosyada_varsayilan(tmp_path):
    assert oz.ayar_yukle()["etkin"] is True and oz.ayar_yukle()["devre_esigi"] >= 2
    bozuk = tmp_path / "b.json"
    bozuk.write_text("{bozuk")
    assert oz.ayar_yukle(bozuk) == oz.VARSAYILAN


# --- Bekçiye bağlantı ---

def test_bekci_devre_kesik_isi_tetiklemez_nedeni_kaydeder(tmp_path):
    sent = []
    r = {"status": "gecikme", "stale": ["Server sync", "Health check"]}
    gecmis = {"Server sync": [kosu("failure", n=i) for i in range(4)], "Health check": [kosu("success")]}
    kicked = gw.kick(r, tmp_path / "k.json", token="t", now=NOW,
                     opener=lambda url, body: sent.append(url) or 204, kosu_getir=lambda ad: gecmis[ad])
    assert kicked == ["Health check"] and len(sent) == 1 and "health-check.yml" in sent[0]
    assert r["oz_onarim"]["Server sync"]["eylem"] == "devre_kesik"
    assert r["oz_onarim"]["Health check"]["eylem"] == "tetikle"
    # Devre kesik iş tetiklenmediği için pencere tüketilmez: başarı gelince hemen tetiklenebilir.
    assert "Server sync" not in json.loads((tmp_path / "k.json").read_text())


def test_bekci_gecmis_okunamazsa_tetikler_ve_kaydeder(tmp_path):
    sent = []
    r = {"status": "gecikme", "stale": ["Server sync"]}

    def bozuk(ad):
        raise OSError("ağ yok")
    assert gw.kick(r, tmp_path / "k.json", token="t", now=NOW, opener=lambda u, b: sent.append(u) or 204,
                   kosu_getir=bozuk) == ["Server sync"]
    assert "karar alınamadı" in r["oz_onarim"]["Server sync"]["neden"]

def test_motor_engeli_imzalari_taninir():
    for msg in ("CAPTCHA required", "Access Denied", "HTTP 403 Forbidden", "HTTP 429 Too Many Requests", "too many requests"):
        t = oz.teshis(msg)
        assert t["imza"] == "motor_engeli" and t["tur"] == "gecici", msg


def test_motor_devre_kesici_soguma_ve_iyilesme():
    durum = {}
    ayar = {**AYAR, "motor_soguma_saniye": 600}
    # CAPTCHA / access denied doğrudan devreyi açar
    k = oz.motor_durumu_guncelle(durum, "google", basarili=False, neden="CAPTCHA", simdi=1000.0, ayar=ayar)
    assert k["eylem"] == "devre_kesik"
    d1 = oz.motor_devre_karari(durum, "google", simdi=1200.0, ayar=ayar)
    assert d1["eylem"] == "devre_kesik" and d1["kalan_saniye"] == 400.0 and d1["imza"] == "motor_engeli"
    # Soğuma süresi dolunca yeniden denenir
    d2 = oz.motor_devre_karari(durum, "google", simdi=1601.0, ayar=ayar)
    assert d2["eylem"] == "kullan"
    # Başarı gelince devre kendiliğinden kapanır
    oz.motor_durumu_guncelle(durum, "google", basarili=True, simdi=1605.0, ayar=ayar)
    d3 = oz.motor_devre_karari(durum, "google", simdi=1610.0, ayar=ayar)
    assert d3["eylem"] == "kullan" and d3["ardisik_hata"] == 0
