"""Birleşik tüm kaynaklar tarama, sıkı veri sınırı, alt-sistem onarımı ve öğrenme hattı testleri (ağsız)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import alt_sistem_onarim as aso
from app import knowledge
from app import tum_kaynaklar as tk

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("hata", "beklenen"),
    [
        ("robots disallows homepage: robots.txt okundu", "robots_engeli"),
        ("HTTP Error 429: Too Many Requests", "rate_limit_429"),
        ("gaierror: Name or service not known", "dns_hata"),
        ("SSLCertVerificationError: certificate verify failed", "ssl_hata"),
        ("Redirect outside approved publisher: https://yeni.example.org/", "tasinmis_url"),
        ("HTTP Error 403: Forbidden", "http_403"),
        ("HTTP Error 404: Not Found", "http_404"),
        ("HTTP Error 503: Service Unavailable", "http_5xx"),
        ("TimeoutError: read operation timed out", "zaman_asimi"),
        ("ParseError: invalid XML syntax", "ayristirici_hatasi"),
        ("sitemap_no_dated_news", "bos_icerik"),
        ("no_feed_discovered", "akis_bulunamadi"),
        ("manual_review", "manuel_inceleme_bekliyor"),
    ],
)
def test_kok_neden_sinifla_tum_siniflar(hata, beklenen):
    assert aso.kok_neden_sinifla(hata) == beklenen


def test_pii_temizle_sifir_pii_ve_sir():
    ham = "Hata: user@example.org bearer ABCDEF1234567890 api_key=SECRET999999 https://ali:sifre123@ornek.org/ +90 555 123 45 67"
    temiz = aso.pii_temizle(ham)
    assert "user@example.org" not in temiz
    assert "ABCDEF1234567890" not in temiz
    assert "SECRET999999" not in temiz
    assert "sifre123" not in temiz
    assert "555 123 45 67" not in temiz


def test_guvenli_kodlama_coz_turkce_windows1254():
    veri = "Buğday verimi ve sulama araştırması".encode("windows-1254")
    assert aso.guvenli_kodlama_coz(veri) == "Buğday verimi ve sulama araştırması"


def test_seviye1_www_gecisi_onarir():
    kaynak = {
        "name": "Örnek Enstitü",
        "homepage": "https://ornek-tarim.org/",
        "status": "manual_review",
        "enabled": False,
    }

    def sahte_deneyici(k):
        if k["homepage"].startswith("https://www.ornek-tarim.org"):
            return {"status": "ok", "feed_url": "https://www.ornek-tarim.org/feed/"}
        return {"status": "failed", "error": "SSL error"}

    sonuc = aso.seviye12_onar(kaynak, "SSLCertVerificationError", deneyici=sahte_deneyici)
    assert sonuc["onarildi"] is True
    assert sonuc["seviye"] == "seviye_1"
    assert sonuc["uygulanan_yol"] == "www_gecisi"
    assert sonuc["guncel_kaynak"]["enabled"] is True
    assert sonuc["guncel_kaynak"]["feed_url"] == "https://www.ornek-tarim.org/feed/"


def test_seviye1_devre_kesici_ardisik_hatada_seviye3e_dusurur():
    kaynak = {"name": "Yavaş Kurum", "homepage": "https://yavas.org/", "status": "ok", "enabled": True}
    devre = {"Yavaş Kurum": {"ardisik_hata": 3}}
    sonuc = aso.seviye12_onar(kaynak, "HTTP Error 429: Too Many Requests", devre_durumu=devre)
    assert sonuc["onarildi"] is False
    assert sonuc["seviye"] == "seviye_3"
    assert sonuc["uygulanan_yol"] == "devre_kesici_acik"


def test_seviye2_openalex_kurum_yedek_kanali():
    kaynak = {"name": "Araştırma Kurumu", "homepage": "https://kurum.org/", "status": "manual_review", "enabled": False}
    alt = {"Araştırma Kurumu": {"api": "openalex_kurum", "openalex_kurum": "I12345678"}}
    sonuc = aso.seviye12_onar(kaynak, "robots disallows homepage", alternatif_kanallar=alt)
    assert sonuc["onarildi"] is True
    assert sonuc["seviye"] == "seviye_2"
    assert sonuc["uygulanan_yol"] == "openalex_kurum_gecisi"
    assert sonuc["guncel_kaynak"]["openalex_kurum"] == "I12345678"
    assert sonuc["guncel_kaynak"]["enabled"] is True


def test_seviye3_onarim_kuyrugu_uret_ve_sifir_pii():
    kaynak = {
        "name": "Engelli Portal",
        "region": "Avrupa",
        "kind": "official",
        "homepage": "https://engelli.example.org/",
        "status": "manual_review",
        "enabled": False,
    }
    kuyruk = aso.onarim_kuyrugu_uret([(kaynak, "HTTP Error 403 for admin@engelli.example.org")], tarih="2026-12-21")
    assert kuyruk["publish_enabled"] is False
    assert kuyruk["toplam_gorev"] == 1
    gorev = kuyruk["gorevler"][0]
    assert gorev["kok_neden"] == "http_403"
    assert gorev["hedef_modul"] == "app/api_kanallari.py"
    assert gorev["seviye"] == "seviye_3"
    assert "admin@engelli.example.org" not in gorev["kanit"]


def test_siki_veri_siniri_alan_adi_maliyet_ve_pii_engeli():
    kaynaklar = [
        {
            "name": "FAO News",
            "region": "Dünya",
            "language": "en",
            "kind": "official",
            "homepage": "https://www.fao.org/",
            "topics": ["crops", "science"],
            "status": "ok",
            "feed_url": "https://www.fao.org/feed/",
            "enabled": True,
        }
    ]
    beyaz = tk.izinli_alan_adlari(kaynaklar)

    ok_m, neden_m = tk.kaynak_sinir_denetle({**kaynaklar[0], "name": "Cost_Tarim Maliyet Listesi"})
    assert not ok_m and neden_m == "maliyet_kaynagi_haric"

    ok_d, neden_d, _ = tk.aday_sinir_denetle(
        {"url": "https://izinsiz-site.example.com/haber", "title": "Wheat irrigation study"},
        beyaz,
    )
    assert not ok_d and neden_d == "alan_adi_beyaz_liste_disi"

    ok_t, neden_t, _ = tk.aday_sinir_denetle(
        {"url": "https://www.fao.org/news?api_key=SECRET12345678", "title": "Wheat irrigation study"},
        beyaz,
    )
    assert not ok_t and neden_t == "gizli_parametre_engeli"

    ok_g, neden_g, temiz = tk.aday_sinir_denetle(
        {
            "url": "https://www.fao.org/news/wheat-irrigation-2026",
            "title": "Drip irrigation improves wheat yield contact test@fao.org",
            "summary": "Field trial on drought tolerant wheat and soil moisture",
            "topic": "crops",
        },
        beyaz,
    )
    assert ok_g and neden_g == "ok" and temiz is not None
    assert "test@fao.org" not in temiz["title"]


def test_birlesik_dongu_ogrenme_hatti_ve_onarim_kuyrugu_uctan_uca(tmp_path):
    kaynaklar = [
        {
            "name": "FAO News",
            "region": "Dünya",
            "language": "en",
            "kind": "official",
            "homepage": "https://www.fao.org/",
            "topics": ["crops", "science"],
            "status": "ok",
            "feed_url": "https://www.fao.org/feed/",
            "enabled": True,
        },
        {
            "name": "Yedekli Enstitü",
            "region": "Avrupa",
            "language": "en",
            "kind": "research",
            "homepage": "https://enstitu.example.org/",
            "topics": ["science"],
            "status": "manual_review",
            "feed_url": None,
            "enabled": False,
        },
        {
            "name": "Erişilemeyen Kurum",
            "region": "Asya",
            "language": "en",
            "kind": "official",
            "homepage": "https://kapali.example.org/",
            "topics": ["policy"],
            "status": "manual_review",
            "feed_url": None,
            "enabled": False,
        },
    ]
    tarama_sonuclari = [
        {
            "name": "FAO News",
            "status": "ok",
            "items": [
                {
                    "url": "https://www.fao.org/news/drought-wheat-2026",
                    "publisher": "FAO News",
                    "title": "Drought-tolerant wheat irrigation advances in Mediterranean soils",
                    "summary": "Soil organic matter and drip irrigation field results",
                    "published": "2026-12-21",
                    "region": "Dünya",
                    "topic": "crops",
                    "language": "en",
                },
                {
                    "url": "https://izinsiz.example.net/spam",
                    "publisher": "Spam",
                    "title": "Unapproved domain entry",
                },
            ],
        },
        {
            "name": "Yedekli Enstitü",
            "status": "failed",
            "error": "robots disallows homepage",
        },
        {
            "name": "Erişilemeyen Kurum",
            "status": "failed",
            "error": "HTTP Error 403: Forbidden",
        },
    ]
    db_path = tmp_path / "knowledge.duckdb"
    rapor = tk.donguyu_calistir(
        kaynaklar,
        tarama_sonuclari,
        db_path=db_path,
        alternatif_kanallar={"Yedekli Enstitü": {"api": "openalex_kurum", "openalex_kurum": "I98765432"}},
        gun="2026-12-21",
    )
    assert rapor["publish_enabled"] is False
    assert rapor["gecerli_aday_sayisi"] == 1
    assert rapor["reddedilen_aday_sayisi"] == 1
    assert len(rapor["otomatik_onarilanlar"]) == 1
    assert rapor["otomatik_onarilanlar"][0]["name"] == "Yedekli Enstitü"
    assert rapor["onarim_kuyrugu"]["toplam_gorev"] == 1
    assert rapor["onarim_kuyrugu"]["gorevler"][0]["kaynak_adi"] == "Erişilemeyen Kurum"
    assert rapor["ogrenme_gelisme_sayisi"] == 1
    assert rapor["ogrenme_guvenilirlik_sayisi"] == 3
    assert rapor["arsive_yazilan_kayit"] >= 4

    kayitlar = knowledge.latest(str(db_path))
    turler = {k["kind"] for k in kayitlar}
    assert "development" in turler
    assert "source_reliability" in turler


def test_global_sources_ve_onarim_kuyrugu_tam_tutarlilik():
    """Hiçbir pasif kaynak sessizce açıkta kalamaz: tamamı config/onarim_kuyrugu.json içindedir."""
    gs = json.loads((ROOT / "config" / "global_sources.json").read_text(encoding="utf-8"))
    kuyruk = json.loads((ROOT / "config" / "onarim_kuyrugu.json").read_text(encoding="utf-8"))

    pasif_adlar = {s["name"] for s in gs if not s.get("enabled")}
    kuyruk_adlar = {g["kaynak_adi"] for g in kuyruk["gorevler"]}

    assert kuyruk["publish_enabled"] is False
    assert kuyruk["toplam_gorev"] == len(kuyruk["gorevler"])
    assert pasif_adlar == kuyruk_adlar

    for s in gs:
        if s.get("enabled"):
            ok, neden = tk.kaynak_sinir_denetle(s)
            assert ok, f"Aktif kaynak sınır denetiminden geçemedi: {s['name']} ({neden})"
