import json
import importlib.util
from pathlib import Path

import pytest

KOK = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("turkiye_250_sayim", KOK / "scripts/turkiye_250_sayim.py")
sayim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sayim)


def test_hedef_listesi_250_ve_tekil():
    hedef, _ = sayim.yukle()
    assert sum(k["hedef"] for k in hedef["kategoriler"]) == 250
    adlar = [s["ad"] for s in hedef["kaynaklar"]]
    assert len(adlar) == len(set(adlar))                                         # mükerrer kurum yok
    kat = {k["id"]: k["hedef"] for k in hedef["kategoriler"]}
    for k, n in kat.items():
        assert sum(s["kategori"] == k for s in hedef["kaynaklar"]) <= n            # hedefi aşan kategori yok
    kayit_adlari = [a for s in hedef["kaynaklar"] for a in s["kayit"]]
    assert len(kayit_adlari) == len(set(kayit_adlari))                           # bir kayıt tek kuruma sayılır


def test_sayim_kayitla_eslesir_ve_sunucu_durumunu_ayirir():
    hedef, kayitlar = sayim.yukle()
    rap = sayim.say(hedef, kayitlar)                                             # bilinmeyen kayıt adı olsa ValueError
    t = rap["toplam"]
    assert t["kanalda"] + t["sunucuda_okunamadi"] + t["eksik"] == t["listede"] and t["sunucuda_okunamadi"] == 0
    tarimturk = next(s for s in rap["kaynaklar"] if s["ad"] == "TarımTürk")
    assert len(tarimturk["kayit"]) == 4 and tarimturk["durum"] == "kanalda"     # 4 akış, 1 benzersiz kaynak
    rap2 = sayim.say(hedef, kayitlar, basarisiz=["DSİ", "TÜİK"])
    durum = {s["ad"]: s["durum"] for s in rap2["kaynaklar"]}
    assert durum["DSİ"] == "sunucuda_okunamadi" and durum["TÜİK"] == "kanalda"   # TÜİK'in SDMX kanalı ayrı


def test_bilinmeyen_kayit_adi_reddedilir():
    hedef, kayitlar = sayim.yukle()
    hedef["kaynaklar"][0] = {**hedef["kaynaklar"][0], "kayit": ["Böyle bir kayıt yok"]}
    with pytest.raises(ValueError):
        sayim.say(hedef, kayitlar)


def test_il_mudurlukleri_sunucu_kesfi_adaylarinda():
    import json
    hedef, _ = sayim.yukle()
    adaylar = json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]
    il = {a["name"]: a for a in adaylar if a["kategori"] == "il_mudurlugu"}
    beklenen = [s["ad"] for s in hedef["kaynaklar"] if s["kategori"] == "il_mudurlugu" and not s["kayit"] and not s["kanal"]]
    assert beklenen and all(ad in il for ad in beklenen)
    assert all(a["homepage"].endswith(".tarimorman.gov.tr/") and a["homepage"].isascii() for a in il.values())


def test_ziraat_odalari_ek_hedef_tekil_ve_iletisim_bilgisi_yok():
    import json
    odalar = sayim.odalari_yukle()
    assert len(odalar["odalar"]) >= 700 and len({o["il"] for o in odalar["odalar"]}) == 81
    assert len({o["ad"] for o in odalar["odalar"]}) == len(odalar["odalar"])                  # mükerrer oda yok
    metin = json.dumps(odalar, ensure_ascii=False)
    assert "@" not in metin and "Telefon" not in metin and not any(c.isdigit() for o in odalar["odalar"] for c in o["ad"])
    _, kayitlar = sayim.yukle()
    r = sayim.say_odalar(odalar, kayitlar)
    assert r["toplam"]["hedef"] == len(odalar["odalar"]) == r["toplam"]["kanalda"] + r["toplam"]["eksik"]
    hedef, _ = sayim.yukle()
    assert sum(k["hedef"] for k in hedef["kategoriler"]) == 250                              # 250 değişmez
    bozuk = {"odalar": [{**odalar["odalar"][0], "kayit": ["Böyle bir kayıt yok"]}]}
    with pytest.raises(ValueError):
        sayim.say_odalar(bozuk, kayitlar)


