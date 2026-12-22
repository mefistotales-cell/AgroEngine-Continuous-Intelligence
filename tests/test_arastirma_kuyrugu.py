"""CLC Aşama 2 — araştırma görev kuyruğu kabul ölçütleri (docs/CLC_ENVANTER.md)."""
import json
import sqlite3
from datetime import datetime, timedelta, timezone

import pytest

from app import arastirma_kuyrugu as aq
from app import knowledge

T0 = datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)


def _kayit(sid, eksikler):
    return {"soru": {"id": sid}, "sonuc": {"eksikler": {"eksikler": eksikler}}}


def _env(gid="eko-02", oncelik="P0", durum="baslanmadi", hazine="ekonomi"):
    return {"id": gid, "hazine": hazine, "konu": "girdi kullanım miktarları", "oncelik": oncelik, "durum": durum,
            "sonraki_adim": "SPB tablosu", "gereken_kanit_sinifi": "resmi_yayin", "aday_kaynaklar": ["TAGEM SPB"]}


EKS_TOHUM = {"konu": "ekonomi", "urun": "maize", "il": "Adana", "neden": "Tohum: kullanım miktarı kaynağı bulunamadı"}


@pytest.fixture
def db(tmp_path):
    return str(tmp_path / "k.sqlite")


def test_eksikten_gorev_uretilir_ve_mukerrer_acilmaz(db):
    tan = aq.envanter_gorevleri([_env()]) + aq.yurutucu_gorevleri(_kayit("s1", [EKS_TOHUM]))
    assert aq.uret(db, tan, T0) == {"yeni": 2, "talep_artti": 0, "ayni": 0, "envanter_talebi": 1}
    # aynı girdi ikinci kez: yeni görev yok, talep değişmez
    assert aq.uret(db, tan, T0) == {"yeni": 0, "talep_artti": 0, "ayni": 2, "envanter_talebi": 0}
    with aq.baglan(db) as c:
        assert c.execute("SELECT count(*) FROM gorevler").fetchone()[0] == 2
        r = c.execute("SELECT * FROM gorevler WHERE kaynak='arastirma'").fetchone()
    assert r["envanter_bagi"] == "eko-02" and r["kapsam"] == "Adana" and r["urun"] == "maize"
    for alan in ("konu", "eksik", "gerekce", "oncelik", "basari_olcutu", "onerilen_kaynaklar", "denenen_kaynaklar"):
        assert alan in r.keys()


def test_baska_soru_ayni_eksik_talep_ve_puan_artirir(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]) + aq.yurutucu_gorevleri(_kayit("s1", [EKS_TOHUM])), T0)
    s = aq.uret(db, aq.yurutucu_gorevleri(_kayit("s2", [EKS_TOHUM])), T0)
    assert s == {"yeni": 0, "talep_artti": 1, "ayni": 0, "envanter_talebi": 1}
    with aq.baglan(db) as c:
        arg = c.execute("SELECT talep, puan, puan_bilesenleri FROM gorevler WHERE kaynak='arastirma'").fetchone()
        env = c.execute("SELECT talep, puan, talep_edenler FROM gorevler WHERE gorev_id='eks-eko-02'").fetchone()
    assert arg["talep"] == 2 and json.loads(arg["puan_bilesenleri"])["talep"] == aq.TALEP_PUAN
    assert env["talep"] == 3 and json.loads(env["talep_edenler"]) == ["envanter", "s1", "s2"]
    assert env["puan"] == 40 + 10 + 2 * aq.TALEP_PUAN + aq.MALIYET_VERISI_PUAN


def test_puan_bilesenleri():
    p, b = aq.puanla("P1", "kismi", 1, "su kaynakları")
    assert p == 35 and b["sorun_odagi"] == 0 and b["talep"] == 0
    p, _ = aq.puanla("P2", "baslanmadi", 99, "pazar fiyatı")
    assert p == 20 + 10 + aq.TALEP_UST + aq.MALIYET_VERISI_PUAN


def test_envanter_bagi_eslemesi():
    assert aq.envanter_bagi("ekonomi", "AgroEngine maliyet kataloğunda yok (yalnız bilgi hazinesi ürünü)") == "eko-01"
    assert aq.envanter_bagi("su", "DSİ sulama ücreti bulunamadı") == "su-06"
    assert aq.envanter_bagi("ekonomi", "beklenmeyen bir neden") is None
    assert aq.envanter_bagi("uretim", "MEDAS'ta kayıt yok") is None
    ids = {g["id"] for g in knowledge.queue()}
    assert {g for _, _, g in aq.ENVANTER_BAGI} <= ids  # her bağ envanterde var olan bir eksiğe işaret eder


