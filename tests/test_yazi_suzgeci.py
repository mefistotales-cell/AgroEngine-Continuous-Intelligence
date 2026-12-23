"""Panel kuyruğundaki son 16 yazıda yinelenen hatalar (editör, 23 Aralık 2026): her örnek kod denetimine takılır, sağlam anlatım takılmaz."""
from __future__ import annotations

import json

import pytest

from app import makale as m
from app import yazi_kurallari as k
from app import yazi_masasi as ym
from app import yazi_suzgeci as z
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi

KAYNAK = [{"no": 1, "tur": "ana araştırma", "baslik": "Drip irrigation in cotton in Egypt", "yil": 2026, "metin": "Water use fell by 38 percent.", "kaynak": "https://doi.org/10.1/a"}]


def _ekli(tur, cumle, **degis):
    y = yazi(**degis)
    next(b for b in y["bolumler"] if b["tur"] == tur)["metin"] += " " + cumle
    return y


def _sorun(y, kaynak=KAYNAK):
    return " | ".join(m.suzgec(m.coz(json.dumps(y)), "arastirma", kaynak))


def _yaz(*yazilar, kaynak=KAYNAK, **ek):
    sira, istek = list(yazilar), []

    def rota(p, system=None, validate=None):
        istek.append(json.loads(p))
        return json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
    return m.yaz("arastirma", kaynak, {}, rota, lambda *a, **b: json.dumps(UYGUN), **ek), istek


# --- 1. Türkiye'ye uyum ve ruhsat

@pytest.mark.parametrize("baslik, ana", [
    ("Bactrocera minax için ucuz tuzak", ()), ("Çin narenciye meyve sineğine karşı yem", ()), ("Moringa yaprağıyla besi", ()), ("Yemde manyok kabuğu", ()),
    ("Yeşil gübre", ["Brazilian savanna trees as green manure"]), ("Kompost", ["Composting alpine grass clippings", "Compost quality"])])
def test_turkiyede_bulunmayan_konu_reddedilir(baslik, ana):
    assert z.uymayan_konu(baslik, ana)


def test_yontemin_baska_ulkedeki_denemesi_konuyu_dusurmez():
    assert z.uymayan_konu("Biyokömürle verim", ["Biochar in maize", "Biochar in wheat", "Biochar in sugarcane"]) == []
    assert z.uymayan_konu("Narenciyede Akdeniz meyve sineği", ["Ceratitis capitata in citrus"]) == []


def test_konusu_yabanci_yazi_suzgecten_gecmez():
    assert "Türkiye'de bulunmuyor" in _sorun(yazi(baslik="Moringa yaprağıyla suyu köke vermek"))
    assert "bulunmayan canlı önerilmiş" in _sorun(_ekli("uygulama", "Üretici Bactrocera minax sineğine karşı tuzak asabilir."))


@pytest.mark.parametrize("cumle, kotu", [
    ("Abamektin yemini kooperatiften alıp uygulayın.", True), ("Atoksijenik mantar ürününü bayiden temin edip toprağa serpebilir.", True),
    ("Ruhsatlı abamektin ürünü bayiden alınıp etiketine göre kullanılabilir.", False), ("Damla borusunu kooperatiften alıp sırayla kullanabilir.", False)])
def test_ruhsatsiz_urun_icin_satin_alma_ogudu_yok(cumle, kotu):
    assert ("satın alıp uygulama öğüdü" in _sorun(_ekli("uygulama", cumle))) is kotu and k.onerilemez(cumle, "uygulama") is kotu


def test_ruhsat_uyarisi_zorunlu():
    s, _ = _yaz(_ekli("cozum", "Tohuma verilen Trichoderma mantarı kökü korudu."))
    govde = m.govde(s["yazi"])
    assert govde.count("Türkiye'deki ruhsatlı ticari ürün durumu kontrol edilmelidir") == 1 and s["yazi"]["bolumler"][-1]["metin"].endswith(z.RUHSAT_UYARISI)
    assert m.ruhsat_uyarisi(s["yazi"]) == s["yazi"], "ikinci kez eklenmez"
    assert "ruhsat" not in m.govde(_yaz(yazi())[0]["yazi"]), "ilaç geçmeyen yazıya eklenmez"


