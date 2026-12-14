"""scripts/tagem_faaliyet.py: sentetik belgelerle ayrıştırma testleri (gerçek TAGEM belgesi kullanılmaz)."""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import tagem_faaliyet as tf  # noqa: E402


def _docx(yol, paragraflar):
    govde = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paragraflar)
    with zipfile.ZipFile(yol, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document><w:body>{govde}</w:body></w:document>')
    return yol


DOCX_2022 = [
    "Performans Bilgileri",
    "PG 1.1.4 Bitkisel üretim için geliştirilecek çeşit sayısı", "20", "68", "394", "408", "104",
    "Bütçe Uygulama Sonuçları, Ekonomik Sınıflandırma:",
    "TOPLAM", "197.231.000", "214.523.530", "213.528.590",
    "Personel Varlığı",
    "TOPLAM", "10", "20", "30", "40", "50", "6.615",
    "Kısıntılı sulama denemesinde su kullanım randımanı yüzde 12 arttı ve sonuçlar raporlandı.",
]


def test_docx_gosterge_butce_personel(tmp_path):
    bir = tf.birimler(_docx(tmp_path / "a.docx", DOCX_2022))
    assert bir[0][0] == "p. 1"
    g = tf.gostergeler(bir)
    assert g == [{"kod": "1.1.4", "ad": "Bitkisel üretim için geliştirilecek çeşit sayısı", "hedefe_etki_yuzde": 20,
                  "baslangic_A": 68, "hedef_B": 394, "gerceklesme_C": 408, "performans_yuzde": 104, "yer": "p. 2"}]
    t = tf.toplamlar(bir)
    assert t["butce_tl"]["harcama"] == 213528590 and t["butce_tl"]["baslangic"] == 197231000
    assert t["personel_toplam"]["deger"] == 6615


def test_pdf_gosterge_ve_toplam_satiri():
    sayfa = ("PG 6.3.2 Tarımda etkin su yönetimi projesi sayısı 107 129 119 54,5\n"
             "Bütçe Uygulama Sonuçları\nTOPLAM 1.835.525.000 2.619.204.600 2.611.746.021\n")
    bir = [("s. 22", sayfa)]
    g = tf.gostergeler(bir)
    assert g[0]["kod"] == "6.3.2" and g[0]["gerceklesme_C"] == 119 and g[0]["performans_yuzde"] == 54.5
    assert tf.toplamlar(bir)["butce_tl"] == {"baslangic": 1835525000, "revize": 2619204600, "harcama": 2611746021, "yer": "s. 22"}


def test_kopya_suphesi_ve_tekrar_orani():
    g = [{"kod": "1.1.4", "baslangic_A": 68, "hedef_B": 394, "gerceklesme_C": 408}]
    assert tf.ayni_gostergeler(g, [dict(g[0])]) == ["1.1.4"]
    assert tf.ayni_gostergeler(g, [dict(g[0], gerceklesme_C=410)]) == []
    satir = "Bu satır kırk karakterden uzun olan ve aynen tekrarlanan bir satırdır."
    r = tf.tekrar([("p. 1", satir)], [("p. 1", satir), ("p. 2", "Bu satır da kırk karakterden uzun ama yeni yazılmış bir satır.")])
    assert r == {"satir": 2, "ayni": 1, "oran_yuzde": 50.0}


def test_gorev_eslesmesi_sozcuk_basi_ve_alinti_siniri():
    uzun = "Mikroplastik birikimi tarım alanlarında ölçüldü " + "ve ayrıntılı " * 40 + "."
    bir = [("s. 1", uzun), ("s. 2", "Bu cümlede antimeralı bir sözcük geçiyor ama mera geçmiyor gibi duruyor aslında.")]
    e = tf.eslesmeler(bir)
    assert e["17"]["toplam_eslesme"] == 1
    assert len(e["17"]["ornekler"][0]["alinti"]) <= tf.ALINTI
    # "antimeralı" sözcük ortasında; yalnız ayrı "mera" sözcüğü eşleşir
    assert e["11"]["toplam_eslesme"] == 1


def test_calistir_belgeyi_kopyalamaz_yalniz_ozet_yazar(tmp_path):
    d = _docx(tmp_path / "r2022.docx", DOCX_2022)
    cikti = tmp_path / "cikti"
    s = tf.calistir({"2022": str(d)}, cikti)
    assert [p.name for p in cikti.iterdir()] == ["TAGEM_CIKARIM.json"]
    assert len(s["belgeler"]["2022"]["sha256"]) == 64
    assert json.loads((cikti / "TAGEM_CIKARIM.json").read_text(encoding="utf-8"))["yillar"]["2022"]["butce_tl"]["harcama"] == 213528590