def test_ziraat_odalari_listesi_sayfadan_ayristirilir():
    import importlib.util
    spec = importlib.util.spec_from_file_location("zol", KOK / "scripts/ziraat_odalari_listesi.py")
    zol = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zol)
    sayfa = ('<tr><td width="110"><h4>İl</h4></td><td><h4>İlçe</h4></td></tr>'
             '<tr>\n<td rowspan="5" height="105">Adana</td>\n<td rowspan="5">Aladağ</td>\n<td>Telefon</td>\n'
             '<td>(322) 591-2828</td></tr><tr><td height="21">E-Posta</td><td>aladag@ornek</td></tr>'
             '<tr><td rowspan="5">Adana</td><td rowspan="5">Ceyhan</td><td>Telefon</td><td>1</td></tr>'
             '<tr><td rowspan="5">Adana</td><td rowspan="5">Ceyhan</td><td>Telefon</td><td>1</td></tr>')   # tekrar tekil
    assert zol.ayristir(sayfa) == [("Adana", "Aladağ"), ("Adana", "Ceyhan")]
    yeni = zol.liste([("Adana", "Aladağ")], None, {"odalar": [{"il": "Adana", "ilce": "Aladağ", "kayit": ["x"], "kanal": []}]})
    assert yeni["odalar"][0] == {"ad": "Adana Aladağ Ziraat Odası", "il": "Adana", "ilce": "Aladağ", "kayit": ["x"], "kanal": []}


def test_kalkinma_ajanslari_liste_okuyucuda_ve_hedefe_esli():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    hedef = {k["ad"]: k for k in json.loads((KOK / "config/turkiye_250.json").read_text(encoding="utf-8"))["kaynaklar"]}
    for ad in ("İpekyolu Kalkınma Ajansı", "Batı Akdeniz Kalkınma Ajansı", "Doğu Akdeniz Kalkınma Ajansı", "Ahiler Kalkınma Ajansı"):
        s = kayit[ad]
        assert s["liste_url"] and s["liste_deseni"].startswith("^/") and s["filter"] == "agri_only"
        assert hedef[ad]["kayit"] == [ad]
    adaylar = json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]
    assert not {a["name"] for a in adaylar} & set(kayit)  # kayıttaki ad keşifte atlanır: adaylarda tutulmaz


def test_iha_sunucu_kesfinde_rss_adresiyle():
    adaylar = {a["name"]: a for a in json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]}
    iha = adaylar["İhlas Haber Ajansı"]
    assert iha["kategori"] == "haber_ekonomi" and "https://www.iha.com.tr/rss" in iha["kesif_adresleri"]


def test_borsalar_liste_okuyucuda_ve_hedefe_esli():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    hedef = {k["ad"]: k for k in json.loads((KOK / "config/turkiye_250.json").read_text(encoding="utf-8"))["kaynaklar"]}
    for ad in ("Diyarbakır Ticaret Borsası", "Sivas Ticaret Borsası", "Kayseri Ticaret Borsası"):
        s = kayit[ad]
        assert s["liste_url"].startswith(s["homepage"].rstrip("/")) and s["liste_deseni"].startswith("^/")
        assert s["filter"] == "agri_only" and "TOBB" in s["access_note"] and hedef[ad]["kayit"] == [ad]
    adaylar = json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]
    assert not {a["name"] for a in adaylar} & set(kayit)
    assert "Kırklareli Ticaret Borsası" not in kayit  # her haberde aynı tarih (sitenin ortak damgası): yanlış tarih üretilmez


