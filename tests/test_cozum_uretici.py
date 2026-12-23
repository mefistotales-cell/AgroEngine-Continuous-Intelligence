"""Çözüm üretici: araştır → üret → bilmediğini sor → cevapla yenile (ağ ve model yok)."""
from __future__ import annotations

from datetime import datetime, timezone
import json

import pytest

from app import arastirma_kuyrugu as aq, cozum_kesfi, cozum_uretici as cu, knowledge, makale, multilingual_pilot as mp, panel_besleme as pb
from app.hafiza import Hafiza
from app.analysis_queue import Queue
from tests.ornek_yazi import COK_UYDURMA, UYGUN, yazi

T0 = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
UZUN = "Üretici ürünü aynı dönemde ve tek alıcıya sattığı için pazarlık gücü zayıf kalıyor. " * 3
ARAMA = "pepper cooperative storage price"


def _cevap(**degis):
    madde = lambda ad, *k: {"ad": ad, "aciklama": UZUN, "kaynak": list(k)}
    return {"nedenler": [madde("Hasat yığılması", 1), madde("Tek alıcı")],
            "cozumler": [madde("Ortak depo", 2), madde("Sözleşmeli üretim", 3), madde("Köy kurutma birimi")],
            "ciftci_ne_yapabilir": ["Komşularıyla ortak satış yapabilir"], "yetkililerden_istenen": ["Bakanlıktan depo desteği"],
            "proje": {"ad": "Ortak depo", "amac": "Satışı yaymak", "adimlar": ["Grubu kur"], "olculecek": ["Satış fiyatı"]},
            "bilinmeyenler": [{"soru": "Ortak depo fiyatı artırıyor mu?", "arama": ARAMA}], **degis}


def _bulgu(i, gorev="sor-biber-para-etmiyor-202612"):
    return knowledge.entry("research", f"kesif:{gorev}:{i}", {
        "title": f"Pepper study {gorev[-3:]} {i}", "subjects": ["pepper"], "year": 2025, "finding": "Storage raised income by 38%.", "location": "-",
        "design": "d", "gorev_id": gorev, "sorun": "s"}, [f"https://doi.org/10.1234/{gorev[-3:]}{i}"], "science")


def _hazine(tmp_path, n=3):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_bulgu(i) for i in range(n)], "2026-12-22")
    return db


def _calis(tmp_path, db, *cevaplar, denetci=UYGUN, makaleler=()):
    """Çözümleme çağrıları `cagri` listesine, yazı çağrıları `cagri.yazi` listesine düşer."""
    cagri, sira, metin = type("Cagri", (list,), {})(), list(cevaplar), list(makaleler) or [yazi("sorun", kaynak=(1, 2))]
    cagri.yazi = []

    def rota(p, system=None, validate=None):
        coz = system == cu.SISTEM
        (cagri if coz else cagri.yazi).append(json.loads(p))
        liste = sira if coz else metin
        return json.dumps(liste.pop(0) if len(liste) > 1 else liste[0])
    r = cu.calistir(tmp_path / "o", db, db, str(tmp_path / "k.sqlite"), rota=rota, simdi=T0,
                    denetci=lambda payload, system, validate: json.dumps(denetci))
    return r, cagri


