"""CORDIS tarım projeleri: ayıklama kuralı, ZIP işleme ve depodaki çıktı."""
import csv
import gzip
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cordis_tarim as c  # noqa: E402

DIZIN = Path(__file__).resolve().parents[1] / "datasets" / "agtech" / "cordis"


def test_baslik_kurali_tarim_disini_almaz():
    assert c.siniflandir("Nanostructured carriers for improved cattle feed", None) == ("baslik", "")
    assert c.siniflandir("ERA-NET Cofund on Sustainable Crop Production", None)
    assert c.siniflandir("Microbial Remediation of Agricultural Land", None)
    # Eski geniş süzgecin içeri aldığı tarım dışı projeler
    for baslik in ("Quantum Super-Exchange Energy Storage Platform",
                   "Solid state sUlfide Based LI-MEtal batteries for EV applications",
                   "ENabling Onshore CO2 Storage in Europe",
                   "Deusto International Research School"):
        assert c.siniflandir(baslik, None) is None, baslik
    # "farmaceutical" gibi parçalar eşleşmez
    assert c.siniflandir("Pharmaceutical process analytics", None) is None


def test_euroscivoc_once_gelir():
    voc = [{"projectID": "1", "euroSciVocPath": "/agricultural sciences/animal and dairy science/dairy"},
           {"projectID": "1", "euroSciVocPath": "/agricultural sciences/agriculture, forestry, and fisheries"},
           {"projectID": "2", "euroSciVocPath": "/natural sciences/physical sciences/quantum physics"}]
    alan = c.tarim_alanlari(voc)
    assert alan == {"1": ["agriculture, forestry, and fisheries", "animal and dairy science"]}
    assert c.siniflandir("Battery chemistry", alan["1"])[0] == "euroscivoc"


def _zip(projeler, orglar, voc):
    def metin(satirlar):
        t = io.StringIO()
        w = csv.DictWriter(t, fieldnames=list(satirlar[0]), delimiter=";")
        w.writeheader()
        w.writerows(satirlar)
        return t.getvalue()
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("csv/project.csv", metin(projeler))
        z.writestr("csv/organization.csv", metin(orglar))
        z.writestr("csv/euroSciVoc.csv", metin(voc))
    return zipfile.ZipFile(io.BytesIO(b.getvalue()))


def test_program_isle_turkiye_ortakligi_ve_katki():
    projeler = [{"id": "1", "title": "Smart irrigation for cotton", "ecMaxContribution": "1000,5"},
                {"id": "2", "title": "Grid batteries", "ecMaxContribution": "5"},
                {"id": "3", "title": "Something", "ecMaxContribution": ""}]
    orglar = [{"projectID": "1", "organisationID": "9", "name": "Çukurova Üniversitesi", "country": "TR",
               "ecContribution": "200"},
              {"projectID": "2", "organisationID": "8", "name": "X", "country": "TR", "ecContribution": "1"}]
    voc = [{"projectID": "3", "euroSciVocPath": "/agricultural sciences/agricultural biotechnology"}]
    toplam, secilen, tr = c.program_isle("H2020", _zip(projeler, orglar, voc))
    assert toplam == 3
    assert [(s["id"], s["yontem"], s["turkiye_ortakli"]) for s in secilen] == [
        ("1", "baslik", 1), ("3", "euroscivoc", 0)]
    assert secilen[0]["ecMaxContribution"] == 1000.5 and secilen[1]["ecMaxContribution"] is None
    # Tarım dışı projenin Türk kuruluşu tabloya girmez
    assert [(t["projectID"], t["ecContribution"]) for t in tr] == [("1", 200.0)]


def test_depodaki_cikti_manifestle_tutar():
    m = json.loads((DIZIN / "manifest.json").read_text(encoding="utf-8"))
    with gzip.open(DIZIN / "cordis_tarim_projeleri.csv.gz", "rt", encoding="utf-8", newline="") as f:
        satir = list(csv.DictReader(f))
    assert list(satir[0]) == c.PROJE_ALANLARI
    assert len(satir) == len({s["id"] for s in satir}) == m["ozet"]["proje"] == 1389
    assert sum(s["turkiye_ortakli"] == "1" for s in satir) == m["ozet"]["turkiye_ortakli"] == 62
    assert {s["yontem"] for s in satir} == {"baslik"}
    assert all(c.siniflandir(s["title"], None) for s in satir)
    assert round(sum(float(s["ecMaxContribution"] or 0) for s in satir)) == m["ozet"]["ab_katkisi_eur"]
    assert m["lisans"] == "CC BY 4.0" and m["kaynak"]["tur"] == "ara_parquet" and len(m["kaynak"]["sha256"]) == 64
    assert m["sinirlar"]
