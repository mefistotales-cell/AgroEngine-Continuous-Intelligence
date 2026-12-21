"""Okunmayan kaynaklar tek tek çözüm doğrulaması (ağsız birim testleri)."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOBAL_SOURCES = ROOT / "config" / "global_sources.json"

YENIDEN_ETKIN_RSS = [
    "TCMB",
    "FAO haber odası",
    "ODEPA Chile",
    "Küba Tarım Bakanlığı (MINAG)",
    "Globo Rural",
    "Honduras Tarım ve Hayvancılık Bakanlığı (SAG)",
    "Kosova Tarım, Ormancılık ve Kırsal Kalkınma Bakanlığı",
    "Portekiz Planlama ve Politika Dairesi (GPP)",
    "Ekvador İstatistik Enstitüsü (INEC)",
    "Portekiz INE",
]

YENIDEN_ETKIN_LISTE = [
    "All About Feed",
    "Arjantin SAGyP",
    "Avrupa Komisyonu DG AGRI haberleri",
    "Avrupa Komisyonu DG AGRI tarım ve gıda ticaret izleme",
    "Belçika Statbel",
    "Bulgaristan Tarım ve Gıda Bakanlığı",
    "China Daily",
    "Dairy Global",
    "Danimarka Landbrug & Fødevarer",
    "Farmers Weekly",
    "Fransa Agreste",
    "Hollanda CBS",
    "Kosta Rika SENASA",
    "Kuzey Makedonya Tarım, Ormancılık ve Su İşleri Bakanlığı",
    "Lüksemburg Tarım Bakanlığı",
    "Notícias Agrícolas",
    "Paraguay Tarım ve Hayvancılık Bakanlığı (MAG)",
    "Slovenya Tarım, Ormancılık ve Gıda Bakanlığı",
    "Yeni Zelanda Beef + Lamb NZ",
    "İrlanda CSO",
    "İsviçre Federal Tarım Dairesi (BLW)",
]

YENIDEN_ETKIN_OPENALEX = [
    "Almanya IPK Gatersleben",
    "Bioversity-CIAT İttifakı, Cali",
    "Birleşik Krallık Roslin Enstitüsü",
    "Bulgaristan Tarım Akademisi",
    "DSİ",
    "Danimarka Gıda Dairesi (Fødevarestyrelsen)",
    "Filipinler Tarım Bakanlığı",
    "Finlandiya Tarım ve Ormancılık Bakanlığı",
    "Güney Kore Hayvan ve Bitki Karantina Ajansı (APQA)",
    "Hindistan Tarım ve Çiftçi Refahı Bakanlığı",
    "Hollanda Tarım, Balıkçılık, Gıda Güvenliği ve Doğa Bakanlığı (LVVN)",
    "Kanada Tahıl Komisyonu",
    "Litvanya Tarım ve Ormancılık Araştırma Merkezi (LAMMC)",
    "Macaristan Ulusal Gıda Zinciri Güvenliği Dairesi (NÉBIH)",
    "Meksika Tarım ve Kırsal Kalkınma Bakanlığı (SADER)",
    "Nijerya Tarım ve Gıda Güvenliği Bakanlığı",
    "Polonya Tarım ve Kırsal Kalkınma Bakanlığı",
    "Sırbistan BioSense Enstitüsü",
    "Tayland Hayvancılık Geliştirme Dairesi (DLD)",
    "Tayvan Tarım Bakanlığı",
    "Tunus Tarım Bakanlığı",
    "WOAH WAHIS",
    "Yeni Zelanda Birincil Sektörler Bakanlığı (MPI)",
    "Yunanistan Kırsal Kalkınma ve Gıda Bakanlığı",
    "Çekya Bitki Üretimi Araştırma Enstitüsü (VÚRV)",
    "İrlanda Tarım, Gıda ve Denizcilik Bakanlığı (DAFM)",
    "İspanya INIA-CSIC",
    "İsrail Tarım ve Gıda Güvenliği Bakanlığı",
    "İsviçre Federal Gıda Güvenliği ve Veterinerlik Dairesi (BLV)",
    "İtalya Tarım, Gıda Egemenliği ve Ormancılık Bakanlığı (MASAF)",
]


def _load_by_name():
    data = json.loads(GLOBAL_SOURCES.read_text(encoding="utf-8"))
    return {s["name"]: s for s in data}, data


def test_rss_kaynaklari_aktif_ve_https():
    by_name, _ = _load_by_name()
    for ad in YENIDEN_ETKIN_RSS:
        s = by_name[ad]
        assert s["enabled"] is True, ad
        assert s["status"] == "ok", ad
        assert s["discovery_method"] == "rss", ad
        assert isinstance(s["feed_url"], str) and s["feed_url"].startswith("https://"), ad
        assert "last_error" not in s, ad


def test_liste_kaynaklari_aktif_ve_gecerli_desen():
    by_name, _ = _load_by_name()
    for ad in YENIDEN_ETKIN_LISTE:
        s = by_name[ad]
        assert s["enabled"] is True, ad
        assert s["status"] == "ok", ad
        assert s["discovery_method"] == "liste", ad
        assert s["feed_url"] is None, ad
        assert s["liste_url"].startswith("https://"), ad
        re.compile(s["liste_deseni"])
        assert "last_error" not in s, ad


def test_openalex_kurum_kaynaklari_aktif_ve_tekil():
    by_name, all_sources = _load_by_name()
    for ad in YENIDEN_ETKIN_OPENALEX:
        s = by_name[ad]
        assert s["enabled"] is True, ad
        assert s["status"] == "ok", ad
        assert s["api"] == "openalex_kurum", ad
        assert re.match(r"^I\d{1,12}$", s["openalex_kurum"]), ad
        assert s["homepage"] == f"https://openalex.org/{s['openalex_kurum']}", ad
        assert s.get("okuma_gunu"), ad
        assert "last_error" not in s, ad

    oa_ids = [s["openalex_kurum"] for s in all_sources if s.get("enabled") and s.get("api") == "openalex_kurum"]
    assert len(oa_ids) == len(set(oa_ids)), "Mükerrer openalex_kurum kimliği tespit edildi"


def test_genel_haber_ve_istatistik_kaynaklari_tarim_suzgecli():
    by_name, _ = _load_by_name()
    for ad in ("China Daily", "Hollanda CBS", "İrlanda CSO", "Ekvador İstatistik Enstitüsü (INEC)", "Portekiz INE", "Belçika Statbel"):
        assert by_name[ad].get("filter") == "agri_only", ad


def test_sifir_pii_ve_sir_global_sources():
    text = GLOBAL_SOURCES.read_text(encoding="utf-8")
    assert "api_key=" not in text
    assert "OPENALEX_API_KEY" not in text
    assert "mailto:" not in text