def test_kilit_tek_sahip_ve_oncelik_sirasi(db):
    aq.uret(db, aq.envanter_gorevleri([_env("a-1", "P3"), _env("a-2", "P0")]), T0)
    g1 = aq.al(db, "isci-1", T0)
    assert g1["gorev_id"] == "eks-a-2" and g1["durum"] == "researching"
    g2 = aq.al(db, "isci-2", T0)
    assert g2["gorev_id"] == "eks-a-1"
    assert aq.al(db, "isci-3", T0) is None
    with pytest.raises(ValueError, match="başka sahipte"):
        aq.ilerlet(db, "eks-a-2", "isci-2", "processing", simdi=T0)


def test_kira_dolunca_kaldigi_yerden_surer(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]), T0)
    aq.al(db, "isci-1", T0, kira_dk=30)
    aq.ilerlet(db, "eks-eko-02", "isci-1", "processing", denenen_kaynaklar=["TAGEM SPB mısır"], simdi=T0)
    assert aq.al(db, "isci-2", T0 + timedelta(minutes=29)) is None  # kira sürüyor
    # süreç düştü; yeniden başlatma: yeni sahip devralır, denenen kaynaklar korunur
    g = aq.al(db, "isci-2", T0 + timedelta(minutes=31))
    assert g["gorev_id"] == "eks-eko-02" and g["kilit_sahibi"] == "isci-2"
    assert json.loads(g["denenen_kaynaklar"]) == ["TAGEM SPB mısır"]
    assert "devralındı" in aq.gecmis(db, "eks-eko-02")[-1]["not_"]


def test_basarisiz_gorev_beklemeden_denenmez_ve_bloklanir(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]), T0)
    t = T0
    for n in range(1, aq.EN_COK_DENEME + 1):
        g = aq.al(db, "isci", t)
        assert g is not None, n
        hedef = aq.ilerlet(db, "eks-eko-02", "isci", "retry", not_="kaynak erişilemedi", simdi=t)
        if n < aq.EN_COK_DENEME:
            assert hedef == "retry"
            bekle = timedelta(hours=2 ** (n - 1))
            assert aq.al(db, "isci", t + bekle - timedelta(minutes=1)) is None  # süre dolmadan verilmez
            t = t + bekle
        else:
            assert hedef == "blocked"
    assert aq.al(db, "isci", t + timedelta(days=30)) is None
    with aq.baglan(db) as c:
        assert c.execute("SELECT deneme FROM gorevler").fetchone()[0] == aq.EN_COK_DENEME


def test_gecersiz_gecis_ve_dogrulama_sarti(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]), T0)
    with pytest.raises(ValueError, match="geçersiz geçiş"):
        aq.ilerlet(db, "eks-eko-02", "x", "completed", simdi=T0)
    with pytest.raises(ValueError, match="bilinmeyen durum"):
        aq.ilerlet(db, "eks-eko-02", "x", "bitti", simdi=T0)
    aq.al(db, "isci", T0)
    aq.ilerlet(db, "eks-eko-02", "isci", "processing", simdi=T0)
    aq.ilerlet(db, "eks-eko-02", "isci", "verifying", simdi=T0)
    with pytest.raises(ValueError, match="doğrulama kanıtı"):
        aq.ilerlet(db, "eks-eko-02", "isci", "validated", simdi=T0)
    assert aq.ilerlet(db, "eks-eko-02", "isci", "validated", dogrulama={"kaynak": "SPB 2024 T5"}, simdi=T0) == "validated"
    gec = [g["sonraki"] for g in aq.gecmis(db, "eks-eko-02")]
    assert gec == ["pending", "researching", "processing", "verifying", "validated"]


def test_celiski_durumu_silmez(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]), T0)
    aq.al(db, "isci", T0)
    aq.ilerlet(db, "eks-eko-02", "isci", "processing", simdi=T0)
    aq.ilerlet(db, "eks-eko-02", "isci", "verifying", simdi=T0)
    assert aq.ilerlet(db, "eks-eko-02", "isci", "conflict", sonuc={"a": 1, "b": 2}, simdi=T0) == "conflict"
    with aq.baglan(db) as c:
        r = c.execute("SELECT durum, sonuc, kilit_sahibi FROM gorevler").fetchone()
    assert r["durum"] == "conflict" and json.loads(r["sonuc"]) == {"a": 1, "b": 2} and r["kilit_sahibi"] is None
    assert "conflict" not in aq.ALINABILIR