# --- 2. Ülke

@pytest.mark.parametrize("ham, ad", [("CZ", "Çekya"), ("CN, EG", "Çin, Mısır"), ("Türkiye (Hatay)", "Türkiye"), ("bilinmiyor", ""), ("XX", ""), ("", ""), (None, "")])
def test_ulke_tam_turkce_adiyla_yazilir(ham, ad):
    assert z.ulke_adi(ham) == ad


def test_yazinin_ulkesi_denemenin_yapildigi_yerdir():
    ana = lambda baslik, **ek: {"tur": "ana araştırma", "baslik": baslik, "metin": "", **ek}
    turkiye = {"tur": "Türkiye üretimi", "baslik": "TÜİK: mısır", "metin": "Türkiye'de üretildi"}
    assert z.yazi_ulkesi([ana("Maize in China"), turkiye]) == "Çin", "Türkiye istatistiği yazıyı Türkiye çalışması yapmaz"
    assert z.yazi_ulkesi([ana("Wheat rust", ulkeler="CZ")]) == "Çekya"
    assert z.yazi_ulkesi([ana("Wheat rust", ulkeler="TR")]) == "", "yazarın kurumu denemenin yeri değildir"
    assert z.yazi_ulkesi([ana("Cotton in Turkey")]) == "Türkiye" and z.yazi_ulkesi([ana("Feeding turkey poults")]) == ""
    assert z.yazi_ulkesi([ana("Trial in Kenya"), ana("Trial in India"), ana("Trial in China"), ana("Trial in Brazil")]) == z.ULUSLARARASI
    kayit = m.sonuc_kaydi(_yaz(yazi())[0], KAYNAK, kategori="x")
    assert kayit["ulke"] == "Mısır" and kayit["publish_enabled"] is False


# --- 3. Silinen cümleden sonra akış

def test_birinci_ayagi_silinen_yazi_kuyruga_girmez():
    y = yazi()
    y["bolumler"][1]["metin"] = "Çözümün ikinci ayağı suyu geceye almaktır; gece buharlaşma azalır. " + y["bolumler"][1]["metin"]
    assert "birinci ayak yazıda yok ama ikinci ayak anılıyor" in _sorun(y)
    with pytest.raises(m.YaziReddi, match="Akış kopuk") as h:
        _yaz(y)
    assert m.coz(json.dumps(h.value.kalan["yazi"])) and h.value.kalan["duzeltmeler"], "yazı kaybolmaz, sonraki deneme bunun üstünden sürer"
    s, istek = _yaz(y, yazi())
    assert len(istek) == 2 and k.kopukluk(s["yazi"]) == [], "yazar düzeltirse geçer"
    y["bolumler"][0]["metin"] += " Çözümün ilk ayağı borudur."
    assert "ayak yazıda yok" not in _sorun(y)


def test_oneri_girisi_silinen_yazi_kopuktur():
    y = yazi()
    b = y["bolumler"][-1]
    b["metin"] = "Daha sonra tarlanın kalanına geçebilir. " + b["metin"]
    assert "önerilerin girişi kopuk" in _sorun(y)


def test_silme_sonrasi_kisalan_ve_sayisiz_kalan_yazi_teslim_edilmez():
    s, _ = _yaz(yazi())
    y = m.coz(json.dumps(yazi()))
    y["bolumler"][0]["metin"] = "Suyu geç verilen tarla kurur. Çiftçi vanayı açar."
    with pytest.raises(m.YaziReddi, match="bölümü silinen cümlelerle kısaldı"):
        m.teslim({**s, "yazi": y})
    with pytest.raises(m.YaziReddi, match="hiçbir sayı kalmadı"):
        m.teslim({**s, "yazi": m.coz(json.dumps(yazi()).replace("38", "yarım"))})
    with pytest.raises(m.YaziBekliyor):
        m.teslim({**s, "yazi": y}, bitis=1.0)