def test_arastir_uret_sor_yeniden_arastir_ve_yenile(tmp_path):
    db, k = _hazine(tmp_path), str(tmp_path / "k.sqlite")
    r, cagri = _calis(tmp_path, db, _cevap())
    assert r["cozulen"] == ["biber-para-etmiyor"] and r["cozum"] == 1 and r["yeni_arastirma"] == 1 and "yem-pahali-sut" in r["kaynak_bekliyor"]
    s = Queue.load(db).get("cozum", "biber-para-etmiyor")["result"]
    assert s["bicim"] == makale.BICIM and "kökün dibine damlatmak oldu" in s["govde"] and "Pepper study 612 " in s["govde"]
    assert "?" not in s["govde"] and s["oneriler"] == ["Tek alıcı", "Köy kurutma birimi"] and s["cozumler"][0] == "Ortak depo"
    yuk = cagri.yazi[0]
    assert [k["tur"] for k in yuk["kaynaklar"]] == ["tarla bulgusu"] * 3 + ["Türkiye üretimi", "Türkiye iklimi"], "yazara tarla dilinde tür adı gider"
    assert yuk["notlar"]["cozumler"][0]["dayanak"] == [2] and yuk["notlar"]["cozumler"][2]["dayanak"] == cu.ONERI
    assert "bilinmeyenler" not in yuk["notlar"], "bilinmeyen nokta yazıya değil araştırmaya gider"
    (panel,) = pb.adaylar(db)
    assert panel["category"] == "Çözüm yazısı" and "yapay zekânın önerdiği maddeler: Tek alıcı; Köy" in panel["source_verification_note"]
    assert _calis(tmp_path, db, _cevap())[0]["guncel"] == 1  # yeni bilgi yoksa yapay zekâ çağrılmaz

    g = aq.al(k, "s", T0)  # sistemin kendi sorusu motorlara döndü
    assert g["eksik"] == "Ortak depo fiyatı artırıyor mu?" and cozum_kesfi.gorev_aramasi(g) == ARAMA
    knowledge.store(db, [_bulgu(9, g["gorev_id"])], "2026-12-23")
    r, cagri = _calis(tmp_path, db, _cevap())
    assert r["cozum"] == r["yenilenen"] == 1 and r["yeni_arastirma"] == 0  # yazı yenilenir, döngü sonsuza gitmez
    assert cagri[0]["bulgular"][0]["metin"].endswith("by 38%.") and "kökün dibine damlatmak" in cagri[0]["onceki_cozum"]


def test_yenileme_basarisizsa_onceki_yazi_unutulmaz(tmp_path):
    db = _hazine(tmp_path)
    _calis(tmp_path, db, _cevap())
    g = aq.al(str(tmp_path / "k.sqlite"), "s", T0)
    knowledge.store(db, [_bulgu(9, g["gorev_id"])], "2026-12-23")
    r, _ = _calis(tmp_path, db, _cevap(), denetci={"verdict": "düzeltilmeli", "issues": ["abartı"]})
    assert r["denetimden_gecmedi"] == 1 and r["cozulen"] == ["biber-para-etmiyor"]
    assert "kökün dibine" in Queue.load(db).get("cozum", "biber-para-etmiyor")["result"]["govde"]


def test_bulgu_yetmezse_yapay_zeka_cagrilmaz(tmp_path):
    r, cagri = _calis(tmp_path, _hazine(tmp_path, 2), _cevap())
    assert r["cozum"] == 0 and cagri == [] and "biber-para-etmiyor" in r["kaynak_bekliyor"]


def test_uydurma_sayi_ve_kaynak_duzeltmeye_gider(tmp_path):
    kotu = _cevap(nedenler=[{"ad": "Neden", "aciklama": UZUN + " Gelir yüzde 77 arttı.", "kaynak": [99]}])
    r, cagri = _calis(tmp_path, _hazine(tmp_path), kotu, _cevap())
    assert r["cozum"] == 1 and "77" in " ".join(cagri[1]["duzeltmeler"]) and "kaynak numarası" in cagri[1]["duzeltmeler"][0]


def test_yazidaki_uydurma_sayi_duzeltmeye_gider_cozumleme_yeniden_yapilmaz(tmp_path):
    r, cagri = _calis(tmp_path, _hazine(tmp_path), _cevap(),
                      makaleler=(yazi("sorun", kaynak=(1, 2), ek=COK_UYDURMA), yazi("sorun", kaynak=(1, 2), ek="Depo geliri yüzde 38 artırdı.")))
    assert r["cozum"] == 1 and len(cagri) == 1 and len(cagri.yazi) == 2 and "77" in cagri.yazi[1]["duzeltmeler"][0]


def test_denetci_reddederse_panele_gitmez(tmp_path):
    db = _hazine(tmp_path)
    r, _ = _calis(tmp_path, db, _cevap(), denetci={"verdict": "düzeltilmeli", "issues": ["abartı"]})
    assert r["cozum"] == 0 and r["denetimden_gecmedi"] == 1 and pb.adaylar(db) == [] and r["cozulen"] == []


def test_ozel_arama_sozlugun_yerine_gecer(monkeypatch):
    sorgu = []

    def ara(ist, q, n, dil=None):
        sorgu.append(q)
        return [{"baslik": b, "ozet": "", "doi": d, "kimlik": d, "ulkeler": [], "acik_kopyalar": [], "acik_erisim": False, "dil": "en",
                 "yil": 2020, "dergi": None, "lisans": None, "url": None} for b, d in
                (("Cooperative storage of pepper", "10.1/a"), ("Storage of nuclear waste", "10.1/b"))]
    monkeypatch.setattr(mp, "SAGLAYICILAR", {"crossref": ara})
    r = cozum_kesfi.kesfet("soru", "fiyat_dususu", "pepper", istemci=object(), metin_ust=0, arama=ARAMA)
    assert sorgu == [ARAMA] and [a["doi"] for a in r["adaylar"]] == ["10.1/a"]


