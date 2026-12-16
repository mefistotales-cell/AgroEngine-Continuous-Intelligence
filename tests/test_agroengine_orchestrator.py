"""AgroEngine Orchestrator: dağıtım, devir, bellek, çelişki, sıra, hata yalıtımı, rapor."""
import json

from app import agroengine_orchestrator as orch
from app.hazine_duzen import yukle


def test_dagit_her_gorevi_bir_motora_yazar():
    cfg = yukle()
    adlar = [g["gorev"] for g in cfg["gorev_motor"]] + ["listede_yok"]
    sonuc = orch.dagit(adlar, cfg)
    assert len(sonuc) == len(adlar)
    assert all(s["durum"] == "atandi" and s["motor"] for s in sonuc)
    assert next(s for s in sonuc if s["gorev"] == "listede_yok")["neden"] == "gorev_sozlesmede_yok"
    assert {s["motor"] for s in sonuc} <= set(orch.motorlar(cfg))


def test_devir_sozlesmesi_ciktiyi_girdi_yapar():
    indeks = [{"depo": "k", "anahtar": "m1", "sinif": "uretim_maliyeti", "motor": "ekonomik_veri",
               "rol": "cikti", "kaynak": "https://ornek.example/m", "neden": "kural"}]
    isler = orch.devret(indeks)
    assert {i["tuketen"] for i in isler} == {"ortak_muhakeme", "agtech_arastirma"}
    assert len(isler) == 2


def test_ortak_bellek_kokeni_ayri_tutar(tmp_path):
    yol = tmp_path / "bellek.sqlite"
    satirlar = orch.bellek_yaz(yol, [
        {"motor": "ekonomik_veri", "anahtar": "bugday:Adana", "alan": "maliyet", "deger": "10", "kaynak": "a", "kosu": "k"},
        {"motor": "agtech_arastirma", "anahtar": "bugday:Adana", "alan": "maliyet", "deger": "12", "kaynak": "b", "kosu": "k"},
    ])
    assert len(satirlar) == 2
    orch.bellek_yaz(yol, [{"motor": "ekonomik_veri", "anahtar": "bugday:Adana", "alan": "maliyet", "deger": "11", "kaynak": "a2", "kosu": "k2"}])
    satirlar = orch.bellek_yaz(yol, [])
    assert len(satirlar) == 2
    assert {s["deger"] for s in satirlar} == {"11", "12"}


def test_capraz_denetim_celiskiyi_isaretler_puan_uydurmaz():
    celiski = orch.capraz_denetle([
        {"motor": "ekonomik_veri", "anahtar": "bugday:Adana", "alan": "maliyet", "deger": "10"},
        {"motor": "agtech_arastirma", "anahtar": "bugday:Adana", "alan": "maliyet", "deger": "12"},
        {"motor": "hayvancilik_arastirmasi", "anahtar": "sut:Mersin", "alan": "fiyat", "deger": "5"},
    ])
    assert len(celiski) == 1 and celiski[0]["puan"] is None
    assert "puan" in celiski[0] and celiski[0]["degerler"] == ["10", "12"]


def test_dag_sirasi_ve_kontrol_noktasi(tmp_path):
    cizge = orch.dag()
    assert set(cizge["sira"]) == set(orch.motorlar())
    assert ("ekonomik_veri", "ortak_muhakeme", "uretim_maliyeti") in cizge["kenar"]
    isler = [{"motor": "ekonomik_veri", "anahtar": "a", "neden": "k", "kaynak": "s"}]
    bir = orch.calistir(isler, lambda i: {"durum": "alindi", "deger": "1"}, kosu="k")
    kontrol = tmp_path / "k.json"
    kontrol.write_text(json.dumps(bir["kontrol"]), encoding="utf-8")
    assert json.loads(kontrol.read_text())[0]["durum"] == "alindi"
    assert bir["tutar"] and bir["atlanan_sayi"] == 0


def test_bir_motor_dusunce_digerleri_surer():
    isler = [
        {"motor": "agtech_arastirma", "anahtar": "a", "kaynak": "s", "neden": "k"},
        {"motor": "hayvancilik_arastirmasi", "anahtar": "b", "kaynak": "s", "neden": "k"},
        {"motor": "ekonomik_veri", "anahtar": "c", "kaynak": "s", "neden": "k"},
    ]

    def calistirici(is_kaydi):
        if is_kaydi["motor"] == "agtech_arastirma":
            raise RuntimeError("agtech durdu")
        return {"durum": "alindi", "deger": is_kaydi["anahtar"]}

    sonuc = orch.calistir(isler, calistirici, es_zamanli=3, deneme=2)
    durum = {s["gorev"]: s["durum"] for s in sonuc["sonuclar"]}
    assert durum["a"] == "basarisiz" and "agtech durdu" in next(s["neden"] for s in sonuc["sonuclar"] if s["gorev"] == "a")
    assert durum["b"] == "alindi" and durum["c"] == "alindi"
    assert sonuc["giren"] == sonuc["islenen"] == 3 and sonuc["atlanan_sayi"] == 0


def test_rapor_atlananlar_ve_81_il(tmp_path):
    iller = orch.il_kapsami()
    assert iller["sayi"] == 81 and iller["kapsam"] == "turkiye_81_il"
    sonuc = orch.calistir([], lambda i: {}, kosu="bos")
    metin = orch.rapor(sonuc, iller=iller)
    assert "## Atlananlar" in metin and "yok, 0" in metin
    assert "81 il" in metin
    yol = tmp_path / "o"
    orch.kos_dosyadan(yol, None, kosu="k")
    assert "yok, 0" in (yol / "orchestrator.md").read_text(encoding="utf-8")