def test_gecmis_yalniz_eklenir(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]), T0)
    aq.al(db, "isci", T0)
    with sqlite3.connect(db) as c:
        assert c.execute("SELECT count(*) FROM gorev_gecmisi").fetchone()[0] == 2  # oluşturma + alındı


def test_cli_gercek_envanter(db, capsys):
    assert aq.main(["uret", "--db", db]) == 0
    out = capsys.readouterr().out
    s = json.loads(out.split("\n", 1)[0].removeprefix("KUYRUK "))
    assert s["yeni"] == len(knowledge.queue()) + len(aq.sorun_gorevleri()) and s["ayni"] == 0
    assert aq.main(["uret", "--db", db]) == 0
    s2 = json.loads(capsys.readouterr().out.split("\n", 1)[0].removeprefix("KUYRUK "))
    assert s2["yeni"] == 0 and s2["ayni"] == s["yeni"]


# --- Aşama 3: deneyim belleği -------------------------------------------------------------------------------------

def _kosu(kid, eksikler, kaynaklar, sid="s1", gunluk=None):
    return {"gorev_id": kid, "baslangic": "2026-12-13T01:00:00Z", "sure_ms": 10, "soru": {"id": sid},
            "motor_gunlugu": gunluk or {"ekonomi": {"durum": "tamam", "hata": None}},
            "sonuc": {"eksikler": {"eksikler": eksikler}, "motorlar": {"ekonomi": {"kaynaklar": kaynaklar}}}}


KAY_V1 = [{"ad": "AgroEngine girdi fiyatları", "sha256": "a" * 64}]
KAY_V2 = [{"ad": "AgroEngine girdi fiyatları", "sha256": "b" * 64}]


def test_kosu_kalici_deneyim_olur_ve_ayni_veri_yeniden_sayilmaz(db):
    k1 = _kosu("k1", [EKS_TOHUM], KAY_V1)
    assert aq.kosu_kaydet(db, k1, T0) == {"yeni_kosu": True, "veri_yok": 1, "hata": 0}
    assert aq.kosu_kaydet(db, k1, T0)["yeni_kosu"] is False  # aynı koşu ikinci kez yazılmaz
    # farklı koşu, aynı veri sürümü: aynı gözlem, yeni kanıt değil
    assert aq.kosu_kaydet(db, _kosu("k2", [EKS_TOHUM], KAY_V1), T0)["veri_yok"] == 0
    assert aq.kosu_kaydet(db, _kosu("k3", [EKS_TOHUM], KAY_V2), T0)["veri_yok"] == 1  # veri değişti
    hata = aq.kosu_kaydet(db, _kosu("k4", [], [], gunluk={"pazar": {"durum": "hata", "hata": "dosya yok"}}), T0)
    assert hata["hata"] == 1
    with aq.baglan(db) as c:
        assert c.execute("SELECT count(*) FROM kosular").fetchone()[0] == 4
    with pytest.raises(ValueError):
        aq.kosu_kaydet(db, {"soru": {}}, T0)


