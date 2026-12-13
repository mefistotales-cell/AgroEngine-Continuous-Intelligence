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
