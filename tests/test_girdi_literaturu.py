"""Girdi literatürü: tarım süzgeci ve depodaki çıktı."""
import csv
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import girdi_literaturu as g  # noqa: E402

DIZIN = Path(__file__).resolve().parents[1] / "datasets" / "maliyet"


def test_tarim_basliklari_alinir():
    for baslik, terim in [
        ("İşletmelerde Pamuk Üretim Tekniği ve Girdi Kullanım Durumu: Antalya İli Örneği", "pamuk"),
        ("TARIMSAL ETKİNLİK DÜZEYİNİN COĞRAFİK BÖLGELER İTİBARIYLA FARKLILAŞMASI", "tarım"),
        ("USE AND VALIDATION OF MATHEMATICAL PROGRAMMING MODELS FOR POLICY ANALYSIS IN THE AGRICULTURAL SECTOR",
         "agricultur"),
        ("Adana ili Ceyhan ilçesinde mısır üreten işletmelerin sosyo-ekonomik yapısı", "mısır üret"),
        ("Kekik Üretiminde Girdi Kullanımı ve Maliyet Analizi", "kekik"),
    ]:
        assert g.tarim_terimi(baslik) == terim, baslik


def test_konu_disi_basliklar_elenir():
    for baslik in [
        "Azerbaycan bankacılık sisteminin performans analizi: Veri Zarflama Yöntemi uygulaması",
        "Türkiye’deki İllerin Aile Hekimliği Hizmetleri Yönünden Etkinliğinin Değerlendirilmesi",  # "ekim" değil
        "TÜRKİYE’DE RÜZGÂR ÇİFTLİKLERİNDEN ELEKTRİK ÜRETİLMESİ",
        "Sultan Abdulaziz’in Mısır Seyahati",  # ülke adı
        "Seramik sektöründe maliyet analizi",
        "Celal Bayar Üniversitesine bağlı meslek yüksekokullarının etkinlikleri",
    ]:
        assert g.tarim_terimi(baslik) is None, baslik


def test_tekrar_baslik_atifi_yuksek_olani_tutar():
    ortak = {"kategori": "girdi_kullanimi", "yil": 2020.0, "tur": "article", "acik_erisim": True}
    secilen = g.sec([
        {**ortak, "openalex_id": "W1", "baslik": "Fındık Üretiminde Maliyet", "atif_sayisi": 2},
        {**ortak, "openalex_id": "W2", "baslik": "FINDIK ÜRETİMİNDE  MALİYET", "atif_sayisi": 5},
        {**ortak, "openalex_id": "W3", "baslik": "Konut piyasası", "atif_sayisi": 9},
    ])
    assert [(s["openalex_id"], s["yil"], s["acik_erisim"]) for s in secilen] == [("W2", 2020, 1)]


def test_depodaki_cikti_manifestle_tutar():
    m = json.loads((DIZIN / "girdi_literaturu_manifest.json").read_text(encoding="utf-8"))
    with gzip.open(DIZIN / "girdi_literaturu.csv.gz", "rt", encoding="utf-8", newline="") as f:
        satir = list(csv.DictReader(f))
    assert list(satir[0]) == g.ALANLAR
    assert len(satir) == len({s["openalex_id"] for s in satir}) == m["ozet"]["kayit"] == 740
    assert m["kaynak"]["satir"] == m["ozet"]["kayit"] + m["ozet"]["elenen_konu_disi"] + m["ozet"]["elenen_tekrar"]
    assert all(g.tarim_terimi(s["baslik"]) == s["eslesen_terim"] for s in satir)
    assert all(s["openalex_id"].startswith("https://openalex.org/W") for s in satir)
    assert len(m["kaynak"]["sha256"]) == 64 and m["sinirlar"]
