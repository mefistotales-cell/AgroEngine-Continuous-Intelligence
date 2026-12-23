import json

import pytest

from app import knowledge, konu_kapisi as kk, soru_talimati


@pytest.mark.parametrize("tur, dis, ic", [("yayinlar", 25, 100), ("haberler", 40, 70)])
def test_sinav_alt_sinirin_altina_dusmez(tur, dis, ic):
    v, r = json.loads(kk.SINAV.read_text(encoding="utf-8")), kk.sinav()[tur]
    assert r["konu_disi"] >= dis and r["tarim"] >= ic
    assert r["yakalama"] >= v["alt_sinir"]["yakalama"], r["kacan"]
    assert r["koruma"] >= v["alt_sinir"]["koruma"], r["yanlis_elenen"]


@pytest.mark.parametrize("baslik, bulgu, dergi, beklenen", [
    ("Root canal irrigation with sodium hypochlorite", "", "", False),
    ("Drip irrigation of cotton", "", "", True),
    ("Grain boundary strengthening in thin films", "", "", False),
    ("Energy harvesting from vibrations", "Results are shown in Fig. 3 of the paper.", "", False),
    ("Wind farm layout optimization", "", "", False),
    ("Microencapsulation of carvacrol", "", "Food Chemistry", True),
    ("Irrigation techniques in postoperative pain", "", "The Japanese Dental Science Review", False),
    ("Turkey's sovereign debt outlook", "", "", False),
    ("Effects of drought on yields", "", "", True),
    ("Karabuğday silajının verimi", "", "", True),
])
def test_baslik(baslik, bulgu, dergi, beklenen):
    assert kk.tarimsal(baslik, bulgu, dergi) is beklenen


def _e(no, baslik, bulgu="Yield increased by 12% in both years.", origin="science", tur="research"):
    return knowledge.entry(tur, f"kesif:10.1/{no}|g", {"title": baslik, "finding": bulgu, "subjects": ["ekonomi"], "revision": 1,
                                                       "location": "bilinmiyor", "design": "bilinmiyor", "evidence": "deneme", "measures": "deneme"},
                           [f"https://doi.org/10.1/{no}"], origin=origin)


def test_konu_disi_kayit_geri_cekilir_silinmez(tmp_path):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_e(1, "Sustainability in endoscopy: switching to tap water", "Costs fell by $310 per month."), _e(2, "Compost and maize yield")], "2026-12-20")
    cekilen, r = kk.geri_cek(db, "2026-12-22")
    assert (r["konu_disi"], r["geri_cekilen"], r["durum"]) == (1, 1, "tamam")
    knowledge.store(db, cekilen, "2026-12-22")
    assert [e["key"] for e in knowledge.latest(db)] == ["kesif:10.1/2|g"]
    eski = next(e for e in knowledge.latest(db, include_withdrawn=True) if e["payload"].get("geri_cekildi"))
    assert eski["payload"]["title"].startswith("Sustainability") and eski["payload"]["geri_cekme"]["neden"] == "tarım dışı konu"
    assert kk.geri_cek(db, "2026-12-23") == ([], {"bakilan": 1, "konu_disi": 0, "geri_cekilen": 0, "durum": "tamam"})


def test_kural_bozulursa_hicbir_kayit_cekilmez(tmp_path, monkeypatch):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_e(n, f"Compost and maize yield {n}") for n in range(60)], "2026-12-20")
    monkeypatch.setattr(kk, "tarimsal", lambda *a: False)
    cekilen, r = kk.geri_cek(db)
    assert cekilen == [] and r["konu_disi"] == 60 and "durduruldu" in r["durum"]


def test_editorun_ve_sistemin_kaydina_bakilmaz():
    baslik = "Sustainability in endoscopy"
    assert kk.konu_disi(_e(1, baslik, "Costs fell."))
    assert not kk.konu_disi(_e(1, baslik, "Costs fell.", origin="curated"))
    assert not kk.konu_disi(_e(1, baslik, "Costs fell.", tur="discovery", origin="kesif_motoru"))


def test_hazine_yazimi_kapidan_gecer(tmp_path):
    (tmp_path / "kuyruk-kesfi" / "g1").mkdir(parents=True)
    aday = lambda no, baslik: {"doi": f"10.1/{no}", "baslik": baslik, "url": f"https://doi.org/10.1/{no}",
                               "cozumler": [{"cumle": "The new method reduced total costs by 24% compared with the control.", "tur": "olculmus_etki"}]}
    (tmp_path / "kuyruk-kesfi" / "g1" / "cozum-kesfi.json").write_text(json.dumps(
        {"konu": "ekonomi", "adaylar": [aday(1, "Sustainability in endoscopy"), aday(2, "Drip irrigation in cotton")]}), encoding="utf-8")
    assert [e["payload"]["title"] for e in knowledge.from_cozum_kesfi(tmp_path)] == ["Drip irrigation in cotton"]
    basliklar = [e["payload"]["title"] for e in soru_talimati.kayitlar()]
    assert len(basliklar) > 6000 and not any("Crosswalks" in b or "SMOKING PREVALENCE" in b for b in basliklar)