def test_uretici_birlikleri_liste_okuyucuda():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    hedef = {k["ad"]: k for k in json.loads((KOK / "config/turkiye_250.json").read_text(encoding="utf-8"))["kaynaklar"]}
    for ad in ("YUM-BİR", "Türkiye Damızlık Sığır Yetiştiricileri Merkez Birliği"):
        s = kayit[ad]
        assert s["liste_deseni"].startswith("^/") and "livestock" in s["topics"] and hedef[ad]["kayit"] == [ad]
    # her haberde aynı tarih (sitenin ortak damgası) ya da tarih yok: yanlış tarih üretilmez
    assert not {"Türkiye Tarım Kredi Kooperatifleri", "MARMARABİRLİK", "ÇUKOBİRLİK"} & set(kayit)


def test_teknoloji_liste_okuyucuda():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    for ad in ("TÜBİTAK MAM", "İTÜ ARI Teknokent"):
        assert kayit[ad]["liste_deseni"].startswith("^/") and "technology" in kayit[ad]["topics"]
    assert not {"Mersin Teknopark", "TÜBİTAK BİLGEM"} & set(kayit)  # robots yasağı / güncel haber yok


def test_meslek_kuruluslari_ve_gida_muhendisleri_adresi():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    for ad in ("TSÜAB", "Akdeniz İhracatçı Birlikleri"):
        assert kayit[ad]["liste_deseni"].startswith("^/")
    adaylar = {a["name"]: a for a in json.loads((KOK / "config/kaynak_adaylari.json").read_text(encoding="utf-8"))["adaylar"]}
    assert adaylar["Gıda Mühendisleri Odası"]["homepage"] == "https://www.gida.org.tr/"  # gmo.org.tr: Gemi Mühendisleri Odası


def test_epias_rss_ile_kayitta():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    assert kayit["EPİAŞ"]["feed_url"] == "https://www.epias.com.tr/feed/" and kayit["EPİAŞ"]["filter"] == "agri_only"


HAFTALIK = {"carsamba": ["İpekyolu Kalkınma Ajansı", "Batı Akdeniz Kalkınma Ajansı", "Doğu Akdeniz Kalkınma Ajansı", "Ahiler Kalkınma Ajansı"],
            "persembe": ["Diyarbakır Ticaret Borsası", "Sivas Ticaret Borsası", "Kayseri Ticaret Borsası"],
            "cuma": ["YUM-BİR", "Türkiye Damızlık Sığır Yetiştiricileri Merkez Birliği", "TSÜAB", "Akdeniz İhracatçı Birlikleri",
                     "Türkiye Ziraat Odaları Birliği", "Türk Veteriner Hekimleri Birliği"],
            "pazartesi": ["TÜBİTAK MAM", "İTÜ ARI Teknokent", "EPİAŞ"]}


def test_turkiye_250_ile_eklenenler_haftalik_okunur():
    # Editör talimatı (13 Aralık 2026): Türkiye 250 ile eklenen kaynaklar haftada bir okunur; yük günlere dağıtılır.
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    for gun, adlar in HAFTALIK.items():
        for ad in adlar:
            assert kayit[ad]["okuma_gunu"] == gun, ad
    assert all(s["okuma_gunu"] == "sali" for s in kayit.values() if s.get("api") == "openalex_kurum" and s["region"] == "Türkiye")


def test_toprak_su_dergisi_soil_studies_issn_ile():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    s = kayit["Toprak Su Dergisi"]
    assert s["api"] == "openalex_dergi" and s["issn"] == "2146-7072" and s["okuma_gunu"] == "pazartesi"


def test_resmi_gazete_gunluk_ve_tarim_suzgecli():
    kayit = {s["name"]: s for s in json.loads((KOK / "config/global_sources.json").read_text(encoding="utf-8"))}
    s = kayit["Resmî Gazete"]
    assert s["api"] == "resmi_gazete" and s["filter"] == "agri_only" and s["okuma_gunu"] == "gunluk"  # sayfa yalnız o günü verir