def test_cumle_icindeki_kaynak_numarasi_sayi_iddiasi_sayilmaz(tmp_path):
    """Sunucuda üç çözümlemenin üçü "Bulgularda geçmeyen sayı: 1, 10, 11, 12" diye reddedildi; hepsi bulgu numarasıydı."""
    db = _hazine(tmp_path)
    y = _cevap()
    y["nedenler"][1].update(aciklama="Bulgu 1 ve 3'e göre tek alıcı fiyatı düşürüyor (Bulgu 2). Depo eksikliği bunu ağırlaştırıyor [2-3].", kaynak=[])
    y["proje"]["adimlar"] = ["1. Grubu kur", "2) Depoyu kirala [2]"]
    r, cagri = _calis(tmp_path, db, y)
    assert r["cozum"] == 1 and len(cagri) == 1, "düzeltme istenmez"
    n = cagri.yazi[0]["notlar"]
    assert n["nedenler"][1] == {"ad": "Tek alıcı", "aciklama": "Bulgu göre tek alıcı fiyatı düşürüyor. Depo eksikliği bunu ağırlaştırıyor.", "dayanak": [1, 2, 3]}
    assert n["baslangic_denemesi"]["kim_ne_yapar"] == ["Grubu kur", "Depoyu kirala"] and "ornek_proje" not in n and "amac" not in n["baslangic_denemesi"]


@pytest.mark.parametrize("cumle", ["Verim 14 kat arttı.", "Bulgu 9 bunu gösteriyor.", "Kayıp azaldı [12].", "Bulgu 2,5 kat artış gösteriyor.",
                                   "Bulgular 3 % artış veriyor.", "Depo 2 ay yetiyor.", "3 numaralı parsel verimli."])
def test_gosterim_olmayan_ya_da_olmayan_bulguyu_gosteren_sayi_yine_reddedilir(cumle):
    y = cu.kaynaklari_ayir(_cevap(ciftci_ne_yapabilir=[cumle]), 3)
    assert any(s.startswith("Bulgularda geçmeyen sayı") for s in cu.suzgec(y, [{}] * 3, "{}")), y["ciftci_ne_yapabilir"]


def test_sirasi_tutmayan_adim_numarasi_atilmaz():
    y = cu.kaynaklari_ayir(_cevap(ciftci_ne_yapabilir=["5. sulamadan sonra gübre verir"]), 3)
    assert y["ciftci_ne_yapabilir"] == ["5. sulamadan sonra gübre verir"]


def test_talep_masasinin_one_aldigi_sorun_once_cozulur(tmp_path, monkeypatch):
    from app import cozum_uretici as cu
    sira = []
    monkeypatch.setattr(cu, "bulgular", lambda s, *a: (sira.append(s["id"]), ([], set()))[1])
    son = [s["id"] for s in cu.arastirma_kuyrugu.tum_sorunlar()][-1]
    cu.calistir(None, _hazine(tmp_path), tmp_path / "k.duckdb", rota=lambda *a, **k: "", oncelik=[son])
    assert sira[0] == son


def test_dort_haneli_soru_numarasi_bulguya_girer(tmp_path):
    """23 Aralık 2026 ek soruları 7.001'den numaralanır; üç haneli kalıp bu görev kimliğini görmüyordu."""
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_bulgu(i, "sor-bugday-verim-acigi-202612-q7001") for i in range(3)], "2026-12-23")
    sorun = next(s for s in aq.tum_sorunlar() if s["id"] == "bugday-verim-acigi")
    bulgu, _ = cu.bulgular(sorun, knowledge.latest(db, kinds=["research"]), Hafiza.ac(db))
    assert len(bulgu) == 3


def test_arama_adresi_ve_basliksiz_kayit_kaynakcaya_girmez():
    from app import cozum_uretici as cu
    assert cu.ARAMA_ADRESI.fullmatch("https://api.openalex.org/works") and cu.ARAMA_ADRESI.fullmatch("https://api.openalex.org/works?search=x")
    assert not cu.ARAMA_ADRESI.fullmatch("https://doi.org/10.1111/agec.12764")