def test_genel_kaynagin_haberi():
    basin = {"kind": "media", "filter": "agri_only"}
    assert kk.haber_disi("Gold rebounds from two-week low", basin) == "genel kaynağın tarım dışı haberi"
    assert kk.haber_disi("Cardamom auctions to resume from December 22", basin) is None
    # Tarım basınında yabancı dildeki başlık sözlükte olmasa da kalır; içeriği olmayan başlık orada da elenir.
    assert kk.haber_disi("Speciaal team moet sierteelt weerbaar maken", {"kind": "media"}) is None
    assert kk.haber_disi("Clima hoy en Neuquén, el pronóstico del tiempo", {"kind": "media"}) == "başlıkta bilgi yok"
    assert kk.haber_disi("Three new species of Dictyota from Japan", {"kind": "research"}) == "başka alanın yayını"
    assert kk.haber_disi("Three new species of Dictyota from Japan", {"kind": "research"}, urunlu=True) is None


def test_konu_disi_haber_hafizaya_yazilmaz():
    aday = lambda baslik, yayinci: {"title": baslik, "url": f"https://a.example/{abs(hash(baslik))}", "publisher": yayinci, "region": "Asya"}
    e = knowledge.from_intake({"candidates": [aday("Gold rebounds from two-week low", "The Hindu BusinessLine"),
                                              aday("India opens raw sugar import", "The Hindu BusinessLine")]})
    assert [x["payload"]["title"] for x in e] == ["India opens raw sugar import"]


def test_genel_kaynak_akista_suzulur():
    from app.source_intake import build_item
    k = next(k for k in json.loads(kk.KAYNAKLAR.read_text(encoding="utf-8")) if k["name"] == "The Hindu BusinessLine")
    oge = lambda baslik: build_item(k, "2026-12-22", "https://www.thehindubusinessline.com/a", baslik, "Mon, 21 Dec 2026 10:00:00 +0530", "")
    assert k["filter"] == "agri_only" and oge("Gold rebounds from two-week low") is None
    assert oge("Cardamom auctions to resume from December 22")["title"].startswith("Cardamom")


@pytest.mark.parametrize("baslik", [
    "Diyarbakır’da pamuğun yüzde 50’si tarlada kaldı", "Türkiye’de üzüm bağda kaldı, Güney Kore’de bir salkımı 27 dolar!",
    "Manisa Üzümünün Geleceği İçin Paydaşlar Bir Araya Geldi", "Pirinç fiyatları 18 yılın zirvesinde", "TÜRKİYE ARICILIKTA DÜNYA BİRİNCİLİĞİNİ HEDEFLİYOR",
    "Hububat piyasasında dikkat çeken ayrışma!", "Et kesim fiyatları 2026", "Türkiye un ihracatı 873 milyon dolar", "Domatesin kilosu tarlada 5 lira",
    "Mercimeğin fiyatı düştü", "Kabağın hasadı başladı", "Yaş çayda alım fiyatı açıklandı", "Çay üreticisi ödeme bekliyor", "Muz üretimi arttı",
    "Güney Afrika limonda ihracat rekoru kırdı", "Mısırda hasat sürüyor", "Elma üreticisi depoda bekliyor", "Patateste rekolte düştü"])
def test_genel_akista_ek_almis_urun_haberi_taninir(baslik):
    """23 Aralık 2026: "domatesin", "pamuğun" ve yalın "üzüm", "çay" tanınmıyordu; genel haber sitelerinin ürün haberi eleniyordu."""
    assert kk.tarim_basligi(baslik)


@pytest.mark.parametrize("baslik", [
    "Narin davasında yeni karar", "Elması çalan şüpheli yakalandı", "Çay Mahallesi'nde yangın", "Soyadı değişikliği başvurusu",
    "Defne'de deprem konutları teslim edildi", "Mısır Cumhurbaşkanı Sisi Ankara'da", "Mısır'da seçim", "Aspirin kalp krizini önler mi",
    "Muz kabuğuna basıp düştü", "Kenevir ele geçirildi", "Bahçeli'den açıklama", "Rodoviária do Rio prevê mais de 860 mil passageiros",
    "Benzine zam geldi: Litresi 75 TL’yi aştı", "Biber gazı kullanıldı", "Kaplıca otelinde yılbaşı"])
def test_genel_akista_urun_adina_benzeyen_haber_alinmaz(baslik):
    assert not kk.tarim_basligi(baslik)