def test_basarisiz_kaynak_planda_kacinilir_basari_kaldirir(db):
    aq.uret(db, aq.envanter_gorevleri([_env()]) + aq.yurutucu_gorevleri(_kayit("s1", [EKS_TOHUM])), T0)
    arg = aq.yurutucu_gorevleri(_kayit("s1", [EKS_TOHUM]))[0]["gorev_id"]
    aq.kosu_kaydet(db, _kosu("k1", [EKS_TOHUM], KAY_V1), T0)
    p = aq.plan(db, "eks-eko-02")
    assert arg in p["aile"] and p["kacinilacak"] == []  # tek gözlem tesadüf sayılır
    assert p["deneyim"]["AgroEngine girdi fiyatları"]["basarisiz"] == 1
    # envanter görevi aynı kaynakla denendi ve başarısız oldu → ikinci ayrı olay
    g = aq.al(db, "isci", T0)
    assert g["gorev_id"] == "eks-eko-02" and g["plan"]["kacinilacak"] == []
    aq.ilerlet(db, "eks-eko-02", "isci", "retry", denenen_kaynaklar=["AgroEngine girdi fiyatları", "TAGEM SPB"], simdi=T0)
    p = aq.plan(db, "eks-eko-02")
    assert p["kacinilacak"] == ["AgroEngine girdi fiyatları"]
    assert p["onerilen"] == ["TAGEM SPB"]  # önerilenlerden kaçınılan düşer; TAGEM SPB yalnız bir kez başarısız
    # aynı ailedeki araştırma görevi de bu dersi görür
    assert aq.plan(db, arg)["kacinilacak"] == ["AgroEngine girdi fiyatları"]
    # durum özeti tekrar eden başarısızlığı gösterir
    ozet = aq.durum(db)["deneyim"]
    assert ozet["kosu"] == 1 and ozet["tekrar_eden_basarisizlik"][0]["kaynak"] == "AgroEngine girdi fiyatları"
    # kaynak sonunda doğrulanırsa kaçınma kalkar
    t = T0 + timedelta(hours=2)
    aq.al(db, "isci", t)
    aq.ilerlet(db, "eks-eko-02", "isci", "verifying", simdi=t)
    aq.ilerlet(db, "eks-eko-02", "isci", "validated", denenen_kaynaklar=["AgroEngine girdi fiyatları"],
               dogrulama={"kaynak": "yeni tablo"}, simdi=t)
    assert aq.plan(db, "eks-eko-02")["kacinilacak"] == []
    with pytest.raises(ValueError, match="görev yok"):
        aq.plan(db, "yok")


def test_motoru_olmayan_eksik_kaynak_sayilmaz(db):
    e = {"konu": "veteriner maliyeti", "urun": "dairy", "il": None, "neden": "bu konu için uzman motor ya da veri yok"}
    aq.uret(db, aq.yurutucu_gorevleri(_kayit("s1", [e])), T0)
    for kid in ("k1", "k2", "k3"):
        aq.kosu_kaydet(db, _kosu(kid, [e], []), T0)
    gid = aq.yurutucu_gorevleri(_kayit("s1", [e]))[0]["gorev_id"]
    p = aq.plan(db, gid)
    assert p["motor_yok"] and p["kacinilacak"] == [] and p["deneyim"][aq.MOTOR_YOK]["basarisiz"] == 3


def test_cli_plan_ve_kosu(db, tmp_path, capsys):
    f = tmp_path / "kayit.json"
    f.write_text(json.dumps(_kosu("k1", [EKS_TOHUM], KAY_V1)), encoding="utf-8")
    assert aq.main(["uret", "--db", db, "--envanter-yok", "--kayit", str(f)]) == 0
    satirlar = capsys.readouterr().out.split("\n")
    assert json.loads(satirlar[1].removeprefix("DENEYIM ")) == {"yeni_kosu": 1, "veri_yok": 1, "hata": 0}
    gid = aq.yurutucu_gorevleri(_kayit("s1", [EKS_TOHUM]))[0]["gorev_id"]
    assert aq.main(["plan", "--db", db, "--gorev", gid]) == 0
    assert json.loads(capsys.readouterr().out)["deneyim"]["AgroEngine girdi fiyatları"]["basarisiz"] == 1


def test_cozum_adayi_bulunan_gorev_siradakini_bekletmez(db):
    """22 Aralık 2026: çözümü bulunan görev 60 dakika sonra başa dönüyor, her döngü aynı görevler yeniden araştırılıyordu."""
    aq.uret(db, aq.envanter_gorevleri([_env(f"eko-{i:02}") for i in range(6)]), T0)
    aday = {"anahtar": "a", "baslik": "b", "yil": 2024, "dil": "en", "url": "https://x.example.org", "acik_erisim": True, "ulkeler": [], "bulan": [], "cozumler": ["c"]}
    bulundu = {"denemeler": [], "adaylar": [aday], "ozet": {"deneme": 1, "ilgili_yayin": 1, "cozum_cumlesi_olan": 1, "erisilemedi": 0}}
    alinan, t = [], T0
    for _ in range(4):
        for _ in range(2):
            if g := aq.al(db, "sunucu", t):
                alinan.append(g["gorev_id"])
                assert aq.kesif_kaydet(db, g["gorev_id"], "sunucu", bulundu, simdi=t)["durum"] == "processing"
        t += timedelta(hours=2)
    assert len(alinan) == len(set(alinan)) == 6, "her görev bir kez araştırılır"
    assert aq.al(db, "sunucu", T0 + timedelta(days=aq.COZUM_BEKLEME_GUN + 1))["gorev_id"] in alinan, "süre dolunca tazelenir"
