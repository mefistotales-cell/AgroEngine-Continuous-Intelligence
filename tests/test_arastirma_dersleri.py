from app import arastirma_dersleri as ad


def test_sondaki_bosluk_tam_sozcuk_D11():
    d = ad.desen(["hasta ", "cancer"])
    assert d.search(ad.kucuk("Hasta yatağında bakım")) and d.search("cancer cells")
    assert not d.search(ad.kucuk("Narenciye hastalıkları ve bahçe koruma"))
    assert not d.search(ad.kucuk("Buzağı hastalıklarının önlenmesi"))


def test_eposta_maskesi_ve_metrik():
    assert "@" not in ad.kisisel_temizle("İletişim: yazar@ornek.edu.tr")
    s = "mAP@0.5 was 97.6% compared with 90.1% for the baseline"
    assert ad.kisisel_temizle(s) == s


def test_yalniz_etkin_dersler_ve_gorev_dislamasi(tmp_path):
    p = tmp_path / "d.json"
    p.write_text('{"dersler": [{"id": "A", "durum": "etkin", "kural": {"tur": "dislama", "terimler": ["golf"]}},'
                 '{"id": "B", "durum": "aday", "kural": {"tur": "dislama", "terimler": ["tenis"]}},'
                 '{"id": "C", "durum": "etkin", "kural": {"tur": "dislama", "gorev": 7, "terimler": ["kriket"]}}]}', encoding="utf-8")
    assert ad.dislama_terimleri(path=p) == ["golf"]
    assert ad.dislama_terimleri(gorev=7, path=p) == ["golf", "kriket"]
    assert ad.dislama_eslesmesi("A golf course irrigation study", path=p) == "golf"
    assert ad.dislama_eslesmesi("tenis kortu", path=p) is None


def test_bulgu_birim_ister():
    assert ad.cumle_sinifi("Yield increased by 12% compared with the control.") == "bulgu"
    assert ad.cumle_sinifi("Treatment 3 was better than treatment 1.") == "zayıf bulgu"
    assert ad.cumle_sinifi("No significant difference was found between treatments.") == "etkisiz/başarısız"


def test_birim_unicode_eksi_onde_yuzde_ve_ppb():
    for c in ("reduced by 0.35 t ha−1", "1.5 mg kg⁻1 lower", "verim %12,5 arttı", "13.9–20 ppb than", "12 µg/L"):
        assert ad.BIRIM.search(c), c
    assert not ad.BIRIM.search("in 2021 and 2022 compared")  # yıl birim değildir


def test_nicel_degisim_karsilastirmadir_ve_ikincil_etkisizligi_ezer():
    for c in ("CA increasing yields by around 50% for chickpea", "enhanced shoot fresh weight under salt treatment by 11%",
              "yield was 12% higher in T2",
              "T2 se diferenció significativamente de T3", "verim %12 arttı"):
        assert ad.karsilastirmali(c), c
    assert not ad.karsilastirmali("The trial was conducted in 2021 on 12 farms.")
    assert not ad.etkisiz("VR-N reduced N input by up to 49.6% with no significant impact on wheat yield.")
    assert ad.etkisiz("No significant difference was found between treatments.")


def test_gecmis_zamanli_pay_sonuc_simdiki_zamanli_pay_arka_plandir():
    assert not ad.ARKA_PLAN.search("The cecal microbiota accounted for 28% of the RFI variance, higher than the fecal one.")
    assert ad.ARKA_PLAN.search("Agriculture accounts for 70% of freshwater withdrawals.")