# --- 4. Ortak DOI

def _kuyruk(tmp_path, *yazilar):
    q = Queue.load(tmp_path / "q.duckdb")
    for tur, konu, baslik, kaynaklar in yazilar:
        q.done(tur, konu, "g", {"status": "editor_review", "baslik": baslik, "kaynaklar": kaynaklar})
    return q


def test_iki_ortak_doi_ayni_konuda_kuyruga_girmez(tmp_path):
    a, b, c = (f"https://doi.org/10.1234/{x}" for x in "abc")
    yagis = "https://doi.org/10.15780/G2JQ0P"
    bitmis = ym._bitmis_yazilar(_kuyruk(tmp_path, ("cozum", "su", "Mısırda damla sulama ve nem sensörü", [a, b, yagis])))
    konu = {"anahtar": "k", "doi": [], "ana": [], "urun_metni": "mısır"}
    assert ym._cakisan(konu, "Mısırda suyu kök bölgesine vermek", [a.upper(), "http://dx.doi.org/10.1234/B", c], bitmis) == "cozum|su"
    assert ym._cakisan(konu, "Mısırda suyu kök bölgesine vermek", [a, c, yagis], bitmis) is None, "yağış veri setinin DOI'si yayın sayılmaz"
    assert ym._cakisan(konu, "Pamukta suyu kök bölgesine vermek", [a, b], bitmis) is None, "ayrı ürün ayrı konudur"
    assert ym._anlatilan({**konu, "doi": ["10.1234/a"]}, bitmis) == {"10.1234/b"}, "bitmiş yazının yayını yeni yazıya ek kaynak olmaz"


def test_urun_turkce_ekiyle_taninir():
    for baslik, urun in (("Pamukta azot", "pamuk"), ("Pamuğun suyu", "pamuk"), ("Mısırın kökü", "mısır"), ("Buğdayda pas", "buğday"), ("Cotton yield", "pamuk")):
        assert urun in z.konu_urunleri(baslik), baslik
    assert "elma" not in z.konu_urunleri("Elmas uçlu pulluk")


# --- 5. Dil, terim, birim, biçim

@pytest.mark.parametrize("ham, duz", [
    ("Pamuk kozalağı 56.9 gram geldi.", "Pamuk kozası 56,9 gram geldi."), ("Pamukta kozalaklar açtı.", "Pamukta kozalar açtı."), ("Çam kozalağı yakıldı.", "Çam kozalağı yakıldı."),
    ("Hektara 1.600 metreküp ve 0.125 gram.", "Hektara 1.600 metreküp ve 0,125 gram."), ("Sabah 06.30 ile 21.00 arasında, 23.12.2026.", "Sabah 06.30 ile 21.00 arasında, 23.12.2026."),
    ("Fark yüzde 10 önem düzeyinde anlamlıydı.", "Fark anlamlıydı.")])
def test_yazim_kodla_duzelir(ham, duz):
    assert z.duzelt(ham) == duz


@pytest.mark.parametrize("cumle, birimsiz", [
    ("Seraya 685 adet ip kullanıldı.", True), ("Toprağa 20 kilogram azot uygulandı.", True), ("Dekara 20 kilogram azot uygulandı.", False),
    ("Dekara 685 adet ip kullanıldı.", False), ("İnekler günde 28 litre süt verdi.", False), ("Yemin tonuna 2 kilogram maya katıldı.", False)])
def test_miktarin_birimi_zorunlu(cumle, birimsiz):
    assert z.birimsiz(cumle) is birimsiz


def test_sayisiz_yazi_gecmez():
    assert "ölçülmüş hiçbir sayı yok" in _sorun(json.loads(json.dumps(yazi()).replace("38", "yarım")))
    assert z.sayi_var("2021 yılında başladı.") is False and z.sayi_var("Verim yüzde 12 arttı.") is True


def test_baslik_ve_taslak_kalibi():
    assert k.baslik_duzeni("Azotlu Gübreye Katılan İnhibitörler Tarlada Kaybı Kesiyor", "") == "Azotlu gübreye katılan inhibitörler tarlada kaybı kesiyor"
    for c in ("Örnek bir proje kapsamında iki parsel seçilebilir.", "Örnek projede iki parsel seçilebilir.", "Pilot proje kapsamında iki parsel seçilebilir."):
        assert "Rapor kalıbı" in _sorun(_ekli("uygulama", c)), c


def test_kaynakca_tekil_ve_yilli():
    y = {"tur": "bağlantılı araştırma", "baslik": "Subsurface drip irrigation of maize in clay soils", "yil": 2020, "kaynak": "https://doi.org/10.1/X"}
    assert z.tekil_yayinlar([y, {**y, "kaynak": "https://doi.org/10.1/x"}, {**y, "kaynak": "https://doi.org/10.21203/on-baski"}, {**y, "baslik": "Başka", "kaynak": "https://doi.org/10.1/z", "yil": None}]) == [y]
    ikili = [KAYNAK[0], {**KAYNAK[0], "no": 2, "kaynak": "https://doi.org/10.1/A"}]
    kayit = m.sonuc_kaydi(_yaz(yazi(kaynak=(1, 2)), kaynak=ikili)[0], ikili)
    assert kayit["kaynaklar"] == ["https://doi.org/10.1/a"] and "\n2. " not in kayit["govde"] and all(n == [1] for _, n in kayit["bolum_kaynaklari"] if n)


# --- 6. Çiftçi dili ve tutarlılık

@pytest.mark.parametrize("cumle", ["Rastgele orman yaprağı tanıdı.", "Gradyan artırma en iyi sonucu verdi.", "F1-skoru yükseldi.", "YOLOv3 meyveyi saydı."])
def test_agir_terim_sadelesir(cumle):
    assert "çiftçi diliyle yaz" in _sorun(_ekli("cozum", cumle)) and k.cumle_kusurlu(cumle)


@pytest.mark.parametrize("cumle, kotu", [
    ("Üretici kendi makine öğrenmesi modelini kurabilir.", True), ("Çiftçi yaprak görüntülerini etiketleyebilir.", True), ("Köylüler ortak bir akıllı telefon alabilir.", True),
    ("Üniversite, tahmin modelini yerel kayıtlarla geliştirebilir.", False), ("Üretici hazır uyarı yazılımını telefonuna kurabilir.", False)])
def test_ciftciden_yazilim_isi_istenmez(cumle, kotu):
    assert z.gercek_disi(cumle) is kotu and k.onerilemez(cumle, "uygulama") is kotu


@pytest.mark.parametrize("baslik, metin, var", [
    ("İnekte konfor", "Yağmurda dışarıda yatma artar. İnek dışarıda yatmayı bırakır.", True), ("Yem maliyetini düşüren küspe", "Yem maliyeti yüzde 12 arttı.", True),
    ("Yem maliyetini düşüren küspe", "İlk ay yem maliyeti arttı. İkinci ay yem maliyeti azaldı.", False),
    ("İnekte konfor", "Kuru havada dışarıda yatma artar. Yağmur başlayınca dışarıda yatma azalır.", False), ("Suyu kısarken verimi korumak", "Verim arttı.", False)])
def test_yon_celiskisi(baslik, metin, var):
    assert bool([c for c in z.celiskiler(baslik, metin)]) is var


def test_denetci_celiskiyi_ve_uyumsuz_oneriyi_arar():
    for parca in ("contradict each other", "does not occur in Turkey", "to label images"):
        assert parca in m.DENETIM
